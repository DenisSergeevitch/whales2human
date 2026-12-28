#!/usr/bin/env python3
"""Pre-registered scorer: Unimodal Continuous Rubato vs Discrete Tempo Sub-Modes
within canonical named coda types across S02 (Pacific), S782M (Mediterranean),
and S01 (Caribbean / Dominica).

Stdlib-only, deterministic. Follows experiments/within-type-tempo-bimodality/plan.md.
"""

from __future__ import annotations

import argparse
import csv
import datetime
import hashlib
import json
import math
import os
import random
from collections import defaultdict
from pathlib import Path
from typing import Any

EXPECTED_SHA256 = {
    "S02": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
    "S782M": "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
    "S01": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
}

S02_VALID_CLANS = {"FP", "PALI", "PO", "REG", "RI", "SH", "SI"}
S782M_VALID_LOCS = {"BAL", "HEL"}
S01_VALID_CLANS = {"EC1", "EC2"}
INVALID_TYPE_TOKENS = {"", "#N/A", "NA", "NAN", "?"}

GMM_STARTS = [
    (0.20, 0.80),
    (0.25, 0.75),
    (0.33, 0.67),
    (0.15, 0.65),
    (0.35, 0.85),
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_float(val: str) -> float | None:
    s = (val or "").strip()
    if not s or s.upper() in {"NA", "#N/A", "NAN", "INF", "-INF"}:
        return None
    try:
        x = float(s)
    except ValueError:
        return None
    if not math.isfinite(x):
        return None
    return x


def is_valid_coda_type(raw: str) -> str | None:
    t = (raw or "").strip()
    tu = t.upper()
    if tu in INVALID_TYPE_TOKENS or "NOISE" in tu or "UNCLASS" in tu:
        return None
    return t


def parse_icis(row: dict[str, str], nclicks: int, duration: float) -> list[float] | None:
    if nclicks < 3 or duration <= 0.0:
        return None
    m = nclicks - 1
    icis: list[float] = []
    for k in range(1, m + 1):
        v = parse_float(row.get(f"ICI{k}", ""))
        if v is None or v < 0.015:
            return None
        icis.append(v)
    if abs(sum(icis) - duration) > 0.010:
        return None
    return icis


def load_s02(path: Path) -> tuple[list[dict[str, Any]], dict[str, int]]:
    digest = sha256_file(path)
    if digest != EXPECTED_SHA256["S02"]:
        raise ValueError(f"S02 SHA-256 mismatch: {digest}")
    rows: list[dict[str, Any]] = []
    seen: set[tuple[Any, ...]] = set()
    stats = {"raw_rows": 0, "kept_rows": 0, "exact_dups_dropped": 0}
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            stats["raw_rows"] += 1
            clan = (row.get("clan_name") or "").strip()
            if clan not in S02_VALID_CLANS:
                continue
            ctype = is_valid_coda_type(row.get("coda_type") or "")
            if ctype is None:
                continue
            dstr = (row.get("date") or "").strip()
            parts = dstr.split("-")
            if len(parts) != 3 or len(parts[0]) != 4:
                continue
            try:
                dt = datetime.date(int(parts[0]), int(parts[1]), int(parts[2]))
            except ValueError:
                continue
            iso_date = dt.isoformat()
            try:
                nclicks = int(float((row.get("nclicks") or "").strip()))
            except ValueError:
                continue
            dur = parse_float(row.get("duration") or "")
            if dur is None:
                continue
            icis = parse_icis(row, nclicks, dur)
            if icis is None:
                continue
            key = (iso_date, clan, ctype, nclicks, tuple(round(x, 6) for x in icis))
            if key in seen:
                stats["exact_dups_dropped"] += 1
                continue
            seen.add(key)
            rows.append(
                {
                    "catalogue": "S02",
                    "cohort": clan,
                    "coda_type": ctype,
                    "iso_date": iso_date,
                    "year": dt.year,
                    "nclicks": nclicks,
                    "icis": icis,
                    "duration": dur,
                    "ln_dur": math.log(dur),
                }
            )
            stats["kept_rows"] += 1
    return rows, stats


def load_s782m(path: Path) -> tuple[list[dict[str, Any]], dict[str, int]]:
    digest = sha256_file(path)
    if digest != EXPECTED_SHA256["S782M"]:
        raise ValueError(f"S782M SHA-256 mismatch: {digest}")
    rows: list[dict[str, Any]] = []
    seen: set[tuple[Any, ...]] = set()
    stats = {
        "raw_rows": 0,
        "contam_dropped": 0,
        "exact_dups_dropped": 0,
        "exact_dups_bal": 0,
        "exact_dups_hel": 0,
        "kept_rows": 0,
    }
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            stats["raw_rows"] += 1
            loc = (row.get("loc") or "").strip()
            if loc not in S782M_VALID_LOCS:
                continue
            if (row.get("codacontam") or "").strip() != "clean":
                stats["contam_dropped"] += 1
                continue
            ctype = is_valid_coda_type(row.get("codatype") or "")
            if ctype is None:
                continue
            try:
                y = int((row.get("year") or "").strip())
                mo = int((row.get("month") or "").strip())
                dy = int((row.get("day") or "").strip())
                dt = datetime.date(y, mo, dy)
            except ValueError:
                continue
            iso_date = dt.isoformat()
            try:
                nclicks = int(float((row.get("nclicks") or "").strip()))
            except ValueError:
                continue
            dur = parse_float(row.get("duration") or "")
            if dur is None:
                continue
            icis = parse_icis(row, nclicks, dur)
            if icis is None:
                continue
            key = (iso_date, loc, nclicks, tuple(round(x, 6) for x in icis))
            if key in seen:
                stats["exact_dups_dropped"] += 1
                if loc == "BAL":
                    stats["exact_dups_bal"] += 1
                else:
                    stats["exact_dups_hel"] += 1
                continue
            seen.add(key)
            rows.append(
                {
                    "catalogue": "S782M",
                    "cohort": loc,
                    "coda_type": ctype,
                    "iso_date": iso_date,
                    "year": dt.year,
                    "nclicks": nclicks,
                    "icis": icis,
                    "duration": dur,
                    "ln_dur": math.log(dur),
                }
            )
            stats["kept_rows"] += 1
    return rows, stats


def load_s01(path: Path) -> tuple[list[dict[str, Any]], dict[str, int]]:
    digest = sha256_file(path)
    if digest != EXPECTED_SHA256["S01"]:
        raise ValueError(f"S01 SHA-256 mismatch: {digest}")
    rows: list[dict[str, Any]] = []
    seen: set[tuple[Any, ...]] = set()
    stats = {"raw_rows": 0, "kept_rows": 0, "exact_dups_dropped": 0}
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            stats["raw_rows"] += 1
            clan = (row.get("Clan") or "").strip()
            if clan not in S01_VALID_CLANS:
                continue
            ctype = is_valid_coda_type(row.get("CodaType") or "")
            if ctype is None:
                continue
            dstr = (row.get("Date") or "").strip().replace("-", "/")
            parts = dstr.split("/")
            if len(parts) != 3:
                continue
            try:
                dy, mo, y = int(parts[0]), int(parts[1]), int(parts[2])
                dt = datetime.date(y, mo, dy)
            except ValueError:
                continue
            iso_date = dt.isoformat()
            try:
                nclicks = int(float((row.get("nClicks") or "").strip()))
            except ValueError:
                continue
            dur = parse_float(row.get("Duration") or "")
            if dur is None:
                continue
            icis = parse_icis(row, nclicks, dur)
            if icis is None:
                continue
            key = (iso_date, clan, nclicks, tuple(round(x, 6) for x in icis))
            if key in seen:
                stats["exact_dups_dropped"] += 1
                continue
            seen.add(key)
            rows.append(
                {
                    "catalogue": "S01",
                    "cohort": clan,
                    "coda_type": ctype,
                    "iso_date": iso_date,
                    "year": dt.year,
                    "nclicks": nclicks,
                    "icis": icis,
                    "duration": dur,
                    "ln_dur": math.log(dur),
                    "idn": (row.get("IDN") or "").strip(),
                }
            )
            stats["kept_rows"] += 1
    return rows, stats


def quantile_sorted(xs_s: list[float], q: float) -> float:
    n = len(xs_s)
    idx = q * (n - 1)
    lo = int(math.floor(idx))
    hi = int(math.ceil(idx))
    if lo == hi:
        return xs_s[lo]
    frac = idx - lo
    return xs_s[lo] * (1.0 - frac) + xs_s[hi] * frac


def gmm_1_vs_2(xs: list[float]) -> dict[str, float]:
    n = len(xs)
    mean = sum(xs) / n
    var = sum((x - mean) ** 2 for x in xs) / n
    sd = math.sqrt(var)
    ll1 = -0.5 * n * (math.log(2.0 * math.pi * var) + 1.0)
    bic1 = -2.0 * ll1 + 2.0 * math.log(n)

    xs_s = sorted(xs)
    var_floor = (0.05 * sd) ** 2
    init_var = max(var_floor, (0.5 * sd) ** 2)
    log_2pi = math.log(2.0 * math.pi)

    best: tuple[float, float, float, float, float, float] | None = None
    for q1, q2 in GMM_STARTS:
        pi1 = 0.5
        mu1 = quantile_sorted(xs_s, q1)
        mu2 = quantile_sorted(xs_s, q2)
        if abs(mu2 - mu1) < 1e-6 * sd:
            mu1 = mean - 0.5 * sd
            mu2 = mean + 0.5 * sd
        v1 = init_var
        v2 = init_var
        prev_ll = -math.inf
        ll = -math.inf
        for _ in range(200):
            lp1 = math.log(pi1) - 0.5 * (log_2pi + math.log(v1))
            lp2 = math.log(1.0 - pi1) - 0.5 * (log_2pi + math.log(v2))
            inv_2v1 = 0.5 / v1
            inv_2v2 = 0.5 / v2
            ll = 0.0
            s_r1 = 0.0
            s_r2 = 0.0
            s_r1x = 0.0
            s_r2x = 0.0
            s_r1x2 = 0.0
            s_r2x2 = 0.0
            for x in xs:
                a1 = lp1 - (x - mu1) ** 2 * inv_2v1
                a2 = lp2 - (x - mu2) ** 2 * inv_2v2
                if a1 >= a2:
                    m = a1
                    e = math.exp(a2 - a1)
                    log_p = m + math.log1p(e)
                    r1 = 1.0 / (1.0 + e)
                else:
                    m = a2
                    e = math.exp(a1 - a2)
                    log_p = m + math.log1p(e)
                    r1 = e / (1.0 + e)
                r2 = 1.0 - r1
                ll += log_p
                s_r1 += r1
                s_r2 += r2
                s_r1x += r1 * x
                s_r2x += r2 * x
                s_r1x2 += r1 * x * x
                s_r2x2 += r2 * x * x
            if abs(ll - prev_ll) < 1e-9:
                break
            prev_ll = ll
            pi1 = min(1.0 - 1e-6, max(1e-6, s_r1 / n))
            if s_r1 > 1e-9:
                mu1 = s_r1x / s_r1
                v1 = max(var_floor, s_r1x2 / s_r1 - mu1 * mu1)
            if s_r2 > 1e-9:
                mu2 = s_r2x / s_r2
                v2 = max(var_floor, s_r2x2 / s_r2 - mu2 * mu2)
        if best is None or ll > best[0]:
            best = (ll, pi1, mu1, mu2, v1, v2)

    assert best is not None
    ll2, pi1, mu1, mu2, v1, v2 = best
    if mu1 > mu2:
        mu1, mu2 = mu2, mu1
        v1, v2 = v2, v1
        pi1 = 1.0 - pi1
    bic2 = -2.0 * ll2 + 5.0 * math.log(n)
    delta_bic = bic1 - bic2
    ashman_d = math.sqrt(2.0) * abs(mu2 - mu1) / math.sqrt(v1 + v2)
    pi_min = min(pi1, 1.0 - pi1)
    return {
        "mean": mean,
        "sd": sd,
        "ll1": ll1,
        "ll2": ll2,
        "bic1": bic1,
        "bic2": bic2,
        "delta_bic": delta_bic,
        "mu1": mu1,
        "mu2": mu2,
        "sd1": math.sqrt(v1),
        "sd2": math.sqrt(v2),
        "pi1": pi1,
        "pi_min": pi_min,
        "ashman_d": ashman_d,
    }


def sarle_bc(xs: list[float]) -> tuple[float, float, float]:
    n = len(xs)
    mean = sum(xs) / n
    m2 = sum((x - mean) ** 2 for x in xs) / (n - 1)
    s = math.sqrt(m2)
    s3 = sum(((x - mean) / s) ** 3 for x in xs)
    s4 = sum(((x - mean) / s) ** 4 for x in xs)
    g1 = (n / ((n - 1) * (n - 2))) * s3
    c_kurt = 3.0 * ((n - 1) ** 2) / ((n - 2) * (n - 3))
    g2 = (n * (n + 1) / ((n - 1) * (n - 2) * (n - 3))) * s4 - c_kurt
    denom = g2 + c_kurt
    bc = (g1 * g1 + 1.0) / denom
    return bc, g1, g2


def count_kde_modes_binned(xs: list[float], h: float, grid_m: int = 128) -> int:
    n = len(xs)
    mean = sum(xs) / n
    sd = math.sqrt(sum((x - mean) ** 2 for x in xs) / n)
    if sd <= 1e-12:
        return 1
    x_min = min(xs) - 0.5 * sd
    x_max = max(xs) + 0.5 * sd
    dx = (x_max - x_min) / (grid_m - 1)
    counts = [0.0] * grid_m
    inv_dx = 1.0 / dx
    for x in xs:
        u = (x - x_min) * inv_dx
        if u <= 0.0:
            counts[0] += 1.0
        elif u >= grid_m - 1:
            counts[grid_m - 1] += 1.0
        else:
            idx = int(u)
            frac = u - idx
            counts[idx] += 1.0 - frac
            counts[idx + 1] += frac
    rad = min(grid_m - 1, int(math.ceil(4.0 * h / dx)))
    inv_h = dx / h
    ker = [math.exp(-0.5 * (d * inv_h) ** 2) for d in range(rad + 1)]
    dens = [0.0] * grid_m
    for i in range(grid_m):
        c_i = counts[i]
        if c_i == 0.0:
            continue
        dens[i] += c_i * ker[0]
        j_lo = max(0, i - rad)
        j_hi = min(grid_m - 1, i + rad)
        for j in range(j_lo, i):
            dens[j] += c_i * ker[i - j]
        for j in range(i + 1, j_hi + 1):
            dens[j] += c_i * ker[j - i]
    modes = 0
    prev_dir = 0
    for i in range(1, grid_m):
        diff = dens[i] - dens[i - 1]
        if diff > 1e-15:
            prev_dir = 1
        elif diff < -1e-15:
            if prev_dir == 1:
                modes += 1
            prev_dir = -1
    return modes


def silverman_test(xs: list[float], cell_key: str, n_boot: int = 200, grid_m: int = 128) -> dict[str, float | int]:
    n = len(xs)
    mean = sum(xs) / n
    sd = math.sqrt(sum((x - mean) ** 2 for x in xs) / n)
    lo = 0.05 * sd
    hi = 2.0 * sd
    for _ in range(30):
        mid = 0.5 * (lo + hi)
        if count_kde_modes_binned(xs, mid, grid_m) <= 1:
            hi = mid
        else:
            lo = mid
    h_crit = hi
    seed_bytes = hashlib.sha256(f"silverman:20261226:{cell_key}".encode("utf-8")).digest()
    rng = random.Random(int.from_bytes(seed_bytes[:8], "big"))
    scale = 1.0 / math.sqrt(1.0 + (h_crit / sd) ** 2)
    ge2 = 0
    for _ in range(n_boot):
        xb = [
            mean + (xs[rng.randrange(n)] - mean + h_crit * rng.gauss(0.0, 1.0)) * scale
            for _ in range(n)
        ]
        if count_kde_modes_binned(xb, h_crit, grid_m) >= 2:
            ge2 += 1
    p_unimodal = (1 + ge2) / (n_boot + 1)
    return {
        "h_crit": h_crit,
        "h_crit_over_sd": h_crit / sd,
        "boot_ge2": ge2,
        "n_boot": n_boot,
        "p_unimodal": p_unimodal,
    }


def evaluate_sample(xs: list[float], cell_key: str) -> dict[str, Any]:
    gmm = gmm_1_vs_2(xs)
    bc, g1, g2 = sarle_bc(xs)
    silv = silverman_test(xs, cell_key)
    is_bimodal = passes_fit(gmm) and silv["p_unimodal"] < 0.05
    return {
        "n": len(xs),
        "mean": round(gmm["mean"], 6),
        "sd": round(gmm["sd"], 6),
        "delta_bic": round(gmm["delta_bic"], 4),
        "ashman_d": round(gmm["ashman_d"], 4),
        "pi_min": round(gmm["pi_min"], 4),
        "mu1": round(gmm["mu1"], 6),
        "mu2": round(gmm["mu2"], 6),
        "sd1": round(gmm["sd1"], 6),
        "sd2": round(gmm["sd2"], 6),
        "sarle_bc": round(bc, 4),
        "skewness": round(g1, 4),
        "excess_kurtosis": round(g2, 4),
        "h_crit": round(silv["h_crit"], 6),
        "h_crit_over_sd": round(silv["h_crit_over_sd"], 4),
        "boot_ge2": silv["boot_ge2"],
        "p_unimodal": round(silv["p_unimodal"], 6),
        "is_bimodal": is_bimodal,
    }


def analyze_catalogue_cells(rows: list[dict[str, Any]], label_prefix: str) -> dict[str, Any]:
    by_cell_date: dict[tuple[str, str, str], dict[str, list[float]]] = defaultdict(lambda: defaultdict(list))
    for r in rows:
        by_cell_date[(r["catalogue"], r["cohort"], r["coda_type"])][r["iso_date"]].append(r["ln_dur"])

    primary_cells: list[dict[str, Any]] = []
    for (cat, cohort, ctype) in sorted(by_cell_date.keys()):
        date_map = by_cell_date[(cat, cohort, ctype)]
        qual_dates = {d: vals for d, vals in date_map.items() if len(vals) >= 3}
        n_total = sum(len(v) for v in qual_dates.values())
        if len(qual_dates) < 5 or n_total < 50:
            continue
        raw_vals: list[float] = []
        dem_vals: list[float] = []
        date_means_expanded: list[float] = []
        for d in sorted(qual_dates.keys()):
            vals = qual_dates[d]
            dm = sum(vals) / len(vals)
            for v in vals:
                raw_vals.append(v)
                dem_vals.append(v - dm)
                date_means_expanded.append(dm)
        raw_mean = sum(raw_vals) / len(raw_vals)
        var_total = sum((v - raw_mean) ** 2 for v in raw_vals) / len(raw_vals)
        var_between = sum((dm - raw_mean) ** 2 for dm in date_means_expanded) / len(raw_vals)
        r2_date = (var_between / var_total) if var_total > 1e-12 else 0.0

        dem_key = f"{label_prefix}:DEM:{cat}:{cohort}:{ctype}"
        raw_key = f"{label_prefix}:RAW:{cat}:{cohort}:{ctype}"
        dem_res = evaluate_sample(dem_vals, dem_key)
        raw_res = evaluate_sample(raw_vals, raw_key)
        primary_cells.append(
            {
                "catalogue": cat,
                "cohort": cohort,
                "coda_type": ctype,
                "n_calls": n_total,
                "n_dates": len(qual_dates),
                "r2_date": round(r2_date, 4),
                "within_date_demeaned": dem_res,
                "pooled_raw": raw_res,
            }
        )

    single_date_cells: list[dict[str, Any]] = []
    for (cat, cohort, ctype) in sorted(by_cell_date.keys()):
        date_map = by_cell_date[(cat, cohort, ctype)]
        for d in sorted(date_map.keys()):
            vals = date_map[d]
            if len(vals) < 30:
                continue
            sd_key = f"{label_prefix}:SD:{cat}:{cohort}:{ctype}:{d}"
            sd_res = evaluate_sample(vals, sd_key)
            single_date_cells.append(
                {
                    "catalogue": cat,
                    "cohort": cohort,
                    "coda_type": ctype,
                    "iso_date": d,
                    "n_calls": len(vals),
                    "metrics": sd_res,
                }
            )

    k_primary = len(primary_cells)
    k_bi_dem = sum(1 for c in primary_cells if c["within_date_demeaned"]["is_bimodal"])
    k_bi_raw = sum(1 for c in primary_cells if c["pooled_raw"]["is_bimodal"])
    k_sd = len(single_date_cells)
    k_bi_sd = sum(1 for c in single_date_cells if c["metrics"]["is_bimodal"])

    return {
        "n_primary_cells": k_primary,
        "n_bimodal_demeaned": k_bi_dem,
        "frac_bimodal_demeaned": round(k_bi_dem / k_primary, 4) if k_primary else 0.0,
        "n_bimodal_pooled_raw": k_bi_raw,
        "frac_bimodal_pooled_raw": round(k_bi_raw / k_primary, 4) if k_primary else 0.0,
        "n_single_date_cells": k_sd,
        "n_bimodal_single_date": k_bi_sd,
        "frac_bimodal_single_date": round(k_bi_sd / k_sd, 4) if k_sd else 0.0,
        "primary_cells": primary_cells,
        "single_date_cells": single_date_cells,
    }


def filter_s02_timing_guards(s02_rows: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, int]]:
    post1993 = [r for r in s02_rows if r["year"] >= 1994]
    by_dc: dict[tuple[str, str], list[float]] = defaultdict(list)
    for r in s02_rows:
        by_dc[(r["iso_date"], r["cohort"])].extend(r["icis"])
    coarse_dates: set[tuple[str, str]] = set()
    for dc, icis in by_dc.items():
        n_10ms = sum(1 for x in icis if abs(x * 100.0 - round(x * 100.0)) < 1e-4)
        if icis and (n_10ms / len(icis)) >= 0.50:
            coarse_dates.add(dc)
    fine_grid = [r for r in post1993 if (r["iso_date"], r["cohort"]) not in coarse_dates]
    guard_stats = {
        "s02_all_rows": len(s02_rows),
        "s02_post1993_rows": len(post1993),
        "s02_coarse_date_cohort_pairs": len(coarse_dates),
        "s02_fine_grid_rows": len(fine_grid),
    }
    return post1993, fine_grid, guard_stats


