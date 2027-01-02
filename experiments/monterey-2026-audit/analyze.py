#!/usr/bin/env python3
"""Exploratory secondary audit of Monterey 2026 (#5612) H3 IPI anomaly and 1,898 slow trains.

Implements the frozen plan in experiments/monterey-2026-audit/plan.md plus clearly labeled
post-hoc sensitivity checks using pure Python standard library only (zero external packages,
zero network access, 100% local repository files). Verifies all 12 SHA-256 checksums before
parsing any CSV and enforces non-disableable fail-closed reproduction of #5612 baseline counts
(Module A) strictly before scoring Modules B and C.

Usage:
    python3 -I -B experiments/monterey-2026-audit/analyze.py
    python3 -I -B experiments/monterey-2026-audit/analyze.py --no-write
    python3 -I -B experiments/monterey-2026-audit/analyze.py --self-test
"""

from __future__ import annotations

import argparse
import bisect
import collections
import csv
import datetime
import gzip
import hashlib
import math
import pathlib
import random
import re
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
HERE = pathlib.Path(__file__).resolve().parent
SUMMARY_PATH = HERE / "summary.txt"

EXPECTED_HASHES = {
    "experiments/monterey-2026/every-day.csv": "fef70a2881d5cf0f61ce3abfd4bd528c416b1289a5a7263f5e7087aca0002791",
    "experiments/monterey-2026/trains.csv.gz": "f482a951e7bbd2c3b047cad85bfb8a320041eac5e6d6804faa8989d6334df384",
    "experiments/monterey-2026/slow-trains.csv": "68145bc763c33743ce13c83b2a6a457f2a827be34e498c0ae9c2fb9d8dc491a3",
    "experiments/monterey-2026/new-pace.csv": "0277f315d4e27a2925d132bfa02a8780bef6b6c75baeb6b226ea71fab5f23323",
    "experiments/monterey-2026/quiet-until-2024.csv": "1a20c12d095f83dbb52810bb92f0f869f1d1280b02e2678fa604f9fe836a2d38",
    "experiments/monterey-2026/quiet-from-2025.csv": "d6f24ed29b112509373b415524b81ab4846516199b1144ea8d2adeb89358b780",
    "experiments/monterey-2026/pulses-second.txt": "1f5b6e2525622a17e90f6b94b6f73cc39f42536e30a797439bf14d6f17d9aa7a",
    "experiments/monterey-2026/pulses-third.txt": "4c51adc4042a0c4dae72475b214d13ea9fbf7e59f64f314002f2348550a2bd0f",
    "experiments/monterey-lengths/trains.csv": "23ad383728d0dc0d590af8a6d2b113b57b768659aeb6c701d195af9348875628",
    "experiments/monterey-lengths/slow-trains.csv": "abab5c6aa633f5050542e9819a1023105394e18988bad6759ef844c8aa1c717d",
    "experiments/monterey-sizes/between-trains.csv": "1bbfa54921a871f460996c36871d7fd95f02e85b1e61fcc24ca0e97f0ea2bd31",
    "tools/known-faults.csv": "5623f18ec56dea2cff0082851dd6a1e25cb30c48bc6730cbcb64ba75ce413361",
}

EPOCH_2015 = datetime.date(2015, 1, 1)
EPOCH_2023 = datetime.date(2023, 1, 1)
MARS_LAT_DEG = 36.7128
MARS_LON_DEG = -122.1869
WINTER_MONTHS = frozenset({11, 12, 1, 2, 3, 4})

H1_START, H1_END = "2015-08-01", "2017-06-12"
H2_START, H2_END = "2017-06-13", "2024-08-07"
H3_START, H3_END = "2025-04-10", "2026-12-01"
H3_PRE_START, H3_PRE_END = "2025-04-10", "2025-08-31"
H3_ANOM_START, H3_ANOM_END = "2025-09-01", "2026-02-28"
H3_POST_START, H3_POST_END = "2026-03-01", "2026-12-01"

LARGE_MS = 7.0
ANOM_LO_MS = 8.5
ANOM_HI_MS = 9.0
LOUD_MIN = 16
ALIKE_MS = 0.15

SEED_B1_BOOT = 260101
SEED_B1_PERM = 260102
SEED_B3_BOOT = 260103
SEED_B4_LEN = 260104
SEED_B4_STAY = 260105
SEED_C2_BOOT = 260201
SEED_C3_BOOT = 260202
SEED_C4_BOOT = 260203
SEED_C5_NULL = 260204
SEED_C6_BOOT = 260205
SEED_POSTHOC = 260999

B_BOOT = 2000
P_PERM = 2000
P_WEEK_PERM = 1000
P_CIRC = 1000
WEEK_SHIFTS = (-28, -21, -14, -7, 7, 14, 21, 28)

STAY_FINE = 0.005
STAY_BAND = 0.05
STAY_APART = 5
STAY_FAR = (240.0, 9600.0)
STAY_OWN = [round(0.02 + 0.01 * i, 2) for i in range(14)]
STAY_SHARE = [i / 100.0 for i in range(101)]


# ---------------------------------------------------------------------------
# Fail-closed guard & basic utilities
# ---------------------------------------------------------------------------

def require(cond: bool, msg: str) -> None:
    """Non-disableable fail-closed guard (unaffected by python3 -O)."""
    if not cond:
        raise RuntimeError(f"GATE FAIL: {msg}")


def is_finite(x: float | None) -> bool:
    return x is not None and not math.isnan(x) and not math.isinf(x)


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_hashes(root: pathlib.Path, expected: dict[str, str]) -> int:
    for rel, want in expected.items():
        path = root / rel
        if not path.is_file():
            raise RuntimeError(f"SHA256 FAIL: missing file {rel}")
        got = sha256_file(path)
        if got != want:
            raise RuntimeError(f"SHA256 FAIL: {rel} expected {want}, got {got}")
    return len(expected)


def parse_date(d: str) -> datetime.date:
    return datetime.date.fromisoformat(d)


def day_num_2015(d: str) -> int:
    return (parse_date(d) - EPOCH_2015).days


def day_num_2023(d: str) -> int:
    return (parse_date(d) - EPOCH_2023).days


def iso_week_key(d: str) -> str:
    y, w, _ = parse_date(d).isocalendar()
    return f"{y:04d}-W{w:02d}"


def hydrophone_of(d: str) -> int | None:
    if H1_START <= d <= H1_END:
        return 1
    if H2_START <= d <= H2_END:
        return 2
    if H3_START <= d <= H3_END:
        return 3
    return None


def is_winter(d: str) -> bool:
    return int(d[5:7]) in WINTER_MONTHS


def in_h3_anom(d: str) -> bool:
    return H3_ANOM_START <= d <= H3_ANOM_END


def in_h3_pre(d: str) -> bool:
    return H3_PRE_START <= d <= H3_PRE_END


def in_h3_post(d: str) -> bool:
    return H3_POST_START <= d <= H3_POST_END


def in_anom_band(ms: float) -> bool:
    return ANOM_LO_MS <= ms <= ANOM_HI_MS


def quantile_type7(vals: list[float], p: float) -> float:
    if not vals:
        return math.nan
    s = sorted(vals)
    n = len(s)
    if n == 1:
        return s[0]
    idx = p * (n - 1)
    lo = int(math.floor(idx))
    hi = int(math.ceil(idx))
    if lo == hi:
        return s[lo]
    return s[lo] + (idx - lo) * (s[hi] - s[lo])


def median(vals: list[float]) -> float:
    return quantile_type7(vals, 0.5)


def iqr(vals: list[float]) -> float:
    if not vals:
        return math.nan
    return quantile_type7(vals, 0.75) - quantile_type7(vals, 0.25)


def mean(vals: list[float]) -> float:
    return math.fsum(vals) / len(vals) if vals else math.nan


def sample_sd(vals: list[float]) -> float:
    n = len(vals)
    if n < 2:
        return math.nan
    m = math.fsum(vals) / n
    return math.sqrt(math.fsum((x - m) ** 2 for x in vals) / (n - 1))


def fmt_f(val: float, digits: int = 6, signed: bool = False) -> str:
    if val is None or math.isnan(val) or math.isinf(val):
        return "NA"
    return f"{val:+.{digits}f}" if signed else f"{val:.{digits}f}"


def dist_summary_str(vals: list[float], digits: int = 4) -> str:
    if not vals:
        return "min=NA q10=NA q25=NA med=NA q75=NA q90=NA max=NA mean=NA"
    return (
        f"min={fmt_f(min(vals), digits)} q10={fmt_f(quantile_type7(vals, 0.10), digits)} "
        f"q25={fmt_f(quantile_type7(vals, 0.25), digits)} med={fmt_f(median(vals), digits)} "
        f"q75={fmt_f(quantile_type7(vals, 0.75), digits)} q90={fmt_f(quantile_type7(vals, 0.90), digits)} "
        f"max={fmt_f(max(vals), digits)} mean={fmt_f(mean(vals), digits)}"
    )


def midranks(vals: list[float]) -> list[float]:
    n = len(vals)
    order = sorted(range(n), key=lambda i: vals[i])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and vals[order[j + 1]] == vals[order[i]]:
            j += 1
        avg = 0.5 * (i + j) + 1.0
        for k in range(i, j + 1):
            ranks[order[k]] = avg
        i = j + 1
    return ranks


def spearman_rho(xs: list[float], ys: list[float]) -> float:
    n = len(xs)
    if n < 3 or n != len(ys):
        return math.nan
    rx = midranks(xs)
    ry = midranks(ys)
    mx = math.fsum(rx) / n
    my = math.fsum(ry) / n
    num = math.fsum((a - mx) * (b - my) for a, b in zip(rx, ry))
    dx = math.fsum((a - mx) ** 2 for a in rx)
    dy = math.fsum((b - my) ** 2 for b in ry)
    if dx <= 0.0 or dy <= 0.0:
        return math.nan
    return num / math.sqrt(dx * dy)


def solar_elevation_deg(date_str: str, t_mid_s: float, lat_deg: float = MARS_LAT_DEG, lon_deg: float = MARS_LON_DEG) -> float:
    dt = parse_date(date_str)
    year = dt.year
    is_leap = (year % 4 == 0 and (year % 100 != 0 or year % 400 == 0))
    days_in_year = 366 if is_leap else 365
    doy = (dt - datetime.date(year, 1, 1)).days + 1
    utc_h = t_mid_s / 3600.0
    gamma = 2.0 * math.pi / days_in_year * (doy - 1.0 + (utc_h - 12.0) / 24.0)
    eqtime = 229.18 * (
        0.000075
        + 0.001868 * math.cos(gamma)
        - 0.032077 * math.sin(gamma)
        - 0.014615 * math.cos(2.0 * gamma)
        - 0.040849 * math.sin(2.0 * gamma)
    )
    decl = (
        0.006918
        - 0.399912 * math.cos(gamma)
        + 0.070257 * math.sin(gamma)
        - 0.006758 * math.cos(2.0 * gamma)
        + 0.000907 * math.sin(2.0 * gamma)
        - 0.002697 * math.cos(3.0 * gamma)
        + 0.00148 * math.sin(3.0 * gamma)
    )
    tst = (utc_h * 60.0 + eqtime + 4.0 * lon_deg) % 1440.0
    ha = math.radians(tst / 4.0 - 180.0)
    lat_r = math.radians(lat_deg)
    sin_alt = math.sin(lat_r) * math.sin(decl) + math.cos(lat_r) * math.cos(decl) * math.cos(ha)
    sin_alt = max(-1.0, min(1.0, sin_alt))
    return math.degrees(math.asin(sin_alt))


def diel_r(utc_hours: list[float]) -> float:
    if not utc_hours:
        return math.nan
    n = len(utc_hours)
    c = math.fsum(math.cos(2.0 * math.pi * h / 24.0) for h in utc_hours) / n
    s = math.fsum(math.sin(2.0 * math.pi * h / 24.0) for h in utc_hours) / n
    return math.hypot(c, s)


def pst_quadrant(utc_h: float) -> int:
    pst = (utc_h - 8.0) % 24.0
    return int(pst // 6.0) % 4


# ---------------------------------------------------------------------------
# Clustered bootstrap and permutation helpers
# ---------------------------------------------------------------------------

def boot_one_sample(block_map: dict[str, list], stat_fn, rng: random.Random, b_draws: int = B_BOOT) -> tuple[float, float, int]:
    keys = sorted(block_map.keys())
    k = len(keys)
    if k == 0:
        return math.nan, math.nan, 0
    draws = []
    for _ in range(b_draws):
        sampled = []
        for _j in range(k):
            sampled.extend(block_map[keys[rng.randrange(k)]])
        val = stat_fn(sampled)
        if not math.isnan(val):
            draws.append(val)
    if len(draws) < int(0.95 * b_draws):
        return math.nan, math.nan, len(draws)
    return quantile_type7(draws, 0.025), quantile_type7(draws, 0.975), len(draws)


def boot_one_sample_weighted_sums(block_sums: dict[str, tuple[float, float]], rng: random.Random, b_draws: int = B_BOOT) -> tuple[float, float, int]:
    keys = sorted(block_sums.keys())
    k = len(keys)
    if k == 0:
        return math.nan, math.nan, 0
    arr = [block_sums[w] for w in keys]
    draws = []
    for _ in range(b_draws):
        num = 0.0
        den = 0.0
        for _j in range(k):
            a, b = arr[rng.randrange(k)]
            num += a
            den += b
        if den > 0.0:
            draws.append(num / den)
    if len(draws) < int(0.95 * b_draws):
        return math.nan, math.nan, len(draws)
    return quantile_type7(draws, 0.025), quantile_type7(draws, 0.975), len(draws)


def boot_two_period_ratio_diff(
    blocks_a: dict[str, tuple[float, float]],
    blocks_b: dict[str, tuple[float, float]],
    rng: random.Random,
    b_draws: int = B_BOOT,
) -> tuple[float, float, int]:
    ka, kb = len(blocks_a), len(blocks_b)
    if ka == 0 or kb == 0:
        return math.nan, math.nan, 0
    aa = [blocks_a[w] for w in sorted(blocks_a)]
    ab = [blocks_b[w] for w in sorted(blocks_b)]
    draws = []
    for _ in range(b_draws):
        na = da = nb = db = 0.0
        for _j in range(ka):
            x, y = aa[rng.randrange(ka)]
            na += x; da += y
        for _j in range(kb):
            x, y = ab[rng.randrange(kb)]
            nb += x; db += y
        if da > 0.0 and db > 0.0:
            draws.append(na / da - nb / db)
    if len(draws) < int(0.95 * b_draws):
        return math.nan, math.nan, len(draws)
    return quantile_type7(draws, 0.025), quantile_type7(draws, 0.975), len(draws)


def boot_two_period_stat_diff(
    blocks_a: dict[str, list],
    blocks_b: dict[str, list],
    stat_fn,
    rng: random.Random,
    b_draws: int = B_BOOT,
) -> tuple[float, float, int]:
    ka, kb = len(blocks_a), len(blocks_b)
    if ka == 0 or kb == 0:
        return math.nan, math.nan, 0
    aa = [blocks_a[w] for w in sorted(blocks_a)]
    ab = [blocks_b[w] for w in sorted(blocks_b)]
    draws = []
    for _ in range(b_draws):
        sa = []
        for _j in range(ka):
            sa.extend(aa[rng.randrange(ka)])
        sb = []
        for _j in range(kb):
            sb.extend(ab[rng.randrange(kb)])
        va, vb = stat_fn(sa), stat_fn(sb)
        if not math.isnan(va) and not math.isnan(vb):
            draws.append(va - vb)
    if len(draws) < int(0.95 * b_draws):
        return math.nan, math.nan, len(draws)
    return quantile_type7(draws, 0.025), quantile_type7(draws, 0.975), len(draws)


def perm_two_period_ratio(
    blocks_a: dict[str, tuple[float, float]],
    blocks_b: dict[str, tuple[float, float]],
    obs_diff: float,
    rng: random.Random,
    p_draws: int = P_PERM,
) -> tuple[float, int]:
    ka, kb = len(blocks_a), len(blocks_b)
    if ka == 0 or kb == 0 or math.isnan(obs_diff):
        return math.nan, 0
    pooled = [blocks_a[w] for w in sorted(blocks_a)] + [blocks_b[w] for w in sorted(blocks_b)]
    tot_n = math.fsum(x for x, _ in pooled)
    tot_d = math.fsum(y for _, y in pooled)
    idx = list(range(len(pooled)))
    exceed = 0
    abs_obs = abs(obs_diff)
    for _ in range(p_draws):
        rng.shuffle(idx)
        na = da = 0.0
        for i in idx[:ka]:
            x, y = pooled[i]
            na += x; da += y
        nb = tot_n - na
        db = tot_d - da
        if da > 0.0 and db > 0.0 and abs(na / da - nb / db) >= abs_obs - 1e-12:
            exceed += 1
    return (exceed + 1) / (p_draws + 1), exceed


def perm_two_period_stat(
    blocks_a: dict[str, list],
    blocks_b: dict[str, list],
    stat_fn,
    obs_diff: float,
    rng: random.Random,
    p_draws: int = P_PERM,
) -> tuple[float, int]:
    ka, kb = len(blocks_a), len(blocks_b)
    if ka == 0 or kb == 0 or math.isnan(obs_diff):
        return math.nan, 0
    pooled = [blocks_a[w] for w in sorted(blocks_a)] + [blocks_b[w] for w in sorted(blocks_b)]
    idx = list(range(len(pooled)))
    exceed = 0
    abs_obs = abs(obs_diff)
    for _ in range(p_draws):
        rng.shuffle(idx)
        sa = []
        for i in idx[:ka]:
            sa.extend(pooled[i])
        sb = []
        for i in idx[ka:]:
            sb.extend(pooled[i])
        va, vb = stat_fn(sa), stat_fn(sb)
        if not math.isnan(va) and not math.isnan(vb) and abs(va - vb) >= abs_obs - 1e-12:
            exceed += 1
    return (exceed + 1) / (p_draws + 1), exceed


# ---------------------------------------------------------------------------
# Pure verdict engines (tested end-to-end in --self-test)
# ---------------------------------------------------------------------------

def evaluate_track1_verdict(
    d_anom_oth_tw: float,
    ci_anom_oth_tw: tuple[float, float],
    p_anom_oth_tw: float,
    d_anom_oth_dw: float,
    sh_h3_other_tw: float,
    sh_h3_anom_tw: float,
    d_oth_h2_tw: float,
    ci_oth_h2_tw: tuple[float, float],
    q_h3_anom_rate: float,
    p3_exc: int,
    d_med_oth_h2_23: float,
    ci_med_oth_h2_23: tuple[float, float],
    d_med_pre_h2_23: float,
    d_med_post_h2_23: float,
    rho_noise_sh: float,
    ci_rho_noise_sh: tuple[float, float],
    sh_clk0_anom: float,
    sh_all_anom: float,
) -> tuple[str, tuple[str, str, str, str]]:
    d1_loc = (
        is_finite(d_anom_oth_tw) and is_finite(d_anom_oth_dw)
        and is_finite(ci_anom_oth_tw[0]) and is_finite(p_anom_oth_tw)
        and d_anom_oth_tw >= 0.15 and d_anom_oth_dw > 0.0
        and ci_anom_oth_tw[0] > 0.0 and p_anom_oth_tw < 0.05
    )
    d1_pers = (
        (not d1_loc)
        and is_finite(sh_h3_other_tw) and is_finite(d_oth_h2_tw) and is_finite(ci_oth_h2_tw[0])
        and sh_h3_other_tw >= 0.40 and d_oth_h2_tw >= 0.15 and ci_oth_h2_tw[0] > 0.0
    )
    d1 = "LOCALIZED" if d1_loc else ("PERSISTENT_H3" if d1_pers else "NEITHER")

    d2 = "PASS" if (is_finite(q_h3_anom_rate) and q_h3_anom_rate <= 0.05 and p3_exc <= 5) else "FAIL"

    d3_no_shift = (
        is_finite(d_med_oth_h2_23) and is_finite(ci_med_oth_h2_23[0]) and is_finite(ci_med_oth_h2_23[1])
        and is_finite(sh_h3_anom_tw)
        and (abs(d_med_oth_h2_23) < 0.30 or (ci_med_oth_h2_23[0] <= 0.0 <= ci_med_oth_h2_23[1]))
        and sh_h3_anom_tw < 0.90
    )
    d3_global = (
        is_finite(d_med_oth_h2_23) and is_finite(ci_med_oth_h2_23[0])
        and is_finite(d_med_pre_h2_23) and is_finite(d_med_post_h2_23)
        and d_med_oth_h2_23 >= 0.30 and ci_med_oth_h2_23[0] > 0.0
        and d_med_pre_h2_23 >= 0.30 and d_med_post_h2_23 >= 0.30
    )
    d3 = "NO_GLOBAL_SHIFT" if d3_no_shift else ("GLOBAL_SHIFT" if d3_global else "PARTIAL_OR_UNRESOLVED")

    # Strict NaN rejection: D4 cannot be CLEAN if noise correlation or its CI or clock shares are NaN.
    noise_clean = (
        is_finite(rho_noise_sh) and is_finite(ci_rho_noise_sh[0]) and is_finite(ci_rho_noise_sh[1])
        and (abs(rho_noise_sh) < 0.30 or (ci_rho_noise_sh[0] <= 0.0 <= ci_rho_noise_sh[1]))
    )
    clk_clean = is_finite(sh_clk0_anom) and is_finite(sh_all_anom) and abs(sh_clk0_anom - sh_all_anom) <= 0.05
    d4 = "CLEAN" if (noise_clean and clk_clean) else "CONFOUNDED"

    if d1 == "LOCALIZED" and d2 == "PASS" and d3 == "NO_GLOBAL_SHIFT" and d4 == "CLEAN":
        verdict = "BIOLOGICAL_CONCENTRATION_CONSISTENT"
    elif d1 == "PERSISTENT_H3" or d2 == "FAIL" or d3 == "GLOBAL_SHIFT":
        verdict = "HARDWARE_OR_PERSISTENT_SHIFT_CONSISTENT"
    else:
        verdict = "MIXED_OR_INCONCLUSIVE"
    return verdict, (d1, d2, d3, d4)


def evaluate_track2_verdicts(
    missed_rate: float,
    band_meds: list[tuple[float, float]],
    rho_half: float,
    ci_half: tuple[float, float],
    rho_thirds: float,
    ci_thirds: tuple[float, float],
    seas_all_diff: float,
    seas_all_ci: tuple[float, float],
    seas_all_p: float,
    seas_h2_diff: float,
    seas_h3_diff: float,
    diel_diff: float,
    diel_ci: tuple[float, float],
    diel_p: float,
    sf_diff: float,
    sf_ci: tuple[float, float],
    sr_excess: float,
    sr_p: float,
    c5_ex_shift: float,
    c5_shift_ci: tuple[float, float],
    c5_p_wk_perm: float,
    c5_ex_circ: float,
    c5_p_circ: float,
    c5_le24_ex_shift: float,
    c5_le24_ex_circ: float,
    c5_asym_tw: float,
    c5_asym_ci: tuple[float, float],
    c5_p_sf: float,
    c5_le24_asym_tw: float,
) -> tuple[str, str, str, str, str, str]:
    bands_clean = bool(band_meds) and all(is_finite(mh) and is_finite(mt) and mh <= 0.05 and mt <= 0.05 for mh, mt in band_meds)
    corr_valid = is_finite(rho_half) and is_finite(ci_half[0]) and is_finite(rho_thirds) and is_finite(ci_thirds[0])
    corr_contam = (not corr_valid) or (rho_half > 0.25 and ci_half[0] > 0.0) or (rho_thirds > 0.25 and ci_thirds[0] > 0.0)
    cv1 = "GENUINE_SLOW_TRAINS" if (is_finite(missed_rate) and missed_rate < 0.02 and bands_clean and not corr_contam) else "PARTIALLY_CONTAMINATED"

    if (
        is_finite(seas_all_diff) and is_finite(seas_all_ci[0]) and is_finite(seas_all_p)
        and is_finite(seas_h2_diff) and is_finite(seas_h3_diff)
        and seas_all_diff > 0.0 and seas_all_ci[0] > 0.0 and seas_all_p < 0.05
        and seas_h2_diff > 0.0 and seas_h3_diff > 0.0
    ):
        cv2a = "SUMMER_ENRICHED"
    elif (
        is_finite(seas_all_diff) and is_finite(seas_all_ci[1]) and is_finite(seas_all_p)
        and is_finite(seas_h2_diff) and is_finite(seas_h3_diff)
        and seas_all_diff < 0.0 and seas_all_ci[1] < 0.0 and seas_all_p < 0.05
        and seas_h2_diff < 0.0 and seas_h3_diff < 0.0
    ):
        cv2a = "WINTER_ENRICHED"
    else:
        cv2a = "NO_CLEAR_SEASONALITY"

    if (
        is_finite(diel_diff) and is_finite(diel_ci[0]) and is_finite(diel_ci[1]) and is_finite(diel_p)
        and abs(diel_diff) >= 0.05 and (diel_ci[0] > 0.0 or diel_ci[1] < 0.0) and diel_p < 0.05
    ):
        cv2b = "DIEL_DIFFERS"
    else:
        cv2b = "NO_CLEAR_DIEL_DIFFERENCE"

    if (
        is_finite(sf_diff) and is_finite(sf_ci[0]) and is_finite(sr_excess) and is_finite(sr_p)
        and sf_diff > 0.0 and sf_ci[0] > 0.0 and sr_excess >= 0.10 and sr_p < 0.05
    ):
        cv3 = "LARGE_MALE_ASSOCIATED"
    else:
        cv3 = "DISTINCT_OR_UNRESOLVED"

    shift_ok = is_finite(c5_ex_shift) and is_finite(c5_shift_ci[0]) and is_finite(c5_p_wk_perm) and c5_ex_shift > 0.0 and c5_shift_ci[0] > 0.0 and c5_p_wk_perm < 0.05
    circ_ok = is_finite(c5_ex_circ) and is_finite(c5_p_circ) and c5_ex_circ > 0.0 and c5_p_circ < 0.05
    le24_ok = is_finite(c5_le24_ex_shift) and is_finite(c5_le24_ex_circ) and c5_le24_ex_shift > 0.0 and c5_le24_ex_circ > 0.0
    if shift_ok and circ_ok and le24_ok:
        cv4a = "CO_OCCURS_WITH_HUNTING"
    elif shift_ok:
        cv4a = "VISIT_LEVEL_ONLY"
    else:
        cv4a = "ISOLATED_OR_NULL"

    if (
        is_finite(c5_asym_tw) and is_finite(c5_asym_ci[0]) and is_finite(c5_p_sf) and is_finite(c5_le24_asym_tw)
        and c5_asym_tw > 0.0 and c5_asym_ci[0] > 0.0 and c5_p_sf < 0.05 and c5_le24_asym_tw > 0.0
    ):
        cv4b = "PRECEDES_REGULAR"
    elif (
        is_finite(c5_asym_tw) and is_finite(c5_asym_ci[1]) and is_finite(c5_p_sf) and is_finite(c5_le24_asym_tw)
        and c5_asym_tw < 0.0 and c5_asym_ci[1] < 0.0 and c5_p_sf < 0.05 and c5_le24_asym_tw < 0.0
    ):
        cv4b = "FOLLOWS_REGULAR"
    else:
        cv4b = "SYMMETRIC_NO_DIRECTIONAL_ORDER"

    return cv1, cv2a, cv2b, cv3, cv4a, cv4b


# ---------------------------------------------------------------------------
# Loading local CSVs & txt files
# ---------------------------------------------------------------------------

def load_every_day(root: pathlib.Path) -> list[dict]:
    rows = []
    with (root / "experiments/monterey-2026/every-day.csv").open("r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            rows.append({
                "date": r["date"],
                "hydrophone": int(r["hydrophone"]) if r["hydrophone"] else None,
                "sound": r["sound"],
                "bytes": int(r["bytes"]) if r["bytes"] else None,
                "finds_of": r["finds_of"],
                "hours": float(r["hours"]) if r["hours"] else None,
                "stretches": int(r["stretches"]) if r["stretches"] else None,
                "noise": float(r["noise"]) if r["noise"] else None,
                "finds": int(r["finds"]) if r["finds"] else None,
                "rows": int(r["rows"]) if r["rows"] else None,
                "rows_on_a_clock": int(r["rows_on_a_clock"]) if r["rows_on_a_clock"] else None,
                "minutes_with_a_clock": float(r["minutes_with_a_clock"]) if r["minutes_with_a_clock"] else None,
                "whales": int(r["whales"]) if r["whales"] else None,
                "trains": int(r["trains"]) if r["trains"] else None,
                "pace_s": float(r["pace_s"]) if r["pace_s"] else None,
                "fetched": int(r["fetched"]) if r["fetched"] else None,
                "loud": int(r["loud"]) if r["loud"] else None,
                "with_spacing": int(r["with_spacing"]) if r["with_spacing"] else None,
                "large": int(r["large"]) if r["large"] else None,
                "visit": int(r["visit"]) if r["visit"] else None,
            })
    return rows


