#!/usr/bin/env python3
"""Score within-coda log-ICI variance profiles across click positions (n = 4..10).

Stdlib-only (Python 3.11+) implementation of experiments/coda-gap-variance-profile/plan.md.
Usage:
    python3 -I experiments/coda-gap-variance-profile/score.py --self-test
    python3 -I experiments/coda-gap-variance-profile/score.py --data-dir "$D"
"""
from __future__ import annotations

import argparse
import collections
import concurrent.futures
import csv
import datetime
import hashlib
import json
import math
import multiprocessing
import os
import pathlib
import random
import sys
from typing import Any, Dict, List, Optional, Sequence, Tuple

FROZEN_PLAN_COMMIT = "4baf19b8a3d9bbe6d40bc1371ae2ddcf6d95ed50"
BASE_SEED = 20270102
BOOT_DRAWS = 1000
PERM_DRAWS = 2000
MIN_ICI = 0.015
MIN_N = 4
MAX_N = 10
MIN_STRATUM_PRIMARY = 5
MIN_STRATUM_10 = 10
EPS_SD = 1e-3
EPS_VAR = EPS_SD * EPS_SD
MAD_SCALE = 1.4826
Z_95 = 1.959963984540054
ALPHA_BONFERRONI = 0.05 / 3.0
SW106A_CUTOFF_S = 30625.0
COARSE_FROM = "1992-06-01"
COARSE_TO = "1993-04-30"
COARSE_GRID_S = 0.005
COARSE_SLACK_S = 0.000051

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
PRIMARY_12 = CANONICAL_COHORTS[:12]

COHORT_META = {
    "S02_REG": ("S02", "Pacific (REG)"),
    "S02_SH": ("S02", "Pacific (SH)"),
    "S02_FP": ("S02", "Pacific (FP)"),
    "S02_PALI": ("S02", "Pacific (PALI)"),
    "S02_PO": ("S02", "Pacific (PO)"),
    "S02_RI": ("S02", "Pacific (RI)"),
    "S02_SI": ("S02", "Pacific (SI)"),
    "S782M_BAL": ("S782M", "Mediterranean (BAL)"),
    "S782M_HEL": ("S782M", "Mediterranean (HEL)"),
    "S01_EC1": ("S01", "Caribbean (EC1)"),
    "S01_EC2": ("S01", "Caribbean (EC2)"),
    "S03_GAL": ("S03", "Galapagos 2023"),
    "S19A_FOCAL": ("S19A", "Dominica focal annotation (overlaps S01)"),
}

PRIMARY_METRICS = ("delta_term", "delta_open", "slope_pos")
ALL_METRICS = ("delta_term", "delta_open", "slope_pos", "delta_term_open")

S02_CLANS = {"REG", "SH", "FP", "PALI", "PO", "RI", "SI"}
S782M_LOCS = {"BAL", "HEL"}
S01_CLANS = {"EC1", "EC2"}
BAD_LABELS = {"", "na", "#n/a", "unk", "noise", "-noise", "i"}
HEBREW_MONTHS = {
    "ינואר": 1,
    "פברואר": 2,
    "מרץ": 3,
    "אפריל": 4,
    "מאי": 5,
    "יוני": 6,
    "יולי": 7,
    "אוגוסט": 8,
    "ספטמבר": 9,
    "אוקטובר": 10,
    "נובמבר": 11,
    "דצמבר": 12,
}

# All 33 T-3340 repeated second copies listed in SOURCES.md under S782M (mandatory primary exclusion).
T3340_SECOND_CODANUMS = frozenset(
    list(range(135, 149))
    + [278, 279, 1029, 1030]
    + list(range(1032, 1039))
    + [2976, 3090, 3091, 3092, 3095, 3096, 5917, 6101]
)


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
        return int(s)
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
    return v if math.isfinite(v) else None


def is_bad_coda_type(raw: str) -> bool:
    low = raw.strip().lower()
    return low in BAD_LABELS or low.endswith("-noise")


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
        return datetime.date.fromisoformat(s).isoformat()
    except ValueError:
        return None


def parse_dmy_date(raw: str, allow_hebrew: bool = False) -> Optional[str]:
    s = raw.strip().replace("/", "-")
    parts = s.split("-")
    if len(parts) != 3:
        return None
    if len(parts[0]) == 4 and parts[0].isdigit():
        y = parse_exact_int(parts[0])
        m = parse_exact_int(parts[1])
        d = parse_exact_int(parts[2])
        if y is not None and m is not None and d is not None:
            try:
                return datetime.date(y, m, d).isoformat()
            except ValueError:
                return None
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


def on_coarse_steps(iso_date: str, icis: Sequence[float]) -> bool:
    if not (COARSE_FROM <= iso_date <= COARSE_TO):
        return False
    return all(abs(g - COARSE_GRID_S * round(g / COARSE_GRID_S)) < COARSE_SLACK_S for g in icis)


def fast_median(vals: Sequence[float]) -> float:
    s = sorted(vals)
    n = len(s)
    mid = n // 2
    if n % 2 == 1:
        return s[mid]
    return 0.5 * (s[mid - 1] + s[mid])


def linear_quantile(sorted_vals: Sequence[float], q: float) -> float:
    n = len(sorted_vals)
    pos = q * (n - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return sorted_vals[lo]
    frac = pos - lo
    return sorted_vals[lo] * (1.0 - frac) + sorted_vals[hi] * frac


# Regularized incomplete beta I_x(a, b) via Numerical Recipes continued fraction for Student-t p/quantiles.
def _betacf(a: float, b: float, x: float) -> float:
    max_iter = 200
    eps = 3.0e-14
    fpmin = 1.0e-300
    qab = a + b
    qap = a + 1.0
    qam = a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < fpmin:
        d = fpmin
    d = 1.0 / d
    h = d
    for m in range(1, max_iter + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < eps:
            break
    return h


def betainc(a: float, b: float, x: float) -> float:
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    bt = math.exp(
        math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1.0 - x)
    )
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1.0 - x) / b


def student_t_two_sided_p(t_abs: float, df: int) -> float:
    if df <= 0:
        raise ValueError("df must be >= 1")
    if t_abs == 0.0:
        return 1.0
    x = df / (df + t_abs * t_abs)
    return min(1.0, max(0.0, betainc(0.5 * df, 0.5, x)))


def student_t_crit_975(df: int) -> float:
    lo, hi = 1.0, 20.0
    while student_t_two_sided_p(hi, df) > 0.05:
        hi *= 2.0
    for _ in range(90):
        mid = 0.5 * (lo + hi)
        if student_t_two_sided_p(mid, df) > 0.05:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def load_coda_pairs(pairs_path: pathlib.Path) -> Tuple[str, Dict[str, List[Dict[str, int]]]]:
    if not pairs_path.is_file():
        raise FileNotFoundError(f"Missing coda-pairs file: {pairs_path.name}")
    digest = sha256_file(pairs_path)
    by_table: Dict[str, List[Dict[str, int]]] = collections.defaultdict(list)
    with pairs_path.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            tbl = row["table"].strip()
            line = int(row["line"])
            other = int(row["other_line"])
            ct_raw = row.get("click_twice", "").strip()
            click_twice = int(ct_raw) if ct_raw else 0
            behind = click_twice if click_twice else max(line, other)
            by_table[tbl].append({
                "line": line,
                "other_line": other,
                "click_twice": click_twice,
                "behind": behind,
            })
    return digest, dict(by_table)


