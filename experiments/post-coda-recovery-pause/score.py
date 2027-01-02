#!/usr/bin/env python3
"""Score post-coda recovery pause vs. preceding coda duration and click count.

Standard library only (Python 3.11+). Implements the pre-registered plan in
experiments/post-coda-recovery-pause/plan.md verbatim.
"""
from __future__ import annotations

import argparse
import collections
import csv
import datetime
import hashlib
import json
import math
import os
import random
import statistics
import sys
from pathlib import Path
from typing import Any

FROZEN_PLAN_COMMIT = "c7031ea9fcf175e484f519ee2a06e0f5f920c1f4"

EXPECTED_SHA256 = {
    "S19A/dswp-2014-2016-retagged-maor-2025.csv": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "S01/sperm-whale-dialogues.csv": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
}

HEBREW_MONTHS = {
    "ינואר": "01",
    "פברואר": "02",
    "מרץ": "03",
    "אפריל": "04",
    "אפר": "04",
    "מאי": "05",
    "יוני": "06",
    "יולי": "07",
    "אוגוסט": "08",
    "ספטמבר": "09",
    "אוקטובר": "10",
    "נובמבר": "11",
    "דצמבר": "12",
}

MAX_GAP_PRIMARY_S = 20.0
MAX_GAP_10S = 10.0
MIN_STRATUM_N = 2
N_BOOT = 2000
N_PERM = 2000
BOOT_SEED = 20270102
PERM_SEED = 20270103
SW106A_CUTOFF_S = 30625.0
SW133A_CLOCK_OFFSET_S = 7446.3355

S01_MULTI_CONV_RECS = frozenset({"sw061b002", "sw061b003", "sw061b004", "sw100b003"})
S01_FAULT_LINES = frozenset({
    52, 129,  # dialogue-lost-clicks
    110, 471, 556, 1085, 1408, 1671, 1672, 1685, 2641, 2744, 3219,  # s01-click-twice
    3514,  # dialogue-extra-gap
})


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def normalize_date(raw: str) -> str:
    s = raw.strip()
    for heb, num in HEBREW_MONTHS.items():
        s = s.replace(heb, num)
    s = s.replace("/", "-")
    parts = s.split("-")
    if len(parts) != 3:
        raise ValueError(f"Unparseable date string: {raw!r}")
    if len(parts[0]) == 4:
        yyyy, mm, dd = parts
    elif len(parts[2]) == 4:
        dd, mm, yyyy = parts
    else:
        raise ValueError(f"Ambiguous date format: {raw!r}")
    iso = f"{int(yyyy):04d}-{int(mm):02d}-{int(dd):02d}"
    datetime.date.fromisoformat(iso)
    return iso


def parse_float(val: Any) -> float | None:
    if val is None:
        return None
    s = str(val).strip()
    if not s:
        return None
    try:
        x = float(s)
    except ValueError:
        return None
    return x if math.isfinite(x) else None


def parse_int_clicks(val: Any) -> int | None:
    x = parse_float(val)
    if x is None or x != int(x):
        return None
    n = int(x)
    return n if n >= 2 else None


def is_classified_ctype(raw: str | None) -> tuple[bool, str]:
    ct = (raw or "").strip()
    low = ct.lower()
    if low in {"", "noise", "-noise", "i", "na", "#n/a"} or low.endswith("-noise"):
        return False, ""
    return True, ct


def load_coda_pairs(pairs_path: Path) -> dict[str, list[dict[str, Any]]]:
    by_table: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)
    with pairs_path.open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            ctw = int(r["click_twice"]) if (r.get("click_twice") or "").strip() else 0
            line = int(r["line"])
            other_line = int(r["other_line"])
            behind = ctw if ctw else max(line, other_line)
            by_table[r["table"]].append({
                "line": line,
                "other_line": other_line,
                "behind": behind,
                "tag": r["tag"],
                "other_tag": r["other_tag"],
            })
    return by_table


def load_s19a_fault_lines(rows_path: Path) -> set[int]:
    lines: set[int] = set()
    with rows_path.open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            lines.add(int(r["line"]))
    return lines


def percentile_linear(sorted_vals: list[float], p: float) -> float:
    n = len(sorted_vals)
    if n == 0:
        return 0.0
    if n == 1:
        return sorted_vals[0]
    idx = p * (n - 1)
    lo = int(math.floor(idx))
    hi = int(math.ceil(idx))
    frac = idx - lo
    return sorted_vals[lo] * (1.0 - frac) + sorted_vals[hi] * frac


def solve_3x3(A: list[list[float]], b: list[float]) -> list[float] | None:
    """Gaussian elimination with partial pivoting for a 3x3 linear system."""
    m = [row[:] + [rhs] for row, rhs in zip(A, b)]
    n = len(b)
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(m[r][col]))
        if abs(m[piv][col]) <= 1e-12:
            return None
        m[col], m[piv] = m[piv], m[col]
        div = m[col][col]
        for j in range(col, n + 1):
            m[col][j] /= div
        for r in range(n):
            if r != col and m[r][col] != 0.0:
                fac = m[r][col]
                for j in range(col, n + 1):
                    m[r][j] -= fac * m[col][j]
    return [m[i][n] for i in range(n)]


def fit_2d_stats(sxx: float, sgg: float, sxg: float, sxy: float, sgy: float) -> tuple[float, float, float, bool]:
    """Return (beta, beta_prev, beta_prev0, ok)."""
    beta_prev0 = (sgy / sgg) if sgg > 1e-12 else 0.0
    det = sxx * sgg - sxg * sxg
    if det <= 1e-12:
        return 0.0, 0.0, beta_prev0, False
    beta = (sgg * sxy - sxg * sgy) / det
    beta_prev = (sxx * sgy - sxg * sxy) / det
    return beta, beta_prev, beta_prev0, True


