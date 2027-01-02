#!/usr/bin/env python3
"""Score within-coda log-ICI quadratic curvature across click positions (5 <= n <= 10).

Stdlib-only (Python 3.11+) implementation of experiments/coda-interval-curvature/plan.md.
Usage:
    python3 -I experiments/coda-interval-curvature/score.py --self-test
    python3 -I experiments/coda-interval-curvature/score.py --data-dir "$D"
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
from typing import Any, Dict, List, Optional, Sequence, Tuple

FROZEN_PLAN_COMMIT = "b3bca8492b5f87a618cd9fb0fb503f803cd1d4b5"
BASE_SEED = 20270102
B_BOOT = 2000
B_FLIP = 10000
EXACT_SIGN_FLIP_MAX_DATES = 16
MIN_N = 5
MAX_N = 10
MIN_ICI = 0.015
Z_95 = 1.959963984540054
SW106A_CUTOFF_S = 30625.0
COARSE_FROM = "1992-06-01"
COARSE_TO = "1993-04-30"
COARSE_GRID_S = 0.005
COARSE_SLACK_S = 0.000051
NON_REG_RATIO = 1.3
DOMINANT_S02_REG_DATE = "2000-04-09"

EXPECTED_SHA256 = {
    "S02": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
    "S782M": "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
    "S01": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "S03": "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d",
    "S19A": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
}
EXPECTED_PAIRS_SHA256 = "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"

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
COHORT_INDEX = {name: idx for idx, name in enumerate(CANONICAL_COHORTS)}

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
    "S19A_FOCAL": ("S19A", "Dominica focal (overlaps S01)"),
}

S02_CLANS = frozenset({"REG", "SH", "FP", "PALI", "PO", "RI", "SI"})
S782M_LOCS = frozenset({"BAL", "HEL"})
S01_CLANS = frozenset({"EC1", "EC2"})
BAD_LABELS = frozenset({"", "na", "#n/a", "unk", "noise", "-noise", "i"})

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

# All 33 second copies listed by T-3340 (SOURCES.md under S782M)
T3340_SECOND_CODANUMS = frozenset(
    list(range(135, 149))
    + [278, 279, 1029, 1030]
    + list(range(1032, 1039))
    + [2976, 3090, 3091, 3092, 3095, 3096, 5917, 6101]
)

SPEC_INDEX = {
    ("primary", "full"): 0,
    ("primary", "interior"): 1,
    ("s02_fine_grid", "full"): 2,
    ("s02_fine_grid", "interior"): 3,
    ("s02_post1993", "full"): 4,
    ("s02_post1993", "interior"): 5,
    ("s02_reg_omit_2000_04_09", "full"): 6,
    ("s02_reg_omit_2000_04_09", "interior"): 7,
    ("regular_only", "full"): 8,
    ("regular_only", "interior"): 9,
    ("non_regular_only", "full"): 10,
    ("non_regular_only", "interior"): 11,
    ("n_ge_6", "full"): 12,
    ("n_ge_6", "interior"): 13,
    ("s19a_focal_drop_both", "full"): 14,
    ("s19a_focal_drop_both", "interior"): 15,
}


def repo_root() -> pathlib.Path:
    return pathlib.Path(__file__).resolve().parents[2]


def exp_dir() -> pathlib.Path:
    return pathlib.Path(__file__).resolve().parent


def default_data_dir() -> pathlib.Path:
    env = os.environ.get("WHALES_DATA_DIR")
    if env:
        return pathlib.Path(env)
    return pathlib.Path.home() / "whales2human-inputs"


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


def is_non_regular(icis: Sequence[float]) -> bool:
    return (max(icis) / min(icis)) >= NON_REG_RATIO


def _quadratic_weights(length: int) -> Tuple[float, ...]:
    if length < 3:
        raise ValueError(f"Need at least 3 gaps for quadratic curvature, got {length}")
    half = (length + 1) / 2.0
    scale = 2.0 / (length - 1)
    ts2 = [(scale * ((k + 1) - half)) ** 2 for k in range(length)]
    mean_ts2 = sum(ts2) / length
    qs = [v - mean_ts2 for v in ts2]
    denom = sum(q * q for q in qs)
    return tuple(q / denom for q in qs)


_WEIGHTS_CACHE = {L: _quadratic_weights(L) for L in range(3, 10)}


def orthogonal_quadratic_curvature(log_icis: Sequence[float]) -> float:
    weights = _WEIGHTS_CACHE[len(log_icis)]
    mean_y = sum(log_icis) / len(log_icis)
    return sum(w * (y - mean_y) for w, y in zip(weights, log_icis))


def compute_curvatures(icis: Sequence[float]) -> Tuple[float, float]:
    log_icis = [math.log(g) for g in icis]
    k_full = orthogonal_quadratic_curvature(log_icis)
    k_int = orthogonal_quadratic_curvature(log_icis[:-1])
    return k_full, k_int


def linear_quantile(sorted_vals: Sequence[float], q: float) -> float:
    n = len(sorted_vals)
    pos = q * (n - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return sorted_vals[lo]
    frac = pos - lo
    return sorted_vals[lo] * (1.0 - frac) + sorted_vals[hi] * frac


# ---- Pure-stdlib Student-t CDF and quantile (for Hartung-Knapp intervals) ----

def _betacf(a: float, b: float, x: float) -> float:
    max_iter = 200
    eps = 3.0e-15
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


def regularized_incomplete_beta(a: float, b: float, x: float) -> float:
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    log_bt = (
        math.lgamma(a + b)
        - math.lgamma(a)
        - math.lgamma(b)
        + a * math.log(x)
        + b * math.log(1.0 - x)
    )
    bt = math.exp(log_bt)
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1.0 - x) / b


def student_t_two_sided_p(t_val: float, df: int) -> float:
    if df <= 0:
        raise ValueError(f"df must be positive, got {df}")
    if t_val == 0.0:
        return 1.0
    x = df / (df + t_val * t_val)
    return min(1.0, max(0.0, regularized_incomplete_beta(0.5 * df, 0.5, x)))


def student_t_crit_95(df: int) -> float:
    if df <= 0:
        raise ValueError(f"df must be positive, got {df}")
    lo, hi = 1.0, 20.0
    while student_t_two_sided_p(hi, df) > 0.05:
        hi *= 2.0
    for _ in range(80):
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
    if digest != EXPECTED_PAIRS_SHA256:
        raise ValueError(f"SHA-256 mismatch for coda-pairs.csv: got {digest}")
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
            if err is not None or icis is None:
                s02_excl[err or "ici"] += 1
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
            k_full, k_int = compute_curvatures(icis)
            cohort_rows[cohort].append({
                "line": row_line,
                "date": iso_date,
                "n": n,
                "full": k_full,
                "interior": k_int,
                "coarse": coarse,
                "non_regular": is_non_regular(icis),
            })
    dataset_stats["S02"] = {
        "total_rows": s02_total,
        "excluded": dict(sorted(s02_excl.items())),
        "duplicates_collapsed": sum(s02_dups.values()),
        "duplicates_by_cohort": dict(sorted(s02_dups.items())),
        "coarse_step_rows_retained": s02_coarse,
        "retained_unique": sum(len(cohort_rows[f"S02_{c}"]) for c in sorted(S02_CLANS)),
    }

    # 2. S782M (Primary: exclude ALL 33 T-3340 second copies + exact dedup)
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
            codanum = parse_exact_int(row.get("codanum", ""))
            if codanum in T3340_SECOND_CODANUMS:
                s7_excl["t3340_second"] += 1
                continue
            n = parse_exact_int(row.get("nclicks", ""))
            if n is None or n < MIN_N or n > MAX_N:
                s7_excl["nclicks"] += 1
                continue
            icis, err = extract_icis(row, n - 1, 9)
            if err is not None or icis is None:
                s7_excl[err or "ici"] += 1
                continue
            cohort = f"S782M_{loc}"
            rounded = tuple(round(x, 6) for x in icis)
            key = (cohort, iso_date, n, rounded)
            if key in s7_seen:
                s7_dups[cohort] += 1
                continue
            s7_seen.add(key)
            k_full, k_int = compute_curvatures(icis)
            cohort_rows[cohort].append({
                "line": row_line,
                "date": iso_date,
                "n": n,
                "full": k_full,
                "interior": k_int,
                "coarse": False,
                "non_regular": is_non_regular(icis),
            })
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
    s01_eligible: List[Tuple[str, int, str, int, Tuple[float, ...]]] = []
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
            if is_bad_coda_type(row.get("CodaType", "")):
                s01_excl["codatype"] += 1
                continue
            n = parse_exact_int(row.get("nClicks", ""))
            if n is None or n < MIN_N or n > MAX_N:
                s01_excl["nclicks"] += 1
                continue
            icis, err = extract_icis(row, n - 1, 9)
            if err is not None or icis is None:
                s01_excl[err or "ici"] += 1
                continue
            s01_eligible.append((f"S01_{clan}", row_line, iso_date, n, icis))

    s01_eligible_lines = {item[1] for item in s01_eligible}
    s01_pairs_here = [
        p for p in pairs_by_table.get("DominicaCodas", [])
        if p["line"] in s01_eligible_lines and p["other_line"] in s01_eligible_lines
    ]
    s01_drop_pairs = {p["behind"] for p in s01_pairs_here}
    s01_seen = set()
    s01_exact_dups: Dict[str, int] = collections.Counter()
    s01_pair_dups: Dict[str, int] = collections.Counter()
    for cohort, row_line, iso_date, n, icis in s01_eligible:
        if row_line in s01_drop_pairs:
            s01_pair_dups[cohort] += 1
            continue
        rounded = tuple(round(x, 6) for x in icis)
        key = (cohort, iso_date, n, rounded)
        if key in s01_seen:
            s01_exact_dups[cohort] += 1
            continue
        s01_seen.add(key)
        k_full, k_int = compute_curvatures(icis)
        cohort_rows[cohort].append({
            "line": row_line,
            "date": iso_date,
            "n": n,
            "full": k_full,
            "interior": k_int,
            "coarse": False,
            "non_regular": is_non_regular(icis),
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

    # 4. S03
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
            k_full, k_int = compute_curvatures(icis)
            cohort_rows["S03_GAL"].append({
                "line": row_line,
                "date": iso_date,
                "n": n,
                "full": k_full,
                "interior": k_int,
                "coarse": False,
                "non_regular": is_non_regular(icis),
            })
    dataset_stats["S03"] = {
        "total_rows": s03_total,
        "excluded": dict(sorted(s03_excl.items())),
        "duplicates_collapsed": s03_dups,
        "retained_unique": len(cohort_rows["S03_GAL"]),
    }

    # 5. S19A_FOCAL (assert 14 canonical ISO dates + 1-tag-to-1-day bijection)
    with inputs_dir.joinpath(*REL_PATHS["S19A"]).open("r", encoding="utf-8-sig", newline="") as f:
        all_s19_rows = list(enumerate(csv.DictReader(f), 2))

    all_s19_dates = set()
    tag_to_dates: Dict[str, set[str]] = collections.defaultdict(set)
    date_to_tags: Dict[str, set[str]] = collections.defaultdict(set)
    focal_lines_all = set()
    for row_line, row in all_s19_rows:
        iso_date = parse_dmy_date(row.get("Date", ""), allow_hebrew=True)
        if iso_date is None:
            raise ValueError(f"S19A line {row_line} failed date normalization: {row.get('Date')!r}")
        tag = row.get("Tag", "").strip()
        if not tag:
            raise ValueError(f"S19A line {row_line} missing Tag")
        all_s19_dates.add(iso_date)
        tag_prefix = tag[:-1]
        tag_to_dates[tag_prefix].add(iso_date)
        date_to_tags[iso_date].add(tag_prefix)
        foc = parse_finite_float(row.get("Focal", ""))
        if foc is not None and foc == 1.0:
            focal_lines_all.add(row_line)

    if len(all_s19_dates) != 14 or any(len(v) != 1 for v in tag_to_dates.values()) or any(len(v) != 1 for v in date_to_tags.values()):
        raise ValueError(f"S19A 1-tag-to-1-day canonical 14-date assertion failed: {len(all_s19_dates)} dates")

    total_dual_focal_pairs_all_n = sum(
        1 for p in pairs_by_table.get("S19A", [])
        if p["line"] in focal_lines_all and p["other_line"] in focal_lines_all
    )

    s19_excl: Dict[str, int] = collections.Counter()
    s19_total = len(all_s19_rows)
    s19_eligible: List[Tuple[int, str, int, Tuple[float, ...]]] = []
    s19_focal_dates_after_tagoff = set()
    for row_line, row in all_s19_rows:
        foc = parse_finite_float(row.get("Focal", ""))
        if foc is None or foc != 1.0:
            s19_excl["non_focal"] += 1
            continue
        iso_date = parse_dmy_date(row.get("Date", ""), allow_hebrew=True)
        assert iso_date is not None
        tag = row.get("Tag", "").strip()
        tsto = parse_finite_float(row.get("TsTo", ""))
        if tsto is None:
            s19_excl["tsto"] += 1
            continue
        if tag == "sw106a" and tsto >= SW106A_CUTOFF_S:
            s19_excl["sw106a_tag_off"] += 1
            continue
        s19_focal_dates_after_tagoff.add(iso_date)
        if is_bad_coda_type(row.get("guy_coda_type", "")):
            s19_excl["codatype"] += 1
            continue
        n = parse_exact_int(row.get("nClicks", ""))
        if n is None or n < MIN_N or n > MAX_N:
            s19_excl["nclicks"] += 1
            continue
        icis, err = extract_icis(row, n - 1, 40)
        if err is not None or icis is None:
            s19_excl[err or "ici"] += 1
            continue
        s19_eligible.append((row_line, iso_date, n, icis))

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
    for row_line, iso_date, n, icis in s19_eligible:
        if row_line in s19_drop_once:
            s19_pair_once += 1
            continue
        rounded = tuple(round(x, 6) for x in icis)
        key = ("S19A_FOCAL", iso_date, n, rounded)
        if key in s19_seen_once:
            s19_exact_once += 1
            continue
        s19_seen_once.add(key)
        k_full, k_int = compute_curvatures(icis)
        cohort_rows["S19A_FOCAL"].append({
            "line": row_line,
            "date": iso_date,
            "n": n,
            "full": k_full,
            "interior": k_int,
            "coarse": False,
            "non_regular": is_non_regular(icis),
        })

    s19_drop_both_rows: List[Dict[str, Any]] = []
    s19_seen_both = set()
    s19_exact_both = 0
    s19_pair_both = 0
    for row_line, iso_date, n, icis in s19_eligible:
        if row_line in s19_drop_both:
            s19_pair_both += 1
            continue
        rounded = tuple(round(x, 6) for x in icis)
        key = ("S19A_FOCAL", iso_date, n, rounded)
        if key in s19_seen_both:
            s19_exact_both += 1
            continue
        s19_seen_both.add(key)
        k_full, k_int = compute_curvatures(icis)
        s19_drop_both_rows.append({
            "line": row_line,
            "date": iso_date,
            "n": n,
            "full": k_full,
            "interior": k_int,
            "coarse": False,
            "non_regular": is_non_regular(icis),
        })

    dataset_stats["S19A"] = {
        "total_rows": s19_total,
        "canonical_iso_dates": len(all_s19_dates),
        "canonical_focal_iso_dates": len(s19_focal_dates_after_tagoff),
        "dual_focal_pairs_all_n": total_dual_focal_pairs_all_n,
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


def score_cohort_endpoint(
    rows: Sequence[Dict[str, Any]],
    endpoint: str,
    cohort_idx: int,
    spec_idx: int,
) -> Dict[str, Any]:
    by_date: Dict[str, List[Tuple[int, float]]] = collections.defaultdict(list)
    for r in rows:
        by_date[r["date"]].append((r["n"], r[endpoint]))

    qual_dates = sorted(by_date.keys())
    n_dates = len(qual_dates)
    date_means: List[float] = []
    date_n_vals: Dict[int, List[float]] = collections.defaultdict(list)
    for d in qual_dates:
        pts = by_date[d]
        date_means.append(sum(v for _n, v in pts) / len(pts))
        by_n_d: Dict[int, List[float]] = collections.defaultdict(list)
        for n_val, v in pts:
            by_n_d[n_val].append(v)
        for n_val, vals in by_n_d.items():
            date_n_vals[n_val].append(sum(vals) / len(vals))

    per_n_summary: Dict[str, Any] = {}
    for n_val in range(MIN_N, MAX_N + 1):
        vals = [r[endpoint] for r in rows if r["n"] == n_val]
        d_vals = date_n_vals.get(n_val, [])
        per_n_summary[str(n_val)] = {
            "count": len(vals),
            "coda_mean": (sum(vals) / len(vals)) if vals else None,
            "equal_date_mean": (sum(d_vals) / len(d_vals)) if d_vals else None,
            "qual_dates_present": len(d_vals),
        }

    if n_dates == 0:
        return {
            "n_codas": 0,
            "n_qualifying_dates": 0,
            "equal_date_mean": None,
            "median_date_mean": None,
            "coda_weighted_mean": None,
            "n_positive_dates": 0,
            "frac_positive_dates": None,
            "boot_ci_low": None,
            "boot_ci_high": None,
            "boot_se": None,
            "p_flip": None,
            "flip_mode": None,
            "lodo_min": None,
            "lodo_max": None,
            "lodo_same_sign": None,
            "lodo_top_leverage_date": None,
            "lodo_top_leverage_mean": None,
            "classification": "UNDERPOWERED",
            "per_n": per_n_summary,
        }

    eq_mean = sum(date_means) / n_dates
    med_mean = linear_quantile(sorted(date_means), 0.5)
    coda_mean = sum(r[endpoint] for r in rows) / len(rows)
    n_pos = sum(1 for m in date_means if m > 0.0)
    frac_pos = n_pos / n_dates

    # Date-cluster bootstrap
    boot_rng = random.Random(BASE_SEED + 1000 * spec_idx + cohort_idx)
    boot_vals: List[float] = []
    for _ in range(B_BOOT):
        s = 0.0
        for _d in range(n_dates):
            s += date_means[boot_rng.randrange(n_dates)]
        boot_vals.append(s / n_dates)
    boot_sorted = sorted(boot_vals)
    ci_low = linear_quantile(boot_sorted, 0.025)
    ci_high = linear_quantile(boot_sorted, 0.975)
    b_mean = sum(boot_vals) / B_BOOT
    boot_se = math.sqrt(sum((v - b_mean) ** 2 for v in boot_vals) / (B_BOOT - 1))

    # Exact or Monte Carlo within-date sign-flip test
    obs_abs_mean = abs(eq_mean)
    if n_dates <= EXACT_SIGN_FLIP_MAX_DATES:
        flip_mode = "exact"
        ge_count = 0
        total_flips = 1 << n_dates
        for mask in range(total_flips):
            s = 0.0
            for j in range(n_dates):
                s += date_means[j] if ((mask >> j) & 1) else -date_means[j]
            if abs(s / n_dates) >= obs_abs_mean - 1e-15:
                ge_count += 1
        p_flip = ge_count / total_flips
    else:
        flip_mode = "mc_10000"
        flip_rng = random.Random(BASE_SEED + 100000 + 1000 * spec_idx + cohort_idx)
        ge_count = 0
        for _ in range(B_FLIP):
            s = 0.0
            for dm in date_means:
                s += dm if flip_rng.getrandbits(1) else -dm
            if abs(s / n_dates) >= obs_abs_mean - 1e-15:
                ge_count += 1
        p_flip = (1 + ge_count) / (B_FLIP + 1)

    # LODO
    if n_dates >= 2:
        total_sum = sum(date_means)
        lodo_pairs = [
            (qual_dates[i], (total_sum - date_means[i]) / (n_dates - 1))
            for i in range(n_dates)
        ]
        lodo_vals = [p[1] for p in lodo_pairs]
        lodo_min = min(lodo_vals)
        lodo_max = max(lodo_vals)
        if eq_mean > 0.0:
            lodo_same_sign = all(v > 0.0 for v in lodo_vals)
            top_date, top_mean = min(lodo_pairs, key=lambda p: (p[1], p[0]))
        elif eq_mean < 0.0:
            lodo_same_sign = all(v < 0.0 for v in lodo_vals)
            top_date, top_mean = max(lodo_pairs, key=lambda p: (p[1], p[0]))
        else:
            lodo_same_sign = False
            top_date, top_mean = lodo_pairs[0]
    else:
        lodo_min = None
        lodo_max = None
        lodo_same_sign = None
        top_date = None
        top_mean = None

    if n_dates < 5:
        cls = "UNDERPOWERED"
    elif eq_mean > 0.0 and ci_low > 0.0 and p_flip < 0.05:
        cls = "U_SHAPED"
    elif eq_mean < 0.0 and ci_high < 0.0 and p_flip < 0.05:
        cls = "INVERTED_U"
    else:
        cls = "NULL"

    return {
        "n_codas": len(rows),
        "n_qualifying_dates": n_dates,
        "equal_date_mean": eq_mean,
        "median_date_mean": med_mean,
        "coda_weighted_mean": coda_mean,
        "n_positive_dates": n_pos,
        "frac_positive_dates": frac_pos,
        "boot_ci_low": ci_low,
        "boot_ci_high": ci_high,
        "boot_se": boot_se,
        "p_flip": p_flip,
        "flip_mode": flip_mode,
        "lodo_min": lodo_min,
        "lodo_max": lodo_max,
        "lodo_same_sign": lodo_same_sign,
        "lodo_top_leverage_date": top_date,
        "lodo_top_leverage_mean": top_mean,
        "classification": cls,
        "per_n": per_n_summary,
    }


def dersimonian_laird_hk(items: Sequence[Tuple[str, float, float]]) -> Dict[str, Any]:
    """DerSimonian-Laird RE + truncated Hartung-Knapp meta-analysis for k >= 2."""
    k = len(items)
    if k < 2:
        raise ValueError("Need >= 2 cohorts for meta-analysis")
    ws = [1.0 / (se * se) for _name, _b, se in items]
    sum_w = sum(ws)
    sum_w2 = sum(w * w for w in ws)
    mu_fe = sum(w * b for (_n, b, _s), w in zip(items, ws)) / sum_w
    se_fe = math.sqrt(1.0 / sum_w)
    q_stat = sum(w * ((b - mu_fe) ** 2) for (_n, b, _s), w in zip(items, ws))
    df = k - 1
    i2_pct = max(0.0, (q_stat - df) / q_stat) * 100.0 if q_stat > 0.0 else 0.0
    c_denom = sum_w - (sum_w2 / sum_w)
    tau2 = max(0.0, (q_stat - df) / c_denom) if c_denom > 0.0 else 0.0

    w_re = [1.0 / (se * se + tau2) for _name, _b, se in items]
    sum_w_re = sum(w_re)
    mu_re = sum(w * b for (_n, b, _s), w in zip(items, w_re)) / sum_w_re
    se_re = math.sqrt(1.0 / sum_w_re)
    ci_low = mu_re - Z_95 * se_re
    ci_high = mu_re + Z_95 * se_re
    z_re = mu_re / se_re
    p_re = math.erfc(abs(z_re) / math.sqrt(2.0))

    # Hartung-Knapp-Sidik-Jonkman (truncated at max(1, q_hk))
    q_hk = sum(w * ((b - mu_re) ** 2) for (_n, b, _s), w in zip(items, w_re)) / df
    se_hk = se_re * math.sqrt(max(1.0, q_hk))
    t_crit = student_t_crit_95(df)
    hk_ci_low = mu_re - t_crit * se_hk
    hk_ci_high = mu_re + t_crit * se_hk
    t_hk = mu_re / se_hk
    p_hk = student_t_two_sided_p(t_hk, df)

    weights_pct = {name: (w / sum_w_re) * 100.0 for (name, _b, _s), w in zip(items, w_re)}
    vals = [b for _n, b, _s in items]
    eq_mean = sum(vals) / k
    eq_sd = math.sqrt(sum((b - eq_mean) ** 2 for b in vals) / df)

    return {
        "k": k,
        "df": df,
        "equal_cohort_mean": eq_mean,
        "equal_cohort_sd": eq_sd,
        "fe_mean": mu_fe,
        "fe_se": se_fe,
        "cochran_q": q_stat,
        "i2_pct": i2_pct,
        "tau2": tau2,
        "re_mean": mu_re,
        "re_se": se_re,
        "re_ci_low": ci_low,
        "re_ci_high": ci_high,
        "re_z": z_re,
        "re_p": p_re,
        "q_hk": q_hk,
        "se_hk": se_hk,
        "t_crit_95": t_crit,
        "hk_ci_low": hk_ci_low,
        "hk_ci_high": hk_ci_high,
        "hk_t": t_hk,
        "hk_p": p_hk,
        "re_weights_pct": weights_pct,
    }


def grouped_hk_sensitivities(items: Sequence[Tuple[str, float, float]]) -> Dict[str, Any]:
    """Combine S02 clans (K=6) and combine per-catalogue (K=4) via DL RE, then run DL+HK."""
    by_name = {name: (b, se) for name, b, se in items}

    def combine(group_fn: Any) -> List[Tuple[str, float, float]]:
        buckets: Dict[str, List[Tuple[str, float, float]]] = collections.defaultdict(list)
        for name, b, se in items:
            buckets[group_fn(name)].append((name, b, se))
        out: List[Tuple[str, float, float]] = []
        for gname in sorted(buckets.keys()):
            members = buckets[gname]
            if len(members) == 1:
                out.append((gname, members[0][1], members[0][2]))
            else:
                sub = dersimonian_laird_hk(members)
                out.append((gname, sub["re_mean"], sub["re_se"]))
        return out

    g6 = combine(lambda n: "S02" if n.startswith("S02_") else n)
    g4 = combine(lambda n: n.split("_", 1)[0])
    return {
        "k6_s02_pooled": dersimonian_laird_hk(g6),
        "k4_catalogue_pooled": dersimonian_laird_hk(g4),
    }


def rollup_12(cohorts_dict: Dict[str, Dict[str, Any]], include_loco: bool = True) -> Dict[str, Any]:
    items: List[Tuple[str, float, float]] = []
    n_pos = 0
    n_neg = 0
    n_u = 0
    n_inv = 0
    n_null = 0
    n_under = 0

    for name in PRIMARY_12_COHORTS:
        c = cohorts_dict[name]
        cls = c["classification"]
        if cls == "U_SHAPED":
            n_u += 1
        elif cls == "INVERTED_U":
            n_inv += 1
        elif cls == "NULL":
            n_null += 1
        else:
            n_under += 1
        val = c["equal_date_mean"]
        se = c["boot_se"]
        if val is not None:
            if val > 0.0:
                n_pos += 1
            elif val < 0.0:
                n_neg += 1
        if c["n_qualifying_dates"] >= 2 and val is not None and se is not None and se > 0.0:
            items.append((name, val, se))

    meta = dersimonian_laird_hk(items)
    grouped_hk = grouped_hk_sensitivities(items)

    out: Dict[str, Any] = {
        "included_cohorts": [it[0] for it in items],
        "n_pos_sign": n_pos,
        "n_neg_sign": n_neg,
        "n_u_shaped": n_u,
        "n_inverted_u": n_inv,
        "n_null": n_null,
        "n_underpowered": n_under,
        "meta": meta,
        "grouped_hk": grouped_hk,
    }

    if include_loco and len(items) >= 3:
        loco: Dict[str, Any] = {}
        for idx, (omit_name, _b, _s) in enumerate(items):
            sub_items = [it for j, it in enumerate(items) if j != idx]
            sub_meta = dersimonian_laird_hk(sub_items)
            loco[omit_name] = {
                "k": sub_meta["k"],
                "re_mean": sub_meta["re_mean"],
                "re_ci_low": sub_meta["re_ci_low"],
                "re_ci_high": sub_meta["re_ci_high"],
                "re_p": sub_meta["re_p"],
                "hk_ci_low": sub_meta["hk_ci_low"],
                "hk_ci_high": sub_meta["hk_ci_high"],
                "hk_p": sub_meta["hk_p"],
                "cochran_q": sub_meta["cochran_q"],
                "i2_pct": sub_meta["i2_pct"],
                "tau2": sub_meta["tau2"],
            }
        re_means = [v["re_mean"] for v in loco.values()]
        out["loco"] = loco
        out["loco_re_mean_min"] = min(re_means)
        out["loco_re_mean_max"] = max(re_means)
        out["loco_all_re_ci_gt_0"] = all(v["re_ci_low"] > 0.0 for v in loco.values())
        out["loco_all_re_ci_lt_0"] = all(v["re_ci_high"] < 0.0 for v in loco.values())
        out["loco_all_hk_ci_gt_0"] = all(v["hk_ci_low"] > 0.0 for v in loco.values())
        out["loco_all_hk_ci_lt_0"] = all(v["hk_ci_high"] < 0.0 for v in loco.values())
    return out


def check_endpoint_gates(
    sign: int,
    prim_roll: Dict[str, Any],
    fine_roll: Dict[str, Any],
    p93_roll: Dict[str, Any],
    omit_roll: Dict[str, Any],
    nge6_roll: Dict[str, Any],
    s19_cohort: Dict[str, Any],
) -> Dict[str, bool]:
    m = prim_roll["meta"]
    sig_same = prim_roll["n_u_shaped"] if sign > 0 else prim_roll["n_inverted_u"]
    sig_opp = prim_roll["n_inverted_u"] if sign > 0 else prim_roll["n_u_shaped"]
    pos_same = prim_roll["n_pos_sign"] if sign > 0 else prim_roll["n_neg_sign"]
    opp_cls = "INVERTED_U" if sign > 0 else "U_SHAPED"

    def strict_re(roll: Dict[str, Any]) -> bool:
        rm = roll["meta"]
        if sign > 0:
            return rm["re_mean"] > 0.0 and rm["re_ci_low"] > 0.0
        return rm["re_mean"] < 0.0 and rm["re_ci_high"] < 0.0

    def strict_hk(roll: Dict[str, Any]) -> bool:
        rm = roll["meta"]
        if sign > 0:
            return rm["re_mean"] > 0.0 and rm["hk_ci_low"] > 0.0 and rm["hk_p"] < 0.05
        return rm["re_mean"] < 0.0 and rm["hk_ci_high"] < 0.0 and rm["hk_p"] < 0.05

    g1_re_and_hk = strict_re(prim_roll) and strict_hk(prim_roll)
    g2_loco = bool(prim_roll["loco_all_re_ci_gt_0"] if sign > 0 else prim_roll["loco_all_re_ci_lt_0"])
    g3_cohorts = (pos_same >= 8) and (sig_same >= 5) and (sig_opp == 0)
    g4_sens = strict_re(fine_roll) and strict_re(p93_roll) and strict_re(omit_roll) and strict_re(nge6_roll)
    g5_s19a = s19_cohort["classification"] != opp_cls
    return {
        "gate1_re_and_hk": g1_re_and_hk,
        "gate2_loco_12": g2_loco,
        "gate3_cohort_counts": g3_cohorts,
        "gate4_sensitivities": g4_sens,
        "gate5_s19a_not_opposite": g5_s19a,
        "all_passed": g1_re_and_hk and g2_loco and g3_cohorts and g4_sens and g5_s19a,
    }


def evaluate_all(inputs_dir: pathlib.Path, pairs_path: pathlib.Path) -> Dict[str, Any]:
    loaded = load_all_cohorts(inputs_dir, pairs_path)
    cohort_rows: Dict[str, List[Dict[str, Any]]] = loaded["cohort_rows"]
    s19_drop_both_rows: List[Dict[str, Any]] = loaded["s19a_drop_both_rows"]

    def run_all_cohorts(spec_name: str, row_filter: Any) -> Dict[str, Any]:
        out: Dict[str, Any] = {}
        for ep in ("full", "interior"):
            s_idx = SPEC_INDEX[(spec_name, ep)]
            c_dict: Dict[str, Any] = {}
            for cname in CANONICAL_COHORTS:
                filtered = [r for r in cohort_rows[cname] if row_filter(cname, r)]
                res = score_cohort_endpoint(filtered, ep, COHORT_INDEX[cname], s_idx)
                res["source"], res["label"] = COHORT_META[cname]
                c_dict[cname] = res
            out[ep] = {
                "cohorts": c_dict,
                "rollup_12": rollup_12(c_dict, include_loco=(spec_name == "primary")),
            }
        return out

    primary = run_all_cohorts("primary", lambda _c, _r: True)

    def run_s02_subset(spec_name: str, s02_pred: Any) -> Dict[str, Any]:
        out: Dict[str, Any] = {}
        for ep in ("full", "interior"):
            s_idx = SPEC_INDEX[(spec_name, ep)]
            c_dict = dict(primary[ep]["cohorts"])
            for cname in CANONICAL_COHORTS[:7]:
                filtered = [r for r in cohort_rows[cname] if s02_pred(r)]
                res = score_cohort_endpoint(filtered, ep, COHORT_INDEX[cname], s_idx)
                res["source"], res["label"] = COHORT_META[cname]
                c_dict[cname] = res
            out[ep] = {
                "cohorts": {cname: c_dict[cname] for cname in CANONICAL_COHORTS[:7]},
                "rollup_12": rollup_12(c_dict, include_loco=False),
            }
        return out

    s02_fine = run_s02_subset("s02_fine_grid", lambda r: not r["coarse"])
    s02_p93 = run_s02_subset("s02_post1993", lambda r: r["date"] >= "1994-01-01")

    def run_s02_reg_omit() -> Dict[str, Any]:
        out: Dict[str, Any] = {}
        for ep in ("full", "interior"):
            s_idx = SPEC_INDEX[("s02_reg_omit_2000_04_09", ep)]
            c_dict = dict(primary[ep]["cohorts"])
            filtered = [r for r in cohort_rows["S02_REG"] if r["date"] != DOMINANT_S02_REG_DATE]
            res = score_cohort_endpoint(filtered, ep, COHORT_INDEX["S02_REG"], s_idx)
            res["source"], res["label"] = COHORT_META["S02_REG"]
            c_dict["S02_REG"] = res
            out[ep] = {
                "S02_REG": res,
                "rollup_12": rollup_12(c_dict, include_loco=False),
            }
        return out

    s02_reg_omit = run_s02_reg_omit()
    regular_only = run_all_cohorts("regular_only", lambda _c, r: not r["non_regular"])
    non_regular_only = run_all_cohorts("non_regular_only", lambda _c, r: r["non_regular"])
    n_ge_6 = run_all_cohorts("n_ge_6", lambda _c, r: r["n"] >= 6)

    s19a_drop_both = {}
    for ep in ("full", "interior"):
        s_idx = SPEC_INDEX[("s19a_focal_drop_both", ep)]
        res = score_cohort_endpoint(s19_drop_both_rows, ep, COHORT_INDEX["S19A_FOCAL"], s_idx)
        res["source"], res["label"] = COHORT_META["S19A_FOCAL"]
        s19a_drop_both[ep] = res

    gate_checks = {
        "u_shaped": {
            ep: check_endpoint_gates(
                +1,
                primary[ep]["rollup_12"],
                s02_fine[ep]["rollup_12"],
                s02_p93[ep]["rollup_12"],
                s02_reg_omit[ep]["rollup_12"],
                n_ge_6[ep]["rollup_12"],
                primary[ep]["cohorts"]["S19A_FOCAL"],
            )
            for ep in ("full", "interior")
        },
        "inverted_u": {
            ep: check_endpoint_gates(
                -1,
                primary[ep]["rollup_12"],
                s02_fine[ep]["rollup_12"],
                s02_p93[ep]["rollup_12"],
                s02_reg_omit[ep]["rollup_12"],
                n_ge_6[ep]["rollup_12"],
                primary[ep]["cohorts"]["S19A_FOCAL"],
            )
            for ep in ("full", "interior")
        },
    }

    u_both = gate_checks["u_shaped"]["full"]["all_passed"] and gate_checks["u_shaped"]["interior"]["all_passed"]
    inv_both = gate_checks["inverted_u"]["full"]["all_passed"] and gate_checks["inverted_u"]["interior"]["all_passed"]
    if u_both or inv_both:
        verdict = "CONSISTENT_CURVATURE"
        destination = "theories/current/coda-interval-curvature.md"
        consistent_sign = "U_SHAPED" if u_both else "INVERTED_U"
    else:
        verdict = "HETEROGENEOUS_OR_TERMINAL_ONLY_OR_NULL"
        destination = "theories/failed/coda-interval-curvature.md"
        consistent_sign = None

    primary_12_codas = sum(len(cohort_rows[c]) for c in PRIMARY_12_COHORTS)
    all_13_codas = primary_12_codas + len(cohort_rows["S19A_FOCAL"])

    return {
        "study": "coda-interval-curvature",
        "frozen_plan_commit": FROZEN_PLAN_COMMIT,
        "seed": BASE_SEED,
        "verdict": verdict,
        "consistent_sign": consistent_sign,
        "destination": destination,
        "gate_checks": gate_checks,
        "checksums": loaded["checksums"],
        "dataset_stats": loaded["dataset_stats"],
        "counts": {
            "primary_12_unique_codas": primary_12_codas,
            "all_13_unique_codas": all_13_codas,
            "s19a_focal_unique_codas": len(cohort_rows["S19A_FOCAL"]),
            "s19a_focal_drop_both_codas": len(s19_drop_both_rows),
        },
        "primary": primary,
        "sensitivities": {
            "s02_fine_grid": s02_fine,
            "s02_post1993": s02_p93,
            "s02_reg_omit_2000_04_09": s02_reg_omit,
            "regular_only": regular_only,
            "non_regular_only": non_regular_only,
            "n_ge_6": n_ge_6,
            "s19a_focal_drop_both": s19a_drop_both,
        },
    }


def run_self_test() -> None:
    # 1. Parabolic exactness across L = 3..9: y_k = a + b*t_k + c*t_k^2 -> kappa == c
    for length in range(3, 10):
        half = (length + 1) / 2.0
        scale = 2.0 / (length - 1)
        ts = [scale * ((k + 1) - half) for k in range(length)]
        for a, b, c in [(-0.7, 0.4, 0.25), (0.3, -0.5, -0.35), (1.1, 0.9, 0.0)]:
            ys = [a + b * t + c * (t * t) for t in ts]
            got = orthogonal_quadratic_curvature(ys)
            if abs(got - c) > 1e-12:
                raise AssertionError(f"Parabolic exactness failed for L={length}: got {got}, expected {c}")

    # 2. Closed-form L=3 and L=4 checks
    icis3 = (0.4, 0.2, 0.4)
    got3 = orthogonal_quadratic_curvature([math.log(x) for x in icis3])
    if abs(got3 - math.log(2.0)) > 1e-12:
        raise AssertionError(f"L=3 check failed: {got3}")
    icis4 = (0.4, 0.2, 0.2, 0.4)
    got4 = orthogonal_quadratic_curvature([math.log(x) for x in icis4])
    if abs(got4 - 1.125 * math.log(2.0)) > 1e-12:
        raise AssertionError(f"L=4 check failed: {got4}")

    # 3. Scale & linear-trend invariance
    base = [0.2, 0.15, 0.18, 0.22, 0.35]
    k_base, ki_base = compute_curvatures(base)
    scaled_trended = [val * 3.7 * math.exp(0.3 * idx) for idx, val in enumerate(base)]
    k_st, ki_st = compute_curvatures(scaled_trended)
    if abs(k_base - k_st) > 1e-12 or abs(ki_base - ki_st) > 1e-12:
        raise AssertionError(f"Invariance failed: {k_base} vs {k_st}, {ki_base} vs {ki_st}")

    # 4. Student-t quantiles vs known 10-digit values for df = 1..11
    known_t = {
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
    for df, ref in known_t.items():
        got_t = student_t_crit_95(df)
        if abs(got_t - ref) > 1e-8:
            raise AssertionError(f"t_crit_95({df}) mismatch: got {got_t}, expected {ref}")
        p_check = student_t_two_sided_p(got_t, df)
        if abs(p_check - 0.05) > 1e-11:
            raise AssertionError(f"t_two_sided_p({got_t}, {df}) = {p_check}")

    # 5. Synthetic exact sign-flip + DL/HK check
    synth_rows = [
        {"date": f"2020-01-{d:02d}", "n": 5, "full": 0.25, "interior": 0.15, "coarse": False, "non_regular": True}
        for d in range(1, 9)
    ]
    sc = score_cohort_endpoint(synth_rows, "full", 0, 0)
    if abs(sc["equal_date_mean"] - 0.25) > 1e-12 or abs(sc["p_flip"] - (2.0 / 256.0)) > 1e-12:
        raise AssertionError(f"Synthetic exact flip failed: {sc}")

    items = [(f"G{i}", 0.20 + 0.02 * i, 0.05) for i in range(6)]
    meta = dersimonian_laird_hk(items)
    if meta["hk_ci_low"] > meta["re_ci_low"] or meta["hk_ci_high"] < meta["re_ci_high"]:
        raise AssertionError("Truncated HK CI cannot be narrower than normal RE CI")

    print("SELF_TEST PASS")


def write_inputs_sha256(checksums: Dict[str, str]) -> pathlib.Path:
    lines = [
        f"{checksums[src_id]}  {REL_PATHS[src_id][0]}/{REL_PATHS[src_id][1]}"
        for src_id in ("S02", "S782M", "S01", "S03", "S19A")
    ]
    lines.append(f"{checksums['coda_pairs_csv']}  tools/coda-pairs.csv")
    out_path = exp_dir() / "inputs.sha256"
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out_path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true", help="Run synthetic unit tests and exit.")
    parser.add_argument("--data-dir", type=pathlib.Path, default=default_data_dir(), help="Root directory containing S01, S02, S03, S19A, S782M.")
    parser.add_argument("--pairs-csv", type=pathlib.Path, default=repo_root() / "tools" / "coda-pairs.csv")
    parser.add_argument("--out", type=pathlib.Path, default=exp_dir() / "results.json")
    parser.add_argument("--no-write", action="store_true", help="Compute and print summary without writing files.")
    args = parser.parse_args()

    if args.self_test:
        run_self_test()
        return 0

    results = evaluate_all(args.data_dir, args.pairs_csv)
    if not args.no_write:
        args.out.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        write_inputs_sha256(results["checksums"])

    pf = results["primary"]["full"]["rollup_12"]["meta"]
    pi = results["primary"]["interior"]["rollup_12"]["meta"]
    print(f"VERDICT: {results['verdict']} -> {results['destination']}")
    print(
        f"FULL_12: mu_RE={pf['re_mean']:+.5f} RE_CI=[{pf['re_ci_low']:+.5f}, {pf['re_ci_high']:+.5f}] "
        f"HK_CI=[{pf['hk_ci_low']:+.5f}, {pf['hk_ci_high']:+.5f}] p_HK={pf['hk_p']:.4g} I2={pf['i2_pct']:.1f}%"
    )
    print(
        f"INT_12 : mu_RE={pi['re_mean']:+.5f} RE_CI=[{pi['re_ci_low']:+.5f}, {pi['re_ci_high']:+.5f}] "
        f"HK_CI=[{pi['hk_ci_low']:+.5f}, {pi['hk_ci_high']:+.5f}] p_HK={pi['hk_p']:.4g} I2={pi['i2_pct']:.1f}%"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
