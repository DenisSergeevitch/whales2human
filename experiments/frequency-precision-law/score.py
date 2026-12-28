#!/usr/bin/env python3
"""Pre-registered scorer for T-3550: Usage frequency vs. within-type timing precision.

Stdlib-only implementation following experiments/frequency-precision-law/plan.md
(frozen at commit ab3f1f050). Evaluates 11 cohorts across 3 oceans:
  - S02: 7 Pacific clans (FP, PALI, PO, REG, RI, SH, SI)
  - S782M: 2 Mediterranean regions (BAL, HEL; clean codas)
  - S01: 2 Eastern Caribbean clans (EC1, EC2; mixed dates parsed, non-noise)

With --added it writes only the analyses added after scoring, from the same three
files and the per-type values in results.json. It never changes results.json.
"""

from __future__ import annotations

import argparse
import csv
import datetime
import hashlib
import itertools
import json
import math
import os
import pathlib
import random
import statistics
from collections import defaultdict
from typing import Any

EXPECTED_SHAS = {
    "S02": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
    "S782M": "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
    "S01": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
}

COHORT_SPECS = [
    ("S01:EC1", "S01", "Caribbean", "EC1"),
    ("S01:EC2", "S01", "Caribbean", "EC2"),
    ("S02:FP", "S02", "Pacific", "FP"),
    ("S02:PALI", "S02", "Pacific", "PALI"),
    ("S02:PO", "S02", "Pacific", "PO"),
    ("S02:REG", "S02", "Pacific", "REG"),
    ("S02:RI", "S02", "Pacific", "RI"),
    ("S02:SH", "S02", "Pacific", "SH"),
    ("S02:SI", "S02", "Pacific", "SI"),
    ("S782M:BAL", "S782M", "Mediterranean", "BAL"),
    ("S782M:HEL", "S782M", "Mediterranean", "HEL"),
]

S02_CLANS = {"FP", "PALI", "PO", "REG", "RI", "SH", "SI"}
S782M_LOCS = {"BAL", "HEL"}
S01_CLANS = {"EC1", "EC2"}
BAD_TYPE_TOKENS = {"", "NA", "#N/A", "UNK", "NOISE"}

MIN_CLICKS = 3
MIN_ICI_SEC = 0.015
DEDUP_TOL_SEC = 0.002
MIN_TYPE_N = 15
RAREFY_K = 10
RAREFY_DRAWS = 200
DATE_BAL_K = 5
DATE_BAL_DRAWS = 200
MIN_COHORT_TYPES = 5
N_PERMS = 999
BASE_SEED = 20261226


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def is_valid_type(raw: str) -> bool:
    s = raw.strip()
    u = s.upper()
    if u in BAD_TYPE_TOKENS:
        return False
    if u.endswith("-NOISE"):
        return False
    return True


def parse_iso_date(raw: str) -> str | None:
    s = raw.strip()
    if len(s) != 10 or s[4] != "-" or s[7] != "-":
        return None
    try:
        y, m, d = int(s[0:4]), int(s[5:7]), int(s[8:10])
        return datetime.date(y, m, d).isoformat()
    except ValueError:
        return None


def parse_s01_date(raw: str) -> str | None:
    s = raw.strip()
    sep = "/" if "/" in s else ("-" if "-" in s else None)
    if sep is None:
        return None
    parts = s.split(sep)
    if len(parts) != 3:
        return None
    try:
        d, m, y = int(parts[0]), int(parts[1]), int(parts[2])
        return datetime.date(y, m, d).isoformat()
    except ValueError:
        return None


def parse_icis(row: dict[str, str], nclicks: int) -> tuple[float, tuple[float, ...]] | None:
    m = nclicks - 1
    icis: list[float] = []
    for k in range(1, m + 1):
        val_s = row.get(f"ICI{k}", "").strip()
        if not val_s:
            return None
        try:
            v = float(val_s)
        except ValueError:
            return None
        if not math.isfinite(v) or v < MIN_ICI_SEC:
            return None
        icis.append(v)
    dur = sum(icis)
    if not math.isfinite(dur) or dur <= 0.0:
        return None
    return dur, tuple(icis)


def dedup_calls(
    raw_calls: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], int]:
    """Remove exact/near-duplicate calls within (date, cohort, nclicks) at <= 2 ms."""
    buckets: dict[tuple[str, str, int], list[tuple[float, ...]]] = defaultdict(list)
    kept: list[dict[str, Any]] = []
    n_dup = 0
    for c in raw_calls:
        key = (c["date"], c["cohort"], c["nclicks"])
        icis = c["icis"]
        is_dup = False
        for prev in buckets[key]:
            if max(abs(a - b) for a, b in zip(icis, prev)) <= DEDUP_TOL_SEC:
                is_dup = True
                break
        if is_dup:
            n_dup += 1
        else:
            buckets[key].append(icis)
            kept.append(c)
    return kept, n_dup