def analyze_fe_2d(
    records: list[dict[str, Any]],
    x_key: str,
    stratum_fn: Any,
    use_prev_control: bool = True,
    n_boot: int = N_BOOT,
    n_perm: int = N_PERM,
) -> dict[str, Any]:
    """Run FE-OLS, date-cluster bootstrap, Freedman-Lane permutation, and LODO."""
    strata_raw: dict[tuple[Any, ...], list[dict[str, Any]]] = collections.defaultdict(list)
    for rec in records:
        sk = stratum_fn(rec)
        if sk is not None:
            strata_raw[sk].append(rec)

    retained_strata: dict[tuple[Any, ...], list[tuple[float, float, float, str]]] = {}
    date_stats: dict[str, list[float]] = collections.defaultdict(lambda: [0.0, 0.0, 0.0, 0.0, 0.0, 0.0])
    # [sxx, sgg, sxg, sxy, sgy, syy]
    n_obs = 0
    n_dropped_singleton = 0

    for sk in sorted(strata_raw):
        grp = strata_raw[sk]
        if len(grp) < MIN_STRATUM_N:
            n_dropped_singleton += len(grp)
            continue
        m_y = sum(r["y"] for r in grp) / len(grp)
        m_x = sum(r[x_key] for r in grp) / len(grp)
        m_g = (sum(r["g_prev"] for r in grp) / len(grp)) if use_prev_control else 0.0

        dem: list[tuple[float, float, float, str]] = []
        sxx = sgg = sxg = sxy = sgy = syy = 0.0
        for r in grp:
            dy = r["y"] - m_y
            dx = r[x_key] - m_x
            dg = (r["g_prev"] - m_g) if use_prev_control else 0.0
            dem.append((dy, dx, dg, r["date"]))
            sxx += dx * dx
            sgg += dg * dg
            sxg += dx * dg
            sxy += dx * dy
            sgy += dg * dy
            syy += dy * dy
            ds = date_stats[r["date"]]
            ds[0] += dx * dx
            ds[1] += dg * dg
            ds[2] += dx * dg
            ds[3] += dx * dy
            ds[4] += dg * dy
            ds[5] += dy * dy
        retained_strata[sk] = dem
        n_obs += len(grp)

    dates = sorted(date_stats.keys())
    if n_obs < 4 or not dates:
        return {
            "n_obs": n_obs,
            "n_dropped_singleton": n_dropped_singleton,
            "n_strata": len(retained_strata),
            "n_dates": len(dates),
            "degenerate": True,
            "beta": 0.0,
            "beta_prev": 0.0,
            "beta_prev0": 0.0,
            "r2_within_m0": 0.0,
            "r2_within_m1": 0.0,
            "partial_r2": 0.0,
            "ci95": [0.0, 0.0],
            "boot_valid": 0,
            "p_perm_pos": 1.0,
            "p_perm_two": 1.0,
            "lodo": {
                "pooled_mse0": 0.0,
                "pooled_mse1": 0.0,
                "pooled_delta_mse": 0.0,
                "date_mean_delta_mse": 0.0,
                "dates_won": 0,
                "n_dates": len(dates),
                "beta_min": 0.0,
                "beta_max": 0.0,
                "sign_preserved_pos": False,
                "per_date": [],
            },
        }

    tot_sxx = sum(v[0] for v in date_stats.values())
    tot_sgg = sum(v[1] for v in date_stats.values())
    tot_sxg = sum(v[2] for v in date_stats.values())
    tot_sxy = sum(v[3] for v in date_stats.values())
    tot_sgy = sum(v[4] for v in date_stats.values())
    tot_syy = sum(v[5] for v in date_stats.values())

    if use_prev_control:
        beta, beta_prev, beta_prev0, ok = fit_2d_stats(tot_sxx, tot_sgg, tot_sxg, tot_sxy, tot_sgy)
    else:
        beta_prev, beta_prev0 = 0.0, 0.0
        ok = tot_sxx > 1e-12
        beta = (tot_sxy / tot_sxx) if ok else 0.0

    sse0 = tot_syy - 2.0 * beta_prev0 * tot_sgy + (beta_prev0 ** 2) * tot_sgg
    sse1 = (
        tot_syy
        - 2.0 * beta * tot_sxy
        - 2.0 * beta_prev * tot_sgy
        + (beta ** 2) * tot_sxx
        + 2.0 * beta * beta_prev * tot_sxg
        + (beta_prev ** 2) * tot_sgg
    )
    r2_m0 = (1.0 - sse0 / tot_syy) if tot_syy > 1e-12 else 0.0
    r2_m1 = (1.0 - sse1 / tot_syy) if tot_syy > 1e-12 else 0.0
    partial_r2 = ((sse0 - sse1) / sse0) if sse0 > 1e-12 else 0.0

    # Date-cluster refit bootstrap
    rng_boot = random.Random(BOOT_SEED)
    boot_betas: list[float] = []
    n_d = len(dates)
    for _ in range(n_boot):
        sampled = [rng_boot.choice(dates) for _ in range(n_d)]
        b_sxx = b_sgg = b_sxg = b_sxy = b_sgy = 0.0
        for d in sampled:
            ds = date_stats[d]
            b_sxx += ds[0]
            b_sgg += ds[1]
            b_sxg += ds[2]
            b_sxy += ds[3]
            b_sgy += ds[4]
        if use_prev_control:
            b_beta, _, _, b_ok = fit_2d_stats(b_sxx, b_sgg, b_sxg, b_sxy, b_sgy)
        else:
            b_ok = b_sxx > 1e-12
            b_beta = (b_sxy / b_sxx) if b_ok else 0.0
        if b_ok:
            boot_betas.append(b_beta)

    boot_betas.sort()
    ci95 = [
        percentile_linear(boot_betas, 0.025),
        percentile_linear(boot_betas, 0.975),
    ]

    # Freedman-Lane within-session residual permutation
    rng_perm = random.Random(PERM_SEED)
    strata_keys = sorted(retained_strata.keys())
    # Precompute y_hat0 and e0 per stratum
    perm_prep: list[tuple[list[float], list[float], list[float], list[float]]] = []
    for sk in strata_keys:
        dem = retained_strata[sk]
        dx_list = [t[1] for t in dem]
        dg_list = [t[2] for t in dem]
        yhat0_list = [beta_prev0 * dg for dg in dg_list]
        e0_list = [t[0] - yhat0 for t, yhat0 in zip(dem, yhat0_list)]
        perm_prep.append((dx_list, dg_list, yhat0_list, e0_list))

    # Constant base cross-products from y_hat0
    base_sxy = beta_prev0 * tot_sxg
    base_sgy = beta_prev0 * tot_sgg

    ge_pos = 0
    ge_two = 0
    abs_obs = abs(beta)
    det = tot_sxx * tot_sgg - tot_sxg * tot_sxg
    for _ in range(n_perm):
        e_sxy = 0.0
        e_sgy = 0.0
        for dx_list, dg_list, _, e0_list in perm_prep:
            e_shuf = e0_list[:]
            rng_perm.shuffle(e_shuf)
            for dx, dg, es in zip(dx_list, dg_list, e_shuf):
                e_sxy += dx * es
                e_sgy += dg * es
        p_sxy = base_sxy + e_sxy
        p_sgy = base_sgy + e_sgy
        if use_prev_control:
            p_beta = (tot_sgg * p_sxy - tot_sxg * p_sgy) / det if det > 1e-12 else 0.0
        else:
            p_beta = (p_sxy / tot_sxx) if tot_sxx > 1e-12 else 0.0
        if p_beta >= beta:
            ge_pos += 1
        if abs(p_beta) >= abs_obs:
            ge_two += 1

    p_perm_pos = (1.0 + ge_pos) / (n_perm + 1)
    p_perm_two = (1.0 + ge_two) / (n_perm + 1)

    # Leave-One-Date-Out (LODO)
    obs_by_date: dict[str, list[tuple[float, float, float]]] = collections.defaultdict(list)
    for sk in strata_keys:
        for dy, dx, dg, dt in retained_strata[sk]:
            obs_by_date[dt].append((dy, dx, dg))

    lodo_per_date: list[dict[str, Any]] = []
    tot_lodo_sse0 = 0.0
    tot_lodo_sse1 = 0.0
    tot_lodo_n = 0
    lodo_betas: list[float] = []

    if len(dates) >= 2:
        for d in dates:
            ds = date_stats[d]
            tr_sxx = tot_sxx - ds[0]
            tr_sgg = tot_sgg - ds[1]
            tr_sxg = tot_sxg - ds[2]
            tr_sxy = tot_sxy - ds[3]
            tr_sgy = tot_sgy - ds[4]
            if use_prev_control:
                b_d, bp_d, bp0_d, ok_d = fit_2d_stats(tr_sxx, tr_sgg, tr_sxg, tr_sxy, tr_sgy)
            else:
                bp_d, bp0_d = 0.0, 0.0
                ok_d = tr_sxx > 1e-12
                b_d = (tr_sxy / tr_sxx) if ok_d else 0.0
            lodo_betas.append(b_d)
            d_obs = obs_by_date[d]
            d_sse0 = sum((dy - bp0_d * dg) ** 2 for dy, _, dg in d_obs)
            d_sse1 = sum((dy - b_d * dx - bp_d * dg) ** 2 for dy, dx, dg in d_obs)
            d_n = len(d_obs)
            d_mse0 = d_sse0 / d_n
            d_mse1 = d_sse1 / d_n
            tot_lodo_sse0 += d_sse0
            tot_lodo_sse1 += d_sse1
            tot_lodo_n += d_n
            lodo_per_date.append({
                "date": d,
                "n_obs": d_n,
                "beta_train": b_d,
                "mse0": d_mse0,
                "mse1": d_mse1,
                "delta_mse": d_mse0 - d_mse1,
            })

    pooled_mse0 = (tot_lodo_sse0 / tot_lodo_n) if tot_lodo_n > 0 else 0.0
    pooled_mse1 = (tot_lodo_sse1 / tot_lodo_n) if tot_lodo_n > 0 else 0.0
    pooled_delta_mse = pooled_mse0 - pooled_mse1
    date_mean_delta_mse = (
        sum(x["delta_mse"] for x in lodo_per_date) / len(lodo_per_date)
        if lodo_per_date else 0.0
    )
    dates_won = sum(1 for x in lodo_per_date if x["delta_mse"] > 0.0)

    return {
        "n_obs": n_obs,
        "n_dropped_singleton": n_dropped_singleton,
        "n_strata": len(retained_strata),
        "n_dates": len(dates),
        "degenerate": not ok,
        "beta": beta,
        "beta_prev": beta_prev,
        "beta_prev0": beta_prev0,
        "r2_within_m0": r2_m0,
        "r2_within_m1": r2_m1,
        "partial_r2": partial_r2,
        "ci95": ci95,
        "boot_valid": len(boot_betas),
        "p_perm_pos": p_perm_pos,
        "p_perm_two": p_perm_two,
        "lodo": {
            "pooled_mse0": pooled_mse0,
            "pooled_mse1": pooled_mse1,
            "pooled_delta_mse": pooled_delta_mse,
            "date_mean_delta_mse": date_mean_delta_mse,
            "dates_won": dates_won,
            "n_dates": len(lodo_per_date),
            "beta_min": min(lodo_betas) if lodo_betas else 0.0,
            "beta_max": max(lodo_betas) if lodo_betas else 0.0,
            "sign_preserved_pos": bool(lodo_betas) and all(b > 0.0 for b in lodo_betas),
            "per_date": lodo_per_date,
        },
    }


