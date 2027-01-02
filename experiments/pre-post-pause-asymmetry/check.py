#!/usr/bin/env python3
"""Second program for experiments/pre-post-pause-asymmetry/results.json, by the same agent.

It imports nothing from score.py. It reads the two tables, computes every number of results.json
again (counts, points, date means, intervals, p values, leave-one-out rows, breakdowns, verdict)
and compares all of them. It follows the same plan, so a mistake in the plan would pass both.
With --self-test it also changes each value of results.json in memory, one at a time, and
requires that the comparison notices.
"""
from __future__ import annotations

import argparse
import copy
import csv
import datetime
import hashlib
import json
import math
import os
import random
import sys
from collections import defaultdict
from pathlib import Path

EXPECTED_SHAS = {
    "s19a": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "s01_dialogues": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
}

HEBREW_MONTH_MAP = {
    "ינואר": "01",
    "פברואר": "02",
    "מרץ": "03",
    "אפריל": "04",
    "מאי": "05",
    "יוני": "06",
    "יולי": "07",
    "אוגוסט": "08",
    "ספטמבר": "09",
    "אוקטובר": "10",
    "נובמבר": "11",
    "דצמבר": "12",
}

BAD_TYPES = {"", "noise", "-noise", "i", "na", "#n/a"}
TOL = 1e-10
DRAWS = 2000
BOOT_SEED, PERM_SEED = 20261226, 20261227
P_MAX = 0.01
PLANNED = {
    "S19A_PRIMARY",
    "S19A_CAP5",
    "S19A_CAP20",
    "S19A_DEDUP_KEEP_ONE",
    "S19A_DEDUP_DROP_BOTH",
    "S19A_NO_SKIP_TAGS",
    "S19A_WITHIN_TYPE",
    "S01_OVERLAP_CAP10",
    "S01_OVERLAP_CAP5",
    "S01_OVERLAP_CAP20",
}


def file_sha256(p: Path) -> str:
    digest = hashlib.sha256()
    with p.open("rb") as fh:
        while True:
            buf = fh.read(65536)
            if not buf:
                break
            digest.update(buf)
    return digest.hexdigest()


def to_float(s: str | None) -> float | None:
    if s is None:
        return None
    t = s.strip()
    if not t:
        return None
    try:
        v = float(t)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def clean_date(raw: str | None) -> str | None:
    if not raw:
        return None
    s = raw.strip()
    for h, m in HEBREW_MONTH_MAP.items():
        s = s.replace(h, m)
    s = s.replace("/", "-")
    bits = s.split("-")
    if len(bits) != 3:
        return None
    try:
        if len(bits[0]) == 4:
            dt = datetime.date(int(bits[0]), int(bits[1]), int(bits[2]))
        else:
            dt = datetime.date(int(bits[2]), int(bits[1]), int(bits[0]))
        return dt.isoformat()
    except ValueError:
        return None


def strip_alpha_suffix(s: str) -> str:
    t = s.strip()
    return t[:-1] if len(t) >= 2 and t[-1].isalpha() else t


def pearson_zero_mean(xs: list[float], ys: list[float]) -> float | None:
    sxx = sum(x * x for x in xs)
    syy = sum(y * y for y in ys)
    if sxx <= 1e-15 or syy <= 1e-15:
        return None
    r = sum(x * y for x, y in zip(xs, ys)) / math.sqrt(sxx * syy)
    return max(-1.0, min(1.0, r))


def partial_zero_mean(xs: list[float], ys: list[float], zs: list[float]) -> float | None:
    szz = sum(z * z for z in zs)
    if szz <= 1e-15:
        return pearson_zero_mean(xs, ys)
    bx = sum(x * z for x, z in zip(xs, zs)) / szz
    by = sum(y * z for y, z in zip(ys, zs)) / szz
    ex = [x - bx * z for x, z in zip(xs, zs)]
    ey = [y - by * z for y, z in zip(ys, zs)]
    return pearson_zero_mean(ex, ey)


