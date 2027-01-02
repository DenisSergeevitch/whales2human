#!/usr/bin/env python3
"""Pre-registered scorer for within-type tempo autocorrelation decay across oceans.

Standard library only (Python 3.11+). Zero hardcoded local user paths.
Implements experiments/tempo-memory-decay/plan.md verbatim.

Usage:
    python3 -I experiments/tempo-memory-decay/score.py --self-test
    python3 -I experiments/tempo-memory-decay/score.py --data-dir "$D" \
        --json-out experiments/tempo-memory-decay/results.json
"""
from __future__ import annotations

import argparse
import collections
import csv
import hashlib
import json
import math
import os
import random
import re
import sys
from pathlib import Path
from typing import Any

SEED = 20261228
B_PERM = 1000
B_BOOT = 2000
B_BOOT_PERM = 100
LAGS = (1, 2, 3, 4, 5)
BOUT_GAP_S = 10.0

EXPECTED_SHA256 = {
    "S19A": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "S782M": "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
    "S01": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "coda_pairs": "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b",
}

T3340_DUPLICATE_CODANUMS = frozenset({
    135, 136, 137, 138, 139, 140, 141, 142, 143, 144, 145, 146, 147, 148,
    278, 279,
    1029, 1030, 1032, 1033, 1034, 1035, 1036, 1037, 1038,
    2976,
    3090, 3091, 3092, 3095, 3096,
    5917, 6101,
})