def load_s02(
    path: pathlib.Path, all_calls: list[dict[str, Any]] | None = None
) -> tuple[list[dict[str, Any]], dict[str, int]]:
    stats = defaultdict(int)
    raw_calls: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            stats["total_rows"] += 1
            date_iso = parse_iso_date(row.get("date", ""))
            if date_iso is None:
                stats["drop_bad_date"] += 1
                continue
            clan = row.get("clan_name", "").strip()
            if clan not in S02_CLANS:
                stats["drop_bad_cohort"] += 1
                continue
            ctype = row.get("coda_type", "").strip()
            if not is_valid_type(ctype):
                stats["drop_bad_type"] += 1
                continue
            try:
                nclicks = int(row.get("nclicks", "").strip())
            except ValueError:
                stats["drop_bad_nclicks"] += 1
                continue
            if nclicks < MIN_CLICKS:
                stats["drop_lt3_clicks"] += 1
                continue
            parsed = parse_icis(row, nclicks)
            if parsed is None:
                stats["drop_bad_ici"] += 1
                continue
            dur, icis = parsed
            raw_calls.append(
                {
                    "cohort": f"S02:{clan}",
                    "date": date_iso,
                    "coda_type": ctype,
                    "nclicks": nclicks,
                    "dur": dur,
                    "ln_dur": math.log(dur),
                    "icis": icis,
                    "rel_icis": tuple(x / dur for x in icis),
                }
            )
    if all_calls is not None:
        all_calls.extend(raw_calls)
    kept, n_dup = dedup_calls(raw_calls)
    stats["drop_near_dup"] = n_dup
    stats["kept_rows"] = len(kept)
    return kept, dict(stats)


def load_s782m(path: pathlib.Path) -> tuple[list[dict[str, Any]], dict[str, int]]:
    stats = defaultdict(int)
    raw_calls: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            stats["total_rows"] += 1
            try:
                y = int(row.get("year", "").strip())
                m = int(row.get("month", "").strip())
                d = int(row.get("day", "").strip())
                date_iso = datetime.date(y, m, d).isoformat()
            except ValueError:
                stats["drop_bad_date"] += 1
                continue
            loc = row.get("loc", "").strip()
            if loc not in S782M_LOCS:
                stats["drop_bad_cohort"] += 1
                continue
            if row.get("codacontam", "").strip().lower() != "clean":
                stats["drop_contam"] += 1
                continue
            ctype = row.get("codatype", "").strip()
            if not is_valid_type(ctype):
                stats["drop_bad_type"] += 1
                continue
            try:
                nclicks = int(row.get("nclicks", "").strip())
            except ValueError:
                stats["drop_bad_nclicks"] += 1
                continue
            if nclicks < MIN_CLICKS:
                stats["drop_lt3_clicks"] += 1
                continue
            parsed = parse_icis(row, nclicks)
            if parsed is None:
                stats["drop_bad_ici"] += 1
                continue
            dur, icis = parsed
            raw_calls.append(
                {
                    "cohort": f"S782M:{loc}",
                    "date": date_iso,
                    "coda_type": ctype,
                    "nclicks": nclicks,
                    "dur": dur,
                    "ln_dur": math.log(dur),
                    "icis": icis,
                    "rel_icis": tuple(x / dur for x in icis),
                }
            )
    kept, n_dup = dedup_calls(raw_calls)
    stats["drop_near_dup"] = n_dup
    stats["kept_rows"] = len(kept)
    return kept, dict(stats)


def load_s01(path: pathlib.Path) -> tuple[list[dict[str, Any]], dict[str, int]]:
    stats = defaultdict(int)
    raw_calls: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            stats["total_rows"] += 1
            date_iso = parse_s01_date(row.get("Date", ""))
            if date_iso is None:
                stats["drop_bad_date"] += 1
                continue
            clan = row.get("Clan", "").strip()
            if clan not in S01_CLANS:
                stats["drop_bad_cohort"] += 1
                continue
            ctype = row.get("CodaType", "").strip()
            if not is_valid_type(ctype):
                stats["drop_bad_type"] += 1
                continue
            try:
                nclicks = int(row.get("nClicks", "").strip())
            except ValueError:
                stats["drop_bad_nclicks"] += 1
                continue
            if nclicks < MIN_CLICKS:
                stats["drop_lt3_clicks"] += 1
                continue
            parsed = parse_icis(row, nclicks)
            if parsed is None:
                stats["drop_bad_ici"] += 1
                continue
            dur, icis = parsed
            raw_calls.append(
                {
                    "cohort": f"S01:{clan}",
                    "date": date_iso,
                    "coda_type": ctype,
                    "nclicks": nclicks,
                    "dur": dur,
                    "ln_dur": math.log(dur),
                    "icis": icis,
                    "rel_icis": tuple(x / dur for x in icis),
                }
            )
    kept, n_dup = dedup_calls(raw_calls)
    stats["drop_near_dup"] = n_dup
    stats["kept_rows"] = len(kept)
    return kept, dict(stats)