def direct_metrics(rows: list[tuple[float, ...]]) -> dict[str, float | None]:
    g_pre = [r[0] for r in rows]
    g_post = [r[1] for r in rows]
    d_curr = [r[2] for r in rows]
    d_prev = [r[3] for r in rows]
    d_next = [r[4] for r in rows]
    c_curr = [r[5] for r in rows]
    c_prev = [r[6] for r in rows]
    c_next = [r[7] for r in rows]

    r_pre = pearson_zero_mean(g_pre, d_curr)
    r_post = pearson_zero_mean(g_post, d_curr)
    r_pre_p = partial_zero_mean(g_pre, d_curr, d_prev)
    r_post_p = partial_zero_mean(g_post, d_curr, d_next)

    r_pre_c = pearson_zero_mean(g_pre, c_curr)
    r_post_c = pearson_zero_mean(g_post, c_curr)
    r_pre_cp = partial_zero_mean(g_pre, c_curr, c_prev)
    r_post_cp = partial_zero_mean(g_post, c_curr, c_next)

    return {
        "r_pre": r_pre,
        "r_post": r_post,
        "delta_asym": None if (r_pre is None or r_post is None) else (r_pre - r_post),
        "r_pre_partial": r_pre_p,
        "r_post_partial": r_post_p,
        "delta_asym_partial": None if (r_pre_p is None or r_post_p is None) else (r_pre_p - r_post_p),
        "r_pre_clicks": r_pre_c,
        "r_post_clicks": r_post_c,
        "delta_asym_clicks": None if (r_pre_c is None or r_post_c is None) else (r_pre_c - r_post_c),
        "r_pre_clicks_partial": r_pre_cp,
        "r_post_clicks_partial": r_post_cp,
        "delta_asym_clicks_partial": (
            None if (r_pre_cp is None or r_post_cp is None) else (r_pre_cp - r_post_cp)
        ),
        "r_autocorr_dur": pearson_zero_mean(d_curr, d_prev),
        "r_autocorr_gap": pearson_zero_mean(g_pre, g_post),
    }


def pct_linear(vals: list[float], p: float) -> float:
    s = sorted(vals)
    idx = p * (len(s) - 1)
    lo = math.floor(idx)
    hi = math.ceil(idx)
    if lo == hi:
        return s[lo]
    return s[lo] * (1.0 - (idx - lo)) + s[hi] * (idx - lo)


def load_s19a_raw(path: Path) -> list[dict]:
    out = []
    with path.open(newline="", encoding="utf-8-sig") as fh:
        for idx, row in enumerate(csv.DictReader(fh), start=1):
            if to_float(row.get("Focal")) != 1.0:
                continue
            tag = (row.get("Tag") or "").strip()
            dt = clean_date(row.get("Date"))
            tsto = to_float(row.get("TsTo"))
            dur = to_float(row.get("Duration"))
            nc_f = to_float(row.get("nClicks"))
            if not tag or dt is None or tsto is None or dur is None or dur <= 0.0:
                continue
            if nc_f is None or abs(nc_f - round(nc_f)) > 1e-9 or int(round(nc_f)) < 2:
                continue
            nc = int(round(nc_f))
            ct = (row.get("guy_coda_type") or "").strip()
            ct_ok = ct.lower() not in BAD_TYPES and not ct.lower().endswith("-noise")
            name = (row.get("Name") or "").strip()
            if not name:
                idn_f = to_float(row.get("IDN"))
                if idn_f is not None and abs(idn_f - round(idn_f)) < 1e-9 and int(round(idn_f)) > 0:
                    name = f"IDN_{int(round(idn_f))}"
                else:
                    name = "UNKNOWN"
            icis = []
            ok_ici = True
            for k in range(1, nc):
                v = to_float(row.get(f"ICI{k}"))
                if v is None or v < 0.015:
                    ok_ici = False
                    break
                icis.append(v)
            out.append(
                {
                    "row_idx": idx,
                    "date": dt,
                    "tag": tag,
                    "tag_day": strip_alpha_suffix(tag),
                    "tsto": tsto,
                    "dur": dur,
                    "nc": nc,
                    "ct": ct,
                    "ct_ok": ct_ok,
                    "whale": name,
                    "icis": icis if ok_ici else None,
                }
            )
    return out