MONTH_MAP = {
    "jan": 1, "january": 1, "ינואר": 1, "ינו": 1,
    "feb": 2, "february": 2, "פברואר": 2, "פבר": 2,
    "mar": 3, "march": 3, "מרץ": 3, "מרס": 3,
    "apr": 4, "april": 4, "אפריל": 4, "אפר": 4,
    "may": 5, "מאי": 5,
    "jun": 6, "june": 6, "יוני": 6,
    "jul": 7, "july": 7, "יולי": 7,
    "aug": 8, "august": 8, "אוגוסט": 8, "אוג": 8,
    "sep": 9, "sept": 9, "september": 9, "ספטמבר": 9, "ספט": 9,
    "oct": 10, "october": 10, "אוקטובר": 10, "אוק": 10,
    "nov": 11, "november": 11, "נובמבר": 11, "נוב": 11,
    "dec": 12, "december": 12, "דצמבר": 12, "דצמ": 12,
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def resolve_input(data_dir: Path, candidates: list[str]) -> Path:
    for rel in candidates:
        p = data_dir / rel
        if p.is_file():
            return p
    raise FileNotFoundError(
        f"None of {candidates} found under {data_dir}"
    )


def load_coda_pairs_second(coda_pairs_path: Path, table: str) -> set[int]:
    drop: set[int] = set()
    with coda_pairs_path.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            if row["table"] != table:
                continue
            click_twice = int(row["click_twice"] or 0)
            line = int(row["line"])
            other_line = int(row["other_line"])
            drop.add(click_twice if click_twice else max(line, other_line))
    return drop


def normalize_s19a_date(raw: str) -> str:
    s = raw.strip()
    if not s:
        raise ValueError("Empty date")
    parts = re.split(r"[-/\s]+", s)
    if len(parts) != 3:
        raise ValueError(f"Unrecognized S19A date format: {raw!r}")
    a, b, c = parts
    # YYYY-MM-DD
    if len(a) == 4 and a.isdigit():
        y, m, d = int(a), int(b), int(c)
    else:
        d = int(a)
        y = int(c)
        if y < 100:
            y += 2000
        if b.isdigit():
            m = int(b)
        else:
            key = b.strip(".").lower()
            if key not in MONTH_MAP:
                raise ValueError(f"Unknown month token {b!r} in {raw!r}")
            m = MONTH_MAP[key]
    return f"{y:04d}-{m:02d}-{d:02d}"


def normalize_s782m_date(row: dict[str, str]) -> str:
    y = int(float(row["year"]))
    m = int(float(row["month"]))
    d = int(float(row["day"]))
    return f"{y:04d}-{m:02d}-{d:02d}"


def is_valid_type(val: str) -> bool:
    s = (val or "").strip()
    return bool(s) and s.upper() not in {"NA", "NAN", "NONE", "NULL"}


def parse_float(val: str) -> float | None:
    s = (val or "").strip()
    if not s or s.upper() in {"NA", "NAN", "NONE", "NULL"}:
        return None
    try:
        x = float(s)
    except ValueError:
        return None
    return x if math.isfinite(x) else None


def load_s19a_runs(
    s19a_path: Path, coda_pairs_path: Path
) -> tuple[list[dict[str, Any]], dict[str, int]]:
    drop_lines = load_coda_pairs_second(coda_pairs_path, "S19A")
    counts = {
        "total_rows": 0,
        "dropped_coda_pairs": 0,
        "dropped_non_focal_or_invalid": 0,
        "dropped_single_tag_dup": 0,
        "retained_codas": 0,
    }
    by_date_tag: dict[tuple[str, str], list[dict[str, Any]]] = collections.defaultdict(list)
    seen_single_tag: set[tuple[str, str, float, float, int]] = set()

    with s19a_path.open("r", encoding="utf-8-sig", newline="") as f:
        for csv_line, row in enumerate(csv.DictReader(f), start=2):
            counts["total_rows"] += 1
            if csv_line in drop_lines:
                counts["dropped_coda_pairs"] += 1
                continue
            focal = parse_float(row.get("Focal", ""))
            dur = parse_float(row.get("Duration", ""))
            tsto = parse_float(row.get("TsTo", ""))
            nclicks_f = parse_float(row.get("nClicks", ""))
            tag = (row.get("Tag") or "").strip()
            raw_date = (row.get("Date") or "").strip()
            ctype = (row.get("guy_coda_type") or "").strip()
            if (
                focal != 1.0
                or dur is None
                or dur <= 0.0
                or tsto is None
                or nclicks_f is None
                or not tag
                or not raw_date
                or not is_valid_type(ctype)
            ):
                counts["dropped_non_focal_or_invalid"] += 1
                continue
            norm_date = normalize_s19a_date(raw_date)
            dup_key = (norm_date, tag, tsto, dur, int(round(nclicks_f)))
            if dup_key in seen_single_tag:
                counts["dropped_single_tag_dup"] += 1
                continue
            seen_single_tag.add(dup_key)
            counts["retained_codas"] += 1
            by_date_tag[(norm_date, tag)].append({
                "tsto": tsto,
                "csv_line": csv_line,
                "ctype": ctype,
                "log_dur": math.log(dur),
            })

    runs: list[dict[str, Any]] = []
    for (norm_date, tag), items in sorted(by_date_tag.items()):
        items.sort(key=lambda x: (x["tsto"], x["csv_line"]))
        bout_id = 0
        prev_tsto: float | None = None
        cur_type: str | None = None
        cur_vals: list[float] = []
        for it in items:
            new_bout = prev_tsto is not None and (it["tsto"] - prev_tsto) > BOUT_GAP_S
            if new_bout or it["ctype"] != cur_type:
                if cur_vals:
                    runs.append({
                        "cluster": norm_date,
                        "group": f"{norm_date}|{tag}|B{bout_id}|{cur_type}",
                        "ctype": cur_type,
                        "values": cur_vals,
                    })
                if new_bout:
                    bout_id += 1
                cur_type = it["ctype"]
                cur_vals = [it["log_dur"]]
            else:
                cur_vals.append(it["log_dur"])
            prev_tsto = it["tsto"]
        if cur_vals:
            runs.append({
                "cluster": norm_date,
                "group": f"{norm_date}|{tag}|B{bout_id}|{cur_type}",
                "ctype": cur_type,
                "values": cur_vals,
            })

    counts["total_runs"] = len(runs)
    return runs, counts


def load_s782m_runs(
    s782m_path: Path,
    loc_filter: str | None = None,
    min_codamax: float | None = None,
    use_t3340_dedup: bool = False,
) -> tuple[list[dict[str, Any]], dict[str, int]]:
    counts = {
        "total_rows": 0,
        "dropped_contam_or_invalid": 0,
        "dropped_exact_dup": 0,
        "dropped_t3340_dup": 0,
        "dropped_subset_filter": 0,
        "retained_codas": 0,
    }
    by_date_file: dict[tuple[str, str], list[dict[str, Any]]] = collections.defaultdict(list)
    seen_exact: set[tuple[Any, ...]] = set()

    with s782m_path.open("r", encoding="utf-8-sig", newline="") as f:
        for csv_line, row in enumerate(csv.DictReader(f), start=2):
            counts["total_rows"] += 1
            contam = (row.get("codacontam") or "").strip().lower()
            dur = parse_float(row.get("duration", ""))
            codanum_f = parse_float(row.get("codanum", ""))
            nclicks_f = parse_float(row.get("nclicks", ""))
            file_id = (row.get("file") or "").strip()
            ctype = (row.get("codatype") or "").strip()
            loc = (row.get("loc") or "").strip().upper()
            if (
                contam != "clean"
                or dur is None
                or dur <= 0.0
                or codanum_f is None
                or nclicks_f is None
                or not file_id
                or not is_valid_type(ctype)
            ):
                counts["dropped_contam_or_invalid"] += 1
                continue
            norm_date = normalize_s782m_date(row)
            codanum = int(round(codanum_f))
            nclicks = int(round(nclicks_f))

            if use_t3340_dedup:
                if codanum in T3340_DUPLICATE_CODANUMS:
                    counts["dropped_t3340_dup"] += 1
                    continue
            else:
                icis = tuple(
                    round(parse_float(row.get(f"ICI{i}", "0")) or 0.0, 6)
                    for i in range(1, 10)
                )
                exact_key = (loc, norm_date, file_id, nclicks, round(dur, 6), icis)
                if exact_key in seen_exact:
                    counts["dropped_exact_dup"] += 1
                    continue
                seen_exact.add(exact_key)

            if loc_filter is not None and loc != loc_filter:
                counts["dropped_subset_filter"] += 1
                continue
            if min_codamax is not None:
                cmax = parse_float(row.get("codamax", ""))
                if cmax is None or cmax < min_codamax:
                    counts["dropped_subset_filter"] += 1
                    continue

            counts["retained_codas"] += 1
            by_date_file[(norm_date, file_id)].append({
                "codanum": codanum,
                "csv_line": csv_line,
                "ctype": ctype,
                "log_dur": math.log(dur),
            })

    runs: list[dict[str, Any]] = []
    for (norm_date, file_id), items in sorted(by_date_file.items()):
        items.sort(key=lambda x: (x["codanum"], x["csv_line"]))
        cur_type: str | None = None
        cur_vals: list[float] = []
        run_idx = 0
        for it in items:
            if it["ctype"] != cur_type:
                if cur_vals:
                    runs.append({
                        "cluster": norm_date,
                        "group": f"{norm_date}|F{file_id}|R{run_idx}|{cur_type}",
                        "ctype": cur_type,
                        "values": cur_vals,
                    })
                    run_idx += 1
                cur_type = it["ctype"]
                cur_vals = [it["log_dur"]]
            else:
                cur_vals.append(it["log_dur"])
        if cur_vals:
            runs.append({
                "cluster": norm_date,
                "group": f"{norm_date}|F{file_id}|R{run_idx}|{cur_type}",
                "ctype": cur_type,
                "values": cur_vals,
            })

    counts["total_runs"] = len(runs)
    return runs, counts


def load_s01_runs(
    s01_path: Path, coda_pairs_path: Path
) -> tuple[list[dict[str, Any]], dict[str, int]]:
    drop_lines = load_coda_pairs_second(coda_pairs_path, "dialogues")
    counts = {
        "total_rows": 0,
        "dropped_coda_pairs": 0,
        "dropped_non_whale1_or_invalid": 0,
        "dropped_single_tag_dup": 0,
        "retained_codas": 0,
    }
    by_tag: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)
    seen_single_tag: set[tuple[str, float, float, int]] = set()

    with s01_path.open("r", encoding="utf-8-sig", newline="") as f:
        for csv_line, row in enumerate(csv.DictReader(f), start=2):
            counts["total_rows"] += 1
            if csv_line in drop_lines:
                counts["dropped_coda_pairs"] += 1
                continue
            whale = parse_float(row.get("Whale", ""))
            dur = parse_float(row.get("Duration", ""))
            tsto = parse_float(row.get("TsTo", ""))
            nclicks_f = parse_float(row.get("nClicks", ""))
            rec = (row.get("REC") or "").strip()
            if (
                whale != 1.0
                or dur is None
                or dur <= 0.0
                or tsto is None
                or nclicks_f is None
                or nclicks_f <= 0
                or len(rec) < 6
            ):
                counts["dropped_non_whale1_or_invalid"] += 1
                continue
            tag = rec[:6]
            nclicks = int(round(nclicks_f))
            dup_key = (tag, tsto, dur, nclicks)
            if dup_key in seen_single_tag:
                counts["dropped_single_tag_dup"] += 1
                continue
            seen_single_tag.add(dup_key)
            counts["retained_codas"] += 1
            by_tag[tag].append({
                "tsto": tsto,
                "csv_line": csv_line,
                "ctype": str(nclicks),
                "log_dur": math.log(dur),
            })

    runs: list[dict[str, Any]] = []
    for tag, items in sorted(by_tag.items()):
        items.sort(key=lambda x: (x["tsto"], x["csv_line"]))
        day_cluster = tag[:5]
        bout_id = 0
        prev_tsto: float | None = None
        cur_type: str | None = None
        cur_vals: list[float] = []
        for it in items:
            new_bout = prev_tsto is not None and (it["tsto"] - prev_tsto) > BOUT_GAP_S
            if new_bout or it["ctype"] != cur_type:
                if cur_vals:
                    runs.append({
                        "cluster": day_cluster,
                        "group": f"{tag}|B{bout_id}|N{cur_type}",
                        "ctype": cur_type,
                        "values": cur_vals,
                    })
                if new_bout:
                    bout_id += 1
                cur_type = it["ctype"]
                cur_vals = [it["log_dur"]]
            else:
                cur_vals.append(it["log_dur"])
            prev_tsto = it["tsto"]
        if cur_vals:
            runs.append({
                "cluster": day_cluster,
                "group": f"{tag}|B{bout_id}|N{cur_type}",
                "ctype": cur_type,
                "values": cur_vals,
            })

    counts["total_runs"] = len(runs)
    return runs, counts


