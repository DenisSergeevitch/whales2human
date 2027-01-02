#!/usr/bin/env python3
"""Exploratory secondary audit of Monterey 2026 (#5612) H3 IPI anomaly and 1,898 slow trains.

Strictly implements the frozen plan in experiments/monterey-2026-audit/plan.md using
pure Python standard library only (zero external packages, zero network access,
100% local repository files). Verifies all 12 SHA-256 checksums before parsing any CSV
and enforces fail-closed reproduction of #5612 baseline counts before scoring Modules B and C.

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

# Frozen plan constants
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
# Basic utilities
# ---------------------------------------------------------------------------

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
            raise SystemExit(f"SHA256 FAIL: missing file {rel}")
        got = sha256_file(path)
        if got != want:
            raise SystemExit(f"SHA256 FAIL: {rel} expected {want}, got {got}")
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
    if signed:
        return f"{val:+.{digits}f}"
    return f"{val:.{digits}f}"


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
    """Fast exact bootstrap for ratio of sums (num / den) across cluster blocks."""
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
    """Two-sample block bootstrap on ratio(A) - ratio(B), each block holding (num, den)."""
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
            na += x
            da += y
        for _j in range(kb):
            x, y = ab[rng.randrange(kb)]
            nb += x
            db += y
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
    n_tot = len(pooled)
    idx = list(range(n_tot))
    exceed = 0
    abs_obs = abs(obs_diff)
    for _ in range(p_draws):
        rng.shuffle(idx)
        na = da = 0.0
        for i in idx[:ka]:
            x, y = pooled[i]
            na += x
            da += y
        nb = tot_n - na
        db = tot_d - da
        if da > 0.0 and db > 0.0:
            diff = na / da - nb / db
            if abs(diff) >= abs_obs - 1e-12:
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
    n_tot = len(pooled)
    idx = list(range(n_tot))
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
                "idx": idx,
                "date": d,
                "begin_s": b,
                "end_s": e,
                "pace_s": p,
                "loud_clicks": ld,
                "spacing_ms": sp,
                "hydrophone": hydrophone_of(d),
                "winter": is_winter(d),
                "iso_week": iso_week_key(d),
                "utc_h": mid / 3600.0,
                "alt_deg": solar_elevation_deg(d, mid),
                "source": "5612",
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
                "idx": idx,
                "date": d,
                "begin_s": b,
                "end_s": e,
                "pace_s": p,
                "loud_clicks": ld,
                "spacing_ms": sp,
                "hydrophone": hydrophone_of(d),
                "winter": is_winter(d),
                "iso_week": iso_week_key(d),
                "utc_h": mid / 3600.0,
                "alt_deg": solar_elevation_deg(d, mid),
                "source": "4622",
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
                "date": d,
                "begin": b,
                "end": e,
                "pace": float(r["pace"]),
                "gaps": int(r["gaps"]),
                "half": float(r["half"]),
                "thirds": float(r["thirds"]),
                "duration_s": e - b,
                "hydrophone": hydrophone_of(d),
                "winter": is_winter(d),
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
    if not (m0 and m1 and m2 and m3):
        raise SystemExit(f"PARSE FAIL: could not parse {path}")
    return {
        "trains": int(m0.group(1)),
        "days": int(m0.group(2)),
        "p1_ratio": float(m1.group(1)),
        "p1_null": float(m1.group(2)),
        "p1_exc": int(m1.group(3)),
        "p2_ratio": float(m2.group(1)),
        "p2_null": float(m2.group(2)),
        "p2_exc": int(m2.group(3)),
        "p3_ratio": float(m3.group(1)),
        "p3_null": float(m3.group(2)),
        "p3_exc": int(m3.group(3)),
    }


def scan_known_faults(root: pathlib.Path) -> list[str]:
    hits = []
    pat = re.compile(r"\b(?:s470m|s470o|mars|mbari|monterey)\b|monterey-|mars-", re.I)
    with (root / "tools/known-faults.csv").open("r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            blob = " ".join([r["id"], r["sources"], r["recordings"], r["field"], r["fault"], r["evidence"]])
            if pat.search(blob):
                hits.append(r["id"])
    return sorted(hits)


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
    """Exact stay.py mixture MLE point estimates + cluster-bootstrap alike_015 & excess_015."""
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

    # Build pairs for 6-18h, 48-120h, and FAR (240-9600h) on the same hydrophone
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

    # Compute day-pair weights and cluster-pair aggregated weights for exact fast bootstrap
    win_weighted = {}
    win_cpair = {}
    for wk, plist in win_pairs.items():
        dp_counts = collections.Counter(p[1] for p in plist)
        w_list = []
        cp_agg = {}  # (ca, cb) -> [total_w, alike_w]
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

    # Build exact stay.py smoothed background density `two` from FAR
    size = int(round(max_off / STAY_FINE)) + 2
    hist = [0.0] * size
    for off, w in win_weighted["far"][0]:
        b = int(round(off / STAY_FINE))
        hist[b] += w
    # Reflect: hist[size-1:0:-1] + hist[0:size]
    refl = hist[:0:-1] + hist
    m_len = len(refl)
    kern = [math.exp(-0.5 * (m * STAY_FINE / STAY_BAND) ** 2) for m in range(-40, 41)]
    # Convolution mode='same' sliced at [size - 1:]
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
                # Log-likelihood is strictly concave in p on [0, 1]; ternary search on integer grid 0..100 is exact.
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

    # Exact cluster-bootstrap on alike_015 and excess_015 (matching stay.py weights(step, times))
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
        "n_trains": n,
        "n_days": n_days,
        "n_clusters": n_clusters,
        "valid": True,
        "dp_6_18": win_weighted["6_18"][1],
        "cl_6_18": win_weighted["6_18"][2],
        "p_6_18": p_6_18,
        "s_6_18": s_6_18,
        "al_6_18": al_6_18,
        "al_6_18_ci": ci_or_na(d_al_6),
        "ex_6_18": ex_6_18,
        "ex_6_18_ci": ci_or_na(d_ex_6),
        "dp_48_120": win_weighted["48_120"][1],
        "cl_48_120": win_weighted["48_120"][2],
        "p_48_120": p_48_120,
        "s_48_120": s_48_120,
        "al_48_120": al_48_120,
        "al_48_120_ci": ci_or_na(d_al_48),
        "ex_48_120": ex_48_120,
        "ex_48_120_ci": ci_or_na(d_ex_48),
        "dp_far": win_weighted["far"][1],
        "al_far": al_far,
        "al_far_ci": ci_or_na(d_al_far),
    }


# ---------------------------------------------------------------------------
# Helpers for lengths alike(), pace visits(), and C5 adjacency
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
            hits = 0
            for i in range(m):
                for j in range(i + 1, m):
                    if abs(xs[i] - xs[j]) < ALIKE_MS:
                        hits += 1
            day_rates.append(hits / pairs)
    return (mean(day_rates), len(day_rates)) if day_rates else (math.nan, 0)


def build_pace_visits(day_rows: list[tuple[str, int, float]]) -> list[dict]:
    """Exact monterey-sizes/pace.py visit construction: diff(day) > 2 starts new visit."""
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
            "vid": vid,
            "first": dates[0],
            "last": dates[-1],
            "dates": dates,
            "days": len(vdays),
            "log": mean(logs),
            "winter": w_frac > 0.5,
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
    ratio = math.exp(mw - ms)
    nw, ns = len(w), len(s)
    diffs = []
    below = 0
    for _ in range(b_draws):
        dw = math.fsum(w[rng.randrange(nw)] for _j in range(nw)) / nw
        ds = math.fsum(s[rng.randrange(ns)] for _j in range(ns)) / ns
        d = dw - ds
        diffs.append(d)
        if d < 0.0:
            below += 1
    return {
        "n_w": nw,
        "n_s": ns,
        "w_s": math.exp(mw),
        "s_s": math.exp(ms),
        "ratio": ratio,
        "lo": math.exp(quantile_type7(diffs, 0.025)),
        "hi": math.exp(quantile_type7(diffs, 0.975)),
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
        wt = len(w) * len(s) / (len(w) + len(s))
        groups.append((w, s, wt))
    tot_wt = math.fsum(g[2] for g in groups)
    obs_diff = math.fsum((mean(w) - mean(s)) * wt for w, s, wt in groups) / tot_wt
    diffs = []
    below = 0
    for _ in range(b_draws):
        acc = 0.0
        for w, s, wt in groups:
            nw, ns = len(w), len(s)
            dw = math.fsum(w[rng.randrange(nw)] for _j in range(nw)) / nw
            ds = math.fsum(s[rng.randrange(ns)] for _j in range(ns)) / ns
            acc += (dw - ds) * wt
        d = acc / tot_wt
        diffs.append(d)
        if d < 0.0:
            below += 1
    return {
        "ratio": math.exp(obs_diff),
        "lo": math.exp(quantile_type7(diffs, 0.025)),
        "hi": math.exp(quantile_type7(diffs, 0.975)),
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
    """Compute nearest preceding and following regular train gaps for one slow train."""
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
    """Minimum circular distance on [0, 86400) between [s_b, s_e] and shifted [r_b, r_e]."""
    rb = (r_b + shift) % 86400.0
    re_ = (r_e + shift) % 86400.0
    # Regular intervals are ~10-200 s; check circular overlap or shortest arc between endpoints
    s_len = s_e - s_b
    r_len = r_e - r_b
    d_rs = (rb - s_b) % 86400.0
    d_sr = (s_b - rb) % 86400.0
    if d_rs <= s_len or d_sr <= r_len:
        return 0.0
    gap_after = (rb - s_e) % 86400.0
    gap_before = (s_b - re_) % 86400.0
    return gap_after if gap_after < gap_before else gap_before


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
    # Module A: Fail-closed SHA-256 and #5612 baseline reproduction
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
    kf_hits = scan_known_faults(root)

    ed_by_date = {r["date"]: r for r in ed_rows}

    # Verify every-day.csv exact counts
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

    assert (n_dates, n_counted, n_nofile, n_notcounted) == (4141, 3799, 329, 13), "every-day sound breakdown mismatch"
    assert (n_whales_all, n_both_rt, n_neither_rt, n_row_only, n_train_only) == (1842, 1275, 1954, 567, 3), "every-day rules mismatch"
    assert (n_days_2326, n_whales_2326, n_trains_2326_ed) == (1159, 630, 17199), "every-day 2023-2026 mismatch"
    assert len(new_pace) == 1159 and n_trains_newpace == 17199, "new-pace.csv count mismatch"
    assert all(ed_by_date[r["date"]]["trains"] == r["trains"] for r in new_pace), "new-pace date-by-date mismatch"
    assert (n_oct_jan_whales, n_oct_jan_days) == (115, 123), "Oct 2025 - Jan 2026 count mismatch"
    assert gap_counted == 0, "unexpected counted day in hydrophone gap"
    for r in counted_rows:
        assert r["hydrophone"] == hydrophone_of(r["date"]), f"hydrophone mismatch on {r['date']}"

    # Verify trains.csv.gz and monterey-lengths/trains.csv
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

    assert (n_tr_5612, n_tr_5612_days, n_tr_5612_sp) == (8376, 583, 2150), "trains.csv.gz baseline mismatch"
    assert (n_tr_5612_large, n_tr_5612_large_days, stay_clusters_5612) == (1260, 306, 64), "trains.csv.gz stay baseline mismatch"
    assert (n_tr_2326, n_tr_2326_days, n_tr_2326_loud, n_tr_2326_sp) == (6819, 454, 5377, 1763), "trains 2023-2026 lengths baseline mismatch"
    assert (n_tr_2326_large_w, n_tr_2326_large_s) == (473, 574), "trains 2023-2026 large seasonal baseline mismatch"

    n_tr_4622 = len(tr_4622)
    tr_4622_large = [t for t in tr_4622 if t["spacing_ms"] is not None and t["spacing_ms"] >= LARGE_MS]
    overlap_4622_5612 = len({t["date"] for t in tr_4622} & {t["date"] for t in tr_5612})
    assert (n_tr_4622, len(tr_4622_large), len({t["date"] for t in tr_4622_large}), overlap_4622_5612) == (6840, 733, 183, 0), "monterey-lengths/trains.csv baseline mismatch"

    # Verify slow-trains.csv exact counts & 1-to-1 join to trains.csv.gz (2023-2026)
    n_slow = len(slow_5612)
    n_slow_days = len({s["date"] for s in slow_5612})
    n_slow_sum = sum(1 for s in slow_5612 if not s["winter"])
    n_slow_sum_days = len({s["date"] for s in slow_5612 if not s["winter"]})
    n_half_gt = sum(1 for s in slow_5612 if s["half"] > 0.5)
    n_thirds_gt = sum(1 for s in slow_5612 if s["thirds"] > 0.5)
    n_missed = sum(1 for s in slow_5612 if s["half"] > 0.5 or s["thirds"] > 0.5)
    n_missed_sum = sum(1 for s in slow_5612 if (s["half"] > 0.5 or s["thirds"] > 0.5) and not s["winter"])
    assert (n_slow, n_slow_days, n_slow_sum, n_slow_sum_days) == (1898, 305, 1341, 169), "slow-trains.csv baseline mismatch"
    assert (n_half_gt, n_thirds_gt, n_missed, n_missed_sum) == (4, 6, 10, 4), "slow-trains.csv missed screen mismatch"
    assert len(slow_1518) == 463 and len(slow_1922) == 841, "historical slow-trains baseline mismatch"

    # 1-to-1 join slow-trains.csv -> trains.csv.gz (2023-2026)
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
        if len(cands) != 1:
            raise SystemExit(f"JOIN FAIL: slow train {s['date']} {s['begin']} matched {len(cands)} trains in trains.csv.gz")
        mt = cands[0]
        if mt["idx"] in matched_tr_ids:
            raise SystemExit(f"JOIN FAIL: duplicate match for train idx {mt['idx']}")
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

    n_tr_2326_pace_ge11 = sum(1 for t in tr_2326 if t["pace_s"] >= 1.1)
    assert len(slow_joined) == 1898 and len(matched_tr_ids) == 1898

    # Verify quiet controls and pulses text
    q_h2_loud = [r for r in q_h2 if r["loud_sounds"] >= LOUD_MIN]
    q_h3_loud = [r for r in q_h3 if r["loud_sounds"] >= LOUD_MIN]
    assert (len(q_h2_loud), len({r["date"] for r in q_h2_loud}), sum(1 for r in q_h2_loud if r["spacing_ms"] is not None and r["spacing_ms"] >= LARGE_MS)) == (151, 82, 0)
    assert (len(q_h3_loud), len({r["date"] for r in q_h3_loud}), sum(1 for r in q_h3_loud if r["spacing_ms"] is not None and r["spacing_ms"] >= LARGE_MS)) == (111, 59, 2)
    assert (p_h2["trains"], p_h2["days"], p_h2["p2_ratio"], p_h2["p2_exc"]) == (60, 22, 1.01, 334)
    assert (p_h3["trains"], p_h3["days"], p_h3["p2_ratio"], p_h3["p2_exc"]) == (228, 79, 1.04, 0)
    assert kf_hits == ["mars-sun-height", "monterey-16k-clock"], f"unexpected known-faults hits: {kf_hits}"

    lines.append("[MODULE_A_BASELINE_AND_FAULTS]")
    lines.append(f"A_SHA256 verified={n_verified} expected={len(EXPECTED_HASHES)} status=PASS")
    lines.append(f"A_KNOWN_FAULTS hits={len(kf_hits)} ids={','.join(kf_hits)} h3_ipi_faults=0")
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
        f"matched_1to1={len(slow_joined)} tr_2326_pace_ge11={n_tr_2326_pace_ge11} hist_1518={len(slow_1518)} hist_1922={len(slow_1922)}"
    )
    lines.append(
        f"A_CONTROLS quiet_h2_loud={len(q_h2_loud)} quiet_h2_large=0 quiet_h3_loud={len(q_h3_loud)} quiet_h3_large=2 "
        f"pulses_h2_trains={p_h2['trains']} pulses_h2_days={p_h2['days']} pulses_h2_p2={p_h2['p2_ratio']:.2f} pulses_h2_exc={p_h2['p2_exc']} "
        f"pulses_h3_trains={p_h3['trains']} pulses_h3_days={p_h3['days']} pulses_h3_p2={p_h3['p2_ratio']:.2f} pulses_h3_exc={p_h3['p2_exc']}"
    )
    lines.append("")

    # Combine all 11-year fetched trains (zero date overlap verified above)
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
            "n_fetched": len(sub),
            "n_loud": len(loud),
            "n_spaced": len(spaced),
            "n_small": len(small),
            "n_large": len(large),
            "n_anom": len(anom),
            "large_days": len(by_day_l),
            "large_weeks": len(tw_blocks),
            "sh_tw": sh_tw,
            "sh_tw_ci": (tw_lo, tw_hi),
            "sh_dw": sh_dw,
            "sh_dw_ci": (dw_lo, dw_hi),
            "med_large": median(l_vals),
            "med_large_ci": (med_lo, med_hi),
            "iqr_large": iqr(l_vals),
            "q10": quantile_type7(l_vals, 0.10),
            "q25": quantile_type7(l_vals, 0.25),
            "q75": quantile_type7(l_vals, 0.75),
            "q90": quantile_type7(l_vals, 0.90),
            "sh_small": sh_small,
            "med_small": median(s_vals),
            "iqr_small": iqr(s_vals),
            "bins": bins,
            "tw_blocks": tw_blocks,
            "dw_blocks": dw_blocks,
            "ms_blocks": ms_blocks,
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

    # Check split boundary ISO weeks between H3_anom and H3_other
    split_h3_weeks = sorted(set(period_stats["H3_anom"]["tw_blocks"]) & set(period_stats["H3_other"]["tw_blocks"]))
    lines.append(f"B1_BOUNDARY split_weeks_h3_anom_vs_other={len(split_h3_weeks)} weeks={','.join(split_h3_weeks) if split_h3_weeks else 'none'}")

    # Formal period contrasts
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
        p_med, exc_med = perm_two_period_stat(sa["ms_blocks"], sb["ms_blocks"], median, d_med, rng_b1_perm)

        b1_contrasts[cname] = {
            "d_tw": d_tw, "tw_ci": (tw_lo, tw_hi), "p_tw": p_tw,
            "d_dw": d_dw, "dw_ci": (dw_lo, dw_hi),
            "d_med": d_med, "med_ci": (med_lo, med_hi), "p_med": p_med,
            "d_iqr": d_iqr,
        }
        lines.append(
            f"B1_CONTRAST name={cname} d_tw={fmt_f(d_tw, 6, True)} ci_tw={fmt_f(tw_lo, 6, True)},{fmt_f(tw_hi, 6, True)} p_tw={fmt_f(p_tw)} exc_tw={exc_tw} "
            f"d_dw={fmt_f(d_dw, 6, True)} ci_dw={fmt_f(dw_lo, 6, True)},{fmt_f(dw_hi, 6, True)} "
            f"d_med={fmt_f(d_med, 4, True)} ci_med={fmt_f(med_lo, 4, True)},{fmt_f(med_hi, 4, True)} p_med={fmt_f(p_med)} d_iqr={fmt_f(d_iqr, 4, True)}"
        )

    # Month-by-month profile for 2023-01 to 2026-12 (counted months in H2_2023_2024 and H3)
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

    # Within-day coexistence & fine spread inside [8.5, 9.0] ms
    for pname in ("H2", "H2_2023_2024", "H3", "H3_anom", "H3_other"):
        lg = period_large_rows[pname]
        by_day = collections.defaultdict(list)
        for t in lg:
            by_day[t["date"]].append(t["spacing_ms"])
        multi_85_90 = 0
        coexist_other = 0
        for d, xs in by_day.items():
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

    # B2: Reconstruct lengths.py best() selection for pulses-second.txt and pulses-third.txt, plus quiet controls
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
            # stable sort by loud_clicks descending, take top 3, then sort by begin_s
            ok_top = sorted(ok, key=lambda t: -t["loud_clicks"])[:3]
            ok_top.sort(key=lambda t: t["begin_s"])
            kept.extend(ok_top)
        return kept

    best_h2 = reconstruct_best([t for t in tr_2326 if t["hydrophone"] == 2])
    best_h3 = reconstruct_best([t for t in tr_2326 if t["hydrophone"] == 3])
    assert len(best_h2) == p_h2["trains"] and len({t["date"] for t in best_h2}) == p_h2["days"], "best() H2 reconstruction mismatch"
    assert len(best_h3) == p_h3["trains"] and len({t["date"] for t in best_h3}) == p_h3["days"], "best() H3 reconstruction mismatch"

    best_h2_anom = sum(1 for t in best_h2 if in_anom_band(t["spacing_ms"]))
    best_h3_anom = sum(1 for t in best_h3 if in_anom_band(t["spacing_ms"]))
    best_h3_win = sum(1 for t in best_h3 if in_h3_anom(t["date"]))
    best_h3_win_anom = sum(1 for t in best_h3 if in_h3_anom(t["date"]) and in_anom_band(t["spacing_ms"]))
    best_h3_oth = len(best_h3) - best_h3_win
    best_h3_oth_anom = best_h3_anom - best_h3_win_anom

    lines.append(
        f"B2_PULSES_RECON hyd=2 trains={len(best_h2)} days={len({t['date'] for t in best_h2})} "
        f"in_85_90={best_h2_anom} sh_85_90={fmt_f(best_h2_anom / len(best_h2))} p2_ratio={p_h2['p2_ratio']:.2f} p2_exc={p_h2['p2_exc']}"
    )
    lines.append(
        f"B2_PULSES_RECON hyd=3 trains={len(best_h3)} days={len({t['date'] for t in best_h3})} "
        f"in_85_90={best_h3_anom} sh_85_90={fmt_f(best_h3_anom / len(best_h3))} "
        f"in_h3_anom={best_h3_win} in_h3_anom_85_90={best_h3_win_anom} in_h3_other={best_h3_oth} in_h3_other_85_90={best_h3_oth_anom} "
        f"p2_ratio={p_h3['p2_ratio']:.2f} p2_exc={p_h3['p2_exc']}"
    )

    # Quiet-control detailed breakdown
    q_h3_anom_band_all = [r for r in q_h3_loud if r["spacing_ms"] is not None and in_anom_band(r["spacing_ms"])]
    q_h3_large_rows = [r for r in q_h3_loud if r["spacing_ms"] is not None and r["spacing_ms"] >= LARGE_MS]
    q_h2_spaced = [r for r in q_h2_loud if r["spacing_ms"] is not None]
    q_h3_spaced = [r for r in q_h3_loud if r["spacing_ms"] is not None]
    q_h3_wh0 = [r for r in q_h3_loud if ed_by_date[r["date"]]["whales"] == 0]
    q_h3_wh1 = [r for r in q_h3_loud if ed_by_date[r["date"]]["whales"] == 1]
    q_h3_in_anom_win = [r for r in q_h3_loud if in_h3_anom(r["date"])]
    q_h3_in_other_win = [r for r in q_h3_loud if not in_h3_anom(r["date"])]
    q_h3_anom_rate = len(q_h3_anom_band_all) / len(q_h3_loud)
    h3_loud_anom_rate = period_stats["H3"]["n_anom"] / period_stats["H3"]["n_loud"]

    lines.append(
        f"B2_QUIET hyd=2 loud_stretches={len(q_h2_loud)} days={len({r['date'] for r in q_h2_loud})} "
        f"spaced={len(q_h2_spaced)} large=0 anom_85_90=0 anom_rate={fmt_f(0.0)}"
    )
    large_dates_str = ",".join(f"{r['date']}:{r['spacing_ms']:.3f}" for r in q_h3_large_rows) if q_h3_large_rows else "none"
    lines.append(
        f"B2_QUIET hyd=3 loud_stretches={len(q_h3_loud)} days={len({r['date'] for r in q_h3_loud})} "
        f"spaced={len(q_h3_spaced)} large={len(q_h3_large_rows)} anom_85_90={len(q_h3_anom_band_all)} "
        f"anom_rate={fmt_f(q_h3_anom_rate)} h3_loud_train_anom_rate={fmt_f(h3_loud_anom_rate)} "
        f"wh0_n={len(q_h3_wh0)} wh0_large={sum(1 for r in q_h3_wh0 if r['spacing_ms'] is not None and r['spacing_ms'] >= LARGE_MS)} "
        f"wh1_n={len(q_h3_wh1)} wh1_large={sum(1 for r in q_h3_wh1 if r['spacing_ms'] is not None and r['spacing_ms'] >= LARGE_MS)} "
        f"in_h3_anom_n={len(q_h3_in_anom_win)} in_h3_other_n={len(q_h3_in_other_win)} "
        f"large_dates={large_dates_str}"
    )

    # B3: Covariates (pace, ambient noise, clock beats, loudness, diel) within H2_2023_2024, H3, H3_anom, H3_other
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

        # Pace strata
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

        # Spearman rho(pace_s, spacing_ms) among large trains
        lg_by_wk = collections.defaultdict(list)
        for t in lg_sub:
            lg_by_wk[t["iso_week"]].append((t["pace_s"], t["spacing_ms"], float(t["loud_clicks"])))
        rho_ps = spearman_rho([t["pace_s"] for t in lg_sub], [t["spacing_ms"] for t in lg_sub])
        rho_ps_lo, rho_ps_hi, _ = boot_one_sample(
            lg_by_wk, lambda rows: spearman_rho([x[0] for x in rows], [x[1] for x in rows]), rng_b3_boot
        )
        rho_ls = spearman_rho([float(t["loud_clicks"]) for t in lg_sub], [t["spacing_ms"] for t in lg_sub])
        rho_ls_lo, rho_ls_hi, _ = boot_one_sample(
            lg_by_wk, lambda rows: spearman_rho([x[2] for x in rows], [x[1] for x in rows]), rng_b3_boot
        )
        lines.append(
            f"B3_CORR scope={sname} n_large={len(lg_sub)} rho_pace_ipi={fmt_f(rho_ps, 6, True)} ci={fmt_f(rho_ps_lo, 6, True)},{fmt_f(rho_ps_hi, 6, True)} "
            f"rho_loud_ipi={fmt_f(rho_ls, 6, True)} ci_loud={fmt_f(rho_ls_lo, 6, True)},{fmt_f(rho_ls_hi, 6, True)}"
        )

        # Loudness halves (16-24 vs >=25)
        l_lo = [t for t in lg_sub if 16 <= t["loud_clicks"] <= 24]
        l_hi = [t for t in lg_sub if t["loud_clicks"] >= 25]
        lines.append(
            f"B3_LOUD scope={sname} n_16_24={len(l_lo)} sh_85_90_16_24={fmt_f(sum(1 for t in l_lo if in_anom_band(t['spacing_ms'])) / len(l_lo) if l_lo else math.nan)} "
            f"med_16_24={fmt_f(median([t['spacing_ms'] for t in l_lo]), 4)} "
            f"n_25p={len(l_hi)} sh_85_90_25p={fmt_f(sum(1 for t in l_hi if in_anom_band(t['spacing_ms'])) / len(l_hi) if l_hi else math.nan)} "
            f"med_25p={fmt_f(median([t['spacing_ms'] for t in l_hi]), 4)}"
        )

        # Daily noise & clock-beat covariates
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
            md = median(xs)
            day_noise_recs.append((d, iso_week_key(d), ns, md, sh))
            if any(in_anom_band(x) for x in xs):
                noises_with_85_90.append(ns)
            else:
                noises_other_large.append(ns)

        dn_by_wk = collections.defaultdict(list)
        for rec in day_noise_recs:
            dn_by_wk[rec[1]].append(rec)
        rho_n_ipi = spearman_rho([r[2] for r in day_noise_recs], [r[3] for r in day_noise_recs])
        rho_n_ipi_lo, rho_n_ipi_hi, _ = boot_one_sample(
            dn_by_wk, lambda rs: spearman_rho([x[2] for x in rs], [x[3] for x in rs]), rng_b3_boot
        )
        rho_n_sh = spearman_rho([r[2] for r in day_noise_recs], [r[4] for r in day_noise_recs])
        rho_n_sh_lo, rho_n_sh_hi, _ = boot_one_sample(
            dn_by_wk, lambda rs: spearman_rho([x[2] for x in rs], [x[4] for x in rs]), rng_b3_boot
        )

        # Median noise split among large-IPI days
        med_ns_lg = median([r[2] for r in day_noise_recs])
        quieter_sh = mean([r[4] for r in day_noise_recs if r[2] <= med_ns_lg]) if day_noise_recs else math.nan
        noisier_sh = mean([r[4] for r in day_noise_recs if r[2] > med_ns_lg]) if day_noise_recs else math.nan
        diff_qn = quieter_sh - noisier_sh if not (math.isnan(quieter_sh) or math.isnan(noisier_sh)) else math.nan
        diff_qn_lo, diff_qn_hi, _ = boot_one_sample(
            dn_by_wk,
            lambda rs, cut=med_ns_lg: (
                mean([x[4] for x in rs if x[2] <= cut]) - mean([x[4] for x in rs if x[2] > cut])
                if any(x[2] <= cut for x in rs) and any(x[2] > cut for x in rs)
                else math.nan
            ),
            rng_b3_boot,
        )

        # Clock-beat interference
        clk0_tr = [t for t in lg_sub if ed_by_date[t["date"]]["rows_on_a_clock"] == 0]
        clkp_tr = [t for t in lg_sub if ed_by_date[t["date"]]["rows_on_a_clock"] > 0]
        sh_clk0 = sum(1 for t in clk0_tr if in_anom_band(t["spacing_ms"])) / len(clk0_tr) if clk0_tr else math.nan
        sh_clkp = sum(1 for t in clkp_tr if in_anom_band(t["spacing_ms"])) / len(clkp_tr) if clkp_tr else math.nan
        days_clk_pos = sum(1 for r in ed_sub if r["rows_on_a_clock"] > 0)

        b3_cov_results[sname] = {
            "rho_n_sh": rho_n_sh,
            "rho_n_sh_ci": (rho_n_sh_lo, rho_n_sh_hi),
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
            f"large_clk0={len(clk0_tr)} sh_85_90_clk0={fmt_f(sh_clk0)} large_clkp={len(clkp_tr)} sh_85_90_clkp={fmt_f(sh_clkp)}"
        )

        # Diel breakdown (Day alt>=0 vs Night alt<0, PST 6h quadrants, circular R_diel)
        day_tr = [t for t in lg_sub if t["alt_deg"] >= 0.0]
        ngt_tr = [t for t in lg_sub if t["alt_deg"] < 0.0]
        sh_day = sum(1 for t in day_tr if in_anom_band(t["spacing_ms"])) / len(day_tr) if day_tr else math.nan
        sh_ngt = sum(1 for t in ngt_tr if in_anom_band(t["spacing_ms"])) / len(ngt_tr) if ngt_tr else math.nan
        diff_dn = sh_ngt - sh_day if not (math.isnan(sh_day) or math.isnan(sh_ngt)) else math.nan
        diel_by_wk = collections.defaultdict(list)
        for t in lg_sub:
            diel_by_wk[t["iso_week"]].append((t["alt_deg"] < 0.0, in_anom_band(t["spacing_ms"]), t["spacing_ms"]))
        diff_dn_lo, diff_dn_hi, _ = boot_one_sample(
            diel_by_wk,
            lambda rs: (
                (sum(1 for ng, an, _ in rs if ng and an) / sum(1 for ng, _, _ in rs if ng))
                - (sum(1 for ng, an, _ in rs if (not ng) and an) / sum(1 for ng, _, _ in rs if not ng))
                if any(ng for ng, _, _ in rs) and any(not ng for ng, _, _ in rs)
                else math.nan
            ),
            rng_b3_boot,
        )
        an_tr = [t for t in lg_sub if in_anom_band(t["spacing_ms"])]
        ot_tr = [t for t in lg_sub if not in_anom_band(t["spacing_ms"])]
        q_an = [sum(1 for t in an_tr if pst_quadrant(t["utc_h"]) == q) for q in range(4)]
        q_ot = [sum(1 for t in ot_tr if pst_quadrant(t["utc_h"]) == q) for q in range(4)]
        lines.append(
            f"B3_DIEL scope={sname} n_day={len(day_tr)} sh_85_90_day={fmt_f(sh_day)} med_day={fmt_f(median([t['spacing_ms'] for t in day_tr]), 4)} "
            f"n_night={len(ngt_tr)} sh_85_90_night={fmt_f(sh_ngt)} med_night={fmt_f(median([t['spacing_ms'] for t in ngt_tr]), 4)} "
            f"diff_night_day={fmt_f(diff_dn, 6, True)} ci={fmt_f(diff_dn_lo, 6, True)},{fmt_f(diff_dn_hi, 6, True)} "
            f"r_diel_85_90={fmt_f(diel_r([t['utc_h'] for t in an_tr]))} r_diel_other={fmt_f(diel_r([t['utc_h'] for t in ot_tr]))} "
            f"pst_q_85_90={','.join(str(x) for x in q_an)} pst_q_other={','.join(str(x) for x in q_ot)}"
        )

    # Extra H3_pre and H3_post noise rows for completeness
    for subname, dpred in (("H3_pre", in_h3_pre), ("H3_post", in_h3_post)):
        ed_sub = [r for r in counted_2326 if dpred(r["date"])]
        noises_all = [r["noise"] for r in ed_sub if r["noise"] is not None]
        lines.append(
            f"B3_NOISE_SUB scope={subname} counted_days={len(ed_sub)} med_noise={fmt_f(median(noises_all), 4)} iqr_noise={fmt_f(iqr(noises_all), 4)}"
        )

    # B4: Stability of #5612 conclusions WITHOUT H3_anom
    rng_b4_len = random.Random(SEED_B4_LEN)
    rng_b4_stay = random.Random(SEED_B4_STAY)

    # B4.1 Whale-day presence across periods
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

    # B4.2 Pace winter/summer WITH vs WITHOUT H3_anom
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

    # B4.3 Lengths sensitivity WITH vs WITHOUT H3_anom and H3_other alone
    for lname, rows_l in (
        ("all_2326", tr_2326),
        ("no_h3_anom", [t for t in tr_2326 if not in_h3_anom(t["date"])]),
        ("H3_other", [t for t in tr_2326 if t["hydrophone"] == 3 and not in_h3_anom(t["date"])]),
    ):
        lg = [t for t in rows_l if t["spacing_ms"] is not None and t["spacing_ms"] >= LARGE_MS]
        # Season within-day alike vs within-(season, hydrophone) permutation
        for s_lbl, s_flag in (("winter", True), ("summer", False)):
            sub = [t for t in lg if t["winter"] == s_flag]
            obs_al, n_d = lengths_alike([(t["date"], t["spacing_ms"]) for t in sub])
            # Stratify permutations by hydrophone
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

        # Visit-level winter minus summer IPI (matching lengths.py measured() + visit aggregation)
        # Recompute visits on rows_l dates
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

        # Measured whale per day (3+ trains within 0.3 ms)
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
                mw = math.fsum(w_ms[rng_b4_len.randrange(nw)] for _j in range(nw)) / nw
                ms_ = math.fsum(s_ms[rng_b4_len.randrange(ns)] for _j in range(ns)) / ns
                ws_draws.append(mw - ms_)
        ws_lo = quantile_type7(ws_draws, 0.025) if ws_draws else math.nan
        ws_hi = quantile_type7(ws_draws, 0.975) if ws_draws else math.nan

        # Fast vs slow large-spacing relative rate & % <= 0.8 s (visit-clustered bootstrap)
        loud_l = [t for t in rows_l if t["loud_clicks"] >= LOUD_MIN]
        vis_counts = collections.defaultdict(lambda: [0, 0, 0, 0, 0, 0])  # f, fl, m, ml, s, sl
        for t in loud_l:
            vc = vis_counts[day_to_vis[t["date"]]]
            is_lg = int(t["spacing_ms"] is not None and t["spacing_ms"] >= LARGE_MS)
            if t["pace_s"] < 0.6:
                vc[0] += 1
                vc[1] += is_lg
            elif t["pace_s"] <= 0.8:
                vc[2] += 1
                vc[3] += is_lg
            else:
                vc[4] += 1
                vc[5] += is_lg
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

    # B4.4 Stay persistence (exact stay.py MLE + cluster-bootstrap alike_015 / excess_015)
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
    stay_results = {}
    for sname, srows in stay_subsets:
        sr = stay_analyze_subset(srows, rng_b4_stay)
        stay_results[sname] = sr
        if sname == "full_5612":
            # Verify exact reproduction of published stay.txt numbers
            assert sr["valid"] and sr["n_trains"] == 1260 and sr["n_days"] == 306 and sr["n_clusters"] == 64
            assert sr["dp_6_18"] == 222 and round(100 * sr["p_6_18"]) == 52 and round(100 * sr["al_6_18"]) == 50
            assert sr["dp_48_120"] == 421 and round(100 * sr["p_48_120"]) == 38 and round(100 * sr["al_48_120"]) == 42
            assert sr["dp_far"] == 18047 and round(100 * sr["al_far"]) == 25
        if sr["valid"]:
            lines.append(
                f"B4_STAY scope={sname} trains={sr['n_trains']} days={sr['n_days']} clusters={sr['n_clusters']} "
                f"dp_6_18={sr['dp_6_18']} p_6_18={fmt_f(sr['p_6_18'], 2)} s_6_18={fmt_f(sr['s_6_18'], 2)} "
                f"al_6_18={fmt_f(sr['al_6_18'])} ex_6_18={fmt_f(sr['ex_6_18'], 6, True)} ci_ex6={fmt_f(sr['ex_6_18_ci'][0], 6, True)},{fmt_f(sr['ex_6_18_ci'][1], 6, True)} "
                f"dp_48_120={sr['dp_48_120']} p_48_120={fmt_f(sr['p_48_120'], 2)} s_48_120={fmt_f(sr['s_48_120'], 2)} "
                f"al_48_120={fmt_f(sr['al_48_120'])} ex_48_120={fmt_f(sr['ex_48_120'], 6, True)} ci_ex48={fmt_f(sr['ex_48_120_ci'][0], 6, True)},{fmt_f(sr['ex_48_120_ci'][1], 6, True)} "
                f"dp_far={sr['dp_far']} al_far={fmt_f(sr['al_far'])} ci_far={fmt_f(sr['al_far_ci'][0])},{fmt_f(sr['al_far_ci'][1])}"
            )
        else:
            lines.append(f"B4_STAY scope={sname} trains={sr['n_trains']} days={sr['n_days']} clusters={sr['n_clusters']} valid=0")

    lines.append("")

    # -----------------------------------------------------------------------
    # Module C: Quantitative Audit of the 1,898 Slow Click Trains
    # -----------------------------------------------------------------------
    lines.append("[MODULE_C_SLOW_TRAINS_AUDIT]")

    # C1: Reconciliation, missed-click screen, subsampling completeness, midnight proximity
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

    # C2: Tempo, duration, gap-count, and sub-threshold missed-click energy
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
        paces = [r["pace"] for r in grows]
        gaps = [float(r["gaps"]) for r in grows]
        durs = [r["duration_s"] for r in grows]
        halfs = [r["half"] for r in grows]
        thirds = [r["thirds"] for r in grows]
        louds = [float(r["loud_clicks"]) for r in grows] if grows and "loud_clicks" in grows[0] else []
        lines.append(
            f"C2_DIST group={gname} n={len(grows)} days={len({r['date'] for r in grows})} "
            f"pace_min={fmt_f(min(paces), 3)} pace_q10={fmt_f(quantile_type7(paces, 0.10), 3)} pace_q25={fmt_f(quantile_type7(paces, 0.25), 3)} "
            f"pace_med={fmt_f(median(paces), 3)} pace_q75={fmt_f(quantile_type7(paces, 0.75), 3)} pace_q90={fmt_f(quantile_type7(paces, 0.90), 3)} "
            f"pace_max={fmt_f(max(paces), 3)} pace_mean={fmt_f(mean(paces), 4)} "
            f"gaps_med={fmt_f(median(gaps), 1)} dur_med={fmt_f(median(durs), 2)} loud_med={fmt_f(median(louds), 1)} "
            f"half_med={fmt_f(median(halfs), 4)} half_q90={fmt_f(quantile_type7(halfs, 0.90), 4)} "
            f"thirds_med={fmt_f(median(thirds), 4)} thirds_q90={fmt_f(quantile_type7(thirds, 0.90), 4)}"
        )

    slow_bands = [
        ("1.1_1.3", lambda p: 1.1 <= p < 1.3),
        ("1.3_1.6", lambda p: 1.3 <= p < 1.6),
        ("1.6_2.0", lambda p: 1.6 <= p < 2.0),
        ("2.0_2.5", lambda p: 2.0 <= p <= 2.5),
    ]
    c2_band_meds = {}
    for bname, bpred in slow_bands:
        bs = [s for s in slow_joined if bpred(s["pace"])]
        mh = median([s["half"] for s in bs])
        mt = median([s["thirds"] for s in bs])
        c2_band_meds[bname] = (mh, mt)
        lines.append(
            f"C2_PACE_BAND band={bname} n={len(bs)} share={fmt_f(len(bs) / len(slow_joined))} "
            f"h2={sum(1 for s in bs if s['hydrophone'] == 2)} h3={sum(1 for s in bs if s['hydrophone'] == 3)} "
            f"missed={sum(1 for s in bs if s['missed_screen'])} half_med={fmt_f(mh, 4)} thirds_med={fmt_f(mt, 4)} "
            f"dur_med={fmt_f(median([s['duration_s'] for s in bs]), 2)} gaps_med={fmt_f(median([float(s['gaps']) for s in bs]), 1)}"
        )

    c2_corrs = {}
    for gname, grows in (("all_1898", slow_joined), ("clean_1888", slow_clean)):
        by_wk = collections.defaultdict(list)
        for s in grows:
            by_wk[s["iso_week"]].append((s["pace"], s["half"], s["thirds"]))
        rh = spearman_rho([s["pace"] for s in grows], [s["half"] for s in grows])
        rh_lo, rh_hi, _ = boot_one_sample(by_wk, lambda rs: spearman_rho([x[0] for x in rs], [x[1] for x in rs]), rng_c2)
        rt = spearman_rho([s["pace"] for s in grows], [s["thirds"] for s in grows])
        rt_lo, rt_hi, _ = boot_one_sample(by_wk, lambda rs: spearman_rho([x[0] for x in rs], [x[2] for x in rs]), rng_c2)
        c2_corrs[gname] = {"rh": rh, "rh_ci": (rh_lo, rh_hi), "rt": rt, "rt_ci": (rt_lo, rt_hi)}
        lines.append(
            f"C2_MISSED_CORR group={gname} rho_pace_half={fmt_f(rh, 6, True)} ci_half={fmt_f(rh_lo, 6, True)},{fmt_f(rh_hi, 6, True)} "
            f"rho_pace_thirds={fmt_f(rt, 6, True)} ci_thirds={fmt_f(rt_lo, 6, True)},{fmt_f(rt_hi, 6, True)}"
        )

    # C3: Seasonal, hydrophone, and diel rhythms (slow vs regular)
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

        # Day-equal-weighted slow share
        def day_slow_blocks(rows_sub):
            by_d = collections.defaultdict(list)
            for t in rows_sub:
                by_d[t["date"]].append(1.0 if t["idx"] in slow_idx_set else 0.0)
            bl = collections.defaultdict(lambda: [0.0, 0.0])
            for d, vals in by_d.items():
                w = iso_week_key(d)
                bl[w][0] += mean(vals)
                bl[w][1] += 1.0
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

    # All-12 calendar months and hydrophone sub-windows slow profile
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
        ("H3_pre", in_h3_pre),
        ("H3_anom", in_h3_anom),
        ("H3_post", in_h3_post),
    ):
        ed_w = [r for r in counted_2326 if dpred(r["date"])]
        tr_w = [t for t in tr_2326 if dpred(t["date"])]
        sl_w = [t for t in tr_w if t["idx"] in slow_idx_set]
        lines.append(
            f"C3_WINDOW scope={wname} counted_days={len(ed_w)} slow_days={len({t['date'] for t in sl_w})} "
            f"fetched={len(tr_w)} slow={len(sl_w)} slow_share={fmt_f(len(sl_w) / len(tr_w) if tr_w else math.nan)}"
        )

    # Diel comparison: slow vs regular overall and on mixed days
    reg_2326 = [t for t in tr_2326 if t["idx"] not in slow_idx_set]
    mixed_days_set = {t["date"] for t in slow_joined} & {t["date"] for t in reg_2326}

    c3_diel_res = {}
    for dname, s_rows, r_rows in (
        ("all_2326", slow_joined, reg_2326),
        ("mixed_days", [t for t in slow_joined if t["date"] in mixed_days_set], [t for t in reg_2326 if t["date"] in mixed_days_set]),
    ):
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
            rng_c3,
        )
        # Week-clustered permutation of slow/regular labels inside each week (or across weeks if single type)
        # Specifically: sign-flip week-level (night_share_slow - night_share_reg) is inapplicable if weeks have uneven counts,
        # so permute train type labels within each ISO week (exact conditional permutation preserving week sample sizes)
        exc_diel = 0
        wk_items = []
        for w in sorted(by_wk):
            items_w = by_wk[w]
            n_sw = sum(1 for is_s, _ in items_w if is_s)
            ngs_w = [1 if ng else 0 for _, ng in items_w]
            wk_items.append((n_sw, ngs_w))
        tot_s = len(s_rows)
        tot_r = len(r_rows)
        tot_ng = sum(sum(x[1]) for x in wk_items)
        for _ in range(P_PERM):
            s_ng = 0
            for n_sw, ngs_w in wk_items:
                if n_sw == 0:
                    continue
                if n_sw == len(ngs_w):
                    s_ng += sum(ngs_w)
                else:
                    # Sample n_sw items without replacement from ngs_w
                    perm_w = list(ngs_w)
                    rng_c3.shuffle(perm_w)
                    s_ng += sum(perm_w[:n_sw])
            r_ng = tot_ng - s_ng
            d_p = s_ng / tot_s - r_ng / tot_r
            if abs(d_p) >= abs(diff_ns) - 1e-12:
                exc_diel += 1
        p_diel = (exc_diel + 1) / (P_PERM + 1)
        qs_s = [sum(1 for t in s_rows if pst_quadrant(t["utc_h"]) == q) for q in range(4)]
        qs_r = [sum(1 for t in r_rows if pst_quadrant(t["utc_h"]) == q) for q in range(4)]
        c3_diel_res[dname] = {"diff": diff_ns, "ci": (lo_ns, hi_ns), "p": p_diel}
        lines.append(
            f"C3_DIEL scope={dname} n_slow={len(s_rows)} night_slow={fmt_f(ns_s)} r_slow={fmt_f(diel_r([t['utc_h'] for t in s_rows]))} "
            f"n_reg={len(r_rows)} night_reg={fmt_f(ns_r)} r_reg={fmt_f(diel_r([t['utc_h'] for t in r_rows]))} "
            f"diff_night={fmt_f(diff_ns, 6, True)} ci={fmt_f(lo_ns, 6, True)},{fmt_f(hi_ns, 6, True)} p_perm={fmt_f(p_diel)} "
            f"pst_q_slow={','.join(str(x) for x in qs_s)} pst_q_reg={','.join(str(x) for x in qs_r)}"
        )

    # C4: IPI vs tempo inside slow trains & same-day slow-regular IPI matching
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

    # Clean 1888 slow trains IPI summary
    sc_ld = [s for s in slow_clean if s["loud_clicks"] >= LOUD_MIN]
    sc_sp = [s for s in sc_ld if s["spacing_ms"] is not None]
    sc_lg = [s for s in sc_sp if s["spacing_ms"] >= LARGE_MS]
    sc_an = [s for s in sc_lg if in_anom_band(s["spacing_ms"])]
    lines.append(
        f"C4_IPI_CLEAN_SLOW n={len(slow_clean)} loud={len(sc_ld)} spaced={len(sc_sp)} large={len(sc_lg)} "
        f"anom_85_90={len(sc_an)} large_of_loud={fmt_f(len(sc_lg) / len(sc_ld))} med_large={fmt_f(median([s['spacing_ms'] for s in sc_lg]), 4)}"
    )

    # Week-clustered CI on large_share(slow) - large_share(fast) and slow - reg_slow
    c4_diff_res = {}
    for cname, band_b in (("slow_vs_fast", "fast"), ("slow_vs_reg_slow", "reg_slow")):
        pred_b = dict(pace_bands)[band_b]
        by_wk = collections.defaultdict(list)
        for t in tr_2326:
            if t["loud_clicks"] < LOUD_MIN:
                continue
            is_lg = 1.0 if (t["spacing_ms"] is not None and t["spacing_ms"] >= LARGE_MS) else 0.0
            if t["pace_s"] >= 1.1:
                by_wk[t["iso_week"]].append((1, is_lg))
            elif pred_b(t["pace_s"]):
                by_wk[t["iso_week"]].append((0, is_lg))
        all_s = [v for rs in by_wk.values() for k, v in rs if k == 1]
        all_b = [v for rs in by_wk.values() for k, v in rs if k == 0]
        obs_d = mean(all_s) - mean(all_b)
        lo_d, hi_d, _ = boot_one_sample(
            by_wk,
            lambda rs: (
                mean([v for k, v in rs if k == 1]) - mean([v for k, v in rs if k == 0])
                if any(k == 1 for k, _ in rs) and any(k == 0 for k, _ in rs)
                else math.nan
            ),
            rng_c4,
        )
        c4_diff_res[cname] = {"diff": obs_d, "ci": (lo_d, hi_d)}
        lines.append(
            f"C4_LARGE_CONTRAST name={cname} slow_rate={fmt_f(mean(all_s))} other_rate={fmt_f(mean(all_b))} "
            f"diff={fmt_f(obs_d, 6, True)} ci={fmt_f(lo_d, 6, True)},{fmt_f(hi_d, 6, True)}"
        )

    # Within large-IPI slow trains: rho(pace_s, spacing_ms) and 3 pace bands
    for gname, srows in (
        ("all_2326", slow_joined),
        ("clean_1888", slow_clean),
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
        # Week-clustered permutation: shuffle week order of spacing blocks while keeping within-week observations contiguous.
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
        lines.append(
            f"C4_SLOW_TEMPO_IPI scope={gname} n_large={len(slg)} rho={fmt_f(rho_v, 6, True)} ci={fmt_f(lo_v, 6, True)},{fmt_f(hi_v, 6, True)} "
            f"p_perm={fmt_f(p_r)} n_11_13={len(b1)} med_11_13={fmt_f(median(b1), 4)} "
            f"n_13_16={len(b2)} med_13_16={fmt_f(median(b2), 4)} n_16_25={len(b3)} med_16_25={fmt_f(median(b3), 4)}"
        )

    # Same-day slow-vs-regular large-IPI agreement (< 0.15 ms) vs hydrophone-and-season day-shuffle null
    def eval_sameday_sr_match(s_by_day: dict[str, list[float]], r_by_day: dict[str, list[float]], rng: random.Random) -> dict:
        common = sorted(set(s_by_day) & set(r_by_day))
        if not common:
            return {"days": 0, "obs": math.nan, "null_mean": math.nan, "excess": math.nan, "p_upper": math.nan}

        def match_rate(day_pairs: list[tuple[list[float], list[float]]]) -> float:
            rates = []
            for sv, rv in day_pairs:
                tot = len(sv) * len(rv)
                hits = sum(1 for a in sv for b in rv if abs(a - b) < ALIKE_MS)
                rates.append(hits / tot)
            return mean(rates)

        obs = match_rate([(s_by_day[d], r_by_day[d]) for d in common])
        # Group common days by (hydrophone, winter)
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
            "days": len(common),
            "obs": obs,
            "null_mean": mean(null_vals),
            "excess": obs - mean(null_vals),
            "p_upper": (exc + 1) / (P_PERM + 1),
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
    sr_match_noanom = eval_sameday_sr_match(
        {d: v for d, v in s_lg_day.items() if not in_h3_anom(d)},
        {d: v for d, v in r_lg_day.items() if not in_h3_anom(d)},
        rng_c4,
    )
    sr_match_h2 = eval_sameday_sr_match(
        {d: v for d, v in s_lg_day.items() if hydrophone_of(d) == 2},
        {d: v for d, v in r_lg_day.items() if hydrophone_of(d) == 2},
        rng_c4,
    )
    sr_match_h3 = eval_sameday_sr_match(
        {d: v for d, v in s_lg_day.items() if hydrophone_of(d) == 3},
        {d: v for d, v in r_lg_day.items() if hydrophone_of(d) == 3},
        rng_c4,
    )
    for mname, mr in (("all_2326", sr_match_all), ("no_h3_anom", sr_match_noanom), ("H2_2023_2024", sr_match_h2), ("H3", sr_match_h3)):
        lines.append(
            f"C4_SAMEDAY_SR_IPI scope={mname} days={mr['days']} obs={fmt_f(mr['obs'])} "
            f"null_mean={fmt_f(mr['null_mean'])} excess={fmt_f(mr['excess'], 6, True)} p_upper={fmt_f(mr['p_upper'])}"
        )

    # C5: Temporal adjacency of slow trains to regular hunting trains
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

    # Day-level slow-only vs mixed days
    slow_days_set = {s["date"] for s in slow_joined}
    slow_only_days = slow_days_set - {r["date"] for r in reg_2326}
    slow_on_slow_only = sum(1 for s in slow_joined if s["date"] in slow_only_days)
    lines.append(
        f"C5_DAY_TYPES slow_days={len(slow_days_set)} mixed_days={len(mixed_days_set)} slow_only_days={len(slow_only_days)} "
        f"slow_trains_on_mixed={len(slow_joined) - slow_on_slow_only} slow_trains_on_slow_only={slow_on_slow_only} "
        f"share_on_mixed={fmt_f((len(slow_joined) - slow_on_slow_only) / len(slow_joined))}"
    )

    def run_adjacency_block(
        label: str,
        s_rows: list[dict],
        reg_by_dn: dict[int, list[tuple[float, float, dict]]],
        allowed_days: set[int],
        horizon: float,
        allow_cross: bool = True,
        run_nulls: bool = True,
    ) -> dict:
        recs = []
        tot_overlaps = 0
        cross_only_cnt = 0
        for s in s_rows:
            dn = day_num_2023(s["date"])
            ts = dn * 86400.0 + s["begin_s"]
            te = dn * 86400.0 + s["end_s"]
            dp, dnxt, prec, nrec, pcross, ncross, ov = eval_adjacency_single(
                ts, te, dn, reg_by_dn, allowed_days, hyd_by_dn, allow_cross_midnight=allow_cross
            )
            tot_overlaps += ov
            hp = dp <= horizon
            hn = dnxt <= horizon
            any_a = hp or hn
            # Check if adjacency depends ONLY on cross-midnight link
            dp_nc, dnxt_nc, _, _, _, _, _ = eval_adjacency_single(
                ts, te, dn, reg_by_dn, allowed_days, hyd_by_dn, allow_cross_midnight=False
            )
            any_nc = (dp_nc <= horizon) or (dnxt_nc <= horizon)
            if any_a and not any_nc:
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

        # Day-equal-weighted asym
        by_d = collections.defaultdict(list)
        for r in recs:
            by_d[r["s"]["date"]].append(int(r["hn"]) - int(r["hp"]))
        asym_dw = mean([mean(v) for v in by_d.values()])

        # Nearest side among non-isolated with strict inequality
        strict_next = sum(1 for r in recs if r["any"] and r["dnxt"] < r["dp"])
        strict_prev = sum(1 for r in recs if r["any"] and r["dp"] < r["dnxt"])
        nearest_next_sh = strict_next / (strict_next + strict_prev) if (strict_next + strict_prev) > 0 else math.nan

        # Week-clustered bootstrap on any_rate and asym_tw / asym_dw + week sign-flip test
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
        for d, vals in by_d.items():
            w = iso_week_key(d)
            wk_day_asym[w][0] += mean(vals)
            wk_day_asym[w][1] += 1.0

        any_lo, any_hi, _ = boot_one_sample_weighted_sums({k: (v[0], v[1]) for k, v in wk_any.items()}, rng_c5)
        as_lo, as_hi, _ = boot_one_sample_weighted_sums({k: (v[0], v[1]) for k, v in wk_asym.items()}, rng_c5)
        as_dw_lo, as_dw_hi, _ = boot_one_sample_weighted_sums({k: (v[0], v[1]) for k, v in wk_day_asym.items()}, rng_c5)

        # Week-level Rademacher sign-flip test on asym
        w_vals = [wk_asym_sum[w] for w in sorted(wk_asym_sum)]
        s_obs = math.fsum(w_vals)
        exc_sf = 0
        for _ in range(P_PERM):
            s_p = math.fsum(v if rng_c5.randrange(2) else -v for v in w_vals)
            if abs(s_p) >= abs(s_obs) - 1e-12:
                exc_sf += 1
        p_sf = (exc_sf + 1) / (P_PERM + 1)

        wd_vals = [wk_day_asym[w][0] for w in sorted(wk_day_asym)]
        sd_obs = math.fsum(wd_vals)
        exc_sfd = 0
        for _ in range(P_PERM):
            s_p = math.fsum(v if rng_c5.randrange(2) else -v for v in wd_vals)
            if abs(s_p) >= abs(sd_obs) - 1e-12:
                exc_sfd += 1
        p_sf_dw = (exc_sfd + 1) / (P_PERM + 1)

        lines.append(
            f"C5_ADJ label={label} W={int(horizon)} n={n_s} overlaps={tot_overlaps} cross_only={cross_only_cnt} "
            f"br={n_br} fo={n_fo} po={n_po} iso={n_is} "
            f"any={fmt_f(any_rate)} ci_any={fmt_f(any_lo)},{fmt_f(any_hi)} "
            f"has_next={fmt_f(hn_rate)} has_prev={fmt_f(hp_rate)} nearest_next_sh={fmt_f(nearest_next_sh)} "
            f"asym_tw={fmt_f(asym_tw, 6, True)} ci_asym={fmt_f(as_lo, 6, True)},{fmt_f(as_hi, 6, True)} p_sf={fmt_f(p_sf)} "
            f"asym_dw={fmt_f(asym_dw, 6, True)} ci_asym_dw={fmt_f(as_dw_lo, 6, True)},{fmt_f(as_dw_hi, 6, True)} p_sf_dw={fmt_f(p_sf_dw)}"
        )

        out = {
            "recs": recs, "any_rate": any_rate, "asym_tw": asym_tw, "asym_ci": (as_lo, as_hi), "p_sf": p_sf,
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
        ex_lo, ex_hi, _ = boot_one_sample_weighted_sums({k: (v[0], v[1]) for k, v in wk_ex.items()}, rng_c5)

        # Null 1b: Stratified ISO-week permutation (within hydrophone, majority season)
        # Map each ISO week of allowed_days -> weekday (0..6) -> day_num
        wk_to_days = collections.defaultdict(dict)
        wk_hyd = {}
        wk_win_votes = collections.defaultdict(list)
        for dn in sorted(allowed_days):
            d_str = date_by_dn[dn]
            wk = iso_week_key(d_str)
            wd = parse_date(d_str).weekday()
            wk_to_days[wk][wd] = dn
            wk_hyd[wk] = hyd_by_dn[dn]
            wk_win_votes[wk].append(1 if is_winter(d_str) else 0)
        strata_wks = collections.defaultdict(list)
        for wk in sorted(wk_to_days):
            maj_w = sum(wk_win_votes[wk]) > len(wk_win_votes[wk]) / 2.0
            strata_wks[(wk_hyd[wk], maj_w)].append(wk)

        # Precompute per-slow-train (wk, wd, begin_s, end_s, obs_any)
        s_w_meta = []
        for r in recs:
            d_str = r["s"]["date"]
            s_w_meta.append((iso_week_key(d_str), parse_date(d_str).weekday(), r["s"]["begin_s"], r["s"]["end_s"], 1.0 if r["any"] else 0.0))

        exc_wp = 0
        wp_means = []
        for _ in range(P_WEEK_PERM):
            wk_map = {}
            for wks in strata_wks.values():
                shuf = list(wks)
                rng_c5.shuffle(shuf)
                for w_src, w_dst in zip(wks, shuf):
                    wk_map[w_src] = w_dst
            p_hits = 0.0
            o_hits = 0.0
            m_cnt = 0
            for wk, wd, sb, se, oa in s_w_meta:
                dst_wk = wk_map.get(wk)
                if dst_wk is None:
                    continue
                dt = wk_to_days[dst_wk].get(wd)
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
        p_wp = (exc_wp + 1) / (P_WEEK_PERM + 1)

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
            for _ in range(P_CIRC):
                sh_map = {dn: rng_c5.random() * 86400.0 for dn in md_days}
                cv = eval_circ(sh_map)
                circ_vals.append(cv)
                if cv >= obs_circ - 1e-12:
                    exc_circ += 1
        p_circ = (exc_circ + 1) / (P_CIRC + 1) if n_md_s > 0 else math.nan
        circ_mean = mean(circ_vals)
        ex_circ = obs_circ - circ_mean if not math.isnan(obs_circ) else math.nan

        lines.append(
            f"C5_NULLS label={label} W={int(horizon)} matched_n={len(obs_m_list)} obs_matched={fmt_f(obs_matched)} "
            f"shift_mean={fmt_f(null_shift)} ex_shift={fmt_f(ex_shift, 6, True)} ci_shift={fmt_f(ex_lo, 6, True)},{fmt_f(ex_hi, 6, True)} "
            f"wk_perm_mean={fmt_f(mean(wp_means))} p_wk_perm={fmt_f(p_wp)} "
            f"mixed_n={n_md_s} obs_circ={fmt_f(obs_circ)} circ_mean={fmt_f(circ_mean)} ex_circ={fmt_f(ex_circ, 6, True)} p_circ={fmt_f(p_circ)}"
        )
        out.update({
            "ex_shift": ex_shift, "shift_ci": (ex_lo, ex_hi), "p_wk_perm": p_wp,
            "obs_circ": obs_circ, "circ_mean": circ_mean, "ex_circ": ex_circ, "p_circ": p_circ,
        })
        return out

    # Primary horizons on all 1,898 slow trains
    c5_1800 = run_adjacency_block("all_1898", slow_joined, reg_by_dn_all, counted_day_set, 1800.0, allow_cross=True, run_nulls=True)
    run_adjacency_block("all_1898", slow_joined, reg_by_dn_all, counted_day_set, 600.0, allow_cross=True, run_nulls=True)
    run_adjacency_block("all_1898", slow_joined, reg_by_dn_all, counted_day_set, 3600.0, allow_cross=True, run_nulls=True)

    # Mandatory sensitivity strata at W = 1800 s
    slow_le24 = [s for s in slow_joined if s["day_trains_total"] <= 24]
    # Log how many le24 slow trains sit within 1800 s of a capped adjacent day
    le24_near_capped_adj = 0
    for s in slow_le24:
        dn = day_num_2023(s["date"])
        if s["begin_s"] <= 1800.0 and (dn - 1) in counted_day_set and (dn - 1) not in complete_day_set:
            le24_near_capped_adj += 1
        elif 86400.0 - s["end_s"] <= 1800.0 and (dn + 1) in counted_day_set and (dn + 1) not in complete_day_set:
            le24_near_capped_adj += 1
    lines.append(f"C5_COMPLETE_BOUNDARY le24_slow={len(slow_le24)} near_capped_neighbor_day={le24_near_capped_adj}")

    c5_le24 = run_adjacency_block("complete_le24", slow_le24, reg_by_dn_all, complete_day_set, 1800.0, allow_cross=True, run_nulls=True)
    run_adjacency_block("clean_1888", slow_clean, reg_by_dn_all, counted_day_set, 1800.0, allow_cross=True, run_nulls=True)
    run_adjacency_block("reg_lt08", slow_joined, reg_by_dn_fastmed, counted_day_set, 1800.0, allow_cross=True, run_nulls=True)
    run_adjacency_block("no_cross_midnight", slow_joined, reg_by_dn_all, counted_day_set, 1800.0, allow_cross=False, run_nulls=False)
    run_adjacency_block("H2_2023_2024", [s for s in slow_joined if s["hydrophone"] == 2], reg_by_dn_all, counted_day_set, 1800.0, allow_cross=True, run_nulls=True)
    run_adjacency_block("H3", [s for s in slow_joined if s["hydrophone"] == 3], reg_by_dn_all, counted_day_set, 1800.0, allow_cross=True, run_nulls=True)
    run_adjacency_block("summer", [s for s in slow_joined if not s["winter"]], reg_by_dn_all, counted_day_set, 1800.0, allow_cross=True, run_nulls=True)
    run_adjacency_block("winter", [s for s in slow_joined if s["winter"]], reg_by_dn_all, counted_day_set, 1800.0, allow_cross=True, run_nulls=True)

    # C6: Adjacent pace transitions & same-whale IPI continuity
    rng_c6 = random.Random(SEED_C6_BOOT)
    prev_paces = [r["prec"]["pace_s"] for r in c5_1800["recs"] if r["hp"] and r["prec"] is not None]
    next_paces = [r["nrec"]["pace_s"] for r in c5_1800["recs"] if r["hn"] and r["nrec"] is not None]

    # Adjacent (<= 1800 s) vs non-adjacent same-day (> 1800 s) large-IPI (slow, regular) pairs
    adj_pairs = []  # (iso_week, date, slow_ms, reg_ms)
    nonadj_pairs = []
    for r in c5_1800["recs"]:
        s = r["s"]
        if s["spacing_ms"] is None or s["spacing_ms"] < LARGE_MS:
            continue
        dn = r["dn"]
        ts, te = r["ts"], r["te"]
        # Same-day regular trains with large spacing
        for r_start, r_end, rec in reg_by_dn_all.get(dn, ()):
            if rec["spacing_ms"] is None or rec["spacing_ms"] < LARGE_MS:
                continue
            gap = (ts - r_end) if r_end <= ts else ((r_start - te) if r_start >= te else 0.0)
            if gap <= 1800.0:
                adj_pairs.append((s["iso_week"], s["date"], s["spacing_ms"], rec["spacing_ms"]))
            else:
                nonadj_pairs.append((s["iso_week"], s["date"], s["spacing_ms"], rec["spacing_ms"]))

    def pair_alike_week_boot(plist: list[tuple[str, str, float, float]]) -> tuple[float, float, float, int]:
        if not plist:
            return math.nan, math.nan, math.nan, 0
        obs = sum(1 for _, _, a, b in plist if abs(a - b) < ALIKE_MS) / len(plist)
        bl = collections.defaultdict(lambda: [0.0, 0.0])
        for w, _, a, b in plist:
            bl[w][0] += 1.0 if abs(a - b) < ALIKE_MS else 0.0
            bl[w][1] += 1.0
        lo, hi, _ = boot_one_sample_weighted_sums({k: (v[0], v[1]) for k, v in bl.items()}, rng_c6)
        return obs, lo, hi, len({d for _, d, _, _ in plist})

    adj_al, adj_lo, adj_hi, adj_days = pair_alike_week_boot(adj_pairs)
    non_al, non_lo, non_hi, non_days = pair_alike_week_boot(nonadj_pairs)
    diff_an = adj_al - non_al if not (math.isnan(adj_al) or math.isnan(non_al)) else math.nan

    # Week-clustered bootstrap CI on (adj_al - non_al) and permutation comparing adjacent vs shuffled regular IPIs
    wk_both = collections.defaultdict(list)
    for w, _, a, b in adj_pairs:
        wk_both[w].append((1, 1.0 if abs(a - b) < ALIKE_MS else 0.0))
    for w, _, a, b in nonadj_pairs:
        wk_both[w].append((0, 1.0 if abs(a - b) < ALIKE_MS else 0.0))
    dan_lo, dan_hi, _ = boot_one_sample(
        wk_both,
        lambda rs: (
            mean([v for k, v in rs if k == 1]) - mean([v for k, v in rs if k == 0])
            if any(k == 1 for k, _ in rs) and any(k == 0 for k, _ in rs)
            else math.nan
        ),
        rng_c6,
    )
    # Hydrophone-season shuffle null for adjacent pairs
    adj_strata = collections.defaultdict(list)
    for _, d, a, b in adj_pairs:
        adj_strata[(hydrophone_of(d), is_winter(d))].append((a, b))
    exc_c6 = 0
    null_c6 = []
    if adj_pairs:
        for _ in range(P_PERM):
            hits = 0
            tot = 0
            for ps in adj_strata.values():
                bs = [b for _, b in ps]
                rng_c6.shuffle(bs)
                for (a, _), b2 in zip(ps, bs):
                    if abs(a - b2) < ALIKE_MS:
                        hits += 1
                    tot += 1
            nv = hits / tot
            null_c6.append(nv)
            if nv >= adj_al - 1e-12:
                exc_c6 += 1
    p_c6 = (exc_c6 + 1) / (P_PERM + 1) if adj_pairs else math.nan

    lines.append(
        f"C6_TRANSITION prev_n={len(prev_paces)} prev_med_pace={fmt_f(median(prev_paces), 4)} "
        f"next_n={len(next_paces)} next_med_pace={fmt_f(median(next_paces), 4)} "
        f"adj_lg_pairs={len(adj_pairs)} adj_days={adj_days} adj_alike={fmt_f(adj_al)} ci_adj={fmt_f(adj_lo)},{fmt_f(adj_hi)} "
        f"nonadj_lg_pairs={len(nonadj_pairs)} nonadj_days={non_days} nonadj_alike={fmt_f(non_al)} ci_nonadj={fmt_f(non_lo)},{fmt_f(non_hi)} "
        f"diff_adj_nonadj={fmt_f(diff_an, 6, True)} ci_diff={fmt_f(dan_lo, 6, True)},{fmt_f(dan_hi, 6, True)} "
        f"adj_null_mean={fmt_f(mean(null_c6))} p_adj_upper={fmt_f(p_c6)}"
    )
    lines.append("")

    # -----------------------------------------------------------------------
    # Verdicts strictly per Section 5 of frozen plan.md
    # -----------------------------------------------------------------------
    lines.append("[VERDICTS]")

    # Track 1: Module B
    c_anom_oth = b1_contrasts["H3_anom_vs_H3_other"]
    c_oth_h2 = b1_contrasts["H3_other_vs_H2"]
    c_oth_h2_23 = b1_contrasts["H3_other_vs_H2_2023_2024"]
    c_pre_h2_23 = b1_contrasts["H3_pre_vs_H2_2023_2024"]
    c_post_h2_23 = b1_contrasts["H3_post_vs_H2_2023_2024"]

    d1_loc = (
        c_anom_oth["d_tw"] >= 0.15
        and c_anom_oth["d_dw"] > 0.0
        and c_anom_oth["tw_ci"][0] > 0.0
        and c_anom_oth["p_tw"] < 0.05
    )
    d1_pers = (
        (not d1_loc)
        and period_stats["H3_other"]["sh_tw"] >= 0.40
        and c_oth_h2["d_tw"] >= 0.15
        and c_oth_h2["tw_ci"][0] > 0.0
    )
    d1 = "LOCALIZED" if d1_loc else ("PERSISTENT_H3" if d1_pers else "NEITHER")

    d2_pass = (q_h3_anom_rate <= 0.05) and (p_h3["p2_exc"] <= 5)
    d2 = "PASS" if d2_pass else "FAIL"

    d3_no_shift = (
        (abs(c_oth_h2_23["d_med"]) < 0.30 or (c_oth_h2_23["med_ci"][0] <= 0.0 <= c_oth_h2_23["med_ci"][1]))
        and period_stats["H3_anom"]["sh_tw"] < 0.90
    )
    d3_global = (
        c_oth_h2_23["d_med"] >= 0.30
        and c_oth_h2_23["med_ci"][0] > 0.0
        and c_pre_h2_23["d_med"] >= 0.30
        and c_post_h2_23["d_med"] >= 0.30
    )
    d3 = "NO_GLOBAL_SHIFT" if d3_no_shift else ("GLOBAL_SHIFT" if d3_global else "PARTIAL_OR_UNRESOLVED")

    h3_cov = b3_cov_results["H3"]
    h3a_cov = b3_cov_results["H3_anom"]
    noise_clean = (
        math.isnan(h3_cov["rho_n_sh"])
        or abs(h3_cov["rho_n_sh"]) < 0.30
        or (h3_cov["rho_n_sh_ci"][0] <= 0.0 <= h3_cov["rho_n_sh_ci"][1])
    )
    clk_clean = (
        (not math.isnan(h3a_cov["sh_clk0"]))
        and abs(h3a_cov["sh_clk0"] - h3a_cov["sh_all"]) <= 0.05
    )
    d4 = "CLEAN" if (noise_clean and clk_clean) else "CONFOUNDED"

    if d1 == "LOCALIZED" and d2 == "PASS" and d3 == "NO_GLOBAL_SHIFT" and d4 == "CLEAN":
        verdict_b = "BIOLOGICAL_CONCENTRATION_CONSISTENT"
    elif d1 == "PERSISTENT_H3" or d2 == "FAIL" or d3 == "GLOBAL_SHIFT":
        verdict_b = "HARDWARE_OR_PERSISTENT_SHIFT_CONSISTENT"
    else:
        verdict_b = "MIXED_OR_INCONCLUSIVE"

    lines.append(f"V_TRACK1_GATES D1={d1} D2={d2} D3={d3} D4={d4}")
    lines.append(f"V_TRACK1_VERDICT={verdict_b}")

    # Track 2: Module C
    c2_all_c = c2_corrs["all_1898"]
    bands_clean = all(mh <= 0.05 and mt <= 0.05 for mh, mt in c2_band_meds.values())
    corr_contam = (
        (c2_all_c["rh"] > 0.25 and c2_all_c["rh_ci"][0] > 0.0)
        or (c2_all_c["rt"] > 0.25 and c2_all_c["rt_ci"][0] > 0.0)
    )
    cv1 = "GENUINE_SLOW_TRAINS" if ((n_missed / len(slow_joined)) < 0.02 and bands_clean and not corr_contam) else "PARTIALLY_CONTAMINATED"

    cs_all = c3_season_res["all_2326"]
    cs_h2 = c3_season_res["H2_2023_2024"]
    cs_h3 = c3_season_res["H3"]
    if cs_all["diff_tw"] > 0.0 and cs_all["tw_ci"][0] > 0.0 and cs_all["p_tw"] < 0.05 and cs_h2["diff_tw"] > 0.0 and cs_h3["diff_tw"] > 0.0:
        cv2a = "SUMMER_ENRICHED"
    elif cs_all["diff_tw"] < 0.0 and cs_all["tw_ci"][1] < 0.0 and cs_all["p_tw"] < 0.05 and cs_h2["diff_tw"] < 0.0 and cs_h3["diff_tw"] < 0.0:
        cv2a = "WINTER_ENRICHED"
    else:
        cv2a = "NO_CLEAR_SEASONALITY"

    cd_all = c3_diel_res["all_2326"]
    if abs(cd_all["diff"]) >= 0.05 and (cd_all["ci"][0] > 0.0 or cd_all["ci"][1] < 0.0) and cd_all["p"] < 0.05:
        cv2b = "DIEL_DIFFERS"
    else:
        cv2b = "NO_CLEAR_DIEL_DIFFERENCE"

    sf_d = c4_diff_res["slow_vs_fast"]
    if sf_d["diff"] > 0.0 and sf_d["ci"][0] > 0.0 and sr_match_all["excess"] >= 0.10 and sr_match_all["p_upper"] < 0.05:
        cv3 = "LARGE_MALE_ASSOCIATED"
    else:
        cv3 = "DISTINCT_OR_UNRESOLVED"

    if (
        c5_1800["shift_ci"][0] > 0.0
        and c5_1800["p_wk_perm"] < 0.05
        and c5_1800["p_circ"] < 0.05
        and c5_le24["ex_shift"] > 0.0
        and c5_le24["ex_circ"] > 0.0
    ):
        cv4a = "CO_OCCURS_WITH_HUNTING"
    elif c5_1800["shift_ci"][0] > 0.0 and c5_1800["p_wk_perm"] < 0.05:
        cv4a = "VISIT_LEVEL_ONLY"
    else:
        cv4a = "ISOLATED_OR_NULL"

    if c5_1800["asym_tw"] > 0.0 and c5_1800["asym_ci"][0] > 0.0 and c5_1800["p_sf"] < 0.05 and c5_le24["asym_tw"] > 0.0:
        cv4b = "PRECEDES_REGULAR"
    elif c5_1800["asym_tw"] < 0.0 and c5_1800["asym_ci"][1] < 0.0 and c5_1800["p_sf"] < 0.05 and c5_le24["asym_tw"] < 0.0:
        cv4b = "FOLLOWS_REGULAR"
    else:
        cv4b = "SYMMETRIC_NO_DIRECTIONAL_ORDER"

    lines.append(f"V_TRACK2_VERDICTS C_V1={cv1} C_V2a={cv2a} C_V2b={cv2b} C_V3={cv3} C_V4a={cv4a} C_V4b={cv4b}")

    meta = {
        "verdict_b": verdict_b,
        "d_gates": (d1, d2, d3, d4),
        "verdicts_c": (cv1, cv2a, cv2b, cv3, cv4a, cv4b),
    }
    return lines, meta


# ---------------------------------------------------------------------------
# Genuine synthetic self-tests
# ---------------------------------------------------------------------------

def run_self_test() -> int:
    # 1. SHA-256 gate: match passes, 1-byte tamper fails closed
    with tempfile.TemporaryDirectory() as td:
        tp = pathlib.Path(td)
        f = tp / "probe.txt"
        f.write_bytes(b"monterey-audit-probe")
        good_h = sha256_file(f)
        assert verify_hashes(tp, {"probe.txt": good_h}) == 1
        f.write_bytes(b"monterey-audit-probX")
        failed = False
        try:
            verify_hashes(tp, {"probe.txt": good_h})
        except SystemExit:
            failed = True
        assert failed, "SHA-256 gate did not fail closed on tampered input"

    # 2. Quantile R-type-7 & Spearman with ties
    assert abs(quantile_type7([10.0, 20.0, 30.0, 40.0], 0.25) - 17.5) < 1e-12
    assert abs(quantile_type7([10.0, 20.0, 30.0, 40.0], 0.75) - 32.5) < 1e-12
    assert abs(spearman_rho([1.0, 2.0, 2.0, 4.0], [10.0, 20.0, 20.0, 40.0]) - 1.0) < 1e-12
    assert abs(spearman_rho([1.0, 2.0, 3.0, 4.0], [4.0, 3.0, 2.0, 1.0]) + 1.0) < 1e-12

    # 3. Solar elevation at MBARI MARS (mars-sun-height sensitivity check)
    alt_noon = solar_elevation_deg("2025-06-21", 20.0 * 3600.0)  # 12:00 PST = 20:00 UTC
    alt_midn = solar_elevation_deg("2025-12-21", 8.0 * 3600.0)   # 00:00 PST = 08:00 UTC
    assert alt_noon > 70.0 and alt_midn < -60.0
    alt_buggy = solar_elevation_deg("2025-06-21", 15.0 * 3600.0, MARS_LAT_DEG, -121.1868)
    alt_true = solar_elevation_deg("2025-06-21", 15.0 * 3600.0, MARS_LAT_DEG, MARS_LON_DEG)
    assert abs(alt_buggy - alt_true) > 0.5, "mars-sun-height longitude shift not detected"

    # 4. Exact stay.py MLE parity (ternary vs brute-force) + synthetic recovery
    rng = random.Random(42)
    syn_trains = []
    base_d = datetime.date(2023, 1, 1)
    for w_idx in range(18):
        # One male every 20 days, heard twice 10 hours apart with 0.05 ms jitter; different males 3 days later
        d0 = base_d + datetime.timedelta(days=20 * w_idx)
        m0 = 7.2 + (w_idx % 9) * 0.25
        m1 = 7.2 + ((w_idx + 4) % 9) * 0.25
        for hr, m in ((2.0, m0), (12.0, m0 + rng.gauss(0, 0.04)), (74.0, m1), (84.0, m1 + rng.gauss(0, 0.04))):
            dd = d0 + datetime.timedelta(days=int(hr // 24))
            sec = (hr % 24.0) * 3600.0
            syn_trains.append({"date": dd.isoformat(), "begin_s": sec, "spacing_ms": max(7.0, m), "hydrophone": 2})
    res_tern = stay_analyze_subset(syn_trains, random.Random(7), b_draws=100, brute_force_p=False)
    res_brute = stay_analyze_subset(syn_trains, random.Random(7), b_draws=100, brute_force_p=True)
    assert res_tern["p_6_18"] == res_brute["p_6_18"] and res_tern["s_6_18"] == res_brute["s_6_18"]
    assert res_tern["p_48_120"] == res_brute["p_48_120"] and res_tern["s_48_120"] == res_brute["s_48_120"]
    assert res_tern["p_6_18"] >= 0.85 and res_tern["p_48_120"] <= 0.15, f"stay recovery failed: {res_tern}"

    # 5. Module B contrast detector: localized vs persistent synthetic check
    def make_blocks(n_wks: int, p_anom: float, seed: int) -> dict[str, tuple[float, float]]:
        rr = random.Random(seed)
        out = {}
        for i in range(n_wks):
            hits = sum(1 for _ in range(10) if rr.random() < p_anom)
            out[f"W{i:03d}"] = (float(hits), 10.0)
        return out

    b_high = make_blocks(24, 0.70, 101)
    b_low = make_blocks(24, 0.25, 102)
    b_high2 = make_blocks(24, 0.68, 103)
    d_loc = (sum(x for x, _ in b_high.values()) / 240.0) - (sum(x for x, _ in b_low.values()) / 240.0)
    ci_loc = boot_two_period_ratio_diff(b_high, b_low, random.Random(104), b_draws=400)
    p_loc, _ = perm_two_period_ratio(b_high, b_low, d_loc, random.Random(105), p_draws=400)
    assert d_loc > 0.30 and ci_loc[0] > 0.15 and p_loc < 0.01

    d_pers = (sum(x for x, _ in b_high.values()) / 240.0) - (sum(x for x, _ in b_high2.values()) / 240.0)
    ci_pers = boot_two_period_ratio_diff(b_high, b_high2, random.Random(106), b_draws=400)
    assert abs(d_pers) < 0.15 and ci_pers[0] < 0.0 < ci_pers[1]

    # 6. Module C adjacency + cross-midnight + directional asymmetry vs symmetric null
    hyd_syn = {d: 2 for d in range(10)}
    reg_syn = {1: [(86400.0 + 300.0, 86400.0 + 340.0, {"pace_s": 0.7})]}
    # Contiguous day 0 -> 1 cross-midnight link: slow ends at 86100 s (23:55), regular starts at 86700 s -> gap = 600 s
    _, dnxt_ok, _, _, _, ncross_ok, _ = eval_adjacency_single(86040.0, 86100.0, 0, reg_syn, {0, 1}, hyd_syn, allow_cross_midnight=True)
    assert abs(dnxt_ok - 600.0) < 1e-9 and ncross_ok is True
    # Missing day 1 in allowed_days -> gap must be +inf
    _, dnxt_gap, _, _, _, _, _ = eval_adjacency_single(86040.0, 86100.0, 0, reg_syn, {0}, hyd_syn, allow_cross_midnight=True)
    assert math.isinf(dnxt_gap)

    # Circular gap wrap-around test: slow [86200, 86250], reg [100, 150], shift=0 -> circular gap = 250 s
    assert abs(circular_day_gap(86200.0, 86250.0, 100.0, 150.0, 0.0) - 250.0) < 1e-9
    # Sign-flip test: 20 weeks all positive (+1) vs 20 alternating (+1/-1)
    rng_sf = random.Random(202)
    pos_wks = [5.0] * 20
    s_pos = math.fsum(pos_wks)
    p_pos = (sum(1 for _ in range(500) if abs(math.fsum(v if rng_sf.randrange(2) else -v for v in pos_wks)) >= abs(s_pos) - 1e-12) + 1) / 501
    assert p_pos < 0.01
    sym_wks = [5.0 if i % 2 == 0 else -5.0 for i in range(20)]
    s_sym = math.fsum(sym_wks)
    p_sym = (sum(1 for _ in range(500) if abs(math.fsum(v if rng_sf.randrange(2) else -v for v in sym_wks)) >= abs(s_sym) - 1e-12) + 1) / 501
    assert p_sym > 0.90

    print("SELF-TEST PASS: all 6 synthetic validation suites passed.")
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