def load_s01_raw(path: Path) -> list[dict]:
    out = []
    with path.open(newline="", encoding="utf-8-sig") as fh:
        for idx, row in enumerate(csv.DictReader(fh), start=1):
            if to_float(row.get("Whale")) != 1.0:
                continue
            rec = (row.get("REC") or "").strip()
            tsto = to_float(row.get("TsTo"))
            dur = to_float(row.get("Duration"))
            nc_f = to_float(row.get("nClicks"))
            if not rec or tsto is None or dur is None or dur <= 0.0:
                continue
            if nc_f is None or abs(nc_f - round(nc_f)) > 1e-9 or int(round(nc_f)) < 2:
                continue
            rday = strip_alpha_suffix(rec)
            out.append(
                {
                    "row_idx": idx,
                    "date": rday,
                    "tag": rec,
                    "tag_day": rday,
                    "tsto": tsto,
                    "dur": dur,
                    "nc": int(round(nc_f)),
                    "ct": "",
                    "ct_ok": False,
                    "whale": rec,
                    "icis": None,
                }
            )
    return out


def compute_s19a_dups(rows: list[dict]) -> tuple[set[int], set[int], dict[str, int]]:
    buckets: dict[tuple[str, int], list[dict]] = defaultdict(list)
    for r in rows:
        if r["icis"] is not None:
            buckets[(r["tag_day"], r["nc"])].append(r)

    adj: dict[int, set[int]] = defaultdict(set)
    for items in buckets.values():
        for i in range(len(items)):
            a = items[i]
            for j in range(i + 1, len(items)):
                b = items[j]
                if a["tag"] == b["tag"]:
                    continue
                if max(abs(x - y) for x, y in zip(a["icis"], b["icis"])) <= 0.002:
                    adj[a["row_idx"]].add(b["row_idx"])
                    adj[b["row_idx"]].add(a["row_idx"])

    seen: set[int] = set()
    keep1_drop: set[int] = set()
    drop_both: set[int] = set()
    components = 0
    for node in list(adj.keys()):
        if node in seen:
            continue
        comp = []
        stack = [node]
        seen.add(node)
        while stack:
            cur = stack.pop()
            comp.append(cur)
            for nb in adj[cur]:
                if nb not in seen:
                    seen.add(nb)
                    stack.append(nb)
        if len(comp) >= 2:
            comp.sort()
            components += 1
            drop_both.update(comp)
            keep1_drop.update(comp[1:])
    return keep1_drop, drop_both, {
        "duplicate_pairs": sum(len(v) for v in adj.values()) // 2,
        "duplicate_components": components,
        "flagged_rows_drop_both": len(drop_both),
        "flagged_rows_keep_one_removed": len(keep1_drop),
    }


def make_vec(p: dict, c: dict, n: dict, gp: float, gn: float) -> tuple[float, ...]:
    return (
        math.log(gp),
        math.log(gn),
        math.log(c["dur"]),
        math.log(p["dur"]),
        math.log(n["dur"]),
        float(c["nc"]),
        float(p["nc"]),
        float(n["nc"]),
    )