def demean(vals: list[float]) -> list[float]:
    m = sum(vals) / len(vals)
    return [v - m for v in vals]


def yule_walker_pacf2(r1: float, r2: float) -> float:
    denom = 1.0 - r1 * r1
    if denom < 1.0 - 0.9999 * 0.9999:
        denom = 1.0 - 0.9999 * 0.9999
    return (r2 - r1 * r1) / denom


def compute_run_stats(
    residuals: list[float], lags: tuple[int, ...] = LAGS, fixed_min_len: int | None = 6
) -> dict[int, tuple[int, float, float, float, float, float]]:
    """Return per-lag sufficient statistics for one run:
    (n_pairs, s_xy, s_x2, s_y2, null_num, null_den).
    """
    n = len(residuals)
    ss = sum(e * e for e in residuals)
    out: dict[int, tuple[int, float, float, float, float, float]] = {}
    for k in lags:
        min_req = fixed_min_len if fixed_min_len is not None else (k + 2)
        if n < min_req or ss <= 0.0:
            continue
        m = n - k
        s_xy = 0.0
        s_x2 = 0.0
        s_y2 = 0.0
        for i in range(m):
            a = residuals[i]
            b = residuals[i + k]
            s_xy += a * b
            s_x2 += a * a
            s_y2 += b * b
        null_num = -m * (ss / (n * (n - 1)))
        null_den = m * (ss / n)
        out[k] = (m, s_xy, s_x2, s_y2, null_num, null_den)
    return out


def aggregate_stats(
    cluster_stats: list[dict[int, list[float]]], lags: tuple[int, ...] = LAGS
) -> tuple[dict[int, float], dict[int, float], dict[int, float], dict[int, int]]:
    """Aggregate observed correlation and the ratio-of-expected-sums null approximation.

    Note: r_null_ratio_approx = E[sum xy] / sqrt(E[sum x^2] * E[sum y^2]) is a
    ratio-of-expectations approximation to E[r_perm], not the exact mean of
    permuted correlations because the denominator varies across permutations.
    """
    r_obs: dict[int, float] = {}
    r_null_ratio_approx: dict[int, float] = {}
    r_adj_ratio_approx: dict[int, float] = {}
    n_pairs: dict[int, int] = {}
    for k in lags:
        m_tot = 0.0
        s_xy = 0.0
        s_x2 = 0.0
        s_y2 = 0.0
        n_num = 0.0
        n_den = 0.0
        for cs in cluster_stats:
            st = cs[k]
            m_tot += st[0]
            s_xy += st[1]
            s_x2 += st[2]
            s_y2 += st[3]
            n_num += st[4]
            n_den += st[5]
        n_pairs[k] = int(round(m_tot))
        if s_x2 > 0.0 and s_y2 > 0.0 and n_den > 0.0:
            ro = s_xy / math.sqrt(s_x2 * s_y2)
            rn = n_num / n_den
            r_obs[k] = ro
            r_null_ratio_approx[k] = rn
            r_adj_ratio_approx[k] = ro - rn
        else:
            r_obs[k] = float("nan")
            r_null_ratio_approx[k] = float("nan")
            r_adj_ratio_approx[k] = float("nan")
    return r_obs, r_null_ratio_approx, r_adj_ratio_approx, n_pairs


def percentile(sorted_vals: list[float], p: float) -> float:
    n = len(sorted_vals)
    if n == 0:
        return float("nan")
    idx = (n - 1) * p
    lo = int(math.floor(idx))
    hi = int(math.ceil(idx))
    if lo == hi:
        return sorted_vals[lo]
    return sorted_vals[lo] + (idx - lo) * (sorted_vals[hi] - sorted_vals[lo])