def analyze_fe_joint_3d(
    records: list[dict[str, Any]],
    stratum_fn: Any,
    n_boot: int = N_BOOT,
) -> dict[str, Any]:
    """Diagnostic 3D FE-OLS: y ~ beta_dur*ln(Dur) + beta_clk*nClicks + beta_prev*ln(gap_before)."""
    strata_raw: dict[tuple[Any, ...], list[dict[str, Any]]] = collections.defaultdict(list)
    for rec in records:
        sk = stratum_fn(rec)
        if sk is not None:
            strata_raw[sk].append(rec)

    # Per-date 3x3 normal matrix & RHS
    date_mat: dict[str, list[float]] = collections.defaultdict(lambda: [0.0] * 10)
    # [s11, s12, s13, s22, s23, s33, s1y, s2y, s3y, syy]
    n_obs = 0
    n_strata = 0
    for sk in sorted(strata_raw):
        grp = strata_raw[sk]
        if len(grp) < MIN_STRATUM_N:
            continue
        n_strata += 1
        n_obs += len(grp)
        my = sum(r["y"] for r in grp) / len(grp)
        m1 = sum(r["x_dur"] for r in grp) / len(grp)
        m2 = sum(r["x_clk"] for r in grp) / len(grp)
        m3 = sum(r["g_prev"] for r in grp) / len(grp)
        for r in grp:
            dy = r["y"] - my
            d1 = r["x_dur"] - m1
            d2 = r["x_clk"] - m2
            d3 = r["g_prev"] - m3
            dm = date_mat[r["date"]]
            dm[0] += d1 * d1
            dm[1] += d1 * d2
            dm[2] += d1 * d3
            dm[3] += d2 * d2
            dm[4] += d2 * d3
            dm[5] += d3 * d3
            dm[6] += d1 * dy
            dm[7] += d2 * dy
            dm[8] += d3 * dy
            dm[9] += dy * dy

    dates = sorted(date_mat.keys())
    if n_obs < 5 or not dates:
        return {"n_obs": n_obs, "n_strata": n_strata, "n_dates": len(dates), "degenerate": True}

    tot = [sum(v[i] for v in date_mat.values()) for i in range(10)]
    A = [[tot[0], tot[1], tot[2]], [tot[1], tot[3], tot[4]], [tot[2], tot[4], tot[5]]]
    b = [tot[6], tot[7], tot[8]]
    sol = solve_3x3(A, b)
    if sol is None:
        return {"n_obs": n_obs, "n_strata": n_strata, "n_dates": len(dates), "degenerate": True}

    rng_boot = random.Random(BOOT_SEED)
    b_dur: list[float] = []
    b_clk: list[float] = []
    b_prev: list[float] = []
    n_d = len(dates)
    for _ in range(n_boot):
        sampled = [rng_boot.choice(dates) for _ in range(n_d)]
        bt = [0.0] * 9
        for d in sampled:
            dm = date_mat[d]
            for i in range(9):
                bt[i] += dm[i]
        bA = [[bt[0], bt[1], bt[2]], [bt[1], bt[3], bt[4]], [bt[2], bt[4], bt[5]]]
        bsol = solve_3x3(bA, [bt[6], bt[7], bt[8]])
        if bsol is not None:
            b_dur.append(bsol[0])
            b_clk.append(bsol[1])
            b_prev.append(bsol[2])

    b_dur.sort()
    b_clk.sort()
    b_prev.sort()
    return {
        "n_obs": n_obs,
        "n_strata": n_strata,
        "n_dates": len(dates),
        "degenerate": False,
        "beta_dur": sol[0],
        "beta_clk": sol[1],
        "beta_prev": sol[2],
        "ci95_dur": [percentile_linear(b_dur, 0.025), percentile_linear(b_dur, 0.975)],
        "ci95_clk": [percentile_linear(b_clk, 0.025), percentile_linear(b_clk, 0.975)],
        "ci95_prev": [percentile_linear(b_prev, 0.025), percentile_linear(b_prev, 0.975)],
        "boot_valid": len(b_dur),
    }