def interior(
    rows: list[dict],
    cap_s: float,
    within_type: bool = False,
    excl_rows: set[int] = frozenset(),
    excl_tags: set[str] = frozenset(),
) -> tuple[list[tuple], dict[str, int]]:
    """Items are (date, group to centre in, values, (coda before, coda, coda after))."""
    streams: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for r in rows:
        if r["tag"] not in excl_tags:
            streams[(r["date"], r["tag"])].append(r)

    items = []
    all_gaps: list[float] = []
    raw = dedup = untyped = 0
    for (dt, tg), st in sorted(streams.items()):
        st.sort(key=lambda x: (x["tsto"], x["row_idx"]))
        gaps = [b["tsto"] - (a["tsto"] + a["dur"]) for a, b in zip(st, st[1:])]
        all_gaps += gaps
        for p, c, n, gp, gn in zip(st, st[1:], st[2:], gaps, gaps[1:]):
            if not (0.0 < gp <= cap_s and 0.0 < gn <= cap_s):
                continue
            raw += 1
            if excl_rows & {p["row_idx"], c["row_idx"], n["row_idx"]}:
                dedup += 1
            elif within_type and not c["ct_ok"]:
                untyped += 1
            else:
                group = (dt, tg, c["ct"]) if within_type else (dt, tg)
                items.append((dt, group, make_vec(p, c, n, gp, gn), (p, c, n)))
    diag = {
        "streams": len(streams),
        "adjacent_pairs_total": len(all_gaps),
        "adjacent_pairs_nonpositive_gap": sum(g <= 0.0 for g in all_gaps),
        "adjacent_pairs_gt_cap": sum(g > cap_s for g in all_gaps),
        "adjacent_pairs_valid": sum(0.0 < g <= cap_s for g in all_gaps),
        "interior_codas_raw": raw,
        "interior_codas_excluded_by_dedup": dedup,
        "interior_codas_excluded_unclassified_type": untyped,
        "interior_codas_final": len(items),
    }
    return items, diag


def centre(items: list[tuple]) -> tuple[list[tuple], dict[str, int]]:
    groups: dict[tuple, list[tuple]] = defaultdict(list)
    for it in items:
        groups[it[1]].append(it)
    out = []
    for _, its in sorted(groups.items()):
        if len(its) >= 2:
            means = [sum(col) / len(its) for col in zip(*(it[2] for it in its))]
            out += [(it[0], it[1], tuple(v - m for v, m in zip(it[2], means)), it[3]) for it in its]
    singles = sum(len(its) < 2 for its in groups.values())
    return out, {
        "n_demeaned": len(out),
        "kept_strata": len(groups) - singles,
        "dropped_singleton_strata": singles,
    }


def sums_metrics(q: list[list[float]]) -> dict[str, float | None]:
    """The four differences and their parts from sums of products.

    direct_metrics takes residuals row by row. Here partial correlations come from the
    three-correlation formula, which is fast enough for the random draws.
    """

    def r(x: int, y: int) -> float | None:
        if q[x][x] <= 1e-15 or q[y][y] <= 1e-15:
            return None
        return max(-1.0, min(1.0, q[x][y] / math.sqrt(q[x][x] * q[y][y])))

    def partial(x: int, y: int, z: int) -> float | None:
        if q[z][z] <= 1e-15:
            return r(x, y)
        xy, xz, yz = r(x, y), r(x, z), r(y, z)
        if xy is None or q[x][x] * (1 - xz * xz) <= 1e-15 or q[y][y] * (1 - yz * yz) <= 1e-15:
            return None
        return max(-1.0, min(1.0, (xy - xz * yz) / math.sqrt((1 - xz * xz) * (1 - yz * yz))))

    out: dict[str, float | None] = {}
    for tail, size, before, after in (("", 2, 3, 4), ("_clicks", 5, 6, 7)):
        for part, pre, post in (
            ("", r(0, size), r(1, size)),
            ("_partial", partial(0, size, before), partial(1, size, after)),
        ):
            out[f"r_pre{tail}{part}"] = pre
            out[f"r_post{tail}{part}"] = post
            out[f"delta_asym{tail}{part}"] = None if pre is None or post is None else pre - post
    return out


DURATION_KEYS = ("r_pre", "r_post", "delta_asym", "r_pre_partial", "r_post_partial", "delta_asym_partial")


def duration_metrics(vecs: list[tuple[float, ...]]) -> dict[str, float | None]:
    m = direct_metrics(vecs)
    return {k: m[k] for k in DURATION_KEYS}