def load_all_cohorts(inputs_dir: pathlib.Path, pairs_path: pathlib.Path) -> Dict[str, Any]:
    checksums: Dict[str, str] = {}
    for src_id, rel in REL_PATHS.items():
        fpath = inputs_dir.joinpath(*rel)
        if not fpath.is_file():
            raise FileNotFoundError(f"Missing input file for {src_id}: {fpath.name}")
        digest = sha256_file(fpath)
        if digest != EXPECTED_SHA256[src_id]:
            raise ValueError(f"SHA-256 mismatch for {src_id}: got {digest}, expected {EXPECTED_SHA256[src_id]}")
        checksums[src_id] = digest

    pairs_sha, pairs_by_table = load_coda_pairs(pairs_path)
    checksums["coda_pairs_csv"] = pairs_sha

    cohort_rows: Dict[str, List[Dict[str, Any]]] = {c: [] for c in CANONICAL_COHORTS}
    dataset_stats: Dict[str, Dict[str, Any]] = {}

    # 1. S02
    s02_excl: Dict[str, int] = collections.Counter()
    s02_total = 0
    s02_seen = set()
    s02_dups: Dict[str, int] = collections.Counter()
    s02_coarse = 0
    with inputs_dir.joinpath(*REL_PATHS["S02"]).open("r", encoding="utf-8-sig", newline="") as f:
        for row_line, row in enumerate(csv.DictReader(f), 2):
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
            ct_int = parse_exact_int(row.get("coda_type", ""))
            if ct_int is None:
                s02_excl["coda_type_non_numeric"] += 1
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
            coarse = on_coarse_steps(iso_date, icis)
            if coarse:
                s02_coarse += 1
            cohort_rows[cohort].append({
                "line": row_line,
                "date": iso_date,
                "coda_type": str(ct_int),
                "n": n,
                "log_icis": tuple(math.log(x) for x in icis),
                "coarse": coarse,
            })
    dataset_stats["S02"] = {
        "total_rows": s02_total,
        "excluded": dict(sorted(s02_excl.items())),
        "duplicates_collapsed": sum(s02_dups.values()),
        "duplicates_by_cohort": dict(sorted(s02_dups.items())),
        "coarse_step_rows_retained": s02_coarse,
        "retained_unique": sum(len(cohort_rows[f"S02_{c}"]) for c in sorted(S02_CLANS)),
    }

    # 2. S782M (PRIMARY cohort excludes ALL 33 T-3340 second copies + exact dedup)
    s7_excl: Dict[str, int] = collections.Counter()
    s7_total = 0
    s7_seen = set()
    s7_dups: Dict[str, int] = collections.Counter()
    with inputs_dir.joinpath(*REL_PATHS["S782M"]).open("r", encoding="utf-8-sig", newline="") as f:
        for row_line, row in enumerate(csv.DictReader(f), 2):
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
            if n is None or n < MIN_N or n > MAX_N:
                s7_excl["nclicks"] += 1
                continue
            ct_int = parse_exact_int(row.get("codatype", ""))
            if ct_int is None:
                s7_excl["codatype_non_numeric"] += 1
                continue
            icis, err = extract_icis(row, n - 1, 9)
            if err is not None:
                s7_excl[err] += 1
                continue
            if parse_exact_int(row.get("codanum", "")) in T3340_SECOND_CODANUMS:
                s7_excl["t3340_second"] += 1
                continue
            cohort = f"S782M_{loc}"
            rounded = tuple(round(x, 6) for x in icis)
            key = (cohort, iso_date, n, rounded)
            if key in s7_seen:
                s7_dups[cohort] += 1
                continue
            s7_seen.add(key)
            cohort_rows[cohort].append({
                "line": row_line,
                "date": iso_date,
                "coda_type": str(ct_int),
                "n": n,
                "log_icis": tuple(math.log(x) for x in icis),
                "coarse": False,
            })
    dataset_stats["S782M"] = {
        "total_rows": s7_total,
        "excluded": dict(sorted(s7_excl.items())),
        "duplicates_collapsed": sum(s7_dups.values()),
        "duplicates_by_cohort": dict(sorted(s7_dups.items())),
        "retained_unique": sum(len(cohort_rows[f"S782M_{loc}"]) for loc in sorted(S782M_LOCS)),
    }

    # 3. S01 (DominicaCodas.csv, deduped via tools/coda-pairs.csv once + exact dedup)
    s01_excl: Dict[str, int] = collections.Counter()
    s01_total = 0
    s01_eligible: List[Tuple[str, int, str, str, int, Tuple[float, ...]]] = []
    with inputs_dir.joinpath(*REL_PATHS["S01"]).open("r", encoding="utf-8-sig", newline="") as f:
        for row_line, row in enumerate(csv.DictReader(f), 2):
            s01_total += 1
            iso_date = parse_dmy_date(row.get("Date", ""), allow_hebrew=False)
            if iso_date is None:
                s01_excl["date"] += 1
                continue
            clan = row.get("Clan", "").strip()
            if clan not in S01_CLANS:
                s01_excl["clan"] += 1
                continue
            ct_raw = row.get("CodaType", "").strip()
            if is_bad_coda_type(ct_raw):
                s01_excl["codatype"] += 1
                continue
            n = parse_exact_int(row.get("nClicks", ""))
            if n is None or n < MIN_N or n > MAX_N:
                s01_excl["nclicks"] += 1
                continue
            icis, err = extract_icis(row, n - 1, 9)
            if err is not None:
                s01_excl[err] += 1
                continue
            s01_eligible.append((f"S01_{clan}", row_line, iso_date, ct_raw, n, icis))

    s01_eligible_lines = {item[1] for item in s01_eligible}
    s01_pairs_here = [
        p for p in pairs_by_table.get("DominicaCodas", [])
        if p["line"] in s01_eligible_lines and p["other_line"] in s01_eligible_lines
    ]
    s01_drop_pairs = {p["behind"] for p in s01_pairs_here}
    s01_seen = set()
    s01_exact_dups: Dict[str, int] = collections.Counter()
    s01_pair_dups: Dict[str, int] = collections.Counter()
    for cohort, row_line, iso_date, ct_raw, n, icis in s01_eligible:
        if row_line in s01_drop_pairs:
            s01_pair_dups[cohort] += 1
            continue
        rounded = tuple(round(x, 6) for x in icis)
        key = (cohort, iso_date, n, rounded)
        if key in s01_seen:
            s01_exact_dups[cohort] += 1
            continue
        s01_seen.add(key)
        cohort_rows[cohort].append({
            "line": row_line,
            "date": iso_date,
            "coda_type": ct_raw,
            "n": n,
            "log_icis": tuple(math.log(x) for x in icis),
            "coarse": False,
        })
    dataset_stats["S01"] = {
        "total_rows": s01_total,
        "excluded": dict(sorted(s01_excl.items())),
        "coda_pairs_matched": len(s01_pairs_here),
        "coda_pairs_dropped": sum(s01_pair_dups.values()),
        "coda_pairs_dropped_by_cohort": dict(sorted(s01_pair_dups.items())),
        "exact_duplicates_collapsed": sum(s01_exact_dups.values()),
        "exact_duplicates_by_cohort": dict(sorted(s01_exact_dups.items())),
        "retained_unique": sum(len(cohort_rows[f"S01_{c}"]) for c in sorted(S01_CLANS)),
    }

    # 4. S03 (untyped; strata are (Date, nClicks))
    s03_excl: Dict[str, int] = collections.Counter()
    s03_total = 0
    s03_seen = set()
    s03_dups = 0
    with inputs_dir.joinpath(*REL_PATHS["S03"]).open("r", encoding="utf-8-sig", newline="") as f:
        for row_line, row in enumerate(csv.DictReader(f), 2):
            s03_total += 1
            iso_date = parse_yyyymmdd(row.get("date", ""))
            if iso_date is None:
                s03_excl["date"] += 1
                continue
            raw_vals = [row.get(f"ICI{k}", "").strip() for k in range(1, 26)]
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
            cohort_rows["S03_GAL"].append({
                "line": row_line,
                "date": iso_date,
                "coda_type": "UNTYPED",
                "n": n,
                "log_icis": tuple(math.log(x) for x in icis),
                "coarse": False,
            })
    dataset_stats["S03"] = {
        "total_rows": s03_total,
        "excluded": dict(sorted(s03_excl.items())),
        "duplicates_collapsed": s03_dups,
        "retained_unique": len(cohort_rows["S03_GAL"]),
    }

    # 5. S19A_FOCAL (canonical 14 ISO dates, assert 1-tag-to-1-day, sw106a < 30625 s, coda-pairs once + drop-both)
    s19_excl: Dict[str, int] = collections.Counter()
    s19_total = 0
    s19_eligible: List[Tuple[int, str, str, int, Tuple[float, ...]]] = []
    s19_dates_seen = set()
    s19_all_dates = set()
    s19_tag_to_dates: Dict[str, set[str]] = collections.defaultdict(set)
    with inputs_dir.joinpath(*REL_PATHS["S19A"]).open("r", encoding="utf-8-sig", newline="") as f:
        for row_line, row in enumerate(csv.DictReader(f), 2):
            s19_total += 1
            iso_date = parse_dmy_date(row.get("Date", ""), allow_hebrew=True)
            tag = row.get("Tag", "").strip()
            if iso_date is not None and tag:
                s19_all_dates.add(iso_date)
                s19_tag_to_dates[tag].add(iso_date)
            foc = parse_finite_float(row.get("Focal", ""))
            if foc is None or foc != 1.0:
                s19_excl["non_focal"] += 1
                continue
            if iso_date is None:
                s19_excl["date"] += 1
                continue
            s19_dates_seen.add(iso_date)
            tsto = parse_finite_float(row.get("TsTo", ""))
            if tsto is None:
                s19_excl["tsto"] += 1
                continue
            if tag == "sw106a" and tsto >= SW106A_CUTOFF_S:
                s19_excl["sw106a_tag_off"] += 1
                continue
            ct_raw = row.get("guy_coda_type", "").strip()
            if is_bad_coda_type(ct_raw):
                s19_excl["codatype"] += 1
                continue
            n = parse_exact_int(row.get("nClicks", ""))
            if n is None or n < MIN_N or n > MAX_N:
                s19_excl["nclicks"] += 1
                continue
            icis, err = extract_icis(row, n - 1, 40)
            if err is not None:
                s19_excl[err] += 1
                continue
            s19_eligible.append((row_line, iso_date, ct_raw, n, icis))

    # Assert 1-tag-to-1-day mapping across canonical 14 ISO dates.
    if len(s19_all_dates) != 14:
        raise AssertionError(f"Expected 14 canonical ISO dates in S19A, got {len(s19_all_dates)}")
    for tg, ds in s19_tag_to_dates.items():
        if len(ds) != 1:
            raise AssertionError(f"S19A tag {tg} maps to multiple ISO dates: {sorted(ds)}")

    s19_eligible_lines = {item[0] for item in s19_eligible}
    s19_pairs_here = [
        p for p in pairs_by_table.get("S19A", [])
        if p["line"] in s19_eligible_lines and p["other_line"] in s19_eligible_lines
    ]
    s19_drop_once = {p["behind"] for p in s19_pairs_here}
    s19_drop_both = {ln for p in s19_pairs_here for ln in (p["line"], p["other_line"])}

    s19_seen_once = set()
    s19_exact_once = 0
    s19_pair_once = 0
    for row_line, iso_date, ct_raw, n, icis in s19_eligible:
        if row_line in s19_drop_once:
            s19_pair_once += 1
            continue
        rounded = tuple(round(x, 6) for x in icis)
        key = ("S19A_FOCAL", iso_date, n, rounded)
        if key in s19_seen_once:
            s19_exact_once += 1
            continue
        s19_seen_once.add(key)
        cohort_rows["S19A_FOCAL"].append({
            "line": row_line,
            "date": iso_date,
            "coda_type": ct_raw,
            "n": n,
            "log_icis": tuple(math.log(x) for x in icis),
            "coarse": False,
        })

    s19_drop_both_rows: List[Dict[str, Any]] = []
    s19_seen_both = set()
    s19_exact_both = 0
    s19_pair_both = 0
    for row_line, iso_date, ct_raw, n, icis in s19_eligible:
        if row_line in s19_drop_both:
            s19_pair_both += 1
            continue
        rounded = tuple(round(x, 6) for x in icis)
        key = ("S19A_FOCAL", iso_date, n, rounded)
        if key in s19_seen_both:
            s19_exact_both += 1
            continue
        s19_seen_both.add(key)
        s19_drop_both_rows.append({
            "line": row_line,
            "date": iso_date,
            "coda_type": ct_raw,
            "n": n,
            "log_icis": tuple(math.log(x) for x in icis),
            "coarse": False,
        })

    dataset_stats["S19A"] = {
        "total_rows": s19_total,
        "canonical_all_iso_dates": len(s19_all_dates),
        "canonical_focal_iso_dates": len(s19_dates_seen),
        "n_tags_verified_1_to_1": len(s19_tag_to_dates),
        "excluded": dict(sorted(s19_excl.items())),
        "coda_pairs_matched_dual_focal": len(s19_pairs_here),
        "coda_pairs_dropped_once": s19_pair_once,
        "exact_duplicates_collapsed_once": s19_exact_once,
        "retained_unique": len(cohort_rows["S19A_FOCAL"]),
        "coda_pairs_dropped_both": s19_pair_both,
        "exact_duplicates_collapsed_both": s19_exact_both,
        "retained_unique_drop_both": len(s19_drop_both_rows),
    }

    return {
        "checksums": checksums,
        "dataset_stats": dataset_stats,
        "cohort_rows": cohort_rows,
        "s19a_drop_both_rows": s19_drop_both_rows,
    }