# ---- Added after scoring, on review. Not in the plan. ----


def passes_fit(m: dict[str, Any]) -> bool:
    return m["delta_bic"] >= 10.0 and m["ashman_d"] >= 2.0 and m["pi_min"] >= 0.10


def is_bimodal_fast(xs: list[float], key: str) -> bool:
    """Same rule as evaluate_sample; skips the bootstrap when the fit already fails."""
    return passes_fit(gmm_1_vs_2(xs)) and silverman_test(xs, key)["p_unimodal"] < 0.05


def is_coarse_1992_93(r: dict[str, Any]) -> bool:
    """June 1992 to April 1993 with every gap on a 5 ms step (draft PR #3399)."""
    return "1992-06-01" <= r["iso_date"] <= "1993-04-30" and all(
        abs(x * 1000.0 - 5.0 * round(x * 200.0)) <= 0.051 for x in r["icis"]
    )


MIXES = {"0.5": (0.5, 0.5), "0.2 to 0.8": (0.2, 0.8), "0 to 1": (0.0, 1.0)}


def plant_two_modes(sizes: list[int], d: float, mix: str, key: str) -> list[list[float]]:
    """Two normal modes of equal width, d widths apart. The share of the slow mode is
    drawn anew for each date, evenly within the range MIXES[mix]."""
    rng = random.Random(int.from_bytes(hashlib.sha256(f"planted:{key}".encode("utf-8")).digest()[:8], "big"))
    days = []
    for n in sizes:
        w = rng.uniform(*MIXES[mix])
        days.append([(d if rng.random() < w else 0.0) + rng.gauss(0.0, 1.0) for _ in range(n)])
    return days