def recompute(items: list[tuple], diag: dict[str, int], rows_wanted: bool = False) -> dict:
    centred, meta = centre(items)
    by_date: dict[str, list[tuple[float, ...]]] = defaultdict(list)
    for date, _, vec, _ in centred:
        by_date[date].append(vec)
    dates = sorted(by_date)
    point = direct_metrics([v for d in dates for v in by_date[d]])

    paired: dict = {"n_dates_total": len(dates)}
    per_date = [duration_metrics(by_date[d]) for d in dates if len(by_date[d]) >= 10]
    per_date = [m for m in per_date if m["delta_asym"] is not None and m["delta_asym_partial"] is not None]
    paired["n_dates_ge_10"] = len(per_date)
    for k in ("delta_asym", "delta_asym_partial"):
        vals = [m[k] for m in per_date]
        paired[f"{k}_date_mean"] = sum(vals) / len(vals) if vals else None
        paired[f"{k}_dates_pos"] = sum(v > 0 for v in vals)
        paired[f"{k}_dates_neg"] = sum(v < 0 for v in vals)

    # Sums of products per date, forward and with the time order of that date reversed.
    swap = (1, 0, 2, 4, 3, 5, 7, 6)
    fwd = []
    for d in dates:
        cols = list(zip(*by_date[d]))
        fwd.append([[sum(a * b for a, b in zip(x, y)) for y in cols] for x in cols])
    rev = [[[q[swap[i]][swap[j]] for j in range(8)] for i in range(8)] for q in fwd]

    def pooled(parts: list) -> dict[str, float | None]:
        return sums_metrics([[sum(cell) for cell in zip(*line)] for line in zip(*parts)])

    rng = random.Random(BOOT_SEED)
    boot = [pooled([fwd[rng.randrange(len(dates))] for _ in dates]) for _ in range(DRAWS)]
    ci = {}
    for k in boot[0]:
        vals = [b[k] for b in boot if b[k] is not None]
        ci[k] = [pct_linear(vals, 0.025), pct_linear(vals, 0.975)] if vals else [None, None]

    rng = random.Random(PERM_SEED)
    perm = [pooled([f if rng.getrandbits(1) else b for f, b in zip(fwd, rev)]) for _ in range(DRAWS)]
    pvals = {}
    for k in ("delta_asym", "delta_asym_partial", "delta_asym_clicks", "delta_asym_clicks_partial"):
        hits = sum(m[k] is not None and point[k] is not None and abs(m[k]) >= abs(point[k]) - 1e-12 for m in perm)
        pvals[k] = (1 + hits) / (DRAWS + 1)

    left_out = [
        {
            "dropped_date": d,
            "n_dropped": len(by_date[d]),
            **duration_metrics([v for e in dates if e != d for v in by_date[e]]),
        }
        for d in dates
    ]
    lodo: dict = {"n_dates": len(dates)}
    for k in ("delta_asym", "delta_asym_partial"):
        vals = [m[k] for m in left_out if m[k] is not None]
        lodo[f"{k}_min"], lodo[f"{k}_max"] = min(vals), max(vals)
        lodo[f"{k}_all_positive"] = min(vals) > 0
        lodo[f"{k}_all_negative"] = max(vals) < 0
    if rows_wanted:
        lodo["per_date"] = left_out

    return {
        "diagnostics": {**diag, **meta, "n_dates": len(dates)},
        "point": point,
        "date_paired": paired,
        "bootstrap_95ci": ci,
        "time_reversal_perm_p": pvals,
        "lodo": lodo,
    }