def _position_slope_coeffs(m: int) -> Tuple[List[float], float]:
    # Normalized position u_k = (k / (m - 1)), centered u_k - 0.5, divided by Sxx
    denom = m - 1
    us = [(k / denom) - 0.5 for k in range(m)]
    sxx = sum(u * u for u in us)
    return [u / sxx for u in us], sxx


_SLOPE_WEIGHTS = {m: _position_slope_coeffs(m)[0] for m in range(MIN_N - 1, MAX_N)}


def stratum_log_dispersions(
    vecs: Sequence[Tuple[float, ...]],
    m: int,
    use_mad: bool,
) -> Tuple[List[float], List[List[float]]]:
    n_s = len(vecs)
    ls: List[float] = []
    residuals: List[List[float]] = [[] for _ in range(n_s)]
    if not use_mad:
        inv_n = 1.0 / n_s
        inv_df = 1.0 / (n_s - 1)
        for k in range(m):
            col = [v[k] for v in vecs]
            mean_k = sum(col) * inv_n
            ss = 0.0
            for i, val in enumerate(col):
                r = val - mean_k
                residuals[i].append(r)
                ss += r * r
            var_k = ss * inv_df
            ls.append(0.5 * math.log(var_k + EPS_VAR))
    else:
        for k in range(m):
            col = [v[k] for v in vecs]
            med_k = fast_median(col)
            abs_dev = []
            for i, val in enumerate(col):
                r = val - med_k
                residuals[i].append(r)
                abs_dev.append(abs(r))
            mad_k = MAD_SCALE * fast_median(abs_dev)
            ls.append(0.5 * math.log(mad_k * mad_k + EPS_VAR))
    return ls, residuals