def demean(days: list[list[float]]) -> list[float]:
    return [v - sum(day) / len(day) for day in days for v in day]


def added_after_scoring(rows: list[dict[str, Any]], results: dict[str, Any]) -> dict[str, Any]:
    prim = results["primary_cells"]
    single = results["single_date_cells"]
    dates: dict[tuple[str, str, str], dict[str, list[float]]] = defaultdict(lambda: defaultdict(list))
    fine: dict[tuple[str, str, str], dict[str, list[float]]] = defaultdict(lambda: defaultdict(list))
    whales: dict[tuple[str, str], list[float]] = defaultdict(list)
    for r in rows:
        k = (r["catalogue"], r["cohort"], r["coda_type"])
        dates[k][r["iso_date"]].append(r["ln_dur"])
        if r["catalogue"] == "S02" and not is_coarse_1992_93(r):
            fine[k][r["iso_date"]].append(r["ln_dur"])
        if k == ("S01", "EC1", "1+1+3") and r["idn"] not in ("", "0", "NA", "#N/A"):
            whales[(r["iso_date"], r["idn"])].append(r["ln_dur"])

    # 1. One whale on one date
    by_whale = [
        {"iso_date": d, "idn": w, "n_calls": len(v), "metrics": evaluate_sample(v, f"WHALE:{d}:{w}")}
        for (d, w), v in sorted(whales.items())
        if len(v) >= 30
    ]

    # 2. Other bootstrap seeds for the single-date count. Only cells that pass the fit can pass at all.
    seed_counts = [0] * 20
    p4000 = []
    for c in single:
        if not passes_fit(c["metrics"]):
            continue
        k = (c["catalogue"], c["cohort"], c["coda_type"])
        xs = dates[k][c["iso_date"]]
        key = "PRIMARY:SD:" + ":".join(k) + ":" + c["iso_date"]
        for j in range(20):
            seed_counts[j] += silverman_test(xs, f"{key}:seed{j + 1}")["p_unimodal"] < 0.05
        p = silverman_test(xs, f"{key}:B4000", n_boot=4000)["p_unimodal"]
        p4000.append({"cell": ":".join(k), "iso_date": c["iso_date"], "p_unimodal": round(p, 6)})

    # 3. S02 single dates without the coarse rows of June 1992 to April 1993
    saved = {(c["cohort"], c["coda_type"], c["iso_date"]): c for c in single if c["catalogue"] == "S02"}
    n_fine = n_fine_bi = 0
    for k, dm in fine.items():
        for d, v in dm.items():
            if len(v) < 30:
                continue
            n_fine += 1
            c = saved[(k[1], k[2], d)]
            n_fine_bi += (
                c["metrics"]["is_bimodal"]
                if len(v) == c["n_calls"]
                else is_bimodal_fast(v, "PRIMARY:SD:" + ":".join(k) + ":" + d)
            )

    # 4. Two planted modes in cells of the real size
    planted = []
    for d in (3.0, 4.0):
        for mix in MIXES:
            tag = f"D{d:g}:{mix}"
            n_dem = n_sd = 0
            for c in prim:
                k = (c["catalogue"], c["cohort"], c["coda_type"])
                sizes = [len(dates[k][x]) for x in sorted(dates[k]) if len(dates[k][x]) >= 3]
                key = f"{tag}:DEM:" + ":".join(k)
                n_dem += is_bimodal_fast(demean(plant_two_modes(sizes, d, mix, key)), key)
            for c in single:
                key = f"{tag}:SD:" + ":".join((c["catalogue"], c["cohort"], c["coda_type"], c["iso_date"]))
                n_sd += is_bimodal_fast(plant_two_modes([c["n_calls"]], d, mix, key)[0], key)
            planted.append({"d": d, "mix": mix, "demeaned": n_dem, "single_date": n_sd})

    # 5. The same for the date sizes of EC1 1+1+3, two modes 5 widths apart, four draws
    k = ("S01", "EC1", "1+1+3")
    sizes = [len(dates[k][x]) for x in sorted(dates[k]) if len(dates[k][x]) >= 3]
    draws = []
    for mix, j in [(mix, j) for mix in MIXES for j in range(4)]:
        key = f"D5:EC1:1+1+3:{mix}:{j}"
        days = plant_two_modes(sizes, 5.0, mix, key)
        draws.append(
            {
                "mix": mix,
                "demeaned": is_bimodal_fast(demean(days), key + ":DEM"),
                "pooled_raw": is_bimodal_fast([v for day in days for v in day], key + ":RAW"),
                "single_date": sum(is_bimodal_fast(v, f"{key}:SD{i}") for i, v in enumerate(days) if len(v) >= 30),
            }
        )

    return {
        "by_whale_ec1_113": by_whale,
        "seed_counts_single_date": seed_counts,
        "p_4000_resamples": p4000,
        "s02_without_coarse_rows": {"n_single_date_cells": n_fine, "n_bimodal_single_date": n_fine_bi},
        "planted_two_modes": planted,
        "planted_ec1_113": {"n_single_date_cells": sum(n >= 30 for n in sizes), "draws": draws},
    }