def load_trains_5612(root: pathlib.Path) -> list[dict]:
    rows = []
    with gzip.open(root / "experiments/monterey-2026/trains.csv.gz", "rt", encoding="utf-8", newline="") as fh:
        for idx, r in enumerate(csv.DictReader(fh)):
            d = r["date"]
            b = float(r["begin_s"])
            e = float(r["end_s"])
            p = float(r["pace_s"])
            ld = int(r["loud_clicks"])
            sp = float(r["spacing_ms"]) if r["spacing_ms"] else None
            mid = 0.5 * (b + e)
            rows.append({
                "idx": idx, "date": d, "begin_s": b, "end_s": e, "pace_s": p,
                "loud_clicks": ld, "spacing_ms": sp,
                "hydrophone": hydrophone_of(d), "winter": is_winter(d),
                "iso_week": iso_week_key(d), "utc_h": mid / 3600.0,
                "alt_deg": solar_elevation_deg(d, mid), "source": "5612",
            })
    return rows


def load_trains_4622(root: pathlib.Path) -> list[dict]:
    rows = []
    with (root / "experiments/monterey-lengths/trains.csv").open("r", encoding="utf-8", newline="") as fh:
        for idx, r in enumerate(csv.DictReader(fh)):
            d = r["date"]
            b = float(r["begin_s"])
            e = float(r["end_s"])
            p = float(r["pace_s"])
            ld = int(r["loud_clicks"])
            sp = float(r["spacing_ms"]) if r["spacing_ms"] else None
            mid = 0.5 * (b + e)
            rows.append({
                "idx": idx, "date": d, "begin_s": b, "end_s": e, "pace_s": p,
                "loud_clicks": ld, "spacing_ms": sp,
                "hydrophone": hydrophone_of(d), "winter": is_winter(d),
                "iso_week": iso_week_key(d), "utc_h": mid / 3600.0,
                "alt_deg": solar_elevation_deg(d, mid), "source": "4622",
            })
    return rows


def load_slow_csv(path: pathlib.Path) -> list[dict]:
    rows = []
    with path.open("r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            d = r["date"]
            b = float(r["begin"])
            e = float(r["end"])
            rows.append({
                "date": d, "begin": b, "end": e,
                "pace": float(r["pace"]), "gaps": int(r["gaps"]),
                "half": float(r["half"]), "thirds": float(r["thirds"]),
                "duration_s": e - b,
                "hydrophone": hydrophone_of(d), "winter": is_winter(d),
                "iso_week": iso_week_key(d),
            })
    return rows


def load_new_pace(root: pathlib.Path) -> list[dict]:
    rows = []
    with (root / "experiments/monterey-2026/new-pace.csv").open("r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            rows.append({
                "date": r["date"],
                "trains": int(r["trains"]),
                "pace": float(r["pace"]) if r["pace"] else None,
            })
    return rows


def load_quiet(path: pathlib.Path) -> list[dict]:
    rows = []
    with path.open("r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            rows.append({
                "date": r["date"],
                "second": int(r["second"]),
                "loud_sounds": int(r["loud_sounds"]),
                "spacing_ms": float(r["spacing_ms"]) if r["spacing_ms"] else None,
            })
    return rows


def parse_pulses_txt(path: pathlib.Path) -> dict:
    text = path.read_text(encoding="utf-8")
    m0 = re.search(r"(\d+)\s+trains\s+on\s+(\d+)\s+days", text)
    m1 = re.search(r"1\s+spacings\s+after\s+the\s+loudest:\s+([0-9.]+)\.\s+With\s+the\s+spacing\s+of\s+another\s+day\s+([0-9.]+),\s+as\s+high\s+or\s+higher\s+in\s+(\d+)\s+of\s+1,000", text)
    m2 = re.search(r"2\s+spacings\s+after\s+the\s+loudest:\s+([0-9.]+)\.\s+With\s+the\s+spacing\s+of\s+another\s+day\s+([0-9.]+),\s+as\s+high\s+or\s+higher\s+in\s+(\d+)\s+of\s+1,000", text)
    m3 = re.search(r"3\s+spacings\s+after\s+the\s+loudest:\s+([0-9.]+)\.\s+With\s+the\s+spacing\s+of\s+another\s+day\s+([0-9.]+),\s+as\s+high\s+or\s+higher\s+in\s+(\d+)\s+of\s+1,000", text)
    require(bool(m0 and m1 and m2 and m3), f"could not parse {path}")
    return {
        "trains": int(m0.group(1)), "days": int(m0.group(2)),
        "p1_ratio": float(m1.group(1)), "p1_null": float(m1.group(2)), "p1_exc": int(m1.group(3)),
        "p2_ratio": float(m2.group(1)), "p2_null": float(m2.group(2)), "p2_exc": int(m2.group(3)),
        "p3_ratio": float(m3.group(1)), "p3_null": float(m3.group(2)), "p3_exc": int(m3.group(3)),
    }