def contrasts_from_ls(ls: Sequence[float]) -> Dict[str, float]:
    m = len(ls)
    l_open = ls[0]
    l_term = ls[-1]
    l_int = sum(ls[1:-1]) / (m - 2)
    sw = _SLOPE_WEIGHTS[m]
    slope = sum(w * lv for w, lv in zip(sw, ls))
    return {
        "delta_term": l_term - l_int,
        "delta_open": l_open - l_int,
        "slope_pos": slope,
        "delta_term_open": l_term - l_open,
    }


def _perm_ls_from_columns(cols: Sequence[Sequence[float]], n_s: int, use_mad: bool) -> List[float]:
    m = len(cols)
    ls: List[float] = []
    if not use_mad:
        inv_n = 1.0 / n_s
        inv_df = 1.0 / (n_s - 1)
        for k in range(m):
            col = cols[k]
            s1 = 0.0
            s2 = 0.0
            for x in col:
                s1 += x
                s2 += x * x
            var_k = (s2 - (s1 * s1) * inv_n) * inv_df
            if var_k < 0.0:
                var_k = 0.0
            ls.append(0.5 * math.log(var_k + EPS_VAR))
    else:
        for k in range(m):
            col = cols[k]
            med_k = fast_median(col)
            mad_k = MAD_SCALE * fast_median([abs(x - med_k) for x in col])
            ls.append(0.5 * math.log(mad_k * mad_k + EPS_VAR))
    return ls


def classify_cohort(est: Optional[float], lo: Optional[float], hi: Optional[float], p_perm: Optional[float], n_dates: int) -> str:
    if n_dates < 5 or est is None or lo is None or hi is None or p_perm is None:
        return "UNDERPOWERED"
    if est > 0.0 and lo > 0.0 and p_perm < 0.05:
        return "POS_GRADIENT"
    if est < 0.0 and hi < 0.0 and p_perm < 0.05:
        return "NEG_GRADIENT"
    return "NULL"


def score_cohort(
    rows: Sequence[Dict[str, Any]],
    cohort_idx: int,
    spec_idx: int,
    min_stratum: int = MIN_STRATUM_PRIMARY,
    use_mad: bool = False,
) -> Dict[str, Any]:
    by_stratum: Dict[Tuple[str, str, int], List[Tuple[float, ...]]] = collections.defaultdict(list)
    all_dates = set()
    for r in rows:
        all_dates.add(r["date"])
        by_stratum[(r["date"], r["coda_type"], r["n"])].append(r["log_icis"])

    # Group qualifying strata by date in sorted deterministic order
    date_strata: Dict[str, List[Dict[str, Any]]] = collections.defaultdict(list)
    total_qual_strata = 0
    total_qual_codas = 0
    for (d, ctype, n) in sorted(by_stratum.keys()):
        vecs = by_stratum[(d, ctype, n)]
        n_s = len(vecs)
        if n_s < min_stratum:
            continue
        m = n - 1
        ls, resids = stratum_log_dispersions(vecs, m, use_mad)
        cons = contrasts_from_ls(ls)
        l_bar = sum(ls) / m
        rel_ls = [lv - l_bar for lv in ls]
        total_qual_strata += 1
        total_qual_codas += n_s
        date_strata[d].append({
            "coda_type": ctype,
            "n": n,
            "m": m,
            "n_s": n_s,
            "df_w": float(n_s - 1),
            "ls": ls,
            "rel_ls": rel_ls,
            "resids": resids,
            "contrasts": cons,
        })

    qual_dates = sorted(date_strata.keys())
    n_dates = len(qual_dates)

    if n_dates == 0:
        empty_m = {
            mname: {
                "equal_date_mean": None,
                "median_date": None,
                "pooled_df_weighted": None,
                "n_positive_dates": 0,
                "frac_positive_dates": None,
                "boot_ci_low": None,
                "boot_ci_high": None,
                "boot_se": None,
                "p_perm": None,
                "lodo_min": None,
                "lodo_max": None,
                "lodo_same_sign": None,
                "lodo_top_leverage_date": None,
                "lodo_top_leverage_val": None,
                "classification": "UNDERPOWERED",
            }
            for mname in ALL_METRICS
        }
        return {
            "n_codas": len(rows),
            "n_all_dates": len(all_dates),
            "n_qualifying_dates": 0,
            "n_qualifying_strata": 0,
            "n_qualifying_codas": 0,
            "metrics": empty_m,
            "profile_positions": None,
            "n5_profile": None,
        }

    # Date-level summaries
    date_vals: Dict[str, List[float]] = {mname: [] for mname in ALL_METRICS}
    date_rel_open: List[float] = []
    date_rel_int: List[float] = []
    date_rel_term: List[float] = []
    date_n5_rel: List[List[float]] = []
    date_n5_sd: List[List[float]] = []

    pooled_num = {mname: 0.0 for mname in ALL_METRICS}
    pooled_den = 0.0

    for d in qual_dates:
        s_list = date_strata[d]
        w_sum = sum(s["df_w"] for s in s_list)
        pooled_den += w_sum
        for mname in ALL_METRICS:
            s_num = sum(s["df_w"] * s["contrasts"][mname] for s in s_list)
            pooled_num[mname] += s_num
            date_vals[mname].append(s_num / w_sum)

        r_open = sum(s["df_w"] * s["rel_ls"][0] for s in s_list) / w_sum
        r_term = sum(s["df_w"] * s["rel_ls"][-1] for s in s_list) / w_sum
        r_int = sum(s["df_w"] * (sum(s["rel_ls"][1:-1]) / (s["m"] - 2)) for s in s_list) / w_sum
        date_rel_open.append(r_open)
        date_rel_int.append(r_int)
        date_rel_term.append(r_term)

        n5_list = [s for s in s_list if s["n"] == 5]
        if n5_list:
            w5 = sum(s["df_w"] for s in n5_list)
            date_n5_rel.append([sum(s["df_w"] * s["rel_ls"][k] for s in n5_list) / w5 for k in range(4)])
            date_n5_sd.append([sum(s["df_w"] * math.exp(s["ls"][k]) for s in n5_list) / w5 for k in range(4)])

    ests = {mname: sum(date_vals[mname]) / n_dates for mname in ALL_METRICS}

    # Date-cluster bootstrap (B = 1000)
    boot_rng = random.Random(BASE_SEED + 1000 * spec_idx + cohort_idx)
    boot_draws: Dict[str, List[float]] = {mname: [] for mname in ALL_METRICS}
    inv_d = 1.0 / n_dates
    for _ in range(BOOT_DRAWS):
        idxs = [boot_rng.randrange(n_dates) for _ in range(n_dates)]
        for mname in ALL_METRICS:
            dv = date_vals[mname]
            boot_draws[mname].append(sum(dv[i] for i in idxs) * inv_d)

    # Within-stratum position permutation (B_perm = 2000)
    perm_rng = random.Random(BASE_SEED + 100000 + 1000 * spec_idx + cohort_idx)
    shuf = perm_rng.shuffle
    perm_exceed = {mname: 0 for mname in ALL_METRICS}
    abs_obs = {mname: abs(ests[mname]) for mname in ALL_METRICS}

    # Flatten date -> strata structure for hot loop
    compiled_dates: List[Tuple[float, List[Tuple[float, int, int, List[List[float]]]]]] = []
    for d in qual_dates:
        s_list = date_strata[d]
        inv_w = 1.0 / sum(s["df_w"] for s in s_list)
        s_tuples = [(s["df_w"], s["m"], s["n_s"], s["resids"]) for s in s_list]
        compiled_dates.append((inv_w, s_tuples))

    for _ in range(PERM_DRAWS):
        tot_d = {mname: 0.0 for mname in ALL_METRICS}
        for inv_w, s_tuples in compiled_dates:
            dt = 0.0
            do = 0.0
            sp = 0.0
            dto = 0.0
            for df_w, m, n_s, resids in s_tuples:
                cols = [[] for _ in range(m)]
                for vec in resids:
                    tmp = vec[:]
                    shuf(tmp)
                    for k in range(m):
                        cols[k].append(tmp[k])
                ls = _perm_ls_from_columns(cols, n_s, use_mad)
                l_int = sum(ls[1:-1]) / (m - 2)
                sw = _SLOPE_WEIGHTS[m]
                dt += df_w * (ls[-1] - l_int)
                do += df_w * (ls[0] - l_int)
                sp += df_w * sum(w * lv for w, lv in zip(sw, ls))
                dto += df_w * (ls[-1] - ls[0])
            tot_d["delta_term"] += dt * inv_w
            tot_d["delta_open"] += do * inv_w
            tot_d["slope_pos"] += sp * inv_w
            tot_d["delta_term_open"] += dto * inv_w
        for mname in ALL_METRICS:
            if abs(tot_d[mname] * inv_d) >= abs_obs[mname] - 1e-15:
                perm_exceed[mname] += 1

    metrics_out: Dict[str, Any] = {}
    for mname in ALL_METRICS:
        dv = date_vals[mname]
        est = ests[mname]
        med = linear_quantile(sorted(dv), 0.5)
        n_pos = sum(1 for v in dv if v > 0.0)
        draws = sorted(boot_draws[mname])
        ci_lo = linear_quantile(draws, 0.025)
        ci_hi = linear_quantile(draws, 0.975)
        b_mean = sum(draws) / BOOT_DRAWS
        b_se = math.sqrt(sum((x - b_mean) ** 2 for x in draws) / (BOOT_DRAWS - 1)) if n_dates >= 2 else 0.0
        p_perm = (1 + perm_exceed[mname]) / (PERM_DRAWS + 1)

        if n_dates >= 2:
            total_s = sum(dv)
            lodo_vals = [(d, (total_s - v) / (n_dates - 1)) for d, v in zip(qual_dates, dv)]
            lodo_min = min(val for _, val in lodo_vals)
            lodo_max = max(val for _, val in lodo_vals)
            same_sign = all((val > 0.0) == (est > 0.0) for _, val in lodo_vals) if est != 0.0 else False
            if est >= 0.0:
                top_d, top_val = min(lodo_vals, key=lambda item: item[1])
            else:
                top_d, top_val = max(lodo_vals, key=lambda item: item[1])
        else:
            lodo_min = lodo_max = same_sign = top_d = top_val = None

        metrics_out[mname] = {
            "equal_date_mean": est,
            "median_date": med,
            "pooled_df_weighted": pooled_num[mname] / pooled_den,
            "n_positive_dates": n_pos,
            "frac_positive_dates": n_pos / n_dates,
            "boot_ci_low": ci_lo,
            "boot_ci_high": ci_hi,
            "boot_se": b_se,
            "p_perm": p_perm,
            "lodo_min": lodo_min,
            "lodo_max": lodo_max,
            "lodo_same_sign": same_sign,
            "lodo_top_leverage_date": top_d,
            "lodo_top_leverage_val": top_val,
            "classification": classify_cohort(est, ci_lo, ci_hi, p_perm, n_dates),
        }

    profile_positions = {
        "rel_open": sum(date_rel_open) / n_dates,
        "rel_interior": sum(date_rel_int) / n_dates,
        "rel_terminal": sum(date_rel_term) / n_dates,
    }
    n5_profile = None
    if date_n5_rel:
        nn5 = len(date_n5_rel)
        n5_profile = {
            "qual_dates": nn5,
            "rel_log_sd": [sum(row[k] for row in date_n5_rel) / nn5 for k in range(4)],
            "mean_sd": [sum(row[k] for row in date_n5_sd) / nn5 for k in range(4)],
        }

    return {
        "n_codas": len(rows),
        "n_all_dates": len(all_dates),
        "n_qualifying_dates": n_dates,
        "n_qualifying_strata": total_qual_strata,
        "n_qualifying_codas": total_qual_codas,
        "metrics": metrics_out,
        "profile_positions": profile_positions,
        "n5_profile": n5_profile,
    }


