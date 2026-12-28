"""Pre-registered audit of cross-pulse duplicate ("ghost") sources in PR #2762 Watkins master click tables.

Pure Python 3.10+ standard library (zero third-party packages).
NEVER evaluates clicks past click 9 for W01 and NEVER scores W01 or any listener hypothesis.

Usage:
  python3 -I audit.py <WATKINS_MASTERS_DIR> [--role development|scoring|all] [--verify-hashes inputs.sha256]

Where <WATKINS_MASTERS_DIR> contains:
  tapes.csv, clicks.csv, lines.csv, and clicks/<TABLE>.csv.gz
  from @ponikarovskii PR #2762 (commit 9a224fa134aab37dd9d3e5de34f42d7fa4485183).
"""
from __future__ import annotations

import argparse
import bisect
import csv
import gzip
import hashlib
import math
import sys
from collections import defaultdict
from pathlib import Path
from statistics import median

# Frozen constants (all specified in plan.md before opening any scoring table)
LAG_MIN_S = 0.002       # 2.0 ms minimum separation in reference-channel time
LAG_MAX_S = 0.060       # 60.0 ms maximum separation (matches separate.py ECHO = 0.060)
U_TOL_COLL_S = 0.0006   # 0.6 ms non-reference-channel arrival collision tolerance (matches drop_echoes 0.6 ms)
U_TOL_GHOST_S = 0.0008  # 0.8 ms non-reference-channel tolerance for ghost-source attribution
GHOST_PRIMARY_FRAC = 0.50
GHOST_SENS_FRACS = (0.35, 0.50, 0.60)
CTRL_SHIFTS = (1, 2, 3)  # deterministic source-level median-delay rotation fractions k/4

# Frozen W01 opening check constants (clicks 1-9 ONLY, copied verbatim from #2762 separate.py & gate.py)
W01_SIL_S = 0.6
W01_MIN_GAP_S = 0.015
W01_MAX_FIRST2_S = 0.23
W01_PACE_MIN_S = 0.030
W01_PACE_MAX_S = 0.060
W01_CLEAN_PAD_S = 0.005
W01_SELF_U_TOL_S = 0.0010

# Frozen isolated burst-overlap constants (secondary downstream contamination metric)
BURST_SIL_S = 1.0
BURST_MIN_CLICKS = 3
BURST_MAX_CLICKS = 15
BURST_MAX_DUR_S = 2.0
BURST_MAX_ICI_S = 0.60
BURST_MAX_MED_ICI_S = 0.35
BURST_MIN_ICI_S = 0.02
OVERLAP_MIN_DD_MS = 1.5

# Frozen cross-pair split diagnostic constants (one-clock / steady-drift pairs)
XPAIR_MIN_CLICKS = 10
XPAIR_LAG_SEARCH_S = 0.15
XPAIR_BIN_S = 0.002
XPAIR_CLICK_TOL_S = 0.0025
XPAIR_MIN_MATCH_FRAC = 0.50

