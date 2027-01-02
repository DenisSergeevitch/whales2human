#!/usr/bin/env python3
"""Scoring script for T-3546: within-coda per-click IPI drift and
speed-stability / focal / overlap precision in S19A.

run_added() holds every analysis that is not in the plan (added after scoring).

Standard library only (Python 3.11+).
Frozen plan: experiments/within-coda-ipi-drift/plan.md (commit 294d743c9).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import random
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import coda_pairs  # the list of codas recorded by two tags, T-3074

EXPECTED_SHA256 = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
HEBREW_MONTHS = {
    "מרץ": "03",
    "מאי": "05",
}

IPI_MIN_MS = 0.5
IPI_MAX_MS = 15.0
ICI_MIN_S = 0.005
ICI_MAX_S = 5.0
MIN_VALID_IPI = 3
MIN_VALID_ICI = 2
DUP_ICI_TOL_S = 0.005
DUP_DUR_TOL_S = 0.020
MIN_CELL_N = 5
MIN_STRATUM_PER_ARM = 2

N_PERM = 999
N_BOOT = 1999

SEED_T1_PERM = 20261226
SEED_T1_BOOT_DATE = 20261227
SEED_T1_BOOT_WHALE = 20261228
SEED_T2A_PERM = 20261229
SEED_T2A_BOOT_DATE = 20261230
SEED_T2B_PERM = 20261231
SEED_T2B_BOOT_DATE = 20261232
SEED_T2C_PERM = 20261233
SEED_T2C_BOOT_DATE = 20261234

# Added after scoring, not in the plan
SEED_SIGN_PERM = 20261235
TIE = 1e-5  # ms. The table is rounded at the 6th or 7th decimal, so smaller differences count as 0
FAR_CLICK_MS = 0.05  # from the median of its coda


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_iso_date(raw: str) -> str:
    s = raw.strip()
    parts = s.split("-")
    if len(parts) != 3:
        raise ValueError(f"Unexpected date format: {raw!r}")
    dd, mm, yyyy = parts
    if mm in HEBREW_MONTHS:
        mm = HEBREW_MONTHS[mm]
    if not (dd.isdigit() and mm.isdigit() and yyyy.isdigit()):
        raise ValueError(f"Unrecognized date token: {raw!r}")
    return f"{int(yyyy):04d}-{int(mm):02d}-{int(dd):02d}"


def parse_float(raw: str | None) -> float | None:
    if raw is None:
        return None
    s = raw.strip()
    if not s:
        return None
    try:
        v = float(s)
    except ValueError:
        return None
    if not math.isfinite(v):
        return None
    return v


def parse_focal(raw: str | None) -> int | None:
    v = parse_float(raw)
    if v is None:
        return None
    if v == 1.0:
        return 1
    if v == 0.0:
        return 0
    return None


def mean(xs: list[float]) -> float:
    return sum(xs) / len(xs)


def median(xs: list[float]) -> float:
    s = sorted(xs)
    n = len(s)
    mid = n // 2
    if n % 2 == 1:
        return s[mid]
    return 0.5 * (s[mid - 1] + s[mid])


def sample_sd(xs: list[float]) -> float:
    n = len(xs)
    if n < 2:
        return 0.0
    m = mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1))


def mad(xs: list[float]) -> float:
    med = median(xs)
    return median([abs(x - med) for x in xs])


def cv(xs: list[float]) -> float:
    m = mean(xs)
    return sample_sd(xs) / m


def ols_slope(ks: list[int], ys: list[float]) -> float:
    n = len(ks)
    mk = sum(ks) / n
    my = sum(ys) / n
    num = sum((k - mk) * (y - my) for k, y in zip(ks, ys))
    den = sum((k - mk) ** 2 for k in ks)
    if den == 0.0:
        return 0.0
    return num / den


def pearson_r(xs: list[float], ys: list[float]) -> float | None:
    n = len(xs)
    if n < 2:
        return None
    mx = mean(xs)
    my = mean(ys)
    dx = [x - mx for x in xs]
    dy = [y - my for y in ys]
    vx = sum(a * a for a in dx)
    vy = sum(b * b for b in dy)
    if vx <= 0.0 or vy <= 0.0:
        return None
    return sum(a * b for a, b in zip(dx, dy)) / math.sqrt(vx * vy)


def average_ranks(xs: list[float]) -> list[float]:
    n = len(xs)
    order = sorted(range(n), key=lambda i: xs[i])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        avg_r = 0.5 * (i + j) + 1.0
        for t in range(i, j + 1):
            ranks[order[t]] = avg_r
        i = j + 1
    return ranks


def spearman_rho(xs: list[float], ys: list[float]) -> float | None:
    return pearson_r(average_ranks(xs), average_ranks(ys))


def percentile(xs: list[float], q: float) -> float:
    s = sorted(xs)
    n = len(s)
    if n == 1:
        return s[0]
    pos = q * (n - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return s[lo]
    frac = pos - lo
    return s[lo] * (1.0 - frac) + s[hi] * frac


def load_and_parse(csv_path: Path) -> tuple[list[dict[str, Any]], dict[str, int]]:
    funnel = {
        "total_rows": 0,
        "dropped_nclicks_lt_3": 0,
        "dropped_valid_ipi_lt_3": 0,
        "eligible_rows": 0,
        "eligible_focal_1": 0,
        "eligible_focal_0": 0,
        "eligible_focal_missing": 0,
        "sentinel_ipi_65535_clicks_skipped": 0,
        "out_of_range_ipi_clicks_skipped": 0,
        "rows_with_nclicks_gt_40": 0,
        "cross_tag_dup_flagged_rows_all": 0,
        "cross_tag_dup_flagged_rows_eligible": 0,
        "cross_tag_dup_pairs": 0,
    }
    raw_rows: list[dict[str, Any]] = []
    with csv_path.open("r", newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row_idx, row in enumerate(reader, start=2):
            funnel["total_rows"] += 1
            iso_date = parse_iso_date(row["Date"])
            tag = row["Tag"].strip()
            tag_day = tag[:-1]
            name = row["Name"].strip()
            focal = parse_focal(row.get("Focal"))
            pair_cat = row.get("pair_category", "").strip()
            nc_f = parse_float(row.get("nClicks"))
            nc = int(nc_f) if nc_f is not None else 0
            dur = parse_float(row.get("Duration"))
            if nc > 40:
                funnel["rows_with_nclicks_gt_40"] += 1

            max_k = min(nc, 40)
            valid_ipi_ks: list[int] = []
            valid_ipi_ys: list[float] = []
            for k in range(1, max_k + 1):
                v = parse_float(row.get(f"IPI{k}"))
                if v is None or v == 0.0:
                    continue
                if v == 65535.0:
                    funnel["sentinel_ipi_65535_clicks_skipped"] += 1
                    continue
                if IPI_MIN_MS <= v <= IPI_MAX_MS:
                    valid_ipi_ks.append(k)
                    valid_ipi_ys.append(v)
                else:
                    funnel["out_of_range_ipi_clicks_skipped"] += 1

            max_j = min(max(nc - 1, 0), 40)
            valid_icis: list[float] = []
            ici1 = parse_float(row.get("ICI1"))
            ici2 = parse_float(row.get("ICI2"))
            for j in range(1, max_j + 1):
                v = parse_float(row.get(f"ICI{j}"))
                if v is not None and ICI_MIN_S <= v <= ICI_MAX_S:
                    valid_icis.append(v)

            raw_rows.append({
                "row_idx": row_idx,
                "iso_date": iso_date,
                "tag": tag,
                "tag_day": tag_day,
                "name": name,
                "focal": focal,
                "pair_cat": pair_cat,
                "n_clicks": nc,
                "duration": dur,
                "ici1": ici1 if (ici1 is not None and ICI_MIN_S <= ici1 <= ICI_MAX_S) else None,
                "ici2": ici2 if (ici2 is not None and ICI_MIN_S <= ici2 <= ICI_MAX_S) else None,
                "ipi_ks": valid_ipi_ks,
                "ipi_ys": valid_ipi_ys,
                "icis": valid_icis,
                "is_cross_tag_dup": False,
                "look_alike": [],
            })

    # Cross-tag duplicate detection across all rows grouped by (tag_day, n_clicks)
    buckets: dict[tuple[str, int], list[int]] = defaultdict(list)
    for i, r in enumerate(raw_rows):
        if r["ici1"] is not None and r["ici2"] is not None:
            buckets[(r["tag_day"], r["n_clicks"])].append(i)

    dup_pairs = 0
    for idxs in buckets.values():
        m = len(idxs)
        if m < 2:
            continue
        for a_pos in range(m):
            ra = raw_rows[idxs[a_pos]]
            for b_pos in range(a_pos + 1, m):
                rb = raw_rows[idxs[b_pos]]
                if ra["tag"] == rb["tag"]:
                    continue
                if abs(ra["ici1"] - rb["ici1"]) <= DUP_ICI_TOL_S and abs(ra["ici2"] - rb["ici2"]) <= DUP_ICI_TOL_S:
                    if ra["duration"] is not None and rb["duration"] is not None:
                        if abs(ra["duration"] - rb["duration"]) > DUP_DUR_TOL_S:
                            continue
                    ra["is_cross_tag_dup"] = True
                    rb["is_cross_tag_dup"] = True
                    ra["look_alike"].append(rb["row_idx"])
                    dup_pairs += 1

    funnel["cross_tag_dup_pairs"] = dup_pairs
    funnel["cross_tag_dup_flagged_rows_all"] = sum(1 for r in raw_rows if r["is_cross_tag_dup"])

    eligible: list[dict[str, Any]] = []
    for r in raw_rows:
        if r["n_clicks"] < 3:
            funnel["dropped_nclicks_lt_3"] += 1
            continue
        if len(r["ipi_ks"]) < MIN_VALID_IPI:
            funnel["dropped_valid_ipi_lt_3"] += 1
            continue
        funnel["eligible_rows"] += 1
        if r["is_cross_tag_dup"]:
            funnel["cross_tag_dup_flagged_rows_eligible"] += 1
        if r["focal"] == 1:
            funnel["eligible_focal_1"] += 1
        elif r["focal"] == 0:
            funnel["eligible_focal_0"] += 1
        else:
            funnel["eligible_focal_missing"] += 1

        ks = r["ipi_ks"]
        ys = r["ipi_ys"]
        slope = ols_slope(ks, ys)
        med_y = median(ys)
        r["slope_ms_per_click"] = slope
        r["rel_slope_pct_per_click"] = 100.0 * slope / med_y
        r["endpoint_shift_ms"] = ys[-1] - ys[0]
        r["mad_ipi_ms"] = mad(ys)
        r["cv_ipi"] = cv(ys)
        r["mean_ipi_ms"] = mean(ys)
        r["median_ipi_ms"] = med_y
        if len(r["icis"]) >= MIN_VALID_ICI:
            r["mean_ln_ici"] = mean([math.log(v) for v in r["icis"]])
        else:
            r["mean_ln_ici"] = None
        eligible.append(r)

    return eligible, funnel


def run_test1_stratum(
    rows: list[dict[str, Any]],
    *,
    interior_only: bool = False,
    seed_perm: int = SEED_T1_PERM,
    seed_boot_date: int = SEED_T1_BOOT_DATE,
    seed_boot_whale: int = SEED_T1_BOOT_WHALE,
    include_breakdowns: bool = False,
) -> dict[str, Any]:
    items: list[tuple[str, str, list[int], list[float], float, float, float]] = []
    for r in rows:
        if interior_only:
            nc = r["n_clicks"]
            pairs = [(k, y) for k, y in zip(r["ipi_ks"], r["ipi_ys"]) if 1 < k < nc]
            if len(pairs) < MIN_VALID_IPI:
                continue
            ks = [p[0] for p in pairs]
            ys = [p[1] for p in pairs]
            sl = ols_slope(ks, ys)
            rel_sl = 100.0 * sl / median(ys)
            end_sh = ys[-1] - ys[0]
        else:
            ks = r["ipi_ks"]
            ys = r["ipi_ys"]
            sl = r["slope_ms_per_click"]
            rel_sl = r["rel_slope_pct_per_click"]
            end_sh = r["endpoint_shift_ms"]
        items.append((r["iso_date"], r["name"], ks, ys, sl, rel_sl, end_sh))

    n_codas = len(items)
    if n_codas == 0:
        return {"n_codas": 0}

    dates = sorted({x[0] for x in items})
    whales = sorted({x[1] for x in items})
    date_to_idx = {d: i for i, d in enumerate(dates)}
    whale_to_idx = {w: i for i, w in enumerate(whales)}
    n_dates = len(dates)
    n_whales = len(whales)

    slopes = [x[4] for x in items]
    rel_slopes = [x[5] for x in items]
    end_shifts = [x[6] for x in items]

    coda_mean = mean(slopes)
    coda_median = median(slopes)
    coda_sd = sample_sd(slopes)
    rel_coda_mean = mean(rel_slopes)
    end_shift_mean = mean(end_shifts)
    n_pos = sum(1 for s in slopes if s > 0.0)
    n_neg = sum(1 for s in slopes if s < 0.0)
    n_zero = sum(1 for s in slopes if s == 0.0)
    frac_pos_excl_ties = n_pos / (n_pos + n_neg) if (n_pos + n_neg) > 0 else None

    by_date: dict[str, list[float]] = defaultdict(list)
    by_whale: dict[str, list[float]] = defaultdict(list)
    for d, w, _, _, sl, _, _ in items:
        by_date[d].append(sl)
        by_whale[w].append(sl)

    date_means = [mean(by_date[d]) for d in dates]
    whale_means = [mean(by_whale[w]) for w in whales]
    equal_date_mean = mean(date_means)
    equal_whale_mean = mean(whale_means)
    dates_pos = sum(1 for m in date_means if m > 0.0)
    whales_pos = sum(1 for m in whale_means if m > 0.0)

    # Precompute centered k weights for fast exact within-coda permutation
    coda_pre: list[tuple[int, int, list[float], list[float]]] = []
    date_counts = [len(by_date[d]) for d in dates]
    whale_counts = [len(by_whale[w]) for w in whales]
    for d, w, ks, ys, _, _, _ in items:
        mk = sum(ks) / len(ks)
        den = sum((k - mk) ** 2 for k in ks)
        wts = [(k - mk) / den for k in ks]
        coda_pre.append((date_to_idx[d], whale_to_idx[w], wts, list(ys)))

    rng_perm = random.Random(seed_perm)
    ge_coda = 0
    ge_date = 0
    ge_whale = 0
    abs_coda = abs(coda_mean)
    abs_date = abs(equal_date_mean)
    abs_whale = abs(equal_whale_mean)
    for _ in range(N_PERM):
        s_tot = 0.0
        d_sums = [0.0] * n_dates
        w_sums = [0.0] * n_whales
        for di, wi, wts, ys in coda_pre:
            rng_perm.shuffle(ys)
            sl_p = sum(wt * y for wt, y in zip(wts, ys))
            s_tot += sl_p
            d_sums[di] += sl_p
            w_sums[wi] += sl_p
        cm_p = s_tot / n_codas
        dm_p = sum(d_sums[i] / date_counts[i] for i in range(n_dates)) / n_dates
        wm_p = sum(w_sums[i] / whale_counts[i] for i in range(n_whales)) / n_whales
        if abs(cm_p) >= abs_coda - 1e-15:
            ge_coda += 1
        if abs(dm_p) >= abs_date - 1e-15:
            ge_date += 1
        if abs(wm_p) >= abs_whale - 1e-15:
            ge_whale += 1

    p_perm_coda = (1 + ge_coda) / (N_PERM + 1)
    p_perm_date = (1 + ge_date) / (N_PERM + 1)
    p_perm_whale = (1 + ge_whale) / (N_PERM + 1)

    # Equal-date cluster bootstrap
    rng_bd = random.Random(seed_boot_date)
    date_sums_obs = [sum(by_date[d]) for d in dates]
    boot_eq_date: list[float] = []
    boot_coda_by_date: list[float] = []
    for _ in range(N_BOOT):
        picks = [rng_bd.randrange(n_dates) for _ in range(n_dates)]
        boot_eq_date.append(sum(date_means[i] for i in picks) / n_dates)
        tot_s = sum(date_sums_obs[i] for i in picks)
        tot_n = sum(date_counts[i] for i in picks)
        boot_coda_by_date.append(tot_s / tot_n)

    # Equal-whale cluster bootstrap
    rng_bw = random.Random(seed_boot_whale)
    whale_sums_obs = [sum(by_whale[w]) for w in whales]
    boot_eq_whale: list[float] = []
    boot_coda_by_whale: list[float] = []
    for _ in range(N_BOOT):
        picks = [rng_bw.randrange(n_whales) for _ in range(n_whales)]
        boot_eq_whale.append(sum(whale_means[i] for i in picks) / n_whales)
        tot_s = sum(whale_sums_obs[i] for i in picks)
        tot_n = sum(whale_counts[i] for i in picks)
        boot_coda_by_whale.append(tot_s / tot_n)

    # LODO and LOWO
    lodo_vals = [
        mean([date_means[j] for j in range(n_dates) if j != i])
        for i in range(n_dates)
    ] if n_dates >= 2 else [equal_date_mean]
    lowo_vals = [
        mean([whale_means[j] for j in range(n_whales) if j != i])
        for i in range(n_whales)
    ] if n_whales >= 2 else [equal_whale_mean]

    res: dict[str, Any] = {
        "n_codas": n_codas,
        "n_dates": n_dates,
        "n_whales": n_whales,
        "coda_mean_ms_per_click": round(coda_mean, 6),
        "coda_median_ms_per_click": round(coda_median, 6),
        "coda_sd_ms_per_click": round(coda_sd, 6),
        "rel_slope_mean_pct_per_click": round(rel_coda_mean, 6),
        "endpoint_shift_mean_ms": round(end_shift_mean, 6),
        "equal_date_mean_ms_per_click": round(equal_date_mean, 6),
        "equal_whale_mean_ms_per_click": round(equal_whale_mean, 6),
        "n_pos": n_pos,
        "n_neg": n_neg,
        "n_zero": n_zero,
        "frac_pos_excl_ties": round(frac_pos_excl_ties, 6) if frac_pos_excl_ties is not None else None,
        "dates_pos": dates_pos,
        "whales_pos": whales_pos,
        "p_perm_coda": round(p_perm_coda, 6),
        "p_perm_date": round(p_perm_date, 6),
        "p_perm_whale": round(p_perm_whale, 6),
        "boot_ci95_equal_date": [round(percentile(boot_eq_date, 0.025), 6), round(percentile(boot_eq_date, 0.975), 6)],
        "boot_ci95_coda_by_date": [round(percentile(boot_coda_by_date, 0.025), 6), round(percentile(boot_coda_by_date, 0.975), 6)],
        "boot_ci95_equal_whale": [round(percentile(boot_eq_whale, 0.025), 6), round(percentile(boot_eq_whale, 0.975), 6)],
        "boot_ci95_coda_by_whale": [round(percentile(boot_coda_by_whale, 0.025), 6), round(percentile(boot_coda_by_whale, 0.975), 6)],
        "lodo_equal_date_range": [round(min(lodo_vals), 6), round(max(lodo_vals), 6)],
        "lowo_equal_whale_range": [round(min(lowo_vals), 6), round(max(lowo_vals), 6)],
    }

    if include_breakdowns:
        res["by_date"] = [
            {
                "date": d,
                "n_codas": len(by_date[d]),
                "mean_slope": round(mean(by_date[d]), 6),
                "median_slope": round(median(by_date[d]), 6),
            }
            for d in dates
        ]
        res["by_whale"] = [
            {
                "name": w,
                "n_codas": len(by_whale[w]),
                "mean_slope": round(mean(by_whale[w]), 6),
                "median_slope": round(median(by_whale[w]), 6),
            }
            for w in whales
        ]
    return res


def run_test2a(
    rows: list[dict[str, Any]],
    metric_key: str,
    *,
    seed_perm: int = SEED_T2A_PERM,
    seed_boot: int = SEED_T2A_BOOT_DATE,
) -> dict[str, Any]:
    cells_raw: dict[tuple[str, str, int], list[tuple[float, float]]] = defaultdict(list)
    for r in rows:
        if r["mean_ln_ici"] is None:
            continue
        cells_raw[(r["name"], r["iso_date"], r["n_clicks"])].append((r["mean_ln_ici"], r[metric_key]))

    kept_cells: list[tuple[tuple[str, str, int], list[float], list[float], float, float]] = []
    for key in sorted(cells_raw.keys()):
        pts = cells_raw[key]
        if len(pts) < MIN_CELL_N:
            continue
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        r_val = pearson_r(xs, ys)
        rho_val = spearman_rho(xs, ys)
        if r_val is None or rho_val is None:
            continue
        kept_cells.append((key, xs, ys, r_val, rho_val))

    if not kept_cells:
        return {"n_cells": 0, "n_codas": 0}

    n_cells = len(kept_cells)
    n_codas = sum(len(c[1]) for c in kept_cells)
    dates = sorted({c[0][1] for c in kept_cells})
    n_dates = len(dates)

    # Pooled within-cell demeaned Pearson r
    dx_all: list[float] = []
    dy_all: list[float] = []
    for _, xs, ys, _, _ in kept_cells:
        mx = mean(xs)
        my = mean(ys)
        dx_all.extend(x - mx for x in xs)
        dy_all.extend(y - my for y in ys)
    pooled_r = pearson_r(dx_all, dy_all)
    assert pooled_r is not None

    eq_cell_r = mean([c[3] for c in kept_cells])
    eq_cell_rho = mean([c[4] for c in kept_cells])
    cells_pos_r = sum(1 for c in kept_cells if c[3] > 0.0)

    by_date_cells: dict[str, list[int]] = defaultdict(list)
    for idx, (key, _, _, _, _) in enumerate(kept_cells):
        by_date_cells[key[1]].append(idx)
    date_r_means = [mean([kept_cells[i][3] for i in by_date_cells[d]]) for d in dates]
    eq_date_r = mean(date_r_means)
    dates_pos_r = sum(1 for v in date_r_means if v > 0.0)

    # Within-cell permutation
    rng_perm = random.Random(seed_perm)
    pre_cells = []
    for key, xs, ys, _, _ in kept_cells:
        mx = mean(xs)
        my = mean(ys)
        dx = [x - mx for x in xs]
        dy = [y - my for y in ys]
        sxx = sum(a * a for a in dx)
        syy = sum(b * b for b in dy)
        pre_cells.append((key[1], dx, list(dy), sxx, syy, math.sqrt(sxx * syy)))

    total_sxx = sum(c[3] for c in pre_cells)
    total_syy = sum(c[4] for c in pre_cells)
    total_denom = math.sqrt(total_sxx * total_syy)

    ge_pooled = 0
    ge_cell = 0
    ge_date = 0
    abs_pooled = abs(pooled_r)
    abs_cell = abs(eq_cell_r)
    abs_date = abs(eq_date_r)

    date_idx_map = {d: i for i, d in enumerate(dates)}
    date_cell_counts = [len(by_date_cells[d]) for d in dates]

    for _ in range(N_PERM):
        tot_sxy = 0.0
        cell_r_sum = 0.0
        d_r_sums = [0.0] * n_dates
        for d, dx, dy, _, _, denom in pre_cells:
            rng_perm.shuffle(dy)
            sxy = sum(a * b for a, b in zip(dx, dy))
            tot_sxy += sxy
            rc = sxy / denom
            cell_r_sum += rc
            d_r_sums[date_idx_map[d]] += rc
        pr_p = tot_sxy / total_denom
        cr_p = cell_r_sum / n_cells
        dr_p = sum(d_r_sums[i] / date_cell_counts[i] for i in range(n_dates)) / n_dates
        if abs(pr_p) >= abs_pooled - 1e-15:
            ge_pooled += 1
        if abs(cr_p) >= abs_cell - 1e-15:
            ge_cell += 1
        if abs(dr_p) >= abs_date - 1e-15:
            ge_date += 1

    # Equal-date cluster bootstrap
    rng_boot = random.Random(seed_boot)
    date_sxy = []
    date_sxx = []
    date_syy = []
    for d in dates:
        idxs = by_date_cells[d]
        sxy_d = sum(sum(a * b for a, b in zip(pre_cells[i][1], [y - mean(kept_cells[i][2]) for y in kept_cells[i][2]])) for i in idxs)
        sxx_d = sum(pre_cells[i][3] for i in idxs)
        syy_d = sum(pre_cells[i][4] for i in idxs)
        date_sxy.append(sxy_d)
        date_sxx.append(sxx_d)
        date_syy.append(syy_d)

    boot_eq_date_r: list[float] = []
    boot_pooled_r: list[float] = []
    for _ in range(N_BOOT):
        picks = [rng_boot.randrange(n_dates) for _ in range(n_dates)]
        boot_eq_date_r.append(sum(date_r_means[i] for i in picks) / n_dates)
        b_sxy = sum(date_sxy[i] for i in picks)
        b_sxx = sum(date_sxx[i] for i in picks)
        b_syy = sum(date_syy[i] for i in picks)
        boot_pooled_r.append(b_sxy / math.sqrt(b_sxx * b_syy))

    lodo_vals = [
        mean([date_r_means[j] for j in range(n_dates) if j != i])
        for i in range(n_dates)
    ] if n_dates >= 2 else [eq_date_r]

    return {
        "n_cells": n_cells,
        "n_codas": n_codas,
        "n_dates": n_dates,
        "pooled_within_cell_r": round(pooled_r, 6),
        "equal_cell_mean_r": round(eq_cell_r, 6),
        "equal_cell_mean_spearman_rho": round(eq_cell_rho, 6),
        "equal_date_mean_r": round(eq_date_r, 6),
        "cells_pos_r": cells_pos_r,
        "dates_pos_r": dates_pos_r,
        "p_perm_pooled_r": round((1 + ge_pooled) / (N_PERM + 1), 6),
        "p_perm_equal_cell_r": round((1 + ge_cell) / (N_PERM + 1), 6),
        "p_perm_equal_date_r": round((1 + ge_date) / (N_PERM + 1), 6),
        "boot_ci95_equal_date_r": [round(percentile(boot_eq_date_r, 0.025), 6), round(percentile(boot_eq_date_r, 0.975), 6)],
        "boot_ci95_pooled_r_by_date": [round(percentile(boot_pooled_r, 0.025), 6), round(percentile(boot_pooled_r, 0.975), 6)],
        "lodo_equal_date_r_range": [round(min(lodo_vals), 6), round(max(lodo_vals), 6)],
    }


def run_matched_contrast(
    strata_map: dict[tuple[Any, ...], tuple[str, list[float], list[float]]],
    *,
    seed_perm: int,
    seed_boot: int,
    equal_strata: bool = False,
) -> dict[str, Any]:
    """Matched two-arm contrast: arm_A minus arm_B within strata.
    strata_map maps stratum_key -> (iso_date, vals_A, vals_B).
    """
    kept: list[tuple[tuple[Any, ...], str, list[float], list[float], float, float]] = []
    for k in sorted(strata_map.keys()):
        d, va, vb = strata_map[k]
        if len(va) >= MIN_STRATUM_PER_ARM and len(vb) >= MIN_STRATUM_PER_ARM:
            na, nb = len(va), len(vb)
            w = 1.0 if equal_strata else (2.0 * na * nb) / (na + nb)
            diff = mean(va) - mean(vb)
            kept.append((k, d, va, vb, w, diff))

    if not kept:
        return {"n_strata": 0, "n_arm_a": 0, "n_arm_b": 0, "n_dates": 0}

    n_strata = len(kept)
    n_arm_a = sum(len(x[2]) for x in kept)
    n_arm_b = sum(len(x[3]) for x in kept)
    mean_arm_a = mean([v for x in kept for v in x[2]])
    mean_arm_b = mean([v for x in kept for v in x[3]])
    median_arm_a = median([v for x in kept for v in x[2]])
    median_arm_b = median([v for x in kept for v in x[3]])

    dates = sorted({x[1] for x in kept})
    n_dates = len(dates)
    date_to_idx = {d: i for i, d in enumerate(dates)}

    tot_w = sum(x[4] for x in kept)
    delta_wt = sum(x[4] * x[5] for x in kept) / tot_w
    delta_stratum = mean([x[5] for x in kept])
    strata_pos = sum(1 for x in kept if x[5] > 0.0)
    strata_neg = sum(1 for x in kept if x[5] < 0.0)

    by_date: dict[str, list[int]] = defaultdict(list)
    for idx, x in enumerate(kept):
        by_date[x[1]].append(idx)

    # Equal-date mean uses harmonic-weighted stratum mean within each date, then unweighted across dates
    date_deltas = [
        sum(kept[i][4] * kept[i][5] for i in by_date[d]) / sum(kept[i][4] for i in by_date[d])
        for d in dates
    ]
    delta_date = mean(date_deltas)
    dates_pos = sum(1 for v in date_deltas if v > 0.0)
    dates_neg = sum(1 for v in date_deltas if v < 0.0)

    # Within-stratum permutation
    rng_perm = random.Random(seed_perm)
    pre_strata = []
    date_w_sums = [sum(kept[i][4] for i in by_date[d]) for d in dates]
    for _, d, va, vb, w, _ in kept:
        pooled = list(va) + list(vb)
        na = len(va)
        nb = len(vb)
        pre_strata.append((date_to_idx[d], pooled, na, nb, w))

    ge_wt = 0
    ge_stratum = 0
    ge_date = 0
    abs_wt = abs(delta_wt)
    abs_str = abs(delta_stratum)
    abs_date = abs(delta_date)
    for _ in range(N_PERM):
        wt_num = 0.0
        str_sum = 0.0
        d_nums = [0.0] * n_dates
        for di, pooled, na, nb, w in pre_strata:
            rng_perm.shuffle(pooled)
            ma = sum(pooled[:na]) / na
            mb = sum(pooled[na:]) / nb
            diff_p = ma - mb
            wt_num += w * diff_p
            str_sum += diff_p
            d_nums[di] += w * diff_p
        dwt_p = wt_num / tot_w
        dstr_p = str_sum / n_strata
        ddate_p = sum(d_nums[i] / date_w_sums[i] for i in range(n_dates)) / n_dates
        if abs(dwt_p) >= abs_wt - 1e-15:
            ge_wt += 1
        if abs(dstr_p) >= abs_str - 1e-15:
            ge_stratum += 1
        if abs(ddate_p) >= abs_date - 1e-15:
            ge_date += 1

    # Equal-date cluster bootstrap
    rng_boot = random.Random(seed_boot)
    date_wt_nums = [sum(kept[i][4] * kept[i][5] for i in by_date[d]) for d in dates]
    boot_eq_date: list[float] = []
    boot_wt: list[float] = []
    for _ in range(N_BOOT):
        picks = [rng_boot.randrange(n_dates) for _ in range(n_dates)]
        boot_eq_date.append(sum(date_deltas[i] for i in picks) / n_dates)
        boot_wt.append(sum(date_wt_nums[i] for i in picks) / sum(date_w_sums[i] for i in picks))

    lodo_vals = [
        mean([date_deltas[j] for j in range(n_dates) if j != i])
        for i in range(n_dates)
    ] if n_dates >= 2 else [delta_date]

    return {
        "n_strata": n_strata,
        "n_arm_a": n_arm_a,
        "n_arm_b": n_arm_b,
        "n_dates": n_dates,
        "mean_arm_a": round(mean_arm_a, 6),
        "mean_arm_b": round(mean_arm_b, 6),
        "median_arm_a": round(median_arm_a, 6),
        "median_arm_b": round(median_arm_b, 6),
        "delta_weighted": round(delta_wt, 6),
        "delta_equal_stratum": round(delta_stratum, 6),
        "delta_equal_date": round(delta_date, 6),
        "strata_pos": strata_pos,
        "strata_neg": strata_neg,
        "dates_pos": dates_pos,
        "dates_neg": dates_neg,
        "p_perm_weighted": round((1 + ge_wt) / (N_PERM + 1), 6),
        "p_perm_equal_stratum": round((1 + ge_stratum) / (N_PERM + 1), 6),
        "p_perm_equal_date": round((1 + ge_date) / (N_PERM + 1), 6),
        "boot_ci95_equal_date": [round(percentile(boot_eq_date, 0.025), 6), round(percentile(boot_eq_date, 0.975), 6)],
        "boot_ci95_weighted_by_date": [round(percentile(boot_wt, 0.025), 6), round(percentile(boot_wt, 0.975), 6)],
        "lodo_equal_date_range": [round(min(lodo_vals), 6), round(max(lodo_vals), 6)],
    }


def ci_excludes_zero(ci: list[float]) -> bool:
    return (ci[0] > 0.0 and ci[1] > 0.0) or (ci[0] < 0.0 and ci[1] < 0.0)


def same_sign(a: float, b: float) -> bool:
    return (a > 0.0 and b > 0.0) or (a < 0.0 and b < 0.0)


def judge_test1(primary: dict[str, Any], drop_dups: dict[str, Any]) -> str:
    p_c = primary["p_perm_coda"]
    p_d = primary["p_perm_date"]
    ci_d = primary["boot_ci95_equal_date"]
    ci_w = primary["boot_ci95_equal_whale"]
    est_d = primary["equal_date_mean_ms_per_click"]
    est_w = primary["equal_whale_mean_ms_per_click"]
    lodo = primary["lodo_equal_date_range"]
    lowo = primary["lowo_equal_whale_range"]
    dd_d = drop_dups["equal_date_mean_ms_per_click"]

    if (
        p_c < 0.01
        and p_d < 0.01
        and ci_excludes_zero(ci_d)
        and ci_excludes_zero(ci_w)
        and same_sign(est_d, est_w)
        and abs(est_d) >= 0.002
        and same_sign(lodo[0], lodo[1])
        and same_sign(lowo[0], lowo[1])
        and same_sign(est_d, dd_d)
    ):
        return "SUPPORTED"
    if (p_c >= 0.05 and p_d >= 0.05) or (
        (not ci_excludes_zero(ci_d)) and (not ci_excludes_zero(ci_w)) and abs(est_d) < 0.002
    ):
        return "NULL"
    return "MIXED"


def judge_test2(res: dict[str, Any], p_key: str, ci_key: str, lodo_key: str) -> str:
    if res.get("n_dates", 0) == 0:
        return "UNDERPOWERED"
    p_val = res[p_key]
    ci = res[ci_key]
    lodo = res[lodo_key]
    if p_val < 0.01 and ci_excludes_zero(ci) and same_sign(lodo[0], lodo[1]):
        return "SUPPORTED"
    if p_val >= 0.05 or not ci_excludes_zero(ci):
        return "NULL"
    return "MIXED"


def signs(values: list[float]) -> dict[str, int]:
    down = sum(1 for v in values if v < -TIE)
    up = sum(1 for v in values if v > TIE)
    return {"down": down, "up": up, "zero": len(values) - down - up}


def run_added(eligible: list[dict[str, Any]], focal_1: list[dict[str, Any]], focal_0: list[dict[str, Any]]) -> dict[str, Any]:
    """Not in the plan, added after scoring in answer to the review."""
    slope = "slope_ms_per_click"
    inner = [[(k, y) for k, y in zip(r["ipi_ks"], r["ipi_ys"]) if 1 < k < r["n_clicks"]] for r in focal_1]
    by_date: dict[str, list[float]] = defaultdict(list)
    for r in focal_1:
        by_date[r["iso_date"]].append(r[slope])
    date_signs = {d: signs(v) for d, v in sorted(by_date.items())}

    # One test: more falling than rising codas than if the clicks of each coda had any order?
    observed = signs([r[slope] for r in focal_1])
    net = observed["down"] - observed["up"]
    codas = []
    for r in focal_1:
        mk = mean(r["ipi_ks"])
        den = sum((k - mk) ** 2 for k in r["ipi_ks"])
        codas.append(([(k - mk) / den for k in r["ipi_ks"]], list(r["ipi_ys"])))
    rng = random.Random(SEED_SIGN_PERM)
    as_far = 0
    for _ in range(N_PERM):
        n = 0
        for wts, ys in codas:
            rng.shuffle(ys)
            s = sum(w * y for w, y in zip(wts, ys))
            n += (s < -TIE) - (s > TIE)
        as_far += abs(n) >= abs(net)

    # The slope without clicks far from the median of their coda
    near, n_far = [], 0
    for r in focal_1:
        pts = [(k, y) for k, y in zip(r["ipi_ks"], r["ipi_ys"]) if abs(y - r["median_ipi_ms"]) < FAR_CLICK_MS - TIE]
        n_far += len(r["ipi_ks"]) - len(pts)
        if len(pts) < MIN_VALID_IPI:
            continue
        ks, ys = [p[0] for p in pts], [p[1] for p in pts]
        s = ols_slope(ks, ys)
        near.append({**r, "ipi_ks": ks, "ipi_ys": ys, slope: s, "rel_slope_pct_per_click": 100.0 * s / median(ys), "endpoint_shift_ms": ys[-1] - ys[0]})

    # Look-alike rows beside the list of T-3074, and one coda with Focal 1 on one tag and 0 on the other
    row = {r["row_idx"]: r for r in eligible}
    listed = coda_pairs.listed("S19A")
    listed_pairs = {frozenset((p["line"], p["other_line"])) for p in listed}
    listed_rows = {i for p in listed_pairs for i in p}
    alike_pairs = {frozenset((r["row_idx"], o)) for r in eligible for o in r["look_alike"]}
    alike_rows = {i for p in alike_pairs for i in p}
    both_wearer = 0
    diffs: list[tuple[str, float, float]] = []
    for p in listed:
        a, b = row.get(p["line"]), row.get(p["other_line"])
        if a is None or b is None:
            continue
        if a["focal"] == b["focal"] == 1:
            both_wearer += 1
        if {a["focal"], b["focal"]} == {0, 1}:
            if a["focal"] == 0:
                a, b = b, a
            diffs.append((a["iso_date"], a["mad_ipi_ms"] - b["mad_ipi_ms"], a["cv_ipi"] - b["cv_ipi"]))

    return {
        "slope_signs": {
            "focal_1": observed,
            "focal_1_n3_4": signs([r[slope] for r in focal_1 if r["n_clicks"] < 5]),
            "focal_1_n5": signs([r[slope] for r in focal_1 if r["n_clicks"] == 5]),
            "focal_1_n6plus": signs([r[slope] for r in focal_1 if r["n_clicks"] >= 6]),
            "focal_1_interior": signs([ols_slope([k for k, _ in p], [y for _, y in p]) for p in inner if len(p) >= MIN_VALID_IPI]),
            "focal_0": signs([r[slope] for r in focal_0]),
            "focal_1_dates_mostly_down": sum(1 for v in date_signs.values() if v["down"] > v["up"]),
            "focal_1_dates_mostly_up": sum(1 for v in date_signs.values() if v["down"] < v["up"]),
            "p_perm_focal_1_down_minus_up": round((1 + as_far) / (N_PERM + 1), 6),
            "focal_1_median_last_minus_first_ms": round(median([r["endpoint_shift_ms"] for r in focal_1]), 6),
        },
        "without_far_clicks": {"n_far_clicks": n_far, **run_test1_stratum(near)},
        "look_alike_rows_beside_the_list": {
            "look_alike_pairs": len(alike_pairs),
            "listed_pairs": len(listed_pairs),
            "in_both": len(alike_pairs & listed_pairs),
            "look_alike_rows_not_listed": len(alike_rows - listed_rows),
            "listed_rows_missed": len(listed_rows - alike_rows),
        },
        "one_coda_two_labels": {
            "listed_pairs_focal_1_on_both_tags": both_wearer,
            "pairs_focal_1_and_0": len(diffs),
            "mad_focal_1_minus_0": signs([d[1] for d in diffs]),
            "cv_focal_1_minus_0": signs([d[2] for d in diffs]),
            "mad_by_date": {d: signs([x[1] for x in diffs if x[0] == d]) for d in sorted({x[0] for x in diffs})},
        },
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Score T-3546 within-coda IPI drift & precision on S19A.")
    ap.add_argument("--s19a", type=Path, required=True, help="Path to S19A dswp-2014-2016-retagged-maor-2025.csv")
    ap.add_argument("--out", type=Path, required=True, help="Path to write results.json")
    args = ap.parse_args()

    actual_sha = sha256_file(args.s19a)
    if actual_sha != EXPECTED_SHA256:
        raise SystemExit(f"SHA-256 mismatch: expected {EXPECTED_SHA256}, got {actual_sha}")

    eligible, funnel = load_and_parse(args.s19a)
    focal_1 = [r for r in eligible if r["focal"] == 1]
    focal_0 = [r for r in eligible if r["focal"] == 0]
    focal_1_dd = [r for r in focal_1 if not r["is_cross_tag_dup"]]
    focal_0_dd = [r for r in focal_0 if not r["is_cross_tag_dup"]]
    focal_1_named = [r for r in focal_1 if r["name"] != "UNID"]
    focal_1_n5 = [r for r in focal_1 if r["n_clicks"] == 5]
    focal_1_n6p = [r for r in focal_1 if r["n_clicks"] >= 6]

    # Test 1
    t1_primary = run_test1_stratum(focal_1, include_breakdowns=True)
    t1_focal0 = run_test1_stratum(focal_0, include_breakdowns=True)
    t1_f1_dd = run_test1_stratum(focal_1_dd)
    t1_f0_dd = run_test1_stratum(focal_0_dd)
    t1_f1_named = run_test1_stratum(focal_1_named)
    t1_f1_n5 = run_test1_stratum(focal_1_n5)
    t1_f1_n6p = run_test1_stratum(focal_1_n6p)
    t1_f1_int = run_test1_stratum(focal_1, interior_only=True)

    # Test 2a: Speed-stability within (Name, Date, nClicks)
    t2a_f1_mad = run_test2a(focal_1, "mad_ipi_ms")
    t2a_f1_cv = run_test2a(focal_1, "cv_ipi")
    t2a_f0_mad = run_test2a(focal_0, "mad_ipi_ms")
    t2a_f0_cv = run_test2a(focal_0, "cv_ipi")

    # Test 2b: Matched Focal == 1 vs Focal == 0 within (Tag, Date, nClicks)
    def build_t2b(rows_sub: list[dict[str, Any]], metric: str) -> dict[tuple[str, str, int], tuple[str, list[float], list[float]]]:
        m: dict[tuple[str, str, int], tuple[str, list[float], list[float]]] = {}
        for r in rows_sub:
            if r["focal"] not in (0, 1):
                continue
            key = (r["tag"], r["iso_date"], r["n_clicks"])
            if key not in m:
                m[key] = (r["iso_date"], [], [])
            if r["focal"] == 1:
                m[key][1].append(r[metric])
            else:
                m[key][2].append(r[metric])
        return m

    t2b_mad = run_matched_contrast(build_t2b(eligible, "mad_ipi_ms"), seed_perm=SEED_T2B_PERM, seed_boot=SEED_T2B_BOOT_DATE)
    t2b_cv = run_matched_contrast(build_t2b(eligible, "cv_ipi"), seed_perm=SEED_T2B_PERM, seed_boot=SEED_T2B_BOOT_DATE)
    eligible_dd = [r for r in eligible if not r["is_cross_tag_dup"]]
    t2b_mad_dd = run_matched_contrast(build_t2b(eligible_dd, "mad_ipi_ms"), seed_perm=SEED_T2B_PERM, seed_boot=SEED_T2B_BOOT_DATE)
    t2b_cv_dd = run_matched_contrast(build_t2b(eligible_dd, "cv_ipi"), seed_perm=SEED_T2B_PERM, seed_boot=SEED_T2B_BOOT_DATE)

    # Test 2c: Matched overlap_pair vs non_overlap_pair within (Tag, Date, Focal, nClicks)
    def build_t2c(
        rows_sub: list[dict[str, Any]],
        metric: str,
        ov_set: set[str],
        nov_set: set[str],
    ) -> dict[tuple[str, str, int, int], tuple[str, list[float], list[float]]]:
        m: dict[tuple[str, str, int, int], tuple[str, list[float], list[float]]] = {}
        for r in rows_sub:
            if r["focal"] not in (0, 1):
                continue
            pc = r["pair_cat"]
            if pc not in ov_set and pc not in nov_set:
                continue
            key = (r["tag"], r["iso_date"], r["focal"], r["n_clicks"])
            if key not in m:
                m[key] = (r["iso_date"], [], [])
            if pc in ov_set:
                m[key][1].append(r[metric])
            else:
                m[key][2].append(r[metric])
        return m

    ov_pri = {"overlap_pair"}
    nov_pri = {"non_overlap_pair"}
    ov_all = {"overlap_pair", "reverse_overlap_pair"}
    nov_all = {"non_overlap_pair", "reverse_non_overlap_pair"}

    t2c_pri_mad = run_matched_contrast(build_t2c(eligible, "mad_ipi_ms", ov_pri, nov_pri), seed_perm=SEED_T2C_PERM, seed_boot=SEED_T2C_BOOT_DATE)
    t2c_pri_cv = run_matched_contrast(build_t2c(eligible, "cv_ipi", ov_pri, nov_pri), seed_perm=SEED_T2C_PERM, seed_boot=SEED_T2C_BOOT_DATE)
    t2c_all_mad = run_matched_contrast(build_t2c(eligible, "mad_ipi_ms", ov_all, nov_all), seed_perm=SEED_T2C_PERM, seed_boot=SEED_T2C_BOOT_DATE)
    t2c_all_cv = run_matched_contrast(build_t2c(eligible, "cv_ipi", ov_all, nov_all), seed_perm=SEED_T2C_PERM, seed_boot=SEED_T2C_BOOT_DATE)

    verdicts = {
        "test1_focal1_drift": judge_test1(t1_primary, t1_f1_dd),
        "test2a_speed_stability_mad": judge_test2(t2a_f1_mad, "p_perm_pooled_r", "boot_ci95_equal_date_r", "lodo_equal_date_r_range"),
        "test2a_speed_stability_cv": judge_test2(t2a_f1_cv, "p_perm_pooled_r", "boot_ci95_equal_date_r", "lodo_equal_date_r_range"),
        "test2b_focal_precision_mad": judge_test2(t2b_mad, "p_perm_weighted", "boot_ci95_equal_date", "lodo_equal_date_range"),
        "test2b_focal_precision_cv": judge_test2(t2b_cv, "p_perm_weighted", "boot_ci95_equal_date", "lodo_equal_date_range"),
        "test2c_overlap_precision_mad": judge_test2(t2c_pri_mad, "p_perm_weighted", "boot_ci95_equal_date", "lodo_equal_date_range"),
        "test2c_overlap_precision_cv": judge_test2(t2c_pri_cv, "p_perm_weighted", "boot_ci95_equal_date", "lodo_equal_date_range"),
    }
    any_primary_supported = any(
        verdicts[k] == "SUPPORTED"
        for k in (
            "test1_focal1_drift",
            "test2a_speed_stability_mad",
            "test2b_focal_precision_mad",
            "test2c_overlap_precision_mad",
        )
    )
    verdicts["report_destination"] = "theories/current/within-coda-ipi-drift.md" if any_primary_supported else "theories/failed/within-coda-ipi-drift.md"

    output = {
        "plan_commit": "294d743c93e054dffe04fb7dcb78fd10727bc4fc",
        "source": {
            "id": "S19A",
            "filename": args.s19a.name,
            "sha256": actual_sha,
        },
        "constants": {
            "ipi_range_ms": [IPI_MIN_MS, IPI_MAX_MS],
            "ici_range_s": [ICI_MIN_S, ICI_MAX_S],
            "min_valid_ipi": MIN_VALID_IPI,
            "min_valid_ici": MIN_VALID_ICI,
            "dup_ici_tol_s": DUP_ICI_TOL_S,
            "dup_dur_tol_s": DUP_DUR_TOL_S,
            "min_cell_n": MIN_CELL_N,
            "min_stratum_per_arm": MIN_STRATUM_PER_ARM,
            "n_perm": N_PERM,
            "n_boot": N_BOOT,
            "seed_base": SEED_T1_PERM,
        },
        "funnel": funnel,
        "verdicts": verdicts,
        "test1_drift": {
            "focal_1_primary": t1_primary,
            "focal_0_secondary": t1_focal0,
            "focal_1_drop_dups": t1_f1_dd,
            "focal_0_drop_dups": t1_f0_dd,
            "focal_1_named_only": t1_f1_named,
            "focal_1_n5": t1_f1_n5,
            "focal_1_n6plus": t1_f1_n6p,
            "focal_1_interior_only": t1_f1_int,
        },
        "test2a_speed_stability": {
            "focal_1_mad": t2a_f1_mad,
            "focal_1_cv": t2a_f1_cv,
            "focal_0_mad": t2a_f0_mad,
            "focal_0_cv": t2a_f0_cv,
        },
        "test2b_focal_precision": {
            "mad_all": t2b_mad,
            "cv_all": t2b_cv,
            "mad_drop_dups": t2b_mad_dd,
            "cv_drop_dups": t2b_cv_dd,
        },
        "test2c_overlap_precision": {
            "primary_overlap_vs_non_overlap_mad": t2c_pri_mad,
            "primary_overlap_vs_non_overlap_cv": t2c_pri_cv,
            "all_overlap_vs_non_overlap_mad": t2c_all_mad,
            "all_overlap_vs_non_overlap_cv": t2c_all_cv,
        },
    }

    # Not in the plan. Added after scoring
    listed_rows = set(coda_pairs.other("S19A"))
    unlisted = [r for r in eligible if r["row_idx"] not in listed_rows]
    seeds_b = {"seed_perm": SEED_T2B_PERM, "seed_boot": SEED_T2B_BOOT_DATE}
    seeds_c = {"seed_perm": SEED_T2C_PERM, "seed_boot": SEED_T2C_BOOT_DATE}
    ci_date = "boot_ci95_equal_date"
    lodo = "lodo_equal_date_range"
    output["added_after_scoring"] = {
        **run_added(eligible, focal_1, focal_0),
        "listed_pairs_out": {
            "test1_focal_1": run_test1_stratum([r for r in unlisted if r["focal"] == 1]),
            "test2b_mad": run_matched_contrast(build_t2b(unlisted, "mad_ipi_ms"), **seeds_b),
            "test2b_cv": run_matched_contrast(build_t2b(unlisted, "cv_ipi"), **seeds_b),
        },
        "strata_alike_within_date": {
            "test2b_mad": run_matched_contrast(build_t2b(eligible, "mad_ipi_ms"), **seeds_b, equal_strata=True),
            "test2b_cv": run_matched_contrast(build_t2b(eligible, "cv_ipi"), **seeds_b, equal_strata=True),
            "test2c_mad": run_matched_contrast(build_t2c(eligible, "mad_ipi_ms", ov_pri, nov_pri), **seeds_c, equal_strata=True),
            "test2c_cv": run_matched_contrast(build_t2c(eligible, "cv_ipi", ov_pri, nov_pri), **seeds_c, equal_strata=True),
        },
        "verdict_if_equal_date_p_decides": {
            "test2a_mad": judge_test2(t2a_f1_mad, "p_perm_equal_date_r", "boot_ci95_equal_date_r", "lodo_equal_date_r_range"),
            "test2a_cv": judge_test2(t2a_f1_cv, "p_perm_equal_date_r", "boot_ci95_equal_date_r", "lodo_equal_date_r_range"),
            "test2b_mad": judge_test2(t2b_mad, "p_perm_equal_date", ci_date, lodo),
            "test2b_cv": judge_test2(t2b_cv, "p_perm_equal_date", ci_date, lodo),
            "test2c_mad": judge_test2(t2c_pri_mad, "p_perm_equal_date", ci_date, lodo),
            "test2c_cv": judge_test2(t2c_pri_cv, "p_perm_equal_date", ci_date, lodo),
        },
    }

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, sort_keys=False)
        f.write("\n")

    print("SCORED OK ->", args.out)
    print("VERDICTS:", json.dumps(verdicts, indent=2))


if __name__ == "__main__":
    main()
