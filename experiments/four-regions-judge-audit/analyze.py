#!/usr/bin/env python3
"""Audit of the T-5592 single-microphone judge (follow >= 0.15, twice <= 0.5)
against four-microphone SADEON and S-AEON ground truth.

Implements every rule, checksum, formula, bootstrap seed, and verdict threshold
locked in experiments/four-regions-judge-audit/plan.md using Python 3 stdlib only,
plus post-cross-audit sensitivity checks (literal >= 26 ms cutoff, D > 0 vs D > 0.05
deconvolution cutoffs, exact Manski Youden J bounds, >= 2 vs == 1 whale contrast,
and T-5592 neighbor-bad / harmonic-comb breakdowns).

Usage:
    python3 -I -B experiments/four-regions-judge-audit/analyze.py
    python3 -I -B experiments/four-regions-judge-audit/analyze.py --no-write
"""
from __future__ import annotations

import argparse
import collections
import csv
import datetime as dt
import difflib
import gzip
import hashlib
import math
import pathlib
import random
import sys
from typing import Any

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]

# Locked input manifest (exact hashes from plan.md Section 2)
LOCKED_INPUTS = {
    "known_lines": (
        "experiments/california-four/known_lines.csv.gz",
        80371,
        5307,
        "76bc80c4ae8b649d6cea9348d09ec968293adec563146521fa454f898937335e",
    ),
    "atlantic_lines": (
        "experiments/mended-finder/mended/atlantic-lines.csv.gz",
        91405,
        7274,
        "1cbb576f4b1de9337ea32304002f11e78fb1e902d8e6286136facb0e2f2f9404",
    ),
    "atlantic_recordings": (
        "experiments/mended-finder/mended/atlantic-recordings.csv.gz",
        14069,
        205,
        "6fd0eb5cbcd5d68259bc3b014b700a8e076eaebee332148ba63ddc5cd19cc2df",
    ),
    "atlantic_minutes": (
        "experiments/mended-finder/mended/atlantic-minutes.csv.gz",
        16951,
        923,
        "bd348714452626b348fca04ba1690d3dc1ed4969c3591be8012fbf07955c88d6",
    ),
    "atlantic_tails": (
        "experiments/mended-finder/mended/atlantic-tails.csv.gz",
        54093,
        3444,
        "1a719024315f1e257b7a5c3bbdf084c019b8490f66c69947353d843dcf48e887",
    ),
    "six_test": (
        "experiments/six-regions/test.csv",
        22557,
        140,
        "1f12c1d32852c81d331445854fc2238e3d49def8a44d12241a83f29d0bd3a35b",
    ),
    "six_recorders": (
        "experiments/six-regions/recorders.csv",
        3029,
        26,
        "0c0810627f20ff72732cf0021580d22efe772bb6d78908fd82984cdd6b72d227",
    ),
    "six_said": (
        "experiments/six-regions/new/islands-said.csv.gz",
        217367,
        8905,
        "a4e0e61ea20d2db3a88aa8bb40d8d3a088fc7ca5e584d165196824dfeba19d43",
    ),
    "six_recordings": (
        "experiments/six-regions/new/islands-recordings.csv.gz",
        10207,
        140,
        "df3e2995af011a221a2501fa4f22ccd8154197df73efaf8e315957211da1b1aa",
    ),
}
LOCKED_REFS = {
    "known_txt": (
        "experiments/california-four/known.txt",
        519,
        "6eeed7a80606216d85663df12a9540883a4df3165898147b69f053db5c29c754",
    ),
    "six_count_txt": (
        "experiments/six-regions/new/count.txt",
        17521,
        "2e1046740d8ac3e038c77b2e5a3396faaf6d0cb5b324714b9d8d7965fc216290",
    ),
}

# Constants locked in plan.md
SURE = 0.15
BEAT = 0.50
SHIP_LIMIT = 4.41
NOBEAT_HALF = 0.50
NOBEAT_FEW = 3
NOBEAT_WIDE = 60.0
SOUND_SPEED_M_PER_MS = 1.5

VOTE_PLACES = frozenset({
    "BLE2018-384",
    "BLE2019-705",
    "SAV2018-509",
    "WIL2018-504",
    "HAT2018-501",
    "HAT2019-378",
    "VAC2018-510",
    "VAC2019-510",
})
REGIONS = ("American Samoa", "Blake Plateau", "Onslow Bay", "Point Sur")

B_MAIN = 10000
B_CONT = 2000
SEED_SADEON_DATE = 20270102
SEED_SADEON_WEEK = 20270103
SEED_SADEON_RDAY = 20270104
SEED_SIX_ALL_WEEK = 20270105
SEED_SIX_ALL_DATE = 20270106
SEED_SIX_REG_WEEK_BASE = 20270110
SEED_SIX_REG_DATE_BASE = 20270120
SEED_SADEON_CONT = 20270130


def sha256_file(path: pathlib.Path) -> tuple[int, str]:
    data = path.read_bytes()
    return len(data), hashlib.sha256(data).hexdigest()