# Frozen primary pass/fail thresholds (evaluated ONLY on trusted=yes scoring tables/dates)
MIN_ASYM_RATIO = 3.0
MIN_CTRL_RATIO = 2.0
MIN_PASS_TABLES = 10     # out of 12 trusted scoring tables
MIN_PASS_DATES = 5       # out of 5 trusted scoring dates
MIN_MED_DATE_GHOST = 0.10
MIN_PLACEBO_MULT = 5.0
MIN_LOUDER_SHARE = 0.10


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_hashes(base_dir: Path, hash_file: Path, allowed_tables: set[str] | None = None) -> None:
    checked = 0
    with open(hash_file, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split()
            expected_sha = parts[0]
            rel_path = parts[-1]
            # rel_path is like experiments/watkins-masters/clicks/90040_34.csv.gz or clicks/90040_34.csv.gz
            prefix = "experiments/watkins-masters/"
            sub_rel = rel_path[len(prefix):] if rel_path.startswith(prefix) else rel_path
            if allowed_tables is not None and sub_rel.startswith("clicks/"):
                tname = Path(sub_rel).name.replace(".csv.gz", "")
                if tname not in allowed_tables:
                    continue
            fpath = base_dir / sub_rel
            if not fpath.exists():
                if sub_rel == "separate.py":
                    continue  # optional during click-table-only replay
                raise FileNotFoundError(f"Missing pinned input file: {fpath}")
            got = sha256_file(fpath)
            if got != expected_sha:
                raise ValueError(f"SHA-256 mismatch for {sub_rel}: expected {expected_sha}, got {got}")
            checked += 1
    print(f"Verified SHA-256 checksums for {checked} pinned input files.")


def load_table(gz_path: Path):
    rows: list[tuple[float, float, int, float]] = []
    with gzip.open(gz_path, "rt", encoding="utf-8") as f:
        r = csv.DictReader(f)
        for row in r:
            rows.append((
                float(row["t_s"]),
                float(row["delay_ms"]) / 1000.0,
                int(row["source"]),
                float(row["level_db"]),
            ))
    rows.sort(key=lambda x: (x[0], x[2], x[1]))
    t_list = [x[0] for x in rows]
    d_list = [x[1] for x in rows]
    s_list = [x[2] for x in rows]
    l_list = [x[3] for x in rows]
    return t_list, d_list, s_list, l_list


def count_u_collisions(t: list[float], d: list[float], s: list[int], sign: int, u_tol: float) -> int:
    """Count distinct clicks having >=1 click from a different source within u_tol on u = t + sign*d
    and within [LAG_MIN_S, LAG_MAX_S] in reference-channel time t."""
    n = len(t)
    if n == 0:
        return 0
    u = [t[i] + sign * d[i] for i in range(n)]
    order = sorted(range(n), key=u.__getitem__)
    hit = [False] * n
    right = 0
    for a in range(n):
        ia = order[a]
        ua = u[ia]
        ta = t[ia]
        sa = s[ia]
        while right < n and u[order[right]] - ua <= u_tol:
            right += 1
        for b in range(a + 1, right):
            ib = order[b]
            if s[ib] != sa:
                dt = abs(t[ib] - ta)
                if LAG_MIN_S <= dt <= LAG_MAX_S:
                    hit[ia] = True
                    hit[ib] = True
    return sum(hit)


def rotated_delays(d: list[float], s: list[int], shift_k: int) -> list[float]:
    """Deterministic source-preserving delay rotation control.
    Preserves exact click times, exact source grouping, exact within-source delay jitter,
    and the exact multiset of source median delays, while breaking cross-source pairing."""
    by_s: dict[int, list[float]] = defaultdict(list)
    for di, si in zip(d, s):
        by_s[si].append(di)
    sids = sorted(by_s.keys())
    m = len(sids)
    if m <= 1:
        return list(d)
    meds = {si: median(by_s[si]) for si in sids}
    step = max(1, (shift_k * m) // 4)
    rot_med = {sids[idx]: meds[sids[(idx + step) % m]] for idx in range(m)}
    return [di - meds[si] + rot_med[si] for di, si in zip(d, s)]


def analyze_ghosts(t: list[float], d: list[float], s: list[int], lvl: list[float], sign: int):
    """Identify trailing cross-pulse duplicate clicks and ghost sources for a given sign (+1 or -1)."""
    n = len(t)
    u = [t[i] + sign * d[i] for i in range(n)]
    order = sorted(range(n), key=u.__getitem__)
    # For each click index i, record all leading partner sources j with t[i] - t[j] in [LAG_MIN_S, LAG_MAX_S]
    trail_partners: dict[int, set[int]] = defaultdict(set)
    trail_lags_ms: dict[int, list[float]] = defaultdict(list)
    right = 0
    for a in range(n):
        ia = order[a]
        ua = u[ia]
        ta = t[ia]
        sa = s[ia]
        while right < n and u[order[right]] - ua <= U_TOL_GHOST_S:
            right += 1
        for b in range(a + 1, right):
            ib = order[b]
            sb = s[ib]
            if sb == sa:
                continue
            dt = t[ib] - ta
            if LAG_MIN_S <= dt <= LAG_MAX_S:
                trail_partners[ib].add(sa)
                trail_lags_ms[ib].append(dt * 1000.0)
            elif LAG_MIN_S <= -dt <= LAG_MAX_S:
                trail_partners[ia].add(sb)
                trail_lags_ms[ia].append(-dt * 1000.0)

    src_clicks: dict[int, list[int]] = defaultdict(list)
    for i, si in enumerate(s):
        src_clicks[si].append(i)
    src_med_lvl = {si: median(lvl[i] for i in idxs) for si, idxs in src_clicks.items()}

    src_trail_frac: dict[int, float] = {}
    src_primary_leader: dict[int, int | None] = {}
    src_med_lag_ms: dict[int, float] = {}
    for si, idxs in src_clicks.items():
        trailed = [i for i in idxs if i in trail_partners]
        src_trail_frac[si] = len(trailed) / len(idxs)
        if trailed:
            votes: dict[int, int] = defaultdict(int)
            lags: list[float] = []
            for i in trailed:
                for p in trail_partners[i]:
                    votes[p] += 1
                lags.extend(trail_lags_ms[i])
            # deterministic tie-break: highest vote count, then smallest source ID
            best_leader = min(votes.keys(), key=lambda p: (-votes[p], p))
            src_primary_leader[si] = best_leader
            src_med_lag_ms[si] = median(lags)
        else:
            src_primary_leader[si] = None

    ghost_sets = {
        thr: {si for si, fr in src_trail_frac.items() if fr >= thr}
        for thr in GHOST_SENS_FRACS
    }
    g50 = ghost_sets[GHOST_PRIMARY_FRAC]
    louder = 0
    quieter = 0
    lags50 = []
    for si in g50:
        p = src_primary_leader[si]
        assert p is not None
        if src_med_lvl[si] > src_med_lvl[p]:
            louder += 1
        else:
            quieter += 1
        lags50.append(src_med_lag_ms[si])

    ghost_clicks_50 = sum(len(src_clicks[si]) for si in g50)
    return dict(
        u=u,
        n_sources=len(src_clicks),
        ghost_sets=ghost_sets,
        ghost_clicks_50=ghost_clicks_50,
        louder_50=louder,
        quieter_50=quieter,
        lags_50=lags50,
        src_primary_leader=src_primary_leader,
        src_clicks=src_clicks,
    )


def w01_opening_rule(gaps: list[float]) -> bool:
    """Verbatim W01 clicks 1-9 opening rule from #2762 separate.py. Never reads click 10+."""
    if len(gaps) < 8 or min(gaps[:8]) < W01_MIN_GAP_S - 1e-8 or max(gaps[:2]) > W01_MAX_FIRST2_S + 1e-7:
        return False
    k = 1 if gaps[1] > gaps[0] else 0
    pace = median(gaps[k + 1:k + 7] if gaps[k] >= 0.1 - 1e-10 else gaps[:6])
    return W01_PACE_MIN_S <= pace <= W01_PACE_MAX_S


def audit_w01_openings_clicks1_to_9(t: list[float], s: list[int], u_dom: list[float], g50: set[int]):
    """Audit clicks 1-9 openings ONLY (never reads or evaluates clicks >= 10)."""
    by_s: dict[int, list[int]] = defaultdict(list)
    for i, si in enumerate(s):
        by_s[si].append(i)

    # Sort all click times once for binary-search window lookup
    n = len(t)
    t_ord = sorted(range(n), key=t.__getitem__)
    t_sorted = [t[i] for i in t_ord]

    total = 0
    clean_orig = 0
    self_ghost = 0
    clean_self_ghost = 0
    spoiled_only_self_u = 0
    spoiled_only_g50 = 0
    clean_after_drop_g50 = 0

    for si, idxs in by_s.items():
        # Split into runs at W01_SIL_S = 0.6 s
        run_start = 0
        for k in range(1, len(idxs) + 1):
            if k == len(idxs) or (t[idxs[k]] - t[idxs[k - 1]] >= W01_SIL_S):
                run = idxs[run_start:k]
                run_start = k
                if len(run) < 9:
                    continue
                first9 = run[:9]  # STRICTLY clicks 1-9 only!
                gaps8 = [t[first9[m + 1]] - t[first9[m]] for m in range(8)]
                if not w01_opening_rule(gaps8):
                    continue
                total += 1
                t0 = t[first9[0]]
                t8 = t[first9[8]]
                lo = bisect.bisect_left(t_sorted, t0 - W01_CLEAN_PAD_S)
                hi = bisect.bisect_right(t_sorted, t8 + W01_CLEAN_PAD_S)
                spoilers = [t_ord[pos] for pos in range(lo, hi) if s[t_ord[pos]] != si]
                is_clean = len(spoilers) == 0
                is_g = si in g50
                if is_clean:
                    clean_orig += 1
                    if is_g:
                        clean_self_ghost += 1
                if is_g:
                    self_ghost += 1
                if not is_clean:
                    u_self = [u_dom[idx] for idx in first9]
                    if all(min(abs(u_dom[sp] - us) for us in u_self) <= W01_SELF_U_TOL_S for sp in spoilers):
                        spoiled_only_self_u += 1
                    if all(s[sp] in g50 for sp in spoilers):
                        spoiled_only_g50 += 1
                if (not is_g) and (is_clean or all(s[sp] in g50 for sp in spoilers)):
                    clean_after_drop_g50 += 1

    return dict(
        total=total,
        clean_orig=clean_orig,
        self_ghost=self_ghost,
        clean_self_ghost=clean_self_ghost,
        spoiled_only_self_u=spoiled_only_self_u,
        spoiled_only_g50=spoiled_only_g50,
        clean_after_drop_g50=clean_after_drop_g50,
    )


def count_burst_overlaps(t: list[float], d: list[float], s: list[int], drop_sources: set[int]):
    """Count isolated short bursts and overlapping distinct-direction pairs (|dd| >= 1.5 ms)."""
    by_s: dict[int, list[int]] = defaultdict(list)
    for i, si in enumerate(s):
        if si not in drop_sources:
            by_s[si].append(i)
    bursts = []
    for si, idxs in by_s.items():
        run_start = 0
        for k in range(1, len(idxs) + 1):
            if k == len(idxs) or (t[idxs[k]] - t[idxs[k - 1]] >= BURST_SIL_S):
                run = idxs[run_start:k]
                run_start = k
                if BURST_MIN_CLICKS <= len(run) <= BURST_MAX_CLICKS:
                    t0, t1 = t[run[0]], t[run[-1]]
                    dur = t1 - t0
                    if dur <= BURST_MAX_DUR_S:
                        dts = [t[run[m + 1]] - t[run[m]] for m in range(len(run) - 1)]
                        if (min(dts) >= BURST_MIN_ICI_S and max(dts) <= BURST_MAX_ICI_S
                                and median(dts) <= BURST_MAX_MED_ICI_S):
                            med_d_ms = median(d[i] * 1000.0 for i in run)
                            bursts.append((t0, t1, si, med_d_ms))
    bursts.sort(key=lambda x: x[0])
    overlaps = 0
    for i in range(len(bursts)):
        t0a, t1a, sa, da = bursts[i]
        for j in range(i + 1, len(bursts)):
            t0b, t1b, sb, db = bursts[j]
            if t0b > t1a:
                break
            if sa != sb and abs(da - db) >= OVERLAP_MIN_DD_MS:
                overlaps += 1
    return len(bursts), overlaps


def audit_cross_pair_splits(base_dir: Path, tape: str, lines_map: dict[tuple[str, str], tuple[float, float]]):
    """Cross-pair split diagnostic on a tape where both 1-2 and 3-4 are trusted and lines.csv gives ch 1-3 fit.
    Matches non-ghost sources (>=10 clicks) of 3-4 into 1-2 via per-source lag within +-150ms of the
    lines.csv ch 1-3 linear offset, then measures |dd_12| on multi-label splits and improvement from collapsing g50."""
    if (tape, "1-3") not in lines_map:
        return None
    off0_ms, drift_ms_min = lines_map[(tape, "1-3")]
    t34, d34, s34, l34 = load_table(base_dir / "clicks" / f"{tape}_34.csv.gz")
    t12, d12, s12, l12 = load_table(base_dir / "clicks" / f"{tape}_12.csv.gz")

    # Infer signs & ghosts independently on each table
    sign34 = 1 if count_u_collisions(t34, d34, s34, 1, U_TOL_COLL_S) >= count_u_collisions(t34, d34, s34, -1, U_TOL_COLL_S) else -1
    sign12 = 1 if count_u_collisions(t12, d12, s12, 1, U_TOL_COLL_S) >= count_u_collisions(t12, d12, s12, -1, U_TOL_COLL_S) else -1
    res34 = analyze_ghosts(t34, d34, s34, l34, sign34)
    res12 = analyze_ghosts(t12, d12, s12, l12, sign12)
    g34 = res34["ghost_sets"][GHOST_PRIMARY_FRAC]
    g12 = res12["ghost_sets"][GHOST_PRIMARY_FRAC]

    def root12(sid: int) -> int:
        seen = set()
        while sid in g12 and sid not in seen:
            seen.add(sid)
            p = res12["src_primary_leader"][sid]
            if p is None:
                break
            sid = p
        return sid

    # Determine offset sign (+ vs -) by which puts more 3-4 clicks within 50ms of a 1-2 click
    k_s = (drift_ms_min / 60.0) / 1000.0
    m_s = off0_ms / 1000.0
    best_sign = 1
    best_hits = -1
    for sg in (+1, -1):
        hits = 0
        for x in t34[::max(1, len(t34) // 2000)]:
            xh = x + sg * (m_s + k_s * x)
            pos = bisect.bisect_left(t12, xh)
            err = min(
                abs(t12[pos - 1] - xh) if pos > 0 else 9.0,
                abs(t12[pos] - xh) if pos < len(t12) else 9.0,
            )
            if err <= 0.050:
                hits += 1
        if hits > best_hits:
            best_hits = hits
            best_sign = sg

    med_d12 = {si: median(d12[i] * 1000.0 for i in idxs) for si, idxs in res12["src_clicks"].items()}
    nbins = int(round(2 * XPAIR_LAG_SEARCH_S / XPAIR_BIN_S))

    n_matched = 0
    raw_pure = 0
    col_pure = 0
    split_dd_ms: list[float] = []
    for si, idxs in sorted(res34["src_clicks"].items()):
        if si in g34 or len(idxs) < XPAIR_MIN_CLICKS:
            continue
        ut = [t34[i] + best_sign * (m_s + k_s * t34[i]) for i in idxs]
        hist = [0] * nbins
        for x in ut:
            lo = bisect.bisect_left(t12, x - XPAIR_LAG_SEARCH_S)
            hi = bisect.bisect_right(t12, x + XPAIR_LAG_SEARCH_S)
            for p in range(lo, hi):
                b = int((t12[p] - x + XPAIR_LAG_SEARCH_S) / XPAIR_BIN_S)
                if 0 <= b < nbins:
                    hist[b] += 1
        pk = max(range(nbins), key=hist.__getitem__)
        if hist[pk] == 0:
            continue
        lag0 = -XPAIR_LAG_SEARCH_S + (pk + 0.5) * XPAIR_BIN_S
        matched_s12 = []
        for x in ut:
            target = x + lag0
            pos = bisect.bisect_left(t12, target)
            best_p = None
            best_e = 9.0
            for cand in (pos - 1, pos):
                if 0 <= cand < len(t12):
                    e = abs(t12[cand] - target)
                    if e < best_e:
                        best_e = e
                        best_p = cand
            if best_p is not None and best_e <= XPAIR_CLICK_TOL_S:
                matched_s12.append(s12[best_p])
        if len(matched_s12) < XPAIR_MIN_MATCH_FRAC * len(idxs):
            continue
        n_matched += 1
        raw_cnt: dict[int, int] = defaultdict(int)
        col_cnt: dict[int, int] = defaultdict(int)
        for sid in matched_s12:
            raw_cnt[sid] += 1
            col_cnt[root12(sid)] += 1
        if len(raw_cnt) == 1:
            raw_pure += 1
        if len(col_cnt) == 1:
            col_pure += 1
        top = sorted(raw_cnt.items(), key=lambda kv: (-kv[1], kv[0]))
        if len(top) >= 2 and top[1][1] >= 2:
            split_dd_ms.append(abs(med_d12[top[1][0]] - med_d12[top[0][0]]))

    in_3_25 = sum(1 for x in split_dd_ms if 3.0 <= x <= 25.0)
    in_3_10 = sum(1 for x in split_dd_ms if 3.0 <= x <= 10.0)
    in_10_25 = sum(1 for x in split_dd_ms if 10.0 < x <= 25.0)
    return dict(
        tape=tape,
        matched=n_matched,
        raw_pure=raw_pure,
        col_pure=col_pure,
        n_splits=len(split_dd_ms),
        in_3_10=in_3_10,
        in_10_25=in_10_25,
        in_3_25=in_3_25,
    )


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("data_dir", type=Path)
    ap.add_argument("--role", choices=("development", "scoring", "all"), default="all")
    ap.add_argument("--verify-hashes", type=Path, default=None)
    args = ap.parse_args()

    tapes_meta = {r["tape"]: r for r in csv.DictReader(open(args.data_dir / "tapes.csv", encoding="utf-8"))}
    clicks_meta = list(csv.DictReader(open(args.data_dir / "clicks.csv", encoding="utf-8")))
    lines_map: dict[tuple[str, str], tuple[float, float]] = {}
    lines_path = args.data_dir / "lines.csv"
    if lines_path.exists():
        for r in csv.DictReader(open(lines_path, encoding="utf-8")):
            if r["offset_at_start_ms"] != "" and r["drift_ms_per_min"] != "":
                lines_map[(r["tape"], r["channels"])] = (float(r["offset_at_start_ms"]), float(r["drift_ms_per_min"]))

    # Select tables matching --role (strictly refusing to open any non-requested role!)
    selected_rows = []
    for r in clicks_meta:
        tape = r["table"].split("_")[0]
        role = tapes_meta[tape]["role"]
        if args.role != "all" and role != args.role:
            continue
        selected_rows.append((r, tape, role))

    # Build list of table files that actually exist in clicks/ (for --role development, only dev tables!)
    table_names = []
    for r, tape, role in selected_rows:
        p = args.data_dir / "clicks" / f"{r['table']}.csv.gz"
        if p.exists():
            table_names.append((r, tape, role, r["table"], False))
    # Include sensitivity variant 81019_23_corrected when scoring/all
    if args.role in ("scoring", "all"):
        p_corr = args.data_dir / "clicks" / "81019_23_corrected.csv.gz"
        if p_corr.exists():
            ref_row = next(r for r in clicks_meta if r["table"] == "81019_23")
            table_names.append((ref_row, "81019", "scoring", "81019_23_corrected", True))

    if args.verify_hashes is not None:
        allowed = {x[3] for x in table_names}
        verify_hashes(args.data_dir, args.verify_hashes, allowed_tables=allowed if args.role != "all" else None)

    print(f"\n=== PRIMARY & SECONDARY TABLE AUDIT (role={args.role}, tables={len(table_names)}) ===")
    header = (
        f"{'table':18s} {'date':10s} {'role':4s} {'tr':2s} {'cnt':3s} {'n_clk':6s} {'n_src':5s} "
        f"{'N+':5s} {'N-':5s} {'ref':3s} {'asym':6s} {'ctrl':6s} {'N/ctl':5s} "
        f"{'g50%':6s} {'gClk%':6s} {'opp%':5s} {'loud':4s} {'qiet':4s} {'lag':5s} "
        f"{'g35%':5s} {'g60%':5s} {'ovRaw':5s} {'ovCln':5s}"
    )
    print(header)
    print("-" * len(header))

    results = []
    w01_rows = []
    for r, tape, role, tname, is_sens in table_names:
        t, d, s, lvl = load_table(args.data_dir / "clicks" / f"{tname}.csv.gz")
        n_plus = count_u_collisions(t, d, s, +1, U_TOL_COLL_S)
        n_minus = count_u_collisions(t, d, s, -1, U_TOL_COLL_S)
        dom_sign = +1 if n_plus >= n_minus else -1
        inferred_ref = 0 if dom_sign == +1 else 1
        n_dom = max(n_plus, n_minus)
        n_opp = min(n_plus, n_minus)
        r_asym = n_dom / max(1, n_opp)

        ctrl_vals = [
            count_u_collisions(t, rotated_delays(d, s, k), s, dom_sign, U_TOL_COLL_S)
            for k in CTRL_SHIFTS
        ]
        n_ctrl = sum(ctrl_vals) / len(ctrl_vals)
        r_ctrl = n_dom / max(1.0, n_ctrl)

        g_dom = analyze_ghosts(t, d, s, lvl, dom_sign)
        g_opp = analyze_ghosts(t, d, s, lvl, -dom_sign)
        n_src = g_dom["n_sources"]
        g50 = g_dom["ghost_sets"][0.50]
        g35 = g_dom["ghost_sets"][0.35]
        g60 = g_dom["ghost_sets"][0.60]
        g50_opp = g_opp["ghost_sets"][0.50]

        g50_pct = 100.0 * len(g50) / max(1, n_src)
        g35_pct = 100.0 * len(g35) / max(1, n_src)
        g60_pct = 100.0 * len(g60) / max(1, n_src)
        gclk_pct = 100.0 * g_dom["ghost_clicks_50"] / max(1, len(t))
        opp_pct = 100.0 * len(g50_opp) / max(1, n_src)
        med_lag = median(g_dom["lags_50"]) if g_dom["lags_50"] else float("nan")

        _, ov_raw = count_burst_overlaps(t, d, s, set())
        _, ov_cln = count_burst_overlaps(t, d, s, g50)

        print(
            f"{tname:18s} {r['date']:10s} {role[:4]:4s} {r['trusted'][:2]:2s} {r['counted'][:3]:3s} "
            f"{len(t):6d} {n_src:5d} {n_plus:5d} {n_minus:5d} {inferred_ref:3d} "
            f"{r_asym:6.1f} {n_ctrl:6.1f} {r_ctrl:5.1f} "
            f"{g50_pct:5.1f}% {gclk_pct:5.1f}% {opp_pct:4.1f}% "
            f"{g_dom['louder_50']:4d} {g_dom['quieter_50']:4d} {med_lag:5.1f} "
            f"{g35_pct:4.1f}% {g60_pct:4.1f}% {ov_raw:5d} {ov_cln:5d}"
        )

        rec = dict(
            table=tname, tape=tape, date=r["date"], role=role,
            trusted=(r["trusted"] == "yes"), counted=(r["counted"] == "yes"),
            is_sens=is_sens, n_clk=len(t), n_src=n_src,
            n_plus=n_plus, n_minus=n_minus, inferred_ref=inferred_ref,
            n_dom=n_dom, n_opp=n_opp, r_asym=r_asym, n_ctrl=n_ctrl, r_ctrl=r_ctrl,
            n_g50=len(g50), n_g50_opp=len(g50_opp), ghost_clicks_50=g_dom["ghost_clicks_50"],
            louder_50=g_dom["louder_50"], quieter_50=g_dom["quieter_50"],
            ov_raw=ov_raw, ov_cln=ov_cln,
        )
        results.append(rec)

        if r["counted"] == "yes" and not is_sens:
            w = audit_w01_openings_clicks1_to_9(t, s, g_dom["u"], g50)
            w01_rows.append((tname, r["date"], role, r["trusted"], w))

    # Date-level aggregation & frozen pass/fail verdict (scoring trusted=yes only)
    for stratum_role in ("development", "scoring"):
        prim = [x for x in results if x["role"] == stratum_role and x["trusted"] and not x["is_sens"]]
        if not prim:
            continue
        print(f"\n=== DATE-LEVEL SUMMARY: {stratum_role.upper()} TRUSTED=YES ({len(prim)} tables) ===")
        by_date = defaultdict(list)
        for x in prim:
            by_date[x["date"]].append(x)
        date_ghost_shares = []
        date_pass_asym = 0
        date_pass_placebo = 0
        for dt in sorted(by_date):
            xs = by_date[dt]
            nd = sum(x["n_dom"] for x in xs)
            no = sum(x["n_opp"] for x in xs)
            nc = sum(x["n_ctrl"] for x in xs)
            ns = sum(x["n_src"] for x in xs)
            ng = sum(x["n_g50"] for x in xs)
            ngo = sum(x["n_g50_opp"] for x in xs)
            nclk = sum(x["n_clk"] for x in xs)
            ngclk = sum(x["ghost_clicks_50"] for x in xs)
            nloud = sum(x["louder_50"] for x in xs)
            ra = nd / max(1, no)
            rc = nd / max(1.0, nc)
            gs = ng / max(1, ns)
            gso = ngo / max(1, ns)
            pmult = ng / max(1, ngo)
            date_ghost_shares.append(gs)
            if ra >= MIN_ASYM_RATIO and rc >= MIN_CTRL_RATIO:
                date_pass_asym += 1
            if ng >= MIN_PLACEBO_MULT * max(1, ngo):
                date_pass_placebo += 1
            print(
                f"  {dt}: tables={len(xs)}, N_dom={nd:5d}, N_opp={no:4d} (asym={ra:5.1f}x), "
                f"N_ctrl={nc:6.1f} ({rc:4.1f}x) | g50={ng:4d}/{ns:4d} ({gs*100:5.1f}%, clk {ngclk/max(1,nclk)*100:4.1f}%), "
                f"opp_g50={ngo:3d}/{ns:4d} ({gso*100:4.2f}%, {pmult:5.1f}x) | louder={nloud}/{ng} ({100*nloud/max(1,ng):4.1f}%)"
            )
        tbl_pass = sum(1 for x in prim if x["r_asym"] >= MIN_ASYM_RATIO and x["r_ctrl"] >= MIN_CTRL_RATIO)
        tot_g = sum(x["n_g50"] for x in prim)
        tot_loud = sum(x["louder_50"] for x in prim)
        tot_ov_raw = sum(x["ov_raw"] for x in prim)
        tot_ov_cln = sum(x["ov_cln"] for x in prim)
        med_gs = median(date_ghost_shares)
        loud_share = tot_loud / max(1, tot_g)
        print(
            f"  POOLED {stratum_role.upper()} TRUSTED: tables_pass_asym={tbl_pass}/{len(prim)}, "
            f"dates_pass_asym={date_pass_asym}/{len(by_date)}, med_date_g50={med_gs*100:.1f}%, "
            f"dates_pass_5x_placebo={date_pass_placebo}/{len(by_date)}, "
            f"louder_share={tot_loud}/{tot_g} ({loud_share*100:.1f}%), "
            f"burst_overlaps={tot_ov_raw} -> {tot_ov_cln} ({100*(tot_ov_cln-tot_ov_raw)/max(1,tot_ov_raw):+.1f}%)"
        )
        if stratum_role == "scoring":
            c1 = (tbl_pass >= MIN_PASS_TABLES) and (date_pass_asym >= MIN_PASS_DATES)
            c2 = (med_gs >= MIN_MED_DATE_GHOST) and (date_pass_placebo >= MIN_PASS_DATES)
            c3 = (loud_share >= MIN_LOUDER_SHARE)
            print(f"\n=== FROZEN VERDICT (SCORING TRUSTED=YES, 12 TABLES / 5 DATES) ===")
            print(f"  Criterion 1 (sign asym >=3x & ctrl >=2x on >=10/12 tables & 5/5 dates): {'PASS' if c1 else 'FAIL'}")
            print(f"  Criterion 2 (med date g50 >=10% & >=5x opp placebo on 5/5 dates):      {'PASS' if c2 else 'FAIL'}")
            print(f"  Criterion 3 (louder-trailer share >=10% of g50 sources):              {'PASS' if c3 else 'FAIL'}")
            print(f"  OVERALL PRE-REGISTERED VERDICT: {'CONFIRMED' if (c1 and c2 and c3) else 'FAILED / PARTIAL'}")

    # W01 clicks 1-9 opening audit (counted tables only)
    if w01_rows:
        print(f"\n=== SECONDARY: W01 CLICKS 1-9 OPENINGS AUDIT (NO CLICK 10+ READ, NO W01 SCORING) ===")
        for tname, dt, role, tr, w in w01_rows:
            print(
                f"  {tname:10s} ({dt}, {role[:4]}, tr={tr[:2]}): openings={w['total']:2d}, orig_clean={w['clean_orig']:2d}, "
                f"self_is_g50={w['self_ghost']:2d} (clean_self_g50={w['clean_self_ghost']}), "
                f"spoiled_only_self_u={w['spoiled_only_self_u']:2d}, spoiled_only_g50={w['spoiled_only_g50']:2d}, "
                f"non_g50_clean_after_drop={w['clean_after_drop_g50']:2d}"
            )

    # Cross-pair split diagnostic on 90040 (dev) and 83022, 84015 (scoring one-clock trusted pairs)
    xp_candidates = []
    if args.role in ("development", "all"):
        xp_candidates.append(("90040", "development"))
    if args.role in ("scoring", "all"):
        xp_candidates.extend([("83022", "scoring"), ("84015", "scoring")])
    xp_done = []
    for tape, role in xp_candidates:
        if (args.data_dir / "clicks" / f"{tape}_12.csv.gz").exists() and (args.data_dir / "clicks" / f"{tape}_34.csv.gz").exists():
            res = audit_cross_pair_splits(args.data_dir, tape, lines_map)
            if res is not None:
                xp_done.append((role, res))
    if xp_done:
        print(f"\n=== SECONDARY: CROSS-PAIR MULTI-LABEL SPLIT DIAGNOSTIC (3-4 -> 1-2) ===")
        for role, x in xp_done:
            print(
                f"  {x['tape']} ({role}): matched_non_g50_tracks={x['matched']}, "
                f"raw_100%_pure={x['raw_pure']}/{x['matched']} ({100*x['raw_pure']/max(1,x['matched']):4.1f}%), "
                f"after_g50_collapse={x['col_pure']}/{x['matched']} ({100*x['col_pure']/max(1,x['matched']):4.1f}%), "
                f"multi_label_splits(>=2 clicks)={x['n_splits']}: |dd12| in 3-10ms={x['in_3_10']}, "
                f"10-25ms={x['in_10_25']}, total 3-25ms={x['in_3_25']}/{x['n_splits']} ({100*x['in_3_25']/max(1,x['n_splits']):4.1f}%)"
            )


if __name__ == "__main__":
    main()