def derive_verdict(a: dict[str, dict]) -> dict:
    """Section 5 of the plan, from the numbers computed here."""
    main_run = a["S19A_PRIMARY"]
    keys = ("delta_asym", "delta_asym_partial")
    others = ("S19A_CAP5", "S19A_CAP20", "S19A_DEDUP_KEEP_ONE", "S19A_DEDUP_DROP_BOTH")
    out: dict = {}
    for label, sign in (("planning_criteria", 1), ("recovery_criteria", -1)):
        ok = []
        for k in keys:
            low = min(sign * x for x in main_run["bootstrap_95ci"][k])
            ok.append(sign * main_run["point"][k] > 0 and low > 0 and main_run["time_reversal_perm_p"][k] < P_MAX)
        way = "all_positive" if sign > 0 else "all_negative"
        ok.append(
            all(sign * a[o]["point"][k] > 0 for o in others for k in keys)
            and all(main_run["lodo"][f"{k}_{way}"] for k in keys)
        )
        out[label] = dict(zip(("criterion_1_raw", "criterion_2_partial", "criterion_3_sensitivities_lodo"), ok))
    if all(out["planning_criteria"].values()):
        out["verdict"] = "PLANNING_DOMINANT"
    elif all(out["recovery_criteria"].values()):
        out["verdict"] = "RECOVERY_DOMINANT"
    else:
        out["verdict"] = "SYMMETRIC_OR_NULL"
    folder = "failed" if out["verdict"] == "SYMMETRIC_OR_NULL" else "current"
    out["destination"] = f"theories/{folder}/pre-post-pause-asymmetry.md"
    return out


def breakdown(centred: list[tuple], group_of, min_n: int, regroup: bool = False) -> list[dict]:
    groups: dict[str, list[tuple[float, ...]]] = defaultdict(list)
    for _, _, vec, (_, c, _) in centred:
        if group_of(c) is not None:
            groups[group_of(c)].append(vec)
    out = []
    for g in sorted(groups, key=lambda g: (-len(groups[g]), g)):
        vecs = groups[g]
        if len(vecs) >= min_n:
            if regroup:
                vecs = [x[2] for x in centre([(None, (), v, None) for v in vecs])[0]]
            out.append({"group": g, "n": len(vecs), **duration_metrics(vecs)})
    return out


def compare(want, got, where: str = "results") -> list[str]:
    """Every place where two nested structures differ, missing and extra keys included."""
    if isinstance(want, dict) and isinstance(got, dict):
        bad = [f"{where}.{k}: only on one side" for k in want.keys() ^ got.keys()]
        return bad + [b for k in want.keys() & got.keys() for b in compare(want[k], got[k], f"{where}.{k}")]
    if isinstance(want, list) and isinstance(got, list):
        if len(want) != len(got):
            return [f"{where}: {len(want)} entries against {len(got)}"]
        return [b for i, (w, g) in enumerate(zip(want, got)) for b in compare(w, g, f"{where}[{i}]")]
    if isinstance(want, float) and isinstance(got, float):
        return [] if abs(want - got) <= TOL else [f"{where}: {want} against {got}"]
    return [] if want == got and type(want) is type(got) else [f"{where}: {want} against {got}"]