def parse_s19a(s19a_path: Path) -> tuple[list[dict[str, Any]], dict[str, str], dict[str, Any]]:
    raw_rows: list[dict[str, Any]] = []
    tag_dates: dict[str, set[str]] = collections.defaultdict(set)
    counts = {
        "raw_rows": 0,
        "sw106a_tag_off_dropped": 0,
        "invalid_fields_dropped": 0,
        "valid_focal1_rows": 0,
        "valid_focal0_rows": 0,
    }

    with s19a_path.open("r", encoding="utf-8-sig", newline="") as f:
        for line_no, r in enumerate(csv.DictReader(f), 2):
            counts["raw_rows"] += 1
            tag = (r.get("Tag") or "").strip()
            iso_date = normalize_date(r.get("Date") or "")
            if not tag:
                raise ValueError(f"S19A line {line_no}: empty Tag")
            tag_dates[tag].add(iso_date)

            tsto = parse_float(r.get("TsTo"))
            dur = parse_float(r.get("Duration"))
            nclicks = parse_int_clicks(r.get("nClicks"))
            focal_f = parse_float(r.get("Focal"))
            bout = (r.get("Bout") or "").strip()

            if tag == "sw106a" and tsto is not None and tsto >= SW106A_CUTOFF_S:
                counts["sw106a_tag_off_dropped"] += 1
                continue

            if (
                tsto is None
                or tsto < 0.0
                or dur is None
                or dur <= 0.0
                or nclicks is None
                or not bout
                or focal_f not in (0.0, 1.0)
            ):
                counts["invalid_fields_dropped"] += 1
                continue

            focal_int = int(focal_f)
            if focal_int == 1:
                counts["valid_focal1_rows"] += 1
            else:
                counts["valid_focal0_rows"] += 1

            ctype_ok, ctype = is_classified_ctype(r.get("guy_coda_type"))
            raw_rows.append({
                "line": line_no,
                "tag": tag,
                "date": iso_date,
                "bout": bout,
                "tsto": tsto,
                "dur": dur,
                "offset": tsto + dur,
                "nclicks": nclicks,
                "focal": focal_int,
                "ctype_ok": ctype_ok,
                "ctype": ctype,
            })

    # Hard 1-tag-to-1-day assertion
    for tag, ds in tag_dates.items():
        if len(ds) != 1:
            raise AssertionError(f"Tag {tag} maps to multiple dates: {sorted(ds)}")
    tag_to_date = {tag: next(iter(ds)) for tag, ds in tag_dates.items()}
    canonical_dates = sorted(set(tag_to_date.values()))
    if len(tag_to_date) != 23 or len(canonical_dates) != 14:
        raise AssertionError(
            f"Expected 23 tags and 14 canonical dates in S19A, got {len(tag_to_date)} tags / {len(canonical_dates)} dates"
        )
    counts["n_tags_all"] = len(tag_to_date)
    counts["n_dates_all"] = len(canonical_dates)
    return raw_rows, tag_to_date, counts