def load_csv(rel_path: str) -> list[dict[str, str]]:
    path = REPO / rel_path
    opener = gzip.open if rel_path.endswith(".gz") else open
    with opener(path, "rt", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def fnum(val: str) -> float:
    return float(val) if val not in ("", None) else math.nan


def fmt(val: float, digits: int = 2, signed: bool = False) -> str:
    if val is None or math.isnan(val) or math.isinf(val):
        return "NA"
    spec = f"+.{digits}f" if signed else f".{digits}f"
    s = format(val, spec)
    if s in ("-0.00", "-0.000", "-0.0000", "-0.0", "-0.00000"):
        s = ("+" if signed else "") + s[1:]
    return s


def fmt_pct(prop: float, digits: int = 2, signed: bool = False) -> str:
    if prop is None or math.isnan(prop) or math.isinf(prop):
        return "NA"
    return fmt(100.0 * prop, digits=digits, signed=signed)


def quantile_type7(sorted_vals: list[float], q: float) -> float:
    m = len(sorted_vals)
    if m == 0:
        return math.nan
    if m == 1:
        return sorted_vals[0]
    h = q * (m - 1)
    lo = math.floor(h)
    hi = math.ceil(h)
    return sorted_vals[lo] + (h - lo) * (sorted_vals[hi] - sorted_vals[lo])


def ci95(vals: list[float]) -> tuple[float, float, int]:
    finite = sorted(v for v in vals if not math.isnan(v) and not math.isinf(v))
    if not finite:
        return math.nan, math.nan, 0
    return quantile_type7(finite, 0.025), quantile_type7(finite, 0.975), len(finite)


def boot_pvalue(vals: list[float]) -> float:
    finite = [v for v in vals if not math.isnan(v) and not math.isinf(v)]
    m = len(finite)
    if m == 0:
        return math.nan
    le0 = sum(1 for v in finite if v <= 0.0)
    ge0 = sum(1 for v in finite if v >= 0.0)
    return min(1.0, (2 * min(le0, ge0) + 1) / (m + 1))


def make_cluster_draws(n_clusters: int, b_runs: int, seed: int) -> list[list[tuple[int, int]]]:
    rng = random.Random(seed)
    draws: list[list[tuple[int, int]]] = []
    for _ in range(b_runs):
        counts: dict[int, int] = {}
        for _ in range(n_clusters):
            idx = rng.randrange(n_clusters)
            counts[idx] = counts.get(idx, 0) + 1
        draws.append(list(counts.items()))
    return draws


def apply_nobeat_flags(
    rows: list[dict[str, Any]],
    block_key_fn,
    flag_col: str = "in_beat_cluster",
    store_counts: bool = True,
) -> None:
    """Tabular simulation of no_beat.py:drop() on published CSV `twice` values."""
    blocks: dict[Any, list[dict[str, Any]]] = collections.defaultdict(list)
    for r in rows:
        blocks[block_key_fn(r)].append(r)
    for block in blocks.values():
        n = len(block)
        mids = [r["mid"] for r in block]
        bad_t = [1 if r["twice"] > NOBEAT_HALF else 0 for r in block]
        for i, r in enumerate(block):
            mi = mids[i]
            n_near = 0
            n_bad = 0
            for j in range(n):
                if abs(mids[j] - mi) <= NOBEAT_WIDE:
                    n_near += 1
                    n_bad += bad_t[j]
            if store_counts:
                r["nb_near_60s"] = n_near
                r["nb_bad_60s"] = n_bad
            if n < NOBEAT_FEW or not bad_t[i]:
                r[flag_col] = 0
            else:
                r[flag_col] = 1 if (n_bad >= NOBEAT_FEW and 2 * n_bad >= n_near) else 0


def annotate_local_and_track_features(rows: list[dict[str, Any]], group_key_fn) -> None:
    """Annotate lines_within_15s, has_2x_line, has_half_line, track_span_s, track_lines."""
    groups: dict[Any, list[dict[str, Any]]] = collections.defaultdict(list)
    for r in rows:
        groups[group_key_fn(r)].append(r)
    for grp in groups.values():
        n = len(grp)
        mids = [r["mid"] for r in grp]
        mss = [r["ms"] for r in grp]
        ways = [r["way"] for r in grp]
        adj: list[list[int]] = [[] for _ in range(n)]
        for i in range(n):
            within = 0
            h2x = 0
            hhalf = 0
            mi, msi, wi = mids[i], mss[i], ways[i]
            for j in range(n):
                dt_ij = abs(mids[j] - mi)
                if dt_ij <= 15.0:
                    within += 1
                    if j != i:
                        if abs(mss[j] - 2.0 * msi) <= 6.0:
                            h2x = 1
                        if abs(2.0 * mss[j] - msi) <= 6.0:
                            hhalf = 1
                if j > i and 0.0 < dt_ij <= 35.0:
                    pred_j = msi + wi * (mids[j] - mi)
                    pred_i = mss[j] + ways[j] * (mi - mids[j])
                    if abs(mss[j] - pred_j) <= 6.0 or abs(msi - pred_i) <= 6.0:
                        adj[i].append(j)
                        adj[j].append(i)
            grp[i]["lines_within_15s"] = within
            grp[i]["multi_line"] = 1 if within >= 2 else 0
            grp[i]["has_2x_line"] = h2x
            grp[i]["has_half_line"] = hhalf
        visited = [False] * n
        for i in range(n):
            if visited[i]:
                continue
            comp = []
            stack = [i]
            visited[i] = True
            while stack:
                u = stack.pop()
                comp.append(u)
                for v in adj[u]:
                    if not visited[v]:
                        visited[v] = True
                        stack.append(v)
            span = max(mids[u] for u in comp) - min(mids[u] for u in comp)
            clen = len(comp)
            for u in comp:
                grp[u]["track_span_s"] = span
                grp[u]["track_lines"] = clen


def sadeon_date_key(rec: str) -> str:
    return rec.rsplit("_", 1)[1][:8]


def sadeon_rday_key(rec: str) -> str:
    place, stamp = rec.rsplit("_", 1)
    return f"{place}_{stamp[:8]}"


def sadeon_week_key(rec: str) -> str:
    place, stamp = rec.rsplit("_", 1)
    d = dt.datetime.strptime(stamp[:8], "%Y%m%d")
    return f"{place}_{d.strftime('%G-%V')}"


def six_rec_name(row: dict[str, str]) -> str:
    parts = row["file"].split("/")[-1].split(".")[0].split("_")
    return f"p_{row['deployment']}_20{parts[-2]}_{parts[-1]}"


def six_week_key(rec: str) -> str:
    site, dstr, _ = rec.rsplit("_", 2)
    d = dt.datetime.strptime(dstr, "%Y%m%d")
    return f"{site}_{d.strftime('%G-%V')}"


def six_date_key(rec: str) -> str:
    _, dstr, _ = rec.rsplit("_", 2)
    return dstr


def judge_pass(r: dict[str, Any], rule: str, late: bool = False) -> bool:
    if not late:
        ok_f = r["follow"] >= SURE
        if rule == "follow_only":
            return ok_f
        return ok_f and (r["twice"] <= BEAT)
    ok_w = r["wrong"] >= SURE
    if rule == "follow_only":
        return ok_w
    return ok_w and (r["wrong_twice"] <= BEAT)


def confusion_from_counts(tp: int, fn: int, fp: int, tn: int) -> dict[str, float]:
    n1 = tp + fn
    n0 = fp + tn
    n_ask = n1 + n0
    tpr = tp / n1 if n1 > 0 else math.nan
    fnr = fn / n1 if n1 > 0 else math.nan
    fpr = fp / n0 if n0 > 0 else math.nan
    tnr = tn / n0 if n0 > 0 else math.nan
    ppv = tp / (tp + fp) if (tp + fp) > 0 else math.nan
    npv = tn / (tn + fn) if (tn + fn) > 0 else math.nan
    youden = (tpr - fpr) if (not math.isnan(tpr) and not math.isnan(fpr)) else math.nan
    amp = (1.0 / youden) if (not math.isnan(youden) and youden > 0.0) else math.nan
    pi = n1 / n_ask if n_ask > 0 else math.nan
    p_obs = (tp + fp) / n_ask if n_ask > 0 else math.nan
    return {
        "tp": tp, "fn": fn, "fp": fp, "tn": tn, "n1": n1, "n0": n0, "n_ask": n_ask,
        "tpr": tpr, "fnr": fnr, "fpr": fpr, "tnr": tnr, "ppv": ppv, "npv": npv,
        "youden": youden, "amp": amp, "pi": pi, "p_obs": p_obs,
    }


def cluster_confusion_table(
    rows: list[dict[str, Any]],
    clusters: list[str],
    cluster_fn,
    truth_col: str,
    rule: str,
) -> tuple[list[tuple[int, int, int, int]], tuple[int, int, int, int]]:
    c_idx = {c: i for i, c in enumerate(clusters)}
    per_c = [[0, 0, 0, 0] for _ in clusters]
    for r in rows:
        y = r[truth_col]
        if y not in (0, 1):
            continue
        j = 1 if judge_pass(r, rule) else 0
        slot = 0 if (y == 1 and j == 1) else 1 if (y == 1 and j == 0) else 2 if (y == 0 and j == 1) else 3
        per_c[c_idx[cluster_fn(r)]][slot] += 1
    tuples = [tuple(x) for x in per_c]
    tot = (
        sum(x[0] for x in tuples),
        sum(x[1] for x in tuples),
        sum(x[2] for x in tuples),
        sum(x[3] for x in tuples),
    )
    return tuples, tot


def eval_confusion_draws(
    per_c: list[tuple[int, int, int, int]],
    draws: list[list[tuple[int, int]]],
) -> dict[str, list[float]]:
    tprs, fprs, youdens, ppvs = [], [], [], []
    for draw in draws:
        tp = fn = fp = tn = 0
        for idx, mult in draw:
            c0, c1, c2, c3 = per_c[idx]
            tp += mult * c0
            fn += mult * c1
            fp += mult * c2
            tn += mult * c3
        n1 = tp + fn
        n0 = fp + tn
        tpr = tp / n1 if n1 > 0 else math.nan
        fpr = fp / n0 if n0 > 0 else math.nan
        tprs.append(tpr)
        fprs.append(fpr)
        youdens.append(tpr - fpr if (not math.isnan(tpr) and not math.isnan(fpr)) else math.nan)
        ppvs.append(tp / (tp + fp) if (tp + fp) > 0 else math.nan)
    return {"tpr": tprs, "fpr": fprs, "youden": youdens, "ppv": ppvs}


def rogan_gladen_point(p_obs: float, tpr: float, fpr: float) -> tuple[float, float, str]:
    d = tpr - fpr
    if math.isnan(p_obs) or math.isnan(d):
        return math.nan, math.nan, "NA"
    if d <= 0.0:
        return math.nan, math.nan, "NON_POSITIVE_SEPARATION"
    p_raw = (p_obs - fpr) / d
    p_clip = min(1.0, max(0.0, p_raw))
    if p_obs > tpr:
        status = "UPPER_BOUNDARY_VIOLATION"
    elif p_obs < fpr:
        status = "LOWER_BOUNDARY_VIOLATION"
    elif d < 0.15:
        status = "WEAK_SEPARATION"
    else:
        status = "IDENTIFIABLE_INTERIOR"
    return p_raw, p_clip, status


def weighted_median(sorted_pairs: list[tuple[float, int]]) -> float:
    """Exact ordinary median of integer-multiplicity expanded sample."""
    total_w = sum(w for _, w in sorted_pairs)
    if total_w <= 0:
        return math.nan
    if total_w % 2 == 1:
        target = total_w // 2
        acc = 0
        for val, w in sorted_pairs:
            acc += w
            if acc > target:
                return val
    target_lo = total_w // 2 - 1
    target_hi = total_w // 2
    acc = 0
    v_lo = None
    for val, w in sorted_pairs:
        acc += w
        if v_lo is None and acc > target_lo:
            v_lo = val
        if acc > target_hi:
            return 0.5 * (v_lo + val)
    return math.nan


def weighted_cliffs_delta(
    sorted_x: list[tuple[float, int]],
    sorted_y: list[tuple[float, int]],
) -> float:
    """Exact O(n+m) weighted Cliff's delta (x > y minus x < y) / (Wx * Wy)."""
    wx = sum(w for _, w in sorted_x)
    wy = sum(w for _, w in sorted_y)
    if wx <= 0 or wy <= 0:
        return math.nan
    gt = 0
    lt = 0
    j = 0
    m = len(sorted_y)
    cum_y = 0
    for xv, xw in sorted_x:
        if xw == 0:
            continue
        while j < m and sorted_y[j][0] < xv:
            cum_y += sorted_y[j][1]
            j += 1
        eq_y = 0
        k = j
        while k < m and sorted_y[k][0] == xv:
            eq_y += sorted_y[k][1]
            k += 1
        gt += xw * cum_y
        lt += xw * (wy - cum_y - eq_y)
    return (gt - lt) / (wx * wy)


def binary_feature_stats(
    rows: list[dict[str, Any]],
    feat_fn,
    clusters: list[str],
    cluster_fn,
    draws: list[list[tuple[int, int]]],
) -> dict[str, Any]:
    """Compare twice > 0.5 drop rate for feat == 1 vs feat == 0 with cluster CI."""
    c_idx = {c: i for i, c in enumerate(clusters)}
    per_c = [[0, 0, 0, 0] for _ in clusters]
    for r in rows:
        fval = feat_fn(r)
        if fval is None:
            continue
        drop = 1 if r["twice"] > BEAT else 0
        ci = c_idx[cluster_fn(r)]
        if fval:
            per_c[ci][0] += drop
            per_c[ci][1] += 1
        else:
            per_c[ci][2] += drop
            per_c[ci][3] += 1
    d1 = sum(x[0] for x in per_c)
    n1 = sum(x[1] for x in per_c)
    d0 = sum(x[2] for x in per_c)
    n0 = sum(x[3] for x in per_c)
    r1 = d1 / n1 if n1 > 0 else math.nan
    r0 = d0 / n0 if n0 > 0 else math.nan
    diff = (r1 - r0) if (not math.isnan(r1) and not math.isnan(r0)) else math.nan
    k1 = n1 - d1
    k0 = n0 - d0
    haldane = 0
    if n1 == 0 or n0 == 0:
        or_val = math.nan
    elif min(d1, k1, d0, k0) == 0:
        haldane = 1
        or_val = ((d1 + 0.5) * (k0 + 0.5)) / ((k1 + 0.5) * (d0 + 0.5))
    else:
        or_val = (d1 * k0) / (k1 * d0)
    diffs = []
    for draw in draws:
        ad1 = an1 = ad0 = an0 = 0
        for idx, mult in draw:
            c0, c1, c2, c3 = per_c[idx]
            ad1 += mult * c0
            an1 += mult * c1
            ad0 += mult * c2
            an0 += mult * c3
        if an1 > 0 and an0 > 0:
            diffs.append(ad1 / an1 - ad0 / an0)
    lo, hi, m_valid = ci95(diffs)
    pval = boot_pvalue(diffs)
    return {
        "d1": d1, "n1": n1, "d0": d0, "n0": n0, "r1": r1, "r0": r0,
        "diff": diff, "diff_lo": lo, "diff_hi": hi, "p_boot": pval,
        "or": or_val, "haldane": haldane, "m_valid": m_valid,
    }


def continuous_feature_stats(
    rows: list[dict[str, Any]],
    feat_fn,
    clusters: list[str],
    cluster_fn,
    draws_cont: list[list[tuple[int, int]]],
) -> dict[str, Any]:
    """Compare continuous feature between dropped (twice > 0.5) and kept (twice <= 0.5)."""
    c_idx = {c: i for i, c in enumerate(clusters)}
    drop_items: list[tuple[float, int]] = []
    keep_items: list[tuple[float, int]] = []
    for r in rows:
        v = feat_fn(r)
        if v is None or math.isnan(v):
            continue
        ci = c_idx[cluster_fn(r)]
        if r["twice"] > BEAT:
            drop_items.append((float(v), ci))
        else:
            keep_items.append((float(v), ci))
    drop_items.sort(key=lambda t: t[0])
    keep_items.sort(key=lambda t: t[0])
    dv = [x[0] for x in drop_items]
    kv = [x[0] for x in keep_items]
    nd, nk = len(dv), len(kv)
    if nd == 0 or nk == 0:
        return {
            "nd": nd, "nk": nk,
            "med_d": math.nan, "q25_d": math.nan, "q75_d": math.nan,
            "med_k": math.nan, "q25_k": math.nan, "q75_k": math.nan,
            "diff_med": math.nan, "dm_lo": math.nan, "dm_hi": math.nan,
            "delta": math.nan, "cd_lo": math.nan, "cd_hi": math.nan,
            "p_boot_cd": math.nan, "m_valid": 0,
        }
    med_d = quantile_type7(dv, 0.5)
    q25_d = quantile_type7(dv, 0.25)
    q75_d = quantile_type7(dv, 0.75)
    med_k = quantile_type7(kv, 0.5)
    q25_k = quantile_type7(kv, 0.25)
    q75_k = quantile_type7(kv, 0.75)
    diff_med = med_d - med_k
    delta = weighted_cliffs_delta([(v, 1) for v in dv], [(v, 1) for v in kv])

    def compress(items: list[tuple[float, int]]) -> list[tuple[float, list[tuple[int, int]]]]:
        out: list[tuple[float, list[tuple[int, int]]]] = []
        i = 0
        while i < len(items):
            v = items[i][0]
            cc: dict[int, int] = {}
            while i < len(items) and items[i][0] == v:
                ci = items[i][1]
                cc[ci] = cc.get(ci, 0) + 1
                i += 1
            out.append((v, list(cc.items())))
        return out

    cd_groups = compress(drop_items)
    ck_groups = compress(keep_items)
    dm_draws = []
    cd_draws = []
    n_c = len(clusters)
    mult_arr = [0] * n_c
    for draw in draws_cont:
        for idx, mult in draw:
            mult_arr[idx] = mult
        sx = []
        for v, clist in cd_groups:
            w = 0
            for ci, cnt in clist:
                w += mult_arr[ci] * cnt
            if w:
                sx.append((v, w))
        sy = []
        for v, clist in ck_groups:
            w = 0
            for ci, cnt in clist:
                w += mult_arr[ci] * cnt
            if w:
                sy.append((v, w))
        for idx, _ in draw:
            mult_arr[idx] = 0
        if sx and sy:
            dm_draws.append(weighted_median(sx) - weighted_median(sy))
            cd_draws.append(weighted_cliffs_delta(sx, sy))
    dm_lo, dm_hi, m_valid = ci95(dm_draws)
    cd_lo, cd_hi, _ = ci95(cd_draws)
    p_cd = boot_pvalue(cd_draws)
    return {
        "nd": nd, "nk": nk,
        "med_d": med_d, "q25_d": q25_d, "q75_d": q75_d,
        "med_k": med_k, "q25_k": q25_k, "q75_k": q75_k,
        "diff_med": diff_med, "dm_lo": dm_lo, "dm_hi": dm_hi,
        "delta": delta, "cd_lo": cd_lo, "cd_hi": cd_hi,
        "p_boot_cd": p_cd, "m_valid": m_valid,
    }


def run_audit() -> str:
    lines: list[str] = []
    add = lines.append

    # =========================================================================
    # SECTION 1: INPUT INTEGRITY & SCHEMA VERIFICATION
    # =========================================================================
    add("# SECTION 1: INPUT_SHA256")
    raw_tables: dict[str, list[dict[str, str]]] = {}
    for key, (rel_path, exp_bytes, exp_rows, exp_sha) in LOCKED_INPUTS.items():
        nbytes, digest = sha256_file(REPO / rel_path)
        assert nbytes == exp_bytes, f"{rel_path}: size {nbytes} != {exp_bytes}"
        assert digest == exp_sha, f"{rel_path}: sha256 {digest} != {exp_sha}"
        rows = load_csv(rel_path)
        assert len(rows) == exp_rows, f"{rel_path}: rows {len(rows)} != {exp_rows}"
        raw_tables[key] = rows
        add(f"INPUT_SHA256 | key={key} | path={rel_path} | bytes={nbytes} | rows={len(rows)} | sha256={digest}")
    for key, (rel_path, exp_bytes, exp_sha) in LOCKED_REFS.items():
        nbytes, digest = sha256_file(REPO / rel_path)
        assert nbytes == exp_bytes, f"{rel_path}: size {nbytes} != {exp_bytes}"
        assert digest == exp_sha, f"{rel_path}: sha256 {digest} != {exp_sha}"
        add(f"REF_SHA256 | key={key} | path={rel_path} | bytes={nbytes} | sha256={digest}")

    # Build enriched Atlantic 4-mic (SADEON + S-AEON) line records (1-to-1 join)
    atl_lines_map: dict[tuple[str, str, str, str, str, str], dict[str, str]] = {}
    for r in raw_tables["atlantic_lines"]:
        if r["finder"] in ("old", "new"):
            k = (r["recording"], r["finder"], r["mid"], r["ms"], r["way"], r["score"])
            assert k not in atl_lines_map, f"duplicate key in atlantic-lines: {k}"
            atl_lines_map[k] = r
    atl_recs_map = {r["recording"]: r for r in raw_tables["atlantic_recordings"]}
    atl_tails_map: dict[tuple[str, str, str, str], dict[str, str]] = {}
    for r in raw_tables["atlantic_tails"]:
        if r["finder"] in ("old", "new"):
            k = (r["recording"], r["finder"], r["mid"], r["ms"])
            assert k not in atl_tails_map, f"duplicate tail key: {k}"
            atl_tails_map[k] = r
    atl_mins_by_rec: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)
    for r in raw_tables["atlantic_minutes"]:
        atl_mins_by_rec[r["recording"]].append({
            "whale": int(r["whale"]),
            "mid": float(r["mid"]),
            "ms": float(r["ms"]),
            "pairs": int(r["pairs"]),
            "whales": int(r["whales"]),
            "range": fnum(r["range"]),
            "depth": fnum(r["depth"]),
            "level": fnum(r["level"]),
        })

    sadeon_rows: list[dict[str, Any]] = []
    for r in raw_tables["known_lines"]:
        k6 = (r["recording"], r["finder"], r["mid"], r["ms"], r["way"], r["score"])
        assert k6 in atl_lines_map, f"missing Atlantic line join: {k6}"
        al = atl_lines_map[k6]
        ans = int(al["answer"])
        sid = int(al["side"])
        backed = 1 if (1 in (ans, sid)) else 0 if (0 in (ans, sid)) else -1
        four = int(r["four"])
        assert four == backed, f"four != backed on {k6}: {four} vs {backed}"
        rec_meta = atl_recs_map[r["recording"]]
        assert rec_meta["error"] == "", f"unexpected Atlantic recording error on {r['recording']}"
        depth_m = float(rec_meta["depth"])
        seconds = float(rec_meta["seconds"])
        clicks = int(rec_meta["clicks"])
        ms_val = float(r["ms"])
        mid_val = float(r["mid"])
        way_val = float(r["way"])
        t_2way = 2.0 * depth_m / SOUND_SPEED_M_PER_MS

        cands_any = [m for m in atl_mins_by_rec.get(r["recording"], []) if abs(m["mid"] - mid_val) <= 20.0]
        min_whales_any = max((m["whales"] for m in cands_any), default=0)
        matched = []
        for m in cands_any:
            err = abs(ms_val + way_val * (m["mid"] - mid_val) - 1.0 - m["ms"])
            if err < 4.0:
                matched.append((err, abs(m["mid"] - mid_val), m["whale"], m))
        matched.sort(key=lambda t: (t[0], t[1], t[2]))
        bm = matched[0][3] if matched else None

        tl = atl_tails_map.get((r["recording"], r["finder"], r["mid"], r["ms"]))
        pairs_4 = int(al["pairs"])
        above_4 = int(al["above"])
        sadeon_rows.append({
            "recording": r["recording"],
            "place": rec_meta["place"],
            "is_vote": 1 if rec_meta["place"] in VOTE_PLACES else 0,
            "finder": r["finder"],
            "mid": mid_val,
            "ms": ms_val,
            "way": way_val,
            "abs_way": abs(way_val),
            "score": float(r["score"]),
            "four": four,
            "answer": ans,
            "side": sid,
            "is_side_only": 1 if (four == 1 and ans != 1) else 0,
            "follow": float(r["follow"]),
            "wrong": float(r["wrong"]),
            "twice": float(r["twice"]),
            "pairs": pairs_4,
            "above": above_4,
            "above_ratio": above_4 / max(pairs_4, 1),
            "depth_m": depth_m,
            "is_shallow": 1 if depth_m < 300.0 else 0,
            "is_deep": 1 if depth_m >= 460.0 else 0,
            "delay_to_2way": ms_val / t_2way,
            "click_rate_s": clicks / seconds,
            "rec_whales": int(rec_meta["whales"]),
            "min_whales_any": min_whales_any,
            "multi_whale_min": 1 if min_whales_any >= 2 else 0,
            "whale_range_m": bm["range"] if bm else math.nan,
            "whale_depth_m": bm["depth"] if bm else math.nan,
            "whale_level_db": bm["level"] if bm else math.nan,
            "matched_whales": bm["whales"] if bm else math.nan,
            "matched_pairs": bm["pairs"] if bm else math.nan,
            "tail_ms": float(tl["tail_ms"]) if tl else math.nan,
            "tail_out": float(tl["out"]) if tl else math.nan,
            "tail_clicks": int(tl["clicks"]) if tl else math.nan,
            "cal_date": sadeon_date_key(r["recording"]),
            "rec_day": sadeon_rday_key(r["recording"]),
            "rec_week": sadeon_week_key(r["recording"]),
        })

    assert len(sadeon_rows) == 5307
    apply_nobeat_flags(sadeon_rows, lambda r: (r["recording"], r["finder"]))
    # Also compute literal ms >= 26.0 tabular no_beat simulation (sensitivity to plan.md:67 erratum)
    sadeon_ge26_rows = [r for r in sadeon_rows if r["ms"] >= 26.0]
    apply_nobeat_flags(sadeon_ge26_rows, lambda r: (r["recording"], r["finder"]), flag_col="in_beat_cluster_ge26", store_counts=False)
    for r in sadeon_rows:
        if r["ms"] < 26.0:
            r["in_beat_cluster_ge26"] = 0
    annotate_local_and_track_features(sadeon_rows, lambda r: (r["recording"], r["finder"]))

    sadeon_dates = sorted({r["cal_date"] for r in sadeon_rows})
    sadeon_weeks = sorted({r["rec_week"] for r in sadeon_rows})
    sadeon_rdays = sorted({r["rec_day"] for r in sadeon_rows})
    assert len(sadeon_dates) == 152 and len(sadeon_weeks) == 129 and len(sadeon_rdays) == 160
    sadeon_rec_total = sum(1 for r in atl_recs_map.values() if r["place"] in VOTE_PLACES)
    aeon_rec_total = sum(1 for r in atl_recs_map.values() if r["place"] not in VOTE_PLACES)
    sadeon_line_total = sum(1 for r in sadeon_rows if r["is_vote"] == 1)
    aeon_line_total = sum(1 for r in sadeon_rows if r["is_vote"] == 0)
    assert (sadeon_rec_total, aeon_rec_total, sadeon_line_total, aeon_line_total) == (145, 60, 4301, 1006)
    add(
        f"SADEON_JOIN | rows={len(sadeon_rows)} | recordings_with_lines={len(sadeon_rdays)} | "
        f"sadeon_recs={sadeon_rec_total} | sadeon_lines={sadeon_line_total} | "
        f"s_aeon_recs={aeon_rec_total} | s_aeon_lines={aeon_line_total} | "
        f"cal_dates={len(sadeon_dates)} | rec_weeks={len(sadeon_weeks)} | "
        f"ms_lt_26_old={sum(1 for r in sadeon_rows if r['finder']=='old' and r['ms']<26.0)} | "
        f"ms_lt_26_new={sum(1 for r in sadeon_rows if r['finder']=='new' and r['ms']<26.0)} | "
        f"tail_matched={sum(1 for r in sadeon_rows if not math.isnan(r['tail_ms']))} | "
        f"whale_min_matched={sum(1 for r in sadeon_rows if not math.isnan(r['whale_range_m']))}"
    )

    # Build enriched T-5592 line records
    six_dep_depth = {r["deployment"]: float(r["depth_m"]) for r in raw_tables["six_recorders"]}
    six_whales_meta: dict[str, dict[str, str]] = {}
    for r in raw_tables["six_test"]:
        if r["kind"] == "whales":
            rec = six_rec_name(r)
            six_whales_meta[rec] = r
    assert len(six_whales_meta) == 120
    six_rec_err = {r["recording"]: r["error"] for r in raw_tables["six_recordings"]}
    for rec in six_whales_meta:
        assert six_rec_err[rec] == "", f"T-5592 recording error: {rec}"

    six_all_rows: list[dict[str, Any]] = []
    for r in raw_tables["six_said"]:
        rec = r["recording"]
        if rec not in six_whales_meta or r["finder"] not in ("old", "new"):
            continue
        meta = six_whales_meta[rec]
        dep = meta["deployment"]
        depth_m = six_dep_depth[dep]
        t_2way = 2.0 * depth_m / SOUND_SPEED_M_PER_MS
        row_val = fnum(r["row"])
        is_ship = 1 if (not math.isnan(row_val) and row_val >= SHIP_LIMIT) else 0
        ms_val = float(r["ms"])
        way_val = float(r["way"])
        six_all_rows.append({
            "recording": rec,
            "region": meta["region"],
            "deployment": dep,
            "finder": r["finder"],
            "piece": int(r["piece"]),
            "mid": float(r["mid"]),
            "ms": ms_val,
            "way": way_val,
            "abs_way": abs(way_val),
            "score": float(r["score"]),
            "sounds": int(r["sounds"]),
            "follow": float(r["follow"]),
            "wrong": float(r["wrong"]),
            "twice": float(r["twice"]),
            "wrong_twice": float(r["wrong_twice"]),
            "in_30s": int(r["in_30s"]),
            "row_strength": row_val,
            "is_ship": is_ship,
            "depth_m": depth_m,
            "delay_to_2way": ms_val / t_2way,
            "rec_week": six_week_key(rec),
            "cal_date": six_date_key(rec),
        })

    # Tabular simulation of Mend 5 no_beat.drop per (recording, piece, finder) before ship filter
    apply_nobeat_flags(six_all_rows, lambda r: (r["recording"], r["piece"], r["finder"]))
    six_clean_rows = [r for r in six_all_rows if not r["is_ship"]]
    annotate_local_and_track_features(six_clean_rows, lambda r: (r["recording"], r["finder"]))

    six_all_weeks = sorted({six_week_key(rec) for rec in six_whales_meta})
    six_all_dates = sorted({six_date_key(rec) for rec in six_whales_meta})
    assert len(six_all_weeks) == 96 and len(six_all_dates) == 117
    hm_total = len({(r["recording"], r["mid"]) for r in six_all_rows})
    hm_clean = len({(r["recording"], r["mid"]) for r in six_clean_rows})
    eq_050_old = [r for r in six_clean_rows if r["finder"] == "old" and r["twice"] == 0.50]
    eq_050_new = [r for r in six_clean_rows if r["finder"] == "new" and r["twice"] == 0.50]
    eq_050_old_nb_gt = sum(1 for r in eq_050_old if r["nb_bad_60s"] >= 3 and 2 * (r["nb_bad_60s"] + 1) >= r["nb_near_60s"])
    add(
        f"T5592_JOIN | whale_recs={len(six_whales_meta)} | rec_weeks={len(six_all_weeks)} | "
        f"cal_dates={len(six_all_dates)} | lines_with_ships={len(six_all_rows)} | "
        f"lines_clean={len(six_clean_rows)} | hm_total={hm_total} | hm_ship_out={hm_total - hm_clean} | "
        f"clean_twice_eq_0.500=(old={len(eq_050_old)},new={len(eq_050_new)},old_borderline_cluster={eq_050_old_nb_gt})"
    )

    # Pre-generate all deterministic cluster bootstrap draw tables
    draws_sadeon_date = make_cluster_draws(len(sadeon_dates), B_MAIN, SEED_SADEON_DATE)
    draws_sadeon_week = make_cluster_draws(len(sadeon_weeks), B_MAIN, SEED_SADEON_WEEK)
    draws_sadeon_rday = make_cluster_draws(len(sadeon_rdays), B_MAIN, SEED_SADEON_RDAY)
    draws_sadeon_cont = make_cluster_draws(len(sadeon_dates), B_CONT, SEED_SADEON_CONT)

    draws_six_all_week = make_cluster_draws(len(six_all_weeks), B_MAIN, SEED_SIX_ALL_WEEK)
    draws_six_all_date = make_cluster_draws(len(six_all_dates), B_MAIN, SEED_SIX_ALL_DATE)
    six_reg_weeks: dict[str, list[str]] = {}
    six_reg_dates: dict[str, list[str]] = {}
    draws_six_reg_week: dict[str, list[list[tuple[int, int]]]] = {}
    draws_six_reg_date: dict[str, list[list[tuple[int, int]]]] = {}
    for idx_r, reg in enumerate(REGIONS):
        r_recs = [rec for rec, m in six_whales_meta.items() if m["region"] == reg]
        wk = sorted({six_week_key(rec) for rec in r_recs})
        dt_k = sorted({six_date_key(rec) for rec in r_recs})
        six_reg_weeks[reg] = wk
        six_reg_dates[reg] = dt_k
        draws_six_reg_week[reg] = make_cluster_draws(len(wk), B_MAIN, SEED_SIX_REG_WEEK_BASE + idx_r)
        draws_six_reg_date[reg] = make_cluster_draws(len(dt_k), B_MAIN, SEED_SIX_REG_DATE_BASE + idx_r)

    # =========================================================================
    # SECTION 2: EXACT REPRODUCTION OF california-four/known.txt
    # =========================================================================
    add("")
    add("# SECTION 2: BASELINE_KNOWN (exact reproduction of experiments/california-four/known.txt)")
    expected_known = {
        ("old", 1): (853, 81, 55),
        ("old", 0): (559, 55, 37),
        ("old", -1): (407, 66, 45),
        ("new", 1): (1722, 76, 51),
        ("new", 0): (933, 46, 36),
        ("new", -1): (833, 42, 37),
    }
    expected_wrong = {"old": "4.0", "new": "5.3"}
    for fnd in ("old", "new"):
        sub = [r for r in sadeon_rows if r["finder"] == fnd]
        wrong_pct = 100.0 * sum(1 for r in sub if r["wrong"] >= SURE) / len(sub)
        assert f"{wrong_pct:.1f}" == expected_wrong[fnd], f"known.txt wrong mismatch for {fnd}"
        add(f"BASELINE_KNOWN_FINDER | finder={fnd} | lines={len(sub)} | wrong_follow_pct={fmt(wrong_pct, 2)}")
        for four_val, label in ((1, "backed"), (0, "not_backed"), (-1, "cannot_be_asked")):
            g = [r for r in sub if r["four"] == four_val]
            n_f = sum(1 for r in g if judge_pass(r, "follow_only"))
            n_ft = sum(1 for r in g if judge_pass(r, "follow_and_twice"))
            p_f = 100.0 * n_f / len(g)
            p_ft = 100.0 * n_ft / len(g)
            exp_n, exp_f, exp_ft = expected_known[(fnd, four_val)]
            assert len(g) == exp_n and round(p_f) == exp_f and round(p_ft) == exp_ft
            add(
                f"BASELINE_KNOWN_STRATUM | finder={fnd} | four={four_val} | label={label} | n={len(g)} | "
                f"follow_n={n_f} | follow_pct={fmt(p_f, 2)} | follow_twice_n={n_ft} | "
                f"follow_twice_pct={fmt(p_ft, 2)} | twice_drop_pp={fmt(p_f - p_ft, 2)}"
            )

    # =========================================================================
    # SECTION 3: EXACT REPRODUCTION OF T-5592 FIND COUNTS
    # =========================================================================
    add("")
    add("# SECTION 3: BASELINE_T5592 (exact reproduction of T-5592 FIND counts; CIs recomputed with locked seeds)")

    def t5592_target_summary(
        subset_rows: list[dict[str, Any]],
        clusters: list[str],
        cluster_fn,
        draws: list[list[tuple[int, int]]],
        rule: str,
        old_arm_filter=lambda r: True,
        new_arm_filter=lambda r: True,
    ) -> dict[str, Any]:
        c_idx = {c: i for i, c in enumerate(clusters)}
        per_c = [[0] * 12 for _ in clusters]
        hm_sets: dict[tuple[int, str], set[tuple[str, float]]] = collections.defaultdict(set)
        for r in subset_rows:
            fnd = r["finder"]
            if fnd == "old" and not old_arm_filter(r):
                continue
            if fnd == "new" and not new_arm_filter(r):
                continue
            ci = c_idx[cluster_fn(r)]
            ok = judge_pass(r, rule, late=False)
            ok_late = judge_pass(r, rule, late=True)
            ok_fol = judge_pass(r, "follow_only", late=False)
            tw_rej = 1 if (ok_fol and r["twice"] > BEAT) else 0
            if fnd == "old":
                per_c[ci][1] += 1
                per_c[ci][0] += 1 if ok else 0
                per_c[ci][8] += 1 if ok_fol else 0
                per_c[ci][9] += tw_rej
                if ok:
                    hm_sets[(ci, "o_hm")].add((r["recording"], r["mid"]))
                if ok_late:
                    hm_sets[(ci, "o_late")].add((r["recording"], r["mid"]))
            else:
                per_c[ci][3] += 1
                per_c[ci][2] += 1 if ok else 0
                per_c[ci][10] += 1 if ok_fol else 0
                per_c[ci][11] += tw_rej
                if ok:
                    hm_sets[(ci, "n_hm")].add((r["recording"], r["mid"]))
                if ok_late:
                    hm_sets[(ci, "n_late")].add((r["recording"], r["mid"]))
        for ci in range(len(clusters)):
            per_c[ci][4] = len(hm_sets[(ci, "o_hm")])
            per_c[ci][5] = len(hm_sets[(ci, "o_late")])
            per_c[ci][6] = len(hm_sets[(ci, "n_hm")])
            per_c[ci][7] = len(hm_sets[(ci, "n_late")])

        tot = [sum(x[k] for x in per_c) for k in range(12)]
        po = tot[0] / tot[1] if tot[1] else math.nan
        pn = tot[2] / tot[3] if tot[3] else math.nan
        dp = pn - po
        hm_gain = 100.0 * ((tot[6] - tot[7]) / max(tot[4] - tot[5], 1e-9) - 1.0)
        o_rej = tot[9] / tot[8] if tot[8] else math.nan
        n_rej = tot[11] / tot[10] if tot[10] else math.nan
        d_rej = o_rej - n_rej

        b_po, b_pn, b_dp, b_hm, b_orej, b_nrej, b_drej = [], [], [], [], [], [], []
        b_mtot_o, b_mtot_n = [], []
        for draw in draws:
            s = [0] * 12
            for idx, mult in draw:
                row_c = per_c[idx]
                for k in range(12):
                    s[k] += mult * row_c[k]
            v_po = s[0] / s[1] if s[1] else math.nan
            v_pn = s[2] / s[3] if s[3] else math.nan
            b_po.append(v_po)
            b_pn.append(v_pn)
            b_dp.append(v_pn - v_po if (not math.isnan(v_po) and not math.isnan(v_pn)) else math.nan)
            b_hm.append(100.0 * ((s[6] - s[7]) / max(s[4] - s[5], 1e-9) - 1.0) if (s[4] - s[5]) > 0 else math.nan)
            v_or = s[9] / s[8] if s[8] else math.nan
            v_nr = s[11] / s[10] if s[10] else math.nan
            b_orej.append(v_or)
            b_nrej.append(v_nr)
            b_drej.append(v_or - v_nr if (not math.isnan(v_or) and not math.isnan(v_nr)) else math.nan)
            b_mtot_o.append(s[1])
            b_mtot_n.append(s[3])
        return {
            "tot": tot,
            "p_old": po, "p_new": pn, "dp": dp, "hm_gain": hm_gain,
            "o_rej": o_rej, "n_rej": n_rej, "d_rej": d_rej,
            "b_p_old": b_po, "b_p_new": b_pn, "b_dp": b_dp, "b_hm": b_hm,
            "b_orej": b_orej, "b_nrej": b_nrej, "b_drej": b_drej,
            "b_m_old": b_mtot_o, "b_m_new": b_mtot_n,
        }

    expected_t5592_ft = {
        "ALL": (1112, 1983, 2143, 3011, 995, 18, 1624, 24),
        "American Samoa": (282, 554, 579, 913, 279, 1, 521, 3),
        "Blake Plateau": (264, 601, 482, 613, 226, 14, 332, 6),
        "Onslow Bay": (152, 297, 361, 530, 145, 0, 302, 3),
        "Point Sur": (414, 531, 721, 955, 345, 3, 469, 12),
    }
    expected_t5592_f_all = (1672, 1983, 2257, 3011, 1397, 20, 1679, 31)

    target_cache: dict[tuple[str, str], dict[str, Any]] = {}
    target_date_cache: dict[tuple[str, str], dict[str, Any]] = {}

    for rule in ("follow_and_twice", "follow_only"):
        for target_name in ("ALL", *REGIONS):
            sub_rows = six_clean_rows if target_name == "ALL" else [r for r in six_clean_rows if r["region"] == target_name]
            wks = six_all_weeks if target_name == "ALL" else six_reg_weeks[target_name]
            drs = draws_six_all_week if target_name == "ALL" else draws_six_reg_week[target_name]
            res = t5592_target_summary(sub_rows, wks, lambda r: r["rec_week"], drs, rule)
            target_cache[(target_name, rule)] = res
            t = res["tot"]
            if rule == "follow_and_twice":
                assert tuple(t[:8]) == expected_t5592_ft[target_name], f"T-5592 mismatch on {target_name}: {t[:8]}"
            elif target_name == "ALL":
                assert tuple(t[:8]) == expected_t5592_f_all, f"T-5592 follow-only mismatch: {t[:8]}"
            dp_lo, dp_hi, _ = ci95(res["b_dp"])
            hm_lo, hm_hi, _ = ci95(res["b_hm"])
            add(
                f"BASELINE_T5592 | target={target_name} | rule={rule} | "
                f"old_conf={t[0]}/{t[1]} ({fmt_pct(res['p_old'])}%) | "
                f"new_conf={t[2]}/{t[3]} ({fmt_pct(res['p_new'])}%) | "
                f"diff_pp={fmt_pct(res['dp'], signed=True)} ({fmt_pct(dp_lo, signed=True)} to {fmt_pct(dp_hi, signed=True)}) | "
                f"old_hm={t[4]}-{t[5]} | new_hm={t[6]}-{t[7]} | "
                f"hm_gain_pct={fmt(res['hm_gain'], 1, signed=True)} ({fmt(hm_lo, 1, signed=True)} to {fmt(hm_hi, 1, signed=True)})"
            )
            if rule == "follow_and_twice":
                rj_lo, rj_hi, _ = ci95(res["b_drej"])
                add(
                    f"T5592_TWICE_REJECTION | target={target_name} | "
                    f"old_rej={t[9]}/{t[8]} ({fmt_pct(res['o_rej'])}%) | "
                    f"new_rej={t[11]}/{t[10]} ({fmt_pct(res['n_rej'])}%) | "
                    f"old_minus_new_pp={fmt_pct(res['d_rej'], signed=True)} ({fmt_pct(rj_lo, signed=True)} to {fmt_pct(rj_hi, signed=True)}) | "
                    f"p_boot={fmt(boot_pvalue(res['b_drej']), 5)}"
                )
            # Calendar-date target cache for ALL and each region (closes plan.md:143)
            dts = six_all_dates if target_name == "ALL" else six_reg_dates[target_name]
            ddr = draws_six_all_date if target_name == "ALL" else draws_six_reg_date[target_name]
            target_date_cache[(target_name, rule)] = t5592_target_summary(sub_rows, dts, lambda r: r["cal_date"], ddr, rule)

    res_ships = t5592_target_summary(
        six_all_rows, six_all_weeks, lambda r: r["rec_week"], draws_six_all_week, "follow_and_twice"
    )
    ts = res_ships["tot"]
    assert tuple(ts[:8]) == (1225, 2313, 2486, 3580, 1081, 18, 1753, 32)
    add(
        f"BASELINE_T5592_WITH_SHIPS | old_conf={ts[0]}/{ts[1]} ({fmt_pct(res_ships['p_old'])}%) | "
        f"new_conf={ts[2]}/{ts[3]} ({fmt_pct(res_ships['p_new'])}%) | "
        f"old_hm={ts[4]}-{ts[5]} | new_hm={ts[6]}-{ts[7]} | hm_gain_pct={fmt(res_ships['hm_gain'], 1, signed=True)}"
    )

    # =========================================================================
    # SECTION 4: TABULAR T-5592 SYMMETRIC-FILTER SIMULATION (old_with_nobeat vs new)
    # =========================================================================
    add("")
    add("# SECTION 4: T5592_SYMMETRIC_NOBEAT (tabular simulation of no_beat.drop on published CSV twice values)")
    sym_all_ft = None
    for target_name in ("ALL", *REGIONS):
        sub_all = six_all_rows if target_name == "ALL" else [r for r in six_all_rows if r["region"] == target_name]
        sub_cln = six_clean_rows if target_name == "ALL" else [r for r in six_clean_rows if r["region"] == target_name]
        o_drop_all = sum(1 for r in sub_all if r["finder"] == "old" and r["in_beat_cluster"])
        o_drop_cln = sum(1 for r in sub_cln if r["finder"] == "old" and r["in_beat_cluster"])
        n_drop_all = sum(1 for r in sub_all if r["finder"] == "new" and r["in_beat_cluster"])
        n_drop_cln = sum(1 for r in sub_cln if r["finder"] == "new" and r["in_beat_cluster"])
        add(
            f"T5592_NOBEAT_COUNTS | target={target_name} | old_dropped_all={o_drop_all} | "
            f"old_dropped_clean={o_drop_cln} | new_retriggered_all={n_drop_all} | new_retriggered_clean={n_drop_cln}"
        )
        wks = six_all_weeks if target_name == "ALL" else six_reg_weeks[target_name]
        drs = draws_six_all_week if target_name == "ALL" else draws_six_reg_week[target_name]
        for rule in ("follow_and_twice", "follow_only"):
            sym = t5592_target_summary(
                sub_cln, wks, lambda r: r["rec_week"], drs, rule,
                old_arm_filter=lambda r: r["in_beat_cluster"] == 0,
                new_arm_filter=lambda r: True,
            )
            t = sym["tot"]
            dp_lo, dp_hi, _ = ci95(sym["b_dp"])
            hm_lo, hm_hi, _ = ci95(sym["b_hm"])
            orig_dp = target_cache[(target_name, rule)]["dp"]
            shrink_pct = (100.0 * (1.0 - sym["dp"] / orig_dp)) if abs(orig_dp) > 1e-12 else math.nan
            if target_name == "ALL" and rule == "follow_and_twice":
                sym_all_ft = sym
            add(
                f"T5592_SYMMETRIC_NOBEAT | target={target_name} | rule={rule} | "
                f"old_nb_conf={t[0]}/{t[1]} ({fmt_pct(sym['p_old'])}%) | "
                f"new_conf={t[2]}/{t[3]} ({fmt_pct(sym['p_new'])}%) | "
                f"diff_pp={fmt_pct(sym['dp'], signed=True)} ({fmt_pct(dp_lo, signed=True)} to {fmt_pct(dp_hi, signed=True)}) | "
                f"gap_reduction_pct={fmt(shrink_pct, 1)} | p_boot={fmt(boot_pvalue(sym['b_dp']), 5)} | "
                f"old_nb_hm={t[4]}-{t[5]} (net={t[4]-t[5]}) | new_hm={t[6]}-{t[7]} (net={t[6]-t[7]}) | "
                f"hm_gain_pct={fmt(sym['hm_gain'], 1, signed=True)} ({fmt(hm_lo, 1, signed=True)} to {fmt(hm_hi, 1, signed=True)})"
            )

    # =========================================================================
    # SECTION 5: SADEON + S-AEON 4-MIC CONFUSION MATRICES (INCLUDING >= 26 MS SENSITIVITY)
    # =========================================================================
    add("")
    add("# SECTION 5: SADEON_CONFUSION (separate arms on Atlantic 4-mic ground truth, 152 calendar-date clusters)")
    arm_rows: dict[str, list[dict[str, Any]]] = {
        "old": [r for r in sadeon_rows if r["finder"] == "old"],
        "new_3mends": [r for r in sadeon_rows if r["finder"] == "new"],
        "new_with_nobeat": [r for r in sadeon_rows if r["finder"] == "new" and r["in_beat_cluster"] == 0],
        "old_with_nobeat": [r for r in sadeon_rows if r["finder"] == "old" and r["in_beat_cluster"] == 0],
    }
    for arm_name, arows in arm_rows.items():
        add(
            f"SADEON_ARM_SIZE | arm={arm_name} | lines={len(arows)} | "
            f"four_pos={sum(1 for r in arows if r['four'] == 1)} | "
            f"four_neg={sum(1 for r in arows if r['four'] == 0)} | "
            f"four_unask={sum(1 for r in arows if r['four'] == -1)} | "
            f"ans_pos={sum(1 for r in arows if r['answer'] == 1)} | "
            f"ans_neg={sum(1 for r in arows if r['answer'] == 0)} | "
            f"ans_unask={sum(1 for r in arows if r['answer'] == -1)} | "
            f"side_only={sum(1 for r in arows if r['is_side_only'] == 1)}"
        )

    conf_cache: dict[tuple[str, str, str], tuple[dict[str, float], dict[str, list[float]]]] = {}
    for truth_name, truth_col in (("four", "four"), ("answer_strict", "answer")):
        for rule in ("follow_only", "follow_and_twice"):
            for arm_name in ("old", "new_3mends", "new_with_nobeat", "old_with_nobeat"):
                per_c, tot = cluster_confusion_table(
                    arm_rows[arm_name], sadeon_dates, lambda r: r["cal_date"], truth_col, rule
                )
                pt = confusion_from_counts(*tot)
                b_dict = eval_confusion_draws(per_c, draws_sadeon_date)
                conf_cache[(arm_name, rule, truth_name)] = (pt, b_dict)
                tpr_lo, tpr_hi, _ = ci95(b_dict["tpr"])
                fpr_lo, fpr_hi, _ = ci95(b_dict["fpr"])
                j_lo, j_hi, _ = ci95(b_dict["youden"])
                add(
                    f"SADEON_CONFUSION | truth={truth_name} | rule={rule} | arm={arm_name} | "
                    f"TP={pt['tp']} | FN={pt['fn']} | FP={pt['fp']} | TN={pt['tn']} | "
                    f"TPR={fmt_pct(pt['tpr'])}% ({fmt_pct(tpr_lo)} to {fmt_pct(tpr_hi)}) | "
                    f"FNR={fmt_pct(pt['fnr'])}% | "
                    f"FPR={fmt_pct(pt['fpr'])}% ({fmt_pct(fpr_lo)} to {fmt_pct(fpr_hi)}) | "
                    f"PPV={fmt_pct(pt['ppv'])}% | NPV={fmt_pct(pt['npv'])}% | "
                    f"Youden_J={fmt_pct(pt['youden'])}pp ({fmt_pct(j_lo)} to {fmt_pct(j_hi)}) | "
                    f"Amp={fmt(pt['amp'], 2)}x | pi={fmt_pct(pt['pi'])}% | p_obs={fmt_pct(pt['p_obs'])}%"
                )

    # Literal ms >= 26.0 sensitivity (checking plan.md:67 erratum vs remover.py EARLY=25.0)
    new_ge26_3m = [r for r in sadeon_ge26_rows if r["finder"] == "new"]
    new_ge26_nb = [r for r in new_ge26_3m if r["in_beat_cluster_ge26"] == 0]
    assert len(new_ge26_3m) == 3414 and (len(new_ge26_3m) - len(new_ge26_nb)) == 460
    for rule in ("follow_and_twice", "follow_only"):
        pc_3m, tot_3m = cluster_confusion_table(new_ge26_3m, sadeon_dates, lambda r: r["cal_date"], "four", rule)
        pc_nb, tot_nb = cluster_confusion_table(new_ge26_nb, sadeon_dates, lambda r: r["cal_date"], "four", rule)
        pt_3m = confusion_from_counts(*tot_3m)
        pt_nb = confusion_from_counts(*tot_nb)
        b_3m = eval_confusion_draws(pc_3m, draws_sadeon_date)
        b_nb = eval_confusion_draws(pc_nb, draws_sadeon_date)
        b_dt = [x - y for x, y in zip(b_nb["tpr"], b_3m["tpr"])]
        b_df = [x - y for x, y in zip(b_nb["fpr"], b_3m["fpr"])]
        tl, th, _ = ci95(b_dt)
        fl, fh, _ = ci95(b_df)
        add(
            f"SADEON_MS26_SENS | rule={rule} | new_ge26_lines={len(new_ge26_3m)} | "
            f"dropped_ge26={len(new_ge26_3m) - len(new_ge26_nb)} | "
            f"3m_TPR={fmt_pct(pt_3m['tpr'])}% | 3m_FPR={fmt_pct(pt_3m['fpr'])}% | "
            f"nb_TPR={fmt_pct(pt_nb['tpr'])}% | nb_FPR={fmt_pct(pt_nb['fpr'])}% | "
            f"dTPR={fmt_pct(pt_nb['tpr'] - pt_3m['tpr'], signed=True)}pp ({fmt_pct(tl, signed=True)} to {fmt_pct(th, signed=True)}; p={fmt(boot_pvalue(b_dt), 5)}) | "
            f"dFPR={fmt_pct(pt_nb['fpr'] - pt_3m['fpr'], signed=True)}pp ({fmt_pct(fl, signed=True)} to {fmt_pct(fh, signed=True)}; p={fmt(boot_pvalue(b_df), 5)})"
        )

    sadeon_week_conf: dict[tuple[str, str], tuple[dict[str, float], dict[str, list[float]]]] = {}
    for unit_name, clist, cfn, drs in (
        ("rec_weeks_129", sadeon_weeks, lambda r: r["rec_week"], draws_sadeon_week),
        ("rec_days_160", sadeon_rdays, lambda r: r["rec_day"], draws_sadeon_rday),
    ):
        for rule in ("follow_and_twice", "follow_only"):
            for arm_name in ("old", "new_3mends", "new_with_nobeat"):
                per_c, tot = cluster_confusion_table(arm_rows[arm_name], clist, cfn, "four", rule)
                pt = confusion_from_counts(*tot)
                b_dict = eval_confusion_draws(per_c, drs)
                if unit_name == "rec_weeks_129":
                    sadeon_week_conf[(arm_name, rule)] = (pt, b_dict)
                tpr_lo, tpr_hi, _ = ci95(b_dict["tpr"])
                fpr_lo, fpr_hi, _ = ci95(b_dict["fpr"])
                j_lo, j_hi, _ = ci95(b_dict["youden"])
                add(
                    f"SADEON_CLUSTER_SENS | unit={unit_name} | rule={rule} | arm={arm_name} | "
                    f"TPR={fmt_pct(pt['tpr'])}% ({fmt_pct(tpr_lo)} to {fmt_pct(tpr_hi)}) | "
                    f"FPR={fmt_pct(pt['fpr'])}% ({fmt_pct(fpr_lo)} to {fmt_pct(fpr_hi)}) | "
                    f"Youden_J={fmt_pct(pt['youden'])}pp ({fmt_pct(j_lo)} to {fmt_pct(j_hi)})"
                )

    # =========================================================================
    # SECTION 6: SADEON DIFFERENTIAL JUDGE COMPARISONS (EQUAL-JUDGE TEST)
    # =========================================================================
    add("")
    add("# SECTION 6: SADEON_DIFFS (coupled calendar-date bootstrap tests of equal judge)")
    diff_cache: dict[tuple[str, str, str, str], dict[str, Any]] = {}
    for truth_name in ("four", "answer_strict"):
        for rule in ("follow_only", "follow_and_twice"):
            for arm_a, arm_b in (
                ("new_3mends", "old"),
                ("new_with_nobeat", "old"),
                ("new_with_nobeat", "new_3mends"),
                ("old_with_nobeat", "old"),
            ):
                pt_a, b_a = conf_cache[(arm_a, rule, truth_name)]
                pt_b, b_b = conf_cache[(arm_b, rule, truth_name)]
                dtpr = pt_a["tpr"] - pt_b["tpr"]
                dfpr = pt_a["fpr"] - pt_b["fpr"]
                dj = pt_a["youden"] - pt_b["youden"]
                dppv = pt_a["ppv"] - pt_b["ppv"]
                b_dtpr = [x - y for x, y in zip(b_a["tpr"], b_b["tpr"])]
                b_dfpr = [x - y for x, y in zip(b_a["fpr"], b_b["fpr"])]
                b_dj = [x - y for x, y in zip(b_a["youden"], b_b["youden"])]
                b_dppv = [x - y for x, y in zip(b_a["ppv"], b_b["ppv"])]
                t_lo, t_hi, _ = ci95(b_dtpr)
                f_lo, f_hi, _ = ci95(b_dfpr)
                j_lo, j_hi, _ = ci95(b_dj)
                p_lo, p_hi, _ = ci95(b_dppv)
                p_t = boot_pvalue(b_dtpr)
                p_f = boot_pvalue(b_dfpr)
                diff_cache[(truth_name, rule, arm_a, arm_b)] = {
                    "dtpr": dtpr, "t_lo": t_lo, "t_hi": t_hi, "p_t": p_t,
                    "dfpr": dfpr, "f_lo": f_lo, "f_hi": f_hi, "p_f": p_f,
                    "dj": dj, "j_lo": j_lo, "j_hi": j_hi,
                }
                add(
                    f"SADEON_DIFF | truth={truth_name} | rule={rule} | contrast={arm_a}_minus_{arm_b} | "
                    f"dTPR={fmt_pct(dtpr, signed=True)}pp ({fmt_pct(t_lo, signed=True)} to {fmt_pct(t_hi, signed=True)}; p={fmt(p_t, 5)}) | "
                    f"dFPR={fmt_pct(dfpr, signed=True)}pp ({fmt_pct(f_lo, signed=True)} to {fmt_pct(f_hi, signed=True)}; p={fmt(p_f, 5)}) | "
                    f"dJ={fmt_pct(dj, signed=True)}pp ({fmt_pct(j_lo, signed=True)} to {fmt_pct(j_hi, signed=True)}) | "
                    f"dPPV={fmt_pct(dppv, signed=True)}pp ({fmt_pct(p_lo, signed=True)} to {fmt_pct(p_hi, signed=True)})"
                )

    # =========================================================================
    # SECTION 7: SADEON STRATA (DEPTH, VOTE/S-AEON) & UNASKABLE BOUNDS
    # =========================================================================
    add("")
    add("# SECTION 7: SADEON_STRATA_AND_BOUNDS (within-Atlantic transportability & four==-1 scenarios + exact Manski J bounds)")
    strata_defs = {
        "deep_ge460m": lambda r: r["is_deep"] == 1,
        "shallow_lt300m": lambda r: r["is_shallow"] == 1,
        "VOTE": lambda r: r["is_vote"] == 1,
        "Gulf_of_Maine": lambda r: r["is_vote"] == 0,
    }
    strata_cache: dict[tuple[str, str, str, str], tuple[dict[str, float], dict[str, list[float]]]] = {}
    for stratum_name, pred in strata_defs.items():
        for truth_name, truth_col in (("four", "four"), ("answer_strict", "answer")):
            for rule in ("follow_and_twice", "follow_only"):
                for arm_name in ("old", "new_3mends", "new_with_nobeat"):
                    sub = [r for r in arm_rows[arm_name] if pred(r)]
                    per_c, tot = cluster_confusion_table(sub, sadeon_dates, lambda r: r["cal_date"], truth_col, rule)
                    pt = confusion_from_counts(*tot)
                    b_dict = eval_confusion_draws(per_c, draws_sadeon_date)
                    strata_cache[(stratum_name, truth_name, rule, arm_name)] = (pt, b_dict)
                    tpr_lo, tpr_hi, m_t = ci95(b_dict["tpr"])
                    fpr_lo, fpr_hi, m_f = ci95(b_dict["fpr"])
                    j_lo, j_hi, m_j = ci95(b_dict["youden"])
                    add(
                        f"SADEON_STRATUM | stratum={stratum_name} | truth={truth_name} | rule={rule} | arm={arm_name} | "
                        f"N1={pt['n1']} | N0={pt['n0']} | "
                        f"TPR={fmt_pct(pt['tpr'])}% ({fmt_pct(tpr_lo)} to {fmt_pct(tpr_hi)}; m={m_t}) | "
                        f"FPR={fmt_pct(pt['fpr'])}% ({fmt_pct(fpr_lo)} to {fmt_pct(fpr_hi)}; m={m_f}) | "
                        f"Youden_J={fmt_pct(pt['youden'])}pp ({fmt_pct(j_lo)} to {fmt_pct(j_hi)}; m={m_j})"
                    )

    for truth_name in ("four", "answer_strict"):
        for rule in ("follow_and_twice", "follow_only"):
            for arm_name in ("old", "new_3mends", "new_with_nobeat"):
                pt_d, b_d = strata_cache[("deep_ge460m", truth_name, rule, arm_name)]
                pt_s, b_s = strata_cache[("shallow_lt300m", truth_name, rule, arm_name)]
                dtpr = pt_d["tpr"] - pt_s["tpr"]
                dfpr = pt_d["fpr"] - pt_s["fpr"]
                b_dt = [x - y for x, y in zip(b_d["tpr"], b_s["tpr"])]
                b_df = [x - y for x, y in zip(b_d["fpr"], b_s["fpr"])]
                t_lo, t_hi, _ = ci95(b_dt)
                f_lo, f_hi, _ = ci95(b_df)
                add(
                    f"SADEON_DEEP_MINUS_SHALLOW | truth={truth_name} | rule={rule} | arm={arm_name} | "
                    f"dTPR={fmt_pct(dtpr, signed=True)}pp ({fmt_pct(t_lo, signed=True)} to {fmt_pct(t_hi, signed=True)}; p={fmt(boot_pvalue(b_dt), 5)}) | "
                    f"dFPR={fmt_pct(dfpr, signed=True)}pp ({fmt_pct(f_lo, signed=True)} to {fmt_pct(f_hi, signed=True)}; p={fmt(boot_pvalue(b_df), 5)})"
                )

    # Unaskable (four == -1): uniform all-pos/all-neg scenarios AND exact Manski worst/best bounds for Youden J
    for rule in ("follow_and_twice", "follow_only"):
        for arm_name in ("old", "new_3mends", "new_with_nobeat"):
            arows = arm_rows[arm_name]
            u_rows = [r for r in arows if r["four"] == -1]
            u1 = sum(1 for r in u_rows if judge_pass(r, rule))
            u0 = len(u_rows) - u1
            pt_cc, _ = conf_cache[(arm_name, rule, "four")]
            # Uniform assignment sensitivity scenarios
            m1 = confusion_from_counts(pt_cc["tp"] + u1, pt_cc["fn"] + u0, pt_cc["fp"], pt_cc["tn"])
            m0 = confusion_from_counts(pt_cc["tp"], pt_cc["fn"], pt_cc["fp"] + u1, pt_cc["tn"] + u0)
            # Exact Manski extremes for J = TPR - FPR (adversarial/favorable split of u1, u0)
            j_manski_min = pt_cc["tp"] / (pt_cc["tp"] + pt_cc["fn"] + u0) - (pt_cc["fp"] + u1) / (pt_cc["fp"] + pt_cc["tn"] + u1)
            j_manski_max = (pt_cc["tp"] + u1) / (pt_cc["tp"] + pt_cc["fn"] + u1) - pt_cc["fp"] / (pt_cc["fp"] + pt_cc["tn"] + u0)
            add(
                f"SADEON_UNASK_SCENARIOS | rule={rule} | arm={arm_name} | unask_n={len(u_rows)} (u1={u1},u0={u0}) | "
                f"unask_pass_pct={fmt_pct(u1 / len(u_rows))}% | "
                f"scen_all_pos=(TPR={fmt_pct(m1['tpr'])}%,FPR={fmt_pct(m1['fpr'])}%,J={fmt_pct(m1['youden'])}pp) | "
                f"scen_all_neg=(TPR={fmt_pct(m0['tpr'])}%,FPR={fmt_pct(m0['fpr'])}%,J={fmt_pct(m0['youden'])}pp) | "
                f"manski_J_bounds=({fmt_pct(j_manski_min, signed=True)} to {fmt_pct(j_manski_max, signed=True)}pp)"
            )

    # =========================================================================
    # SECTION 8: ROGAN-GLADEN DECONVOLUTION & JOINT CLUSTER BOOTSTRAP
    #   Strictly follows plan.md:102, 110-111, 151:
    #     - clip & yield use D > 0.0
    #     - raw quantiles & OOB/degenerate gate use D > 0.05
    #   Plus explicit D > 0.05 clip sensitivity across all 50 cells.
    # =========================================================================
    add("")
    add("# SECTION 8: DECONVOLUTION (Rogan-Gladen: D>0 for clip/yield, D>0.05 for raw quantiles/gate per plan.md)")

    def get_cal_pair(regime: str, rule: str):
        if regime == "cal_separate_3mends":
            return conf_cache[("old", rule, "four")], conf_cache[("new_3mends", rule, "four")]
        if regime == "cal_separate_nobeat":
            return conf_cache[("old", rule, "four")], conf_cache[("new_with_nobeat", rule, "four")]
        if regime == "cal_equal_old":
            c_old = conf_cache[("old", rule, "four")]
            return c_old, c_old
        if regime == "cal_deep_strict_3mends":
            return (
                strata_cache[("deep_ge460m", "answer_strict", rule, "old")],
                strata_cache[("deep_ge460m", "answer_strict", rule, "new_3mends")],
            )
        if regime == "cal_deep_strict_nobeat":
            return (
                strata_cache[("deep_ge460m", "answer_strict", rule, "old")],
                strata_cache[("deep_ge460m", "answer_strict", rule, "new_with_nobeat")],
            )
        raise ValueError(regime)

    def run_deconv_cell(
        cal_old: tuple[dict[str, float], dict[str, list[float]]],
        cal_new: tuple[dict[str, float], dict[str, list[float]]],
        tgt: dict[str, Any],
    ) -> dict[str, Any]:
        pt_co, b_co = cal_old
        pt_cn, b_cn = cal_new
        po_obs, pn_obs = tgt["p_old"], tgt["p_new"]
        m_o, m_n = tgt["tot"][1], tgt["tot"][3]
        raw_o, clip_o, st_o = rogan_gladen_point(po_obs, pt_co["tpr"], pt_co["fpr"])
        raw_n, clip_n, st_n = rogan_gladen_point(pn_obs, pt_cn["tpr"], pt_cn["fpr"])
        d_raw = raw_n - raw_o if (pt_co["youden"] > 0.05 and pt_cn["youden"] > 0.05) else math.nan
        d_clip = clip_n - clip_o if (not math.isnan(clip_o) and not math.isnan(clip_n)) else math.nan
        ntrue_o = m_o * clip_o if not math.isnan(clip_o) else math.nan
        ntrue_n = m_n * clip_n if not math.isnan(clip_n) else math.nan
        yield_pct = 100.0 * (ntrue_n / ntrue_o - 1.0) if (not math.isnan(ntrue_o) and ntrue_o > 0) else math.nan

        def sweep(mode: str):
            bo_raw, bn_raw, bd_raw = [], [], []
            bo_clip, bn_clip, bd_clip, b_yld = [], [], [], []
            bd_clip_005 = []
            nonpos_o = nonpos_n = deg_o = deg_n = low_o = high_o = low_n = high_n = 0
            for b in range(B_MAIN):
                to = pt_co["tpr"] if mode == "target" else b_co["tpr"][b]
                fo = pt_co["fpr"] if mode == "target" else b_co["fpr"][b]
                tn = pt_cn["tpr"] if mode == "target" else b_cn["tpr"][b]
                fn = pt_cn["fpr"] if mode == "target" else b_cn["fpr"][b]
                po = po_obs if mode == "cal" else tgt["b_p_old"][b]
                pn = pn_obs if mode == "cal" else tgt["b_p_new"][b]
                bmo = m_o if mode == "cal" else tgt["b_m_old"][b]
                bmn = m_n if mode == "cal" else tgt["b_m_new"][b]

                do = to - fo
                dn = tn - fn
                pos_o = (not math.isnan(po)) and (not math.isnan(do)) and (do > 0.0)
                pos_n = (not math.isnan(pn)) and (not math.isnan(dn)) and (dn > 0.0)
                ok05_o = pos_o and (do > 0.05)
                ok05_n = pos_n and (dn > 0.05)

                if not pos_o:
                    nonpos_o += 1
                    co = math.nan
                else:
                    co = min(1.0, max(0.0, (po - fo) / do))
                if not pos_n:
                    nonpos_n += 1
                    cn = math.nan
                else:
                    cn = min(1.0, max(0.0, (pn - fn) / dn))

                if not ok05_o:
                    deg_o += 1
                    ro = math.nan
                else:
                    ro = (po - fo) / do
                    if ro < 0.0:
                        low_o += 1
                    elif ro > 1.0:
                        high_o += 1
                if not ok05_n:
                    deg_n += 1
                    rn = math.nan
                else:
                    rn = (pn - fn) / dn
                    if rn < 0.0:
                        low_n += 1
                    elif rn > 1.0:
                        high_n += 1

                bo_raw.append(ro)
                bn_raw.append(rn)
                bo_clip.append(co)
                bn_clip.append(cn)
                if pos_o and pos_n:
                    bd_clip.append(cn - co)
                    no_t = bmo * co
                    nn_t = bmn * cn
                    b_yld.append(100.0 * (nn_t / no_t - 1.0) if no_t > 0.0 else math.nan)
                else:
                    bd_clip.append(math.nan)
                    b_yld.append(math.nan)
                if ok05_o and ok05_n:
                    bd_raw.append(rn - ro)
                    bd_clip_005.append(cn - co)
                else:
                    bd_raw.append(math.nan)
                    bd_clip_005.append(math.nan)
            return {
                "o_raw": bo_raw, "n_raw": bn_raw, "d_raw": bd_raw,
                "o_clip": bo_clip, "n_clip": bn_clip, "d_clip": bd_clip, "d_clip_005": bd_clip_005,
                "yld": b_yld,
                "nonpos_o": nonpos_o, "nonpos_n": nonpos_n,
                "deg_o": deg_o, "deg_n": deg_n,
                "low_o": low_o, "high_o": high_o, "low_n": low_n, "high_n": high_n,
            }

        j_sw = sweep("joint")
        t_sw = sweep("target")
        c_sw = sweep("cal")
        oob_or_deg_o = (j_sw["deg_o"] + j_sw["low_o"] + j_sw["high_o"]) / B_MAIN
        oob_or_deg_n = (j_sw["deg_n"] + j_sw["low_n"] + j_sw["high_n"]) / B_MAIN
        gate_pass = (
            pt_co["youden"] >= 0.15
            and pt_cn["youden"] >= 0.15
            and st_o == "IDENTIFIABLE_INTERIOR"
            and st_n == "IDENTIFIABLE_INTERIOR"
            and oob_or_deg_o <= 0.25
            and oob_or_deg_n <= 0.25
        )
        return {
            "pt_co": pt_co, "pt_cn": pt_cn,
            "po_obs": po_obs, "pn_obs": pn_obs,
            "raw_o": raw_o, "raw_n": raw_n, "d_raw": d_raw,
            "clip_o": clip_o, "clip_n": clip_n, "d_clip": d_clip,
            "st_o": st_o, "st_n": st_n,
            "ntrue_o": ntrue_o, "ntrue_n": ntrue_n, "yield_pct": yield_pct,
            "joint": j_sw, "target": t_sw, "cal": c_sw,
            "oob_deg_o": oob_or_deg_o, "oob_deg_n": oob_or_deg_n,
            "gate_pass": gate_pass,
        }

    regimes = (
        "cal_separate_3mends",
        "cal_separate_nobeat",
        "cal_equal_old",
        "cal_deep_strict_3mends",
        "cal_deep_strict_nobeat",
    )
    deconv_cache: dict[tuple[str, str, str], dict[str, Any]] = {}
    d005_sens_lines: list[str] = []
    for regime in regimes:
        for rule in ("follow_and_twice", "follow_only"):
            cal_o, cal_n = get_cal_pair(regime, rule)
            for target_name in ("ALL", *REGIONS):
                res = run_deconv_cell(cal_o, cal_n, target_cache[(target_name, rule)])
                deconv_cache[(regime, rule, target_name)] = res
                j_o_lo, j_o_hi, m_co = ci95(res["joint"]["o_clip"])
                j_n_lo, j_n_hi, m_cn = ci95(res["joint"]["n_clip"])
                j_d_lo, j_d_hi, m_dc = ci95(res["joint"]["d_clip"])
                j_d05_lo, j_d05_hi, m_dc05 = ci95(res["joint"]["d_clip_005"])
                t_d_lo, t_d_hi, _ = ci95(res["target"]["d_clip"])
                c_d_lo, c_d_hi, _ = ci95(res["cal"]["d_clip"])
                r_d_lo, r_d_hi, m_r = ci95(res["joint"]["d_raw"])
                y_lo, y_hi, _ = ci95(res["joint"]["yld"])
                p_dc = boot_pvalue(res["joint"]["d_clip"])
                j_sw = res["joint"]
                add(
                    f"DECONV | regime={regime} | rule={rule} | target={target_name} | "
                    f"cal_old=({fmt_pct(res['pt_co']['tpr'])},{fmt_pct(res['pt_co']['fpr'])},J={fmt_pct(res['pt_co']['youden'])}) | "
                    f"cal_new=({fmt_pct(res['pt_cn']['tpr'])},{fmt_pct(res['pt_cn']['fpr'])},J={fmt_pct(res['pt_cn']['youden'])}) | "
                    f"obs=({fmt_pct(res['po_obs'])},{fmt_pct(res['pn_obs'])}) | "
                    f"raw=({fmt_pct(res['raw_o'])},{fmt_pct(res['raw_n'])},d={fmt_pct(res['d_raw'], signed=True)}[{fmt_pct(r_d_lo, signed=True)}..{fmt_pct(r_d_hi, signed=True)};m={m_r}]) | "
                    f"clip_old={fmt_pct(res['clip_o'])}% ({fmt_pct(j_o_lo)} to {fmt_pct(j_o_hi)};m={m_co}) | "
                    f"clip_new={fmt_pct(res['clip_n'])}% ({fmt_pct(j_n_lo)} to {fmt_pct(j_n_hi)};m={m_cn}) | "
                    f"d_clip_joint={fmt_pct(res['d_clip'], signed=True)}pp ({fmt_pct(j_d_lo, signed=True)} to {fmt_pct(j_d_hi, signed=True)};m={m_dc}; p={fmt(p_dc, 5)}) | "
                    f"d_clip_tgtCI=({fmt_pct(t_d_lo, signed=True)} to {fmt_pct(t_d_hi, signed=True)}) | "
                    f"d_clip_calCI=({fmt_pct(c_d_lo, signed=True)} to {fmt_pct(c_d_hi, signed=True)}) | "
                    f"status=({res['st_o']},{res['st_n']}) | gate={'PASS' if res['gate_pass'] else 'FAIL'} | "
                    f"excl_nonpos=(old={j_sw['nonpos_o']},new={j_sw['nonpos_n']}) | "
                    f"oob_pct_old=(deg05={fmt(100*j_sw['deg_o']/B_MAIN,1)},lo={fmt(100*j_sw['low_o']/B_MAIN,1)},hi={fmt(100*j_sw['high_o']/B_MAIN,1)}) | "
                    f"oob_pct_new=(deg05={fmt(100*j_sw['deg_n']/B_MAIN,1)},lo={fmt(100*j_sw['low_n']/B_MAIN,1)},hi={fmt(100*j_sw['high_n']/B_MAIN,1)}) | "
                    f"Ntrue=({fmt(res['ntrue_o'],1)},{fmt(res['ntrue_n'],1)}) | "
                    f"yield_pct={fmt(res['yield_pct'], 1, signed=True)} ({fmt(y_lo, 1, signed=True)} to {fmt(y_hi, 1, signed=True)})"
                )
                d005_sens_lines.append(
                    f"DECONV_D005_SENS | regime={regime} | rule={rule} | target={target_name} | "
                    f"d_clip_Dgt0=({fmt_pct(j_d_lo, signed=True)} to {fmt_pct(j_d_hi, signed=True)};m={m_dc}) | "
                    f"d_clip_Dgt005=({fmt_pct(j_d05_lo, signed=True)} to {fmt_pct(j_d05_hi, signed=True)};m={m_dc05})"
                )

    for ln in d005_sens_lines:
        add(ln)

    # Cluster-unit sensitivity across ALL and all 4 regions (closes plan.md:143 per-region cal-date seeds)
    for regime, new_arm in (("cal_separate_3mends", "new_3mends"), ("cal_separate_nobeat", "new_with_nobeat")):
        for rule in ("follow_and_twice", "follow_only"):
            for target_name in ("ALL", *REGIONS):
                for sens_label, cal_o, cal_n, tgt in (
                    ("tgt_cal_dates", conf_cache[("old", rule, "four")], conf_cache[(new_arm, rule, "four")], target_date_cache[(target_name, rule)]),
                    ("cal_rec_weeks_129", sadeon_week_conf[("old", rule)], sadeon_week_conf[(new_arm, rule)], target_cache[(target_name, rule)]),
                ):
                    res = run_deconv_cell(cal_o, cal_n, tgt)
                    j_d_lo, j_d_hi, m_dc = ci95(res["joint"]["d_clip"])
                    add(
                        f"DECONV_CLUSTER_SENS | sens={sens_label} | regime={regime} | rule={rule} | target={target_name} | "
                        f"d_clip_joint={fmt_pct(res['d_clip'], signed=True)}pp ({fmt_pct(j_d_lo, signed=True)} to {fmt_pct(j_d_hi, signed=True)};m={m_dc}) | "
                        f"oob_new_hi={fmt(100*res['joint']['high_n']/B_MAIN, 1)}% | gate={'PASS' if res['gate_pass'] else 'FAIL'}"
                    )

    # =========================================================================
    # SECTION 9: MECHANISM H1 — 4-MIC PROOF COMPOSITION (answer==1 vs side-only)
    # =========================================================================
    add("")
    add("# SECTION 9: MECHANISM_SADEON_COMPOSITION (strict answer==1 vs side-only vs four==0 vs four==-1)")
    h1_stats: dict[str, dict[str, Any]] = {}
    for arm_name in ("old", "new_3mends"):
        arows = arm_rows[arm_name]
        for cond_name, subset in (
            ("follow_ge_0.15", [r for r in arows if r["follow"] >= SURE]),
            ("all_lines", arows),
        ):
            for grp_name, pred in (
                ("four_1_all", lambda r: r["four"] == 1),
                ("answer_1_strict", lambda r: r["answer"] == 1),
                ("side_only_four1_ans_ne1", lambda r: r["is_side_only"] == 1),
                ("side_only_ans_0", lambda r: r["four"] == 1 and r["answer"] == 0),
                ("side_only_ans_unask", lambda r: r["four"] == 1 and r["answer"] == -1),
                ("four_0_not_backed", lambda r: r["four"] == 0),
                ("four_unask", lambda r: r["four"] == -1),
            ):
                g = [r for r in subset if pred(r)]
                n_drop = sum(1 for r in g if r["twice"] > BEAT)
                n_clus = sum(1 for r in g if r["in_beat_cluster"] == 1)
                rate = n_drop / len(g) if g else math.nan
                clus_rate = n_clus / len(g) if g else math.nan
                add(
                    f"MECH_COMPOSITION | arm={arm_name} | cond={cond_name} | group={grp_name} | "
                    f"n={len(g)} | twice_gt_0.5_n={n_drop} | twice_gt_0.5_pct={fmt_pct(rate)}% | "
                    f"in_beat_cluster_n={n_clus} | in_beat_cluster_pct={fmt_pct(clus_rate)}%"
                )
        f1_fol = [r for r in arows if r["four"] == 1 and r["follow"] >= SURE]
        st = binary_feature_stats(f1_fol, lambda r: r["is_side_only"], sadeon_dates, lambda r: r["cal_date"], draws_sadeon_date)
        h1_stats[arm_name] = st
        add(
            f"MECH_H1_CONTRAST | arm={arm_name} | side_only_drop={st['d1']}/{st['n1']} ({fmt_pct(st['r1'])}%) | "
            f"strict_ans1_drop={st['d0']}/{st['n0']} ({fmt_pct(st['r0'])}%) | "
            f"diff_pp={fmt_pct(st['diff'], signed=True)} ({fmt_pct(st['diff_lo'], signed=True)} to {fmt_pct(st['diff_hi'], signed=True)}; p={fmt(st['p_boot'], 5)}) | "
            f"OR={fmt(st['or'], 2)} | haldane={st['haldane']}"
        )

    # =========================================================================
    # SECTION 10: MECHANISM SADEON FEATURE COMPARISONS (CONDITIONAL & UNCONDITIONAL)
    # =========================================================================
    add("")
    add("# SECTION 10: MECHANISM_SADEON_FEATURES (twice > 0.5 vs twice <= 0.5 on SADEON true lines)")
    bin_features = [
        ("is_shallow_lt300m", lambda r: r["is_shallow"]),
        ("has_2x_line", lambda r: r["has_2x_line"]),
        ("has_half_line", lambda r: r["has_half_line"]),
        ("multi_line_within_15s", lambda r: r["multi_line"]),
        ("multi_whale_min_ge2", lambda r: r["multi_whale_min"]),
        ("multi_whale_ge2_vs_eq1", lambda r: None if r["min_whales_any"] == 0 else (1 if r["min_whales_any"] >= 2 else 0)),
        ("min_whales_eq0", lambda r: 1 if r["min_whales_any"] == 0 else 0),
        ("in_beat_cluster", lambda r: r["in_beat_cluster"]),
        ("delay_lt_60ms", lambda r: 1 if r["ms"] < 60.0 else 0),
        ("delay_60_120ms", lambda r: 1 if 60.0 <= r["ms"] < 120.0 else 0),
        ("delay_120_250ms", lambda r: 1 if 120.0 <= r["ms"] < 250.0 else 0),
        ("delay_ge_250ms", lambda r: 1 if r["ms"] >= 250.0 else 0),
    ]
    cont_features = [
        ("ms", lambda r: r["ms"], 2),
        ("depth_m", lambda r: r["depth_m"], 1),
        ("delay_to_2way", lambda r: r["delay_to_2way"], 3),
        ("lines_within_15s", lambda r: float(r["lines_within_15s"]), 2),
        ("click_rate_s", lambda r: r["click_rate_s"], 2),
        ("rec_whales", lambda r: float(r["rec_whales"]), 2),
        ("min_whales_any", lambda r: float(r["min_whales_any"]), 2),
        ("whale_range_m", lambda r: r["whale_range_m"], 1),
        ("whale_depth_m", lambda r: r["whale_depth_m"], 1),
        ("whale_level_db", lambda r: r["whale_level_db"], 2),
        ("track_span_s", lambda r: r["track_span_s"], 1),
        ("track_lines", lambda r: float(r["track_lines"]), 2),
        ("abs_way", lambda r: r["abs_way"], 3),
        ("score", lambda r: r["score"], 2),
        ("follow", lambda r: r["follow"], 3),
        ("twice", lambda r: r["twice"], 3),
        ("pairs", lambda r: float(r["pairs"]), 1),
        ("above", lambda r: float(r["above"]), 1),
        ("above_ratio", lambda r: r["above_ratio"], 3),
        ("tail_ms", lambda r: r["tail_ms"], 2),
        ("tail_out", lambda r: r["tail_out"], 2),
        ("tail_clicks", lambda r: r["tail_clicks"], 1),
    ]

    mech_bin_cache: dict[tuple[str, str, str], dict[str, Any]] = {}
    mech_cont_cache: dict[tuple[str, str, str], dict[str, Any]] = {}

    for truth_label, pred in (("four_1", lambda r: r["four"] == 1), ("answer_1_strict", lambda r: r["answer"] == 1)):
        for arm_name in ("old", "new_3mends"):
            sub = [r for r in arm_rows[arm_name] if pred(r) and r["follow"] >= SURE]
            for fname, ffn in bin_features:
                st = binary_feature_stats(sub, ffn, sadeon_dates, lambda r: r["cal_date"], draws_sadeon_date)
                mech_bin_cache[(truth_label, arm_name, fname)] = st
                add(
                    f"MECH_BIN | truth={truth_label} | arm={arm_name} | feat={fname} | "
                    f"f1_drop={st['d1']}/{st['n1']} ({fmt_pct(st['r1'])}%) | "
                    f"f0_drop={st['d0']}/{st['n0']} ({fmt_pct(st['r0'])}%) | "
                    f"diff_pp={fmt_pct(st['diff'], signed=True)} ({fmt_pct(st['diff_lo'], signed=True)} to {fmt_pct(st['diff_hi'], signed=True)}; p={fmt(st['p_boot'], 5)}) | "
                    f"OR={fmt(st['or'], 2)} | haldane={st['haldane']}"
                )
            for fname, ffn, digs in cont_features:
                st = continuous_feature_stats(sub, ffn, sadeon_dates, lambda r: r["cal_date"], draws_sadeon_cont)
                mech_cont_cache[(truth_label, arm_name, fname)] = st
                add(
                    f"MECH_CONT | truth={truth_label} | arm={arm_name} | feat={fname} | "
                    f"n_drop={st['nd']} | n_keep={st['nk']} | "
                    f"med_drop={fmt(st['med_d'], digs)} ({fmt(st['q25_d'], digs)}-{fmt(st['q75_d'], digs)}) | "
                    f"med_keep={fmt(st['med_k'], digs)} ({fmt(st['q25_k'], digs)}-{fmt(st['q75_k'], digs)}) | "
                    f"diff_med={fmt(st['diff_med'], digs, signed=True)} ({fmt(st['dm_lo'], digs, signed=True)} to {fmt(st['dm_hi'], digs, signed=True)}) | "
                    f"cliffs_delta={fmt(st['delta'], 4, signed=True)} ({fmt(st['cd_lo'], 4, signed=True)} to {fmt(st['cd_hi'], 4, signed=True)}; p={fmt(st['p_boot_cd'], 5)})"
                )

    # Unconditional Y == 1 feature checks (not conditioned on follow >= 0.15; closes plan.md:161)
    uncond_bin_feats = [
        ("is_shallow_lt300m", lambda r: r["is_shallow"]),
        ("has_2x_line", lambda r: r["has_2x_line"]),
        ("multi_line_within_15s", lambda r: r["multi_line"]),
        ("multi_whale_ge2_vs_eq1", lambda r: None if r["min_whales_any"] == 0 else (1 if r["min_whales_any"] >= 2 else 0)),
        ("delay_ge_250ms", lambda r: 1 if r["ms"] >= 250.0 else 0),
    ]
    uncond_cont_feats = [
        ("ms", lambda r: r["ms"], 2),
        ("delay_to_2way", lambda r: r["delay_to_2way"], 3),
        ("lines_within_15s", lambda r: float(r["lines_within_15s"]), 2),
        ("click_rate_s", lambda r: r["click_rate_s"], 2),
        ("abs_way", lambda r: r["abs_way"], 3),
        ("follow", lambda r: r["follow"], 3),
        ("above_ratio", lambda r: r["above_ratio"], 3),
    ]
    for truth_label, pred in (("four_1", lambda r: r["four"] == 1), ("answer_1_strict", lambda r: r["answer"] == 1)):
        for arm_name in ("old", "new_3mends"):
            sub = [r for r in arm_rows[arm_name] if pred(r)]
            for fname, ffn in uncond_bin_feats:
                st = binary_feature_stats(sub, ffn, sadeon_dates, lambda r: r["cal_date"], draws_sadeon_date)
                add(
                    f"MECH_UNCOND_BIN | truth={truth_label} | arm={arm_name} | feat={fname} | "
                    f"f1_drop={st['d1']}/{st['n1']} ({fmt_pct(st['r1'])}%) | "
                    f"f0_drop={st['d0']}/{st['n0']} ({fmt_pct(st['r0'])}%) | "
                    f"diff_pp={fmt_pct(st['diff'], signed=True)} ({fmt_pct(st['diff_lo'], signed=True)} to {fmt_pct(st['diff_hi'], signed=True)}) | "
                    f"OR={fmt(st['or'], 2)}"
                )
            for fname, ffn, digs in uncond_cont_feats:
                st = continuous_feature_stats(sub, ffn, sadeon_dates, lambda r: r["cal_date"], draws_sadeon_cont)
                add(
                    f"MECH_UNCOND_CONT | truth={truth_label} | arm={arm_name} | feat={fname} | "
                    f"n_drop={st['nd']} | n_keep={st['nk']} | "
                    f"med_drop={fmt(st['med_d'], digs)} | med_keep={fmt(st['med_k'], digs)} | "
                    f"cliffs_delta={fmt(st['delta'], 4, signed=True)} ({fmt(st['cd_lo'], 4, signed=True)} to {fmt(st['cd_hi'], 4, signed=True)})"
                )

    # =========================================================================
    # SECTION 11: CROSS-OCEAN MECHANISM BRIDGE TO T-5592
    # =========================================================================
    add("")
    add("# SECTION 11: MECHANISM_T5592_BRIDGE (twice > 0.5 vs twice <= 0.5 among follow >= 0.15 clean lines in T-5592)")
    t5592_cont_feats = [
        ("ms", lambda r: r["ms"], 2),
        ("delay_to_2way", lambda r: r["delay_to_2way"], 3),
        ("lines_within_15s", lambda r: float(r["lines_within_15s"]), 2),
        ("sounds", lambda r: float(r["sounds"]), 1),
        ("in_30s", lambda r: float(r["in_30s"]), 1),
        ("abs_way", lambda r: r["abs_way"], 3),
        ("track_span_s", lambda r: r["track_span_s"], 1),
        ("score", lambda r: r["score"], 2),
        ("follow", lambda r: r["follow"], 3),
    ]
    t5592_bin_feats = [
        ("has_2x_line", lambda r: r["has_2x_line"]),
        ("in_beat_cluster", lambda r: r["in_beat_cluster"]),
        ("multi_line_within_15s", lambda r: r["multi_line"]),
    ]
    for target_name in ("ALL", *REGIONS):
        sub_t = six_clean_rows if target_name == "ALL" else [r for r in six_clean_rows if r["region"] == target_name]
        for fnd in ("old", "new"):
            fol_rows = [r for r in sub_t if r["finder"] == fnd and r["follow"] >= SURE]
            drp = [r for r in fol_rows if r["twice"] > BEAT]
            kep = [r for r in fol_rows if r["twice"] <= BEAT]
            nd, nk = len(drp), len(kep)
            in_bc_d = sum(1 for r in drp if r["in_beat_cluster"] == 1)
            h2x_d = sum(1 for r in drp if r["has_2x_line"] == 1)
            h2x_k = sum(1 for r in kep if r["has_2x_line"] == 1)
            harm_d = sum(1 for r in drp if r["has_2x_line"] == 1 or r["has_half_line"] == 1)
            bc_harm_d = sum(1 for r in drp if r["in_beat_cluster"] == 1 and (r["has_2x_line"] == 1 or r["has_half_line"] == 1))
            bc_harm_w0_d = sum(
                1 for r in drp
                if r["in_beat_cluster"] == 1 and (r["has_2x_line"] == 1 or r["has_half_line"] == 1) and r["way"] == 0.0
            )
            nb_ge2_d = sum(1 for r in drp if r["nb_bad_60s"] >= 2)
            nb_ge3_d = sum(1 for r in drp if r["nb_bad_60s"] >= 3)
            nb_eq1_d = sum(1 for r in drp if r["nb_bad_60s"] == 1)
            ml_d = sum(1 for r in drp if r["multi_line"] == 1)
            ml_k = sum(1 for r in kep if r["multi_line"] == 1)
            med_in30_all = quantile_type7(sorted(float(r["in_30s"]) for r in fol_rows), 0.5) if fol_rows else math.nan
            med_ms_d = quantile_type7(sorted(r["ms"] for r in drp), 0.5) if nd else math.nan
            med_ms_k = quantile_type7(sorted(r["ms"] for r in kep), 0.5) if nk else math.nan
            med_snd_d = quantile_type7(sorted(float(r["sounds"]) for r in drp), 0.5) if nd else math.nan
            med_snd_k = quantile_type7(sorted(float(r["sounds"]) for r in kep), 0.5) if nk else math.nan
            add(
                f"BRIDGE_T5592_SUMMARY | target={target_name} | finder={fnd} | n_fol={len(fol_rows)} | "
                f"n_drop={nd} ({fmt_pct(nd / len(fol_rows) if fol_rows else math.nan)}%) | "
                f"drop_in_beat_cluster={in_bc_d}/{nd} ({fmt_pct(in_bc_d / nd if nd else math.nan)}%) | "
                f"drop_nb_bad60s=(eq1:{nb_eq1_d},ge2:{nb_ge2_d},ge3:{nb_ge3_d}) | "
                f"drop_harm=(any:{harm_d},bc_and_harm:{bc_harm_d},bc_harm_way0:{bc_harm_w0_d}) | "
                f"drop_has2x={h2x_d}/{nd} ({fmt_pct(h2x_d / nd if nd else math.nan)}%) | "
                f"keep_has2x={h2x_k}/{nk} ({fmt_pct(h2x_k / nk if nk else math.nan)}%) | "
                f"drop_multi={ml_d}/{nd} ({fmt_pct(ml_d / nd if nd else math.nan)}%) | "
                f"keep_multi={ml_k}/{nk} ({fmt_pct(ml_k / nk if nk else math.nan)}%) | "
                f"med_in30s_all={fmt(med_in30_all, 1)} | med_ms=({fmt(med_ms_d, 1)} vs {fmt(med_ms_k, 1)}) | "
                f"med_sounds=({fmt(med_snd_d, 1)} vs {fmt(med_snd_k, 1)})"
            )

    # Detailed ALL-regions T-5592 bridge with week-cluster CIs
    draws_six_all_cont = make_cluster_draws(len(six_all_weeks), B_CONT, SEED_SIX_ALL_WEEK)
    for fnd in ("old", "new"):
        fol_rows = [r for r in six_clean_rows if r["finder"] == fnd and r["follow"] >= SURE]
        for fname, ffn in t5592_bin_feats:
            st = binary_feature_stats(fol_rows, ffn, six_all_weeks, lambda r: r["rec_week"], draws_six_all_week)
            add(
                f"BRIDGE_T5592_ALL_BIN | finder={fnd} | feat={fname} | "
                f"f1_drop={st['d1']}/{st['n1']} ({fmt_pct(st['r1'])}%) | "
                f"f0_drop={st['d0']}/{st['n0']} ({fmt_pct(st['r0'])}%) | "
                f"diff_pp={fmt_pct(st['diff'], signed=True)} ({fmt_pct(st['diff_lo'], signed=True)} to {fmt_pct(st['diff_hi'], signed=True)})"
            )
        for fname, ffn, digs in t5592_cont_feats:
            st = continuous_feature_stats(fol_rows, ffn, six_all_weeks, lambda r: r["rec_week"], draws_six_all_cont)
            add(
                f"BRIDGE_T5592_ALL_CONT | finder={fnd} | feat={fname} | n_drop={st['nd']} | n_keep={st['nk']} | "
                f"med_drop={fmt(st['med_d'], digs)} | med_keep={fmt(st['med_k'], digs)} | "
                f"cliffs_delta={fmt(st['delta'], 4, signed=True)} ({fmt(st['cd_lo'], 4, signed=True)} to {fmt(st['cd_hi'], 4, signed=True)})"
            )

    # Per-region T-5592 observable feature bridge (closes plan.md:185)
    for reg in REGIONS:
        sub_r = [r for r in six_clean_rows if r["region"] == reg]
        for fnd in ("old", "new"):
            fol_rows = [r for r in sub_r if r["finder"] == fnd and r["follow"] >= SURE]
            drp = [r for r in fol_rows if r["twice"] > BEAT]
            kep = [r for r in fol_rows if r["twice"] <= BEAT]
            for fname, ffn, digs in t5592_cont_feats:
                dv = sorted(float(ffn(r)) for r in drp)
                kv = sorted(float(ffn(r)) for r in kep)
                md = quantile_type7(dv, 0.5) if dv else math.nan
                mk = quantile_type7(kv, 0.5) if kv else math.nan
                cd = weighted_cliffs_delta([(v, 1) for v in dv], [(v, 1) for v in kv]) if (dv and kv) else math.nan
                add(
                    f"BRIDGE_T5592_REG_CONT | region={reg} | finder={fnd} | feat={fname} | "
                    f"n_drop={len(dv)} | n_keep={len(kv)} | med_drop={fmt(md, digs)} | "
                    f"med_keep={fmt(mk, digs)} | cliffs_delta={fmt(cd, 4, signed=True)}"
                )

    # =========================================================================
    # SECTION 12: LOCKED PRE-SCORING VERDICTS (plan.md Section 4)
    # =========================================================================
    add("")
    add("# SECTION 12: VERDICTS (strictly following plan.md Section 4 thresholds)")

    def ci_excludes_zero(lo: float, hi: float) -> bool:
        return (not math.isnan(lo)) and (not math.isnan(hi)) and (lo > 0.0 or hi < 0.0)

    d_3m = diff_cache[("four", "follow_and_twice", "new_3mends", "old")]
    d_nb = diff_cache[("four", "follow_and_twice", "new_with_nobeat", "old")]
    d_m5 = diff_cache[("four", "follow_and_twice", "new_with_nobeat", "new_3mends")]
    cond_a1 = (
        (abs(d_3m["dtpr"]) >= 0.05 and ci_excludes_zero(d_3m["t_lo"], d_3m["t_hi"]))
        or (abs(d_3m["dfpr"]) >= 0.05 and ci_excludes_zero(d_3m["f_lo"], d_3m["f_hi"]))
        or (abs(d_nb["dtpr"]) >= 0.05 and ci_excludes_zero(d_nb["t_lo"], d_nb["t_hi"]))
        or (abs(d_nb["dfpr"]) >= 0.05 and ci_excludes_zero(d_nb["f_lo"], d_nb["f_hi"]))
    )
    cond_a2 = (
        (abs(d_m5["dtpr"]) >= 0.03 and ci_excludes_zero(d_m5["t_lo"], d_m5["t_hi"]))
        or (abs(d_m5["dfpr"]) >= 0.03 and ci_excludes_zero(d_m5["f_lo"], d_m5["f_hi"]))
    )
    all_ft = target_cache[("ALL", "follow_and_twice")]
    rej_lo, rej_hi, _ = ci95(all_ft["b_drej"])
    sym_shrink_frac = 1.0 - sym_all_ft["dp"] / all_ft["dp"]
    cond_a3 = (abs(all_ft["d_rej"]) >= 0.15 and ci_excludes_zero(rej_lo, rej_hi) and sym_shrink_frac >= 0.50)
    any_sig_a = (
        ci_excludes_zero(d_3m["t_lo"], d_3m["t_hi"])
        or ci_excludes_zero(d_3m["f_lo"], d_3m["f_hi"])
        or ci_excludes_zero(d_nb["t_lo"], d_nb["t_hi"])
        or ci_excludes_zero(d_nb["f_lo"], d_nb["f_hi"])
        or ci_excludes_zero(d_m5["t_lo"], d_m5["t_hi"])
        or ci_excludes_zero(d_m5["f_lo"], d_m5["f_hi"])
        or ci_excludes_zero(rej_lo, rej_hi)
    )
    if cond_a1 or cond_a2 or cond_a3:
        verdict_a = "CIRCULARITY_AND_UNEQUAL_JUDGE_CONFIRMED"
    elif any_sig_a:
        verdict_a = "MODERATE_JUDGE_ASYMMETRY"
    else:
        verdict_a = "NO_EVIDENCE_OF_JUDGE_ASYMMETRY"
    add(
        f"VERDICT_A | outcome={verdict_a} | cond_a1_sadeon_5pp={cond_a1} | "
        f"cond_a2_mend5_3pp={cond_a2} | cond_a3_t5592_rej_and_shrink={cond_a3} | "
        f"t5592_rej_diff_pp={fmt_pct(all_ft['d_rej'], signed=True)} | "
        f"t5592_sym_gap_shrink_pct={fmt(100*sym_shrink_frac, 1)}"
    )

    for target_name in ("ALL", *REGIONS):
        res_ft = deconv_cache[("cal_separate_nobeat", "follow_and_twice", target_name)]
        res_f = deconv_cache[("cal_separate_nobeat", "follow_only", target_name)]
        j_ft_lo, j_ft_hi, _ = ci95(res_ft["joint"]["d_clip"])
        j_f_lo, j_f_hi, _ = ci95(res_f["joint"]["d_clip"])
        if res_ft["gate_pass"] and res_f["gate_pass"] and j_ft_lo > 0.0 and j_f_lo > 0.0:
            verdict_b = "DECONVOLVED_PRECISION_GAIN_SUPPORTED"
        elif res_ft["gate_pass"] and (j_ft_hi < 0.0 or (res_ft["d_clip"] < -0.03 and j_ft_hi < 0.0)):
            verdict_b = "DECONVOLVED_PRECISION_LOSS_DETECTED"
        else:
            verdict_b = "PRECISION_GAIN_UNVERIFIED_NON_TRANSPORTABLE"
        add(
            f"VERDICT_B | target={target_name} | outcome={verdict_b} | "
            f"ft_gate={'PASS' if res_ft['gate_pass'] else 'FAIL'} | "
            f"ft_d_clip={fmt_pct(res_ft['d_clip'], signed=True)}pp ({fmt_pct(j_ft_lo, signed=True)} to {fmt_pct(j_ft_hi, signed=True)}) | "
            f"f_gate={'PASS' if res_f['gate_pass'] else 'FAIL'} | "
            f"f_d_clip={fmt_pct(res_f['d_clip'], signed=True)}pp ({fmt_pct(j_f_lo, signed=True)} to {fmt_pct(j_f_hi, signed=True)})"
        )

    for arm_name in ("old", "new_3mends"):
        h1 = h1_stats[arm_name]
        if h1["r0"] < 0.10:
            v_h1 = "PRIMARY_DRIVER"
        elif h1["diff"] >= 0.10 and ci_excludes_zero(h1["diff_lo"], h1["diff_hi"]):
            v_h1 = "SECONDARY_CONTRIBUTOR"
        else:
            v_h1 = "NOT_SUPPORTED"

        b_sh = mech_bin_cache[("answer_1_strict", arm_name, "is_shallow_lt300m")]
        b_2x = mech_bin_cache[("answer_1_strict", arm_name, "has_2x_line")]
        c_ms = mech_cont_cache[("answer_1_strict", arm_name, "ms")]
        c_d2 = mech_cont_cache[("answer_1_strict", arm_name, "delay_to_2way")]
        h2_prim = (
            (b_sh["diff"] >= 0.15 and ci_excludes_zero(b_sh["diff_lo"], b_sh["diff_hi"]))
            or (b_2x["diff"] >= 0.25 and ci_excludes_zero(b_2x["diff_lo"], b_2x["diff_hi"]))
            or (abs(c_ms["delta"]) >= 0.25 and ci_excludes_zero(c_ms["cd_lo"], c_ms["cd_hi"]))
            or (abs(c_d2["delta"]) >= 0.25 and ci_excludes_zero(c_d2["cd_lo"], c_d2["cd_hi"]))
        )
        h2_sec = (
            (b_sh["diff"] >= 0.08 and ci_excludes_zero(b_sh["diff_lo"], b_sh["diff_hi"]))
            or (b_2x["diff"] >= 0.08 and ci_excludes_zero(b_2x["diff_lo"], b_2x["diff_hi"]))
            or (abs(c_ms["delta"]) >= 0.12 and ci_excludes_zero(c_ms["cd_lo"], c_ms["cd_hi"]))
            or (abs(c_d2["delta"]) >= 0.12 and ci_excludes_zero(c_d2["cd_lo"], c_d2["cd_hi"]))
        )
        v_h2 = "PRIMARY_DRIVER" if h2_prim else "SECONDARY_CONTRIBUTOR" if h2_sec else "NOT_SUPPORTED"

        b_ml = mech_bin_cache[("answer_1_strict", arm_name, "multi_line_within_15s")]
        b_mw = mech_bin_cache[("answer_1_strict", arm_name, "multi_whale_min_ge2")]
        c_cr = mech_cont_cache[("answer_1_strict", arm_name, "click_rate_s")]
        c_ln = mech_cont_cache[("answer_1_strict", arm_name, "lines_within_15s")]
        h3_prim = (
            (b_ml["diff"] >= 0.15 and ci_excludes_zero(b_ml["diff_lo"], b_ml["diff_hi"]))
            or (b_mw["diff"] >= 0.15 and ci_excludes_zero(b_mw["diff_lo"], b_mw["diff_hi"]))
            or (abs(c_cr["delta"]) >= 0.25 and ci_excludes_zero(c_cr["cd_lo"], c_cr["cd_hi"]))
            or (abs(c_ln["delta"]) >= 0.25 and ci_excludes_zero(c_ln["cd_lo"], c_ln["cd_hi"]))
        )
        h3_sec = (
            (b_ml["diff"] >= 0.08 and ci_excludes_zero(b_ml["diff_lo"], b_ml["diff_hi"]))
            or (b_mw["diff"] >= 0.08 and ci_excludes_zero(b_mw["diff_lo"], b_mw["diff_hi"]))
            or (abs(c_cr["delta"]) >= 0.12 and ci_excludes_zero(c_cr["cd_lo"], c_cr["cd_hi"]))
            or (abs(c_ln["delta"]) >= 0.12 and ci_excludes_zero(c_ln["cd_lo"], c_ln["cd_hi"]))
        )
        v_h3 = "PRIMARY_DRIVER" if h3_prim else "SECONDARY_CONTRIBUTOR" if h3_sec else "NOT_SUPPORTED"

        h4_feats = [mech_cont_cache[("answer_1_strict", arm_name, f)] for f in ("score", "follow", "track_span_s", "abs_way")]
        h4_prim = any(abs(c["delta"]) >= 0.25 and ci_excludes_zero(c["cd_lo"], c["cd_hi"]) for c in h4_feats)
        h4_sec = any(abs(c["delta"]) >= 0.12 and ci_excludes_zero(c["cd_lo"], c["cd_hi"]) for c in h4_feats)
        v_h4 = "PRIMARY_DRIVER" if h4_prim else "SECONDARY_CONTRIBUTOR" if h4_sec else "NOT_SUPPORTED"

        add(
            f"VERDICT_C | arm={arm_name} | H1_side_only_beats={v_h1} | "
            f"H2_multipath_depth_delay={v_h2} | H3_whale_click_crowding={v_h3} | "
            f"H4_weak_short_unstable_track={v_h4} | "
            f"H3_signs=(multi_line={fmt_pct(b_ml['diff'], signed=True)}pp,multi_whale={fmt_pct(b_mw['diff'], signed=True)}pp,"
            f"click_rate_cd={fmt(c_cr['delta'], 4, signed=True)},lines15s_cd={fmt(c_ln['delta'], 4, signed=True)})"
        )

    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Run T-5592 single-mic judge audit on Atlantic 4-mic ground truth.")
    parser.add_argument(
        "--no-write",
        action="store_true",
        help="Do not write summary.txt; verify byte-for-byte identity against existing summary.txt.",
    )
    args = parser.parse_args()
    text = run_audit()
    out_path = HERE / "summary.txt"
    if args.no_write:
        if not out_path.exists():
            sys.stdout.write(text)
            return 0
        existing = out_path.read_text(encoding="utf-8")
        if existing != text:
            diff = "".join(
                difflib.unified_diff(
                    existing.splitlines(keepends=True),
                    text.splitlines(keepends=True),
                    fromfile="summary.txt (existing)",
                    tofile="summary.txt (computed)",
                )
            )
            sys.stderr.write(f"MISMATCH against {out_path.name}:\n{diff[:4000]}\n")
            return 1
        print(f"OK: --no-write matched {out_path.name} exactly ({len(text)} bytes, {len(text.splitlines())} lines, 0 diff).")
        return 0
    out_path.write_text(text, encoding="utf-8")
    print(f"WROTE {out_path.name}: {len(text)} bytes, {len(text.splitlines())} lines.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