def mad_scaled(vals: list[float]) -> float:
    med = statistics.median(vals)
    abs_devs = [abs(v - med) for v in vals]
    return 1.4826 * statistics.median(abs_devs)


def mean_pairwise_l2(vecs: list[tuple[float, ...]]) -> float:
    k = len(vecs)
    total = 0.0
    pairs = k * (k - 1) // 2
    for i in range(k):
        vi = vecs[i]
        for j in range(i + 1, k):
            vj = vecs[j]
            s = 0.0
            for a, b in zip(vi, vj):
                d = a - b
                s += d * d
            total += math.sqrt(s)
    return total / pairs


def solve_linear_system(a: list[list[float]], b: list[float]) -> list[float] | None:
    """Gaussian elimination with partial pivoting."""
    n = len(b)
    mat = [row[:] + [b[i]] for i, row in enumerate(a)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(mat[r][col]))
        if abs(mat[piv][col]) < 1e-12:
            return None
        mat[col], mat[piv] = mat[piv], mat[col]
        div = mat[col][col]
        for j in range(col, n + 1):
            mat[col][j] /= div
        for r in range(n):
            if r != col:
                fac = mat[r][col]
                for j in range(col, n + 1):
                    mat[r][j] -= fac * mat[col][j]
    return [mat[i][n] for i in range(n)]


def ols_residuals(y: list[float], design: list[list[float]]) -> list[float]:
    p = len(design[0])
    n = len(y)
    xtx = [[0.0] * p for _ in range(p)]
    xty = [0.0] * p
    for i in range(n):
        row = design[i]
        yi = y[i]
        for j in range(p):
            xty[j] += row[j] * yi
            rj = row[j]
            for k in range(p):
                xtx[j][k] += rj * row[k]
    beta = solve_linear_system(xtx, xty)
    if beta is None:
        # Fallback if covariates are collinear (e.g., constant nclicks)
        mean_y = sum(y) / n
        return [yi - mean_y for yi in y]
    return [y[i] - sum(design[i][j] * beta[j] for j in range(p)) for i in range(n)]


def build_design_matrix(nclicks_list: list[float], dur_list: list[float]) -> tuple[list[list[float]], list[str]]:
    cols = [[1.0] * len(nclicks_list)]
    names = ["intercept"]
    if len(set(nclicks_list)) > 1:
        cols.append(nclicks_list)
        names.append("nclicks")
    if len(set(dur_list)) > 1:
        cols.append(dur_list)
        names.append("mean_ln_dur")
    design = [[cols[j][i] for j in range(len(cols))] for i in range(len(nclicks_list))]
    return design, names


def pearson_r(x: list[float], y: list[float]) -> float:
    n = len(x)
    mx = sum(x) / n
    my = sum(y) / n
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    if sxx <= 1e-18 or syy <= 1e-18:
        return 0.0
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    return max(-1.0, min(1.0, sxy / math.sqrt(sxx * syy)))


def average_ranks(vals: list[float]) -> list[float]:
    indexed = sorted(enumerate(vals), key=lambda t: t[1])
    ranks = [0.0] * len(vals)
    i = 0
    while i < len(indexed):
        j = i
        while j + 1 < len(indexed) and indexed[j + 1][1] == indexed[i][1]:
            j += 1
        avg_r = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            ranks[indexed[k][0]] = avg_r
        i = j + 1
    return ranks


def spearman_rho(x: list[float], y: list[float]) -> float:
    return pearson_r(average_ranks(x), average_ranks(y))


def partial_r(x: list[float], y: list[float], design: list[list[float]]) -> float:
    rx = ols_residuals(x, design)
    ry = ols_residuals(y, design)
    return pearson_r(rx, ry)


def exact_binomial_two_sided(n_pos: int, n_neg: int) -> float:
    n = n_pos + n_neg
    if n == 0:
        return 1.0
    k = min(n_pos, n_neg)
    tail = sum(math.comb(n, i) for i in range(k + 1)) * (0.5 ** n)
    return min(1.0, 2.0 * tail)