def scan_known_faults(root: pathlib.Path) -> tuple[list[str], int]:
    """Scan tools/known-faults.csv dynamically for Monterey/MARS entries and H3 IPI/ADC faults."""
    hits = []
    h3_ipi_faults = 0
    pat = re.compile(r"\b(?:s470m|s470o|mars|mbari|monterey)\b|monterey-|mars-", re.I)
    h3_ipi_pat = re.compile(r"\b(?:hydrophone\s*3|third\s+hydrophone|deployment\s*0?3|2025|2026|ipi|spacing|adc|calibrat)\b", re.I)
    with (root / "tools/known-faults.csv").open("r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            blob = " ".join([r["id"], r["sources"], r["recordings"], r["field"], r["fault"], r["evidence"]])
            if pat.search(blob):
                hits.append(r["id"])
                if h3_ipi_pat.search(blob):
                    h3_ipi_faults += 1
    return sorted(hits), h3_ipi_faults


# ---------------------------------------------------------------------------
# Exact stay.py mixture MLE + cluster-bootstrap alike_015 / excess_015
# ---------------------------------------------------------------------------

def assign_stay_clusters(day_nums: list[int]) -> list[int]:
    if not day_nums:
        return []
    clusters = [0]
    for i in range(1, len(day_nums)):
        clusters.append(clusters[-1] + (1 if day_nums[i] - day_nums[i - 1] > STAY_APART else 0))
    return clusters


def stay_loglik_for_p(p: float, own: list[float], other: list[float], w: list[float]) -> float:
    acc = 0.0
    q = 1.0 - p
    for ow, ot, wt in zip(own, other, w):
        val = p * ow + q * ot
        if val <= 0.0:
            return -math.inf
        acc += wt * math.log(val)
    return acc


def stay_analyze_subset(trains_large: list[dict], rng: random.Random, b_draws: int = B_BOOT, brute_force_p: bool = False) -> dict:
    items = []
    for t in trains_large:
        dn = day_num_2015(t["date"])
        h = t["hydrophone"]
        hr = 24.0 * dn + t["begin_s"] / 3600.0
        items.append((hr, dn, t["spacing_ms"], h))
    items.sort(key=lambda x: x[0])
    n = len(items)
    if n < 2:
        return {"n_trains": n, "n_days": len({x[1] for x in items}), "n_clusters": 0, "valid": False}

    hours = [x[0] for x in items]
    days = [x[1] for x in items]
    mss = [x[2] for x in items]
    hyds = [x[3] for x in items]
    clusters = assign_stay_clusters(days)
    n_clusters = clusters[-1] + 1
    n_days = len(set(days))

    windows = {"6_18": (6.0, 18.0), "48_120": (48.0, 120.0), "far": STAY_FAR}
    win_pairs = {k: [] for k in windows}
    max_off = 0.0
    for i in range(n):
        hi, di, mi, hyi, ci = hours[i], days[i], mss[i], hyds[i], clusters[i]
        for j in range(i + 1, n):
            gap = hours[j] - hi
            if gap >= STAY_FAR[1]:
                break
            if hyds[j] != hyi:
                continue
            off = abs(mss[j] - mi)
            if off > max_off:
                max_off = off
            dp = (di, days[j])
            cj = clusters[j]
            if 6.0 <= gap < 18.0:
                win_pairs["6_18"].append((off, dp, ci, cj))
            elif 48.0 <= gap < 120.0:
                win_pairs["48_120"].append((off, dp, ci, cj))
            elif STAY_FAR[0] <= gap < STAY_FAR[1]:
                win_pairs["far"].append((off, dp, ci, cj))

    win_weighted = {}
    win_cpair = {}
    for wk, plist in win_pairs.items():
        dp_counts = collections.Counter(p[1] for p in plist)
        w_list = []
        cp_agg = {}
        for off, dp, ci, cj in plist:
            w = 1.0 / dp_counts[dp]
            w_list.append((off, w))
            key = (ci, cj)
            rec = cp_agg.get(key)
            al = w if off < ALIKE_MS else 0.0
            if rec is None:
                cp_agg[key] = [w, al]
            else:
                rec[0] += w
                rec[1] += al
        win_weighted[wk] = (w_list, len(dp_counts), len({p[2] for p in plist}))
        win_cpair[wk] = [(ca, cb, val[0], val[1]) for (ca, cb), val in sorted(cp_agg.items())]

    if win_weighted["far"][1] == 0:
        return {"n_trains": n, "n_days": n_days, "n_clusters": n_clusters, "valid": False}

    size = int(round(max_off / STAY_FINE)) + 2
    hist = [0.0] * size
    for off, w in win_weighted["far"][0]:
        hist[int(round(off / STAY_FINE))] += w
    refl = hist[:0:-1] + hist
    m_len = len(refl)
    kern = [math.exp(-0.5 * (m * STAY_FINE / STAY_BAND) ** 2) for m in range(-40, 41)]
    two_raw = [0.0] * size
    for idx_out in range(size):
        pos = (size - 1) + idx_out
        acc = 0.0
        for km in range(-40, 41):
            rp = pos - km
            if 0 <= rp < m_len:
                acc += refl[rp] * kern[km + 40]
        two_raw[idx_out] = acc
    total_two = math.fsum(two_raw)
    two = [y / total_two / STAY_FINE for y in two_raw]

    def fit_mle(wk: str) -> tuple[float, float, float]:
        w_list = win_weighted[wk][0]
        if not w_list:
            return math.nan, math.nan, math.nan
        offs = [x[0] for x in w_list]
        ws = [x[1] for x in w_list]
        tot_w = math.fsum(ws)
        alike_rate = math.fsum(w for o, w in w_list if o < ALIKE_MS) / tot_w
        other = [two[int(round(o / STAY_FINE))] + 1e-9 for o in offs]
        best_ll = -math.inf
        best_p = 0.0
        best_s = math.nan
        c_norm = math.sqrt(2.0 / math.pi)
        for s in STAY_OWN:
            inv_s = 1.0 / s
            pref = c_norm * inv_s
            own = [pref * math.exp(-0.5 * (o * inv_s) ** 2) for o in offs]
            if brute_force_p:
                cur_best_ll = -math.inf
                cur_best_pi = 0
                for pi in range(101):
                    ll = stay_loglik_for_p(STAY_SHARE[pi], own, other, ws)
                    if ll > cur_best_ll:
                        cur_best_ll = ll
                        cur_best_pi = pi
            else:
                lo, hi = 0, 100
                while hi - lo > 3:
                    m1 = lo + (hi - lo) // 3
                    m2 = hi - (hi - lo) // 3
                    if stay_loglik_for_p(STAY_SHARE[m1], own, other, ws) < stay_loglik_for_p(STAY_SHARE[m2], own, other, ws):
                        lo = m1
                    else:
                        hi = m2
                cur_best_ll = -math.inf
                cur_best_pi = lo
                for pi in range(lo, hi + 1):
                    ll = stay_loglik_for_p(STAY_SHARE[pi], own, other, ws)
                    if ll > cur_best_ll:
                        cur_best_ll = ll
                        cur_best_pi = pi
            if cur_best_ll > best_ll:
                best_ll = cur_best_ll
                best_p = STAY_SHARE[cur_best_pi]
                best_s = s
        return best_p, best_s, alike_rate

    p_6_18, s_6_18, al_6_18 = fit_mle("6_18")
    p_48_120, s_48_120, al_48_120 = fit_mle("48_120")
    far_w = win_weighted["far"][0]
    al_far = math.fsum(w for o, w in far_w if o < ALIKE_MS) / math.fsum(w for _, w in far_w)
    ex_6_18 = al_6_18 - al_far if not math.isnan(al_6_18) else math.nan
    ex_48_120 = al_48_120 - al_far if not math.isnan(al_48_120) else math.nan

    cp_6 = win_cpair["6_18"]
    cp_48 = win_cpair["48_120"]
    cp_far = win_cpair["far"]
    d_al_6, d_al_48, d_al_far, d_ex_6, d_ex_48 = [], [], [], [], []
    for _ in range(b_draws):
        times = [0] * n_clusters
        for _j in range(n_clusters):
            times[rng.randrange(n_clusters)] += 1

        def eval_cp(cp_list):
            tw = aw = 0.0
            for ca, cb, w_tot, w_al in cp_list:
                ta = times[ca]
                if ta == 0:
                    continue
                mult = ta if ca == cb else ta * times[cb]
                if mult:
                    tw += mult * w_tot
                    aw += mult * w_al
            return aw / tw if tw > 0.0 else math.nan

        b_far = eval_cp(cp_far)
        b_6 = eval_cp(cp_6)
        b_48 = eval_cp(cp_48)
        if not math.isnan(b_far):
            d_al_far.append(b_far)
        if not math.isnan(b_6):
            d_al_6.append(b_6)
            if not math.isnan(b_far):
                d_ex_6.append(b_6 - b_far)
        if not math.isnan(b_48):
            d_al_48.append(b_48)
            if not math.isnan(b_far):
                d_ex_48.append(b_48 - b_far)

    def ci_or_na(arr):
        if len(arr) < int(0.95 * b_draws):
            return (math.nan, math.nan)
        return (quantile_type7(arr, 0.025), quantile_type7(arr, 0.975))

    return {
        "n_trains": n, "n_days": n_days, "n_clusters": n_clusters, "valid": True,
        "dp_6_18": win_weighted["6_18"][1], "cl_6_18": win_weighted["6_18"][2],
        "p_6_18": p_6_18, "s_6_18": s_6_18, "al_6_18": al_6_18, "al_6_18_ci": ci_or_na(d_al_6),
        "ex_6_18": ex_6_18, "ex_6_18_ci": ci_or_na(d_ex_6),
        "dp_48_120": win_weighted["48_120"][1], "cl_48_120": win_weighted["48_120"][2],
        "p_48_120": p_48_120, "s_48_120": s_48_120, "al_48_120": al_48_120, "al_48_120_ci": ci_or_na(d_al_48),
        "ex_48_120": ex_48_120, "ex_48_120_ci": ci_or_na(d_ex_48),
        "dp_far": win_weighted["far"][1], "al_far": al_far, "al_far_ci": ci_or_na(d_al_far),
    }


# ---------------------------------------------------------------------------
# Helpers for lengths alike(), pace visits(), C3 diel, and C5/C6 adjacency
# ---------------------------------------------------------------------------

def lengths_alike(records: list[tuple[str, float]]) -> tuple[float, int]:
    by_day = collections.defaultdict(list)
    for d, ms in records:
        by_day[d].append(ms)
    day_rates = []
    for d in sorted(by_day):
        xs = by_day[d]
        m = len(xs)
        if m > 1:
            pairs = m * (m - 1) // 2
            hits = sum(1 for i in range(m) for j in range(i + 1, m) if abs(xs[i] - xs[j]) < ALIKE_MS)
            day_rates.append(hits / pairs)
    return (mean(day_rates), len(day_rates)) if day_rates else (math.nan, 0)


def build_pace_visits(day_rows: list[tuple[str, int, float]]) -> list[dict]:
    active = sorted((d, tr, p) for d, tr, p in day_rows if tr > 0)
    if not active:
        return []
    visits = []
    cur = [active[0]]
    prev_dn = day_num_2015(active[0][0])
    for item in active[1:]:
        dn = day_num_2015(item[0])
        if dn - prev_dn > 2:
            visits.append(cur)
            cur = [item]
        else:
            cur.append(item)
        prev_dn = dn
    visits.append(cur)
    out = []
    for vid, vdays in enumerate(visits, 1):
        logs = [math.log(p) for _, _, p in vdays]
        w_frac = sum(1 for d, _, _ in vdays if is_winter(d)) / len(vdays)
        dates = [d for d, _, _ in vdays]
        out.append({
            "vid": vid, "first": dates[0], "last": dates[-1], "dates": dates,
            "days": len(vdays), "log": mean(logs), "winter": w_frac > 0.5,
            "hydrophone": hydrophone_of(dates[0]),
            "touches_h3_anom": any(in_h3_anom(d) for d in dates),
        })
    return out


def pace_ratio_boot(visits: list[dict], rng: random.Random, b_draws: int = B_BOOT) -> dict:
    w = [v["log"] for v in visits if v["winter"]]
    s = [v["log"] for v in visits if not v["winter"]]
    if not w or not s:
        return {"n_w": len(w), "n_s": len(s), "w_s": math.nan, "s_s": math.nan, "ratio": math.nan, "lo": math.nan, "hi": math.nan, "below": 0}
    mw, ms = mean(w), mean(s)
    nw, ns = len(w), len(s)
    diffs = []
    below = 0
    for _ in range(b_draws):
        d = math.fsum(w[rng.randrange(nw)] for _j in range(nw)) / nw - math.fsum(s[rng.randrange(ns)] for _j in range(ns)) / ns
        diffs.append(d)
        if d < 0.0:
            below += 1
    return {
        "n_w": nw, "n_s": ns, "w_s": math.exp(mw), "s_s": math.exp(ms),
        "ratio": math.exp(mw - ms),
        "lo": math.exp(quantile_type7(diffs, 0.025)), "hi": math.exp(quantile_type7(diffs, 0.975)),
        "below": below,
    }


def pace_pooled_within_hydrophone(visits: list[dict], rng: random.Random, b_draws: int = B_BOOT) -> dict:
    groups = []
    for h in (2, 3):
        vh = [v for v in visits if v["hydrophone"] == h]
        w = [v["log"] for v in vh if v["winter"]]
        s = [v["log"] for v in vh if not v["winter"]]
        if not w or not s:
            return {"ratio": math.nan, "lo": math.nan, "hi": math.nan, "below": 0}
        groups.append((w, s, len(w) * len(s) / (len(w) + len(s))))
    tot_wt = math.fsum(g[2] for g in groups)
    obs_diff = math.fsum((mean(w) - mean(s)) * wt for w, s, wt in groups) / tot_wt
    diffs = []
    below = 0
    for _ in range(b_draws):
        acc = 0.0
        for w, s, wt in groups:
            nw, ns = len(w), len(s)
            acc += (math.fsum(w[rng.randrange(nw)] for _j in range(nw)) / nw - math.fsum(s[rng.randrange(ns)] for _j in range(ns)) / ns) * wt
        d = acc / tot_wt
        diffs.append(d)
        if d < 0.0:
            below += 1
    return {
        "ratio": math.exp(obs_diff),
        "lo": math.exp(quantile_type7(diffs, 0.025)), "hi": math.exp(quantile_type7(diffs, 0.975)),
        "below": below,
    }


def eval_adjacency_single(
    s_start: float,
    s_end: float,
    s_day: int,
    reg_by_day: dict[int, list[tuple[float, float, dict]]],
    allowed_days: set[int],
    hyd_by_day: dict[int, int],
    allow_cross_midnight: bool = True,
) -> tuple[float, float, dict | None, dict | None, bool, bool, int]:
    sh = hyd_by_day[s_day]
    cand_days = [s_day]
    if allow_cross_midnight:
        if (s_day - 1) in allowed_days and hyd_by_day.get(s_day - 1) == sh:
            cand_days.append(s_day - 1)
        if (s_day + 1) in allowed_days and hyd_by_day.get(s_day + 1) == sh:
            cand_days.append(s_day + 1)

    dt_prev = math.inf
    dt_next = math.inf
    prev_rec = None
    next_rec = None
    prev_cross = False
    next_cross = False
    overlaps = 0
    for d in cand_days:
        for r_start, r_end, rec in reg_by_day.get(d, ()):
            if r_end <= s_start:
                gap = s_start - r_end
                if gap < dt_prev:
                    dt_prev = gap
                    prev_rec = rec
                    prev_cross = (d != s_day)
            elif r_start >= s_end:
                gap = r_start - s_end
                if gap < dt_next:
                    dt_next = gap
                    next_rec = rec
                    next_cross = (d != s_day)
            else:
                overlaps += 1
    return dt_prev, dt_next, prev_rec, next_rec, prev_cross, next_cross, overlaps


def circular_day_gap(s_b: float, s_e: float, r_b: float, r_e: float, shift: float) -> float:
    rb = (r_b + shift) % 86400.0
    re_ = (r_e + shift) % 86400.0
    s_len = s_e - s_b
    r_len = r_e - r_b
    if ((rb - s_b) % 86400.0) <= s_len or ((s_b - rb) % 86400.0) <= r_len:
        return 0.0
    gap_after = (rb - s_e) % 86400.0
    gap_before = (s_b - re_) % 86400.0
    return gap_after if gap_after < gap_before else gap_before


def eval_diel_comparison(s_rows: list[dict], r_rows: list[dict], rng: random.Random, b_draws: int = B_BOOT, p_draws: int = P_PERM) -> dict:
    """Compare diel night share of slow vs regular trains with week bootstrap, true week-block sign-flip, and within-week perm."""
    ns_s = sum(1 for t in s_rows if t["alt_deg"] < 0.0) / len(s_rows)
    ns_r = sum(1 for t in r_rows if t["alt_deg"] < 0.0) / len(r_rows)
    diff_ns = ns_s - ns_r
    by_wk = collections.defaultdict(list)
    for t in s_rows:
        by_wk[t["iso_week"]].append((True, t["alt_deg"] < 0.0))
    for t in r_rows:
        by_wk[t["iso_week"]].append((False, t["alt_deg"] < 0.0))
    lo_ns, hi_ns, _ = boot_one_sample(
        by_wk,
        lambda rs: (
            (sum(1 for is_s, ng in rs if is_s and ng) / sum(1 for is_s, _ in rs if is_s))
            - (sum(1 for is_s, ng in rs if (not is_s) and ng) / sum(1 for is_s, _ in rs if not is_s))
            if any(is_s for is_s, _ in rs) and any(not is_s for is_s, _ in rs)
            else math.nan
        ),
        rng,
        b_draws=b_draws,
    )
    # 1. Within-week conditional permutation (preserving exact week slow/regular counts)
    wk_items = []
    for w in sorted(by_wk):
        items_w = by_wk[w]
        wk_items.append((sum(1 for is_s, _ in items_w if is_s), [1 if ng else 0 for _, ng in items_w]))
    tot_s, tot_r = len(s_rows), len(r_rows)
    tot_ng = sum(sum(x[1]) for x in wk_items)
    exc_within = 0
    for _ in range(p_draws):
        s_ng = 0
        for n_sw, ngs_w in wk_items:
            if n_sw == 0:
                continue
            if n_sw == len(ngs_w):
                s_ng += sum(ngs_w)
            else:
                perm_w = list(ngs_w)
                rng.shuffle(perm_w)
                s_ng += sum(perm_w[:n_sw])
        d_p = s_ng / tot_s - (tot_ng - s_ng) / tot_r
        if abs(d_p) >= abs(diff_ns) - 1e-12:
            exc_within += 1
    p_within = (exc_within + 1) / (p_draws + 1)

    # 2. True ISO-week-block clustered exchangeability permutation (whole-week slow<->regular swap sign-flip)
    wk_deltas_wt = []
    wk_deltas_eq = []
    wt_sum = 0.0
    for w in sorted(by_wk):
        items_w = by_wk[w]
        s_w = [1.0 if ng else 0.0 for is_s, ng in items_w if is_s]
        r_w = [1.0 if ng else 0.0 for is_s, ng in items_w if not is_s]
        if s_w and r_w:
            dw = mean(s_w) - mean(r_w)
            wt = len(s_w) * len(r_w) / (len(s_w) + len(r_w))
            wk_deltas_wt.append(wt * dw)
            wk_deltas_eq.append(dw)
            wt_sum += wt
    obs_wk_wt = math.fsum(wk_deltas_wt)
    obs_wk_eq = math.fsum(wk_deltas_eq)
    diff_wk_blk = obs_wk_wt / wt_sum if wt_sum > 0.0 else math.nan
    diff_wk_eq = obs_wk_eq / len(wk_deltas_eq) if wk_deltas_eq else math.nan
    exc_blk_wt = sum(1 for _ in range(p_draws) if abs(math.fsum(v if rng.randrange(2) else -v for v in wk_deltas_wt)) >= abs(obs_wk_wt) - 1e-12)
    exc_blk_eq = sum(1 for _ in range(p_draws) if abs(math.fsum(v if rng.randrange(2) else -v for v in wk_deltas_eq)) >= abs(obs_wk_eq) - 1e-12)
    p_blk_wt = (exc_blk_wt + 1) / (p_draws + 1)
    p_blk_eq = (exc_blk_eq + 1) / (p_draws + 1)

    return {
        "n_slow": tot_s, "night_slow": ns_s, "r_slow": diel_r([t["utc_h"] for t in s_rows]),
        "n_reg": tot_r, "night_reg": ns_r, "r_reg": diel_r([t["utc_h"] for t in r_rows]),
        "diff": diff_ns, "ci": (lo_ns, hi_ns),
        "diff_wk_blk": diff_wk_blk, "p_wk_blk": p_blk_wt,
        "diff_wk_eq": diff_wk_eq, "p_wk_eq": p_blk_eq,
        "p_within_wk": p_within,
        "mixed_wks": len(wk_deltas_eq),
        "pst_q_slow": [sum(1 for t in s_rows if pst_quadrant(t["utc_h"]) == q) for q in range(4)],
        "pst_q_reg": [sum(1 for t in r_rows if pst_quadrant(t["utc_h"]) == q) for q in range(4)],
    }


def exact_rademacher_p(int_vals: list[int]) -> float:
    """Exact two-sided Rademacher sign-flip p-value via dynamic programming over integer week sums."""
    nz = [abs(int(v)) for v in int_vals if int(v) != 0]
    if not nz:
        return 1.0
    obs = abs(sum(int(v) for v in int_vals))
    dp = {0: 1}
    for v in nz:
        ndp: dict[int, int] = {}
        for s, c in dp.items():
            s1 = s + v
            s2 = s - v
            ndp[s1] = ndp.get(s1, 0) + c
            ndp[s2] = ndp.get(s2, 0) + c
        dp = ndp
    tot = 1 << len(nz)
    exc = sum(c for s, c in dp.items() if abs(s) >= obs)
    return exc / tot


def fmt_p_exact(val: float) -> str:
    if val is None or math.isnan(val) or math.isinf(val):
        return "NA"
    return f"{val:.6f}" if val >= 1e-5 else f"{val:.3e}"


def run_adjacency_block_core(
    s_rows: list[dict],
    reg_by_dn: dict[int, list[tuple[float, float, dict]]],
    allowed_days: set[int],
    hyd_by_dn: dict[int, int],
    date_by_dn: dict[int, str],
    horizon: float,
    rng: random.Random,
    allow_cross: bool = True,
    run_nulls: bool = True,
    b_draws: int = B_BOOT,
    p_wk_draws: int = P_WEEK_PERM,
    p_circ_draws: int = P_CIRC,
    p_sf_draws: int = P_PERM,
) -> dict:
    recs = []
    tot_overlaps = 0
    cross_pairs_cnt = 0
    cross_trains_cnt = 0
    cross_only_cnt = 0
    for s in s_rows:
        dn = day_num_2023(s["date"])
        ts = dn * 86400.0 + s["begin_s"]
        te = dn * 86400.0 + s["end_s"]
        dp, dnxt, prec, nrec, _, _, ov = eval_adjacency_single(
            ts, te, dn, reg_by_dn, allowed_days, hyd_by_dn, allow_cross_midnight=allow_cross
        )
        tot_overlaps += ov
        hp = dp <= horizon
        hn = dnxt <= horizon
        any_a = hp or hn
        c_here = 0
        if allow_cross:
            sh = hyd_by_dn[dn]
            for cd in (dn - 1, dn + 1):
                if cd in allowed_days and hyd_by_dn.get(cd) == sh:
                    for r_start, r_end, _ in reg_by_dn.get(cd, ()):
                        gap = (ts - r_end) if r_end <= ts else ((r_start - te) if r_start >= te else 0.0)
                        if gap <= horizon:
                            c_here += 1
        cross_pairs_cnt += c_here
        if c_here > 0:
            cross_trains_cnt += 1
        dp_nc, dnxt_nc, _, _, _, _, _ = eval_adjacency_single(
            ts, te, dn, reg_by_dn, allowed_days, hyd_by_dn, allow_cross_midnight=False
        )
        if any_a and not ((dp_nc <= horizon) or (dnxt_nc <= horizon)):
            cross_only_cnt += 1
        recs.append({
            "s": s, "dn": dn, "ts": ts, "te": te,
            "dp": dp, "dnxt": dnxt, "prec": prec, "nrec": nrec,
            "hp": hp, "hn": hn, "any": any_a,
        })

    n_s = len(recs)
    n_br = sum(1 for r in recs if r["hp"] and r["hn"])
    n_fo = sum(1 for r in recs if (not r["hp"]) and r["hn"])
    n_po = sum(1 for r in recs if r["hp"] and (not r["hn"]))
    n_is = sum(1 for r in recs if (not r["hp"]) and (not r["hn"]))
    any_rate = (n_s - n_is) / n_s
    hp_rate = sum(1 for r in recs if r["hp"]) / n_s
    hn_rate = sum(1 for r in recs if r["hn"]) / n_s
    asym_tw = hn_rate - hp_rate

    # Day-equal-weighted any, has_next, has_prev, asym
    by_d_any = collections.defaultdict(list)
    by_d_hn = collections.defaultdict(list)
    by_d_hp = collections.defaultdict(list)
    by_d_as = collections.defaultdict(list)
    for r in recs:
        d = r["s"]["date"]
        by_d_any[d].append(1.0 if r["any"] else 0.0)
        by_d_hn[d].append(1.0 if r["hn"] else 0.0)
        by_d_hp[d].append(1.0 if r["hp"] else 0.0)
        by_d_as[d].append(float(int(r["hn"]) - int(r["hp"])))
    any_dw = mean([mean(v) for v in by_d_any.values()])
    hn_dw = mean([mean(v) for v in by_d_hn.values()])
    hp_dw = mean([mean(v) for v in by_d_hp.values()])
    asym_dw = mean([mean(v) for v in by_d_as.values()])

    strict_next = sum(1 for r in recs if r["any"] and r["dnxt"] < r["dp"])
    strict_prev = sum(1 for r in recs if r["any"] and r["dp"] < r["dnxt"])
    nearest_next_sh = strict_next / (strict_next + strict_prev) if (strict_next + strict_prev) > 0 else math.nan

    wk_any = collections.defaultdict(lambda: [0.0, 0.0])
    wk_asym = collections.defaultdict(lambda: [0.0, 0.0])
    wk_asym_sum = collections.defaultdict(float)
    wk_day_asym = collections.defaultdict(lambda: [0.0, 0.0])
    for r in recs:
        w = r["s"]["iso_week"]
        wk_any[w][0] += 1.0 if r["any"] else 0.0
        wk_any[w][1] += 1.0
        diff_i = float(int(r["hn"]) - int(r["hp"]))
        wk_asym[w][0] += diff_i
        wk_asym[w][1] += 1.0
        wk_asym_sum[w] += diff_i
    for d, vals in by_d_as.items():
        w = iso_week_key(d)
        wk_day_asym[w][0] += mean(vals)
        wk_day_asym[w][1] += 1.0

    any_lo, any_hi, _ = boot_one_sample_weighted_sums({k: (v[0], v[1]) for k, v in wk_any.items()}, rng, b_draws=b_draws)
    as_lo, as_hi, _ = boot_one_sample_weighted_sums({k: (v[0], v[1]) for k, v in wk_asym.items()}, rng, b_draws=b_draws)
    as_dw_lo, as_dw_hi, _ = boot_one_sample_weighted_sums({k: (v[0], v[1]) for k, v in wk_day_asym.items()}, rng, b_draws=b_draws)

    w_vals = [wk_asym_sum[w] for w in sorted(wk_asym_sum)]
    s_obs = math.fsum(w_vals)
    exc_sf = sum(1 for _ in range(p_sf_draws) if abs(math.fsum(v if rng.randrange(2) else -v for v in w_vals)) >= abs(s_obs) - 1e-12)
    p_sf = (exc_sf + 1) / (p_sf_draws + 1)
    p_sf_exact = exact_rademacher_p([int(round(v)) for v in w_vals])

    wd_vals = [wk_day_asym[w][0] for w in sorted(wk_day_asym)]
    sd_obs = math.fsum(wd_vals)
    exc_sfd = sum(1 for _ in range(p_sf_draws) if abs(math.fsum(v if rng.randrange(2) else -v for v in wd_vals)) >= abs(sd_obs) - 1e-12)
    p_sf_dw = (exc_sfd + 1) / (p_sf_draws + 1)

    out = {
        "recs": recs, "n": n_s, "overlaps": tot_overlaps,
        "cross_pairs": cross_pairs_cnt, "cross_trains": cross_trains_cnt, "cross_only": cross_only_cnt,
        "br": n_br, "fo": n_fo, "po": n_po, "iso": n_is,
        "any_rate": any_rate, "any_ci": (any_lo, any_hi), "has_next": hn_rate, "has_prev": hp_rate,
        "any_dw": any_dw, "has_next_dw": hn_dw, "has_prev_dw": hp_dw,
        "nearest_next_sh": nearest_next_sh,
        "asym_tw": asym_tw, "asym_ci": (as_lo, as_hi), "p_sf": p_sf, "p_sf_exact": p_sf_exact,
        "asym_dw": asym_dw, "asym_dw_ci": (as_dw_lo, as_dw_hi), "p_sf_dw": p_sf_dw,
    }
    if not run_nulls:
        return out

    # Null 1a: 8-lag calendar week-shift control
    wk_ex = collections.defaultdict(lambda: [0.0, 0.0])
    obs_m_list = []
    null_m_list = []
    for r in recs:
        dn = r["dn"]
        sh = hyd_by_dn[dn]
        s_b = r["s"]["begin_s"]
        s_e = r["s"]["end_s"]
        lag_hits = []
        for lag in WEEK_SHIFTS:
            dt = dn + lag
            if dt not in allowed_days or hyd_by_dn.get(dt) != sh:
                continue
            dp_l, dn_l, _, _, _, _, _ = eval_adjacency_single(
                dt * 86400.0 + s_b, dt * 86400.0 + s_e, dt, reg_by_dn, allowed_days, hyd_by_dn, allow_cross_midnight=allow_cross
            )
            lag_hits.append(1.0 if (dp_l <= horizon or dn_l <= horizon) else 0.0)
        if lag_hits:
            o_v = 1.0 if r["any"] else 0.0
            n_v = mean(lag_hits)
            obs_m_list.append(o_v)
            null_m_list.append(n_v)
            w = r["s"]["iso_week"]
            wk_ex[w][0] += (o_v - n_v)
            wk_ex[w][1] += 1.0
    obs_matched = mean(obs_m_list)
    null_shift = mean(null_m_list)
    ex_shift = obs_matched - null_shift
    ex_lo, ex_hi, _ = boot_one_sample_weighted_sums({k: (v[0], v[1]) for k, v in wk_ex.items()}, rng, b_draws=b_draws)

    # Null 1b: Period-clipped (hydrophone, winter, iso_week) stratified permutation (preserves exact season of boundary weeks!)
    blk_to_days = collections.defaultdict(dict)
    wks_seasons = collections.defaultdict(set)
    for dn in sorted(allowed_days):
        d_str = date_by_dn[dn]
        h_d = hyd_by_dn[dn]
        w_d = is_winter(d_str)
        wk = iso_week_key(d_str)
        wd = parse_date(d_str).weekday()
        blk_to_days[(h_d, w_d, wk)][wd] = dn
        wks_seasons[(h_d, wk)].add(w_d)
    split_season_wks = sum(1 for ss in wks_seasons.values() if len(ss) > 1)

    strata_blks = collections.defaultdict(list)
    for blk in sorted(blk_to_days):
        strata_blks[(blk[0], blk[1])].append(blk)

    s_w_meta = []
    for r in recs:
        d_str = r["s"]["date"]
        blk = (hyd_by_dn[r["dn"]], is_winter(d_str), iso_week_key(d_str))
        s_w_meta.append((blk, parse_date(d_str).weekday(), r["s"]["begin_s"], r["s"]["end_s"], 1.0 if r["any"] else 0.0))

    exc_wp = 0
    wp_means = []
    for _ in range(p_wk_draws):
        blk_map = {}
        for blks in strata_blks.values():
            shuf = list(blks)
            rng.shuffle(shuf)
            for b_src, b_dst in zip(blks, shuf):
                blk_map[b_src] = b_dst
        p_hits = 0.0
        o_hits = 0.0
        m_cnt = 0
        for blk, wd, sb, se, oa in s_w_meta:
            dst_blk = blk_map.get(blk)
            if dst_blk is None:
                continue
            dt = blk_to_days[dst_blk].get(wd)
            if dt is None:
                continue
            dp_p, dn_p, _, _, _, _, _ = eval_adjacency_single(
                dt * 86400.0 + sb, dt * 86400.0 + se, dt, reg_by_dn, allowed_days, hyd_by_dn, allow_cross_midnight=allow_cross
            )
            p_hits += 1.0 if (dp_p <= horizon or dn_p <= horizon) else 0.0
            o_hits += oa
            m_cnt += 1
        if m_cnt > 0:
            pr = p_hits / m_cnt
            or_ = o_hits / m_cnt
            wp_means.append(pr)
            if pr >= or_ - 1e-12:
                exc_wp += 1
    p_wp = (exc_wp + 1) / (p_wk_draws + 1)

    # Null 2a: Within-day circular-shift control on mixed days
    s_by_md = collections.defaultdict(list)
    r_by_md = collections.defaultdict(list)
    for r in recs:
        dn = r["dn"]
        if dn in reg_by_dn and reg_by_dn[dn]:
            s_by_md[dn].append((r["s"]["begin_s"], r["s"]["end_s"]))
    for dn in s_by_md:
        r_by_md[dn] = [(rec["begin_s"], rec["end_s"]) for _, _, rec in reg_by_dn[dn]]
    md_days = sorted(s_by_md)
    n_md_s = sum(len(s_by_md[dn]) for dn in md_days)

    def eval_circ(shifts: dict[int, float]) -> float:
        if n_md_s == 0:
            return math.nan
        hits = 0
        for dn in md_days:
            u = shifts[dn]
            rlist = r_by_md[dn]
            for sb, se in s_by_md[dn]:
                for rb, re_ in rlist:
                    if circular_day_gap(sb, se, rb, re_, u) <= horizon:
                        hits += 1
                        break
        return hits / n_md_s

    obs_circ = eval_circ({dn: 0.0 for dn in md_days})
    circ_vals = []
    exc_circ = 0
    if n_md_s > 0:
        for _ in range(p_circ_draws):
            sh_map = {dn: rng.random() * 86400.0 for dn in md_days}
            cv = eval_circ(sh_map)
            circ_vals.append(cv)
            if cv >= obs_circ - 1e-12:
                exc_circ += 1
    p_circ = (exc_circ + 1) / (p_circ_draws + 1) if n_md_s > 0 else math.nan
    circ_mean = mean(circ_vals)
    ex_circ = obs_circ - circ_mean if not math.isnan(obs_circ) else math.nan

    out.update({
        "matched_n": len(obs_m_list), "obs_matched": obs_matched, "shift_mean": null_shift,
        "ex_shift": ex_shift, "shift_ci": (ex_lo, ex_hi),
        "split_season_wks": split_season_wks, "wk_perm_mean": mean(wp_means), "p_wk_perm": p_wp,
        "mixed_n": n_md_s, "obs_circ": obs_circ, "circ_mean": circ_mean, "ex_circ": ex_circ, "p_circ": p_circ,
    })
    return out


# ---------------------------------------------------------------------------
# Main analysis pipeline
# ---------------------------------------------------------------------------

def run_pipeline(root: pathlib.Path = ROOT) -> tuple[list[str], dict]:
    lines: list[str] = [
        "# Monterey 2026 (#5612) H3 IPI Anomaly & 1,898 Slow Trains Audit Summary",
        "# Frozen plan: experiments/monterey-2026-audit/plan.md",
        "",
    ]

    # -----------------------------------------------------------------------
    # Module A: Non-disableable fail-closed SHA-256 and #5612 baseline gate
    # -----------------------------------------------------------------------
    n_verified = verify_hashes(root, EXPECTED_HASHES)
    ed_rows = load_every_day(root)
    tr_5612 = load_trains_5612(root)
    tr_4622 = load_trains_4622(root)
    slow_5612 = load_slow_csv(root / "experiments/monterey-2026/slow-trains.csv")
    slow_1922 = load_slow_csv(root / "experiments/monterey-lengths/slow-trains.csv")
    slow_1518 = load_slow_csv(root / "experiments/monterey-sizes/between-trains.csv")
    new_pace = load_new_pace(root)
    q_h2 = load_quiet(root / "experiments/monterey-2026/quiet-until-2024.csv")
    q_h3 = load_quiet(root / "experiments/monterey-2026/quiet-from-2025.csv")
    p_h2 = parse_pulses_txt(root / "experiments/monterey-2026/pulses-second.txt")
    p_h3 = parse_pulses_txt(root / "experiments/monterey-2026/pulses-third.txt")
    kf_hits, kf_h3_ipi = scan_known_faults(root)

    ed_by_date = {r["date"]: r for r in ed_rows}
    require(len(ed_by_date) == len(ed_rows), "duplicate dates in every-day.csv")

    n_dates = len(ed_rows)
    n_counted = sum(1 for r in ed_rows if r["sound"] == "counted")
    n_nofile = sum(1 for r in ed_rows if r["sound"] == "no file")
    n_notcounted = sum(1 for r in ed_rows if r["sound"] == "not counted")
    counted_rows = [r for r in ed_rows if r["sound"] == "counted"]
    n_whales_all = sum(r["whales"] for r in counted_rows)
    n_both_rt = sum(1 for r in counted_rows if r["rows"] > 0 and r["trains"] > 0)
    n_neither_rt = sum(1 for r in counted_rows if r["rows"] == 0 and r["trains"] == 0)
    n_row_only = sum(1 for r in counted_rows if r["rows"] > 0 and r["trains"] == 0)
    n_train_only = sum(1 for r in counted_rows if r["rows"] == 0 and r["trains"] > 0)
    counted_2326 = [r for r in counted_rows if r["date"] >= "2023-01-01"]
    n_days_2326 = len(counted_2326)
    n_whales_2326 = sum(r["whales"] for r in counted_2326)
    n_trains_2326_ed = sum(r["trains"] for r in counted_2326)
    n_trains_newpace = sum(r["trains"] for r in new_pace)
    oct25_jan26 = [r for r in counted_rows if "2025-10-01" <= r["date"] <= "2026-01-31"]
    n_oct_jan_days = len(oct25_jan26)
    n_oct_jan_whales = sum(r["whales"] for r in oct25_jan26)
    gap_counted = sum(1 for r in counted_rows if "2024-08-08" <= r["date"] <= "2025-04-09")

    require((n_dates, n_counted, n_nofile, n_notcounted) == (4141, 3799, 329, 13), "every-day sound breakdown mismatch")
    require((n_whales_all, n_both_rt, n_neither_rt, n_row_only, n_train_only) == (1842, 1275, 1954, 567, 3), "every-day rules mismatch")
    require((n_days_2326, n_whales_2326, n_trains_2326_ed) == (1159, 630, 17199), "every-day 2023-2026 mismatch")
    require(len(new_pace) == 1159 and len({r["date"] for r in new_pace}) == 1159 and n_trains_newpace == 17199, "new-pace.csv count/duplicate mismatch")
    require({r["date"] for r in new_pace} == {r["date"] for r in counted_2326}, "new-pace date set mismatch vs every-day 2023-2026")
    for r in new_pace:
        edr = ed_by_date[r["date"]]
        require(edr["trains"] == r["trains"], f"new-pace trains mismatch on {r['date']}")
        if r["trains"] == 0:
            require(r["pace"] is None and edr["pace_s"] is None, f"new-pace empty pace mismatch on {r['date']}")
        else:
            require(r["pace"] is not None and edr["pace_s"] is not None and abs(r["pace"] - edr["pace_s"]) <= 1e-9, f"new-pace pace_s mismatch on {r['date']}")
    require((n_oct_jan_whales, n_oct_jan_days) == (115, 123), "Oct 2025 - Jan 2026 count mismatch")
    require(gap_counted == 0, "unexpected counted day in hydrophone gap")
    for r in counted_rows:
        require(r["hydrophone"] == hydrophone_of(r["date"]), f"hydrophone mismatch on {r['date']}")

    n_tr_5612 = len(tr_5612)
    n_tr_5612_days = len({t["date"] for t in tr_5612})
    n_tr_5612_sp = sum(1 for t in tr_5612 if t["spacing_ms"] is not None)
    tr_5612_large = [t for t in tr_5612 if t["spacing_ms"] is not None and t["spacing_ms"] >= LARGE_MS]
    n_tr_5612_large = len(tr_5612_large)
    n_tr_5612_large_days = len({t["date"] for t in tr_5612_large})
    stay_clusters_5612 = assign_stay_clusters(sorted(day_num_2015(t["date"]) for t in tr_5612_large))[-1] + 1

    tr_2326 = [t for t in tr_5612 if t["date"] >= "2023-01-01"]
    n_tr_2326 = len(tr_2326)
    n_tr_2326_days = len({t["date"] for t in tr_2326})
    n_tr_2326_loud = sum(1 for t in tr_2326 if t["loud_clicks"] >= LOUD_MIN)
    n_tr_2326_sp = sum(1 for t in tr_2326 if t["spacing_ms"] is not None)
    n_tr_2326_large_w = sum(1 for t in tr_2326 if t["spacing_ms"] is not None and t["spacing_ms"] >= LARGE_MS and t["winter"])
    n_tr_2326_large_s = sum(1 for t in tr_2326 if t["spacing_ms"] is not None and t["spacing_ms"] >= LARGE_MS and not t["winter"])

    require((n_tr_5612, n_tr_5612_days, n_tr_5612_sp) == (8376, 583, 2150), "trains.csv.gz baseline mismatch")
    require((n_tr_5612_large, n_tr_5612_large_days, stay_clusters_5612) == (1260, 306, 64), "trains.csv.gz stay baseline mismatch")
    require((n_tr_2326, n_tr_2326_days, n_tr_2326_loud, n_tr_2326_sp) == (6819, 454, 5377, 1763), "trains 2023-2026 lengths baseline mismatch")
    require((n_tr_2326_large_w, n_tr_2326_large_s) == (473, 574), "trains 2023-2026 large seasonal baseline mismatch")

    n_tr_4622 = len(tr_4622)
    tr_4622_large = [t for t in tr_4622 if t["spacing_ms"] is not None and t["spacing_ms"] >= LARGE_MS]
    overlap_4622_5612 = len({t["date"] for t in tr_4622} & {t["date"] for t in tr_5612})
    require((n_tr_4622, len(tr_4622_large), len({t["date"] for t in tr_4622_large}), overlap_4622_5612) == (6840, 733, 183, 0), "monterey-lengths/trains.csv baseline mismatch")

    n_slow = len(slow_5612)
    n_slow_days = len({s["date"] for s in slow_5612})
    n_slow_sum = sum(1 for s in slow_5612 if not s["winter"])
    n_slow_sum_days = len({s["date"] for s in slow_5612 if not s["winter"]})
    n_half_gt = sum(1 for s in slow_5612 if s["half"] > 0.5)
    n_thirds_gt = sum(1 for s in slow_5612 if s["thirds"] > 0.5)
    n_missed = sum(1 for s in slow_5612 if s["half"] > 0.5 or s["thirds"] > 0.5)
    n_missed_sum = sum(1 for s in slow_5612 if (s["half"] > 0.5 or s["thirds"] > 0.5) and not s["winter"])
    require((n_slow, n_slow_days, n_slow_sum, n_slow_sum_days) == (1898, 305, 1341, 169), "slow-trains.csv baseline mismatch")
    require((n_half_gt, n_thirds_gt, n_missed, n_missed_sum) == (4, 6, 10, 4), "slow-trains.csv missed screen mismatch")
    require(len({(s["date"], s["begin"], s["end"]) for s in slow_5612}) == len(slow_5612), "duplicate keys in slow-trains.csv")
    require(len(slow_1518) == 463 and len(slow_1922) == 841, "historical slow-trains baseline mismatch")

    # 1-to-1 join slow-trains.csv -> trains.csv.gz (2023-2026) + exact ID set equality with pace_s >= 1.1
    tr_2326_by_date = collections.defaultdict(list)
    for t in tr_2326:
        tr_2326_by_date[t["date"]].append(t)

    matched_tr_ids = set()
    slow_joined = []
    for s in slow_5612:
        cands = [
            t for t in tr_2326_by_date[s["date"]]
            if abs(t["begin_s"] - s["begin"]) <= 0.002 and abs(t["end_s"] - s["end"]) <= 0.002
        ]
        require(len(cands) == 1, f"slow train {s['date']} {s['begin']} matched {len(cands)} trains in trains.csv.gz")
        mt = cands[0]
        require(mt["idx"] not in matched_tr_ids, f"duplicate match for train idx {mt['idx']}")
        matched_tr_ids.add(mt["idx"])
        rec = dict(s)
        rec["tr_idx"] = mt["idx"]
        rec["begin_s"] = mt["begin_s"]
        rec["end_s"] = mt["end_s"]
        rec["pace_s"] = mt["pace_s"]
        rec["loud_clicks"] = mt["loud_clicks"]
        rec["spacing_ms"] = mt["spacing_ms"]
        rec["utc_h"] = mt["utc_h"]
        rec["alt_deg"] = mt["alt_deg"]
        rec["missed_screen"] = (s["half"] > 0.5 or s["thirds"] > 0.5)
        rec["day_trains_total"] = ed_by_date[s["date"]]["trains"]
        slow_joined.append(rec)

    pace_ge11_ids = {t["idx"] for t in tr_2326 if t["pace_s"] >= 1.1}
    require(len(slow_joined) == 1898 and matched_tr_ids == pace_ge11_ids, "slow-trains matched ID set != trains.csv.gz pace_s >= 1.1 ID set")

    # Join historical slow-trains (2015-2018 and 2019-2022) to monterey-lengths/trains.csv (tol 0.01 s) for historical loud_clicks
    tr_4622_by_date = collections.defaultdict(list)
    for t in tr_4622:
        tr_4622_by_date[t["date"]].append(t)

    def attach_hist_loud(srows: list[dict]) -> int:
        used = set()
        matched = 0
        for s in srows:
            cands = [
                t for t in tr_4622_by_date[s["date"]]
                if t["idx"] not in used and abs(t["begin_s"] - s["begin"]) <= 0.01 and abs(t["end_s"] - s["end"]) <= 0.01
            ]
            if len(cands) == 1:
                used.add(cands[0]["idx"])
                s["loud_clicks"] = cands[0]["loud_clicks"]
                s["pace_s"] = cands[0]["pace_s"]
                matched += 1
            else:
                s["loud_clicks"] = None
                s["pace_s"] = s["pace"]
        return matched

    hist_1518_matched = attach_hist_loud(slow_1518)
    hist_1922_matched = attach_hist_loud(slow_1922)

    q_h2_loud = [r for r in q_h2 if r["loud_sounds"] >= LOUD_MIN]
    q_h3_loud = [r for r in q_h3 if r["loud_sounds"] >= LOUD_MIN]
    q_h2_large_n = sum(1 for r in q_h2_loud if r["spacing_ms"] is not None and r["spacing_ms"] >= LARGE_MS)
    q_h3_large_n = sum(1 for r in q_h3_loud if r["spacing_ms"] is not None and r["spacing_ms"] >= LARGE_MS)
    require((len(q_h2_loud), len({r["date"] for r in q_h2_loud}), q_h2_large_n) == (151, 82, 0), "quiet-until-2024 baseline mismatch")
    require((len(q_h3_loud), len({r["date"] for r in q_h3_loud}), q_h3_large_n) == (111, 59, 2), "quiet-from-2025 baseline mismatch")
    require((p_h2["trains"], p_h2["days"], p_h2["p2_ratio"], p_h2["p2_exc"]) == (60, 22, 1.01, 334), "pulses-second baseline mismatch")
    require((p_h3["trains"], p_h3["days"], p_h3["p2_ratio"], p_h3["p2_exc"]) == (228, 79, 1.04, 0), "pulses-third baseline mismatch")
    require(kf_hits == ["mars-sun-height", "monterey-16k-clock"] and kf_h3_ipi == 0, f"known-faults mismatch: {kf_hits}, h3_ipi={kf_h3_ipi}")

    lines.append("[MODULE_A_BASELINE_AND_FAULTS]")
    lines.append(f"A_SHA256 verified={n_verified} expected={len(EXPECTED_HASHES)} status=PASS")
    lines.append(f"A_KNOWN_FAULTS hits={len(kf_hits)} ids={','.join(kf_hits)} h3_ipi_faults={kf_h3_ipi}")
    lines.append(
        f"A_EVERY_DAY total={n_dates} counted={n_counted} no_file={n_nofile} not_counted={n_notcounted} "
        f"whales={n_whales_all} row_and_train={n_both_rt} neither={n_neither_rt} row_only={n_row_only} train_only={n_train_only} gap_counted={gap_counted}"
    )
    lines.append(
        f"A_EVERY_DAY_2326 counted_days={n_days_2326} whales={n_whales_2326} trains={n_trains_2326_ed} "
        f"new_pace_rows={len(new_pace)} new_pace_trains={n_trains_newpace} oct25_jan26_whales={n_oct_jan_whales} oct25_jan26_days={n_oct_jan_days}"
    )
    lines.append(
        f"A_TRAINS_5612 total={n_tr_5612} days={n_tr_5612_days} spaced={n_tr_5612_sp} large={n_tr_5612_large} "
        f"large_days={n_tr_5612_large_days} stay_clusters={stay_clusters_5612} n_2326={n_tr_2326} days_2326={n_tr_2326_days} "
        f"loud_2326={n_tr_2326_loud} spaced_2326={n_tr_2326_sp} large_w_2326={n_tr_2326_large_w} large_s_2326={n_tr_2326_large_s}"
    )
    lines.append(
        f"A_TRAINS_4622 total={n_tr_4622} large={len(tr_4622_large)} large_days={len({t['date'] for t in tr_4622_large})} "
        f"date_overlap_5612={overlap_4622_5612} combined_total={n_tr_5612 + n_tr_4622}"
    )
    lines.append(
        f"A_SLOW_RECONCILE rows={n_slow} days={n_slow_days} summer={n_slow_sum} summer_days={n_slow_sum_days} "
        f"half_gt05={n_half_gt} thirds_gt05={n_thirds_gt} missed_screen={n_missed} missed_summer={n_missed_sum} "
        f"matched_1to1={len(slow_joined)} tr_2326_pace_ge11={len(pace_ge11_ids)} exact_id_set_match={int(matched_tr_ids == pace_ge11_ids)} "
        f"hist_1518={len(slow_1518)} hist_1518_matched={hist_1518_matched} hist_1922={len(slow_1922)} hist_1922_matched={hist_1922_matched}"
    )
    lines.append(
        f"A_CONTROLS quiet_h2_loud={len(q_h2_loud)} quiet_h2_large={q_h2_large_n} quiet_h3_loud={len(q_h3_loud)} quiet_h3_large={q_h3_large_n} "
        f"pulses_h2_trains={p_h2['trains']} pulses_h2_days={p_h2['days']} pulses_h2_p2={p_h2['p2_ratio']:.2f} pulses_h2_exc={p_h2['p2_exc']} "
        f"pulses_h3_trains={p_h3['trains']} pulses_h3_days={p_h3['days']} pulses_h3_p2={p_h3['p2_ratio']:.2f} pulses_h3_exc={p_h3['p2_exc']}"
    )
    lines.append("")

    all_trains = sorted(tr_4622 + tr_5612, key=lambda t: (t["date"], t["begin_s"]))

    # -----------------------------------------------------------------------
    # Module B: Hydrophone-3 8.5-9.0 ms IPI Anomaly Diagnostics
    # -----------------------------------------------------------------------
    lines.append("[MODULE_B_H3_IPI_DIAGNOSTICS]")

    period_defs = [
        ("H1", lambda t: t["hydrophone"] == 1),
        ("H1_2016", lambda t: t["hydrophone"] == 1 and t["date"].startswith("2016-")),
        ("H2", lambda t: t["hydrophone"] == 2),
        ("H2_2023_2024", lambda t: t["hydrophone"] == 2 and t["date"] >= "2023-01-01"),
        ("H3", lambda t: t["hydrophone"] == 3),
        ("H3_pre", lambda t: in_h3_pre(t["date"])),
        ("H3_anom", lambda t: in_h3_anom(t["date"])),
        ("H3_post", lambda t: in_h3_post(t["date"])),
        ("H3_other", lambda t: t["hydrophone"] == 3 and not in_h3_anom(t["date"])),
    ]

    rng_b1_boot = random.Random(SEED_B1_BOOT)
    rng_b1_perm = random.Random(SEED_B1_PERM)
    period_stats = {}
    period_large_rows = {}

    def build_period_ratio_blocks(large_rows: list[dict], day_weighted: bool) -> dict[str, tuple[float, float]]:
        blocks = collections.defaultdict(lambda: [0.0, 0.0])
        if not day_weighted:
            for t in large_rows:
                w = t["iso_week"]
                blocks[w][0] += 1.0 if in_anom_band(t["spacing_ms"]) else 0.0
                blocks[w][1] += 1.0
        else:
            by_day = collections.defaultdict(list)
            for t in large_rows:
                by_day[t["date"]].append(1.0 if in_anom_band(t["spacing_ms"]) else 0.0)
            for d, vals in by_day.items():
                w = iso_week_key(d)
                blocks[w][0] += mean(vals)
                blocks[w][1] += 1.0
        return {k: (v[0], v[1]) for k, v in blocks.items()}

    def build_period_ms_blocks(large_rows: list[dict]) -> dict[str, list[float]]:
        blocks = collections.defaultdict(list)
        for t in large_rows:
            blocks[t["iso_week"]].append(t["spacing_ms"])
        return dict(blocks)

    for pname, pred in period_defs:
        sub = [t for t in all_trains if pred(t)]
        loud = [t for t in sub if t["loud_clicks"] >= LOUD_MIN]
        spaced = [t for t in sub if t["spacing_ms"] is not None]
        small = [t for t in spaced if t["spacing_ms"] < LARGE_MS]
        large = [t for t in spaced if t["spacing_ms"] >= LARGE_MS]
        anom = [t for t in large if in_anom_band(t["spacing_ms"])]
        period_large_rows[pname] = large

        l_vals = [t["spacing_ms"] for t in large]
        s_vals = [t["spacing_ms"] for t in small]
        sh_tw = len(anom) / len(large) if large else math.nan

        by_day_l = collections.defaultdict(list)
        for t in large:
            by_day_l[t["date"]].append(1.0 if in_anom_band(t["spacing_ms"]) else 0.0)
        sh_dw = mean([mean(v) for v in by_day_l.values()]) if by_day_l else math.nan

        tw_blocks = build_period_ratio_blocks(large, day_weighted=False)
        dw_blocks = build_period_ratio_blocks(large, day_weighted=True)
        ms_blocks = build_period_ms_blocks(large)

        tw_lo, tw_hi, _ = boot_one_sample_weighted_sums(tw_blocks, rng_b1_boot)
        dw_lo, dw_hi, _ = boot_one_sample_weighted_sums(dw_blocks, rng_b1_boot)
        med_lo, med_hi, _ = boot_one_sample(ms_blocks, median, rng_b1_boot)

        bins = [
            sum(1 for x in l_vals if 7.0 <= x < 7.5),
            sum(1 for x in l_vals if 7.5 <= x < 8.0),
            sum(1 for x in l_vals if 8.0 <= x < 8.5),
            sum(1 for x in l_vals if 8.5 <= x <= 9.0),
            sum(1 for x in l_vals if 9.0 < x <= 9.5),
            sum(1 for x in l_vals if x > 9.5),
        ]
        sh_small = len(small) / len(spaced) if spaced else math.nan

        period_stats[pname] = {
            "n_fetched": len(sub), "n_loud": len(loud), "n_spaced": len(spaced),
            "n_small": len(small), "n_large": len(large), "n_anom": len(anom),
            "large_days": len(by_day_l), "large_weeks": len(tw_blocks),
            "sh_tw": sh_tw, "sh_tw_ci": (tw_lo, tw_hi),
            "sh_dw": sh_dw, "sh_dw_ci": (dw_lo, dw_hi),
            "med_large": median(l_vals), "med_large_ci": (med_lo, med_hi),
            "iqr_large": iqr(l_vals),
            "q10": quantile_type7(l_vals, 0.10), "q25": quantile_type7(l_vals, 0.25),
            "q75": quantile_type7(l_vals, 0.75), "q90": quantile_type7(l_vals, 0.90),
            "sh_small": sh_small, "med_small": median(s_vals), "iqr_small": iqr(s_vals),
            "bins": bins, "tw_blocks": tw_blocks, "dw_blocks": dw_blocks, "ms_blocks": ms_blocks,
        }
        st = period_stats[pname]
        lines.append(
            f"B1_PERIOD name={pname} fetched={st['n_fetched']} loud={st['n_loud']} spaced={st['n_spaced']} "
            f"small={st['n_small']} large={st['n_large']} anom_85_90={st['n_anom']} large_days={st['large_days']} large_weeks={st['large_weeks']} "
            f"sh_85_90_tw={fmt_f(st['sh_tw'])} ci_tw={fmt_f(tw_lo)},{fmt_f(tw_hi)} "
            f"sh_85_90_dw={fmt_f(st['sh_dw'])} ci_dw={fmt_f(dw_lo)},{fmt_f(dw_hi)} "
            f"med_large={fmt_f(st['med_large'], 4)} ci_med={fmt_f(med_lo, 4)},{fmt_f(med_hi, 4)} "
            f"iqr_large={fmt_f(st['iqr_large'], 4)} q10={fmt_f(st['q10'], 4)} q25={fmt_f(st['q25'], 4)} q75={fmt_f(st['q75'], 4)} q90={fmt_f(st['q90'], 4)}"
        )
        lines.append(
            f"B1_HIST name={pname} b70_75={bins[0]} b75_80={bins[1]} b80_85={bins[2]} b85_90={bins[3]} b90_95={bins[4]} b95p={bins[5]} "
            f"sh_small_of_spaced={fmt_f(st['sh_small'])} med_small={fmt_f(st['med_small'], 4)} iqr_small={fmt_f(st['iqr_small'], 4)}"
        )

    split_h3_weeks = sorted(set(period_stats["H3_anom"]["tw_blocks"]) & set(period_stats["H3_other"]["tw_blocks"]))
    lines.append(f"B1_BOUNDARY split_weeks_h3_anom_vs_other={len(split_h3_weeks)} weeks={','.join(split_h3_weeks) if split_h3_weeks else 'none'}")

    contrast_pairs = [
        ("H3_anom_vs_H3_other", "H3_anom", "H3_other"),
        ("H3_other_vs_H2_2023_2024", "H3_other", "H2_2023_2024"),
        ("H3_other_vs_H2", "H3_other", "H2"),
        ("H3_pre_vs_H2_2023_2024", "H3_pre", "H2_2023_2024"),
        ("H3_post_vs_H2_2023_2024", "H3_post", "H2_2023_2024"),
        ("H3_vs_H2_2023_2024", "H3", "H2_2023_2024"),
        ("H3_vs_H2", "H3", "H2"),
    ]
    b1_contrasts = {}
    for cname, pa, pb in contrast_pairs:
        sa, sb = period_stats[pa], period_stats[pb]
        d_tw = sa["sh_tw"] - sb["sh_tw"]
        d_dw = sa["sh_dw"] - sb["sh_dw"]
        d_med = sa["med_large"] - sb["med_large"]
        d_iqr = sa["iqr_large"] - sb["iqr_large"]

        tw_lo, tw_hi, _ = boot_two_period_ratio_diff(sa["tw_blocks"], sb["tw_blocks"], rng_b1_boot)
        dw_lo, dw_hi, _ = boot_two_period_ratio_diff(sa["dw_blocks"], sb["dw_blocks"], rng_b1_boot)
        med_lo, med_hi, _ = boot_two_period_stat_diff(sa["ms_blocks"], sb["ms_blocks"], median, rng_b1_boot)
        p_tw, exc_tw = perm_two_period_ratio(sa["tw_blocks"], sb["tw_blocks"], d_tw, rng_b1_perm)
        p_med, _ = perm_two_period_stat(sa["ms_blocks"], sb["ms_blocks"], median, d_med, rng_b1_perm)

        b1_contrasts[cname] = {
            "d_tw": d_tw, "tw_ci": (tw_lo, tw_hi), "p_tw": p_tw,
            "d_dw": d_dw, "dw_ci": (dw_lo, dw_hi),
            "d_med": d_med, "med_ci": (med_lo, med_hi), "p_med": p_med, "d_iqr": d_iqr,
        }
        lines.append(
            f"B1_CONTRAST name={cname} d_tw={fmt_f(d_tw, 6, True)} ci_tw={fmt_f(tw_lo, 6, True)},{fmt_f(tw_hi, 6, True)} p_tw={fmt_f(p_tw)} exc_tw={exc_tw} "
            f"d_dw={fmt_f(d_dw, 6, True)} ci_dw={fmt_f(dw_lo, 6, True)},{fmt_f(dw_hi, 6, True)} "
            f"d_med={fmt_f(d_med, 4, True)} ci_med={fmt_f(med_lo, 4, True)},{fmt_f(med_hi, 4, True)} p_med={fmt_f(p_med)} d_iqr={fmt_f(d_iqr, 4, True)}"
        )

    ed_by_ym = collections.defaultdict(list)
    for r in counted_2326:
        ed_by_ym[r["date"][:7]].append(r)
    tr_by_ym = collections.defaultdict(list)
    for t in tr_2326:
        tr_by_ym[t["date"][:7]].append(t)

    for ym in sorted(ed_by_ym):
        erows = ed_by_ym[ym]
        trows = tr_by_ym[ym]
        h = erows[0]["hydrophone"]
        n_d = len(erows)
        w_d = sum(r["whales"] for r in erows)
        noises = [r["noise"] for r in erows if r["noise"] is not None]
        lg = [t["spacing_ms"] for t in trows if t["spacing_ms"] is not None and t["spacing_ms"] >= LARGE_MS]
        an = [x for x in lg if in_anom_band(x)]
        lines.append(
            f"B1_MONTH ym={ym} hyd={h} days={n_d} whale_days={w_d} whale_rate={fmt_f(w_d / n_d)} "
            f"fetched={len(trows)} large={len(lg)} anom_85_90={len(an)} sh_85_90={fmt_f(len(an) / len(lg) if lg else math.nan)} "
            f"med_large={fmt_f(median(lg), 4)} med_noise={fmt_f(median(noises), 4)}"
        )

    for pname in ("H2", "H2_2023_2024", "H3", "H3_anom", "H3_other"):
        lg = period_large_rows[pname]
        by_day = collections.defaultdict(list)
        for t in lg:
            by_day[t["date"]].append(t["spacing_ms"])
        multi_85_90 = 0
        coexist_other = 0
        for xs in by_day.values():
            an_d = [x for x in xs if in_anom_band(x)]
            if len(xs) >= 2 and an_d:
                multi_85_90 += 1
                m_an = median(an_d)
                if any(abs(x - m_an) > 0.30 for x in xs):
                    coexist_other += 1
        an_all = [t["spacing_ms"] for t in lg if in_anom_band(t["spacing_ms"])]
        sub_bins = [
            sum(1 for x in an_all if 8.5 <= x < 8.6),
            sum(1 for x in an_all if 8.6 <= x < 8.7),
            sum(1 for x in an_all if 8.7 <= x < 8.8),
            sum(1 for x in an_all if 8.8 <= x < 8.9),
            sum(1 for x in an_all if 8.9 <= x <= 9.0),
        ]
        peak_idx = max(range(5), key=lambda i: sub_bins[i]) if an_all else -1
        peak_lbl = ["8.5-8.6", "8.6-8.7", "8.7-8.8", "8.8-8.9", "8.9-9.0"][peak_idx] if peak_idx >= 0 else "NA"
        lines.append(
            f"B1_COEXIST name={pname} days_multi_with_85_90={multi_85_90} days_with_other_gt030={coexist_other} "
            f"coexist_rate={fmt_f(coexist_other / multi_85_90 if multi_85_90 else math.nan)} "
            f"n_in_85_90={len(an_all)} mean_in={fmt_f(mean(an_all), 4)} med_in={fmt_f(median(an_all), 4)} "
            f"sd_in={fmt_f(sample_sd(an_all), 4)} iqr_in={fmt_f(iqr(an_all), 4)} "
            f"subbins={','.join(str(x) for x in sub_bins)} peak_bin={peak_lbl}"
        )

    # B2: Third-pulse selection reconstruction & full quiet-control cross-cuts
    def reconstruct_best(rows: list[dict]) -> list[dict]:
        s = [t for t in rows if t["spacing_ms"] is not None and t["spacing_ms"] >= LARGE_MS and t["loud_clicks"] >= 25]
        by_day = collections.defaultdict(list)
        for t in s:
            by_day[t["date"]].append(t)
        kept = []
        for d in sorted(by_day):
            dt = by_day[d]
            ok = [t for t in dt if sum(1 for u in dt if abs(u["spacing_ms"] - t["spacing_ms"]) < ALIKE_MS) >= 3]
            if not ok:
                continue
            ok_top = sorted(ok, key=lambda t: -t["loud_clicks"])[:3]
            ok_top.sort(key=lambda t: t["begin_s"])
            kept.extend(ok_top)
        return kept

    best_h2 = reconstruct_best([t for t in tr_2326 if t["hydrophone"] == 2])
    best_h3 = reconstruct_best([t for t in tr_2326 if t["hydrophone"] == 3])
    require(len(best_h2) == p_h2["trains"] and len({t["date"] for t in best_h2}) == p_h2["days"], "best() H2 reconstruction mismatch")
    require(len(best_h3) == p_h3["trains"] and len({t["date"] for t in best_h3}) == p_h3["days"], "best() H3 reconstruction mismatch")

    best_h2_anom = sum(1 for t in best_h2 if in_anom_band(t["spacing_ms"]))
    best_h3_anom = sum(1 for t in best_h3 if in_anom_band(t["spacing_ms"]))
    best_h3_win = sum(1 for t in best_h3 if in_h3_anom(t["date"]))
    best_h3_win_anom = sum(1 for t in best_h3 if in_h3_anom(t["date"]) and in_anom_band(t["spacing_ms"]))

    lines.append(
        f"B2_PULSES_RECON hyd=2 trains={len(best_h2)} days={len({t['date'] for t in best_h2})} "
        f"in_85_90={best_h2_anom} sh_85_90={fmt_f(best_h2_anom / len(best_h2))} p2_ratio={p_h2['p2_ratio']:.2f} p2_exc={p_h2['p2_exc']}"
    )
    lines.append(
        f"B2_PULSES_RECON hyd=3 trains={len(best_h3)} days={len({t['date'] for t in best_h3})} "
        f"in_85_90={best_h3_anom} sh_85_90={fmt_f(best_h3_anom / len(best_h3))} "
        f"in_h3_anom={best_h3_win} in_h3_anom_85_90={best_h3_win_anom} "
        f"in_h3_other={len(best_h3) - best_h3_win} in_h3_other_85_90={best_h3_anom - best_h3_win_anom} "
        f"p2_ratio={p_h3['p2_ratio']:.2f} p2_exc={p_h3['p2_exc']}"
    )

    def quiet_slice_line(hyd: int, slice_name: str, qrows: list[dict], extra: str = "") -> tuple[str, float]:
        sp_n = sum(1 for r in qrows if r["spacing_ms"] is not None)
        lg_rows = [r for r in qrows if r["spacing_ms"] is not None and r["spacing_ms"] >= LARGE_MS]
        an_n = sum(1 for r in lg_rows if in_anom_band(r["spacing_ms"]))
        rate = an_n / len(qrows) if qrows else math.nan
        ld_s = ",".join(f"{r['date']}:{r['spacing_ms']:.3f}" for r in lg_rows) if lg_rows else "none"
        ln = (
            f"B2_QUIET hyd={hyd} slice={slice_name} loud_stretches={len(qrows)} days={len({r['date'] for r in qrows})} "
            f"spaced={sp_n} large={len(lg_rows)} anom_85_90={an_n} anom_rate={fmt_f(rate)} large_dates={ld_s}"
        )
        if extra:
            ln += " " + extra
        return ln, rate

    h2_loud_anom_rate = period_stats["H2_2023_2024"]["n_anom"] / period_stats["H2_2023_2024"]["n_loud"]
    h3_loud_anom_rate = period_stats["H3"]["n_anom"] / period_stats["H3"]["n_loud"]
    ln_q2_all, _ = quiet_slice_line(2, "all", q_h2_loud, f"loud_train_anom_rate={fmt_f(h2_loud_anom_rate)}")
    ln_q2_wh0, _ = quiet_slice_line(2, "whales0", [r for r in q_h2_loud if ed_by_date[r["date"]]["whales"] == 0])
    ln_q2_wh1, _ = quiet_slice_line(2, "whales1", [r for r in q_h2_loud if ed_by_date[r["date"]]["whales"] == 1])
    ln_q3_all, q_h3_anom_rate = quiet_slice_line(3, "all", q_h3_loud, f"loud_train_anom_rate={fmt_f(h3_loud_anom_rate)}")
    ln_q3_wh0, _ = quiet_slice_line(3, "whales0", [r for r in q_h3_loud if ed_by_date[r["date"]]["whales"] == 0])
    ln_q3_wh1, _ = quiet_slice_line(3, "whales1", [r for r in q_h3_loud if ed_by_date[r["date"]]["whales"] == 1])
    ln_q3_an, _ = quiet_slice_line(3, "H3_anom", [r for r in q_h3_loud if in_h3_anom(r["date"])])
    ln_q3_ot, _ = quiet_slice_line(3, "H3_other", [r for r in q_h3_loud if not in_h3_anom(r["date"])])
    lines.extend([ln_q2_all, ln_q2_wh0, ln_q2_wh1, ln_q3_all, ln_q3_wh0, ln_q3_wh1, ln_q3_an, ln_q3_ot])

    # B3: Covariates (pace, ambient noise, clock beats + minutes_with_a_clock, loudness, diel + median contrast CI)
    rng_b3_boot = random.Random(SEED_B3_BOOT)
    b3_scopes = [
        ("H2_2023_2024", lambda d: hydrophone_of(d) == 2 and d >= "2023-01-01"),
        ("H3", lambda d: hydrophone_of(d) == 3),
        ("H3_anom", in_h3_anom),
        ("H3_other", lambda d: hydrophone_of(d) == 3 and not in_h3_anom(d)),
    ]
    pace_bands = [
        ("fast", lambda p: p < 0.6),
        ("middle", lambda p: 0.6 <= p <= 0.8),
        ("reg_slow", lambda p: 0.8 < p < 1.1),
        ("slow", lambda p: p >= 1.1),
    ]

    b3_cov_results = {}
    for sname, dpred in b3_scopes:
        tr_sub = [t for t in tr_2326 if dpred(t["date"])]
        loud_sub = [t for t in tr_sub if t["loud_clicks"] >= LOUD_MIN]
        lg_sub = [t for t in tr_sub if t["spacing_ms"] is not None and t["spacing_ms"] >= LARGE_MS]

        for pbname, ppred in pace_bands:
            pld = [t for t in loud_sub if ppred(t["pace_s"])]
            plg = [t for t in pld if t["spacing_ms"] is not None and t["spacing_ms"] >= LARGE_MS]
            pan = [t for t in plg if in_anom_band(t["spacing_ms"])]
            lines.append(
                f"B3_PACE scope={sname} band={pbname} loud={len(pld)} large={len(plg)} anom_85_90={len(pan)} "
                f"sh_large_of_loud={fmt_f(len(plg) / len(pld) if pld else math.nan)} "
                f"sh_85_90_of_large={fmt_f(len(pan) / len(plg) if plg else math.nan)} "
                f"med_large={fmt_f(median([t['spacing_ms'] for t in plg]), 4)}"
            )

        lg_by_wk = collections.defaultdict(list)
        for t in lg_sub:
            lg_by_wk[t["iso_week"]].append((t["pace_s"], t["spacing_ms"], float(t["loud_clicks"])))
        rho_ps = spearman_rho([t["pace_s"] for t in lg_sub], [t["spacing_ms"] for t in lg_sub])
        rho_ps_lo, rho_ps_hi, _ = boot_one_sample(lg_by_wk, lambda rows: spearman_rho([x[0] for x in rows], [x[1] for x in rows]), rng_b3_boot)
        rho_ls = spearman_rho([float(t["loud_clicks"]) for t in lg_sub], [t["spacing_ms"] for t in lg_sub])
        rho_ls_lo, rho_ls_hi, _ = boot_one_sample(lg_by_wk, lambda rows: spearman_rho([x[2] for x in rows], [x[1] for x in rows]), rng_b3_boot)
        lines.append(
            f"B3_CORR scope={sname} n_large={len(lg_sub)} rho_pace_ipi={fmt_f(rho_ps, 6, True)} ci={fmt_f(rho_ps_lo, 6, True)},{fmt_f(rho_ps_hi, 6, True)} "
            f"rho_loud_ipi={fmt_f(rho_ls, 6, True)} ci_loud={fmt_f(rho_ls_lo, 6, True)},{fmt_f(rho_ls_hi, 6, True)}"
        )

        l_lo = [t for t in lg_sub if 16 <= t["loud_clicks"] <= 24]
        l_hi = [t for t in lg_sub if t["loud_clicks"] >= 25]
        lines.append(
            f"B3_LOUD scope={sname} n_16_24={len(l_lo)} sh_85_90_16_24={fmt_f(sum(1 for t in l_lo if in_anom_band(t['spacing_ms'])) / len(l_lo) if l_lo else math.nan)} "
            f"med_16_24={fmt_f(median([t['spacing_ms'] for t in l_lo]), 4)} "
            f"n_25p={len(l_hi)} sh_85_90_25p={fmt_f(sum(1 for t in l_hi if in_anom_band(t['spacing_ms'])) / len(l_hi) if l_hi else math.nan)} "
            f"med_25p={fmt_f(median([t['spacing_ms'] for t in l_hi]), 4)}"
        )

        ed_sub = [r for r in counted_2326 if dpred(r["date"])]
        noises_all = [r["noise"] for r in ed_sub if r["noise"] is not None]
        lg_by_day = collections.defaultdict(list)
        for t in lg_sub:
            lg_by_day[t["date"]].append(t["spacing_ms"])

        day_noise_recs = []
        noises_with_85_90 = []
        noises_other_large = []
        for d, xs in sorted(lg_by_day.items()):
            ns = ed_by_date[d]["noise"]
            if ns is None:
                continue
            sh = sum(1 for x in xs if in_anom_band(x)) / len(xs)
            day_noise_recs.append((d, iso_week_key(d), ns, median(xs), sh))
            (noises_with_85_90 if any(in_anom_band(x) for x in xs) else noises_other_large).append(ns)

        dn_by_wk = collections.defaultdict(list)
        for rec in day_noise_recs:
            dn_by_wk[rec[1]].append(rec)
        rho_n_ipi = spearman_rho([r[2] for r in day_noise_recs], [r[3] for r in day_noise_recs])
        rho_n_ipi_lo, rho_n_ipi_hi, _ = boot_one_sample(dn_by_wk, lambda rs: spearman_rho([x[2] for x in rs], [x[3] for x in rs]), rng_b3_boot)
        rho_n_sh = spearman_rho([r[2] for r in day_noise_recs], [r[4] for r in day_noise_recs])
        rho_n_sh_lo, rho_n_sh_hi, _ = boot_one_sample(dn_by_wk, lambda rs: spearman_rho([x[2] for x in rs], [x[4] for x in rs]), rng_b3_boot)

        med_ns_lg = median([r[2] for r in day_noise_recs])
        quieter_sh = mean([r[4] for r in day_noise_recs if r[2] <= med_ns_lg]) if day_noise_recs else math.nan
        noisier_sh = mean([r[4] for r in day_noise_recs if r[2] > med_ns_lg]) if day_noise_recs else math.nan
        diff_qn = quieter_sh - noisier_sh if is_finite(quieter_sh) and is_finite(noisier_sh) else math.nan
        diff_qn_lo, diff_qn_hi, _ = boot_one_sample(
            dn_by_wk,
            lambda rs, cut=med_ns_lg: (
                mean([x[4] for x in rs if x[2] <= cut]) - mean([x[4] for x in rs if x[2] > cut])
                if any(x[2] <= cut for x in rs) and any(x[2] > cut for x in rs) else math.nan
            ),
            rng_b3_boot,
        )

        # Clock-beat interference (both rows_on_a_clock and minutes_with_a_clock)
        clk0_tr = [t for t in lg_sub if ed_by_date[t["date"]]["rows_on_a_clock"] == 0]
        clkp_tr = [t for t in lg_sub if ed_by_date[t["date"]]["rows_on_a_clock"] > 0]
        sh_clk0 = sum(1 for t in clk0_tr if in_anom_band(t["spacing_ms"])) / len(clk0_tr) if clk0_tr else math.nan
        sh_clkp = sum(1 for t in clkp_tr if in_anom_band(t["spacing_ms"])) / len(clkp_tr) if clkp_tr else math.nan
        days_clk_pos = sum(1 for r in ed_sub if r["rows_on_a_clock"] > 0)

        mclk0_tr = [t for t in lg_sub if (ed_by_date[t["date"]]["minutes_with_a_clock"] or 0.0) == 0.0]
        mclkp_tr = [t for t in lg_sub if (ed_by_date[t["date"]]["minutes_with_a_clock"] or 0.0) > 0.0]
        sh_mclk0 = sum(1 for t in mclk0_tr if in_anom_band(t["spacing_ms"])) / len(mclk0_tr) if mclk0_tr else math.nan
        sh_mclkp = sum(1 for t in mclkp_tr if in_anom_band(t["spacing_ms"])) / len(mclkp_tr) if mclkp_tr else math.nan
        anom_mclkp = sum(1 for t in mclkp_tr if in_anom_band(t["spacing_ms"]))
        days_mclk_pos = sum(1 for r in ed_sub if (r["minutes_with_a_clock"] or 0.0) > 0.0)

        b3_cov_results[sname] = {
            "rho_n_sh": rho_n_sh, "rho_n_sh_ci": (rho_n_sh_lo, rho_n_sh_hi),
            "sh_clk0": sh_clk0,
            "sh_all": sum(1 for t in lg_sub if in_anom_band(t["spacing_ms"])) / len(lg_sub) if lg_sub else math.nan,
        }

        lines.append(
            f"B3_NOISE scope={sname} counted_days={len(ed_sub)} med_noise={fmt_f(median(noises_all), 4)} iqr_noise={fmt_f(iqr(noises_all), 4)} "
            f"large_days={len(day_noise_recs)} med_noise_85_90_days={fmt_f(median(noises_with_85_90), 4)} "
            f"med_noise_other_large_days={fmt_f(median(noises_other_large), 4)} "
            f"rho_noise_ipi={fmt_f(rho_n_ipi, 6, True)} ci_ipi={fmt_f(rho_n_ipi_lo, 6, True)},{fmt_f(rho_n_ipi_hi, 6, True)} "
            f"rho_noise_sh8590={fmt_f(rho_n_sh, 6, True)} ci_sh={fmt_f(rho_n_sh_lo, 6, True)},{fmt_f(rho_n_sh_hi, 6, True)} "
            f"quiet_sh={fmt_f(quieter_sh)} noisy_sh={fmt_f(noisier_sh)} diff_qn={fmt_f(diff_qn, 6, True)} ci_qn={fmt_f(diff_qn_lo, 6, True)},{fmt_f(diff_qn_hi, 6, True)}"
        )
        lines.append(
            f"B3_CLOCK scope={sname} days_clock_pos={days_clk_pos} days_total={len(ed_sub)} "
            f"large_clk0={len(clk0_tr)} sh_85_90_clk0={fmt_f(sh_clk0)} large_clkp={len(clkp_tr)} sh_85_90_clkp={fmt_f(sh_clkp)} "
            f"days_minclk_pos={days_mclk_pos} large_minclk0={len(mclk0_tr)} sh_85_90_minclk0={fmt_f(sh_mclk0)} "
            f"large_minclkp={len(mclkp_tr)} anom_minclkp={anom_mclkp} sh_85_90_minclkp={fmt_f(sh_mclkp)}"
        )

        day_tr = [t for t in lg_sub if t["alt_deg"] >= 0.0]
        ngt_tr = [t for t in lg_sub if t["alt_deg"] < 0.0]
        sh_day = sum(1 for t in day_tr if in_anom_band(t["spacing_ms"])) / len(day_tr) if day_tr else math.nan
        sh_ngt = sum(1 for t in ngt_tr if in_anom_band(t["spacing_ms"])) / len(ngt_tr) if ngt_tr else math.nan
        diff_dn = sh_ngt - sh_day if is_finite(sh_day) and is_finite(sh_ngt) else math.nan
        med_day_v = median([t["spacing_ms"] for t in day_tr])
        med_ngt_v = median([t["spacing_ms"] for t in ngt_tr])
        diff_med_dn = med_ngt_v - med_day_v if is_finite(med_day_v) and is_finite(med_ngt_v) else math.nan

        diel_by_wk = collections.defaultdict(list)
        for t in lg_sub:
            diel_by_wk[t["iso_week"]].append((t["alt_deg"] < 0.0, in_anom_band(t["spacing_ms"]), t["spacing_ms"]))
        diff_dn_lo, diff_dn_hi, _ = boot_one_sample(
            diel_by_wk,
            lambda rs: (
                (sum(1 for ng, an, _ in rs if ng and an) / sum(1 for ng, _, _ in rs if ng))
                - (sum(1 for ng, an, _ in rs if (not ng) and an) / sum(1 for ng, _, _ in rs if not ng))
                if any(ng for ng, _, _ in rs) and any(not ng for ng, _, _ in rs) else math.nan
            ),
            rng_b3_boot,
        )
        diff_med_lo, diff_med_hi, _ = boot_one_sample(
            diel_by_wk,
            lambda rs: (
                median([ms for ng, _, ms in rs if ng]) - median([ms for ng, _, ms in rs if not ng])
                if any(ng for ng, _, _ in rs) and any(not ng for ng, _, _ in rs) else math.nan
            ),
            rng_b3_boot,
        )
        an_tr = [t for t in lg_sub if in_anom_band(t["spacing_ms"])]
        ot_tr = [t for t in lg_sub if not in_anom_band(t["spacing_ms"])]
        q_an = [sum(1 for t in an_tr if pst_quadrant(t["utc_h"]) == q) for q in range(4)]
        q_ot = [sum(1 for t in ot_tr if pst_quadrant(t["utc_h"]) == q) for q in range(4)]
        lines.append(
            f"B3_DIEL scope={sname} n_day={len(day_tr)} sh_85_90_day={fmt_f(sh_day)} med_day={fmt_f(med_day_v, 4)} "
            f"n_night={len(ngt_tr)} sh_85_90_night={fmt_f(sh_ngt)} med_night={fmt_f(med_ngt_v, 4)} "
            f"diff_night_day={fmt_f(diff_dn, 6, True)} ci={fmt_f(diff_dn_lo, 6, True)},{fmt_f(diff_dn_hi, 6, True)} "
            f"diff_med_nd={fmt_f(diff_med_dn, 4, True)} ci_med_nd={fmt_f(diff_med_lo, 4, True)},{fmt_f(diff_med_hi, 4, True)} "
            f"r_diel_85_90={fmt_f(diel_r([t['utc_h'] for t in an_tr]))} r_diel_other={fmt_f(diel_r([t['utc_h'] for t in ot_tr]))} "
            f"pst_q_85_90={','.join(str(x) for x in q_an)} pst_q_other={','.join(str(x) for x in q_ot)}"
        )

    for subname, dpred in (("H3_pre", in_h3_pre), ("H3_post", in_h3_post)):
        ed_sub = [r for r in counted_2326 if dpred(r["date"])]
        noises_all = [r["noise"] for r in ed_sub if r["noise"] is not None]
        lines.append(f"B3_NOISE_SUB scope={subname} counted_days={len(ed_sub)} med_noise={fmt_f(median(noises_all), 4)} iqr_noise={fmt_f(iqr(noises_all), 4)}")

    # B4: Stability of #5612 conclusions WITHOUT H3_anom
    rng_b4_len = random.Random(SEED_B4_LEN)
    rng_b4_stay = random.Random(SEED_B4_STAY)

    presence_scopes = [
        ("H1", lambda r: r["hydrophone"] == 1),
        ("H2", lambda r: r["hydrophone"] == 2),
        ("H2_2023_2024", lambda r: r["hydrophone"] == 2 and r["date"] >= "2023-01-01"),
        ("H3_all", lambda r: r["hydrophone"] == 3),
        ("H3_anom", lambda r: in_h3_anom(r["date"])),
        ("H3_other", lambda r: r["hydrophone"] == 3 and not in_h3_anom(r["date"])),
        ("H3_pre", lambda r: in_h3_pre(r["date"])),
        ("H3_post", lambda r: in_h3_post(r["date"])),
    ]
    for pname, pred in presence_scopes:
        er = [r for r in counted_rows if pred(r)]
        blocks = collections.defaultdict(lambda: [0.0, 0.0])
        for r in er:
            w = iso_week_key(r["date"])
            blocks[w][0] += float(r["whales"])
            blocks[w][1] += 1.0
        bmap = {k: (v[0], v[1]) for k, v in blocks.items()}
        rate = sum(r["whales"] for r in er) / len(er)
        lo, hi, _ = boot_one_sample_weighted_sums(bmap, rng_b4_len)
        lines.append(
            f"B4_PRESENCE scope={pname} days={len(er)} whale_days={sum(r['whales'] for r in er)} "
            f"rate={fmt_f(rate)} ci={fmt_f(lo)},{fmt_f(hi)} weeks={len(bmap)}"
        )

    np_tuples_all = [(r["date"], r["trains"], r["pace"]) for r in new_pace]
    np_tuples_noanom = [(r["date"], r["trains"], r["pace"]) for r in new_pace if not in_h3_anom(r["date"])]
    visits_all = build_pace_visits(np_tuples_all)
    visits_rebuilt = build_pace_visits(np_tuples_noanom)
    visits_kept_excl = [v for v in visits_all if not v["touches_h3_anom"]]

    for vname, vlist in (
        ("all_2326", visits_all),
        ("no_h3_anom_rebuilt", visits_rebuilt),
        ("no_h3_anom_excl_touch", visits_kept_excl),
        ("H2_2023_2024", [v for v in visits_all if v["hydrophone"] == 2]),
        ("H3_all", [v for v in visits_all if v["hydrophone"] == 3]),
        ("H3_no_anom_rebuilt", [v for v in visits_rebuilt if v["hydrophone"] == 3]),
    ):
        pr = pace_ratio_boot(vlist, rng_b4_len)
        lines.append(
            f"B4_PACE scope={vname} w_visits={pr['n_w']} s_visits={pr['n_s']} w_s={fmt_f(pr['w_s'], 4)} s_s={fmt_f(pr['s_s'], 4)} "
            f"ratio={fmt_f(pr['ratio'], 4)} ci={fmt_f(pr['lo'], 4)},{fmt_f(pr['hi'], 4)} below={pr['below']}/{B_BOOT}"
        )
    for pname, vlist in (("all_2326", visits_all), ("no_h3_anom_rebuilt", visits_rebuilt), ("no_h3_anom_excl_touch", visits_kept_excl)):
        pl = pace_pooled_within_hydrophone(vlist, rng_b4_len)
        lines.append(
            f"B4_PACE_POOLED scope={pname} ratio={fmt_f(pl['ratio'], 4)} ci={fmt_f(pl['lo'], 4)},{fmt_f(pl['hi'], 4)} below={pl['below']}/{B_BOOT}"
        )

    for lname, rows_l in (
        ("all_2326", tr_2326),
        ("no_h3_anom", [t for t in tr_2326 if not in_h3_anom(t["date"])]),
        ("H3_other", [t for t in tr_2326 if t["hydrophone"] == 3 and not in_h3_anom(t["date"])]),
    ):
        lg = [t for t in rows_l if t["spacing_ms"] is not None and t["spacing_ms"] >= LARGE_MS]
        for s_lbl, s_flag in (("winter", True), ("summer", False)):
            sub = [t for t in lg if t["winter"] == s_flag]
            obs_al, n_d = lengths_alike([(t["date"], t["spacing_ms"]) for t in sub])
            by_h = collections.defaultdict(list)
            for idx_i, t in enumerate(sub):
                by_h[t["hydrophone"]].append(idx_i)
            dates_s = [t["date"] for t in sub]
            vals_s = [t["spacing_ms"] for t in sub]
            null_al = []
            exc = 0
            for _ in range(P_PERM):
                perm_vals = list(vals_s)
                for h_idxs in by_h.values():
                    shuffled = [vals_s[i] for i in h_idxs]
                    rng_b4_len.shuffle(shuffled)
                    for i, v in zip(h_idxs, shuffled):
                        perm_vals[i] = v
                pa_v, _ = lengths_alike(list(zip(dates_s, perm_vals)))
                null_al.append(pa_v)
                if not math.isnan(obs_al) and pa_v >= obs_al - 1e-12:
                    exc += 1
            p_val = (exc + 1) / (P_PERM + 1) if not math.isnan(obs_al) else math.nan
            lines.append(
                f"B4_LEN_ALIKE scope={lname} season={s_lbl} large_trains={len(sub)} days_ge2={n_d} "
                f"obs={fmt_f(obs_al)} null_mean={fmt_f(mean(null_al))} null_q975={fmt_f(quantile_type7(null_al, 0.975))} p_upper={fmt_f(p_val)}"
            )

        dates_sorted = sorted({t["date"] for t in rows_l})
        day_to_vis = {}
        vid = 0
        prev_dn = None
        for d in dates_sorted:
            dn = day_num_2015(d)
            if prev_dn is None or dn - prev_dn > 2:
                vid += 1
            day_to_vis[d] = vid
            prev_dn = dn

        by_day_sp = collections.defaultdict(list)
        for t in rows_l:
            if t["spacing_ms"] is not None:
                by_day_sp[t["date"]].append(t["spacing_ms"])
        vis_big = collections.defaultdict(list)
        vis_win = collections.defaultdict(list)
        for d, xs in by_day_sp.items():
            xs_s = sorted(xs)
            if len(xs_s) < 3:
                continue
            best_n = 0
            best_med = math.nan
            for i_s in range(len(xs_s)):
                j_s = bisect.bisect_right(xs_s, xs_s[i_s] + 0.3)
                cnt = j_s - i_s
                if cnt > best_n:
                    best_n = cnt
                    best_med = median(xs_s[i_s:j_s])
            if best_n >= 3 and best_med >= LARGE_MS:
                v = day_to_vis[d]
                vis_big[v].append(best_med)
                vis_win[v].append(1.0 if is_winter(d) else 0.0)
        w_ms = [median(vis_big[v]) for v in sorted(vis_big) if mean(vis_win[v]) > 0.5]
        s_ms = [median(vis_big[v]) for v in sorted(vis_big) if mean(vis_win[v]) <= 0.5]
        diff_ws = mean(w_ms) - mean(s_ms) if w_ms and s_ms else math.nan
        ws_draws = []
        if w_ms and s_ms:
            nw, ns = len(w_ms), len(s_ms)
            for _ in range(B_BOOT):
                ws_draws.append(math.fsum(w_ms[rng_b4_len.randrange(nw)] for _j in range(nw)) / nw - math.fsum(s_ms[rng_b4_len.randrange(ns)] for _j in range(ns)) / ns)
        ws_lo = quantile_type7(ws_draws, 0.025) if ws_draws else math.nan
        ws_hi = quantile_type7(ws_draws, 0.975) if ws_draws else math.nan

        loud_l = [t for t in rows_l if t["loud_clicks"] >= LOUD_MIN]
        vis_counts = collections.defaultdict(lambda: [0, 0, 0, 0, 0, 0])
        for t in loud_l:
            vc = vis_counts[day_to_vis[t["date"]]]
            is_lg = int(t["spacing_ms"] is not None and t["spacing_ms"] >= LARGE_MS)
            if t["pace_s"] < 0.6:
                vc[0] += 1; vc[1] += is_lg
            elif t["pace_s"] <= 0.8:
                vc[2] += 1; vc[3] += is_lg
            else:
                vc[4] += 1; vc[5] += is_lg
        vkeys = sorted(vis_counts)
        tot_vc = [sum(vis_counts[v][k] for v in vkeys) for k in range(6)]
        rel_fs = (tot_vc[1] / tot_vc[0]) / (tot_vc[5] / tot_vc[4]) if (tot_vc[0] > 0 and tot_vc[4] > 0 and tot_vc[5] > 0) else math.nan
        tot_lg_c = tot_vc[1] + tot_vc[3] + tot_vc[5]
        sh_le08 = (tot_vc[1] + tot_vc[3]) / tot_lg_c if tot_lg_c > 0 else math.nan
        fs_draws, le08_draws = [], []
        kv = len(vkeys)
        varr = [vis_counts[v] for v in vkeys]
        for _ in range(B_BOOT):
            c0 = c1 = c2 = c3 = c4 = c5 = 0
            for _j in range(kv):
                a0, a1, a2, a3, a4, a5 = varr[rng_b4_len.randrange(kv)]
                c0 += a0; c1 += a1; c2 += a2; c3 += a3; c4 += a4; c5 += a5
            if c0 > 0 and c4 > 0 and c5 > 0:
                fs_draws.append((c1 / c0) / (c5 / c4))
            if c1 + c3 + c5 > 0:
                le08_draws.append((c1 + c3) / (c1 + c3 + c5))
        fs_lo = quantile_type7(fs_draws, 0.025) if len(fs_draws) >= int(0.95 * B_BOOT) else math.nan
        fs_hi = quantile_type7(fs_draws, 0.975) if len(fs_draws) >= int(0.95 * B_BOOT) else math.nan
        le_lo = quantile_type7(le08_draws, 0.025) if len(le08_draws) >= int(0.95 * B_BOOT) else math.nan
        le_hi = quantile_type7(le08_draws, 0.975) if len(le08_draws) >= int(0.95 * B_BOOT) else math.nan
        lines.append(
            f"B4_LEN_PACE scope={lname} w_vis={len(w_ms)} s_vis={len(s_ms)} w_minus_s={fmt_f(diff_ws, 4, True)} ci_ws={fmt_f(ws_lo, 4, True)},{fmt_f(ws_hi, 4, True)} "
            f"fast_n={tot_vc[0]} fast_lg={tot_vc[1]} mid_n={tot_vc[2]} mid_lg={tot_vc[3]} slow_n={tot_vc[4]} slow_lg={tot_vc[5]} "
            f"rel_fast_slow={fmt_f(rel_fs, 4)} ci_fs={fmt_f(fs_lo, 4)},{fmt_f(fs_hi, 4)} "
            f"sh_le08={fmt_f(sh_le08)} ci_le08={fmt_f(le_lo)},{fmt_f(le_hi)}"
        )

    # B4.4 Stay persistence (with al_6_18_ci and al_48_120_ci reported explicitly!)
    all_large = [t for t in all_trains if t["spacing_ms"] is not None and t["spacing_ms"] >= LARGE_MS]
    stay_subsets = [
        ("full_5612", tr_5612_large),
        ("no_h3_anom_5612", [t for t in tr_5612_large if not in_h3_anom(t["date"])]),
        ("H2_2023_2024", [t for t in tr_5612_large if t["hydrophone"] == 2]),
        ("H3_all", [t for t in tr_5612_large if t["hydrophone"] == 3]),
        ("H3_anom", [t for t in tr_5612_large if in_h3_anom(t["date"])]),
        ("H3_other", [t for t in tr_5612_large if t["hydrophone"] == 3 and not in_h3_anom(t["date"])]),
        ("full_11yr", all_large),
        ("full_11yr_no_h3_anom", [t for t in all_large if not in_h3_anom(t["date"])]),
    ]
    for sname, srows in stay_subsets:
        sr = stay_analyze_subset(srows, rng_b4_stay)
        if sname == "full_5612":
            require(sr["valid"] and sr["n_trains"] == 1260 and sr["n_days"] == 306 and sr["n_clusters"] == 64, "stay full_5612 counts mismatch")
            require(sr["dp_6_18"] == 222 and round(100 * sr["p_6_18"]) == 52 and round(100 * sr["al_6_18"]) == 50, "stay full_5612 6-18h mismatch")
            require(sr["dp_48_120"] == 421 and round(100 * sr["p_48_120"]) == 38 and round(100 * sr["al_48_120"]) == 42, "stay full_5612 48-120h mismatch")
            require(sr["dp_far"] == 18047 and round(100 * sr["al_far"]) == 25, "stay full_5612 far mismatch")
        if sr["valid"]:
            lines.append(
                f"B4_STAY scope={sname} trains={sr['n_trains']} days={sr['n_days']} clusters={sr['n_clusters']} "
                f"dp_6_18={sr['dp_6_18']} p_6_18={fmt_f(sr['p_6_18'], 2)} s_6_18={fmt_f(sr['s_6_18'], 2)} "
                f"al_6_18={fmt_f(sr['al_6_18'])} ci_al6={fmt_f(sr['al_6_18_ci'][0])},{fmt_f(sr['al_6_18_ci'][1])} "
                f"ex_6_18={fmt_f(sr['ex_6_18'], 6, True)} ci_ex6={fmt_f(sr['ex_6_18_ci'][0], 6, True)},{fmt_f(sr['ex_6_18_ci'][1], 6, True)} "
                f"dp_48_120={sr['dp_48_120']} p_48_120={fmt_f(sr['p_48_120'], 2)} s_48_120={fmt_f(sr['s_48_120'], 2)} "
                f"al_48_120={fmt_f(sr['al_48_120'])} ci_al48={fmt_f(sr['al_48_120_ci'][0])},{fmt_f(sr['al_48_120_ci'][1])} "
                f"ex_48_120={fmt_f(sr['ex_48_120'], 6, True)} ci_ex48={fmt_f(sr['ex_48_120_ci'][0], 6, True)},{fmt_f(sr['ex_48_120_ci'][1], 6, True)} "
                f"dp_far={sr['dp_far']} al_far={fmt_f(sr['al_far'])} ci_far={fmt_f(sr['al_far_ci'][0])},{fmt_f(sr['al_far_ci'][1])}"
            )
        else:
            lines.append(f"B4_STAY scope={sname} trains={sr['n_trains']} days={sr['n_days']} clusters={sr['n_clusters']} valid=0")

    lines.append("")

    # -----------------------------------------------------------------------
    # Module C: Quantitative Audit of the 1,898 Slow Click Trains
    # -----------------------------------------------------------------------
    lines.append("[MODULE_C_SLOW_TRAINS_AUDIT]")

    n_slow_complete = sum(1 for s in slow_joined if s["day_trains_total"] <= 24)
    n_slow_capped = len(slow_joined) - n_slow_complete
    days_slow_complete = len({s["date"] for s in slow_joined if s["day_trains_total"] <= 24})
    days_slow_capped = len({s["date"] for s in slow_joined if s["day_trains_total"] > 24})
    n_near_start = sum(1 for s in slow_joined if s["begin_s"] < 600.0)
    n_near_end = sum(1 for s in slow_joined if s["end_s"] > 85800.0)
    n_over_86400 = sum(1 for s in slow_joined if s["end_s"] > 86400.0)
    missed_h2 = sum(1 for s in slow_joined if s["missed_screen"] and s["hydrophone"] == 2)
    missed_h3 = sum(1 for s in slow_joined if s["missed_screen"] and s["hydrophone"] == 3)

    lines.append(
        f"C1_AUDIT total={len(slow_joined)} clean={len(slow_joined) - n_missed} missed={n_missed} missed_rate={fmt_f(n_missed / len(slow_joined))} "
        f"missed_h2={missed_h2} missed_h3={missed_h3} complete_le24={n_slow_complete} capped_gt24={n_slow_capped} "
        f"days_le24={days_slow_complete} days_gt24={days_slow_capped} "
        f"begin_lt600={n_near_start} end_gt85800={n_near_end} end_gt86400={n_over_86400}"
    )

    # C2: Full-precision pace_s distributions (all 6 variables with full quantiles!) + rounded sensitivity
    rng_c2 = random.Random(SEED_C2_BOOT)
    slow_clean = [s for s in slow_joined if not s["missed_screen"]]
    c2_groups = [
        ("all_1898", slow_joined),
        ("clean_1888", slow_clean),
        ("H2_2023_2024", [s for s in slow_joined if s["hydrophone"] == 2]),
        ("H3_2025_2026", [s for s in slow_joined if s["hydrophone"] == 3]),
        ("hist_2015_2018", slow_1518),
        ("hist_2019_2022", slow_1922),
    ]
    for gname, grows in c2_groups:
        paces_full = [r["pace_s"] for r in grows]
        gaps_v = [float(r["gaps"]) for r in grows]
        durs_v = [r["duration_s"] for r in grows]
        louds_v = [float(r["loud_clicks"]) for r in grows if r["loud_clicks"] is not None]
        halfs_v = [r["half"] for r in grows]
        thirds_v = [r["thirds"] for r in grows]
        n_d = len({r["date"] for r in grows})
        lines.append(f"C2_VAR group={gname} var=pace_s n={len(paces_full)} days={n_d} {dist_summary_str(paces_full, 4)}")
        lines.append(f"C2_VAR group={gname} var=gaps n={len(gaps_v)} days={n_d} {dist_summary_str(gaps_v, 2)}")
        lines.append(f"C2_VAR group={gname} var=duration_s n={len(durs_v)} days={n_d} {dist_summary_str(durs_v, 2)}")
        lines.append(f"C2_VAR group={gname} var=loud_clicks n={len(louds_v)} days={n_d} {dist_summary_str(louds_v, 2)}")
        lines.append(f"C2_VAR group={gname} var=half n={len(halfs_v)} days={n_d} {dist_summary_str(halfs_v, 4)}")
        lines.append(f"C2_VAR group={gname} var=thirds n={len(thirds_v)} days={n_d} {dist_summary_str(thirds_v, 4)}")

    slow_bands = [
        ("1.1_1.3", lambda p: 1.1 <= p < 1.3),
        ("1.3_1.6", lambda p: 1.3 <= p < 1.6),
        ("1.6_2.0", lambda p: 1.6 <= p < 2.0),
        ("2.0_2.5", lambda p: 2.0 <= p <= 2.5),
    ]
    c2_band_meds = []
    for bname, bpred in slow_bands:
        bs = [s for s in slow_joined if bpred(s["pace_s"])]
        mh = median([s["half"] for s in bs])
        mt = median([s["thirds"] for s in bs])
        c2_band_meds.append((mh, mt))
        lines.append(
            f"C2_PACE_BAND basis=pace_s band={bname} n={len(bs)} share={fmt_f(len(bs) / len(slow_joined))} "
            f"h2={sum(1 for s in bs if s['hydrophone'] == 2)} h3={sum(1 for s in bs if s['hydrophone'] == 3)} "
            f"missed={sum(1 for s in bs if s['missed_screen'])} half_med={fmt_f(mh, 4)} thirds_med={fmt_f(mt, 4)} "
            f"dur_med={fmt_f(median([s['duration_s'] for s in bs]), 2)} gaps_med={fmt_f(median([float(s['gaps']) for s in bs]), 1)}"
        )

    # Rounded pace sensitivity & boundary rows differing between pace_s and rounded pace
    for bname, bpred in slow_bands:
        bs = [s for s in slow_joined if bpred(s["pace"])]
        lines.append(
            f"C2_PACE_BAND_ROUNDED basis=pace_3dec band={bname} n={len(bs)} share={fmt_f(len(bs) / len(slow_joined))} "
            f"missed={sum(1 for s in bs if s['missed_screen'])} half_med={fmt_f(median([s['half'] for s in bs]), 4)} "
            f"thirds_med={fmt_f(median([s['thirds'] for s in bs]), 4)}"
        )

    def band_of(p: float) -> str:
        for bn, bp in slow_bands:
            if bp(p):
                return bn
        return "other"

    bnd_rows = [s for s in slow_joined if band_of(s["pace_s"]) != band_of(s["pace"])]
    bnd_str = ",".join(f"{s['date']}:{s['pace_s']!r}->{s['pace']:.3f}" for s in bnd_rows) if bnd_rows else "none"
    lines.append(f"C2_PACE_BOUNDARY_DIFFS n={len(bnd_rows)} rows={bnd_str}")

    c2_corrs = {}
    for gname, grows in (("all_1898", slow_joined), ("clean_1888", slow_clean)):
        by_wk = collections.defaultdict(list)
        for s in grows:
            by_wk[s["iso_week"]].append((s["pace_s"], s["half"], s["thirds"]))
        rh = spearman_rho([s["pace_s"] for s in grows], [s["half"] for s in grows])
        rh_lo, rh_hi, _ = boot_one_sample(by_wk, lambda rs: spearman_rho([x[0] for x in rs], [x[1] for x in rs]), rng_c2)
        rt = spearman_rho([s["pace_s"] for s in grows], [s["thirds"] for s in grows])
        rt_lo, rt_hi, _ = boot_one_sample(by_wk, lambda rs: spearman_rho([x[0] for x in rs], [x[2] for x in rs]), rng_c2)
        c2_corrs[gname] = {"rh": rh, "rh_ci": (rh_lo, rh_hi), "rt": rt, "rt_ci": (rt_lo, rt_hi)}
        lines.append(
            f"C2_MISSED_CORR group={gname} rho_pace_half={fmt_f(rh, 6, True)} ci_half={fmt_f(rh_lo, 6, True)},{fmt_f(rh_hi, 6, True)} "
            f"rho_pace_thirds={fmt_f(rt, 6, True)} ci_thirds={fmt_f(rt_lo, 6, True)},{fmt_f(rt_hi, 6, True)}"
        )

    # C3: Seasonal, hydrophone, and diel rhythms
    rng_c3 = random.Random(SEED_C3_BOOT)
    slow_idx_set = matched_tr_ids

    c3_season_scopes = [
        ("all_2326", tr_2326),
        ("H2_2023_2024", [t for t in tr_2326 if t["hydrophone"] == 2]),
        ("H3", [t for t in tr_2326 if t["hydrophone"] == 3]),
        ("H3_no_anom", [t for t in tr_2326 if t["hydrophone"] == 3 and not in_h3_anom(t["date"])]),
        ("complete_le24", [t for t in tr_2326 if ed_by_date[t["date"]]["trains"] <= 24]),
    ]
    c3_season_res = {}
    for sname, tlist in c3_season_scopes:
        sum_t = [t for t in tlist if not t["winter"]]
        win_t = [t for t in tlist if t["winter"]]
        sum_sh = sum(1 for t in sum_t if t["idx"] in slow_idx_set) / len(sum_t)
        win_sh = sum(1 for t in win_t if t["idx"] in slow_idx_set) / len(win_t)
        diff_tw = sum_sh - win_sh

        def day_slow_blocks(rows_sub):
            by_d = collections.defaultdict(list)
            for t in rows_sub:
                by_d[t["date"]].append(1.0 if t["idx"] in slow_idx_set else 0.0)
            bl = collections.defaultdict(lambda: [0.0, 0.0])
            for d, vals in by_d.items():
                w = iso_week_key(d)
                bl[w][0] += mean(vals); bl[w][1] += 1.0
            return {k: (v[0], v[1]) for k, v in bl.items()}, mean([mean(v) for v in by_d.values()])

        def tr_slow_blocks(rows_sub):
            bl = collections.defaultdict(lambda: [0.0, 0.0])
            for t in rows_sub:
                w = t["iso_week"]
                bl[w][0] += 1.0 if t["idx"] in slow_idx_set else 0.0
                bl[w][1] += 1.0
            return {k: (v[0], v[1]) for k, v in bl.items()}

        sb_tw, wb_tw = tr_slow_blocks(sum_t), tr_slow_blocks(win_t)
        sb_dw, sum_dw = day_slow_blocks(sum_t)
        wb_dw, win_dw = day_slow_blocks(win_t)
        diff_dw = sum_dw - win_dw

        tw_lo, tw_hi, _ = boot_two_period_ratio_diff(sb_tw, wb_tw, rng_c3)
        dw_lo, dw_hi, _ = boot_two_period_ratio_diff(sb_dw, wb_dw, rng_c3)
        p_tw, exc_tw = perm_two_period_ratio(sb_tw, wb_tw, diff_tw, rng_c3)
        split_sw = len(set(sb_tw) & set(wb_tw))

        c3_season_res[sname] = {"diff_tw": diff_tw, "tw_ci": (tw_lo, tw_hi), "p_tw": p_tw, "diff_dw": diff_dw}
        lines.append(
            f"C3_SEASON scope={sname} sum_n={len(sum_t)} sum_slow={sum(1 for t in sum_t if t['idx'] in slow_idx_set)} sum_sh={fmt_f(sum_sh)} "
            f"win_n={len(win_t)} win_slow={sum(1 for t in win_t if t['idx'] in slow_idx_set)} win_sh={fmt_f(win_sh)} "
            f"diff_tw={fmt_f(diff_tw, 6, True)} ci_tw={fmt_f(tw_lo, 6, True)},{fmt_f(tw_hi, 6, True)} p_tw={fmt_f(p_tw)} exc={exc_tw} "
            f"diff_dw={fmt_f(diff_dw, 6, True)} ci_dw={fmt_f(dw_lo, 6, True)},{fmt_f(dw_hi, 6, True)} split_wks={split_sw}"
        )

    for m in range(1, 13):
        mm = f"{m:02d}"
        ed_m = [r for r in counted_2326 if r["date"][5:7] == mm]
        tr_m = [t for t in tr_2326 if t["date"][5:7] == mm]
        sl_m = [t for t in tr_m if t["idx"] in slow_idx_set]
        days_tr = len({t["date"] for t in tr_m})
        days_sl = len({t["date"] for t in sl_m})
        lines.append(
            f"C3_CAL_MONTH month={mm} counted_days={len(ed_m)} train_days={days_tr} slow_days={days_sl} "
            f"slow_day_rate_all={fmt_f(days_sl / len(ed_m))} slow_day_rate_trdays={fmt_f(days_sl / days_tr if days_tr else math.nan)} "
            f"fetched={len(tr_m)} slow={len(sl_m)} slow_share={fmt_f(len(sl_m) / len(tr_m) if tr_m else math.nan)}"
        )

    for wname, dpred in (
        ("H2_2023_2024", lambda d: hydrophone_of(d) == 2 and d >= "2023-01-01"),
        ("H3_pre", in_h3_pre), ("H3_anom", in_h3_anom), ("H3_post", in_h3_post),
    ):
        ed_w = [r for r in counted_2326 if dpred(r["date"])]
        tr_w = [t for t in tr_2326 if dpred(t["date"])]
        sl_w = [t for t in tr_w if t["idx"] in slow_idx_set]
        lines.append(
            f"C3_WINDOW scope={wname} counted_days={len(ed_w)} slow_days={len({t['date'] for t in sl_w})} "
            f"fetched={len(tr_w)} slow={len(sl_w)} slow_share={fmt_f(len(sl_w) / len(tr_w) if tr_w else math.nan)}"
        )

    reg_2326 = [t for t in tr_2326 if t["idx"] not in slow_idx_set]
    mixed_days_set = {t["date"] for t in slow_joined} & {t["date"] for t in reg_2326}

    c3_diel_res = {}
    for dname, s_rows, r_rows in (
        ("all_2326", slow_joined, reg_2326),
        ("mixed_days", [t for t in slow_joined if t["date"] in mixed_days_set], [t for t in reg_2326 if t["date"] in mixed_days_set]),
    ):
        dr = eval_diel_comparison(s_rows, r_rows, rng_c3)
        c3_diel_res[dname] = dr
        lines.append(
            f"C3_DIEL scope={dname} n_slow={dr['n_slow']} night_slow={fmt_f(dr['night_slow'])} r_slow={fmt_f(dr['r_slow'])} "
            f"n_reg={dr['n_reg']} night_reg={fmt_f(dr['night_reg'])} r_reg={fmt_f(dr['r_reg'])} "
            f"diff_night={fmt_f(dr['diff'], 6, True)} ci={fmt_f(dr['ci'][0], 6, True)},{fmt_f(dr['ci'][1], 6, True)} "
            f"diff_wk_blk={fmt_f(dr['diff_wk_blk'], 6, True)} p_wk_blk={fmt_f(dr['p_wk_blk'])} "
            f"diff_wk_eq={fmt_f(dr['diff_wk_eq'], 6, True)} p_wk_eq={fmt_f(dr['p_wk_eq'])} "
            f"p_within_wk={fmt_f(dr['p_within_wk'])} mixed_wks={dr['mixed_wks']} "
            f"pst_q_slow={','.join(str(x) for x in dr['pst_q_slow'])} pst_q_reg={','.join(str(x) for x in dr['pst_q_reg'])}"
        )

    # C4: IPI vs tempo & subgroup contrasts + same-day slow-regular IPI matching
    rng_c4 = random.Random(SEED_C4_BOOT)
    c4_scopes = [
        ("all_2326", tr_2326),
        ("H2_2023_2024", [t for t in tr_2326 if t["hydrophone"] == 2]),
        ("H3", [t for t in tr_2326 if t["hydrophone"] == 3]),
        ("H3_anom", [t for t in tr_2326 if in_h3_anom(t["date"])]),
        ("H3_other", [t for t in tr_2326 if t["hydrophone"] == 3 and not in_h3_anom(t["date"])]),
    ]
    for sname, tlist in c4_scopes:
        for pbname, ppred in pace_bands:
            sub = [t for t in tlist if ppred(t["pace_s"])]
            ld = [t for t in sub if t["loud_clicks"] >= LOUD_MIN]
            sp = [t for t in ld if t["spacing_ms"] is not None]
            lg = [t for t in sp if t["spacing_ms"] >= LARGE_MS]
            an = [t for t in lg if in_anom_band(t["spacing_ms"])]
            sm = [t for t in sp if t["spacing_ms"] < LARGE_MS]
            lines.append(
                f"C4_IPI_BY_PACE scope={sname} band={pbname} n={len(sub)} loud={len(ld)} spaced={len(sp)} "
                f"large={len(lg)} anom_85_90={len(an)} small={len(sm)} "
                f"large_of_loud={fmt_f(len(lg) / len(ld) if ld else math.nan)} "
                f"anom_of_large={fmt_f(len(an) / len(lg) if lg else math.nan)} "
                f"med_large={fmt_f(median([t['spacing_ms'] for t in lg]), 4)}"
            )

    sc_ld = [s for s in slow_clean if s["loud_clicks"] >= LOUD_MIN]
    sc_sp = [s for s in sc_ld if s["spacing_ms"] is not None]
    sc_lg = [s for s in sc_sp if s["spacing_ms"] >= LARGE_MS]
    sc_an = [s for s in sc_lg if in_anom_band(s["spacing_ms"])]
    lines.append(
        f"C4_IPI_CLEAN_SLOW n={len(slow_clean)} loud={len(sc_ld)} spaced={len(sc_sp)} large={len(sc_lg)} "
        f"anom_85_90={len(sc_an)} large_of_loud={fmt_f(len(sc_lg) / len(sc_ld))} med_large={fmt_f(median([s['spacing_ms'] for s in sc_lg]), 4)}"
    )

    # Week-clustered CI on large_share(slow) - large_share(fast / reg_slow) across ALL scopes + clean_1888!
    clean_slow_ids = {s["tr_idx"] for s in slow_clean}
    tr_2326_clean = [t for t in tr_2326 if (t["idx"] not in slow_idx_set) or (t["idx"] in clean_slow_ids)]
    c4_contrast_scopes = c4_scopes + [("clean_1888", tr_2326_clean)]
    c4_diff_res = {}
    for sname, tlist in c4_contrast_scopes:
        for cname, band_b in (("slow_vs_fast", "fast"), ("slow_vs_reg_slow", "reg_slow")):
            pred_b = dict(pace_bands)[band_b]
            by_wk = collections.defaultdict(list)
            for t in tlist:
                if t["loud_clicks"] < LOUD_MIN:
                    continue
                is_lg = 1.0 if (t["spacing_ms"] is not None and t["spacing_ms"] >= LARGE_MS) else 0.0
                if t["pace_s"] >= 1.1:
                    by_wk[t["iso_week"]].append((1, is_lg))
                elif pred_b(t["pace_s"]):
                    by_wk[t["iso_week"]].append((0, is_lg))
            all_s = [v for rs in by_wk.values() for k, v in rs if k == 1]
            all_b = [v for rs in by_wk.values() for k, v in rs if k == 0]
            obs_d = mean(all_s) - mean(all_b) if (all_s and all_b) else math.nan
            lo_d, hi_d, _ = boot_one_sample(
                by_wk,
                lambda rs: (
                    mean([v for k, v in rs if k == 1]) - mean([v for k, v in rs if k == 0])
                    if any(k == 1 for k, _ in rs) and any(k == 0 for k, _ in rs) else math.nan
                ),
                rng_c4,
            )
            if sname == "all_2326":
                c4_diff_res[cname] = {"diff": obs_d, "ci": (lo_d, hi_d)}
            lines.append(
                f"C4_LARGE_CONTRAST scope={sname} name={cname} slow_rate={fmt_f(mean(all_s))} other_rate={fmt_f(mean(all_b))} "
                f"diff={fmt_f(obs_d, 6, True)} ci={fmt_f(lo_d, 6, True)},{fmt_f(hi_d, 6, True)}"
            )

    for gname, srows in (
        ("all_2326", slow_joined), ("clean_1888", slow_clean),
        ("H2_2023_2024", [s for s in slow_joined if s["hydrophone"] == 2]),
        ("H3", [s for s in slow_joined if s["hydrophone"] == 3]),
        ("no_h3_anom", [s for s in slow_joined if not in_h3_anom(s["date"])]),
    ):
        slg = [s for s in srows if s["spacing_ms"] is not None and s["spacing_ms"] >= LARGE_MS]
        by_wk = collections.defaultdict(list)
        for s in slg:
            by_wk[s["iso_week"]].append((s["pace_s"], s["spacing_ms"]))
        rho_v = spearman_rho([s["pace_s"] for s in slg], [s["spacing_ms"] for s in slg])
        lo_v, hi_v, _ = boot_one_sample(by_wk, lambda rs: spearman_rho([x[0] for x in rs], [x[1] for x in rs]), rng_c4)
        wks_sorted = sorted(by_wk)
        xs_flat = [x for w in wks_sorted for x, _ in by_wk[w]]
        y_blocks = [[y for _, y in by_wk[w]] for w in wks_sorted]
        exc_r = 0
        if not math.isnan(rho_v):
            perm_idx = list(range(len(y_blocks)))
            for _ in range(P_PERM):
                rng_c4.shuffle(perm_idx)
                ys_perm = [y for idx_w in perm_idx for y in y_blocks[idx_w]]
                rp = spearman_rho(xs_flat, ys_perm)
                if not math.isnan(rp) and abs(rp) >= abs(rho_v) - 1e-12:
                    exc_r += 1
        p_r = (exc_r + 1) / (P_PERM + 1) if not math.isnan(rho_v) else math.nan
        b1 = [s["spacing_ms"] for s in slg if 1.1 <= s["pace_s"] < 1.3]
        b2 = [s["spacing_ms"] for s in slg if 1.3 <= s["pace_s"] < 1.6]
        b3 = [s["spacing_ms"] for s in slg if 1.6 <= s["pace_s"] <= 2.5]
        b1_wk = collections.defaultdict(list)
        b2_wk = collections.defaultdict(list)
        b3_wk = collections.defaultdict(list)
        for s in slg:
            if 1.1 <= s["pace_s"] < 1.3:
                b1_wk[s["iso_week"]].append(s["spacing_ms"])
            elif 1.3 <= s["pace_s"] < 1.6:
                b2_wk[s["iso_week"]].append(s["spacing_ms"])
            elif 1.6 <= s["pace_s"] <= 2.5:
                b3_wk[s["iso_week"]].append(s["spacing_ms"])
        c1_lo, c1_hi, _ = boot_one_sample(dict(b1_wk), median, rng_c4)
        c2_lo, c2_hi, _ = boot_one_sample(dict(b2_wk), median, rng_c4)
        c3_lo, c3_hi, _ = boot_one_sample(dict(b3_wk), median, rng_c4)
        lines.append(
            f"C4_SLOW_TEMPO_IPI scope={gname} n_large={len(slg)} rho={fmt_f(rho_v, 6, True)} ci={fmt_f(lo_v, 6, True)},{fmt_f(hi_v, 6, True)} "
            f"p_perm={fmt_f(p_r)} n_11_13={len(b1)} med_11_13={fmt_f(median(b1), 4)} ci_11_13={fmt_f(c1_lo, 4)},{fmt_f(c1_hi, 4)} "
            f"n_13_16={len(b2)} med_13_16={fmt_f(median(b2), 4)} ci_13_16={fmt_f(c2_lo, 4)},{fmt_f(c2_hi, 4)} "
            f"n_16_25={len(b3)} med_16_25={fmt_f(median(b3), 4)} ci_16_25={fmt_f(c3_lo, 4)},{fmt_f(c3_hi, 4)}"
        )

    def eval_sameday_sr_match(s_by_day: dict[str, list[float]], r_by_day: dict[str, list[float]], rng: random.Random) -> dict:
        slow_lg_days = len(s_by_day)
        slow_lg_trains = sum(len(v) for v in s_by_day.values())
        common = sorted(set(s_by_day) & set(r_by_day))
        if not common:
            return {
                "days": 0, "slow_lg_days": slow_lg_days, "slow_lg_trains": slow_lg_trains,
                "slow_matched": 0, "reg_matched": 0, "slow_unmatched": slow_lg_trains, "unmatched_days": slow_lg_days,
                "pair_hits": 0, "pair_total": 0, "obs_pooled": math.nan,
                "obs": math.nan, "null_mean": math.nan, "excess": math.nan, "p_upper": math.nan,
            }

        slow_matched = sum(len(s_by_day[d]) for d in common)
        reg_matched = sum(len(r_by_day[d]) for d in common)
        pair_hits = sum(1 for d in common for a in s_by_day[d] for b in r_by_day[d] if abs(a - b) < ALIKE_MS)
        pair_total = sum(len(s_by_day[d]) * len(r_by_day[d]) for d in common)
        obs_pooled = pair_hits / pair_total if pair_total > 0 else math.nan

        def match_rate(day_pairs):
            return mean([sum(1 for a in sv for b in rv if abs(a - b) < ALIKE_MS) / (len(sv) * len(rv)) for sv, rv in day_pairs])

        obs = match_rate([(s_by_day[d], r_by_day[d]) for d in common])
        strata = collections.defaultdict(list)
        for d in common:
            strata[(hydrophone_of(d), is_winter(d))].append(d)
        null_vals = []
        exc = 0
        for _ in range(P_PERM):
            dp = []
            for ds in strata.values():
                shuf = list(ds)
                rng.shuffle(shuf)
                for d_s, d_r in zip(shuf, ds):
                    dp.append((s_by_day[d_s], r_by_day[d_r]))
            nv = match_rate(dp)
            null_vals.append(nv)
            if nv >= obs - 1e-12:
                exc += 1
        return {
            "days": len(common), "slow_lg_days": slow_lg_days, "slow_lg_trains": slow_lg_trains,
            "slow_matched": slow_matched, "reg_matched": reg_matched,
            "slow_unmatched": slow_lg_trains - slow_matched, "unmatched_days": slow_lg_days - len(common),
            "pair_hits": pair_hits, "pair_total": pair_total, "obs_pooled": obs_pooled,
            "obs": obs, "null_mean": mean(null_vals), "excess": obs - mean(null_vals), "p_upper": (exc + 1) / (P_PERM + 1),
        }

    s_lg_day = collections.defaultdict(list)
    for s in slow_joined:
        if s["spacing_ms"] is not None and s["spacing_ms"] >= LARGE_MS:
            s_lg_day[s["date"]].append(s["spacing_ms"])
    r_lg_day = collections.defaultdict(list)
    for r in reg_2326:
        if r["spacing_ms"] is not None and r["spacing_ms"] >= LARGE_MS:
            r_lg_day[r["date"]].append(r["spacing_ms"])

    sr_match_all = eval_sameday_sr_match(s_lg_day, r_lg_day, rng_c4)
    sr_match_noanom = eval_sameday_sr_match({d: v for d, v in s_lg_day.items() if not in_h3_anom(d)}, {d: v for d, v in r_lg_day.items() if not in_h3_anom(d)}, rng_c4)
    sr_match_h2 = eval_sameday_sr_match({d: v for d, v in s_lg_day.items() if hydrophone_of(d) == 2}, {d: v for d, v in r_lg_day.items() if hydrophone_of(d) == 2}, rng_c4)
    sr_match_h3 = eval_sameday_sr_match({d: v for d, v in s_lg_day.items() if hydrophone_of(d) == 3}, {d: v for d, v in r_lg_day.items() if hydrophone_of(d) == 3}, rng_c4)
    for mname, mr in (("all_2326", sr_match_all), ("no_h3_anom", sr_match_noanom), ("H2_2023_2024", sr_match_h2), ("H3", sr_match_h3)):
        lines.append(
            f"C4_SAMEDAY_SR_IPI scope={mname} days={mr['days']} slow_lg_days={mr['slow_lg_days']} slow_lg_trains={mr['slow_lg_trains']} "
            f"slow_matched={mr['slow_matched']} reg_matched={mr['reg_matched']} slow_unmatched={mr['slow_unmatched']} unmatched_days={mr['unmatched_days']} "
            f"pair_hits={mr['pair_hits']} pair_total={mr['pair_total']} obs_pooled={fmt_f(mr['obs_pooled'])} "
            f"obs={fmt_f(mr['obs'])} null_mean={fmt_f(mr['null_mean'])} excess={fmt_f(mr['excess'], 6, True)} p_upper={fmt_f(mr['p_upper'])}"
        )

    # C5: Temporal adjacency (all strata INCLUDING no_cross_midnight nulls, full cross-midnight counts, day-weighted shares)
    rng_c5 = random.Random(SEED_C5_NULL)
    counted_day_set = {day_num_2023(r["date"]) for r in counted_2326}
    complete_day_set = {day_num_2023(r["date"]) for r in counted_2326 if r["trains"] <= 24}
    hyd_by_dn = {day_num_2023(r["date"]): r["hydrophone"] for r in counted_2326}
    date_by_dn = {day_num_2023(r["date"]): r["date"] for r in counted_2326}

    def build_reg_by_dn(reg_rows: list[dict]) -> dict[int, list[tuple[float, float, dict]]]:
        m = collections.defaultdict(list)
        for r in reg_rows:
            dn = day_num_2023(r["date"])
            m[dn].append((dn * 86400.0 + r["begin_s"], dn * 86400.0 + r["end_s"], r))
        return dict(m)

    reg_by_dn_all = build_reg_by_dn(reg_2326)
    reg_by_dn_fastmed = build_reg_by_dn([r for r in reg_2326 if r["pace_s"] < 0.8])

    slow_days_set = {s["date"] for s in slow_joined}
    slow_only_days = slow_days_set - {r["date"] for r in reg_2326}
    slow_on_slow_only = sum(1 for s in slow_joined if s["date"] in slow_only_days)
    lines.append(
        f"C5_DAY_TYPES slow_days={len(slow_days_set)} mixed_days={len(mixed_days_set)} slow_only_days={len(slow_only_days)} "
        f"slow_trains_on_mixed={len(slow_joined) - slow_on_slow_only} slow_trains_on_slow_only={slow_on_slow_only} "
        f"share_on_mixed={fmt_f((len(slow_joined) - slow_on_slow_only) / len(slow_joined))}"
    )

    def emit_c5(prefix: str, label: str, res: dict, horizon: float) -> None:
        lines.append(
            f"{prefix}_ADJ label={label} W={int(horizon)} n={res['n']} overlaps={res['overlaps']} "
            f"cross_pairs={res['cross_pairs']} cross_trains={res['cross_trains']} cross_only={res['cross_only']} "
            f"br={res['br']} fo={res['fo']} po={res['po']} iso={res['iso']} "
            f"any={fmt_f(res['any_rate'])} ci_any={fmt_f(res['any_ci'][0])},{fmt_f(res['any_ci'][1])} "
            f"has_next={fmt_f(res['has_next'])} has_prev={fmt_f(res['has_prev'])} "
            f"any_dw={fmt_f(res['any_dw'])} has_next_dw={fmt_f(res['has_next_dw'])} has_prev_dw={fmt_f(res['has_prev_dw'])} "
            f"nearest_next_sh={fmt_f(res['nearest_next_sh'])} "
            f"asym_tw={fmt_f(res['asym_tw'], 6, True)} ci_asym={fmt_f(res['asym_ci'][0], 6, True)},{fmt_f(res['asym_ci'][1], 6, True)} p_sf={fmt_f(res['p_sf'])} p_sf_exact={fmt_p_exact(res['p_sf_exact'])} "
            f"asym_dw={fmt_f(res['asym_dw'], 6, True)} ci_asym_dw={fmt_f(res['asym_dw_ci'][0], 6, True)},{fmt_f(res['asym_dw_ci'][1], 6, True)} p_sf_dw={fmt_f(res['p_sf_dw'])}"
        )
        if "ex_shift" in res:
            lines.append(
                f"{prefix}_NULLS label={label} W={int(horizon)} matched_n={res['matched_n']} obs_matched={fmt_f(res['obs_matched'])} "
                f"shift_mean={fmt_f(res['shift_mean'])} ex_shift={fmt_f(res['ex_shift'], 6, True)} ci_shift={fmt_f(res['shift_ci'][0], 6, True)},{fmt_f(res['shift_ci'][1], 6, True)} "
                f"split_season_wks={res['split_season_wks']} wk_perm_mean={fmt_f(res['wk_perm_mean'])} p_wk_perm={fmt_f(res['p_wk_perm'])} "
                f"mixed_n={res['mixed_n']} obs_circ={fmt_f(res['obs_circ'])} circ_mean={fmt_f(res['circ_mean'])} ex_circ={fmt_f(res['ex_circ'], 6, True)} p_circ={fmt_f(res['p_circ'])}"
            )

    c5_1800 = run_adjacency_block_core(slow_joined, reg_by_dn_all, counted_day_set, hyd_by_dn, date_by_dn, 1800.0, rng_c5, True, True)
    emit_c5("C5", "all_1898", c5_1800, 1800.0)
    emit_c5("C5", "all_1898", run_adjacency_block_core(slow_joined, reg_by_dn_all, counted_day_set, hyd_by_dn, date_by_dn, 600.0, rng_c5, True, True), 600.0)
    emit_c5("C5", "all_1898", run_adjacency_block_core(slow_joined, reg_by_dn_all, counted_day_set, hyd_by_dn, date_by_dn, 3600.0, rng_c5, True, True), 3600.0)

    slow_le24 = [s for s in slow_joined if s["day_trains_total"] <= 24]
    le24_near_capped_adj = sum(
        1 for s in slow_le24
        if (s["begin_s"] <= 1800.0 and (day_num_2023(s["date"]) - 1) in counted_day_set and (day_num_2023(s["date"]) - 1) not in complete_day_set)
        or (86400.0 - s["end_s"] <= 1800.0 and (day_num_2023(s["date"]) + 1) in counted_day_set and (day_num_2023(s["date"]) + 1) not in complete_day_set)
    )
    lines.append(f"C5_COMPLETE_BOUNDARY le24_slow={len(slow_le24)} near_capped_neighbor_day={le24_near_capped_adj}")

    c5_le24 = run_adjacency_block_core(slow_le24, reg_by_dn_all, complete_day_set, hyd_by_dn, date_by_dn, 1800.0, rng_c5, True, True)
    emit_c5("C5", "complete_le24", c5_le24, 1800.0)
    emit_c5("C5", "clean_1888", run_adjacency_block_core(slow_clean, reg_by_dn_all, counted_day_set, hyd_by_dn, date_by_dn, 1800.0, rng_c5, True, True), 1800.0)
    emit_c5("C5", "reg_lt08", run_adjacency_block_core(slow_joined, reg_by_dn_fastmed, counted_day_set, hyd_by_dn, date_by_dn, 1800.0, rng_c5, True, True), 1800.0)
    emit_c5("C5", "no_cross_midnight", run_adjacency_block_core(slow_joined, reg_by_dn_all, counted_day_set, hyd_by_dn, date_by_dn, 1800.0, rng_c5, False, True), 1800.0)
    emit_c5("C5", "H2_2023_2024", run_adjacency_block_core([s for s in slow_joined if s["hydrophone"] == 2], reg_by_dn_all, counted_day_set, hyd_by_dn, date_by_dn, 1800.0, rng_c5, True, True), 1800.0)
    emit_c5("C5", "H3", run_adjacency_block_core([s for s in slow_joined if s["hydrophone"] == 3], reg_by_dn_all, counted_day_set, hyd_by_dn, date_by_dn, 1800.0, rng_c5, True, True), 1800.0)
    emit_c5("C5", "summer", run_adjacency_block_core([s for s in slow_joined if not s["winter"]], reg_by_dn_all, counted_day_set, hyd_by_dn, date_by_dn, 1800.0, rng_c5, True, True), 1800.0)
    emit_c5("C5", "winter", run_adjacency_block_core([s for s in slow_joined if s["winter"]], reg_by_dn_all, counted_day_set, hyd_by_dn, date_by_dn, 1800.0, rng_c5, True, True), 1800.0)

    # C6: Adjacent pace transitions & same-whale IPI continuity (INCLUDING cross-midnight adjacent pairs!)
    def run_c6_block(recs_c5: list[dict], rng: random.Random, allow_cross_adj: bool = True) -> dict:
        prev_paces = [r["prec"]["pace_s"] for r in recs_c5 if r["hp"] and r["prec"] is not None]
        next_paces = [r["nrec"]["pace_s"] for r in recs_c5 if r["hn"] and r["nrec"] is not None]

        adj_pairs = []  # (iso_week, slow_date, slow_ms, reg_ms, is_cross)
        nonadj_pairs = []
        for r in recs_c5:
            s = r["s"]
            if s["spacing_ms"] is None or s["spacing_ms"] < LARGE_MS:
                continue
            dn = r["dn"]
            sh = hyd_by_dn[dn]
            ts, te = r["ts"], r["te"]
            cand_days = [dn]
            if allow_cross_adj:
                if (dn - 1) in counted_day_set and hyd_by_dn.get(dn - 1) == sh:
                    cand_days.append(dn - 1)
                if (dn + 1) in counted_day_set and hyd_by_dn.get(dn + 1) == sh:
                    cand_days.append(dn + 1)
            for cd in cand_days:
                for r_start, r_end, rec in reg_by_dn_all.get(cd, ()):
                    if rec["spacing_ms"] is None or rec["spacing_ms"] < LARGE_MS:
                        continue
                    gap = (ts - r_end) if r_end <= ts else ((r_start - te) if r_start >= te else 0.0)
                    if gap <= 1800.0:
                        adj_pairs.append((s["iso_week"], s["date"], s["spacing_ms"], rec["spacing_ms"], cd != dn))
                    elif cd == dn:
                        nonadj_pairs.append((s["iso_week"], s["date"], s["spacing_ms"], rec["spacing_ms"], False))

        def pair_alike_week_boot(plist):
            if not plist:
                return math.nan, math.nan, math.nan, 0
            obs = sum(1 for _, _, a, b, _ in plist if abs(a - b) < ALIKE_MS) / len(plist)
            bl = collections.defaultdict(lambda: [0.0, 0.0])
            for w, _, a, b, _ in plist:
                bl[w][0] += 1.0 if abs(a - b) < ALIKE_MS else 0.0
                bl[w][1] += 1.0
            lo, hi, _ = boot_one_sample_weighted_sums({k: (v[0], v[1]) for k, v in bl.items()}, rng)
            return obs, lo, hi, len({d for _, d, _, _, _ in plist})

        adj_al, adj_lo, adj_hi, adj_days = pair_alike_week_boot(adj_pairs)
        non_al, non_lo, non_hi, non_days = pair_alike_week_boot(nonadj_pairs)
        diff_an = adj_al - non_al if is_finite(adj_al) and is_finite(non_al) else math.nan

        wk_both = collections.defaultdict(list)
        for w, _, a, b, _ in adj_pairs:
            wk_both[w].append((1, 1.0 if abs(a - b) < ALIKE_MS else 0.0))
        for w, _, a, b, _ in nonadj_pairs:
            wk_both[w].append((0, 1.0 if abs(a - b) < ALIKE_MS else 0.0))
        dan_lo, dan_hi, _ = boot_one_sample(
            wk_both,
            lambda rs: (
                mean([v for k, v in rs if k == 1]) - mean([v for k, v in rs if k == 0])
                if any(k == 1 for k, _ in rs) and any(k == 0 for k, _ in rs) else math.nan
            ),
            rng,
        )
        adj_strata = collections.defaultdict(list)
        for _, d, a, b, _ in adj_pairs:
            adj_strata[(hydrophone_of(d), is_winter(d))].append((a, b))
        exc_c6 = 0
        null_c6 = []
        if adj_pairs:
            for _ in range(P_PERM):
                hits = tot = 0
                for ps in adj_strata.values():
                    bs = [b for _, b in ps]
                    rng.shuffle(bs)
                    for (a, _), b2 in zip(ps, bs):
                        if abs(a - b2) < ALIKE_MS:
                            hits += 1
                        tot += 1
                nv = hits / tot
                null_c6.append(nv)
                if nv >= adj_al - 1e-12:
                    exc_c6 += 1
        p_c6 = (exc_c6 + 1) / (P_PERM + 1) if adj_pairs else math.nan
        return {
            "prev_n": len(prev_paces), "prev_med": median(prev_paces),
            "next_n": len(next_paces), "next_med": median(next_paces),
            "adj_n": len(adj_pairs), "adj_hits": sum(1 for _, _, a, b, _ in adj_pairs if abs(a - b) < ALIKE_MS),
            "adj_cross": sum(1 for x in adj_pairs if x[4]),
            "adj_days": adj_days, "adj_al": adj_al, "adj_ci": (adj_lo, adj_hi),
            "non_n": len(nonadj_pairs), "non_days": non_days, "non_al": non_al, "non_ci": (non_lo, non_hi),
            "diff_an": diff_an, "diff_ci": (dan_lo, dan_hi),
            "null_mean": mean(null_c6), "p_upper": p_c6,
        }

    rng_c6 = random.Random(SEED_C6_BOOT)
    c6_main = run_c6_block(c5_1800["recs"], rng_c6, allow_cross_adj=True)
    lines.append(
        f"C6_TRANSITION prev_n={c6_main['prev_n']} prev_med_pace={fmt_f(c6_main['prev_med'], 4)} "
        f"next_n={c6_main['next_n']} next_med_pace={fmt_f(c6_main['next_med'], 4)} "
        f"adj_lg_pairs={c6_main['adj_n']} adj_hits={c6_main['adj_hits']} adj_cross_midnight={c6_main['adj_cross']} "
        f"adj_days={c6_main['adj_days']} adj_alike={fmt_f(c6_main['adj_al'])} ci_adj={fmt_f(c6_main['adj_ci'][0])},{fmt_f(c6_main['adj_ci'][1])} "
        f"nonadj_lg_pairs={c6_main['non_n']} nonadj_days={c6_main['non_days']} nonadj_alike={fmt_f(c6_main['non_al'])} ci_nonadj={fmt_f(c6_main['non_ci'][0])},{fmt_f(c6_main['non_ci'][1])} "
        f"diff_adj_nonadj={fmt_f(c6_main['diff_an'], 6, True)} ci_diff={fmt_f(c6_main['diff_ci'][0], 6, True)},{fmt_f(c6_main['diff_ci'][1], 6, True)} "
        f"adj_null_mean={fmt_f(c6_main['null_mean'])} p_adj_upper={fmt_f(c6_main['p_upper'])}"
    )
    lines.append("")

    # -----------------------------------------------------------------------
    # Verdicts strictly per Section 5 of frozen plan.md
    # -----------------------------------------------------------------------
    lines.append("[VERDICTS]")
    c_anom_oth = b1_contrasts["H3_anom_vs_H3_other"]
    c_oth_h2 = b1_contrasts["H3_other_vs_H2"]
    c_oth_h2_23 = b1_contrasts["H3_other_vs_H2_2023_2024"]
    c_pre_h2_23 = b1_contrasts["H3_pre_vs_H2_2023_2024"]
    c_post_h2_23 = b1_contrasts["H3_post_vs_H2_2023_2024"]
    h3_cov = b3_cov_results["H3"]
    h3a_cov = b3_cov_results["H3_anom"]

    verdict_b, (d1, d2, d3, d4) = evaluate_track1_verdict(
        c_anom_oth["d_tw"], c_anom_oth["tw_ci"], c_anom_oth["p_tw"], c_anom_oth["d_dw"],
        period_stats["H3_other"]["sh_tw"], period_stats["H3_anom"]["sh_tw"],
        c_oth_h2["d_tw"], c_oth_h2["tw_ci"],
        q_h3_anom_rate, p_h3["p2_exc"],
        c_oth_h2_23["d_med"], c_oth_h2_23["med_ci"],
        c_pre_h2_23["d_med"], c_post_h2_23["d_med"],
        h3_cov["rho_n_sh"], h3_cov["rho_n_sh_ci"],
        h3a_cov["sh_clk0"], h3a_cov["sh_all"],
    )
    lines.append(f"V_TRACK1_GATES D1={d1} D2={d2} D3={d3} D4={d4}")
    lines.append(f"V_TRACK1_VERDICT={verdict_b}")

    c2_all_c = c2_corrs["all_1898"]
    cs_all = c3_season_res["all_2326"]
    cs_h2 = c3_season_res["H2_2023_2024"]
    cs_h3 = c3_season_res["H3"]
    cd_all = c3_diel_res["all_2326"]
    sf_d = c4_diff_res["slow_vs_fast"]

    cv1, cv2a, cv2b, cv3, cv4a, cv4b = evaluate_track2_verdicts(
        n_missed / len(slow_joined), c2_band_meds,
        c2_all_c["rh"], c2_all_c["rh_ci"], c2_all_c["rt"], c2_all_c["rt_ci"],
        cs_all["diff_tw"], cs_all["tw_ci"], cs_all["p_tw"], cs_h2["diff_tw"], cs_h3["diff_tw"],
        cd_all["diff"], cd_all["ci"], cd_all["p_wk_blk"],
        sf_d["diff"], sf_d["ci"], sr_match_all["excess"], sr_match_all["p_upper"],
        c5_1800["ex_shift"], c5_1800["shift_ci"], c5_1800["p_wk_perm"],
        c5_1800["ex_circ"], c5_1800["p_circ"],
        c5_le24["ex_shift"], c5_le24["ex_circ"],
        c5_1800["asym_tw"], c5_1800["asym_ci"], c5_1800["p_sf"], c5_le24["asym_tw"],
    )
    lines.append(f"V_TRACK2_VERDICTS C_V1={cv1} C_V2a={cv2a} C_V2b={cv2b} C_V3={cv3} C_V4a={cv4a} C_V4b={cv4b}")
    lines.append("")

    # -----------------------------------------------------------------------
    # Post-hoc sensitivity checks (explicitly separated from frozen plan!)
    # -----------------------------------------------------------------------
    lines.append("[POSTHOC_SENSITIVITY]")
    rng_ph = random.Random(SEED_POSTHOC)

    # 1. Clock-offset horizon jitter sensitivity (monterey-16k-clock whole-second offsets)
    for w_s in (1795.0, 1799.0, 1800.0, 1801.0, 1805.0):
        any_c = hn_c = hp_c = 0
        for r in c5_1800["recs"]:
            hp = r["dp"] <= w_s
            hn = r["dnxt"] <= w_s
            if hp or hn:
                any_c += 1
            if hn:
                hn_c += 1
            if hp:
                hp_c += 1
        lines.append(f"PH_CLOCK_W W={int(w_s)} n={len(slow_joined)} any_n={any_c} has_next_n={hn_c} has_prev_n={hp_c} asym_tw={fmt_f((hn_c - hp_c) / len(slow_joined), 6, True)}")

    # 2. C5 post-hoc sub-strata for C-V4b heterogeneity (H3_le24, H2_le24, H3_no_anom, H3_anom)
    for lbl, ssub, aset in (
        ("H3_complete_le24", [s for s in slow_le24 if s["hydrophone"] == 3], complete_day_set),
        ("H2_complete_le24", [s for s in slow_le24 if s["hydrophone"] == 2], complete_day_set),
        ("H3_no_anom", [s for s in slow_joined if s["hydrophone"] == 3 and not in_h3_anom(s["date"])], counted_day_set),
        ("H3_anom", [s for s in slow_joined if in_h3_anom(s["date"])], counted_day_set),
    ):
        emit_c5("PH_C5", lbl, run_adjacency_block_core(ssub, reg_by_dn_all, aset, hyd_by_dn, date_by_dn, 1800.0, rng_ph, True, False), 1800.0)

    # 3. C6 same-day-only adjacent sensitivity (excluding the 3 cross-midnight pairs)
    c6_sd = run_c6_block(c5_1800["recs"], rng_ph, allow_cross_adj=False)
    lines.append(
        f"PH_C6_SAMEDAY adj_lg_pairs={c6_sd['adj_n']} adj_hits={c6_sd['adj_hits']} adj_days={c6_sd['adj_days']} "
        f"adj_alike={fmt_f(c6_sd['adj_al'])} ci_adj={fmt_f(c6_sd['adj_ci'][0])},{fmt_f(c6_sd['adj_ci'][1])} "
        f"diff_adj_nonadj={fmt_f(c6_sd['diff_an'], 6, True)} ci_diff={fmt_f(c6_sd['diff_ci'][0], 6, True)},{fmt_f(c6_sd['diff_ci'][1], 6, True)} "
        f"adj_null_mean={fmt_f(c6_sd['null_mean'])} p_adj_upper={fmt_f(c6_sd['p_upper'])}"
    )

    # 4. C3 seasonal + diel and C6 transition on clean_1888 (verifying 10 missed-click trains change nothing)
    sum_cl = [t for t in tr_2326_clean if not t["winter"]]
    win_cl = [t for t in tr_2326_clean if t["winter"]]
    s_sh_cl = sum(1 for t in sum_cl if t["idx"] in clean_slow_ids) / len(sum_cl)
    w_sh_cl = sum(1 for t in win_cl if t["idx"] in clean_slow_ids) / len(win_cl)
    d_cl_tw = s_sh_cl - w_sh_cl
    sb_cl = collections.defaultdict(lambda: [0.0, 0.0])
    wb_cl = collections.defaultdict(lambda: [0.0, 0.0])
    for t in sum_cl:
        sb_cl[t["iso_week"]][0] += 1.0 if t["idx"] in clean_slow_ids else 0.0; sb_cl[t["iso_week"]][1] += 1.0
    for t in win_cl:
        wb_cl[t["iso_week"]][0] += 1.0 if t["idx"] in clean_slow_ids else 0.0; wb_cl[t["iso_week"]][1] += 1.0
    sb_cl_m = {k: (v[0], v[1]) for k, v in sb_cl.items()}
    wb_cl_m = {k: (v[0], v[1]) for k, v in wb_cl.items()}
    cl_lo, cl_hi, _ = boot_two_period_ratio_diff(sb_cl_m, wb_cl_m, rng_ph)
    cl_p, _ = perm_two_period_ratio(sb_cl_m, wb_cl_m, d_cl_tw, rng_ph)
    lines.append(
        f"PH_C3_SEASON_CLEAN sum_n={len(sum_cl)} sum_slow={sum(1 for t in sum_cl if t['idx'] in clean_slow_ids)} sum_sh={fmt_f(s_sh_cl)} "
        f"win_n={len(win_cl)} win_slow={sum(1 for t in win_cl if t['idx'] in clean_slow_ids)} win_sh={fmt_f(w_sh_cl)} "
        f"diff_tw={fmt_f(d_cl_tw, 6, True)} ci_tw={fmt_f(cl_lo, 6, True)},{fmt_f(cl_hi, 6, True)} p_tw={fmt_f(cl_p)}"
    )
    dr_cl = eval_diel_comparison(slow_clean, reg_2326, rng_ph)
    lines.append(
        f"PH_C3_DIEL_CLEAN n_slow={dr_cl['n_slow']} night_slow={fmt_f(dr_cl['night_slow'])} n_reg={dr_cl['n_reg']} night_reg={fmt_f(dr_cl['night_reg'])} "
        f"diff_night={fmt_f(dr_cl['diff'], 6, True)} ci={fmt_f(dr_cl['ci'][0], 6, True)},{fmt_f(dr_cl['ci'][1], 6, True)} "
        f"diff_wk_blk={fmt_f(dr_cl['diff_wk_blk'], 6, True)} p_wk_blk={fmt_f(dr_cl['p_wk_blk'])} "
        f"diff_wk_eq={fmt_f(dr_cl['diff_wk_eq'], 6, True)} p_wk_eq={fmt_f(dr_cl['p_wk_eq'])} p_within_wk={fmt_f(dr_cl['p_within_wk'])}"
    )
    c6_cl = run_c6_block([r for r in c5_1800["recs"] if not r["s"]["missed_screen"]], rng_ph, allow_cross_adj=True)
    lines.append(
        f"PH_C6_CLEAN prev_n={c6_cl['prev_n']} prev_med_pace={fmt_f(c6_cl['prev_med'], 4)} "
        f"next_n={c6_cl['next_n']} next_med_pace={fmt_f(c6_cl['next_med'], 4)} "
        f"adj_lg_pairs={c6_cl['adj_n']} adj_hits={c6_cl['adj_hits']} adj_alike={fmt_f(c6_cl['adj_al'])} "
        f"ci_adj={fmt_f(c6_cl['adj_ci'][0])},{fmt_f(c6_cl['adj_ci'][1])} p_adj_upper={fmt_f(c6_cl['p_upper'])}"
    )

    meta = {
        "verdict_b": verdict_b,
        "d_gates": (d1, d2, d3, d4),
        "verdicts_c": (cv1, cv2a, cv2b, cv3, cv4a, cv4b),
    }
    return lines, meta


# ---------------------------------------------------------------------------
# Comprehensive end-to-end synthetic self-tests (verdicts, nulls, fail-closed)
# ---------------------------------------------------------------------------

def run_self_test() -> int:
    # 1. Fail-closed SHA-256 and require() gate tests (must raise RuntimeError, not AssertionError)
    with tempfile.TemporaryDirectory() as td:
        tp = pathlib.Path(td)
        f = tp / "probe.txt"
        f.write_bytes(b"monterey-audit-probe")
        good_h = sha256_file(f)
        require(verify_hashes(tp, {"probe.txt": good_h}) == 1, "hash pass check failed")
        f.write_bytes(b"monterey-audit-probX")
        caught = False
        try:
            verify_hashes(tp, {"probe.txt": good_h})
        except RuntimeError:
            caught = True
        require(caught, "SHA-256 gate did not raise RuntimeError on tampered input")
    caught_req = False
    try:
        require(False, "synthetic gate trip")
    except RuntimeError:
        caught_req = True
    require(caught_req, "require() did not raise RuntimeError")

    # 2. Quantile R-type-7 & Spearman with ties
    require(abs(quantile_type7([10.0, 20.0, 30.0, 40.0], 0.25) - 17.5) < 1e-12, "q25 failed")
    require(abs(quantile_type7([10.0, 20.0, 30.0, 40.0], 0.75) - 32.5) < 1e-12, "q75 failed")
    require(abs(spearman_rho([1.0, 2.0, 2.0, 4.0], [10.0, 20.0, 20.0, 40.0]) - 1.0) < 1e-12, "spearman +1 failed")
    require(abs(spearman_rho([1.0, 2.0, 3.0, 4.0], [4.0, 3.0, 2.0, 1.0]) + 1.0) < 1e-12, "spearman -1 failed")

    # 3. Solar elevation at MBARI MARS (mars-sun-height longitude sensitivity)
    alt_noon = solar_elevation_deg("2025-06-21", 20.0 * 3600.0)
    alt_midn = solar_elevation_deg("2025-12-21", 8.0 * 3600.0)
    require(alt_noon > 70.0 and alt_midn < -60.0, "solar noon/midnight check failed")
    alt_buggy = solar_elevation_deg("2025-06-21", 15.0 * 3600.0, MARS_LAT_DEG, -121.1868)
    alt_true = solar_elevation_deg("2025-06-21", 15.0 * 3600.0, MARS_LAT_DEG, MARS_LON_DEG)
    require(abs(alt_buggy - alt_true) > 0.5, "mars-sun-height longitude shift not detected")

    # 4. Exact stay.py MLE parity (ternary vs brute-force) + synthetic recovery
    rng = random.Random(42)
    syn_trains = []
    base_d = datetime.date(2023, 1, 1)
    for w_idx in range(18):
        d0 = base_d + datetime.timedelta(days=20 * w_idx)
        m0 = 7.2 + (w_idx % 9) * 0.25
        m1 = 7.2 + ((w_idx + 4) % 9) * 0.25
        for hr, m in ((2.0, m0), (12.0, m0 + rng.gauss(0, 0.04)), (74.0, m1), (84.0, m1 + rng.gauss(0, 0.04))):
            dd = d0 + datetime.timedelta(days=int(hr // 24))
            syn_trains.append({"date": dd.isoformat(), "begin_s": (hr % 24.0) * 3600.0, "spacing_ms": max(7.0, m), "hydrophone": 2})
    res_tern = stay_analyze_subset(syn_trains, random.Random(7), b_draws=100, brute_force_p=False)
    res_brute = stay_analyze_subset(syn_trains, random.Random(7), b_draws=100, brute_force_p=True)
    require(res_tern["p_6_18"] == res_brute["p_6_18"] and res_tern["s_6_18"] == res_brute["s_6_18"], "stay 6-18h ternary!=brute")
    require(res_tern["p_48_120"] == res_brute["p_48_120"] and res_tern["s_48_120"] == res_brute["s_48_120"], "stay 48-120h ternary!=brute")
    require(res_tern["p_6_18"] >= 0.85 and res_tern["p_48_120"] <= 0.15, f"stay recovery failed: {res_tern}")

    # 5. Full Track 1 verdict path: localized biological vs persistent hardware vs NaN D4 guard
    def make_blocks(n_wks: int, p_anom: float, seed: int) -> dict[str, tuple[float, float]]:
        rr = random.Random(seed)
        return {f"W{i:03d}": (float(sum(1 for _ in range(10) if rr.random() < p_anom)), 10.0) for i in range(n_wks)}

    b_anom = make_blocks(24, 0.80, 101)
    b_oth = make_blocks(24, 0.35, 102)
    b_h2 = make_blocks(24, 0.36, 103)
    sh_an = sum(x for x, _ in b_anom.values()) / 240.0
    sh_ot = sum(x for x, _ in b_oth.values()) / 240.0
    sh_h2 = sum(x for x, _ in b_h2.values()) / 240.0
    ci_ao = boot_two_period_ratio_diff(b_anom, b_oth, random.Random(104), b_draws=400)[:2]
    p_ao, _ = perm_two_period_ratio(b_anom, b_oth, sh_an - sh_ot, random.Random(105), p_draws=400)
    ci_oh = boot_two_period_ratio_diff(b_oth, b_h2, random.Random(106), b_draws=400)[:2]

    v_bio, g_bio = evaluate_track1_verdict(
        sh_an - sh_ot, ci_ao, p_ao, sh_an - sh_ot, sh_ot, sh_an, sh_ot - sh_h2, ci_oh,
        0.01, 0, -0.05, (-0.25, 0.15), -0.05, -0.05, 0.05, (-0.15, 0.20), sh_an, sh_an,
    )
    require(v_bio == "BIOLOGICAL_CONCENTRATION_CONSISTENT" and g_bio == ("LOCALIZED", "PASS", "NO_GLOBAL_SHIFT", "CLEAN"), f"Track1 bio failed: {v_bio} {g_bio}")

    # NaN noise correlation MUST fail D4 -> MIXED_OR_INCONCLUSIVE (never CLEAN!)
    v_nan, g_nan = evaluate_track1_verdict(
        sh_an - sh_ot, ci_ao, p_ao, sh_an - sh_ot, sh_ot, sh_an, sh_ot - sh_h2, ci_oh,
        0.01, 0, -0.05, (-0.25, 0.15), -0.05, -0.05, math.nan, (math.nan, math.nan), sh_an, sh_an,
    )
    require(g_nan[3] == "CONFOUNDED" and v_nan == "MIXED_OR_INCONCLUSIVE", f"Track1 NaN guard failed: {v_nan} {g_nan}")

    # Persistent H3 shift across H3_pre, H3_anom, H3_post -> HARDWARE_OR_PERSISTENT_SHIFT_CONSISTENT
    b_pers = make_blocks(24, 0.78, 107)
    sh_pe = sum(x for x, _ in b_pers.values()) / 240.0
    ci_ap = boot_two_period_ratio_diff(b_anom, b_pers, random.Random(108), b_draws=400)[:2]
    p_ap, _ = perm_two_period_ratio(b_anom, b_pers, sh_an - sh_pe, random.Random(109), p_draws=400)
    ci_ph = boot_two_period_ratio_diff(b_pers, b_h2, random.Random(110), b_draws=400)[:2]
    v_hw, g_hw = evaluate_track1_verdict(
        sh_an - sh_pe, ci_ap, p_ap, sh_an - sh_pe, sh_pe, sh_an, sh_pe - sh_h2, ci_ph,
        0.01, 0, 0.55, (0.35, 0.75), 0.50, 0.52, 0.05, (-0.15, 0.20), sh_an, sh_an,
    )
    require(v_hw == "HARDWARE_OR_PERSISTENT_SHIFT_CONSISTENT" and g_hw[0] == "PERSISTENT_H3" and g_hw[2] == "GLOBAL_SHIFT", f"Track1 hw failed: {v_hw} {g_hw}")

    # 6. Full Track 2 end-to-end adjacency + nulls + verdict path (precedes vs symmetric + cross-midnight)
    syn_allowed = set(range(140))  # 20 ISO weeks
    syn_hyd = {d: 3 for d in syn_allowed}
    syn_date = {d: (EPOCH_2023 + datetime.timedelta(days=d)).isoformat() for d in syn_allowed}

    # Case A: Slow always 300 s BEFORE regular on 20 scattered active days (varying weekday & time)
    syn_s_prec = []
    syn_r_prec = collections.defaultdict(list)
    for w in range(20):
        d = w * 7 + (w % 5)
        ds = syn_date[d]
        sb = 15000.0 + w * 2500.0
        syn_s_prec.append({"date": ds, "begin_s": sb, "end_s": sb + 40.0, "iso_week": iso_week_key(ds)})
        rb = sb + 340.0
        syn_r_prec[d].append((d * 86400.0 + rb, d * 86400.0 + rb + 30.0, {"begin_s": rb, "end_s": rb + 30.0, "pace_s": 0.75}))
    res_prec = run_adjacency_block_core(
        syn_s_prec, dict(syn_r_prec), syn_allowed, syn_hyd, syn_date, 1800.0, random.Random(301),
        True, True, b_draws=300, p_wk_draws=200, p_circ_draws=200, p_sf_draws=300,
    )
    vt_prec = evaluate_track2_verdicts(
        0.005, [(0.0, 0.0)] * 4, 0.02, (-0.05, 0.08), 0.03, (-0.04, 0.09),
        0.20, (0.10, 0.30), 0.001, 0.25, 0.15,
        -0.01, (-0.05, 0.03), 0.60,
        0.12, (0.06, 0.18), 0.25, 0.001,
        res_prec["ex_shift"], res_prec["shift_ci"], res_prec["p_wk_perm"],
        res_prec["ex_circ"], res_prec["p_circ"],
        res_prec["ex_shift"], res_prec["ex_circ"],
        res_prec["asym_tw"], res_prec["asym_ci"], res_prec["p_sf"], res_prec["asym_tw"],
    )
    require(vt_prec[4] == "CO_OCCURS_WITH_HUNTING" and vt_prec[5] == "PRECEDES_REGULAR", f"Track2 precedes failed: {vt_prec}")

    # Case B: Symmetric alternating (half before, half after, varying weekday & time) -> SYMMETRIC_NO_DIRECTIONAL_ORDER
    syn_s_sym = []
    syn_r_sym = collections.defaultdict(list)
    for w in range(20):
        d = w * 7 + (w % 5)
        ds = syn_date[d]
        sb = 15000.0 + w * 2500.0
        syn_s_sym.append({"date": ds, "begin_s": sb, "end_s": sb + 40.0, "iso_week": iso_week_key(ds)})
        rb = (sb + 340.0) if (w % 2 == 0) else (sb - 340.0)
        syn_r_sym[d].append((d * 86400.0 + rb, d * 86400.0 + rb + 30.0, {"begin_s": rb, "end_s": rb + 30.0, "pace_s": 0.75}))
    res_sym = run_adjacency_block_core(
        syn_s_sym, dict(syn_r_sym), syn_allowed, syn_hyd, syn_date, 1800.0, random.Random(302),
        True, True, b_draws=300, p_wk_draws=200, p_circ_draws=200, p_sf_draws=300,
    )
    vt_sym = evaluate_track2_verdicts(
        0.005, [(0.0, 0.0)] * 4, 0.02, (-0.05, 0.08), 0.03, (-0.04, 0.09),
        0.20, (0.10, 0.30), 0.001, 0.25, 0.15,
        -0.01, (-0.05, 0.03), 0.60,
        0.12, (0.06, 0.18), 0.25, 0.001,
        res_sym["ex_shift"], res_sym["shift_ci"], res_sym["p_wk_perm"],
        res_sym["ex_circ"], res_sym["p_circ"],
        res_sym["ex_shift"], res_sym["ex_circ"],
        res_sym["asym_tw"], res_sym["asym_ci"], res_sym["p_sf"], res_sym["asym_tw"],
    )
    require(vt_sym[4] == "CO_OCCURS_WITH_HUNTING" and vt_sym[5] == "SYMMETRIC_NO_DIRECTIONAL_ORDER", f"Track2 sym failed: {vt_sym}")

    # Cross-midnight link + C-V4a negative ex_circ guard
    _, dnxt_ok, _, _, _, ncross_ok, _ = eval_adjacency_single(
        86040.0, 86100.0, 0, {1: [(86700.0, 86740.0, {"pace_s": 0.7})]}, {0, 1}, {0: 2, 1: 2}, allow_cross_midnight=True
    )
    require(abs(dnxt_ok - 600.0) < 1e-9 and ncross_ok is True, "cross-midnight check failed")
    vt_negcirc = evaluate_track2_verdicts(
        0.005, [(0.0, 0.0)] * 4, 0.02, (-0.05, 0.08), 0.03, (-0.04, 0.09),
        0.20, (0.10, 0.30), 0.001, 0.25, 0.15, -0.01, (-0.05, 0.03), 0.60,
        0.12, (0.06, 0.18), 0.25, 0.001,
        0.30, (0.20, 0.40), 0.001, -0.05, 0.001, 0.30, 0.10, 0.0, (-0.05, 0.05), 0.80, 0.0,
    )
    require(vt_negcirc[4] == "VISIT_LEVEL_ONLY", f"C-V4a ex_circ<=0 guard failed: {vt_negcirc[4]}")

    print("SELF-TEST PASS: all 6 end-to-end synthetic validation suites passed.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit Monterey 2026 (#5612) H3 IPI anomaly and 1,898 slow trains.")
    parser.add_argument("--no-write", action="store_true", help="Recompute and assert zero diff against existing summary.txt without writing.")
    parser.add_argument("--self-test", action="store_true", help="Run synthetic validation tests and exit.")
    args = parser.parse_args()

    if args.self_test:
        return run_self_test()

    lines, meta = run_pipeline(ROOT)
    rendered = "\n".join(lines) + "\n"

    if args.no_write:
        if not SUMMARY_PATH.is_file():
            raise SystemExit(f"NO-WRITE FAIL: {SUMMARY_PATH} does not exist")
        existing = SUMMARY_PATH.read_text(encoding="utf-8")
        if existing != rendered:
            raise SystemExit("NO-WRITE FAIL: recomputed output differs from existing summary.txt")
        print(f"NO-WRITE PASS: exact 0-byte diff against summary.txt ({len(lines)} lines).")
        return 0

    SUMMARY_PATH.write_text(rendered, encoding="utf-8", newline="\n")
    print(
        f"ANALYZE DONE: wrote {SUMMARY_PATH.name} ({len(lines)} lines) | "
        f"Track1={meta['verdict_b']} gates={meta['d_gates']} | Track2={meta['verdicts_c']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