def meta_analyze_pairs(items: Sequence[Tuple[str, float, float]]) -> Dict[str, Any]:
    """DerSimonian-Laird RE + HKSJ safer interval + prediction interval across (name, est, se)."""
    k = len(items)
    if k == 0:
        return {"k": 0}
    if k == 1:
        name, est, se = items[0]
        lo = est - Z_95 * se
        hi = est + Z_95 * se
        z = est / se if se > 0 else 0.0
        p = math.erfc(abs(z) / math.sqrt(2.0)) if se > 0 else 1.0
        return {
            "k": 1,
            "df": 0,
            "re_mean": est,
            "re_se": se,
            "re_ci_low": lo,
            "re_ci_high": hi,
            "re_z": z,
            "re_p": p,
            "fe_mean": est,
            "fe_se": se,
            "cochran_q": 0.0,
            "i2_pct": 0.0,
            "tau2": 0.0,
            "q_hk": 1.0,
            "hk_se": se,
            "hk_ci_low": None,
            "hk_ci_high": None,
            "hk_p": None,
            "pred_ci_low": None,
            "pred_ci_high": None,
            "re_weights_pct": {name: 100.0},
            "equal_cohort_mean": est,
            "equal_cohort_sd": 0.0,
        }

    vs = [se * se for _, _, se in items]
    ws = [1.0 / v for v in vs]
    sum_w = sum(ws)
    sum_w2 = sum(w * w for w in ws)
    fe_mean = sum(w * est for w, (_, est, _) in zip(ws, items)) / sum_w
    fe_se = math.sqrt(1.0 / sum_w)
    q = sum(w * (est - fe_mean) ** 2 for w, (_, est, _) in zip(ws, items))
    df = k - 1
    i2 = max(0.0, (q - df) / q) * 100.0 if q > 0.0 else 0.0
    c_den = sum_w - (sum_w2 / sum_w)
    tau2 = max(0.0, (q - df) / c_den) if c_den > 0.0 else 0.0

    w_re = [1.0 / (v + tau2) for v in vs]
    sum_wre = sum(w_re)
    re_mean = sum(w * est for w, (_, est, _) in zip(w_re, items)) / sum_wre
    re_se = math.sqrt(1.0 / sum_wre)
    re_ci_low = re_mean - Z_95 * re_se
    re_ci_high = re_mean + Z_95 * re_se
    re_z = re_mean / re_se
    re_p = math.erfc(abs(re_z) / math.sqrt(2.0))

    # Hartung-Knapp-Sidik-Jonkman with floor q_hk >= 1.0
    q_hk_raw = sum(w * (est - re_mean) ** 2 for w, (_, est, _) in zip(w_re, items)) / df
    q_hk = max(1.0, q_hk_raw)
    hk_se = math.sqrt(q_hk) * re_se
    t_crit_hk = student_t_crit_975(df)
    hk_ci_low = re_mean - t_crit_hk * hk_se
    hk_ci_high = re_mean + t_crit_hk * hk_se
    hk_t = abs(re_mean / hk_se) if hk_se > 0 else 0.0
    hk_p = student_t_two_sided_p(hk_t, df)

    pred_lo = pred_hi = None
    if k >= 3:
        t_crit_pi = student_t_crit_975(k - 2)
        pi_half = t_crit_pi * math.sqrt(tau2 + re_se * re_se)
        pred_lo = re_mean - pi_half
        pred_hi = re_mean + pi_half

    ests_only = [est for _, est, _ in items]
    eq_mean = sum(ests_only) / k
    eq_sd = math.sqrt(sum((e - eq_mean) ** 2 for e in ests_only) / df)

    return {
        "k": k,
        "df": df,
        "re_mean": re_mean,
        "re_se": re_se,
        "re_ci_low": re_ci_low,
        "re_ci_high": re_ci_high,
        "re_z": re_z,
        "re_p": re_p,
        "fe_mean": fe_mean,
        "fe_se": fe_se,
        "cochran_q": q,
        "i2_pct": i2,
        "tau2": tau2,
        "q_hk_raw": q_hk_raw,
        "q_hk": q_hk,
        "hk_se": hk_se,
        "hk_ci_low": hk_ci_low,
        "hk_ci_high": hk_ci_high,
        "hk_p": hk_p,
        "pred_ci_low": pred_lo,
        "pred_ci_high": pred_hi,
        "re_weights_pct": {name: 100.0 * w / sum_wre for (name, _, _), w in zip(items, w_re)},
        "equal_cohort_mean": eq_mean,
        "equal_cohort_sd": eq_sd,
    }


