#!/usr/bin/env python3
"""Independent blind recount of the #2762 Watkins master cross-pulse ghost audit.

Implemented strictly from experiments/watkins-crosspulse-ghosts/plan.md using
Python 3.10+ standard library only, with an independent relational SQLite
in-memory engine for click collision, trailing-ghost, and burst-overlap queries.
"""

from __future__ import annotations

import argparse
import bisect
import csv
import gzip
import hashlib
import math
import sqlite3
import statistics
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


SIL_W01 = 0.6
W01_MIN_GAP = 0.015 - 1e-8
W01_MAX_FIRST2 = 0.23 + 1e-7
W01_PACE_LO = 0.030
W01_PACE_HI = 0.060
W01_CLEAN_PAD = 0.005
W01_UDOM_TOL = 0.001

COLL_T_LO = 0.002
COLL_T_HI = 0.060
COLL_U_TOL = 0.0006
TRAIL_U_TOL = 0.0008


@dataclass(frozen=True)
class TableMeta:
    name: str
    tape: str
    date: str
    role: str
    trusted: bool
    counted: bool
    is_sensitivity: bool
    path: Path


@dataclass
class TableResult:
    meta: TableMeta
    n_clicks: int
    n_sources: int
    n_plus: int
    n_minus: int
    sign_dom: int
    ref: int
    n_dom: int
    n_opp: int
    r_asym: float
    n_ctrl: float
    r_ctrl: float
    g35: int
    g50: int
    g60: int
    opp_g50: int
    ghost_clicks_50: int
    ghost_trail_clicks_50: int
    louder_50: int
    quieter_50: int
    med_ghost_lag_src_ms: float | None
    med_ghost_lag_click_ms: float | None
    med_ghost_dd_ms: float | None
    bursts_before: int
    bursts_after: int
    overlaps_before: int
    overlaps_after: int
    ghost_50_set: set[int]
    primary_leaders: dict[int, int]


def verify_pinned_hashes(masters_dir: Path, hashes_path: Path) -> int:
    """Verify SHA-256 and Git blob OID for all entries in inputs.sha256."""
    checked = 0
    prefix = "experiments/watkins-masters/"
    with hashes_path.open("r", encoding="utf-8") as fh:
        for lineno, raw in enumerate(fh, 1):
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split()
            if len(parts) != 3:
                raise ValueError(f"{hashes_path}:{lineno}: malformed line: {raw!r}")
            exp_sha256, exp_blob, rel = parts
            sub = rel[len(prefix):] if rel.startswith(prefix) else rel
            fpath = masters_dir / sub
            if not fpath.is_file():
                alt = masters_dir / rel
                if alt.is_file():
                    fpath = alt
                else:
                    raise FileNotFoundError(f"Missing pinned input: {fpath}")
            data = fpath.read_bytes()
            got_sha256 = hashlib.sha256(data).hexdigest()
            blob_hdr = f"blob {len(data)}\0".encode("ascii")
            got_blob = hashlib.sha1(blob_hdr + data).hexdigest()
            if got_sha256 != exp_sha256:
                raise ValueError(
                    f"SHA-256 mismatch for {rel}: expected {exp_sha256}, got {got_sha256}"
                )
            if got_blob != exp_blob:
                raise ValueError(
                    f"Git blob OID mismatch for {rel}: expected {exp_blob}, got {got_blob}"
                )
            checked += 1
    return checked