def build_s19a_observations(
    valid_rows: list[dict[str, Any]],
    pairs_s19a: list[dict[str, Any]],
    fault_lines: set[int],
    max_gap_s: float = MAX_GAP_PRIMARY_S,
    require_prev: bool = True,
    dedup_mode: str = "primary",
    no_intervening_partner: bool = False,
    clean_rows: bool = False,
    no_skip_tags: bool = False,
) -> tuple[list[dict[str, Any]], dict[str, int]]:
    line_to_focal = {r["line"]: r["focal"] for r in valid_rows}
    # Build dedup sets on raw S19A line numbers
    all_second_lines = {p["behind"] for p in pairs_s19a}
    dual_focal_pairs = [
        p for p in pairs_s19a
        if line_to_focal.get(p["line"]) == 1 and line_to_focal.get(p["other_line"]) == 1
    ]
    dual_behind_lines = {p["behind"] for p in dual_focal_pairs}
    dual_all_lines = {p["line"] for p in dual_focal_pairs} | {p["other_line"] for p in dual_focal_pairs}

    if dedup_mode == "primary":
        excl_focal_lines = dual_behind_lines
        excl_partner_lines: set[int] = set()
    elif dedup_mode == "drop_both":
        excl_focal_lines = dual_all_lines
        excl_partner_lines = set()
    elif dedup_mode == "drop_all_second_tag":
        excl_focal_lines = all_second_lines
        excl_partner_lines = all_second_lines
    else:
        raise ValueError(f"Unknown dedup_mode: {dedup_mode}")

    bouts_focal: dict[tuple[str, str, str], list[dict[str, Any]]] = collections.defaultdict(list)
    bouts_partner: dict[tuple[str, str, str], list[dict[str, Any]]] = collections.defaultdict(list)

    for r in valid_rows:
        if no_skip_tags and r["tag"] in {"sw091a", "sw078c"}:
            continue
        key = (r["date"], r["tag"], r["bout"])
        if r["focal"] == 1:
            bouts_focal[key].append(r)
        else:
            if r["line"] not in excl_partner_lines:
                bouts_partner[key].append(r)

    obs: list[dict[str, Any]] = []
    diag = {
        "total_focal_pairs_after_positive": 0,
        "excluded_dedup": 0,
        "excluded_intervening_partner": 0,
        "excluded_fault_rows": 0,
        "retained_obs": 0,
        "dual_focal_pairs_matched": len(dual_focal_pairs),
    }

    for key in sorted(bouts_focal):
        f_seq = sorted(bouts_focal[key], key=lambda x: (x["tsto"], x["line"]))
        p_seq = sorted(bouts_partner.get(key, []), key=lambda x: (x["tsto"], x["line"]))

        start_idx = 1 if require_prev else 0
        end_idx = len(f_seq) - 1
        for i in range(start_idx, end_idx):
            curr = f_seq[i]
            nxt = f_seq[i + 1]
            gap_after = nxt["tsto"] - curr["offset"]
            if not (0.0 < gap_after <= max_gap_s):
                continue

            if require_prev:
                prev = f_seq[i - 1]
                gap_before = curr["tsto"] - prev["offset"]
                if not (0.0 < gap_before <= max_gap_s):
                    continue
            else:
                prev = None
                gap_before = None

            diag["total_focal_pairs_after_positive"] += 1

            if curr["line"] in excl_focal_lines:
                diag["excluded_dedup"] += 1
                continue

            if clean_rows:
                check_lines = [curr["line"], nxt["line"]] + ([prev["line"]] if prev is not None else [])
                if any(ln in fault_lines for ln in check_lines):
                    diag["excluded_fault_rows"] += 1
                    continue

            has_partner = any(p["offset"] > curr["offset"] and p["tsto"] < nxt["tsto"] for p in p_seq)
            if no_intervening_partner and has_partner:
                diag["excluded_intervening_partner"] += 1
                continue

            obs.append({
                "date": curr["date"],
                "tag": curr["tag"],
                "bout": curr["bout"],
                "line": curr["line"],
                "y": math.log(gap_after),
                "g_prev": math.log(gap_before) if gap_before is not None else 0.0,
                "x_dur": math.log(curr["dur"]),
                "x_clk": float(curr["nclicks"]),
                "ctype_ok": curr["ctype_ok"],
                "ctype": curr["ctype"],
                "has_partner": has_partner,
            })
            diag["retained_obs"] += 1

    return obs, diag