def type_metrics(
    type_rows: list[dict[str, Any]], perm_seed: int
) -> tuple[dict[str, Any], dict[str, list[float]]]:
    """Correlations of one cohort and their 999 random shuffles."""
    metrics: dict[str, Any] = {}
    perm_draws: dict[str, list[float]] = {}
    design, cov_names = build_design_matrix(
        [float(r["nclicks"]) for r in type_rows],
        [r["mean_ln_dur"] for r in type_rows],
    )
    for pred in ("ln_count", "date_prevalence"):
        x = [r[pred] for r in type_rows]
        for outcome in ("tempo_mad", "rhythm_l2"):
            y = [r[outcome] for r in type_rows]
            r_part = partial_r(x, y, design)
            r_raw = pearson_r(x, y)
            rho_raw = spearman_rho(x, y)
            # Pre-compute y residuals once: they are the same for all random shuffles
            ry = ols_residuals(y, design)
            rng_perm = random.Random(perm_seed)
            ge_count = 0
            draws: list[float] = []
            for _ in range(N_PERMS):
                xp = x[:]
                rng_perm.shuffle(xp)
                rxp = ols_residuals(xp, design)
                rp = pearson_r(rxp, ry)
                draws.append(rp)
                if abs(rp) >= abs(r_part) - 1e-15:
                    ge_count += 1
            p_perm = (1 + ge_count) / (N_PERMS + 1)
            key = f"{pred}_vs_{outcome}"
            metrics[key] = {
                "r_partial": r_part,
                "p_perm": p_perm,
                "r_pearson": r_raw,
                "rho_spearman": rho_raw,
                "covariates": cov_names,
            }
            perm_draws[key] = draws
    return metrics, perm_draws


def analyze_cohort(
    cohort_id: str,
    cohort_idx: int,
    calls: list[dict[str, Any]],
    db_perm_seed: int | None = None,
) -> dict[str, Any]:
    cohort_dates = sorted({c["date"] for c in calls})
    n_cohort_dates = len(cohort_dates)
    by_type: dict[tuple[str, int], list[dict[str, Any]]] = defaultdict(list)
    for c in calls:
        by_type[(c["coda_type"], c["nclicks"])].append(c)

    eligible_keys = sorted(k for k, v in by_type.items() if len(v) >= MIN_TYPE_N)
    rng_rare = random.Random(BASE_SEED)
    type_rows: list[dict[str, Any]] = []
    for ctype, nclicks in eligible_keys:
        tcalls = by_type[(ctype, nclicks)]
        n = len(tcalls)
        ln_durs = [c["ln_dur"] for c in tcalls]
        rel_vecs = [c["rel_icis"] for c in tcalls]
        t_dates = sorted({c["date"] for c in tcalls})

        sum_mad = 0.0
        sum_l2 = 0.0
        idx_pool = list(range(n))
        for _ in range(RAREFY_DRAWS):
            samp = rng_rare.sample(idx_pool, RAREFY_K)
            sum_mad += mad_scaled([ln_durs[i] for i in samp])
            sum_l2 += mean_pairwise_l2([rel_vecs[i] for i in samp])

        type_rows.append(
            {
                "coda_type": ctype,
                "nclicks": nclicks,
                "n_calls": n,
                "ln_count": math.log(n),
                "n_dates": len(t_dates),
                "date_prevalence": len(t_dates) / n_cohort_dates if n_cohort_dates else 0.0,
                "mean_ln_dur": sum(ln_durs) / n,
                "tempo_mad": sum_mad / RAREFY_DRAWS,
                "rhythm_l2": sum_l2 / RAREFY_DRAWS,
            }
        )

    # Date-balanced rarefaction sensitivity (types with >= 5 distinct dates)
    rng_db = random.Random(BASE_SEED)
    db_rows: list[dict[str, Any]] = []
    for ctype, nclicks in eligible_keys:
        tcalls = by_type[(ctype, nclicks)]
        by_date: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for c in tcalls:
            by_date[c["date"]].append(c)
        sorted_dates = sorted(by_date.keys())
        if len(sorted_dates) < DATE_BAL_K:
            continue
        sum_mad = 0.0
        sum_l2 = 0.0
        for _ in range(DATE_BAL_DRAWS):
            chosen_dates = rng_db.sample(sorted_dates, DATE_BAL_K)
            chosen_calls = [rng_db.choice(by_date[d]) for d in chosen_dates]
            sum_mad += mad_scaled([c["ln_dur"] for c in chosen_calls])
            sum_l2 += mean_pairwise_l2([c["rel_icis"] for c in chosen_calls])
        ln_durs = [c["ln_dur"] for c in tcalls]
        db_rows.append(
            {
                "nclicks": nclicks,
                "ln_count": math.log(len(tcalls)),
                "mean_ln_dur": sum(ln_durs) / len(tcalls),
                "tempo_mad": sum_mad / DATE_BAL_DRAWS,
                "rhythm_l2": sum_l2 / DATE_BAL_DRAWS,
            }
        )

    eligible_for_partial = len(type_rows) >= MIN_COHORT_TYPES
    metrics: dict[str, Any] = {}
    perm_draws: dict[str, list[float]] = {}
    if eligible_for_partial:
        metrics, perm_draws = type_metrics(type_rows, BASE_SEED + cohort_idx)

    db_metrics: dict[str, Any] = {}
    db_perm_draws: dict[str, list[float]] = {}
    if len(db_rows) >= MIN_COHORT_TYPES:
        design_db, cov_names_db = build_design_matrix(
            [float(r["nclicks"]) for r in db_rows],
            [r["mean_ln_dur"] for r in db_rows],
        )
        x_db = [r["ln_count"] for r in db_rows]
        for outcome in ("tempo_mad", "rhythm_l2"):
            y_db = [r[outcome] for r in db_rows]
            r_part = partial_r(x_db, y_db, design_db)
            ry_db = ols_residuals(y_db, design_db)
            rng_perm = random.Random(BASE_SEED + 100 + cohort_idx if db_perm_seed is None else db_perm_seed)
            ge_count = 0
            draws = []
            for _ in range(N_PERMS):
                xp = x_db[:]
                rng_perm.shuffle(xp)
                rxp = ols_residuals(xp, design_db)
                rp = pearson_r(rxp, ry_db)
                draws.append(rp)
                if abs(rp) >= abs(r_part) - 1e-15:
                    ge_count += 1
            p_perm = (1 + ge_count) / (N_PERMS + 1)
            key = f"ln_count_vs_{outcome}"
            db_metrics[key] = {
                "r_partial": r_part,
                "p_perm": p_perm,
                "r_pearson": pearson_r(x_db, y_db),
                "rho_spearman": spearman_rho(x_db, y_db),
                "covariates": cov_names_db,
            }
            db_perm_draws[key] = draws

    return {
        "cohort_id": cohort_id,
        "n_calls_kept": len(calls),
        "n_dates_kept": n_cohort_dates,
        "n_types_total": len(by_type),
        "n_types_eligible": len(type_rows),
        "n_types_date_balanced": len(db_rows),
        "eligible_for_partial": eligible_for_partial,
        "metrics": metrics,
        "date_balanced_metrics": db_metrics,
        "types": type_rows,
        "_perm_draws": perm_draws,
        "_db_perm_draws": db_perm_draws,
    }