def rollup_cohorts(cohorts_dict: Dict[str, Any], cohort_names: Sequence[str] = PRIMARY_12) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for mname in ALL_METRICS:
        pairs: List[Tuple[str, float, float]] = []
        n_pos_sign = 0
        n_neg_sign = 0
        n_pos_sig = 0
        n_neg_sig = 0
        n_null = 0
        n_under = 0

        for cname in cohort_names:
            c = cohorts_dict[cname]
            mc = c["metrics"][mname]
            est = mc["equal_date_mean"]
            se = mc["boot_se"]
            n_dates = c["n_qualifying_dates"]
            cls = mc["classification"]
            if cls == "POS_GRADIENT":
                n_pos_sig += 1
            elif cls == "NEG_GRADIENT":
                n_neg_sig += 1
            elif cls == "NULL":
                n_null += 1
            else:
                n_under += 1

            if est is not None:
                if est > 0.0:
                    n_pos_sign += 1
                elif est < 0.0:
                    n_neg_sign += 1
            if n_dates >= 2 and est is not None and se is not None and se > 0.0:
                pairs.append((cname, est, se))

        meta = meta_analyze_pairs(pairs)

        # Grouping sensitivities (6-group combining S02 clans; 4-group combining S02, S782M, S01)
        pair_map = {n: (e, s) for n, e, s in pairs}

        def combine_prefix(prefix: str, label: str) -> Optional[Tuple[str, float, float]]:
            sub = [(n, e, s) for n, e, s in pairs if n.startswith(prefix)]
            if not sub:
                return None
            if len(sub) == 1:
                return (label, sub[0][1], sub[0][2])
            mm = meta_analyze_pairs(sub)
            return (label, mm["re_mean"], mm["re_se"])

        groups_6: List[Tuple[str, float, float]] = []
        s02_comb = combine_prefix("S02_", "S02")
        if s02_comb:
            groups_6.append(s02_comb)
        for cname in ("S782M_BAL", "S782M_HEL", "S01_EC1", "S01_EC2", "S03_GAL"):
            if cname in pair_map:
                groups_6.append((cname, pair_map[cname][0], pair_map[cname][1]))

        groups_4: List[Tuple[str, float, float]] = []
        for pfx, lbl in (("S02_", "S02"), ("S782M_", "S782M"), ("S01_", "S01"), ("S03_", "S03")):
            cb = combine_prefix(pfx, lbl)
            if cb:
                groups_4.append(cb)

        meta_6 = meta_analyze_pairs(groups_6)
        meta_4 = meta_analyze_pairs(groups_4)

        # LOCO across eligible cohorts in `pairs`
        loco: Dict[str, Any] = {}
        for omit_idx, (omit_name, _, _) in enumerate(pairs):
            rem = [p for j, p in enumerate(pairs) if j != omit_idx]
            loco[omit_name] = meta_analyze_pairs(rem)

        loco_means = [v["re_mean"] for v in loco.values() if v.get("re_mean") is not None]
        loco_all_gt_0 = bool(loco) and all(v["re_ci_low"] > 0.0 for v in loco.values())
        loco_all_lt_0 = bool(loco) and all(v["re_ci_high"] < 0.0 for v in loco.values())
        loco_hk_all_gt_0 = bool(loco) and all(v["hk_ci_low"] is not None and v["hk_ci_low"] > 0.0 for v in loco.values())
        loco_hk_all_lt_0 = bool(loco) and all(v["hk_ci_high"] is not None and v["hk_ci_high"] < 0.0 for v in loco.values())

        out[mname] = {
            "meta": meta,
            "meta_6_groups": meta_6,
            "meta_4_groups": meta_4,
            "n_pos_sign": n_pos_sign,
            "n_neg_sign": n_neg_sign,
            "n_pos_sig": n_pos_sig,
            "n_neg_sig": n_neg_sig,
            "n_null": n_null,
            "n_underpowered": n_under,
            "loco": loco,
            "loco_re_mean_min": min(loco_means) if loco_means else None,
            "loco_re_mean_max": max(loco_means) if loco_means else None,
            "loco_all_ci_gt_0": loco_all_gt_0,
            "loco_all_ci_lt_0": loco_all_lt_0,
            "loco_hk_all_ci_gt_0": loco_hk_all_gt_0,
            "loco_hk_all_ci_lt_0": loco_hk_all_lt_0,
        }
    return out


def evaluate_verdict(
    prim_rollup: Dict[str, Any],
    sensitivities: Dict[str, Any],
    s19a_focal: Dict[str, Any],
) -> Tuple[str, str, Dict[str, Any]]:
    gates: Dict[str, Any] = {}
    any_pass = False

    for mname in PRIMARY_METRICS:
        pr = prim_rollup[mname]
        pm = pr["meta"]
        fg_m = sensitivities["s02_fine_grid"]["rollup_12"][mname]["meta"]
        p93_m = sensitivities["s02_post1993"]["rollup_12"][mname]["meta"]
        omit_m = sensitivities["s02_reg_omit_20000409"]["rollup_12"][mname]["meta"]
        mad_m = sensitivities["mad_robust"]["rollup_12"][mname]["meta"]
        ms10_m = sensitivities["min_stratum_10"]["rollup_12"][mname]["meta"]
        s19_cls = s19a_focal["metrics"][mname]["classification"]

        gates[mname] = {}
        for dir_name, sign in (("pos", 1), ("neg", -1)):
            if sign > 0:
                g1_dl_hksj = (
                    pm["re_mean"] > 0.0
                    and pm["re_ci_low"] > 0.0
                    and pm["re_p"] < ALPHA_BONFERRONI
                    and pm["hk_ci_low"] is not None
                    and pm["hk_ci_low"] > 0.0
                )
                g2_loco = bool(pr["loco_all_ci_gt_0"] and len(pr["loco"]) == 12)
                g3_cohorts = pr["n_pos_sign"] >= 8 and pr["n_pos_sig"] >= 5
                g4_s02_guards = fg_m["re_ci_low"] > 0.0 and p93_m["re_ci_low"] > 0.0
                g5_other_guards = omit_m["re_ci_low"] > 0.0 and mad_m["re_ci_low"] > 0.0 and ms10_m["re_ci_low"] > 0.0
                g6_s19a = s19_cls != "NEG_GRADIENT"
            else:
                g1_dl_hksj = (
                    pm["re_mean"] < 0.0
                    and pm["re_ci_high"] < 0.0
                    and pm["re_p"] < ALPHA_BONFERRONI
                    and pm["hk_ci_high"] is not None
                    and pm["hk_ci_high"] < 0.0
                )
                g2_loco = bool(pr["loco_all_ci_lt_0"] and len(pr["loco"]) == 12)
                g3_cohorts = pr["n_neg_sign"] >= 8 and pr["n_neg_sig"] >= 5
                g4_s02_guards = fg_m["re_ci_high"] < 0.0 and p93_m["re_ci_high"] < 0.0
                g5_other_guards = omit_m["re_ci_high"] < 0.0 and mad_m["re_ci_high"] < 0.0 and ms10_m["re_ci_high"] < 0.0
                g6_s19a = s19_cls != "POS_GRADIENT"

            passed = g1_dl_hksj and g2_loco and g3_cohorts and g4_s02_guards and g5_other_guards and g6_s19a
            if passed:
                any_pass = True
            gates[mname][dir_name] = {
                "g1_dl_bonf_and_hksj": g1_dl_hksj,
                "g2_loco_12_of_12": g2_loco,
                "g3_cohorts_8_sign_5_sig": g3_cohorts,
                "g4_s02_fine_and_post1993": g4_s02_guards,
                "g5_omit_mad_min10": g5_other_guards,
                "g6_s19a_not_opposite": g6_s19a,
                "passed": passed,
            }

    if any_pass:
        return "CONSISTENT_GRADIENT", "theories/current/coda-gap-variance-profile.md", gates
    return "HETEROGENEOUS_OR_NULL", "theories/failed/coda-gap-variance-profile.md", gates