def classify_regime(
    r_adj: dict[int, float],
    delta_decay: float,
    pacf2: float,
    ci95: dict[str, list[float]],
    lodo: dict[str, list[float]],
) -> tuple[str, dict[str, bool], dict[str, bool]]:
    ar1_conds = {
        "r1_pos_ci_and_lodo": (
            r_adj[1] > 0.0 and ci95["lag_1"][0] > 0.0 and lodo["lag_1"][0] > 0.0
        ),
        "monotonic_1_3_5": (r_adj[1] > r_adj[3] > r_adj[5]),
        "decay_pos_ci": (delta_decay > 0.0 and ci95["delta_decay"][0] > 0.0),
        "pacf2_collapsed": (
            abs(pacf2) < 0.5 * r_adj[1]
            or (ci95["pacf2"][0] <= 0.0 <= ci95["pacf2"][1])
        ),
    }
    drift_conds = {
        "r1_and_r5_pos_ci": (
            r_adj[1] > 0.0
            and r_adj[5] > 0.0
            and ci95["lag_1"][0] > 0.0
            and ci95["lag_5"][0] > 0.0
        ),
        "no_sig_decay": (delta_decay <= 0.0 or ci95["delta_decay"][0] <= 0.0),
        "pacf2_pos_ci": (ci95["pacf2"][0] > 0.0),
    }
    if all(ar1_conds.values()):
        regime = "AR1_SHORT_MEMORY"
    elif all(drift_conds.values()):
        regime = "PERSISTENT_DRIFT"
    else:
        regime = "HETEROGENEOUS_OR_NULL"
    return regime, ar1_conds, drift_conds