def parse_s01(s01_path: Path, tag_to_date: dict[str, str]) -> tuple[list[dict[str, Any]], dict[str, int]]:
    rows: list[dict[str, Any]] = []
    counts = {
        "raw_rows": 0,
        "sw106a_tag_off_dropped": 0,
        "sw133a_clock_shifted": 0,
        "invalid_fields_dropped": 0,
        "valid_rows": 0,
    }
    with s01_path.open("r", encoding="utf-8-sig", newline="") as f:
        for line_no, r in enumerate(csv.DictReader(f), 2):
            counts["raw_rows"] += 1
            rec_name = (r.get("REC") or "").strip()
            whale = (r.get("Whale") or "").strip()
            tsto = parse_float(r.get("TsTo"))
            dur = parse_float(r.get("Duration"))
            nclicks = parse_int_clicks(r.get("nClicks"))
            if not rec_name or not whale or tsto is None or dur is None or dur <= 0.0 or nclicks is None:
                counts["invalid_fields_dropped"] += 1
                continue
            tag = rec_name[:6]
            if tag not in tag_to_date:
                raise AssertionError(f"S01 tag {tag} missing from S19A 1-tag-to-1-day map")
            if tag == "sw106a" and tsto >= SW106A_CUTOFF_S:
                counts["sw106a_tag_off_dropped"] += 1
                continue
            if tag == "sw133a":
                tsto -= SW133A_CLOCK_OFFSET_S
                counts["sw133a_clock_shifted"] += 1
            rows.append({
                "line": line_no,
                "rec": rec_name,
                "tag": tag,
                "date": tag_to_date[tag],
                "whale": whale,
                "tsto": tsto,
                "dur": dur,
                "offset": tsto + dur,
                "nclicks": nclicks,
            })
            counts["valid_rows"] += 1
    return rows, counts


def build_s01_observations(
    valid_rows: list[dict[str, Any]],
    pairs_s01: list[dict[str, Any]],
    mode: str = "whale1",
) -> tuple[list[dict[str, Any]], dict[str, int]]:
    line_to_whale = {r["line"]: r["whale"] for r in valid_rows}
    all_second_lines = {p["behind"] for p in pairs_s01}
    dual_w1_pairs = [
        p for p in pairs_s01
        if line_to_whale.get(p["line"]) == "1" and line_to_whale.get(p["other_line"]) == "1"
    ]
    dual_w1_behind = {p["behind"] for p in dual_w1_pairs}

    if mode == "whale1":
        excl_lines = dual_w1_behind
        whale_filter = "1"
        clean_filter = False
    elif mode == "all_whales":
        excl_lines = all_second_lines
        whale_filter = None
        clean_filter = False
    elif mode == "clean_rec":
        excl_lines = all_second_lines
        whale_filter = None
        clean_filter = True
    else:
        raise ValueError(f"Unknown S01 mode: {mode}")

    streams: dict[tuple[str, str], list[dict[str, Any]]] = collections.defaultdict(list)
    for r in valid_rows:
        if whale_filter is not None and r["whale"] != whale_filter:
            continue
        if clean_filter and r["rec"] in S01_MULTI_CONV_RECS:
            continue
        streams[(r["rec"], r["whale"])].append(r)

    obs: list[dict[str, Any]] = []
    diag = {
        "total_eligible_triples": 0,
        "excluded_dedup": 0,
        "excluded_faults": 0,
        "retained_obs": 0,
    }
    for key in sorted(streams):
        seq = sorted(streams[key], key=lambda x: (x["tsto"], x["line"]))
        for i in range(1, len(seq) - 1):
            prev, curr, nxt = seq[i - 1], seq[i], seq[i + 1]
            gap_before = curr["tsto"] - prev["offset"]
            gap_after = nxt["tsto"] - curr["offset"]
            if not (0.0 < gap_before <= MAX_GAP_PRIMARY_S and 0.0 < gap_after <= MAX_GAP_PRIMARY_S):
                continue
            diag["total_eligible_triples"] += 1
            if curr["line"] in excl_lines:
                diag["excluded_dedup"] += 1
                continue
            if clean_filter and any(x["line"] in S01_FAULT_LINES for x in (prev, curr, nxt)):
                diag["excluded_faults"] += 1
                continue
            obs.append({
                "date": curr["date"],
                "tag": curr["tag"],
                "rec": curr["rec"],
                "whale": curr["whale"],
                "line": curr["line"],
                "y": math.log(gap_after),
                "g_prev": math.log(gap_before),
                "x_dur": math.log(curr["dur"]),
                "x_clk": float(curr["nclicks"]),
            })
            diag["retained_obs"] += 1
    return obs, diag


def evaluate_predictor_gate(m1: dict[str, Any], m2_type: dict[str, Any], drop_both: dict[str, Any],
                           drop_all_sec: dict[str, Any], clean_rows: dict[str, Any],
                           no_partner: dict[str, Any], s01_w1: dict[str, Any],
                           s01_all: dict[str, Any]) -> dict[str, bool]:
    g1 = (
        not m1["degenerate"]
        and m1["beta"] > 0.0
        and m1["ci95"][0] > 0.0
        and m1["p_perm_pos"] < 0.0125
    )
    lodo = m1["lodo"]
    g2 = (
        lodo["n_dates"] == 14
        and lodo["pooled_delta_mse"] > 0.0
        and lodo["date_mean_delta_mse"] > 0.0
        and lodo["sign_preserved_pos"]
    )
    g3 = (
        not m2_type["degenerate"]
        and m2_type["beta"] > 0.0
        and m2_type["ci95"][0] > 0.0
        and m2_type["p_perm_pos"] < 0.025
    )
    g4 = (
        drop_both["beta"] > 0.0 and drop_both["p_perm_pos"] < 0.05
        and drop_all_sec["beta"] > 0.0 and drop_all_sec["p_perm_pos"] < 0.05
        and clean_rows["beta"] > 0.0 and clean_rows["p_perm_pos"] < 0.05
    )
    g5 = no_partner["beta"] > 0.0 and no_partner["p_perm_pos"] < 0.05
    g6 = (
        s01_w1["beta"] > 0.0 and s01_w1["p_perm_pos"] < 0.05
        and s01_all["beta"] > 0.0 and s01_all["p_perm_pos"] < 0.05
    )
    all_pass = g1 and g2 and g3 and g4 and g5 and g6
    return {
        "gate1_primary_ci_perm": g1,
        "gate2_lodo": g2,
        "gate3_within_type": g3,
        "gate4_dedup_and_clean": g4,
        "gate5_no_intervening_partner": g5,
        "gate6_s01_consistency": g6,
        "all_pass": all_pass,
    }