def synthesize_cross_cohort(
    cohort_results: list[dict[str, Any]],
    cohort_ocean: dict[str, str],
    metric_key: str,
    field: str = "metrics",
    perm_field: str = "_perm_draws",
) -> dict[str, Any]:
    elig = [c for c in cohort_results if metric_key in c[field]]
    vals = [c[field][metric_key]["r_partial"] for c in elig]
    n_c = len(vals)
    if n_c == 0:
        return {"n_cohorts": 0}
    mean_r = sum(vals) / n_c
    med_r = statistics.median(vals)
    n_pos = sum(1 for v in vals if v > 0)
    n_neg = sum(1 for v in vals if v < 0)
    p_sign = exact_binomial_two_sided(n_pos, n_neg)

    ge_meta = 0
    for b in range(N_PERMS):
        mean_b = sum(c[perm_field][metric_key][b] for c in elig) / n_c
        if abs(mean_b) >= abs(mean_r) - 1e-15:
            ge_meta += 1
    p_meta = (1 + ge_meta) / (N_PERMS + 1)

    by_ocean: dict[str, list[float]] = defaultdict(list)
    for c in elig:
        by_ocean[cohort_ocean[c["cohort_id"]]].append(c[field][metric_key]["r_partial"])
    ocean_means = {oc: sum(vs) / len(vs) for oc, vs in sorted(by_ocean.items())}
    ocean_counts = {oc: len(vs) for oc, vs in sorted(by_ocean.items())}

    n_sig_pos = sum(
        1
        for c in elig
        if c[field][metric_key]["r_partial"] > 0 and c[field][metric_key]["p_perm"] < 0.05
    )
    n_sig_neg = sum(
        1
        for c in elig
        if c[field][metric_key]["r_partial"] < 0 and c[field][metric_key]["p_perm"] < 0.05
    )

    return {
        "n_cohorts": n_c,
        "mean_r_partial": mean_r,
        "median_r_partial": med_r,
        "n_positive": n_pos,
        "n_negative": n_neg,
        "n_sig_pos_p05": n_sig_pos,
        "n_sig_neg_p05": n_sig_neg,
        "p_sign_two_sided": p_sign,
        "p_meta_perm_two_sided": p_meta,
        "ocean_means": ocean_means,
        "ocean_counts": ocean_counts,
    }


def evaluate_verdict(
    primary: dict[str, Any],
    secondary: dict[str, Any],
) -> str:
    oceans = primary.get("ocean_means", {})
    if len(oceans) < 3:
        return "NULL_OR_MIXED"
    if (
        primary["mean_r_partial"] < -0.15
        and primary["p_meta_perm_two_sided"] < 0.05
        and primary["p_sign_two_sided"] < 0.05
        and primary["n_negative"] > primary["n_positive"]
        and all(v < 0 for v in oceans.values())
        and secondary["mean_r_partial"] < 0
        and secondary["p_meta_perm_two_sided"] < 0.05
    ):
        return "MOTOR_PRACTICE"
    if (
        primary["mean_r_partial"] > 0.15
        and primary["p_meta_perm_two_sided"] < 0.05
        and primary["p_sign_two_sided"] < 0.05
        and primary["n_positive"] > primary["n_negative"]
        and all(v > 0 for v in oceans.values())
        and secondary["mean_r_partial"] > 0
        and secondary["p_meta_perm_two_sided"] < 0.05
    ):
        return "PHONETIC_REDUCTION"
    return "NULL_OR_MIXED"