_FORK_JOBS: Dict[Tuple[str, str], Tuple[List[Dict[str, Any]], int, int, int, bool]] = {}


def _run_fork_job(job_key: Tuple[str, str]) -> Tuple[Tuple[str, str], Dict[str, Any]]:
    rows, cidx, spec_idx, min_stratum, use_mad = _FORK_JOBS[job_key]
    res = score_cohort(rows, cidx, spec_idx=spec_idx, min_stratum=min_stratum, use_mad=use_mad)
    _, cname = job_key
    src_id, label = COHORT_META[cname]
    res["source_id"] = src_id
    res["label"] = label
    if job_key[0] == "s19a_drop_both":
        res["label"] = "Dominica focal annotation (drop both dual-focal)"
    return job_key, res


def run_analysis(inputs_dir: pathlib.Path, pairs_path: pathlib.Path) -> Dict[str, Any]:
    loaded = load_all_cohorts(inputs_dir, pairs_path)
    cohort_rows = loaded["cohort_rows"]

    jobs: Dict[Tuple[str, str], Tuple[List[Dict[str, Any]], int, int, int, bool]] = {}
    for cidx, cname in enumerate(CANONICAL_COHORTS):
        jobs[("primary", cname)] = (cohort_rows[cname], cidx, 0, MIN_STRATUM_PRIMARY, False)
        jobs[("mad_robust", cname)] = (cohort_rows[cname], cidx, 4, MIN_STRATUM_PRIMARY, True)
        jobs[("min_stratum_10", cname)] = (cohort_rows[cname], cidx, 5, MIN_STRATUM_10, False)
    for cidx, cname in enumerate(PRIMARY_12[:7]):
        jobs[("s02_fine_grid", cname)] = ([r for r in cohort_rows[cname] if not r["coarse"]], cidx, 1, MIN_STRATUM_PRIMARY, False)
        jobs[("s02_post1993", cname)] = ([r for r in cohort_rows[cname] if r["date"] >= "1994-01-01"], cidx, 2, MIN_STRATUM_PRIMARY, False)
    jobs[("s02_reg_omit_20000409", "S02_REG")] = (
        [r for r in cohort_rows["S02_REG"] if r["date"] != "2000-04-09"], 0, 3, MIN_STRATUM_PRIMARY, False
    )
    jobs[("s19a_drop_both", "S19A_FOCAL")] = (
        loaded["s19a_drop_both_rows"], 12, 6, MIN_STRATUM_PRIMARY, False
    )

    ordered_keys = sorted(jobs.keys(), key=lambda k: len(jobs[k][0]), reverse=True)
    _FORK_JOBS.clear()
    _FORK_JOBS.update(jobs)
    results_map: Dict[Tuple[str, str], Dict[str, Any]] = {}
    workers = min(4, os.cpu_count() or 1)
    if workers > 1 and "fork" in multiprocessing.get_all_start_methods():
        ctx = multiprocessing.get_context("fork")
        with concurrent.futures.ProcessPoolExecutor(max_workers=workers, mp_context=ctx) as ex:
            for k, res in ex.map(_run_fork_job, ordered_keys):
                results_map[k] = res
    else:
        for k in ordered_keys:
            _, res = _run_fork_job(k)
            results_map[k] = res
    _FORK_JOBS.clear()

    # Primary (spec_idx = 0)
    prim_cohorts: Dict[str, Any] = {cname: results_map[("primary", cname)] for cname in CANONICAL_COHORTS}
    prim_rollup = rollup_cohorts(prim_cohorts, PRIMARY_12)

    # Sensitivity 1: S02_FINE_GRID (spec_idx = 1)
    fg_cohorts = dict(prim_cohorts)
    for cname in PRIMARY_12[:7]:
        fg_cohorts[cname] = results_map[("s02_fine_grid", cname)]
    fg_rollup = rollup_cohorts(fg_cohorts, PRIMARY_12)

    # Sensitivity 2: S02_POST1993 (spec_idx = 2)
    p93_cohorts = dict(prim_cohorts)
    for cname in PRIMARY_12[:7]:
        p93_cohorts[cname] = results_map[("s02_post1993", cname)]
    p93_rollup = rollup_cohorts(p93_cohorts, PRIMARY_12)

    # Sensitivity 3: S02_REG_OMIT_20000409 (spec_idx = 3)
    omit_cohorts = dict(prim_cohorts)
    reg_res = results_map[("s02_reg_omit_20000409", "S02_REG")]
    omit_cohorts["S02_REG"] = reg_res
    omit_rollup = rollup_cohorts(omit_cohorts, PRIMARY_12)

    # Sensitivity 4: MAD_ROBUST (spec_idx = 4)
    mad_cohorts: Dict[str, Any] = {cname: results_map[("mad_robust", cname)] for cname in CANONICAL_COHORTS}
    mad_rollup = rollup_cohorts(mad_cohorts, PRIMARY_12)

    # Sensitivity 5: MIN_STRATUM_10 (spec_idx = 5)
    ms10_cohorts: Dict[str, Any] = {cname: results_map[("min_stratum_10", cname)] for cname in CANONICAL_COHORTS}
    ms10_rollup = rollup_cohorts(ms10_cohorts, PRIMARY_12)

    # Sensitivity 6: S19A_FOCAL_DROP_BOTH (spec_idx = 6)
    s19_both = results_map[("s19a_drop_both", "S19A_FOCAL")]

    sensitivities = {
        "s02_fine_grid": {
            "s02_cohorts": {c: fg_cohorts[c] for c in PRIMARY_12[:7]},
            "rollup_12": fg_rollup,
        },
        "s02_post1993": {
            "s02_cohorts": {c: p93_cohorts[c] for c in PRIMARY_12[:7]},
            "rollup_12": p93_rollup,
        },
        "s02_reg_omit_20000409": {
            "s02_reg": reg_res,
            "rollup_12": omit_rollup,
        },
        "mad_robust": {
            "cohorts": mad_cohorts,
            "rollup_12": mad_rollup,
        },
        "min_stratum_10": {
            "cohorts": ms10_cohorts,
            "rollup_12": ms10_rollup,
        },
        "s19a_focal_drop_both": s19_both,
    }

    verdict, destination, gates = evaluate_verdict(prim_rollup, sensitivities, prim_cohorts["S19A_FOCAL"])

    p12_codas = sum(prim_cohorts[c]["n_codas"] for c in PRIMARY_12)
    p12_qual_codas = sum(prim_cohorts[c]["n_qualifying_codas"] for c in PRIMARY_12)
    p12_qual_strata = sum(prim_cohorts[c]["n_qualifying_strata"] for c in PRIMARY_12)
    p12_qual_dates = sum(prim_cohorts[c]["n_qualifying_dates"] for c in PRIMARY_12)

    return {
        "experiment": "coda-gap-variance-profile",
        "frozen_plan_commit": FROZEN_PLAN_COMMIT,
        "parameters": {
            "min_n": MIN_N,
            "max_n": MAX_N,
            "min_ici": MIN_ICI,
            "min_stratum_primary": MIN_STRATUM_PRIMARY,
            "min_stratum_10": MIN_STRATUM_10,
            "eps_sd": EPS_SD,
            "mad_scale": MAD_SCALE,
            "boot_draws": BOOT_DRAWS,
            "perm_draws": PERM_DRAWS,
            "base_seed": BASE_SEED,
            "sw106a_cutoff_s": SW106A_CUTOFF_S,
            "t3340_excluded_codanums_count": len(T3340_SECOND_CODANUMS),
            "alpha_bonferroni": ALPHA_BONFERRONI,
        },
        "checksums": loaded["checksums"],
        "dataset_stats": loaded["dataset_stats"],
        "counts": {
            "primary_12_unique_codas": p12_codas,
            "primary_12_qualifying_codas": p12_qual_codas,
            "primary_12_qualifying_strata": p12_qual_strata,
            "primary_12_qualifying_cohort_dates": p12_qual_dates,
            "all_13_unique_codas": p12_codas + prim_cohorts["S19A_FOCAL"]["n_codas"],
        },
        "primary": {
            "cohorts": prim_cohorts,
            "rollup_12": prim_rollup,
        },
        "sensitivities": sensitivities,
        "verdict_gates": gates,
        "verdict": verdict,
        "destination": destination,
    }