def load_metadata(masters_dir: Path) -> tuple[list[TableMeta], dict[str, tuple[float, float]]]:
    """Load tapes.csv, clicks.csv, lines.csv (1-3 fits), and discover all click tables."""
    tapes: dict[str, tuple[str, str]] = {}
    with (masters_dir / "tapes.csv").open("r", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            tapes[row["tape"]] = (row["date"], row["role"])

    clicks_meta: dict[str, dict[str, str]] = {}
    with (masters_dir / "clicks.csv").open("r", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            clicks_meta[row["table"]] = row

    lines_13: dict[str, tuple[float, float]] = {}
    with (masters_dir / "lines.csv").open("r", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            if row["channels"] == "1-3" and row["offset_at_start_ms"] != "":
                lines_13[row["tape"]] = (
                    float(row["offset_at_start_ms"]),
                    float(row["drift_ms_per_min"]),
                )

    tables: list[TableMeta] = []
    for path in sorted((masters_dir / "clicks").glob("*.csv.gz")):
        name = path.name[:-len(".csv.gz")]
        tape = name.split("_")[0]
        date, role = tapes[tape]
        is_sens = name.endswith("_corrected")
        lookup = name[:-len("_corrected")] if is_sens else name
        cinfo = clicks_meta[lookup]
        tables.append(
            TableMeta(
                name=name,
                tape=tape,
                date=date,
                role=role,
                trusted=(cinfo["trusted"] == "yes"),
                counted=(cinfo["counted"] == "yes"),
                is_sensitivity=is_sens,
                path=path,
            )
        )
    return tables, lines_13


def load_clicks(path: Path) -> list[tuple[float, float, int, float]]:
    """Load (t_s, delay_s, source, level_db) sorted by (t_s, source, delay_s)."""
    rows: list[tuple[float, float, int, float]] = []
    with gzip.open(path, "rt", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            t_s = float(r["t_s"])
            delay_s = float(r["delay_ms"]) / 1000.0
            source = int(r["source"])
            level_db = float(r["level_db"])
            rows.append((t_s, delay_s, source, level_db))
    rows.sort(key=lambda x: (x[0], x[2], x[1]))
    return rows


def sql_count_u_collisions(
    rows: list[tuple[float, float, int, float]],
    sign: int,
    delays_override: list[float] | None = None,
) -> int:
    """Count distinct collision clicks via an indexed SQLite in-memory self-join."""
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE c (id INTEGER PRIMARY KEY, t REAL, u REAL, s INTEGER)")
    if delays_override is None:
        con.executemany(
            "INSERT INTO c VALUES (?, ?, ?, ?)",
            [(i, r[0], r[0] + sign * r[1], r[2]) for i, r in enumerate(rows)],
        )
    else:
        con.executemany(
            "INSERT INTO c VALUES (?, ?, ?, ?)",
            [(i, r[0], r[0] + sign * d, r[2]) for i, (r, d) in enumerate(zip(rows, delays_override))],
        )
    con.execute("CREATE INDEX idx_u ON c(u)")
    # Use a slightly wider index window (0.00061) and exact IEEE-754 predicate (0.0006).
    n = con.execute(
        """
        SELECT COUNT(*) FROM c a
        WHERE EXISTS (
            SELECT 1 FROM c b
            WHERE b.u BETWEEN a.u - 0.00061 AND a.u + 0.00061
              AND b.s != a.s
              AND ABS(b.u - a.u) <= ?
              AND ABS(b.t - a.t) >= ?
              AND ABS(b.t - a.t) <= ?
        )
        """,
        (COLL_U_TOL, COLL_T_LO, COLL_T_HI),
    ).fetchone()[0]
    con.close()
    return int(n)


def sql_trailing_ghost_analysis(
    rows: list[tuple[float, float, int, float]],
    sign: int,
) -> dict[str, object]:
    """Identify trailing cross-pulse duplicate clicks and ghost sources via SQLite."""
    by_s_lv: dict[int, list[float]] = defaultdict(list)
    by_s_d: dict[int, list[float]] = defaultdict(list)
    by_s_n: Counter[int] = Counter()
    for t, d, s, lv in rows:
        by_s_lv[s].append(lv)
        by_s_d[s].append(d)
        by_s_n[s] += 1

    med_lv = {s: statistics.median(v) for s, v in by_s_lv.items()}
    med_d = {s: statistics.median(v) for s, v in by_s_d.items()}

    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE c (id INTEGER PRIMARY KEY, t REAL, u REAL, s INTEGER)")
    con.executemany(
        "INSERT INTO c VALUES (?, ?, ?, ?)",
        [(i, r[0], r[0] + sign * r[1], r[2]) for i, r in enumerate(rows)],
    )
    con.execute("CREATE INDEX idx_u ON c(u)")
    # Fetch all matched (trailing_click_id, trailing_src, leader_src, dt, du) pairs.
    raw_pairs = con.execute(
        """
        SELECT a.id, a.s, b.s, (a.t - b.t) AS dt, ABS(a.u - b.u) AS du
        FROM c a
        JOIN c b ON b.u BETWEEN a.u - 0.00081 AND a.u + 0.00081
        WHERE b.s != a.s
          AND ABS(a.u - b.u) <= ?
          AND (a.t - b.t) >= ?
          AND (a.t - b.t) <= ?
        """,
        (TRAIL_U_TOL, COLL_T_LO, COLL_T_HI),
    ).fetchall()
    con.close()

    trail_clicks_by_s: dict[int, set[int]] = defaultdict(set)
    # Distinct trailing click IDs per (ghost_src, leader_src)
    distinct_pair_clicks: dict[int, dict[int, set[int]]] = defaultdict(lambda: defaultdict(set))
    # Best (smallest du, tie smallest dt) lag per (click_id, leader_src) and overall per click_id
    best_lag_per_click_leader: dict[tuple[int, int], tuple[float, float]] = {}
    best_lag_per_click_any: dict[int, tuple[float, float, int]] = {}

    for aid, asrc, bsrc, dt, du in raw_pairs:
        trail_clicks_by_s[asrc].add(aid)
        distinct_pair_clicks[asrc][bsrc].add(aid)
        key = (aid, bsrc)
        prev = best_lag_per_click_leader.get(key)
        if prev is None or (du, dt) < prev:
            best_lag_per_click_leader[key] = (du, dt)
        prev_any = best_lag_per_click_any.get(aid)
        if prev_any is None or (du, dt, bsrc) < prev_any:
            best_lag_per_click_any[aid] = (du, dt, bsrc)

    g35_set: set[int] = set()
    g50_set: set[int] = set()
    g60_set: set[int] = set()
    primary_leaders: dict[int, int] = {}
    louder_50 = 0
    quieter_50 = 0
    src_med_lags_ms: list[float] = []
    all_ghost_click_lags_ms: list[float] = []
    ghost_dd_ms: list[float] = []

    for s, n in by_s_n.items():
        frac = len(trail_clicks_by_s[s]) / n
        if frac >= 0.35:
            g35_set.add(s)
        if frac >= 0.50:
            g50_set.add(s)
        if frac >= 0.60:
            g60_set.add(s)

    for s in sorted(g50_set):
        leader_map = distinct_pair_clicks[s]
        p = min(leader_map.items(), key=lambda kv: (-len(kv[1]), kv[0]))[0]
        primary_leaders[s] = p
        if med_lv[s] > med_lv[p]:
            louder_50 += 1
        else:
            quieter_50 += 1
        ghost_dd_ms.append(abs(med_d[s] - med_d[p]) * 1000.0)
        # Per-source median lag against primary leader p
        p_lags = [best_lag_per_click_leader[(aid, p)][1] * 1000.0 for aid in leader_map[p]]
        if p_lags:
            src_med_lags_ms.append(statistics.median(p_lags))
        # Click-level lags across all trailing clicks of ghost_50 source s (best overall leader click)
        for aid in trail_clicks_by_s[s]:
            all_ghost_click_lags_ms.append(best_lag_per_click_any[aid][1] * 1000.0)

    ghost_clicks_50 = sum(by_s_n[s] for s in g50_set)
    ghost_trail_clicks_50 = sum(len(trail_clicks_by_s[s]) for s in g50_set)

    return {
        "g35": len(g35_set),
        "g50": len(g50_set),
        "g60": len(g60_set),
        "g50_set": g50_set,
        "primary_leaders": primary_leaders,
        "ghost_clicks_50": ghost_clicks_50,
        "ghost_trail_clicks_50": ghost_trail_clicks_50,
        "louder_50": louder_50,
        "quieter_50": quieter_50,
        "med_lag_src_ms": statistics.median(src_med_lags_ms) if src_med_lags_ms else None,
        "med_lag_click_ms": (
            statistics.median(all_ghost_click_lags_ms) if all_ghost_click_lags_ms else None
        ),
        "med_dd_ms": statistics.median(ghost_dd_ms) if ghost_dd_ms else None,
    }


def sql_burst_overlaps(
    rows: list[tuple[float, float, int, float]],
    exclude_sources: set[int],
) -> tuple[int, int]:
    """Extract isolated short bursts and count distinct-direction overlaps via SQLite."""
    by_s: dict[int, list[tuple[float, float]]] = defaultdict(list)
    for t, d, s, _lv in rows:
        if s in exclude_sources:
            continue
        by_s[s].append((t, d * 1000.0))

    bursts: list[tuple[int, float, float, int, float]] = []
    bid = 0
    for s, items in by_s.items():
        start = 0
        n_items = len(items)
        for i in range(1, n_items + 1):
            if i == n_items or (items[i][0] - items[i - 1][0]) >= 1.0:
                seg = items[start:i]
                start = i
                k = len(seg)
                if 3 <= k <= 15:
                    dur = seg[-1][0] - seg[0][0]
                    if dur <= 2.0:
                        icis = [seg[m + 1][0] - seg[m][0] for m in range(k - 1)]
                        if (
                            min(icis) >= 0.02
                            and max(icis) <= 0.60
                            and statistics.median(icis) <= 0.35
                        ):
                            med_d_ms = statistics.median(x[1] for x in seg)
                            bursts.append((bid, seg[0][0], seg[-1][0], s, med_d_ms))
                            bid += 1

    if len(bursts) < 2:
        return len(bursts), 0

    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE b (id INTEGER PRIMARY KEY, t0 REAL, t1 REAL, s INTEGER, md REAL)")
    con.executemany("INSERT INTO b VALUES (?, ?, ?, ?, ?)", bursts)
    con.execute("CREATE INDEX idx_t0 ON b(t0)")
    # Since burst duration <= 2.0 s, any overlapping burst has b2.t0 in [b1.t0 - 2.0, b1.t1].
    # Use b1.id < b2.id for unordered pairs, with exact overlap check b1.t0 <= b2.t1 AND b2.t0 <= b1.t1.
    ov = con.execute(
        """
        SELECT COUNT(*)
        FROM b a
        JOIN b x
          ON x.t0 BETWEEN a.t0 - 2.0001 AND a.t1 + 0.0001
        WHERE a.id < x.id
          AND a.s != x.s
          AND a.t0 <= x.t1
          AND x.t0 <= a.t1
          AND ABS(a.md - x.md) >= 1.5
        """
    ).fetchone()[0]
    con.close()
    return len(bursts), int(ov)


def analyze_table(meta: TableMeta) -> tuple[TableResult, list[tuple[float, float, int, float]]]:
    """Compute all primary and burst metrics for a single click table."""
    rows = load_clicks(meta.path)
    by_s_d: dict[int, list[float]] = defaultdict(list)
    for _t, d, s, _lv in rows:
        by_s_d[s].append(d)
    srcs = sorted(by_s_d.keys())
    m_srcs = len(srcs)

    n_plus = sql_count_u_collisions(rows, +1)
    n_minus = sql_count_u_collisions(rows, -1)
    sign_dom = +1 if n_plus >= n_minus else -1
    ref = 0 if sign_dom == +1 else 1
    n_dom = max(n_plus, n_minus)
    n_opp = min(n_plus, n_minus)
    r_asym = n_dom / max(1, n_opp)

    # Source-preserving delay-rotation control (k = 1, 2, 3)
    if m_srcs <= 1:
        n_ctrl = 0.0
    else:
        med_d = {s: statistics.median(by_s_d[s]) for s in srcs}
        ctrl_counts: list[int] = []
        for k in (1, 2, 3):
            step = max(1, (k * m_srcs) // 4)
            rot_med = {srcs[idx]: med_d[srcs[(idx + step) % m_srcs]] for idx in range(m_srcs)}
            d_ctrl = [r[1] - med_d[r[2]] + rot_med[r[2]] for r in rows]
            ctrl_counts.append(sql_count_u_collisions(rows, sign_dom, delays_override=d_ctrl))
        n_ctrl = sum(ctrl_counts) / 3.0
    r_ctrl = n_dom / max(1.0, n_ctrl)

    dom_ghost = sql_trailing_ghost_analysis(rows, sign_dom)
    opp_ghost = sql_trailing_ghost_analysis(rows, -sign_dom)
    g50_set: set[int] = dom_ghost["g50_set"]  # type: ignore[assignment]
    leaders: dict[int, int] = dom_ghost["primary_leaders"]  # type: ignore[assignment]

    b_bef, ov_bef = sql_burst_overlaps(rows, set())
    b_aft, ov_aft = sql_burst_overlaps(rows, g50_set)

    res = TableResult(
        meta=meta,
        n_clicks=len(rows),
        n_sources=m_srcs,
        n_plus=n_plus,
        n_minus=n_minus,
        sign_dom=sign_dom,
        ref=ref,
        n_dom=n_dom,
        n_opp=n_opp,
        r_asym=r_asym,
        n_ctrl=n_ctrl,
        r_ctrl=r_ctrl,
        g35=int(dom_ghost["g35"]),  # type: ignore[arg-type]
        g50=int(dom_ghost["g50"]),  # type: ignore[arg-type]
        g60=int(dom_ghost["g60"]),  # type: ignore[arg-type]
        opp_g50=int(opp_ghost["g50"]),  # type: ignore[arg-type]
        ghost_clicks_50=int(dom_ghost["ghost_clicks_50"]),  # type: ignore[arg-type]
        ghost_trail_clicks_50=int(dom_ghost["ghost_trail_clicks_50"]),  # type: ignore[arg-type]
        louder_50=int(dom_ghost["louder_50"]),  # type: ignore[arg-type]
        quieter_50=int(dom_ghost["quieter_50"]),  # type: ignore[arg-type]
        med_ghost_lag_src_ms=dom_ghost["med_lag_src_ms"],  # type: ignore[arg-type]
        med_ghost_lag_click_ms=dom_ghost["med_lag_click_ms"],  # type: ignore[arg-type]
        med_ghost_dd_ms=dom_ghost["med_dd_ms"],  # type: ignore[arg-type]
        bursts_before=b_bef,
        bursts_after=b_aft,
        overlaps_before=ov_bef,
        overlaps_after=ov_aft,
        ghost_50_set=g50_set,
        primary_leaders=leaders,
    )
    return res, rows


def audit_w01_openings_clicks1_9(
    rows: list[tuple[float, float, int, float]],
    sign_dom: int,
    ghost_50: set[int],
) -> dict[str, int]:
    """Audit W01 openings strictly from clicks 1-9 (NEVER inspecting click 10+).

    NOTE on plan.md ambiguity: plan.md specifies SIL=0.6 s, min(gaps[:8]) >= 0.015-1e-8,
    max(gaps[:2]) <= 0.23+1e-7, pace in [0.030, 0.060] s, clean padding +/- 5 ms,
    without explicitly writing the formula for `pace`. Here we use the literal
    median(gaps[:8]) over the 8 gaps of clicks 1-9.
    """
    by_s: dict[int, list[tuple[float, float]]] = defaultdict(list)
    all_t: list[float] = []
    all_u: list[float] = []
    all_s: list[int] = []
    for t, d, s, _lv in rows:
        u = t + sign_dom * d
        by_s[s].append((t, u))
        all_t.append(t)
        all_u.append(u)
        all_s.append(s)

    total = 0
    orig_clean = 0
    own_in_g50 = 0
    not_clean_all_udom = 0
    not_clean_only_g50 = 0
    not_clean_nonghost_all_udom = 0
    not_clean_nonghost_only_g50 = 0
    clean_nonghost_after = 0

    for s, items in by_s.items():
        n_items = len(items)
        start = 0
        for i in range(1, n_items + 1):
            if i == n_items or (items[i][0] - items[i - 1][0]) >= SIL_W01:
                run_len = i - start
                if run_len >= 9:
                    # Strictly slice clicks 1-9 only; click 10+ is never accessed.
                    c9 = items[start : start + 9]
                    gaps = [c9[k + 1][0] - c9[k][0] for k in range(8)]
                    if (
                        min(gaps) >= W01_MIN_GAP
                        and max(gaps[:2]) <= W01_MAX_FIRST2
                    ):
                        pace = statistics.median(gaps)
                        if W01_PACE_LO <= pace <= W01_PACE_HI:
                            total += 1
                            in_g = s in ghost_50
                            if in_g:
                                own_in_g50 += 1
                            lo_t = c9[0][0] - W01_CLEAN_PAD
                            hi_t = c9[8][0] + W01_CLEAN_PAD
                            lo_idx = bisect.bisect_left(all_t, lo_t)
                            hi_idx = bisect.bisect_right(all_t, hi_t)
                            spoilers: list[tuple[float, int]] = []
                            for idx in range(lo_idx, hi_idx):
                                if all_s[idx] != s:
                                    spoilers.append((all_u[idx], all_s[idx]))
                            if not spoilers:
                                orig_clean += 1
                                if not in_g:
                                    clean_nonghost_after += 1
                            else:
                                c9_u = [x[1] for x in c9]
                                all_u_match = all(
                                    any(abs(su - ku) <= W01_UDOM_TOL for ku in c9_u)
                                    for su, _ss in spoilers
                                )
                                all_g50 = all(ss in ghost_50 for _su, ss in spoilers)
                                if all_u_match:
                                    not_clean_all_udom += 1
                                    if not in_g:
                                        not_clean_nonghost_all_udom += 1
                                if all_g50:
                                    not_clean_only_g50 += 1
                                    if not in_g:
                                        not_clean_nonghost_only_g50 += 1
                                if (not in_g) and all_g50:
                                    clean_nonghost_after += 1
                start = i

    return {
        "total": total,
        "orig_clean": orig_clean,
        "own_in_g50": own_in_g50,
        "not_clean_all_udom": not_clean_all_udom,
        "not_clean_only_g50": not_clean_only_g50,
        "not_clean_nonghost_all_udom": not_clean_nonghost_all_udom,
        "not_clean_nonghost_only_g50": not_clean_nonghost_only_g50,
        "clean_nonghost_after": clean_nonghost_after,
    }


def cross_pair_diagnostic(
    tape: str,
    rows_12: list[tuple[float, float, int, float]],
    g50_12: set[int],
    leaders_12: dict[int, int],
    rows_34: list[tuple[float, float, int, float]],
    g50_34: set[int],
    offset_ms: float,
    drift_ms_per_min: float,
) -> dict[str, object]:
    """Cross-pair 3-4 -> 1-2 multi-label split diagnostic using lines.csv 1-3 clock fit."""
    t12 = [r[0] for r in rows_12]
    s12 = [r[2] for r in rows_12]
    d12_by_s: dict[int, list[float]] = defaultdict(list)
    for _t, d, s, _lv in rows_12:
        d12_by_s[s].append(d * 1000.0)
    med_d12 = {s: statistics.median(v) for s, v in d12_by_s.items()}

    # Choose sign (+1 vs -1) by maximizing 3-4 clicks within 50 ms on uniform stride <= 2,000.
    t34_all = [r[0] for r in rows_34]
    stride = max(1, len(t34_all) // 2000)
    sample34 = t34_all[::stride][:2000]

    def count_within_50ms(sgn: int) -> int:
        hits = 0
        for t in sample34:
            ta = t + sgn * (offset_ms + drift_ms_per_min * (t / 60.0)) / 1000.0
            idx = bisect.bisect_left(t12, ta)
            ok = False
            if idx < len(t12) and abs(t12[idx] - ta) <= 0.050:
                ok = True
            elif idx > 0 and abs(t12[idx - 1] - ta) <= 0.050:
                ok = True
            if ok:
                hits += 1
        return hits

    hits_pos = count_within_50ms(+1)
    hits_neg = count_within_50ms(-1)
    sgn_clk = +1 if hits_pos >= hits_neg else -1

    s34_clicks: dict[int, list[float]] = defaultdict(list)
    for t, _d, s, _lv in rows_34:
        if s not in g50_34:
            s34_clicks[s].append(t)

    def collapse_once(src: int) -> int:
        return leaders_12[src] if src in g50_12 else src

    def collapse_chain(src: int) -> int:
        seen: set[int] = set()
        cur = src
        while cur in g50_12 and cur not in seen:
            seen.add(cur)
            cur = leaders_12[cur]
        return cur

    eligible_34 = 0
    kept = 0
    pure_before = 0
    pure_after_once = 0
    pure_after_chain = 0
    purities_before: list[float] = []
    purities_after_once: list[float] = []
    purities_after_chain: list[float] = []
    n_splits = 0
    n_ipi = 0
    n_refl = 0

    for s, ts in sorted(s34_clicks.items()):
        if len(ts) < 10:
            continue
        eligible_34 += 1
        tas = [t + sgn_clk * (offset_ms + drift_ms_per_min * (t / 60.0)) / 1000.0 for t in ts]
        bins: Counter[int] = Counter()
        for ta in tas:
            lo = bisect.bisect_left(t12, ta - 0.15)
            hi = bisect.bisect_right(t12, ta + 0.15)
            for j in range(lo, hi):
                lag = t12[j] - ta
                b = int(math.floor((lag + 0.15) / 0.002))
                bins[b] += 1
        if not bins:
            continue
        best_b = max(bins.items(), key=lambda kv: (kv[1], -kv[0]))[0]
        lag_mode = -0.15 + (best_b + 0.5) * 0.002

        labels: list[int] = []
        for ta in tas:
            target = ta + lag_mode
            idx = bisect.bisect_left(t12, target)
            best_j = -1
            best_diff = 1e9
            for cand in (idx - 1, idx):
                if 0 <= cand < len(t12):
                    diff = abs(t12[cand] - target)
                    if diff < best_diff:
                        best_diff = diff
                        best_j = cand
            if best_j >= 0 and best_diff <= 0.0025:
                labels.append(s12[best_j])

        if len(labels) / len(ts) >= 0.50:
            kept += 1
            cnt_bef = Counter(labels)
            cnt_once = Counter(collapse_once(x) for x in labels)
            cnt_chain = Counter(collapse_chain(x) for x in labels)

            top_bef = max(cnt_bef.values())
            top_once = max(cnt_once.values())
            top_chain = max(cnt_chain.values())
            purities_before.append(top_bef / len(labels))
            purities_after_once.append(top_once / len(labels))
            purities_after_chain.append(top_chain / len(labels))

            if len(cnt_bef) == 1:
                pure_before += 1
            if len(cnt_once) == 1:
                pure_after_once += 1
            if len(cnt_chain) == 1:
                pure_after_chain += 1

            ranked = sorted(cnt_bef.items(), key=lambda kv: (-kv[1], kv[0]))
            if len(ranked) >= 2 and ranked[1][1] >= 2:
                n_splits += 1
                dd = abs(med_d12[ranked[0][0]] - med_d12[ranked[1][0]])
                if 3.0 <= dd <= 10.0:
                    n_ipi += 1
                elif 10.0 < dd <= 25.0:
                    n_refl += 1

    return {
        "tape": tape,
        "offset_ms": offset_ms,
        "drift_ms_per_min": drift_ms_per_min,
        "hits_pos": hits_pos,
        "hits_neg": hits_neg,
        "sgn_clk": sgn_clk,
        "eligible_34": eligible_34,
        "kept": kept,
        "pure_before": pure_before,
        "pure_after_once": pure_after_once,
        "pure_after_chain": pure_after_chain,
        "mean_purity_before": statistics.mean(purities_before) if purities_before else 0.0,
        "mean_purity_after_once": (
            statistics.mean(purities_after_once) if purities_after_once else 0.0
        ),
        "mean_purity_after_chain": (
            statistics.mean(purities_after_chain) if purities_after_chain else 0.0
        ),
        "n_splits": n_splits,
        "n_ipi": n_ipi,
        "n_refl": n_refl,
        "n_3_25": n_ipi + n_refl,
    }


def pool_date_metrics(results: Iterable[TableResult]) -> list[dict[str, object]]:
    """Pool counts by tape date across a stratum of TableResults."""
    by_date: dict[str, list[TableResult]] = defaultdict(list)
    for r in results:
        by_date[r.meta.date].append(r)

    out: list[dict[str, object]] = []
    for date in sorted(by_date.keys()):
        trs = by_date[date]
        n_clicks = sum(r.n_clicks for r in trs)
        n_sources = sum(r.n_sources for r in trs)
        n_dom = sum(r.n_dom for r in trs)
        n_opp = sum(r.n_opp for r in trs)
        n_ctrl = sum(r.n_ctrl for r in trs)
        r_asym = n_dom / max(1, n_opp)
        r_ctrl = n_dom / max(1.0, n_ctrl)
        g35 = sum(r.g35 for r in trs)
        g50 = sum(r.g50 for r in trs)
        g60 = sum(r.g60 for r in trs)
        opp_g50 = sum(r.opp_g50 for r in trs)
        gclicks = sum(r.ghost_clicks_50 for r in trs)
        louder = sum(r.louder_50 for r in trs)
        quieter = sum(r.quieter_50 for r in trs)
        ov_bef = sum(r.overlaps_before for r in trs)
        ov_aft = sum(r.overlaps_after for r in trs)
        out.append(
            {
                "date": date,
                "tables": [r.meta.name for r in trs],
                "n_tables": len(trs),
                "n_clicks": n_clicks,
                "n_sources": n_sources,
                "n_dom": n_dom,
                "n_opp": n_opp,
                "r_asym": r_asym,
                "n_ctrl": n_ctrl,
                "r_ctrl": r_ctrl,
                "g35": g35,
                "g50": g50,
                "g60": g60,
                "ghost_share": g50 / n_sources if n_sources else 0.0,
                "opp_g50": opp_g50,
                "opp_share": opp_g50 / n_sources if n_sources else 0.0,
                "g50_vs_opp": g50 / max(1, opp_g50),
                "ghost_clicks_50": gclicks,
                "ghost_click_share": gclicks / n_clicks if n_clicks else 0.0,
                "louder_50": louder,
                "quieter_50": quieter,
                "louder_share": louder / g50 if g50 else 0.0,
                "ov_bef": ov_bef,
                "ov_aft": ov_aft,
            }
        )
    return out


def fmt_opt(val: float | None, fmt: str = ".2f") -> str:
    return "n/a" if val is None else format(val, fmt)


def print_table_section(title: str, results: list[TableResult]) -> None:
    print(f"\n=== {title} ({len(results)} tables) ===")
    hdr = (
        f"{'table':<20} {'date':<10} {'clicks':>7} {'srcs':>5} {'ref':>3} "
        f"{'N+':>6} {'N-':>6} {'Rasym':>7} {'Nctrl':>7} {'Rctrl':>6} "
        f"{'g35':>4} {'g50':>4} {'g50%':>6} {'g60':>4} {'opp50':>5} "
        f"{'gclk50':>7} {'gclk%':>6} {'loud':>4} {'quiet':>5} {'loud%':>6} "
        f"{'lagS_ms':>7} {'lagC_ms':>7} {'dd_ms':>6}"
    )
    print(hdr)
    print("-" * len(hdr))
    for r in results:
        g50_pct = 100.0 * r.g50 / r.n_sources if r.n_sources else 0.0
        gclk_pct = 100.0 * r.ghost_clicks_50 / r.n_clicks if r.n_clicks else 0.0
        loud_pct = 100.0 * r.louder_50 / r.g50 if r.g50 else 0.0
        print(
            f"{r.meta.name:<20} {r.meta.date:<10} {r.n_clicks:>7d} {r.n_sources:>5d} {r.ref:>3d} "
            f"{r.n_plus:>6d} {r.n_minus:>6d} {r.r_asym:>6.1f}x {r.n_ctrl:>7.1f} {r.r_ctrl:>5.1f}x "
            f"{r.g35:>4d} {r.g50:>4d} {g50_pct:>5.1f}% {r.g60:>4d} {r.opp_g50:>5d} "
            f"{r.ghost_clicks_50:>7d} {gclk_pct:>5.1f}% {r.louder_50:>4d} {r.quieter_50:>5d} "
            f"{loud_pct:>5.1f}% {fmt_opt(r.med_ghost_lag_src_ms):>7} "
            f"{fmt_opt(r.med_ghost_lag_click_ms):>7} {fmt_opt(r.med_ghost_dd_ms):>6}"
        )


def print_date_section(title: str, results: list[TableResult]) -> list[dict[str, object]]:
    dates = pool_date_metrics(results)
    print(f"\n=== {title} ({len(dates)} dates, {len(results)} tables) ===")
    hdr = (
        f"{'date':<10} {'tbls':>4} {'srcs':>6} {'Ndom':>7} {'Nopp':>6} {'Rasym':>7} "
        f"{'Nctrl':>7} {'Rctrl':>6} {'g50':>5} {'g50%':>6} {'opp50':>5} {'opp%':>6} "
        f"{'g/opp':>7} {'gclk50':>7} {'gclk%':>6} {'loud':>5} {'quiet':>5} {'loud%':>6}"
    )
    print(hdr)
    print("-" * len(hdr))
    for d in dates:
        print(
            f"{d['date']:<10} {d['n_tables']:>4d} {d['n_sources']:>6d} {d['n_dom']:>7d} "
            f"{d['n_opp']:>6d} {d['r_asym']:>6.1f}x {d['n_ctrl']:>7.1f} {d['r_ctrl']:>5.1f}x "
            f"{d['g50']:>5d} {100.0 * d['ghost_share']:>5.1f}% {d['opp_g50']:>5d} "
            f"{100.0 * d['opp_share']:>5.2f}% {d['g50_vs_opp']:>6.1f}x "
            f"{d['ghost_clicks_50']:>7d} {100.0 * d['ghost_click_share']:>5.1f}% "
            f"{d['louder_50']:>5d} {d['quieter_50']:>5d} {100.0 * d['louder_share']:>5.1f}%"
        )
    # Pooled line
    tot_clicks = sum(r.n_clicks for r in results)
    tot_srcs = sum(r.n_sources for r in results)
    tot_dom = sum(r.n_dom for r in results)
    tot_opp = sum(r.n_opp for r in results)
    tot_ctrl = sum(r.n_ctrl for r in results)
    tot_g35 = sum(r.g35 for r in results)
    tot_g50 = sum(r.g50 for r in results)
    tot_g60 = sum(r.g60 for r in results)
    tot_opp50 = sum(r.opp_g50 for r in results)
    tot_gclk = sum(r.ghost_clicks_50 for r in results)
    tot_loud = sum(r.louder_50 for r in results)
    tot_quiet = sum(r.quieter_50 for r in results)
    print("-" * len(hdr))
    print(
        f"{'POOLED':<10} {len(results):>4d} {tot_srcs:>6d} {tot_dom:>7d} {tot_opp:>6d} "
        f"{tot_dom / max(1, tot_opp):>6.1f}x {tot_ctrl:>7.1f} {tot_dom / max(1.0, tot_ctrl):>5.1f}x "
        f"{tot_g50:>5d} {100.0 * tot_g50 / max(1, tot_srcs):>5.1f}% {tot_opp50:>5d} "
        f"{100.0 * tot_opp50 / max(1, tot_srcs):>5.2f}% {tot_g50 / max(1, tot_opp50):>6.1f}x "
        f"{tot_gclk:>7d} {100.0 * tot_gclk / max(1, tot_clicks):>5.1f}% "
        f"{tot_loud:>5d} {tot_quiet:>5d} {100.0 * tot_loud / max(1, tot_g50):>5.1f}%"
    )
    print(f"  Pooled sensitivity thresholds: g35={tot_g35}, g50={tot_g50}, g60={tot_g60}")
    return dates


def evaluate_frozen_verdict(
    scoring_trusted: list[TableResult],
    scoring_dates: list[dict[str, object]],
    label: str = "Primary Scoring trusted=yes (12 tables, 5 dates)",
) -> None:
    print(f"\n=== Frozen 3-Criterion Verdict: {label} ===")
    tbl_pass = sum(1 for r in scoring_trusted if r.r_asym >= 3.0 and r.r_ctrl >= 2.0)
    date_pass_c1 = sum(1 for d in scoring_dates if d["r_asym"] >= 3.0 and d["r_ctrl"] >= 2.0)
    c1 = (tbl_pass >= 10) and (date_pass_c1 == len(scoring_dates))

    date_gshares = [float(d["ghost_share"]) for d in scoring_dates]
    med_gshare = statistics.median(date_gshares)
    date_pass_c2 = sum(
        1 for d in scoring_dates if int(d["g50"]) >= 5 * max(1, int(d["opp_g50"]))
    )
    c2 = (med_gshare >= 0.10) and (date_pass_c2 == len(scoring_dates))

    tot_loud = sum(r.louder_50 for r in scoring_trusted)
    tot_g50 = sum(r.g50 for r in scoring_trusted)
    loud_share = tot_loud / tot_g50 if tot_g50 else 0.0
    c3 = loud_share >= 0.10

    overall = "CONFIRMED" if (c1 and c2 and c3) else "FAILED"
    print(
        f"  Criterion 1 (Rasym>=3.0 & Rctrl>=2.0 on >=10/12 tables & 5/5 dates): "
        f"tables={tbl_pass}/{len(scoring_trusted)}, dates={date_pass_c1}/{len(scoring_dates)} "
        f"-> {'PASS' if c1 else 'FAIL'}"
    )
    print(
        f"  Criterion 2 (median date g50%>=10.0% & g50>=5*max(1,opp) on 5/5 dates): "
        f"median={100.0 * med_gshare:.2f}%, dates={date_pass_c2}/{len(scoring_dates)} "
        f"-> {'PASS' if c2 else 'FAIL'}"
    )
    print(
        f"  Criterion 3 (pooled louder-trailer share >=10.0%): "
        f"{tot_loud}/{tot_g50} ({100.0 * loud_share:.2f}%) "
        f"-> {'PASS' if c3 else 'FAIL'}"
    )
    print(f"  OVERALL VERDICT: {overall}")


def main() -> int:
    ap = argparse.ArgumentParser(description="Independent blind recount for PR #2952.")
    ap.add_argument("masters_dir", type=Path, help="Path to Watkins masters directory")
    ap.add_argument(
        "--verify-hashes",
        type=Path,
        default=None,
        help="Optional path to inputs.sha256 for SHA-256 and Git blob OID verification",
    )
    ap.add_argument(
        "--role",
        choices=("all", "development", "scoring"),
        default="all",
        help="Filter tapes by role (default: all)",
    )
    args = ap.parse_args()

    print("Independent Blind Recount — Watkins Cross-Pulse Ghost Audit (PR #2952)")
    print(f"Masters directory: {args.masters_dir.name}")
    if args.verify_hashes is not None:
        n_checked = verify_pinned_hashes(args.masters_dir, args.verify_hashes)
        print(f"Hash verification: PASS ({n_checked} files verified, SHA-256 + Git blob OID)")

    tables, lines_13 = load_metadata(args.masters_dir)
    if args.role != "all":
        tables = [t for t in tables if t.role == args.role]

    results_by_name: dict[str, TableResult] = {}
    rows_by_name: dict[str, list[tuple[float, float, int, float]]] = {}
    all_results: list[TableResult] = []
    for meta in tables:
        res, rows = analyze_table(meta)
        results_by_name[meta.name] = res
        rows_by_name[meta.name] = rows
        all_results.append(res)

    dev_trusted = [r for r in all_results if r.meta.role == "development" and r.meta.trusted]
    dev_untrusted = [r for r in all_results if r.meta.role == "development" and not r.meta.trusted]
    scr_trusted = [
        r for r in all_results
        if r.meta.role == "scoring" and r.meta.trusted and not r.meta.is_sensitivity
    ]
    scr_untrusted = [
        r for r in all_results
        if r.meta.role == "scoring" and not r.meta.trusted and not r.meta.is_sensitivity
    ]
    scr_sens = [r for r in all_results if r.meta.is_sensitivity]

    if dev_trusted or dev_untrusted:
        print_table_section("Development trusted=yes", dev_trusted)
        if dev_untrusted:
            print_table_section("Development trusted=no", dev_untrusted)
        print_date_section("Date-Level Summary: Development trusted=yes", dev_trusted)

    if scr_trusted or scr_untrusted or scr_sens:
        print_table_section("Scoring trusted=yes (primary)", scr_trusted)
        if scr_sens:
            print_table_section("Scoring sensitivity variant (reported separately)", scr_sens)
        if scr_untrusted:
            print_table_section("Scoring trusted=no (secondary)", scr_untrusted)
        scr_dates = print_date_section("Date-Level Summary: Scoring trusted=yes", scr_trusted)
        evaluate_frozen_verdict(scr_trusted, scr_dates)
        if scr_sens:
            alt_trusted = [
                results_by_name["81019_23_corrected"] if r.meta.name == "81019_23" else r
                for r in scr_trusted
            ]
            alt_dates = pool_date_metrics(alt_trusted)
            evaluate_frozen_verdict(
                alt_trusted,
                alt_dates,
                label="Sensitivity: Scoring trusted=yes with 81019_23_corrected",
            )
        if scr_untrusted:
            print_date_section("Date-Level Summary: Scoring trusted=no", scr_untrusted)

    # Secondary Diagnostic 1: W01 clicks 1-9 openings (counted tables only; strictly clicks 1-9!)
    counted_results = [r for r in all_results if r.meta.counted]
    print(f"\n=== Secondary Diagnostic 1: W01 Clicks 1-9 Openings Audit ({len(counted_results)} counted tables) ===")
    print("(NOTE: Strictly clicks 1-9 only; click 10+ is never inspected. Using pace = median(gaps[:8]).)")
    whdr = (
        f"{'table':<20} {'role':<11} {'trust':<5} {'open':>5} {'clean':>5} "
        f"{'ownG50':>6} {'spUdom':>6} {'spG50':>5} {'spU_ng':>6} {'spG_ng':>6} {'clnAft':>6}"
    )
    print(whdr)
    print("-" * len(whdr))
    w01_stratum: dict[str, Counter[str]] = defaultdict(Counter)
    for r in counted_results:
        w = audit_w01_openings_clicks1_9(rows_by_name[r.meta.name], r.sign_dom, r.ghost_50_set)
        print(
            f"{r.meta.name:<20} {r.meta.role:<11} {'yes' if r.meta.trusted else 'no':<5} "
            f"{w['total']:>5d} {w['orig_clean']:>5d} {w['own_in_g50']:>6d} "
            f"{w['not_clean_all_udom']:>6d} {w['not_clean_only_g50']:>5d} "
            f"{w['not_clean_nonghost_all_udom']:>6d} {w['not_clean_nonghost_only_g50']:>6d} "
            f"{w['clean_nonghost_after']:>6d}"
        )
        if not r.meta.is_sensitivity:
            key = f"{r.meta.role}_{'trusted' if r.meta.trusted else 'untrusted'}"
            for k, v in w.items():
                w01_stratum[key][k] += v
    print("-" * len(whdr))
    for key in sorted(w01_stratum.keys()):
        w = w01_stratum[key]
        print(
            f"{'SUM:' + key:<20} {'':<11} {'':<5} "
            f"{w['total']:>5d} {w['orig_clean']:>5d} {w['own_in_g50']:>6d} "
            f"{w['not_clean_all_udom']:>6d} {w['not_clean_only_g50']:>5d} "
            f"{w['not_clean_nonghost_all_udom']:>6d} {w['not_clean_nonghost_only_g50']:>6d} "
            f"{w['clean_nonghost_after']:>6d}"
        )

    # Secondary Diagnostic 2: Simultaneous distinct-direction burst overlaps
    print(f"\n=== Secondary Diagnostic 2: Simultaneous Distinct-Direction Short-Burst Overlaps ({len(all_results)} tables) ===")
    bhdr = (
        f"{'table':<20} {'role':<11} {'trust':<5} {'b_bef':>6} {'b_aft':>6} "
        f"{'ov_bef':>7} {'ov_aft':>7} {'delta':>7} {'pct':>7}"
    )
    print(bhdr)
    print("-" * len(bhdr))
    for r in all_results:
        delta = r.overlaps_after - r.overlaps_before
        pct = (100.0 * delta / r.overlaps_before) if r.overlaps_before else 0.0
        print(
            f"{r.meta.name:<20} {r.meta.role:<11} {'yes' if r.meta.trusted else 'no':<5} "
            f"{r.bursts_before:>6d} {r.bursts_after:>6d} "
            f"{r.overlaps_before:>7d} {r.overlaps_after:>7d} {delta:>+7d} {pct:>+6.1f}%"
        )
    print("-" * len(bhdr))
    for sname, subset in [
        ("dev_trusted", dev_trusted),
        ("dev_untrusted", dev_untrusted),
        ("scoring_trusted", scr_trusted),
        ("scoring_untrusted", scr_untrusted),
        ("all_primary_31", [r for r in all_results if not r.meta.is_sensitivity]),
    ]:
        if not subset:
            continue
        bb = sum(r.bursts_before for r in subset)
        ba = sum(r.bursts_after for r in subset)
        ob = sum(r.overlaps_before for r in subset)
        oa = sum(r.overlaps_after for r in subset)
        dlt = oa - ob
        pct = (100.0 * dlt / ob) if ob else 0.0
        print(
            f"{'SUM:' + sname:<20} {'':<11} {'':<5} "
            f"{bb:>6d} {ba:>6d} {ob:>7d} {oa:>7d} {dlt:>+7d} {pct:>+6.1f}%"
        )

    # Secondary Diagnostic 3: Cross-pair multi-label split diagnostic
    print("\n=== Secondary Diagnostic 3: Cross-Pair Multi-Label Split Diagnostic (90040, 83022, 84015) ===")
    for tape in ("90040", "83022", "84015"):
        t12_name = f"{tape}_12"
        t34_name = f"{tape}_34"
        if t12_name not in results_by_name or t34_name not in results_by_name:
            continue
        off_ms, drift = lines_13[tape]
        cp = cross_pair_diagnostic(
            tape=tape,
            rows_12=rows_by_name[t12_name],
            g50_12=results_by_name[t12_name].ghost_50_set,
            leaders_12=results_by_name[t12_name].primary_leaders,
            rows_34=rows_by_name[t34_name],
            g50_34=results_by_name[t34_name].ghost_50_set,
            offset_ms=off_ms,
            drift_ms_per_min=drift,
        )
        kept = int(cp["kept"])  # type: ignore[arg-type]
        splits = int(cp["n_splits"])  # type: ignore[arg-type]
        pb = int(cp["pure_before"])  # type: ignore[arg-type]
        po = int(cp["pure_after_once"])  # type: ignore[arg-type]
        pc = int(cp["pure_after_chain"])  # type: ignore[arg-type]
        n_ipi = int(cp["n_ipi"])  # type: ignore[arg-type]
        n_refl = int(cp["n_refl"])  # type: ignore[arg-type]
        n_3_25 = int(cp["n_3_25"])  # type: ignore[arg-type]
        print(
            f"  tape={tape} (1-3 fit: off={off_ms:+.1f}ms, drift={drift:+.1f}ms/min, "
            f"sgn={cp['sgn_clk']:+d} [{cp['hits_pos']} vs {cp['hits_neg']}]):"
        )
        print(
            f"    3-4 eligible (>=10 clicks, non-g50): {cp['eligible_34']}, kept (>=50% @2.5ms): {kept}"
        )
        print(
            f"    100%-pure before: {pb}/{kept} ({100.0 * pb / max(1, kept):.1f}%), "
            f"after (1-step collapse): {po}/{kept} ({100.0 * po / max(1, kept):.1f}%), "
            f"after (chain collapse): {pc}/{kept} ({100.0 * pc / max(1, kept):.1f}%)"
        )
        print(
            f"    mean purity before: {100.0 * float(cp['mean_purity_before']):.2f}%, "
            f"after (1-step): {100.0 * float(cp['mean_purity_after_once']):.2f}%, "
            f"after (chain): {100.0 * float(cp['mean_purity_after_chain']):.2f}%"
        )
        print(
            f"    multi-label splits (2nd label >=2 clicks): {splits}; "
            f"|Delta d_12| in 3-10ms: {n_ipi} ({100.0 * n_ipi / max(1, splits):.1f}%), "
            f"10-25ms: {n_refl} ({100.0 * n_refl / max(1, splits):.1f}%), "
            f"3-25ms total: {n_3_25}/{splits} ({100.0 * n_3_25 / max(1, splits):.1f}%)"
        )

    return 0


if __name__ == "__main__":
    sys.exit(main())
