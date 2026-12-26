#!/usr/bin/env python3
"""Score cross-ocean scale-invariant rhythm evenness (Delta_E) scaling with click count.

Stdlib-only implementation of experiments/gap-entropy-scaling/plan.md (frozen in 30153da41).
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
import pathlib
import random
import sys
from typing import Dict, List, Optional, Sequence, Tuple

FROZEN_PLAN_COMMIT = "30153da416e75a2653afd3db799955284769f7c8"
BASE_SEED = 20261226
MC_DRAWS = 2000
BOOT_DRAWS = 1000
FLIP_DRAWS = 10000
MIN_ICI = 0.015
MIN_N = 4
MAX_N = 12
MIN_N_NO_LAST = 5
MIN_DATE_CODAS = 5
MIN_DATE_DISTINCT_N = 2

EXPECTED_SHA256 = {
    "S02": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
    "S782M": "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
    "S01": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "S03": "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d",
    "S19A": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
}

REL_PATHS = {
    "S02": ("S02", "pacific_coda_data.csv"),
    "S782M": ("S782M", "data_MedSpermWhales_AnalysedCodas.csv"),
    "S01": ("S01", "DominicaCodas.csv"),
    "S03": ("S03", "codasp.galapagos.20260423.csv"),
    "S19A": ("S19A", "dswp-2014-2016-retagged-maor-2025.csv"),
}

CANONICAL_COHORTS = [
    "S02_REG",
    "S02_SH",
    "S02_FP",
    "S02_PALI",
    "S02_PO",
    "S02_RI",
    "S02_SI",
    "S782M_BAL",
    "S782M_HEL",
    "S01_EC1",
    "S01_EC2",
    "S03_GAL",
    "S19A_FOCAL",
]

PRIMARY_12_COHORTS = CANONICAL_COHORTS[:12]

S02_CLANS = {"REG", "SH", "FP", "PALI", "PO", "RI", "SI"}
S782M_LOCS = {"BAL", "HEL"}
S01_CLANS = {"EC1", "EC2"}
BAD_LABELS = {"", "na", "#n/a", "unk"}
HEBREW_MONTHS = {"מרץ": 3, "מאי": 5}


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_exact_int(raw: str) -> Optional[int]:
    s = raw.strip()
    if not s:
        return None
    try:
        v = int(s)
        return v
    except ValueError:
        return None


def parse_finite_float(raw: str) -> Optional[float]:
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


def extract_icis(row: Dict[str, str], m: int, max_col: int) -> Tuple[Optional[Tuple[float, ...]], Optional[str]]:
    icis: List[float] = []
    for k in range(1, m + 1):
        val = parse_finite_float(row.get(f"ICI{k}", ""))
        if val is None or val < MIN_ICI:
            return None, "ici"
        icis.append(val)
    for k in range(m + 1, max_col + 1):
        raw = row.get(f"ICI{k}", "").strip()
        if raw:
            val = parse_finite_float(raw)
            if val is None or abs(val) > 0.0:
                return None, "trailing_ici"
    return tuple(icis), None


def parse_s02_date(raw: str) -> Optional[str]:
    s = raw.strip()
    if len(s) != 10:
        return None
    try:
        d = datetime.date.fromisoformat(s)
        return d.isoformat()
    except ValueError:
        return None


def parse_dmy_date(raw: str, allow_hebrew: bool = False) -> Optional[str]:
    s = raw.strip()
    sep = "/" if "/" in s else ("-" if "-" in s else None)
    if sep is None:
        return None
    parts = s.split(sep)
    if len(parts) != 3:
        return None
    day = parse_exact_int(parts[0])
    year = parse_exact_int(parts[2])
    m_raw = parts[1].strip()
    month = parse_exact_int(m_raw)
    if month is None and allow_hebrew and m_raw in HEBREW_MONTHS:
        month = HEBREW_MONTHS[m_raw]
    if day is None or month is None or year is None:
        return None
    try:
        return datetime.date(year, month, day).isoformat()
    except ValueError:
        return None


def parse_yyyymmdd(raw: str) -> Optional[str]:
    s = raw.strip()
    if len(s) != 8 or not s.isdigit():
        return None
    try:
        return datetime.date(int(s[0:4]), int(s[4:6]), int(s[6:8])).isoformat()
    except ValueError:
        return None


def normalized_shannon_entropy(icis: Sequence[float]) -> float:
    m = len(icis)
    total = sum(icis)
    h = 0.0
    for g in icis:
        p = g / total
        h -= p * math.log(p)
    return h / math.log(m)


def linear_quantile(sorted_vals: Sequence[float], q: float) -> float:
    n = len(sorted_vals)
    pos = q * (n - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return sorted_vals[lo]
    frac = pos - lo
    return sorted_vals[lo] * (1.0 - frac) + sorted_vals[hi] * frac


def ols_slope(xs: Sequence[float], ys: Sequence[float]) -> float:
    n = len(xs)
    x_bar = sum(xs) / n
    y_bar = sum(ys) / n
    sxx = 0.0
    sxy = 0.0
    for x, y in zip(xs, ys):
        dx = x - x_bar
        sxx += dx * dx
        sxy += dx * (y - y_bar)
    return sxy / sxx


def load_all_cohorts(inputs_dir: pathlib.Path):
    checksums: Dict[str, str] = {}
    for src_id, rel in REL_PATHS.items():
        fpath = inputs_dir.joinpath(*rel)
        if not fpath.is_file():
            raise FileNotFoundError(f"Missing required input file for {src_id}: {fpath.name}")
        digest = sha256_file(fpath)
        if digest != EXPECTED_SHA256[src_id]:
            raise ValueError(f"SHA-256 mismatch for {src_id}: got {digest}, expected {EXPECTED_SHA256[src_id]}")
        checksums[src_id] = digest

    # Records per cohort: list of (iso_date, nclicks, icis_tuple, rounded_tuple)
    cohort_rows: Dict[str, List[Tuple[str, int, Tuple[float, ...], Tuple[float, ...]]]] = {
        c: [] for c in CANONICAL_COHORTS
    }
    dataset_stats: Dict[str, Dict[str, object]] = {}

    # 1. S02
    s02_excl: Dict[str, int] = collections.Counter()
    s02_total = 0
    s02_seen = set()
    s02_dups: Dict[str, int] = collections.Counter()
    with inputs_dir.joinpath(*REL_PATHS["S02"]).open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            s02_total += 1
            iso_date = parse_s02_date(row.get("date", ""))
            if iso_date is None:
                s02_excl["date"] += 1
                continue
            clan = row.get("clan_name", "").strip()
            if clan not in S02_CLANS:
                s02_excl["clan"] += 1
                continue
            n = parse_exact_int(row.get("nclicks", ""))
            if n is None or n < MIN_N or n > MAX_N:
                s02_excl["nclicks"] += 1
                continue
            icis, err = extract_icis(row, n - 1, 30)
            if err is not None:
                s02_excl[err] += 1
                continue
            cohort = f"S02_{clan}"
            rounded = tuple(round(x, 6) for x in icis)
            key = (cohort, iso_date, n, rounded)
            if key in s02_seen:
                s02_dups[cohort] += 1
                continue
            s02_seen.add(key)
            cohort_rows[cohort].append((iso_date, n, icis, rounded))
    dataset_stats["S02"] = {
        "total_rows": s02_total,
        "excluded": dict(sorted(s02_excl.items())),
        "duplicates_collapsed": sum(s02_dups.values()),
        "duplicates_by_cohort": dict(sorted(s02_dups.items())),
        "retained_unique": sum(len(cohort_rows[f"S02_{c}"]) for c in sorted(S02_CLANS)),
    }

    # 2. S782M
    s7_excl: Dict[str, int] = collections.Counter()
    s7_total = 0
    s7_seen = set()
    s7_dups: Dict[str, int] = collections.Counter()
    with inputs_dir.joinpath(*REL_PATHS["S782M"]).open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            s7_total += 1
            if row.get("codacontam", "").strip().lower() != "clean":
                s7_excl["contam"] += 1
                continue
            y = parse_exact_int(row.get("year", ""))
            mo = parse_exact_int(row.get("month", ""))
            da = parse_exact_int(row.get("day", ""))
            if y is None or mo is None or da is None:
                s7_excl["date"] += 1
                continue
            try:
                iso_date = datetime.date(y, mo, da).isoformat()
            except ValueError:
                s7_excl["date"] += 1
                continue
            loc = row.get("loc", "").strip()
            if loc not in S782M_LOCS:
                s7_excl["loc"] += 1
                continue
            n = parse_exact_int(row.get("nclicks", ""))
            if n is None or n < MIN_N or n > 10:
                s7_excl["nclicks"] += 1
                continue
            icis, err = extract_icis(row, n - 1, 9)
            if err is not None:
                s7_excl[err] += 1
                continue
            cohort = f"S782M_{loc}"
            rounded = tuple(round(x, 6) for x in icis)
            key = (cohort, iso_date, n, rounded)
            if key in s7_seen:
                s7_dups[cohort] += 1
                continue
            s7_seen.add(key)
            cohort_rows[cohort].append((iso_date, n, icis, rounded))
    dataset_stats["S782M"] = {
        "total_rows": s7_total,
        "excluded": dict(sorted(s7_excl.items())),
        "duplicates_collapsed": sum(s7_dups.values()),
        "duplicates_by_cohort": dict(sorted(s7_dups.items())),
        "retained_unique": sum(len(cohort_rows[f"S782M_{loc}"]) for loc in sorted(S782M_LOCS)),
    }

    # 3. S01
    s01_excl: Dict[str, int] = collections.Counter()
    s01_total = 0
    s01_seen = set()
    s01_dups: Dict[str, int] = collections.Counter()
    with inputs_dir.joinpath(*REL_PATHS["S01"]).open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            s01_total += 1
            iso_date = parse_dmy_date(row.get("Date", ""), allow_hebrew=False)
            if iso_date is None:
                s01_excl["date"] += 1
                continue
            clan = row.get("Clan", "").strip()
            if clan not in S01_CLANS:
                s01_excl["clan"] += 1
                continue
            ctype = row.get("CodaType", "").strip()
            clow = ctype.lower()
            if clow in BAD_LABELS or clow.endswith("-noise"):
                s01_excl["codatype"] += 1
                continue
            n = parse_exact_int(row.get("nClicks", ""))
            if n is None or n < MIN_N or n > 10:
                s01_excl["nclicks"] += 1
                continue
            icis, err = extract_icis(row, n - 1, 9)
            if err is not None:
                s01_excl[err] += 1
                continue
            cohort = f"S01_{clan}"
            rounded = tuple(round(x, 6) for x in icis)
            key = (cohort, iso_date, n, rounded)
            if key in s01_seen:
                s01_dups[cohort] += 1
                continue
            s01_seen.add(key)
            cohort_rows[cohort].append((iso_date, n, icis, rounded))
    dataset_stats["S01"] = {
        "total_rows": s01_total,
        "excluded": dict(sorted(s01_excl.items())),
        "duplicates_collapsed": sum(s01_dups.values()),
        "duplicates_by_cohort": dict(sorted(s01_dups.items())),
        "retained_unique": sum(len(cohort_rows[f"S01_{c}"]) for c in sorted(S01_CLANS)),
    }

    # 4. S03
    s03_excl: Dict[str, int] = collections.Counter()
    s03_total = 0
    s03_seen = set()
    s03_dups = 0
    with inputs_dir.joinpath(*REL_PATHS["S03"]).open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            s03_total += 1
            iso_date = parse_yyyymmdd(row.get("date", ""))
            if iso_date is None:
                s03_excl["date"] += 1
                continue
            raw_vals = [row.get(f"ICI{k}", "").strip() for k in range(1, 26)]
            # Count leading non-empty, reject if non-empty follows empty
            m = 0
            seen_empty = False
            bad_contig = False
            for rv in raw_vals:
                if rv == "":
                    seen_empty = True
                else:
                    if seen_empty:
                        bad_contig = True
                        break
                    m += 1
            if bad_contig:
                s03_excl["non_contiguous_ici"] += 1
                continue
            n = m + 1
            if n < MIN_N or n > MAX_N:
                s03_excl["nclicks"] += 1
                continue
            icis_list: List[float] = []
            bad_ici = False
            for k in range(m):
                val = parse_finite_float(raw_vals[k])
                if val is None or val < MIN_ICI:
                    bad_ici = True
                    break
                icis_list.append(val)
            if bad_ici:
                s03_excl["ici"] += 1
                continue
            icis = tuple(icis_list)
            rounded = tuple(round(x, 6) for x in icis)
            key = ("S03_GAL", iso_date, n, rounded)
            if key in s03_seen:
                s03_dups += 1
                continue
            s03_seen.add(key)
            cohort_rows["S03_GAL"].append((iso_date, n, icis, rounded))
    dataset_stats["S03"] = {
        "total_rows": s03_total,
        "excluded": dict(sorted(s03_excl.items())),
        "duplicates_collapsed": s03_dups,
        "retained_unique": len(cohort_rows["S03_GAL"]),
    }

    # 5. S19A
    s19_excl: Dict[str, int] = collections.Counter()
    s19_total = 0
    s19_seen = set()
    s19_dups = 0
    with inputs_dir.joinpath(*REL_PATHS["S19A"]).open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            s19_total += 1
            foc = parse_finite_float(row.get("Focal", ""))
            if foc is None or foc != 1.0:
                s19_excl["non_focal"] += 1
                continue
            iso_date = parse_dmy_date(row.get("Date", ""), allow_hebrew=True)
            if iso_date is None:
                s19_excl["date"] += 1
                continue
            n = parse_exact_int(row.get("nClicks", ""))
            if n is None or n < MIN_N or n > MAX_N:
                s19_excl["nclicks"] += 1
                continue
            icis, err = extract_icis(row, n - 1, 40)
            if err is not None:
                s19_excl[err] += 1
                continue
            rounded = tuple(round(x, 6) for x in icis)
            key = ("S19A_FOCAL", iso_date, n, rounded)
            if key in s19_seen:
                s19_dups += 1
                continue
            s19_seen.add(key)
            cohort_rows["S19A_FOCAL"].append((iso_date, n, icis, rounded))
    dataset_stats["S19A"] = {
        "total_rows": s19_total,
        "excluded": dict(sorted(s19_excl.items())),
        "duplicates_collapsed": s19_dups,
        "retained_unique": len(cohort_rows["S19A_FOCAL"]),
    }

    return checksums, dataset_stats, cohort_rows


def evaluate_regression_block(
    date_points: Dict[str, List[Tuple[float, float]]],
    boot_seed: int,
    flip_seed: int,
) -> Dict[str, object]:
    qual_dates: List[str] = []
    date_slopes: List[float] = []
    date_counts: Dict[str, int] = {}

    for d in sorted(date_points.keys()):
        pts = date_points[d]
        if len(pts) < MIN_DATE_CODAS:
            continue
        distinct_x = {x for x, _ in pts}
        if len(distinct_x) < MIN_DATE_DISTINCT_N:
            continue
        xs = [x for x, _ in pts]
        ys = [y for _, y in pts]
        beta_d = ols_slope(xs, ys)
        qual_dates.append(d)
        date_slopes.append(beta_d)
        date_counts[d] = len(pts)

    n_dates = len(qual_dates)
    if n_dates == 0:
        return {
            "n_qualifying_dates": 0,
            "n_qualifying_codas": 0,
            "equal_date_slope": None,
            "median_date_slope": None,
            "frac_positive_dates": None,
            "pooled_within_date_slope": None,
            "boot_ci_low": None,
            "boot_ci_high": None,
            "boot_se": None,
            "p_sign_flip": None,
            "classification": "UNDERPOWERED",
        }

    equal_date_slope = sum(date_slopes) / n_dates
    sorted_ds = sorted(date_slopes)
    median_date_slope = linear_quantile(sorted_ds, 0.5)
    frac_pos = sum(1 for b in date_slopes if b > 0.0) / n_dates

    # Pooled within-date demeaned OLS slope
    sxx_pool = 0.0
    sxy_pool = 0.0
    total_codas = 0
    for d in qual_dates:
        pts = date_points[d]
        total_codas += len(pts)
        xb = sum(x for x, _ in pts) / len(pts)
        yb = sum(y for _, y in pts) / len(pts)
        for x, y in pts:
            dx = x - xb
            sxx_pool += dx * dx
            sxy_pool += dx * (y - yb)
    pooled_slope = sxy_pool / sxx_pool if sxx_pool > 0.0 else None

    # Date-cluster bootstrap (refitting within each resampled date from raw points)
    rng_boot = random.Random(boot_seed)
    boot_vals: List[float] = []
    for _ in range(BOOT_DRAWS):
        acc = 0.0
        for _ in range(n_dates):
            d = qual_dates[rng_boot.randrange(n_dates)]
            pts = date_points[d]
            xs = [x for x, _ in pts]
            ys = [y for _, y in pts]
            acc += ols_slope(xs, ys)
        boot_vals.append(acc / n_dates)
    boot_vals.sort()
    ci_low = linear_quantile(boot_vals, 0.025)
    ci_high = linear_quantile(boot_vals, 0.975)
    b_mean = sum(boot_vals) / BOOT_DRAWS
    boot_se = math.sqrt(sum((v - b_mean) ** 2 for v in boot_vals) / (BOOT_DRAWS - 1))

    # Date sign-flip test
    rng_flip = random.Random(flip_seed)
    abs_obs = abs(equal_date_slope)
    extreme = 0
    for _ in range(FLIP_DRAWS):
        acc = 0.0
        for b in date_slopes:
            if rng_flip.getrandbits(1):
                acc += b
            else:
                acc -= b
        if abs(acc / n_dates) >= abs_obs - 1e-15:
            extreme += 1
    p_flip = (1 + extreme) / (FLIP_DRAWS + 1)

    if n_dates < 5:
        classification = "UNDERPOWERED"
    elif equal_date_slope > 0.0 and ci_low > 0.0 and p_flip < 0.05:
        classification = "POSITIVE"
    elif equal_date_slope < 0.0 and ci_high < 0.0 and p_flip < 0.05:
        classification = "NEGATIVE"
    else:
        classification = "NULL"

    return {
        "n_qualifying_dates": n_dates,
        "n_qualifying_codas": total_codas,
        "equal_date_slope": equal_date_slope,
        "median_date_slope": median_date_slope,
        "frac_positive_dates": frac_pos,
        "pooled_within_date_slope": pooled_slope,
        "boot_ci_low": ci_low,
        "boot_ci_high": ci_high,
        "boot_se": boot_se,
        "p_sign_flip": p_flip,
        "classification": classification,
    }


def score_cohort(
    cohort_idx: int,
    cohort_name: str,
    rows: List[Tuple[str, int, Tuple[float, ...], Tuple[float, ...]]],
) -> Dict[str, object]:
    # Sort deterministically by (iso_date, nClicks, rounded_icis) for pool construction
    sorted_rows = sorted(rows, key=lambda r: (r[0], r[1], r[3]))
    distinct_dates = sorted({r[0] for r in sorted_rows})

    # Build full marginal ICI pool
    full_pool: List[float] = []
    present_n = sorted({r[1] for r in sorted_rows})
    for _, _, icis, _ in sorted_rows:
        full_pool.extend(icis)

    # Monte Carlo E_iid(cohort, n)
    e_iid_map: Dict[int, float] = {}
    for n in present_n:
        m = n - 1
        rng = random.Random(BASE_SEED + cohort_idx * 100 + n)
        acc = 0.0
        for _ in range(MC_DRAWS):
            draw = [rng.choice(full_pool) for _ in range(m)]
            acc += normalized_shannon_entropy(draw)
        e_iid_map[n] = acc / MC_DRAWS

    # Per-coda full-coda E and Delta_E
    date_delta_e: Dict[str, List[Tuple[float, float]]] = collections.defaultdict(list)
    date_raw_e: Dict[str, List[Tuple[float, float]]] = collections.defaultdict(list)
    by_n_acc: Dict[int, List[Tuple[float, float]]] = collections.defaultdict(list)

    for iso_date, n, icis, _ in sorted_rows:
        e_val = normalized_shannon_entropy(icis)
        de_val = e_val - e_iid_map[n]
        x = math.log(n - 1)
        date_delta_e[iso_date].append((x, de_val))
        date_raw_e[iso_date].append((x, e_val))
        by_n_acc[n].append((e_val, de_val))

    primary_delta = evaluate_regression_block(
        date_delta_e,
        boot_seed=BASE_SEED + 20000 + cohort_idx,
        flip_seed=BASE_SEED + 40000 + cohort_idx,
    )
    primary_raw = evaluate_regression_block(
        date_raw_e,
        boot_seed=BASE_SEED + 20000 + cohort_idx,
        flip_seed=BASE_SEED + 40000 + cohort_idx,
    )

    by_n_summary: Dict[str, Dict[str, object]] = {}
    for n in present_n:
        vals = by_n_acc[n]
        cnt = len(vals)
        mean_e = sum(v[0] for v in vals) / cnt
        mean_de = sum(v[1] for v in vals) / cnt
        by_n_summary[str(n)] = {
            "count": cnt,
            "mean_E": mean_e,
            "E_iid": e_iid_map[n],
            "mean_Delta_E": mean_de,
        }

    # Terminal-gap exclusion guard (n >= 5, drop ICI_m)
    rows_ge5 = [r for r in sorted_rows if r[1] >= MIN_N_NO_LAST]
    interior_pool: List[float] = []
    present_n_ge5 = sorted({r[1] for r in rows_ge5})
    for _, _, icis, _ in rows_ge5:
        interior_pool.extend(icis[:-1])

    e_iid_nl_map: Dict[int, float] = {}
    for n in present_n_ge5:
        m_prime = n - 2
        rng = random.Random(BASE_SEED + 10000 + cohort_idx * 100 + n)
        acc = 0.0
        for _ in range(MC_DRAWS):
            draw = [rng.choice(interior_pool) for _ in range(m_prime)]
            acc += normalized_shannon_entropy(draw)
        e_iid_nl_map[n] = acc / MC_DRAWS

    date_delta_nl: Dict[str, List[Tuple[float, float]]] = collections.defaultdict(list)
    date_delta_nl_ln_nm1: Dict[str, List[Tuple[float, float]]] = collections.defaultdict(list)
    date_raw_nl: Dict[str, List[Tuple[float, float]]] = collections.defaultdict(list)
    by_n_nl_acc: Dict[int, List[Tuple[float, float]]] = collections.defaultdict(list)

    for iso_date, n, icis, _ in rows_ge5:
        e_nl = normalized_shannon_entropy(icis[:-1])
        de_nl = e_nl - e_iid_nl_map[n]
        date_delta_nl[iso_date].append((math.log(n - 2), de_nl))
        date_delta_nl_ln_nm1[iso_date].append((math.log(n - 1), de_nl))
        date_raw_nl[iso_date].append((math.log(n - 2), e_nl))
        by_n_nl_acc[n].append((e_nl, de_nl))

    guard_delta = evaluate_regression_block(
        date_delta_nl,
        boot_seed=BASE_SEED + 30000 + cohort_idx,
        flip_seed=BASE_SEED + 50000 + cohort_idx,
    )
    guard_delta_ln_nm1 = evaluate_regression_block(
        date_delta_nl_ln_nm1,
        boot_seed=BASE_SEED + 30000 + cohort_idx,
        flip_seed=BASE_SEED + 50000 + cohort_idx,
    )
    guard_raw = evaluate_regression_block(
        date_raw_nl,
        boot_seed=BASE_SEED + 30000 + cohort_idx,
        flip_seed=BASE_SEED + 50000 + cohort_idx,
    )

    by_n_nl_summary: Dict[str, Dict[str, object]] = {}
    for n in present_n_ge5:
        vals = by_n_nl_acc[n]
        cnt = len(vals)
        by_n_nl_summary[str(n)] = {
            "count": cnt,
            "mean_E_no_last": sum(v[0] for v in vals) / cnt,
            "E_iid_no_last": e_iid_nl_map[n],
            "mean_Delta_E_no_last": sum(v[1] for v in vals) / cnt,
        }

    return {
        "cohort": cohort_name,
        "cohort_index": cohort_idx,
        "n_unique_codas": len(sorted_rows),
        "n_unique_codas_ge5": len(rows_ge5),
        "n_total_dates": len(distinct_dates),
        "full_pool_size": len(full_pool),
        "interior_pool_size": len(interior_pool),
        "primary_Delta_E": primary_delta,
        "primary_raw_E": primary_raw,
        "guard_Delta_E_no_last": guard_delta,
        "guard_Delta_E_no_last_on_ln_n_minus_1": guard_delta_ln_nm1,
        "guard_raw_E_no_last": guard_raw,
        "by_n": by_n_summary,
        "by_n_no_last": by_n_nl_summary,
    }


def summarize_heterogeneity(cohort_results: Dict[str, Dict[str, object]], cohort_list: Sequence[str], key: str) -> Dict[str, object]:
    slopes: List[float] = []
    ses: List[float] = []
    pos_sign = 0
    neg_sign = 0
    sig_pos = 0
    sig_neg = 0
    underpowered = 0

    for cname in cohort_list:
        block = cohort_results[cname][key]
        b = block["equal_date_slope"]
        se = block["boot_se"]
        cls = block["classification"]
        if b is not None:
            slopes.append(b)
            if b > 0.0:
                pos_sign += 1
            elif b < 0.0:
                neg_sign += 1
        if b is not None and se is not None and se > 0.0:
            ses.append((b, se))
        if cls == "POSITIVE":
            sig_pos += 1
        elif cls == "NEGATIVE":
            sig_neg += 1
        elif cls == "UNDERPOWERED":
            underpowered += 1

    k = len(slopes)
    eq_mean = sum(slopes) / k if k else None
    eq_sd = math.sqrt(sum((v - eq_mean) ** 2 for v in slopes) / (k - 1)) if k > 1 else None

    # Inverse-variance Cochrane Q and I^2
    q_stat = None
    i2_pct = None
    ivw_mean = None
    if len(ses) >= 2:
        ws = [1.0 / (se * se) for _, se in ses]
        w_sum = sum(ws)
        ivw_mean = sum(w * b for (b, _), w in zip(ses, ws)) / w_sum
        q_stat = sum(w * (b - ivw_mean) ** 2 for (b, _), w in zip(ses, ws))
        df = len(ses) - 1
        i2_pct = max(0.0, (q_stat - df) / q_stat) * 100.0 if q_stat > 0.0 else 0.0

    return {
        "n_cohorts": len(cohort_list),
        "n_positive_slope": pos_sign,
        "n_negative_slope": neg_sign,
        "n_sig_positive": sig_pos,
        "n_sig_negative": sig_neg,
        "n_underpowered": underpowered,
        "equal_cohort_mean": eq_mean,
        "equal_cohort_sd": eq_sd,
        "ivw_mean": ivw_mean,
        "cochrane_Q": q_stat,
        "I2_percent": i2_pct,
    }


def determine_verdict(p12: Dict[str, object], g12: Dict[str, object]) -> str:
    prim_pos = p12["n_positive_slope"] >= 9 and p12["n_sig_positive"] >= 6
    prim_neg = p12["n_negative_slope"] >= 9 and p12["n_sig_negative"] >= 6
    guard_pos = (
        g12["n_positive_slope"] >= 9
        and g12["n_sig_positive"] >= 6
        and g12["equal_cohort_mean"] is not None
        and g12["equal_cohort_mean"] > 0.0
    )
    guard_neg = (
        g12["n_negative_slope"] >= 9
        and g12["n_sig_negative"] >= 6
        and g12["equal_cohort_mean"] is not None
        and g12["equal_cohort_mean"] < 0.0
    )
    if prim_pos and guard_pos:
        return "CONSISTENT_POSITIVE"
    if prim_neg and guard_neg:
        return "CONSISTENT_NEGATIVE"
    if (prim_pos and not guard_pos) or (prim_neg and not guard_neg):
        return "TERMINAL_ARTIFACT"
    return "HETEROGENEOUS_OR_NULL"


def default_inputs_dir() -> pathlib.Path:
    env_dir = os.environ.get("WHALES2HUMAN_INPUTS")
    if env_dir:
        return pathlib.Path(env_dir)
    # Walk up from script to find sibling whales2human-inputs
    here = pathlib.Path(__file__).resolve()
    for parent in here.parents:
        cand = parent / "whales2human-inputs"
        if cand.is_dir():
            return cand
    return pathlib.Path("..") / "whales2human-inputs"


def main() -> int:
    parser = argparse.ArgumentParser(description="Score W2-7 cross-ocean gap-entropy scaling.")
    parser.add_argument("--inputs-dir", type=pathlib.Path, default=default_inputs_dir())
    parser.add_argument(
        "--out",
        type=pathlib.Path,
        default=pathlib.Path(__file__).resolve().parent / "results.json",
    )
    args = parser.parse_args()

    checksums, dataset_stats, cohort_rows = load_all_cohorts(args.inputs_dir)

    cohort_results: Dict[str, Dict[str, object]] = {}
    for idx, cname in enumerate(CANONICAL_COHORTS):
        cohort_results[cname] = score_cohort(idx, cname, cohort_rows[cname])

    summary_12_primary = summarize_heterogeneity(cohort_results, PRIMARY_12_COHORTS, "primary_Delta_E")
    summary_12_raw = summarize_heterogeneity(cohort_results, PRIMARY_12_COHORTS, "primary_raw_E")
    summary_12_guard = summarize_heterogeneity(cohort_results, PRIMARY_12_COHORTS, "guard_Delta_E_no_last")
    summary_12_guard_raw = summarize_heterogeneity(cohort_results, PRIMARY_12_COHORTS, "guard_raw_E_no_last")
    summary_13_primary = summarize_heterogeneity(cohort_results, CANONICAL_COHORTS, "primary_Delta_E")
    summary_13_guard = summarize_heterogeneity(cohort_results, CANONICAL_COHORTS, "guard_Delta_E_no_last")

    verdict = determine_verdict(summary_12_primary, summary_12_guard)

    payload = {
        "experiment": "gap-entropy-scaling",
        "frozen_plan_commit": FROZEN_PLAN_COMMIT,
        "parameters": {
            "base_seed": BASE_SEED,
            "mc_draws": MC_DRAWS,
            "boot_draws": BOOT_DRAWS,
            "flip_draws": FLIP_DRAWS,
            "min_ici_s": MIN_ICI,
            "n_clicks_range": [MIN_N, MAX_N],
            "n_clicks_no_last_range": [MIN_N_NO_LAST, MAX_N],
            "min_date_codas": MIN_DATE_CODAS,
            "min_date_distinct_n": MIN_DATE_DISTINCT_N,
        },
        "inputs_sha256": checksums,
        "dataset_stats": dataset_stats,
        "cohorts": cohort_results,
        "cross_cohort_12": {
            "cohort_names": PRIMARY_12_COHORTS,
            "primary_Delta_E": summary_12_primary,
            "primary_raw_E": summary_12_raw,
            "guard_Delta_E_no_last": summary_12_guard,
            "guard_raw_E_no_last": summary_12_guard_raw,
        },
        "cross_cohort_13_incl_S19A": {
            "cohort_names": CANONICAL_COHORTS,
            "primary_Delta_E": summary_13_primary,
            "guard_Delta_E_no_last": summary_13_guard,
        },
        "verdict": verdict,
    }

    args.out.write_text(json.dumps(payload, indent=2, sort_keys=False) + "\n", encoding="utf-8")
    print(f"Wrote {args.out.name} | verdict={verdict}")
    for cname in CANONICAL_COHORTS:
        c = cohort_results[cname]
        p = c["primary_Delta_E"]
        g = c["guard_Delta_E_no_last"]
        print(
            f"{cname:10s} N={c['n_unique_codas']:5d} D={p['n_qualifying_dates']:3d} "
            f"Delta_E={p['equal_date_slope']:+.4f} [{p['boot_ci_low']:+.4f},{p['boot_ci_high']:+.4f}] p={p['p_sign_flip']:.4f} ({p['classification']}) | "
            f"no_last D={g['n_qualifying_dates']:3d} {g['equal_date_slope']:+.4f} [{g['boot_ci_low']:+.4f},{g['boot_ci_high']:+.4f}] p={g['p_sign_flip']:.4f} ({g['classification']})"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