def score_all(data_dir: Path, repo_root: Path) -> tuple[dict[str, Any], dict[str, str]]:
    s19a_rel = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
    s01_rel = "S01/sperm-whale-dialogues.csv"
    s19a_path = data_dir / s19a_rel
    s01_path = data_dir / s01_rel

    actual_sha = {
        s19a_rel: sha256_file(s19a_path),
        s01_rel: sha256_file(s01_path),
    }
    for rel, exp in EXPECTED_SHA256.items():
        if actual_sha[rel] != exp:
            raise AssertionError(f"SHA-256 mismatch for {rel}: got {actual_sha[rel]}, expected {exp}")

    pairs_by_table = load_coda_pairs(repo_root / "tools" / "coda-pairs.csv")
    fault_lines = load_s19a_fault_lines(repo_root / "experiments" / "s19a-rows" / "rows.csv")

    s19a_rows, tag_to_date, s19a_parse_counts = parse_s19a(s19a_path)
    s01_rows, s01_parse_counts = parse_s01(s01_path, tag_to_date)

    fe_date_tag = lambda r: (r["date"], r["tag"])
    fe_date_tag_type = (lambda r: (r["date"], r["tag"], r["ctype"]) if r["ctype_ok"] else None)
    fe_rec_whale = lambda r: (r["rec"], r["whale"])

    # Primary S19A
    obs_prim, diag_prim = build_s19a_observations(s19a_rows, pairs_by_table["S19A"], fault_lines, dedup_mode="primary")
    m1_dur = analyze_fe_2d(obs_prim, "x_dur", fe_date_tag)
    m1_clk = analyze_fe_2d(obs_prim, "x_clk", fe_date_tag)
    m2_dur_type = analyze_fe_2d(obs_prim, "x_dur", fe_date_tag_type)
    m2_clk_type = analyze_fe_2d(obs_prim, "x_clk", fe_date_tag_type)
    m3_joint_tag = analyze_fe_joint_3d(obs_prim, fe_date_tag)
    m3_joint_type = analyze_fe_joint_3d(obs_prim, fe_date_tag_type)

    # Sensitivities on S19A
    sens_specs = [
        ("drop_both", dict(dedup_mode="drop_both")),
        ("drop_all_second_tag", dict(dedup_mode="drop_all_second_tag")),
        ("no_intervening_partner", dict(dedup_mode="primary", no_intervening_partner=True)),
        ("clean_rows", dict(dedup_mode="primary", clean_rows=True)),
        ("no_skip_tags", dict(dedup_mode="primary", no_skip_tags=True)),
        ("cap_10s", dict(dedup_mode="primary", max_gap_s=MAX_GAP_10S)),
        ("no_prev_cap", dict(dedup_mode="primary", require_prev=False)),
    ]
    s19a_sens: dict[str, Any] = {}
    for sname, kw in sens_specs:
        sobs, sdiag = build_s19a_observations(s19a_rows, pairs_by_table["S19A"], fault_lines, **kw)
        use_prev = kw.get("require_prev", True)
        s19a_sens[sname] = {
            "counts": sdiag,
            "dur": analyze_fe_2d(sobs, "x_dur", fe_date_tag, use_prev_control=use_prev),
            "clk": analyze_fe_2d(sobs, "x_clk", fe_date_tag, use_prev_control=use_prev),
            "dur_type": analyze_fe_2d(sobs, "x_dur", fe_date_tag_type, use_prev_control=use_prev),
            "clk_type": analyze_fe_2d(sobs, "x_clk", fe_date_tag_type, use_prev_control=use_prev),
        }

    # S01 cross-catalogue
    obs_s01_w1, diag_s01_w1 = build_s01_observations(s01_rows, pairs_by_table["dialogues"], mode="whale1")
    obs_s01_all, diag_s01_all = build_s01_observations(s01_rows, pairs_by_table["dialogues"], mode="all_whales")
    obs_s01_clean, diag_s01_clean = build_s01_observations(s01_rows, pairs_by_table["dialogues"], mode="clean_rec")

    s01_res = {
        "whale1": {
            "counts": diag_s01_w1,
            "dur": analyze_fe_2d(obs_s01_w1, "x_dur", fe_date_tag),
            "clk": analyze_fe_2d(obs_s01_w1, "x_clk", fe_date_tag),
        },
        "all_whales": {
            "counts": diag_s01_all,
            "dur": analyze_fe_2d(obs_s01_all, "x_dur", fe_rec_whale),
            "clk": analyze_fe_2d(obs_s01_all, "x_clk", fe_rec_whale),
        },
        "clean_rec": {
            "counts": diag_s01_clean,
            "dur": analyze_fe_2d(obs_s01_clean, "x_dur", fe_rec_whale),
            "clk": analyze_fe_2d(obs_s01_clean, "x_clk", fe_rec_whale),
        },
    }

    gates_dur = evaluate_predictor_gate(
        m1_dur,
        m2_dur_type,
        s19a_sens["drop_both"]["dur"],
        s19a_sens["drop_all_second_tag"]["dur"],
        s19a_sens["clean_rows"]["dur"],
        s19a_sens["no_intervening_partner"]["dur"],
        s01_res["whale1"]["dur"],
        s01_res["all_whales"]["dur"],
    )
    gates_clk = evaluate_predictor_gate(
        m1_clk,
        m2_clk_type,
        s19a_sens["drop_both"]["clk"],
        s19a_sens["drop_all_second_tag"]["clk"],
        s19a_sens["clean_rows"]["clk"],
        s19a_sens["no_intervening_partner"]["clk"],
        s01_res["whale1"]["clk"],
        s01_res["all_whales"]["clk"],
    )

    supported = gates_dur["all_pass"] or gates_clk["all_pass"]
    verdict = "RECOVERY_PAUSE_SUPPORTED" if supported else "NULL_OR_CONFOUNDED"
    destination = (
        "theories/current/post-coda-recovery-pause.md"
        if supported
        else "theories/failed/post-coda-recovery-pause.md"
    )

    results = {
        "frozen_plan_commit": FROZEN_PLAN_COMMIT,
        "parameters": {
            "max_gap_primary_s": MAX_GAP_PRIMARY_S,
            "max_gap_10s": MAX_GAP_10S,
            "min_stratum_n": MIN_STRATUM_N,
            "n_boot": N_BOOT,
            "n_perm": N_PERM,
            "boot_seed": BOOT_SEED,
            "perm_seed": PERM_SEED,
            "sw106a_cutoff_s": SW106A_CUTOFF_S,
            "sw133a_clock_offset_s": SW133A_CLOCK_OFFSET_S,
        },
        "inputs_sha256": actual_sha,
        "parse_counts": {
            "s19a": s19a_parse_counts,
            "s01": s01_parse_counts,
        },
        "s19a_primary": {
            "counts": diag_prim,
            "n_without_intervening_partner": sum(1 for o in obs_prim if not o["has_partner"]),
            "n_with_intervening_partner": sum(1 for o in obs_prim if o["has_partner"]),
            "m1_dur": m1_dur,
            "m1_clk": m1_clk,
            "m2_dur_type": m2_dur_type,
            "m2_clk_type": m2_clk_type,
            "m3_joint_tag": m3_joint_tag,
            "m3_joint_type": m3_joint_type,
        },
        "s19a_sensitivities": s19a_sens,
        "s01": s01_res,
        "verdict_gates": {
            "duration": gates_dur,
            "nclicks": gates_clk,
        },
        "verdict": verdict,
        "destination": destination,
    }
    return results, actual_sha