def determine_verdict(
    overall: dict[str, Any],
    per_ocean: dict[str, dict[str, Any]],
    s02_fine_grid: dict[str, Any],
) -> tuple[str, str]:
    k = overall["n_primary_cells"]
    k_bi_dem = overall["n_bimodal_demeaned"]
    frac_dem = (k_bi_dem / k) if k else 0.0
    k_sd = overall["n_single_date_cells"]
    k_bi_sd = overall["n_bimodal_single_date"]
    frac_sd = (k_bi_sd / k_sd) if k_sd else 0.0
    oc_bi = sum(1 for oc in ("S02", "S782M", "S01") if per_ocean[oc]["n_bimodal_demeaned"] >= 1)
    fine_ok = (
        s02_fine_grid["n_bimodal_demeaned"] >= 1
        or (per_ocean["S782M"]["n_bimodal_demeaned"] >= 1 and per_ocean["S01"]["n_bimodal_demeaned"] >= 1)
    )
    if frac_dem >= 0.25 and oc_bi >= 2 and frac_sd >= 0.15 and fine_ok:
        return "DISCRETE_SUBMODES", "theories/current/within-type-tempo-bimodality.md"
    if frac_dem < 0.10 and frac_sd < 0.10:
        return "UNIMODAL_RUBATO", "theories/failed/within-type-tempo-bimodality.md"
    dest = (
        "theories/current/within-type-tempo-bimodality.md"
        if frac_dem >= 0.15
        else "theories/failed/within-type-tempo-bimodality.md"
    )
    return "HETEROGENEOUS_OR_DATE_ARTIFACT", dest