MAIN_KEYS = (
    "ln_count_vs_tempo_mad",
    "ln_count_vs_rhythm_l2",
    "date_prevalence_vs_tempo_mad",
    "date_prevalence_vs_rhythm_l2",
)
T_975_DF10 = 2.2281388519649385  # t quantile for a 95% interval over 11 cohorts
# S02 recordings of these months are timed in steps of about 12.5 ms.
COARSE_FIRST, COARSE_LAST = "1992-06-01", "1993-04-30"


def in_coarse_window(date_iso: str) -> bool:
    return COARSE_FIRST <= date_iso <= COARSE_LAST


def synthesize_main(cohorts: list[dict[str, Any]]) -> dict[str, Any]:
    cohort_ocean = {cid: oc for cid, _, oc, _ in COHORT_SPECS}
    out: dict[str, Any] = {k: synthesize_cross_cohort(cohorts, cohort_ocean, k) for k in MAIN_KEYS}
    for outcome in ("tempo_mad", "rhythm_l2"):
        out[f"verdict_{outcome}"] = evaluate_verdict(
            out[f"ln_count_vs_{outcome}"], out[f"date_prevalence_vs_{outcome}"]
        )
    return out


def added_after_scoring(
    res: dict[str, Any],
    calls_by_cohort: dict[str, list[dict[str, Any]]],
    raw: list[dict[str, Any]],
    kept: list[dict[str, Any]],
) -> dict[str, Any]:
    """Analyses that are not in plan.md. raw and kept are the S02 calls before and after the 2 ms rule."""

    def from_types(types: list[dict[str, Any]], cid: str, seed: int) -> dict[str, Any]:
        metrics, draws = type_metrics(types, seed)
        return {"cohort_id": cid, "metrics": metrics, "_perm_draws": draws}

    stored = {c["cohort_id"]: c["types"] for c in res["cohorts"]}
    order = [cid for cid, _, _, _ in COHORT_SPECS]
    published = [from_types(stored[cid], cid, BASE_SEED + i) for i, cid in enumerate(order)]
    again = synthesize_main(published)
    for key in MAIN_KEYS:
        got, exp = again[key], res["cross_cohort"][key]
        if any(abs(got[k] - exp[k]) > 1e-9 for k in ("mean_r_partial", "p_meta_perm_two_sided")):
            raise SystemExit(f"per-type values do not give back the published {key}")

    plan_seed = synthesize_main([from_types(stored[cid], cid, BASE_SEED) for cid in order])
    cohort_ocean = {cid: oc for cid, _, oc, _ in COHORT_SPECS}
    db_cohorts = [analyze_cohort(cid, i, calls_by_cohort[cid], BASE_SEED) for i, cid in enumerate(order)]
    plan_seed_db = {
        key: synthesize_cross_cohort(db_cohorts, cohort_ocean, key, "date_balanced_metrics", "_db_perm_draws")
        for key in MAIN_KEYS[:2]
    }
    t_interval = {}
    for key in MAIN_KEYS[:2]:
        rs = [c["metrics"][key]["r_partial"] for c in published]
        half = T_975_DF10 * statistics.stdev(rs) / math.sqrt(len(rs))
        t_interval[key] = [statistics.fmean(rs) - half, statistics.fmean(rs) + half]
    leave_one_out = {
        cid: synthesize_main([c for c in published if c["cohort_id"] != cid]) for cid in order
    }

    # S02 without the coarsely timed months. Cohorts without calls in them stay as published.
    fine: list[dict[str, Any]] = []
    changed = {c["cohort"] for c in kept if in_coarse_window(c["date"])}
    n_types = {}
    for i, cid in enumerate(order):
        if cid in changed:
            calls = [c for c in kept if c["cohort"] == cid and not in_coarse_window(c["date"])]
            res_c = analyze_cohort(cid, i, calls)
            fine.append(res_c)
            n_types[cid] = {"calls": len(calls), "types": res_c["n_types_eligible"]}
        else:
            fine.append(published[i])
    without_coarse = synthesize_main(fine)
    without_coarse["changed_cohorts"] = n_types
    without_coarse["r_partial"] = {c["cohort_id"]: {k: c["metrics"][k]["r_partial"] for k in MAIN_KEYS} for c in fine}

    gaps = [x * 1000 for c in raw if in_coarse_window(c["date"]) for x in c["icis"]]
    other = [x * 1000 for c in raw if not in_coarse_window(c["date"]) for x in c["icis"]]

    def on_step(ms: float) -> bool:
        # A multiple of 12.5 ms, written as it is or rounded up to 5 ms (137.5 as 140).
        return min(abs(ms - 12.5 * round(ms / 12.5)), abs(ms - 2.5 - 12.5 * round((ms - 2.5) / 12.5))) < 0.05

    by_date: dict[str, list[tuple[float, ...]]] = defaultdict(list)
    for c in raw:
        if in_coarse_window(c["date"]):
            by_date[c["date"]].append(c["icis"])
    share = {d: statistics.fmean(on_step(x * 1000) for icis in v for x in icis) for d, v in by_date.items()}
    n_raw = sum(in_coarse_window(c["date"]) for c in raw)
    n_kept = sum(in_coarse_window(c["date"]) for c in kept)
    coarse = {
        "first_date": COARSE_FIRST,
        "last_date": COARSE_LAST,
        "n_dates": len({c["date"] for c in kept if in_coarse_window(c["date"])}),
        "n_kept": n_kept,
        "n_near_equal_dropped": n_raw - n_kept,
        "n_near_equal_dropped_all_s02": len(raw) - len(kept),
        "share_gaps_on_steps": sum(map(on_step, gaps)) / len(gaps),
        "share_gaps_on_steps_other_dates": sum(map(on_step, other)) / len(other),
        "finely_timed_dates": {
            d: {"calls": len(by_date[d]), "share_gaps_on_steps": share[d]} for d in sorted(share) if share[d] < 0.1
        },
        "lowest_share_on_the_rest": min(v for v in share.values() if v >= 0.1),
    }

    # How far the seven Pacific clans share their types and the spread of these types
    pac = {
        cid: {(t["coda_type"], t["nclicks"]): t["rhythm_l2"] for t in types}
        for cid, types in stored.items()
        if cid.startswith("S02:")
    }
    rs = []
    for a, b in itertools.combinations(pac, 2):
        both = sorted(pac[a].keys() & pac[b].keys())
        if len(both) >= 3:
            rs.append(pearson_r([pac[a][k] for k in both], [pac[b][k] for k in both]))
    shared = {
        "units": sum(map(len, pac.values())),
        "distinct_types": len(set().union(*pac.values())),
        "clan_pairs": len(rs),
        "mean_r_rhythm_spread": sum(rs) / len(rs),
    }
    return {
        "note": "Added after scoring. Not in plan.md. results.json is unchanged.",
        "plan_seed": plan_seed,
        "plan_seed_date_balanced": plan_seed_db,
        "t_interval_95": t_interval,
        "leave_one_cohort_out": leave_one_out,
        "coarse_timing": coarse,
        "without_coarse_timing": without_coarse,
        "shared_pacific_types": shared,
    }