def analyze_runs(
    runs: list[dict[str, Any]],
    spec_name: str,
    fixed_min_len: int | None = 6,
    b_perm: int = B_PERM,
    b_boot: int = B_BOOT,
    b_boot_perm: int = B_BOOT_PERM,
    seed: int = SEED,
) -> dict[str, Any]:
    # Filter eligible runs and demean each run
    prepared: list[dict[str, Any]] = []
    min_overall = fixed_min_len if fixed_min_len is not None else 3
    for r in runs:
        vals = r["values"]
        if len(vals) < min_overall:
            continue
        res = demean(vals)
        if sum(e * e for e in res) <= 0.0:
            continue
        st = compute_run_stats(res, LAGS, fixed_min_len)
        if not st:
            continue
        prepared.append({
            "cluster": r["cluster"],
            "len": len(res),
            "res": res,
            "stats": st,
        })

    clusters = sorted({p["cluster"] for p in prepared})
    cluster_idx_map = {c: i for i, c in enumerate(clusters)}
    n_clusters = len(clusters)
    n_runs = len(prepared)
    n_codas = sum(p["len"] for p in prepared)

    # Pre-aggregate per-cluster sufficient statistics
    cluster_list: list[dict[int, list[float]]] = [
        {k: [0.0, 0.0, 0.0, 0.0, 0.0, 0.0] for k in LAGS}
        for _ in range(n_clusters)
    ]
    for p in prepared:
        ci = cluster_idx_map[p["cluster"]]
        cm = cluster_list[ci]
        for k, st in p["stats"].items():
            arr = cm[k]
            for idx in range(6):
                arr[idx] += st[idx]

    r_obs, r_null_ratio_approx, r_adj_ratio_approx, n_pairs = aggregate_stats(cluster_list, LAGS)

    # Deterministic within-run permutation null (Nickell-bias guard + exact p-values).
    # Also retain per-cluster shuffled sums so LODO and bootstrap draws use the exact
    # same mean-of-permuted-correlations estimator (denominator varying per shuffle).
    rng_perm = random.Random(f"{seed}:perm:{spec_name}")
    c_perm_xy: dict[int, list[list[float]]] = {
        k: [[0.0] * b_perm for _ in range(n_clusters)] for k in LAGS
    }
    c_perm_x2: dict[int, list[list[float]]] = {
        k: [[0.0] * b_perm for _ in range(n_clusters)] for k in LAGS
    }
    c_perm_y2: dict[int, list[list[float]]] = {
        k: [[0.0] * b_perm for _ in range(n_clusters)] for k in LAGS
    }
    tot_perm_xy: dict[int, list[float]] = {k: [0.0] * b_perm for k in LAGS}
    tot_perm_x2: dict[int, list[float]] = {k: [0.0] * b_perm for k in LAGS}
    tot_perm_y2: dict[int, list[float]] = {k: [0.0] * b_perm for k in LAGS}
    perm_r: dict[int, list[float]] = {k: [] for k in LAGS}
    sqrt = math.sqrt

    for b in range(b_perm):
        for p in prepared:
            ci = cluster_idx_map[p["cluster"]]
            arr = list(p["res"])
            rng_perm.shuffle(arr)
            n = len(arr)
            for k in LAGS:
                min_req = fixed_min_len if fixed_min_len is not None else (k + 2)
                if n < min_req:
                    continue
                m = n - k
                xy = 0.0
                x2 = 0.0
                y2 = 0.0
                for i in range(m):
                    a = arr[i]
                    bb = arr[i + k]
                    xy += a * bb
                    x2 += a * a
                    y2 += bb * bb
                c_perm_xy[k][ci][b] += xy
                c_perm_x2[k][ci][b] += x2
                c_perm_y2[k][ci][b] += y2
                tot_perm_xy[k][b] += xy
                tot_perm_x2[k][b] += x2
                tot_perm_y2[k][b] += y2
        for k in LAGS:
            tx2 = tot_perm_x2[k][b]
            ty2 = tot_perm_y2[k][b]
            if tx2 > 0.0 and ty2 > 0.0:
                perm_r[k].append(tot_perm_xy[k][b] / sqrt(tx2 * ty2))
            else:
                perm_r[k].append(float("nan"))

    r_perm_mean = {
        k: sum(perm_r[k]) / len(perm_r[k]) if perm_r[k] else float("nan")
        for k in LAGS
    }
    r_adj = {k: r_obs[k] - r_perm_mean[k] for k in LAGS}
    delta_decay = r_adj[1] - r_adj[5]
    pacf2 = yule_walker_pacf2(r_adj[1], r_adj[2])

    # Two-sided permutation p-values
    p_perm: dict[str, float] = {}
    for k in LAGS:
        obs_abs = abs(r_adj[k])
        ge = sum(1 for v in perm_r[k] if abs(v - r_perm_mean[k]) >= obs_abs - 1e-15)
        p_perm[f"lag_{k}"] = (1 + ge) / (1 + b_perm)

    obs_decay_abs = abs(delta_decay)
    ge_decay = sum(
        1
        for i in range(b_perm)
        if abs((perm_r[1][i] - r_perm_mean[1]) - (perm_r[5][i] - r_perm_mean[5]))
        >= obs_decay_abs - 1e-15
    )
    p_perm["delta_decay"] = (1 + ge_decay) / (1 + b_perm)

    obs_pacf2_abs = abs(pacf2)
    ge_pacf2 = sum(
        1
        for i in range(b_perm)
        if abs(
            yule_walker_pacf2(
                perm_r[1][i] - r_perm_mean[1], perm_r[2][i] - r_perm_mean[2]
            )
        )
        >= obs_pacf2_abs - 1e-15
    )
    p_perm["pacf2"] = (1 + ge_pacf2) / (1 + b_perm)

    # Pre-slice per-cluster shuffled sums into disjoint blocks of size b_boot_perm
    # so repeated cluster copies within a bootstrap draw receive independent shuffles.
    n_blocks = max(1, b_perm // b_boot_perm)
    m_inner = min(b_boot_perm, b_perm)
    blocks_xy: dict[int, list[list[list[float]]]] = {
        k: [
            [c_perm_xy[k][ci][blk * m_inner : (blk + 1) * m_inner] for blk in range(n_blocks)]
            for ci in range(n_clusters)
        ]
        for k in LAGS
    }
    blocks_x2: dict[int, list[list[list[float]]]] = {
        k: [
            [c_perm_x2[k][ci][blk * m_inner : (blk + 1) * m_inner] for blk in range(n_blocks)]
            for ci in range(n_clusters)
        ]
        for k in LAGS
    }
    blocks_y2: dict[int, list[list[list[float]]]] = {
        k: [
            [c_perm_y2[k][ci][blk * m_inner : (blk + 1) * m_inner] for blk in range(n_blocks)]
            for ci in range(n_clusters)
        ]
        for k in LAGS
    }

    # Date-cluster bootstrap:
    # Primary ci95 uses within-draw mean of permuted correlations (m_inner independent shuffles).
    # Parallel ci95_ratio_approx quantifies the ratio-of-expected-sums approximation.
    rng_boot = random.Random(f"{seed}:boot:{spec_name}")
    boot_lags: dict[int, list[float]] = {k: [] for k in LAGS}
    boot_decay: list[float] = []
    boot_pacf2: list[float] = []
    boot_lags_approx: dict[int, list[float]] = {k: [] for k in LAGS}
    boot_decay_approx: list[float] = []
    boot_pacf2_approx: list[float] = []

    if n_clusters > 0:
        for _ in range(b_boot):
            idxs = [rng_boot.randrange(n_clusters) for _ in range(n_clusters)]
            sampled = [cluster_list[i] for i in idxs]
            ro_b, _, adj_b_approx, _ = aggregate_stats(sampled, LAGS)

            occ_counts: dict[int, int] = {}
            pairs: list[tuple[int, int]] = []
            for ci in idxs:
                occ = occ_counts.get(ci, 0)
                occ_counts[ci] = occ + 1
                pairs.append((ci, occ % n_blocks))

            adj_b: dict[int, float] = {}
            for k in LAGS:
                bxy_k = blocks_xy[k]
                bx2_k = blocks_x2[k]
                by2_k = blocks_y2[k]
                s_xy_it = map(sum, zip(*(bxy_k[ci][blk] for ci, blk in pairs)))
                s_x2_it = map(sum, zip(*(bx2_k[ci][blk] for ci, blk in pairs)))
                s_y2_it = map(sum, zip(*(by2_k[ci][blk] for ci, blk in pairs)))
                r_sum = 0.0
                r_cnt = 0
                for xy_v, x2_v, y2_v in zip(s_xy_it, s_x2_it, s_y2_it):
                    if x2_v > 0.0 and y2_v > 0.0:
                        r_sum += xy_v / sqrt(x2_v * y2_v)
                        r_cnt += 1
                if r_cnt > 0 and math.isfinite(ro_b[k]):
                    adj_b[k] = ro_b[k] - (r_sum / r_cnt)
                else:
                    adj_b[k] = float("nan")

                if math.isfinite(adj_b[k]):
                    boot_lags[k].append(adj_b[k])
                if math.isfinite(adj_b_approx[k]):
                    boot_lags_approx[k].append(adj_b_approx[k])

            if math.isfinite(adj_b[1]) and math.isfinite(adj_b[5]):
                boot_decay.append(adj_b[1] - adj_b[5])
            if math.isfinite(adj_b[1]) and math.isfinite(adj_b[2]):
                boot_pacf2.append(yule_walker_pacf2(adj_b[1], adj_b[2]))
            if math.isfinite(adj_b_approx[1]) and math.isfinite(adj_b_approx[5]):
                boot_decay_approx.append(adj_b_approx[1] - adj_b_approx[5])
            if math.isfinite(adj_b_approx[1]) and math.isfinite(adj_b_approx[2]):
                boot_pacf2_approx.append(yule_walker_pacf2(adj_b_approx[1], adj_b_approx[2]))

    def build_ci(
        bl: dict[int, list[float]], bd: list[float], bp: list[float]
    ) -> dict[str, list[float]]:
        out_ci: dict[str, list[float]] = {}
        for k in LAGS:
            vals = sorted(bl[k])
            out_ci[f"lag_{k}"] = [percentile(vals, 0.025), percentile(vals, 0.975)]
        vals_d = sorted(bd)
        out_ci["delta_decay"] = [percentile(vals_d, 0.025), percentile(vals_d, 0.975)]
        vals_p = sorted(bp)
        out_ci["pacf2"] = [percentile(vals_p, 0.025), percentile(vals_p, 0.975)]
        return out_ci

    ci95 = build_ci(boot_lags, boot_decay, boot_pacf2)
    ci95_ratio_approx = build_ci(boot_lags_approx, boot_decay_approx, boot_pacf2_approx)

    # Leave-One-Date-Out (LODO) sensitivity:
    # Primary lodo uses exact within-fold mean of all b_perm permuted correlations.
    # Parallel lodo_ratio_approx quantifies the ratio-of-expected-sums approximation.
    lodo_r1: list[float] = []
    lodo_r5: list[float] = []
    lodo_decay: list[float] = []
    lodo_pacf2: list[float] = []
    lodo_r1_approx: list[float] = []
    lodo_r5_approx: list[float] = []
    lodo_decay_approx: list[float] = []
    lodo_pacf2_approx: list[float] = []
    max_lodo_fold_diff = 0.0

    if n_clusters >= 2:
        for drop_idx in range(n_clusters):
            sub = [cluster_list[i] for i in range(n_clusters) if i != drop_idx]
            ro_l, _, adj_l_approx, _ = aggregate_stats(sub, LAGS)
            adj_l: dict[int, float] = {}
            for k in LAGS:
                txy = tot_perm_xy[k]
                tx2 = tot_perm_x2[k]
                ty2 = tot_perm_y2[k]
                dxy = c_perm_xy[k][drop_idx]
                dx2 = c_perm_x2[k][drop_idx]
                dy2 = c_perm_y2[k][drop_idx]
                r_sum = 0.0
                r_cnt = 0
                for b in range(b_perm):
                    x2_v = tx2[b] - dx2[b]
                    y2_v = ty2[b] - dy2[b]
                    if x2_v > 0.0 and y2_v > 0.0:
                        r_sum += (txy[b] - dxy[b]) / sqrt(x2_v * y2_v)
                        r_cnt += 1
                if r_cnt > 0 and math.isfinite(ro_l[k]):
                    adj_l[k] = ro_l[k] - (r_sum / r_cnt)
                    if math.isfinite(adj_l_approx[k]):
                        max_lodo_fold_diff = max(max_lodo_fold_diff, abs(adj_l[k] - adj_l_approx[k]))
                else:
                    adj_l[k] = float("nan")

            if math.isfinite(adj_l[1]):
                lodo_r1.append(adj_l[1])
            if math.isfinite(adj_l[5]):
                lodo_r5.append(adj_l[5])
            if math.isfinite(adj_l[1]) and math.isfinite(adj_l[5]):
                lodo_decay.append(adj_l[1] - adj_l[5])
            if math.isfinite(adj_l[1]) and math.isfinite(adj_l[2]):
                lodo_pacf2.append(yule_walker_pacf2(adj_l[1], adj_l[2]))

            if math.isfinite(adj_l_approx[1]):
                lodo_r1_approx.append(adj_l_approx[1])
            if math.isfinite(adj_l_approx[5]):
                lodo_r5_approx.append(adj_l_approx[5])
            if math.isfinite(adj_l_approx[1]) and math.isfinite(adj_l_approx[5]):
                lodo_decay_approx.append(adj_l_approx[1] - adj_l_approx[5])
            if math.isfinite(adj_l_approx[1]) and math.isfinite(adj_l_approx[2]):
                lodo_pacf2_approx.append(yule_walker_pacf2(adj_l_approx[1], adj_l_approx[2]))

    def build_lodo(
        lr1: list[float], lr5: list[float], ldec: list[float], lp2: list[float]
    ) -> dict[str, list[float]]:
        return {
            "lag_1": [min(lr1), max(lr1)] if lr1 else [float("nan"), float("nan")],
            "lag_5": [min(lr5), max(lr5)] if lr5 else [float("nan"), float("nan")],
            "delta_decay": [min(ldec), max(ldec)] if ldec else [float("nan"), float("nan")],
            "pacf2": [min(lp2), max(lp2)] if lp2 else [float("nan"), float("nan")],
        }

    lodo = build_lodo(lodo_r1, lodo_r5, lodo_decay, lodo_pacf2)
    lodo_ratio_approx = build_lodo(
        lodo_r1_approx, lodo_r5_approx, lodo_decay_approx, lodo_pacf2_approx
    )

    half_life = (
        (-math.log(2.0) / math.log(r_adj[1]))
        if (math.isfinite(r_adj[1]) and 0.0 < r_adj[1] < 1.0)
        else None
    )

    regime, ar1_conds, drift_conds = classify_regime(
        r_adj, delta_decay, pacf2, ci95, lodo
    )
    regime_ratio_approx, _, _ = classify_regime(
        r_adj, delta_decay, pacf2, ci95_ratio_approx, lodo_ratio_approx
    )

    # Quantify difference between within-draw shuffles and ratio-of-expected-sums approximation
    max_headline_diff = max(
        abs(r_perm_mean[k] - r_null_ratio_approx[k])
        for k in LAGS
        if math.isfinite(r_perm_mean[k]) and math.isfinite(r_null_ratio_approx[k])
    )
    max_ci95_diff = max(
        (
            max(abs(ci95[key][0] - ci95_ratio_approx[key][0]), abs(ci95[key][1] - ci95_ratio_approx[key][1]))
            for key in ci95
            if math.isfinite(ci95[key][0]) and math.isfinite(ci95_ratio_approx[key][0])
        ),
        default=0.0,
    )
    max_lodo_range_diff = max(
        (
            max(abs(lodo[key][0] - lodo_ratio_approx[key][0]), abs(lodo[key][1] - lodo_ratio_approx[key][1]))
            for key in lodo
            if math.isfinite(lodo[key][0]) and math.isfinite(lodo_ratio_approx[key][0])
        ),
        default=0.0,
    )

    return {
        "spec": spec_name,
        "fixed_min_len": fixed_min_len,
        "n_clusters": n_clusters,
        "n_runs": n_runs,
        "n_codas": n_codas,
        "n_pairs": {f"lag_{k}": n_pairs[k] for k in LAGS},
        "r_obs": {f"lag_{k}": r_obs[k] for k in LAGS},
        "r_perm_mean": {f"lag_{k}": r_perm_mean[k] for k in LAGS},
        "r_null_ratio_approx": {f"lag_{k}": r_null_ratio_approx[k] for k in LAGS},
        "r_adj": {f"lag_{k}": r_adj[k] for k in LAGS},
        "r_adj_ratio_approx": {f"lag_{k}": r_adj_ratio_approx[k] for k in LAGS},
        "delta_decay": delta_decay,
        "pacf2": pacf2,
        "implied_ar1_half_life_codas": half_life,
        "p_perm": p_perm,
        "ci95": ci95,
        "ci95_ratio_approx": ci95_ratio_approx,
        "lodo": lodo,
        "lodo_ratio_approx": lodo_ratio_approx,
        "ar1_criteria": ar1_conds,
        "drift_criteria": drift_conds,
        "regime": regime,
        "regime_ratio_approx": regime_ratio_approx,
        "approx_comparison": {
            "max_abs_headline_null_diff": max_headline_diff,
            "max_abs_lodo_fold_diff": max_lodo_fold_diff,
            "max_abs_lodo_range_diff": max_lodo_range_diff,
            "max_abs_ci95_bound_diff": max_ci95_diff,
            "regime_changed": (regime != regime_ratio_approx),
        },
    }


def overall_verdict(s19a_res: dict[str, Any], s782m_res: dict[str, Any]) -> str:
    if s19a_res["regime"] == "AR1_SHORT_MEMORY" and s782m_res["regime"] == "AR1_SHORT_MEMORY":
        return "AR1_SHORT_MEMORY"
    if s19a_res["regime"] == "PERSISTENT_DRIFT" and s782m_res["regime"] == "PERSISTENT_DRIFT":
        return "PERSISTENT_DRIFT"
    return "HETEROGENEOUS_OR_NULL"


def run_self_test() -> None:
    rng = random.Random(12345)

    # 1. Synthetic AR(1) with phi = 0.60 across 20 dates x 6 runs of length 15
    ar1_runs = []
    for d in range(20):
        for r in range(6):
            vals = []
            x = rng.gauss(0.0, 1.0)
            for _ in range(15):
                x = 0.60 * x + rng.gauss(0.0, math.sqrt(1.0 - 0.60 * 0.60))
                vals.append(x)
            ar1_runs.append({"cluster": f"D{d:02d}", "group": f"G{d}_{r}", "ctype": "T", "values": vals})
    res_ar1 = analyze_runs(ar1_runs, "self_ar1", fixed_min_len=6, b_perm=300, b_boot=400, b_boot_perm=50, seed=101)
    assert res_ar1["regime"] == "AR1_SHORT_MEMORY", f"AR1 failed: {res_ar1['regime']} {res_ar1['ar1_criteria']}"
    assert abs(res_ar1["pacf2"]) < 0.15, f"AR1 PACF2 too large: {res_ar1['pacf2']}"

    # 2. Synthetic i.i.d. null: Nickell bias must be removed so r_adj(1) ~ 0
    iid_runs = []
    for d in range(20):
        for r in range(6):
            vals = [rng.gauss(0.0, 1.0) for _ in range(10)]
            iid_runs.append({"cluster": f"D{d:02d}", "group": f"G{d}_{r}", "ctype": "T", "values": vals})
    res_iid = analyze_runs(iid_runs, "self_iid", fixed_min_len=6, b_perm=300, b_boot=400, b_boot_perm=50, seed=102)
    assert res_iid["regime"] == "HETEROGENEOUS_OR_NULL", f"IID failed: {res_iid['regime']}"
    assert abs(res_iid["r_adj"]["lag_1"]) < 0.08, f"IID Nickell bias not removed: {res_iid['r_adj']['lag_1']}"
    assert abs(res_iid["r_perm_mean"]["lag_1"] - res_iid["r_null_ratio_approx"]["lag_1"]) < 0.01

    # 3. Synthetic persistent flat within-run shift + noise (flat r_k across lags 1..5)
    drift_runs = []
    for d in range(20):
        for r in range(3):
            sign = rng.choice([-1.0, 1.0])
            vals = [(sign if t < 60 else -sign) + rng.gauss(0.0, 1.4) for t in range(120)]
            drift_runs.append({"cluster": f"D{d:02d}", "group": f"G{d}_{r}", "ctype": "T", "values": vals})
    res_drift = analyze_runs(drift_runs, "self_drift", fixed_min_len=6, b_perm=300, b_boot=400, b_boot_perm=50, seed=103)
    assert res_drift["regime"] == "PERSISTENT_DRIFT", f"Drift failed: {res_drift['regime']} {res_drift['drift_criteria']}"
    assert res_drift["pacf2"] > 0.15

    # 4. Single centered run [-1, -1, -1, -1, -1, 5] at lag 5 (reviewer counterexample):
    # Exact mean of permuted correlations is +1/3, while ratio of expected sums gives -1/5.
    skew_runs = [{"cluster": "D00", "group": "G0", "ctype": "T", "values": [-1.0, -1.0, -1.0, -1.0, -1.0, 5.0]}]
    res_skew = analyze_runs(skew_runs, "self_skew", fixed_min_len=6, b_perm=2000, b_boot=20, b_boot_perm=200, seed=104)
    assert abs(res_skew["r_null_ratio_approx"]["lag_5"] - (-0.2)) < 1e-12
    assert abs(res_skew["r_perm_mean"]["lag_5"] - (1.0 / 3.0)) < 0.04, (
        f"Expected perm mean ~ +1/3, got {res_skew['r_perm_mean']['lag_5']}"
    )

    print("SELF_TEST_PASS")


def main() -> int:
    parser = argparse.ArgumentParser(description="Score within-type tempo autocorrelation decay.")
    parser.add_argument("--self-test", action="store_true", help="Run synthetic unit tests and exit.")
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=None,
        help="Directory containing S19A, S782M, S01 external CSV inputs.",
    )
    parser.add_argument(
        "--coda-pairs",
        type=Path,
        default=Path(__file__).resolve().parents[2] / "tools" / "coda-pairs.csv",
        help="Path to tools/coda-pairs.csv.",
    )
    parser.add_argument(
        "--json-out",
        type=Path,
        default=Path(__file__).resolve().with_name("results.json"),
        help="Output JSON path.",
    )
    args = parser.parse_args()

    if args.self_test:
        run_self_test()
        return 0

    data_dir = args.data_dir
    if data_dir is None:
        env_d = os.environ.get("WHALES_DATA_DIR")
        if env_d:
            data_dir = Path(env_d)
        else:
            repo_root = Path(__file__).resolve().parents[2]
            for cand in [repo_root.parent / "whales2human-inputs", repo_root.parent.parent / "whales2human-inputs"]:
                if cand.is_dir():
                    data_dir = cand
                    break
    if data_dir is None or not data_dir.is_dir():
        raise SystemExit("ERROR: --data-dir is required (or set WHALES_DATA_DIR).")

    s19a_path = resolve_input(data_dir, [
        "S19A/dswp-2014-2016-retagged-maor-2025.csv",
        "dswp-2014-2016-retagged-maor-2025.csv",
        "S19A.csv",
    ])
    s782m_path = resolve_input(data_dir, [
        "S782M/data_MedSpermWhales_AnalysedCodas.csv",
        "data_MedSpermWhales_AnalysedCodas.csv",
        "S782M.csv",
        "med.csv",
    ])
    s01_path = resolve_input(data_dir, [
        "S01/sperm-whale-dialogues.csv",
        "sperm-whale-dialogues.csv",
        "S01.csv",
    ])

    actual_hashes = {
        "S19A": sha256_file(s19a_path),
        "S782M": sha256_file(s782m_path),
        "S01": sha256_file(s01_path),
        "coda_pairs": sha256_file(args.coda_pairs),
    }
    for k, expected in EXPECTED_SHA256.items():
        if actual_hashes[k] != expected:
            raise SystemExit(
                f"SHA-256 mismatch for {k}: got {actual_hashes[k]}, expected {expected}"
            )

    # Load all datasets & sensitivity subsets
    s19a_runs, s19a_counts = load_s19a_runs(s19a_path, args.coda_pairs)
    s782m_runs, s782m_counts = load_s782m_runs(s782m_path)
    s782m_bal_runs, s782m_bal_counts = load_s782m_runs(s782m_path, loc_filter="BAL")
    s782m_hel_runs, s782m_hel_counts = load_s782m_runs(s782m_path, loc_filter="HEL")
    s782m_cmax_runs, s782m_cmax_counts = load_s782m_runs(s782m_path, min_codamax=0.80)
    s782m_t3340_runs, s782m_t3340_counts = load_s782m_runs(s782m_path, use_t3340_dedup=True)
    s01_runs, s01_counts = load_s01_runs(s01_path, args.coda_pairs)

    results_specs = {
        "S19A_primary": analyze_runs(s19a_runs, "S19A_primary", fixed_min_len=6),
        "S19A_all_eligible": analyze_runs(s19a_runs, "S19A_all_eligible", fixed_min_len=None),
        "S782M_primary": analyze_runs(s782m_runs, "S782M_primary", fixed_min_len=6),
        "S782M_all_eligible": analyze_runs(s782m_runs, "S782M_all_eligible", fixed_min_len=None),
        "S782M_BAL": analyze_runs(s782m_bal_runs, "S782M_BAL", fixed_min_len=6),
        "S782M_HEL": analyze_runs(s782m_hel_runs, "S782M_HEL", fixed_min_len=6),
        "S782M_codamax80": analyze_runs(s782m_cmax_runs, "S782M_codamax80", fixed_min_len=6),
        "S782M_T3340_dedup": analyze_runs(s782m_t3340_runs, "S782M_T3340_dedup", fixed_min_len=6),
        "S01_overlap_check": analyze_runs(s01_runs, "S01_overlap_check", fixed_min_len=6),
    }

    verdict = overall_verdict(
        results_specs["S19A_primary"], results_specs["S782M_primary"]
    )

    ratio_approx_summary = {
        "max_abs_headline_null_diff": max(
            sp["approx_comparison"]["max_abs_headline_null_diff"] for sp in results_specs.values()
        ),
        "max_abs_lodo_fold_diff": max(
            sp["approx_comparison"]["max_abs_lodo_fold_diff"] for sp in results_specs.values()
        ),
        "max_abs_lodo_range_diff": max(
            sp["approx_comparison"]["max_abs_lodo_range_diff"] for sp in results_specs.values()
        ),
        "max_abs_ci95_bound_diff": max(
            sp["approx_comparison"]["max_abs_ci95_bound_diff"] for sp in results_specs.values()
        ),
        "any_regime_changed": any(
            sp["approx_comparison"]["regime_changed"] for sp in results_specs.values()
        ),
        "n_specs_regime_changed": sum(
            1 for sp in results_specs.values() if sp["approx_comparison"]["regime_changed"]
        ),
    }

    payload = {
        "experiment": "tempo-memory-decay",
        "seed": SEED,
        "b_perm": B_PERM,
        "b_boot": B_BOOT,
        "b_boot_perm": B_BOOT_PERM,
        "bout_gap_s": BOUT_GAP_S,
        "sha256": actual_hashes,
        "counts": {
            "S19A": s19a_counts,
            "S782M": s782m_counts,
            "S782M_BAL": s782m_bal_counts,
            "S782M_HEL": s782m_hel_counts,
            "S782M_codamax80": s782m_cmax_counts,
            "S782M_T3340_dedup": s782m_t3340_counts,
            "S01_overlap_check": s01_counts,
        },
        "verdict": verdict,
        "ratio_approx_summary": ratio_approx_summary,
        "specs": results_specs,
    }

    args.json_out.parent.mkdir(parents=True, exist_ok=True)
    args.json_out.write_text(json.dumps(payload, indent=2, sort_keys=False) + "\n", encoding="utf-8")
    print(f"VERDICT={verdict}")
    for key in ("S19A_primary", "S782M_primary", "S782M_BAL", "S782M_HEL", "S782M_codamax80", "S782M_T3340_dedup", "S01_overlap_check"):
        sp = results_specs[key]
        print(
            f"{key}: regime={sp['regime']} n_clusters={sp['n_clusters']} n_runs={sp['n_runs']} n_codas={sp['n_codas']} "
            f"r1={sp['r_adj']['lag_1']:+.4f} r2={sp['r_adj']['lag_2']:+.4f} r3={sp['r_adj']['lag_3']:+.4f} "
            f"r4={sp['r_adj']['lag_4']:+.4f} r5={sp['r_adj']['lag_5']:+.4f} "
            f"decay={sp['delta_decay']:+.4f} pacf2={sp['pacf2']:+.4f}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