def write_inputs_sha256(out_path: pathlib.Path, checksums: Dict[str, str]) -> None:
    lines = []
    for src_id, rel in REL_PATHS.items():
        rel_str = "/".join(rel)
        lines.append(f"{checksums[src_id]}  {rel_str}")
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def run_self_test() -> None:
    # 1. Student-t quantile checks against exact reference table for df = 1..11
    ref_t975 = {
        1: 12.706204736,
        2: 4.302652730,
        3: 3.182446305,
        4: 2.776445105,
        5: 2.570581836,
        6: 2.446911851,
        7: 2.364624252,
        8: 2.306004135,
        9: 2.262157163,
        10: 2.228138852,
        11: 2.200985160,
    }
    for df, expected in ref_t975.items():
        got = student_t_crit_975(df)
        assert abs(got - expected) < 1e-8, f"t_crit_975({df}) = {got}, expected {expected}"

    # 2. Contrasts & zero-safe log-SD invariance on synthetic strata
    # Constant variance across all positions => all contrasts identically 0
    const_vecs = [
        (0.0, 0.0, 0.0, 0.0),
        (0.1, 0.1, 0.1, 0.1),
        (-0.1, -0.1, -0.1, -0.1),
        (0.2, 0.2, 0.2, 0.2),
        (-0.2, -0.2, -0.2, -0.2),
    ]
    ls_const, res_const = stratum_log_dispersions(const_vecs, 4, use_mad=False)
    c_const = contrasts_from_ls(ls_const)
    for k, v in c_const.items():
        assert abs(v) < 1e-12, f"Expected 0 for {k}, got {v}"
    assert len(res_const) == 5 and all(abs(sum(r[j] for r in res_const)) < 1e-12 for j in range(4))

    # Larger terminal jitter => delta_term > 0, slope_pos > 0, delta_open < 0 (if interior > open? here open==int)
    term_rows = []
    for d in ("2025-01-01", "2025-01-02", "2025-01-03", "2025-01-04", "2025-01-05", "2025-01-06"):
        for idx in range(10):
            base = (idx - 4.5) * 0.02
            icis = (0.30 * math.exp(base), 0.30 * math.exp(base), 0.30 * math.exp(base), 0.30 * math.exp(5.0 * base))
            term_rows.append({
                "line": idx + 2,
                "date": d,
                "coda_type": "5R",
                "n": 5,
                "log_icis": tuple(math.log(x) for x in icis),
                "coarse": False,
            })
    sc = score_cohort(term_rows, 0, 0, min_stratum=5, use_mad=False)
    assert sc["n_qualifying_dates"] == 6
    assert sc["metrics"]["delta_term"]["equal_date_mean"] > 1.0
    assert sc["metrics"]["slope_pos"]["equal_date_mean"] > 1.0
    assert abs(sc["metrics"]["delta_open"]["equal_date_mean"]) < 1e-9

    # 3. DerSimonian-Laird & HKSJ sanity check
    pairs = [(f"C{i}", 0.5 + 0.05 * (i % 3), 0.1) for i in range(12)]
    ma = meta_analyze_pairs(pairs)
    assert ma["k"] == 12
    assert ma["re_ci_low"] > 0.0 and ma["hk_ci_low"] > 0.0
    assert ma["hk_ci_high"] - ma["hk_ci_low"] >= ma["re_ci_high"] - ma["re_ci_low"]

    # 4. T-3340 list cardinality
    assert len(T3340_SECOND_CODANUMS) == 33, f"Expected 33 T-3340 IDs, got {len(T3340_SECOND_CODANUMS)}"
    print("SELF-TEST PASS")


def main() -> int:
    parser = argparse.ArgumentParser(description="Score within-coda log-ICI variance profile across positions.")
    parser.add_argument("--self-test", action="store_true", help="Run synthetic self-tests and exit.")
    parser.add_argument("--data-dir", type=pathlib.Path, default=None, help="Directory containing S01, S02, S03, S19A, S782M.")
    parser.add_argument("--inputs-dir", type=pathlib.Path, default=None, help="Alias for --data-dir.")
    parser.add_argument(
        "--out",
        type=pathlib.Path,
        default=pathlib.Path(__file__).resolve().parent / "results.json",
        help="Output JSON path.",
    )
    args = parser.parse_args()

    if args.self_test:
        run_self_test()
        return 0

    data_dir = args.data_dir or args.inputs_dir
    if data_dir is None:
        parser.error("--data-dir is required unless --self-test is passed")
    data_dir = data_dir.expanduser().resolve()
    exp_dir = pathlib.Path(__file__).resolve().parent
    pairs_path = exp_dir.parents[1] / "tools" / "coda-pairs.csv"

    results = run_analysis(data_dir, pairs_path)
    args.out.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    write_inputs_sha256(exp_dir / "inputs.sha256", results["checksums"])

    print(f"VERDICT: {results['verdict']} -> {results['destination']}")
    print(f"COUNTS: primary_12={results['counts']['primary_12_unique_codas']:,} codas, all_13={results['counts']['all_13_unique_codas']:,} codas")
    for mname in PRIMARY_METRICS:
        rm = results["primary"]["rollup_12"][mname]["meta"]
        print(
            f"RE_12[{mname}]: mu={rm['re_mean']:+.5f} DL=[{rm['re_ci_low']:+.5f}, {rm['re_ci_high']:+.5f}] "
            f"p_RE={rm['re_p']:.3e} HKSJ=[{rm['hk_ci_low']:+.5f}, {rm['hk_ci_high']:+.5f}] p_HK={rm['hk_p']:.3e} "
            f"Q={rm['cochran_q']:.2f} I2={rm['i2_pct']:.1f}%"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