def run_self_test() -> None:
    """Test FE-OLS, bootstrap, permutation, LODO, and date normalization on synthetic data."""
    assert normalize_date("02-מרץ-2015") == "2015-03-02"
    assert normalize_date("12/מאי/2016") == "2016-05-12"
    assert normalize_date("2014-04-29") == "2014-04-29"

    rng = random.Random(42)
    planted: list[dict[str, Any]] = []
    null_obs: list[dict[str, Any]] = []
    for d_idx in range(10):
        dt = f"2020-01-{d_idx + 1:02d}"
        tag = f"sw{d_idx:03d}a"
        session_shift = (d_idx - 4.5) * 0.4
        for _ in range(40):
            g_prev = rng.gauss(0.0, 0.5)
            x_dur = rng.gauss(0.0, 0.4) + 0.3 * g_prev
            y_pos = session_shift + 0.40 * x_dur + 0.35 * g_prev + rng.gauss(0.0, 0.15)
            y_nul = session_shift + 0.00 * x_dur + 0.35 * g_prev + rng.gauss(0.0, 0.30)
            planted.append({"date": dt, "tag": tag, "y": y_pos, "g_prev": g_prev, "x_dur": x_dur, "x_clk": 5.0})
            null_obs.append({"date": dt, "tag": tag, "y": y_nul, "g_prev": g_prev, "x_dur": x_dur, "x_clk": 5.0})

    fe_key = lambda r: (r["date"], r["tag"])
    res_pos = analyze_fe_2d(planted, "x_dur", fe_key, n_boot=200, n_perm=200)
    assert 0.30 < res_pos["beta"] < 0.50, f"Planted beta off: {res_pos['beta']}"
    assert res_pos["ci95"][0] > 0.25, f"Planted CI failed: {res_pos['ci95']}"
    assert res_pos["p_perm_pos"] < 0.01, f"Planted perm failed: {res_pos['p_perm_pos']}"
    assert res_pos["lodo"]["pooled_delta_mse"] > 0.01, f"Planted LODO failed: {res_pos['lodo']}"

    res_nul = analyze_fe_2d(null_obs, "x_dur", fe_key, n_boot=200, n_perm=200)
    assert abs(res_nul["beta"]) < 0.15, f"Null beta too large: {res_nul['beta']}"
    assert res_nul["ci95"][0] < 0.0 < res_nul["ci95"][1], f"Null CI should include 0: {res_nul['ci95']}"
    assert res_nul["p_perm_two"] > 0.05, f"Null perm false positive: {res_nul['p_perm_two']}"

    print("SELF-TEST PASS: planted positive recovery and null worlds verified.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Score post-coda recovery pause study.")
    parser.add_argument("--data-dir", type=Path, help="Directory containing S19A/ and S01/ CSVs")
    parser.add_argument("--self-test", action="store_true", help="Run synthetic unit tests")
    parser.add_argument("--no-write", action="store_true", help="Compute without writing results.json or inputs.sha256")
    args = parser.parse_args()

    if args.self_test:
        run_self_test()
        if not args.data_dir:
            return 0

    data_dir = args.data_dir or (Path(os.environ["WHALES2HUMAN_INPUTS"]) if "WHALES2HUMAN_INPUTS" in os.environ else None)
    if data_dir is None:
        parser.error("Provide --data-dir PATH (or --self-test)")

    repo_root = Path(__file__).resolve().parents[2]
    exp_dir = Path(__file__).resolve().parent
    results, actual_sha = score_all(data_dir.resolve(), repo_root)

    if not args.no_write:
        (exp_dir / "results.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
        sha_lines = [f"{digest}  {rel}" for rel, digest in sorted(actual_sha.items())]
        (exp_dir / "inputs.sha256").write_text("\n".join(sha_lines) + "\n", encoding="utf-8")

    p1 = results["s19a_primary"]["m1_dur"]
    p2 = results["s19a_primary"]["m1_clk"]
    print(
        f"VERDICT={results['verdict']} "
        f"n_obs={results['s19a_primary']['counts']['retained_obs']} "
        f"beta_dur={p1['beta']:+.6f} p_dur={p1['p_perm_pos']:.4f} "
        f"beta_clk={p2['beta']:+.6f} p_clk={p2['p_perm_pos']:.4f}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