def resolve_default_root() -> Path:
    env = os.environ.get("WHALES_INPUTS_DIR")
    if env:
        return Path(env)
    for cand in (Path("../whales2human-inputs"), Path("../../whales2human-inputs")):
        if cand.exists():
            return cand
    return Path("../whales2human-inputs")


def main() -> None:
    default_root = resolve_default_root()
    ap = argparse.ArgumentParser(description="Score within-type tempo bimodality across S02, S782M, and S01.")
    ap.add_argument("--s02", type=Path, default=default_root / "S02/pacific_coda_data.csv")
    ap.add_argument("--s782m", type=Path, default=default_root / "S782M/data_MedSpermWhales_AnalysedCodas.csv")
    ap.add_argument("--s01", type=Path, default=default_root / "S01/DominicaCodas.csv")
    ap.add_argument(
        "--out",
        type=Path,
        default=Path("experiments/within-type-tempo-bimodality/results.json"),
    )
    ap.add_argument(
        "--added-only",
        action="store_true",
        help="keep the planned results in --out and redo only the checks added after scoring",
    )
    args = ap.parse_args()

    s02_rows, s02_stats = load_s02(args.s02)
    s782m_rows, s782m_stats = load_s782m(args.s782m)
    s01_rows, s01_stats = load_s01(args.s01)

    if args.added_only:
        results = json.loads(args.out.read_text(encoding="utf-8"))
        results["added_after_scoring"] = added_after_scoring(s02_rows + s782m_rows + s01_rows, results)
        args.out.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(results["added_after_scoring"], indent=2))
        return

    per_ocean = {
        "S02": analyze_catalogue_cells(s02_rows, "PRIMARY"),
        "S782M": analyze_catalogue_cells(s782m_rows, "PRIMARY"),
        "S01": analyze_catalogue_cells(s01_rows, "PRIMARY"),
    }

    all_primary_cells = (
        per_ocean["S02"]["primary_cells"]
        + per_ocean["S782M"]["primary_cells"]
        + per_ocean["S01"]["primary_cells"]
    )
    all_sd_cells = (
        per_ocean["S02"]["single_date_cells"]
        + per_ocean["S782M"]["single_date_cells"]
        + per_ocean["S01"]["single_date_cells"]
    )

    k_tot = len(all_primary_cells)
    k_bi_dem = sum(1 for c in all_primary_cells if c["within_date_demeaned"]["is_bimodal"])
    k_bi_raw = sum(1 for c in all_primary_cells if c["pooled_raw"]["is_bimodal"])
    k_sd_tot = len(all_sd_cells)
    k_bi_sd = sum(1 for c in all_sd_cells if c["metrics"]["is_bimodal"])
    oc_bi = sum(1 for oc in ("S02", "S782M", "S01") if per_ocean[oc]["n_bimodal_demeaned"] >= 1)

    overall = {
        "n_primary_cells": k_tot,
        "n_bimodal_demeaned": k_bi_dem,
        "frac_bimodal_demeaned": round(k_bi_dem / k_tot, 4) if k_tot else 0.0,
        "n_bimodal_pooled_raw": k_bi_raw,
        "frac_bimodal_pooled_raw": round(k_bi_raw / k_tot, 4) if k_tot else 0.0,
        "oceans_with_bimodal_demeaned": oc_bi,
        "n_single_date_cells": k_sd_tot,
        "n_bimodal_single_date": k_bi_sd,
        "frac_bimodal_single_date": round(k_bi_sd / k_sd_tot, 4) if k_sd_tot else 0.0,
        "median_r2_date": round(quantile_sorted(sorted(c["r2_date"] for c in all_primary_cells), 0.5), 4)
        if all_primary_cells
        else 0.0,
        "median_delta_bic_demeaned": round(
            quantile_sorted(sorted(c["within_date_demeaned"]["delta_bic"] for c in all_primary_cells), 0.5), 4
        )
        if all_primary_cells
        else 0.0,
        "median_delta_bic_pooled_raw": round(
            quantile_sorted(sorted(c["pooled_raw"]["delta_bic"] for c in all_primary_cells), 0.5), 4
        )
        if all_primary_cells
        else 0.0,
        "median_sarle_bc_demeaned": round(
            quantile_sorted(sorted(c["within_date_demeaned"]["sarle_bc"] for c in all_primary_cells), 0.5), 4
        )
        if all_primary_cells
        else 0.0,
        "median_sarle_bc_pooled_raw": round(
            quantile_sorted(sorted(c["pooled_raw"]["sarle_bc"] for c in all_primary_cells), 0.5), 4
        )
        if all_primary_cells
        else 0.0,
    }

    s02_post1993_rows, s02_fine_grid_rows, s02_guard_stats = filter_s02_timing_guards(s02_rows)
    s02_post1993_res = analyze_catalogue_cells(s02_post1993_rows, "S02_POST1993")
    s02_fine_grid_res = analyze_catalogue_cells(s02_fine_grid_rows, "S02_FINE_GRID")

    verdict, destination = determine_verdict(overall, per_ocean, s02_fine_grid_res)

    results = {
        "experiment": "within-type-tempo-bimodality",
        "plan_commit": "cacf679c8",
        "inputs_sha256": EXPECTED_SHA256,
        "hygiene_stats": {
            "S02": s02_stats,
            "S782M": s782m_stats,
            "S01": s01_stats,
        },
        "verdict": verdict,
        "destination": destination,
        "overall": overall,
        "per_ocean": {
            oc: {k: v for k, v in per_ocean[oc].items() if k not in ("primary_cells", "single_date_cells")}
            for oc in ("S02", "S782M", "S01")
        },
        "s02_timing_guards": {
            "stats": s02_guard_stats,
            "S02_POST1993": {
                k: v for k, v in s02_post1993_res.items() if k not in ("primary_cells", "single_date_cells")
            },
            "S02_FINE_GRID": {
                k: v for k, v in s02_fine_grid_res.items() if k not in ("primary_cells", "single_date_cells")
            },
        },
        "primary_cells": all_primary_cells,
        "single_date_cells": all_sd_cells,
    }
    results["added_after_scoring"] = added_after_scoring(s02_rows + s782m_rows + s01_rows, results)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(f"VERDICT: {verdict} -> {destination}")
    print(json.dumps({"overall": overall, "per_ocean": results["per_ocean"], "s02_timing_guards": {
        "stats": s02_guard_stats,
        "S02_POST1993": results["s02_timing_guards"]["S02_POST1993"],
        "S02_FINE_GRID": results["s02_timing_guards"]["S02_FINE_GRID"],
    }}, indent=2))


if __name__ == "__main__":
    main()