def self_test(want: dict, got: dict) -> int:
    """Change one value at a time. Return how many were tried; fail if a change is not seen."""
    tried = 0

    def walk(node) -> None:
        nonlocal tried
        for k in list(node) if isinstance(node, dict) else range(len(node)):
            old = node[k]
            if isinstance(old, (dict, list)):
                walk(old)
                continue
            if isinstance(old, bool):
                node[k] = not old
            elif isinstance(old, (int, float)):
                node[k] = old + (1 if isinstance(old, int) else 1e-6)
            else:
                node[k] = 0 if old is None else old + "x"
            if not compare(altered, got):
                raise AssertionError(f"self-test: a changed {k} was not noticed")
            node[k] = old
            tried += 1

    altered = copy.deepcopy(want)
    walk(altered)
    return tried


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--input-root",
        type=Path,
        default=Path(os.environ.get("WHALES2HUMAN_INPUTS", str(Path.home() / "whales2human-inputs"))),
    )
    ap.add_argument("--results", type=Path, default=Path("experiments/pre-post-pause-asymmetry/results.json"))
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    s19a_path = args.input_root / "S19A/dswp-2014-2016-retagged-maor-2025.csv"
    s01_path = args.input_root / "S01/sperm-whale-dialogues.csv"
    shas = {"s19a": file_sha256(s19a_path), "s01_dialogues": file_sha256(s01_path)}
    if shas != EXPECTED_SHAS:
        raise AssertionError("an input table is another version")

    s19a = load_s19a_raw(s19a_path)
    s01 = load_s01_raw(s01_path)
    keep1_drop, drop_both, dup_info = compute_s19a_dups(s19a)
    want = json.loads(args.results.read_text(encoding="utf-8"))

    primary, primary_diag = interior(s19a, 10.0)
    typed, typed_diag = interior(s19a, 10.0, within_type=True)
    a = {
        "S19A_PRIMARY": recompute(primary, primary_diag, rows_wanted=True),
        "S19A_CAP5": recompute(*interior(s19a, 5.0)),
        "S19A_CAP20": recompute(*interior(s19a, 20.0)),
        "S19A_DEDUP_KEEP_ONE": recompute(*interior(s19a, 10.0, excl_rows=keep1_drop)),
        "S19A_DEDUP_DROP_BOTH": recompute(*interior(s19a, 10.0, excl_rows=drop_both)),
        "S19A_NO_SKIP_TAGS": recompute(*interior(s19a, 10.0, excl_tags={"sw15_091a", "sw15_078c"})),
        "S19A_WITHIN_TYPE": recompute(typed, typed_diag),
    }

    # Added after scoring from here on, except S01_OVERLAP_CAP*.
    a["S19A_WITHIN_TYPE_DROP_BOTH"] = recompute(*interior(s19a, 10.0, within_type=True, excl_rows=drop_both))
    a["S19A_NO_SKIP_TAGS_FIXED"] = recompute(*interior(s19a, 10.0, excl_tags={"sw091a", "sw078c"}))

    day = {r["tag"]: r["date"] for r in s19a}
    for cap in (10, 5, 20):
        items, diag = interior(s01, float(cap))
        a[f"S01_OVERLAP_CAP{cap}"] = recompute(items, diag)
        tags = [t[1]["tag"][:6] for _, _, _, t in items]
        a[f"S01_BY_EXCERPT_CAP{cap}"] = recompute([(day[g], *it[1:]) for g, it in zip(tags, items)], {})
        a[f"S01_BY_TAG_CAP{cap}"] = recompute([(day[g], (g,), *it[2:]) for g, it in zip(tags, items)], {})

    def end(r: dict) -> float:
        return r["tsto"] + r["dur"]

    def regap(at) -> list[tuple]:
        return [
            (d, g, make_vec(p, c, n, at(c) - at(p), at(n) - at(c)), (p, c, n)) for d, g, _, (p, c, n) in primary
        ]

    a["S19A_START_TO_START"] = recompute(regap(lambda r: r["tsto"]), {})
    a["S19A_END_TO_END"] = recompute(regap(end), {})
    a["S19A_NO_LONG_CODA"] = recompute([it for it in primary if all(r["nc"] <= 10 for r in it[3])], {})

    with s19a_path.open(newline="", encoding="utf-8-sig") as fh:
        raw_s19a = list(csv.DictReader(fh))
    with s01_path.open(newline="", encoding="utf-8-sig") as fh:
        raw_s01 = list(csv.DictReader(fh))
    focal = [r for r in raw_s19a if to_float(r["Focal"]) == 1.0]
    whale1 = [r for r in raw_s01 if to_float(r["Whale"]) == 1.0]
    other: dict[str, list[float]] = defaultdict(list)
    for r in raw_s19a:
        if to_float(r["Focal"]) == 0.0:
            other[r["Tag"].strip()].append(float(r["TsTo"]))
    during = [sum(p["tsto"] <= t <= end(n) for t in other[p["tag"]]) for _, _, _, (p, c, n) in primary]
    in_gap = [
        sum(end(p) < t < c["tsto"] or end(c) < t < n["tsto"] for t in other[p["tag"]])
        for _, _, _, (p, c, n) in primary
    ]
    a["S19A_NO_OTHER_CODA"] = recompute([it for it, k in zip(primary, during) if not k], {})

    # score.py matches triples by click counts, gaps and length. Here: rows by start time, with the
    # known 7,446.3355 s offset of sw133a in S01 taken off (tools/known-faults.csv).
    in_s19a: dict[int, int] = {}
    longer = 0
    for r in s01:
        t = r["tsto"] - (7446.3355 if r["tag"].startswith("sw133a") else 0.0)
        for b in s19a:
            if b["tag"] == r["tag"][:6] and abs(b["tsto"] - t) < 0.005:
                longer += b["dur"] > r["dur"] + 0.1
                if b["nc"] == r["nc"]:
                    in_s19a[r["row_idx"]] = b["row_idx"]
    pairs = {tuple(in_s19a.get(r["row_idx"]) for r in it[3]) for it in interior(s01, 10.0)[0]}
    a["S19A_SHARED_WITH_S01"] = recompute([it for it in primary if tuple(r["row_idx"] for r in it[3]) in pairs], {})

    centred = centre(primary)[0]
    by_type = breakdown(centred, lambda c: c["ct"] if c["ct_ok"] else None, 30)
    kept = {r["group"] for r in by_type}
    no_date = sum(not r["Tag"].strip() or clean_date(r["Date"]) is None for r in focal)
    no_rec = sum(not r["REC"].strip() for r in whale1)

    got = {
        "meta": {
            "experiment": "pre-post-pause-asymmetry",
            "boot_b": DRAWS,
            "boot_seed": BOOT_SEED,
            "perm_p": DRAWS,
            "perm_seed": PERM_SEED,
            "verified_shas": shas,
        },
        "load_stats": {
            "s19a": {
                "total_rows": len(raw_s19a),
                "focal_rows": len(focal),
                "eligible_rows": len(s19a),
                "dropped_bad_date_or_tag": no_date,
                "dropped_bad_timing_or_clicks": len(focal) - no_date - len(s19a),
            },
            "s19a_cross_tag_dups": dup_info,
            "s01_dialogues": {
                "total_rows": len(raw_s01),
                "whale1_rows": len(whale1),
                "eligible_rows": len(s01),
                "dropped_bad_rec": no_rec,
                "dropped_bad_timing_or_clicks": len(whale1) - no_rec - len(s01),
            },
        },
        "added_counts": {
            "triples_with_other_coda_start": sum(k > 0 for k in during),
            "triples_with_other_coda_start_in_a_gap": sum(k > 0 for k in in_gap),
            "s19a_codas_longer_than_same_start_in_s01": longer,
        },
        "added_after_scoring": [k for k in want["analyses"] if k not in PLANNED],
        "verdict": derive_verdict(a),
        "analyses": a,
        "breakdowns": {
            "S19A_PRIMARY_PER_WHALE": breakdown(centred, lambda c: c["whale"], 30),
            "S19A_PRIMARY_PER_TYPE": by_type,
            "ADDED_PER_TYPE_CENTRED": breakdown(
                centre(typed)[0], lambda c: c["ct"] if c["ct"] in kept else None, 2
            ),
            "ADDED_PER_TYPE_REGROUPED": breakdown(
                centred, lambda c: c["ct"] if c["ct_ok"] else None, 30, regroup=True
            ),
        },
    }

    bad = compare(want, got)
    if bad:
        raise AssertionError(f"{len(bad)} values differ, first: " + "; ".join(sorted(bad)[:5]))
    print(f"PASS: every value of results.json came out again ({len(a)} runs, verdict {got['verdict']['verdict']}).")
    if args.self_test:
        print(f"PASS: self-test, {self_test(want, got)} single changes were all noticed.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        sys.exit(1)