def main() -> None:
    inputs_root = pathlib.Path(os.environ.get("INPUTS_DIR", str(pathlib.Path.home() / "whales2human-inputs")))
    parser = argparse.ArgumentParser(description="Score T-3550 (frequency-precision law) across 3 oceans.")
    parser.add_argument(
        "--s02",
        type=pathlib.Path,
        default=inputs_root / "S02/pacific_coda_data.csv",
        help="Path to S02 pacific_coda_data.csv",
    )
    parser.add_argument(
        "--s782m",
        type=pathlib.Path,
        default=inputs_root / "S782M/data_MedSpermWhales_AnalysedCodas.csv",
        help="Path to S782M data_MedSpermWhales_AnalysedCodas.csv",
    )
    parser.add_argument(
        "--s01",
        type=pathlib.Path,
        default=inputs_root / "S01/DominicaCodas.csv",
        help="Path to S01 DominicaCodas.csv",
    )
    parser.add_argument(
        "--out",
        type=pathlib.Path,
        default=pathlib.Path("experiments/frequency-precision-law/results.json"),
        help="Output JSON path",
    )
    parser.add_argument(
        "--added",
        type=pathlib.Path,
        help="Read results.json from here and write only the analyses added after scoring to --out",
    )
    args = parser.parse_args()

    if args.added:
        if args.out.resolve() == args.added.resolve() or args.out.name == "results.json":
            raise SystemExit("--added must not overwrite results.json: give another --out")

    paths = {"S02": args.s02, "S782M": args.s782m, "S01": args.s01}
    shas = {}
    for sid, p in paths.items():
        digest = sha256_file(p)
        if digest != EXPECTED_SHAS[sid]:
            raise SystemExit(f"SHA-256 mismatch for {sid}: got {digest}, expected {EXPECTED_SHAS[sid]}")
        shas[sid] = digest

    s02_raw: list[dict[str, Any]] = []
    s02_calls, s02_stats = load_s02(args.s02, s02_raw)
    s782m_calls, s782m_stats = load_s782m(args.s782m)
    s01_calls, s01_stats = load_s01(args.s01)

    calls_by_cohort: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for c in s01_calls + s02_calls + s782m_calls:
        calls_by_cohort[c["cohort"]].append(c)

    if args.added:
        res = json.loads(args.added.read_text(encoding="utf-8"))
        added = added_after_scoring(res, calls_by_cohort, s02_raw, s02_calls)
        args.out.write_text(json.dumps(added, indent=1) + "\n", encoding="utf-8")
        print(f"Wrote {args.out}")
        return

    cohort_ocean = {cid: oc for cid, _, oc, _ in COHORT_SPECS}

    cohort_results = []
    for idx, (cid, sid, ocean, label) in enumerate(COHORT_SPECS):
        res = analyze_cohort(cid, idx, calls_by_cohort[cid])
        res["source_id"] = sid
        res["ocean"] = ocean
        res["label"] = label
        cohort_results.append(res)

    synthesis = {}
    for key in (
        "ln_count_vs_tempo_mad",
        "ln_count_vs_rhythm_l2",
        "date_prevalence_vs_tempo_mad",
        "date_prevalence_vs_rhythm_l2",
    ):
        synthesis[key] = synthesize_cross_cohort(cohort_results, cohort_ocean, key)

    date_balanced_synthesis = {}
    for key in ("ln_count_vs_tempo_mad", "ln_count_vs_rhythm_l2"):
        date_balanced_synthesis[key] = synthesize_cross_cohort(
            cohort_results,
            cohort_ocean,
            key,
            field="date_balanced_metrics",
            perm_field="_db_perm_draws",
        )

    verdict_tempo = evaluate_verdict(
        synthesis["ln_count_vs_tempo_mad"],
        synthesis["date_prevalence_vs_tempo_mad"],
    )
    verdict_rhythm = evaluate_verdict(
        synthesis["ln_count_vs_rhythm_l2"],
        synthesis["date_prevalence_vs_rhythm_l2"],
    )

    if verdict_tempo == verdict_rhythm and verdict_tempo != "NULL_OR_MIXED":
        overall_verdict = verdict_tempo
    elif verdict_tempo != "NULL_OR_MIXED" or verdict_rhythm != "NULL_OR_MIXED":
        overall_verdict = f"SPLIT_TEMPO_{verdict_tempo}_RHYTHM_{verdict_rhythm}"
    else:
        overall_verdict = "NULL_OR_MIXED"

    # Strip internal permutation draw arrays before writing JSON
    clean_cohorts = []
    for c in cohort_results:
        c_copy = {k: v for k, v in c.items() if not k.startswith("_")}
        clean_cohorts.append(c_copy)

    payload = {
        "experiment": "frequency-precision-law",
        "plan_commit": "ab3f1f050",
        "parameters": {
            "min_clicks": MIN_CLICKS,
            "min_ici_sec": MIN_ICI_SEC,
            "dedup_tol_sec": DEDUP_TOL_SEC,
            "min_type_n": MIN_TYPE_N,
            "rarefy_k": RAREFY_K,
            "rarefy_draws": RAREFY_DRAWS,
            "date_bal_k": DATE_BAL_K,
            "date_bal_draws": DATE_BAL_DRAWS,
            "min_cohort_types": MIN_COHORT_TYPES,
            "n_perms": N_PERMS,
            "base_seed": BASE_SEED,
        },
        "inputs": {
            "S02": {"filename": "pacific_coda_data.csv", "sha256": shas["S02"], "hygiene": s02_stats},
            "S782M": {"filename": "data_MedSpermWhales_AnalysedCodas.csv", "sha256": shas["S782M"], "hygiene": s782m_stats},
            "S01": {"filename": "DominicaCodas.csv", "sha256": shas["S01"], "hygiene": s01_stats},
        },
        "verdicts": {
            "tempo_mad": verdict_tempo,
            "rhythm_l2": verdict_rhythm,
            "overall": overall_verdict,
        },
        "cross_cohort": synthesis,
        "date_balanced_cross_cohort": date_balanced_synthesis,
        "cohorts": clean_cohorts,
    }

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    print(f"Wrote {args.out}")
    print(f"Verdicts: tempo={verdict_tempo}, rhythm={verdict_rhythm}, overall={overall_verdict}")
    for key, s in synthesis.items():
        print(
            f"  {key}: n={s['n_cohorts']}, mean_r={s['mean_r_partial']:+.4f}, "
            f"med_r={s['median_r_partial']:+.4f}, pos/neg={s['n_positive']}/{s['n_negative']}, "
            f"p_sign={s['p_sign_two_sided']:.4g}, p_meta={s['p_meta_perm_two_sided']:.4g}, "
            f"oceans={ {k: round(v, 4) for k, v in s['ocean_means'].items()} }"
        )
    print("Date-balanced sensitivity:")
    for key, s in date_balanced_synthesis.items():
        print(
            f"  {key}: n={s['n_cohorts']}, mean_r={s['mean_r_partial']:+.4f}, "
            f"med_r={s['median_r_partial']:+.4f}, pos/neg={s['n_positive']}/{s['n_negative']}, "
            f"p_sign={s['p_sign_two_sided']:.4g}, p_meta={s['p_meta_perm_two_sided']:.4g}"
        )


if __name__ == "__main__":
    main()
