#!/usr/bin/env python3
"""Score minimum ICI refractory floor vs. click-count compression across 5 catalogues.

Pre-registered plan: experiments/min-ici-refractory-floor/plan.md
Standard library only (Python 3.11+). Deterministic seed 20261228.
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
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

BASE_SEED = 20261228
B_BOOT = 2000
B_PERM = 10000
MIN_N = 4
MAX_N = 10
MIN_ICI_S = 0.015

PINNED_SHA256 = {
    "S02": ("S02/pacific_coda_data.csv", "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"),
    "S782M": ("S782M/data_MedSpermWhales_AnalysedCodas.csv", "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"),
    "S01": ("S01/DominicaCodas.csv", "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"),
    "S03": ("S03/codasp.galapagos.20260423.csv", "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"),
    "S19A": ("S19A/dswp-2014-2016-retagged-maor-2025.csv", "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"),
}

S02_CLANS = ("FP", "PALI", "PO", "REG", "RI", "SH", "SI")
S782M_LOCS = ("BAL", "HEL")
S01_CLANS = ("EC1", "EC2")

PRIMARY_COHORTS = [
    *(f"S02_{c}" for c in S02_CLANS),
    *(f"S782M_{loc}" for loc in S782M_LOCS),
    *(f"S01_{c}" for c in S01_CLANS),
    "S03_GAL2023",
]

# T-3340 second-mark codanum exclusions in S782M
S782M_T3340_EXCLUDE = frozenset({
    *range(135, 149),
    278, 279,
    1029, 1030,
    *range(1032, 1039),
    2976,
    3090, 3091, 3092,
    3095, 3096,
    5917, 6101,
})

COARSE_FIRST = datetime.date(1992, 6, 1)
COARSE_LAST = datetime.date(1993, 4, 30)
COARSE_SLACK_MS = 0.051


def repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def default_data_dir() -> Path:
    env = os.environ.get("WHALES_DATA_DIR")
    if env:
        return Path(env)
    return Path.home() / "whales2human-inputs"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_inputs(data_dir: Path) -> dict[str, str]:
    verified: dict[str, str] = {}
    for key, (rel, expected) in PINNED_SHA256.items():
        p = data_dir / rel
        if not p.is_file():
            raise FileNotFoundError(f"Missing required input {key}: {p}")
        got = sha256_file(p)
        if got != expected:
            raise ValueError(f"SHA-256 mismatch for {key} ({rel}): expected {expected}, got {got}")
        verified[key] = got
    return verified


def load_coda_pairs_second(pairs_csv: Path, table_name: str) -> set[int]:
    """Return 1-indexed file lines to exclude per T-3074 rule."""
    excluded: set[int] = set()
    with pairs_csv.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            if row["table"] != table_name:
                continue
            line = int(row["line"])
            other_line = int(row["other_line"])
            click_twice = int(row["click_twice"] or 0)
            excluded.add(click_twice if click_twice else max(line, other_line))
    return excluded


def parse_iso_date(text: str) -> datetime.date | None:
    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", text.strip())
    if not m:
        return None
    try:
        return datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:
        return None


def parse_dmy_date(text: str) -> datetime.date | None:
    m = re.fullmatch(r"(\d{1,2})[/-](\d{1,2})[/-](\d{4})", text.strip())
    if not m:
        return None
    try:
        return datetime.date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
    except ValueError:
        return None


def parse_ymd_compact(text: str) -> datetime.date | None:
    m = re.fullmatch(r"(\d{4})(\d{2})(\d{2})", text.strip())
    if not m:
        return None
    try:
        return datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:
        return None


def parse_float(text: str) -> float | None:
    s = text.strip()
    if not s or s.upper() in ("NA", "#N/A", "NAN"):
        return None
    try:
        v = float(s)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def is_s02_coarse(d: datetime.date, gaps: tuple[float, ...]) -> bool:
    if not (COARSE_FIRST <= d <= COARSE_LAST):
        return False
    return all(abs(g * 1000.0 - 5.0 * round(g * 1000.0 / 5.0)) < COARSE_SLACK_MS for g in gaps)


def load_all_cohorts(
    data_dir: Path, pairs_csv: Path
) -> tuple[dict[str, list[dict[str, Any]]], dict[str, dict[str, int]]]:
    """Load and apply pre-registered hygiene/deduplication rules to all 5 catalogues."""
    cohorts: dict[str, list[dict[str, Any]]] = defaultdict(list)
    hygiene: dict[str, dict[str, int]] = {}

    # 1. S02 Pacific (7 clans)
    s02_path = data_dir / PINNED_SHA256["S02"][0]
    s02_counts = Counter()
    seen_s02: set[tuple[Any, ...]] = set()
    with s02_path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            s02_counts["raw_rows"] += 1
            clan = row["clan_name"].strip()
            if clan not in S02_CLANS:
                s02_counts["drop_clan"] += 1
                continue
            d = parse_iso_date(row["date"])
            if d is None:
                s02_counts["drop_date"] += 1
                continue
            try:
                n = int(float(row["nclicks"]))
            except (ValueError, TypeError):
                s02_counts["drop_n"] += 1
                continue
            if not (MIN_N <= n <= MAX_N):
                s02_counts["drop_n_range"] += 1
                continue
            gaps_list: list[float] = []
            bad_gap = False
            for j in range(1, n):
                v = parse_float(row[f"ICI{j}"])
                if v is None or v < MIN_ICI_S:
                    bad_gap = True
                    break
                gaps_list.append(v)
            if bad_gap:
                s02_counts["drop_short_or_bad_ici"] += 1
                continue
            gaps = tuple(gaps_list)
            dedup_key = (d.isoformat(), clan, n, tuple(round(g, 6) for g in gaps))
            if dedup_key in seen_s02:
                s02_counts["drop_exact_dup"] += 1
                continue
            seen_s02.add(dedup_key)
            s02_counts["kept"] += 1
            cohorts[f"S02_{clan}"].append({
                "date": d.isoformat(),
                "year": d.year,
                "coarse": is_s02_coarse(d, gaps),
                "n": n,
                "gaps": gaps,
            })
    hygiene["S02"] = dict(s02_counts)

    # 2. S782M Mediterranean (BAL, HEL)
    s782m_path = data_dir / PINNED_SHA256["S782M"][0]
    s782m_counts = Counter()
    seen_s782m: set[tuple[Any, ...]] = set()
    with s782m_path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            s782m_counts["raw_rows"] += 1
            loc = row["loc"].strip()
            if loc not in S782M_LOCS:
                s782m_counts["drop_loc"] += 1
                continue
            if row["codacontam"].strip().lower() != "clean":
                s782m_counts["drop_contam"] += 1
                continue
            try:
                codanum = int(row["codanum"].strip())
            except ValueError:
                s782m_counts["drop_codanum"] += 1
                continue
            if codanum in S782M_T3340_EXCLUDE:
                s782m_counts["drop_t3340_repeat"] += 1
                continue
            try:
                d = datetime.date(int(row["year"]), int(row["month"]), int(row["day"]))
            except ValueError:
                s782m_counts["drop_date"] += 1
                continue
            try:
                n = int(float(row["nclicks"]))
            except (ValueError, TypeError):
                s782m_counts["drop_n"] += 1
                continue
            if not (MIN_N <= n <= MAX_N):
                s782m_counts["drop_n_range"] += 1
                continue
            gaps_list = []
            bad_gap = False
            for j in range(1, n):
                v = parse_float(row[f"ICI{j}"])
                if v is None or v < MIN_ICI_S:
                    bad_gap = True
                    break
                gaps_list.append(v)
            if bad_gap:
                s782m_counts["drop_short_or_bad_ici"] += 1
                continue
            gaps = tuple(gaps_list)
            dedup_key = (d.isoformat(), loc, n, tuple(round(g, 6) for g in gaps))
            if dedup_key in seen_s782m:
                s782m_counts["drop_exact_dup"] += 1
                continue
            seen_s782m.add(dedup_key)
            s782m_counts["kept"] += 1
            cohorts[f"S782M_{loc}"].append({
                "date": d.isoformat(),
                "year": d.year,
                "n": n,
                "gaps": gaps,
            })
    hygiene["S782M"] = dict(s782m_counts)

    # 3. S01 DominicaCodas (EC1, EC2)
    s01_path = data_dir / PINNED_SHA256["S01"][0]
    s01_second = load_coda_pairs_second(pairs_csv, "DominicaCodas")
    s01_counts = Counter()
    seen_s01: set[tuple[Any, ...]] = set()
    with s01_path.open(encoding="utf-8-sig", newline="") as f:
        for line_no, row in enumerate(csv.DictReader(f), start=2):
            s01_counts["raw_rows"] += 1
            if line_no in s01_second:
                s01_counts["drop_coda_pairs"] += 1
                continue
            clan = row["Clan"].strip()
            if clan not in S01_CLANS:
                s01_counts["drop_clan"] += 1
                continue
            if row["CodaType"].strip().upper().endswith("-NOISE"):
                s01_counts["drop_noise"] += 1
                continue
            d = parse_dmy_date(row["Date"])
            if d is None:
                s01_counts["drop_date"] += 1
                continue
            try:
                n = int(float(row["nClicks"]))
            except (ValueError, TypeError):
                s01_counts["drop_n"] += 1
                continue
            if not (MIN_N <= n <= MAX_N):
                s01_counts["drop_n_range"] += 1
                continue
            gaps_list = []
            bad_gap = False
            for j in range(1, n):
                v = parse_float(row[f"ICI{j}"])
                if v is None or v < MIN_ICI_S:
                    bad_gap = True
                    break
                gaps_list.append(v)
            if bad_gap:
                s01_counts["drop_short_or_bad_ici"] += 1
                continue
            gaps = tuple(gaps_list)
            dedup_key = (d.isoformat(), clan, n, tuple(round(g, 6) for g in gaps))
            if dedup_key in seen_s01:
                s01_counts["drop_exact_dup"] += 1
                continue
            seen_s01.add(dedup_key)
            s01_counts["kept"] += 1
            cohorts[f"S01_{clan}"].append({
                "date": d.isoformat(),
                "year": d.year,
                "n": n,
                "gaps": gaps,
            })
    hygiene["S01"] = dict(s01_counts)

    # 4. S03 Galapagos 2023
    s03_path = data_dir / PINNED_SHA256["S03"][0]
    s03_counts = Counter()
    seen_s03: set[tuple[Any, ...]] = set()
    with s03_path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            s03_counts["raw_rows"] += 1
            d = parse_ymd_compact(row["date"])
            if d is None:
                s03_counts["drop_date"] += 1
                continue
            gaps_list = []
            seen_blank = False
            bad_gap = False
            for j in range(1, 26):
                raw_val = row[f"ICI{j}"].strip()
                if not raw_val:
                    seen_blank = True
                    continue
                if seen_blank:
                    bad_gap = True
                    break
                v = parse_float(raw_val)
                if v is None or v <= 0.0:
                    bad_gap = True
                    break
                gaps_list.append(v)
            if bad_gap:
                s03_counts["drop_noncontiguous_or_bad"] += 1
                continue
            n = len(gaps_list) + 1
            if not (MIN_N <= n <= MAX_N):
                s03_counts["drop_n_range"] += 1
                continue
            if any(g < MIN_ICI_S for g in gaps_list):
                s03_counts["drop_short_or_bad_ici"] += 1
                continue
            gaps = tuple(gaps_list)
            dedup_key = (d.isoformat(), "GAL2023", n, tuple(round(g, 6) for g in gaps))
            if dedup_key in seen_s03:
                s03_counts["drop_exact_dup"] += 1
                continue
            seen_s03.add(dedup_key)
            s03_counts["kept"] += 1
            cohorts["S03_GAL2023"].append({
                "date": d.isoformat(),
                "year": d.year,
                "n": n,
                "gaps": gaps,
            })
    hygiene["S03"] = dict(s03_counts)

    # 5. S19A DTAG focal validation
    s19a_path = data_dir / PINNED_SHA256["S19A"][0]
    s19a_second = load_coda_pairs_second(pairs_csv, "S19A")
    s19a_counts = Counter()
    seen_s19a: set[tuple[Any, ...]] = set()
    with s19a_path.open(encoding="utf-8-sig", newline="") as f:
        for line_no, row in enumerate(csv.DictReader(f), start=2):
            s19a_counts["raw_rows"] += 1
            if line_no in s19a_second:
                s19a_counts["drop_coda_pairs"] += 1
                continue
            if row["Focal"].strip() != "1.0":
                s19a_counts["drop_nonfocal"] += 1
                continue
            tag = row["Tag"].strip()
            if len(tag) < 2:
                s19a_counts["drop_tag"] += 1
                continue
            tag_day = tag[:-1]
            try:
                n = int(float(row["nClicks"]))
            except (ValueError, TypeError):
                s19a_counts["drop_n"] += 1
                continue
            if not (MIN_N <= n <= MAX_N):
                s19a_counts["drop_n_range"] += 1
                continue
            gaps_list = []
            bad_gap = False
            for j in range(1, n):
                v = parse_float(row[f"ICI{j}"])
                if v is None or v < MIN_ICI_S:
                    bad_gap = True
                    break
                gaps_list.append(v)
            if bad_gap:
                s19a_counts["drop_short_or_bad_ici"] += 1
                continue
            gaps = tuple(gaps_list)
            dedup_key = (tag_day, "S19A_FOCAL", n, tuple(round(g, 6) for g in gaps))
            if dedup_key in seen_s19a:
                s19a_counts["drop_exact_dup"] += 1
                continue
            seen_s19a.add(dedup_key)
            s19a_counts["kept"] += 1
            cohorts["S19A_FOCAL"].append({
                "date": tag_day,
                "year": 0,
                "n": n,
                "gaps": gaps,
            })
    hygiene["S19A"] = dict(s19a_counts)

    return cohorts, hygiene


def deterministic_rng(tag: str) -> random.Random:
    digest = hashlib.sha256(f"{BASE_SEED}:{tag}".encode("utf-8")).digest()
    return random.Random(int.from_bytes(digest[:8], "big"))


def exact_e_iid_from_counts(
    log_vals: list[float], counts: list[int], k_values: tuple[int, ...]
) -> dict[int, float]:
    """Compute exact E_iid[ln(min of k gaps)] from sorted unique log values and counts."""
    total = sum(counts)
    if total == 0:
        return {k: math.nan for k in k_values}
    inv_total = 1.0 / total
    rem = total
    e_map = {k: 0.0 for k in k_values}
    max_k = max(k_values)

    # Precompute powers for rem/total at each step
    p_hi = 1.0
    pows_hi = [1.0] * (max_k + 1)
    for u, c in enumerate(counts):
        if c == 0:
            continue
        rem_next = rem - c
        p_lo = rem_next * inv_total
        lv = log_vals[u]
        p_lo_pow = 1.0
        for k in range(1, max_k + 1):
            p_lo_pow *= p_lo
            if k in e_map:
                e_map[k] += lv * (pows_hi[k] - p_lo_pow)
            pows_hi[k] = p_lo_pow
        rem = rem_next
        p_hi = p_lo
    return e_map


def percentile(sorted_vals: list[float], q: float) -> float:
    n = len(sorted_vals)
    if n == 0:
        return math.nan
    pos = q * (n - 1)
    lo = int(math.floor(pos))
    hi = min(lo + 1, n - 1)
    frac = pos - lo
    return sorted_vals[lo] * (1.0 - frac) + sorted_vals[hi] * frac


def analyze_cohort(
    records: list[dict[str, Any]],
    cohort_id: str,
    mode: str,
    b_boot: int = B_BOOT,
    b_perm: int = B_PERM,
) -> dict[str, Any]:
    """Run within-date OLS, exact E_iid order-statistic control, bootstrap, sign-flip, LODO."""
    assert mode in ("full", "no_last")
    if mode == "full":
        k_values = tuple(range(MIN_N - 1, MAX_N))  # 3..9
    else:
        k_values = tuple(range(MIN_N - 2, MAX_N - 1))  # 2..8

    # Group records by date
    by_date: dict[str, list[tuple[int, float, tuple[float, ...]]]] = defaultdict(list)
    unique_gaps_set: set[float] = set()
    for rec in records:
        g_slice = rec["gaps"] if mode == "full" else rec["gaps"][:-1]
        k = len(g_slice)
        ln_min = math.log(min(g_slice))
        by_date[rec["date"]].append((k, ln_min, g_slice))
        unique_gaps_set.update(g_slice)

    dates = sorted(by_date.keys())
    n_codas = len(records)
    n_dates = len(dates)

    if n_codas == 0 or n_dates == 0:
        return {
            "cohort": cohort_id,
            "mode": mode,
            "n_codas": 0,
            "n_dates": 0,
            "n_eff_dates": 0,
            "qualifies": False,
        }

    unique_gaps = sorted(unique_gaps_set)
    gap_to_idx = {g: i for i, g in enumerate(unique_gaps)}
    log_vals = [math.log(g) for g in unique_gaps]
    n_unique = len(unique_gaps)

    # Precompute per-date sufficient statistics
    date_w: list[float] = []
    date_s_raw: list[float] = []
    date_a_k: list[dict[int, float]] = []
    date_gap_counts: list[list[tuple[int, int]]] = []
    full_counts = [0] * n_unique

    for d in dates:
        items = by_date[d]
        xs = [math.log(k) for k, _, _ in items]
        x_mean = sum(xs) / len(xs)
        w_d = 0.0
        s_raw_d = 0.0
        a_k_d: dict[int, float] = defaultdict(float)
        gc = Counter()
        for (k, ln_min, g_slice), x in zip(items, xs):
            dx = x - x_mean
            w_d += dx * dx
            s_raw_d += dx * ln_min
            a_k_d[k] += dx
            for g in g_slice:
                idx = gap_to_idx[g]
                gc[idx] += 1
                full_counts[idx] += 1
        date_w.append(w_d)
        date_s_raw.append(s_raw_d)
        date_a_k.append(dict(a_k_d))
        date_gap_counts.append(list(gc.items()))

    eff_indices = [i for i, w in enumerate(date_w) if w > 1e-15]
    n_eff_dates = len(eff_indices)
    total_w = sum(date_w)

    if n_eff_dates == 0 or total_w <= 1e-15:
        return {
            "cohort": cohort_id,
            "mode": mode,
            "n_codas": n_codas,
            "n_dates": n_dates,
            "n_eff_dates": 0,
            "qualifies": False,
        }

    # Point estimates
    e_iid = exact_e_iid_from_counts(log_vals, full_counts, k_values)
    date_s_delta = [
        date_s_raw[i] - sum(a * e_iid[k] for k, a in date_a_k[i].items())
        for i in range(n_dates)
    ]
    beta_raw = sum(date_s_raw) / total_w
    beta_delta = sum(date_s_delta) / total_w
    beta_null = beta_raw - beta_delta

    # Median min_ICI (ms) and per-n summary
    all_min_ms = sorted(min(rec["gaps"] if mode == "full" else rec["gaps"][:-1]) * 1000.0 for rec in records)
    median_min_ici_ms = percentile(all_min_ms, 0.5)

    # Date-cluster bootstrap (refitting E_iid on every draw!)
    rng_boot = deterministic_rng(f"boot:{mode}:{cohort_id}")
    boot_delta: list[float] = []
    boot_raw: list[float] = []
    for _ in range(b_boot):
        mult: dict[int, int] = defaultdict(int)
        for _d in range(n_dates):
            mult[rng_boot.randrange(n_dates)] += 1
        w_sum = 0.0
        s_raw_sum = 0.0
        for idx_d, m in mult.items():
            w_sum += m * date_w[idx_d]
            s_raw_sum += m * date_s_raw[idx_d]
        if w_sum <= 1e-15:
            continue
        b_counts = [0] * n_unique
        for idx_d, m in mult.items():
            for u_idx, cnt in date_gap_counts[idx_d]:
                b_counts[u_idx] += m * cnt
        e_star = exact_e_iid_from_counts(log_vals, b_counts, k_values)
        s_null_sum = 0.0
        for idx_d, m in mult.items():
            s_null_sum += m * sum(a * e_star[k] for k, a in date_a_k[idx_d].items())
        boot_raw.append(s_raw_sum / w_sum)
        boot_delta.append((s_raw_sum - s_null_sum) / w_sum)

    boot_delta.sort()
    boot_raw.sort()
    se_delta = _sample_sd(boot_delta)
    se_raw = _sample_sd(boot_raw)
    ci_delta = [percentile(boot_delta, 0.025), percentile(boot_delta, 0.975)]
    ci_raw = [percentile(boot_raw, 0.025), percentile(boot_raw, 0.975)]

    # Within-date sign-flip p-values
    rng_perm = deterministic_rng(f"perm:{mode}:{cohort_id}")
    eff_s_delta = [date_s_delta[i] for i in eff_indices]
    eff_s_raw = [date_s_raw[i] for i in eff_indices]
    obs_abs_delta = abs(sum(eff_s_delta))
    obs_abs_raw = abs(sum(eff_s_raw))
    ge_delta = 0
    ge_raw = 0
    for _ in range(b_perm):
        tot_d = 0.0
        tot_r = 0.0
        for sd, sr in zip(eff_s_delta, eff_s_raw):
            if rng_perm.getrandbits(1):
                tot_d += sd
                tot_r += sr
            else:
                tot_d -= sd
                tot_r -= sr
        if abs(tot_d) >= obs_abs_delta - 1e-15:
            ge_delta += 1
        if abs(tot_r) >= obs_abs_raw - 1e-15:
            ge_raw += 1
    p_delta = (1 + ge_delta) / (b_perm + 1)
    p_raw = (1 + ge_raw) / (b_perm + 1)

    # Leave-One-Date-Out (LODO) refitting E_iid each time
    lodo_deltas: list[float] = []
    lodo_raws: list[float] = []
    for drop_i in eff_indices:
        w_lodo = total_w - date_w[drop_i]
        if w_lodo <= 1e-15:
            continue
        lodo_counts = full_counts.copy()
        for u_idx, cnt in date_gap_counts[drop_i]:
            lodo_counts[u_idx] -= cnt
        e_lodo = exact_e_iid_from_counts(log_vals, lodo_counts, k_values)
        s_raw_lodo = sum(date_s_raw) - date_s_raw[drop_i]
        s_null_lodo = 0.0
        for j in range(n_dates):
            if j == drop_i:
                continue
            s_null_lodo += sum(a * e_lodo[k] for k, a in date_a_k[j].items())
        lodo_raws.append(s_raw_lodo / w_lodo)
        lodo_deltas.append((s_raw_lodo - s_null_lodo) / w_lodo)

    lodo_delta_range = [min(lodo_deltas), max(lodo_deltas)] if lodo_deltas else [math.nan, math.nan]
    lodo_sign_stable = bool(
        lodo_deltas
        and ((beta_delta > 0 and min(lodo_deltas) > 0) or (beta_delta < 0 and max(lodo_deltas) < 0))
    )

    qualifies = (n_eff_dates >= 3) and math.isfinite(se_delta) and (se_delta > 0.0)
    return {
        "cohort": cohort_id,
        "mode": mode,
        "n_codas": n_codas,
        "n_dates": n_dates,
        "n_eff_dates": n_eff_dates,
        "median_min_ici_ms": median_min_ici_ms,
        "e_iid_by_k": {str(k): e_iid[k] for k in k_values},
        "beta_delta": beta_delta,
        "se_delta": se_delta,
        "ci95_delta": ci_delta,
        "p_signflip_delta": p_delta,
        "lodo_delta_range": lodo_delta_range,
        "lodo_sign_stable": lodo_sign_stable,
        "beta_raw": beta_raw,
        "se_raw": se_raw,
        "ci95_raw": ci_raw,
        "p_signflip_raw": p_raw,
        "beta_null": beta_null,
        "n_boot_valid": len(boot_delta),
        "qualifies": qualifies,
    }


def _sample_sd(vals: list[float]) -> float:
    n = len(vals)
    if n < 2:
        return math.nan
    mu = sum(vals) / n
    return math.sqrt(sum((v - mu) ** 2 for v in vals) / (n - 1))


def normal_two_sided_p(z: float) -> float:
    return math.erfc(abs(z) / math.sqrt(2.0))


def dl_meta(entries: list[dict[str, Any]], beta_key: str, se_key: str) -> dict[str, Any]:
    """DerSimonian-Laird random-effects meta-analysis + LOCO."""
    valid = [e for e in entries if e.get("qualifies") and math.isfinite(e[se_key]) and e[se_key] > 0.0]
    k = len(valid)
    if k == 0:
        return {"k": 0}
    betas = [e[beta_key] for e in valid]
    ses = [e[se_key] for e in valid]
    ws = [1.0 / (s * s) for s in ses]
    sum_w = sum(ws)
    beta_fe = sum(w * b for w, b in zip(ws, betas)) / sum_w
    se_fe = 1.0 / math.sqrt(sum_w)
    q = sum(w * (b - beta_fe) ** 2 for w, b in zip(ws, betas))
    df = k - 1
    if df > 0 and q > df:
        c_denom = sum_w - sum(w * w for w in ws) / sum_w
        tau2 = max(0.0, (q - df) / c_denom) if c_denom > 0 else 0.0
        i2 = 100.0 * (q - df) / q
    else:
        tau2 = 0.0
        i2 = 0.0
    ws_re = [1.0 / (s * s + tau2) for s in ses]
    sum_w_re = sum(ws_re)
    beta_re = sum(w * b for w, b in zip(ws_re, betas)) / sum_w_re
    se_re = 1.0 / math.sqrt(sum_w_re)
    ci95_re = [beta_re - 1.96 * se_re, beta_re + 1.96 * se_re]
    z_re = beta_re / se_re
    p_re = normal_two_sided_p(z_re)

    # LOCO
    loco_betas: list[float] = []
    if k >= 2:
        for i in range(k):
            sub = [valid[j] for j in range(k) if j != i]
            sub_meta = _dl_point(sub, beta_key, se_key)
            loco_betas.append(sub_meta)

    return {
        "k": k,
        "cohorts": [e["cohort"] for e in valid],
        "n_pos": sum(1 for b in betas if b > 0.0),
        "n_neg": sum(1 for b in betas if b < 0.0),
        "beta_fe": beta_fe,
        "se_fe": se_fe,
        "Q": q,
        "df": df,
        "I2_pct": i2,
        "tau2": tau2,
        "beta_re": beta_re,
        "se_re": se_re,
        "ci95_re": ci95_re,
        "z_re": z_re,
        "p_re": p_re,
        "loco_range": [min(loco_betas), max(loco_betas)] if loco_betas else [math.nan, math.nan],
    }


def _dl_point(entries: list[dict[str, Any]], beta_key: str, se_key: str) -> float:
    betas = [e[beta_key] for e in entries]
    ses = [e[se_key] for e in entries]
    ws = [1.0 / (s * s) for s in ses]
    sum_w = sum(ws)
    beta_fe = sum(w * b for w, b in zip(ws, betas)) / sum_w
    q = sum(w * (b - beta_fe) ** 2 for w, b in zip(ws, betas))
    df = len(entries) - 1
    if df > 0 and q > df:
        c_denom = sum_w - sum(w * w for w in ws) / sum_w
        tau2 = max(0.0, (q - df) / c_denom) if c_denom > 0 else 0.0
    else:
        tau2 = 0.0
    ws_re = [1.0 / (s * s + tau2) for s in ses]
    return sum(w * b for w, b in zip(ws_re, betas)) / sum(ws_re)


def decide_verdict(
    meta_primary: dict[str, Any],
    meta_no_last: dict[str, Any],
    s02_full_meta: dict[str, Any],
    s02_fine_meta: dict[str, Any],
) -> tuple[str, str]:
    k = meta_primary["k"]
    thresh = math.ceil(2 * k / 3)
    b = meta_primary["beta_re"]
    lo, hi = meta_primary["ci95_re"]
    p = meta_primary["p_re"]
    loco_lo, loco_hi = meta_primary["loco_range"]
    b_nl = meta_no_last["beta_re"]
    s02_same_sign = (s02_full_meta["beta_re"] * s02_fine_meta["beta_re"]) > 0.0

    if (
        b < 0.0
        and hi < 0.0
        and p < 0.01
        and meta_primary["n_neg"] >= thresh
        and loco_hi < 0.0
        and b_nl < 0.0
        and s02_same_sign
    ):
        return "COMPRESSES_BEYOND_IID", "theories/current/min-ici-refractory-floor.md"
    if (
        b > 0.0
        and lo > 0.0
        and p < 0.01
        and meta_primary["n_pos"] >= thresh
        and loco_lo > 0.0
        and b_nl > 0.0
        and s02_same_sign
    ):
        return "REFRACTORY_FLOOR_ABOVE_IID", "theories/current/min-ici-refractory-floor.md"
    return "HETEROGENEOUS_OR_NULL", "theories/failed/min-ici-refractory-floor.md"


def run_self_test() -> None:
    """Verify exact E_iid against Monte Carlo and verify synthetic floor vs compression."""
    rng = random.Random(12345)
    pool = [0.04, 0.08, 0.14, 0.22, 0.35, 0.55, 0.85, 1.20]
    uniq = sorted(set(pool))
    cnts = [pool.count(v) for v in uniq]
    e_exact = exact_e_iid_from_counts([math.log(v) for v in uniq], cnts, (3, 6, 9))
    for k in (3, 6, 9):
        mc = sum(math.log(min(rng.choices(pool, k=k))) for _ in range(40000)) / 40000
        assert abs(e_exact[k] - mc) < 0.01, f"E_iid mismatch for k={k}: {e_exact[k]} vs {mc}"

    # Synthetic 1: pure i.i.d. draws -> beta_delta ~ 0, beta_raw < 0
    recs_iid = []
    for d in range(25):
        for n in range(4, 11):
            for _ in range(4):
                gaps = tuple(rng.choice(pool) for _ in range(n - 1))
                recs_iid.append({"date": f"2020-01-{d+1:02d}", "year": 2020, "n": n, "gaps": gaps})
    res_iid = analyze_cohort(recs_iid, "SYN_IID", "full", b_boot=200, b_perm=500)
    assert abs(res_iid["beta_delta"]) < 0.2, f"Synthetic i.i.d. beta_delta too far from 0: {res_iid['beta_delta']}"
    assert res_iid["beta_raw"] < -0.3, f"Synthetic i.i.d. beta_raw should be negative: {res_iid['beta_raw']}"

    # Synthetic 2: constant floor with positive within-coda correlation -> beta_delta > 0
    recs_floor = []
    for d in range(25):
        for n in range(4, 11):
            for _ in range(4):
                base = rng.choice(pool)
                gaps = tuple(base for _ in range(n - 1))
                recs_floor.append({"date": f"2020-01-{d+1:02d}", "year": 2020, "n": n, "gaps": gaps})
    res_floor = analyze_cohort(recs_floor, "SYN_FLOOR", "full", b_boot=200, b_perm=500)
    assert res_floor["beta_delta"] > 0.3, f"Synthetic floor beta_delta should be > 0: {res_floor['beta_delta']}"
    assert abs(res_floor["beta_raw"]) < 0.2, f"Synthetic floor beta_raw should be ~0: {res_floor['beta_raw']}"

    # Synthetic 3: strong click-count compression -> beta_delta < 0
    recs_comp = []
    for d in range(25):
        for n in range(4, 11):
            for _ in range(4):
                scale = (3.0 / (n - 1)) ** 1.5
                gaps = tuple(max(0.02, rng.choice(pool) * scale) for _ in range(n - 1))
                recs_comp.append({"date": f"2020-01-{d+1:02d}", "year": 2020, "n": n, "gaps": gaps})
    res_comp = analyze_cohort(recs_comp, "SYN_COMP", "full", b_boot=200, b_perm=500)
    assert res_comp["beta_delta"] < -0.5, f"Synthetic compression beta_delta should be < 0: {res_comp['beta_delta']}"
    print("SELF_TEST_PASS")


def main() -> None:
    parser = argparse.ArgumentParser(description="Score min_ICI refractory floor vs click-count compression.")
    parser.add_argument("--data-dir", type=Path, default=None, help="External data directory containing S01, S02, S03, S19A, S782M.")
    parser.add_argument("--json-out", type=Path, default=None, help="Path to write results.json.")
    parser.add_argument("--self-test", action="store_true", help="Run offline synthetic self-test and exit.")
    args = parser.parse_args()

    if args.self_test:
        run_self_test()
        return

    data_dir = args.data_dir if args.data_dir is not None else default_data_dir()
    json_out = args.json_out if args.json_out is not None else (Path(__file__).resolve().parent / "results.json")
    pairs_csv = repo_root() / "tools" / "coda-pairs.csv"

    verified_sha = verify_inputs(data_dir)
    cohorts, hygiene = load_all_cohorts(data_dir, pairs_csv)

    primary_results = [analyze_cohort(cohorts[cid], cid, "full") for cid in PRIMARY_COHORTS]
    no_last_results = [analyze_cohort(cohorts[cid], cid, "no_last") for cid in PRIMARY_COHORTS]

    s19a_full = analyze_cohort(cohorts["S19A_FOCAL"], "S19A_FOCAL", "full")
    s19a_no_last = analyze_cohort(cohorts["S19A_FOCAL"], "S19A_FOCAL", "no_last")

    # S02 fine-grid (excluding T-3399 coarse rows) and post-1993 sensitivities
    s02_full_entries = [r for r in primary_results if r["cohort"].startswith("S02_")]
    s02_fine_entries = [
        analyze_cohort([rec for rec in cohorts[f"S02_{c}"] if not rec["coarse"]], f"S02_{c}", "full")
        for c in S02_CLANS
    ]
    s02_post1993_entries = [
        analyze_cohort([rec for rec in cohorts[f"S02_{c}"] if rec["year"] > 1993], f"S02_{c}", "full")
        for c in S02_CLANS
    ]

    meta_primary_delta = dl_meta(primary_results, "beta_delta", "se_delta")
    meta_primary_raw = dl_meta(primary_results, "beta_raw", "se_raw")
    meta_no_last_delta = dl_meta(no_last_results, "beta_delta", "se_delta")
    meta_no_last_raw = dl_meta(no_last_results, "beta_raw", "se_raw")

    meta_s02_full = dl_meta(s02_full_entries, "beta_delta", "se_delta")
    meta_s02_fine = dl_meta(s02_fine_entries, "beta_delta", "se_delta")
    meta_s02_post1993 = dl_meta(s02_post1993_entries, "beta_delta", "se_delta")

    verdict, destination = decide_verdict(
        meta_primary_delta, meta_no_last_delta, meta_s02_full, meta_s02_fine
    )

    out = {
        "schema_version": 1,
        "seed": BASE_SEED,
        "b_boot": B_BOOT,
        "b_perm": B_PERM,
        "n_range": [MIN_N, MAX_N],
        "min_ici_s": MIN_ICI_S,
        "verified_sha256": verified_sha,
        "hygiene": hygiene,
        "primary_cohorts": primary_results,
        "meta_primary_delta": meta_primary_delta,
        "meta_primary_raw": meta_primary_raw,
        "sensitivity_no_last": {
            "cohorts": no_last_results,
            "meta_delta": meta_no_last_delta,
            "meta_raw": meta_no_last_raw,
        },
        "sensitivity_s02_fine_grid": {
            "cohorts": s02_fine_entries,
            "meta_s02_full_delta": meta_s02_full,
            "meta_s02_fine_delta": meta_s02_fine,
        },
        "sensitivity_s02_post1993": {
            "cohorts": s02_post1993_entries,
            "meta_s02_post1993_delta": meta_s02_post1993,
        },
        "validation_s19a_focal": {
            "full": s19a_full,
            "no_last": s19a_no_last,
        },
        "verdict": verdict,
        "destination": destination,
    }

    json_out.parent.mkdir(parents=True, exist_ok=True)
    with json_out.open("w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
        f.write("\n")

    print(
        f"VERDICT={verdict} destination={destination} "
        f"meta_delta={meta_primary_delta['beta_re']:+.4f} "
        f"CI95=[{meta_primary_delta['ci95_re'][0]:+.4f}, {meta_primary_delta['ci95_re'][1]:+.4f}] "
        f"p={meta_primary_delta['p_re']:.3e} "
        f"pos={meta_primary_delta['n_pos']}/{meta_primary_delta['k']} "
        f"neg={meta_primary_delta['n_neg']}/{meta_primary_delta['k']} "
        f"I2={meta_primary_delta['I2_pct']:.1f}%"
    )


if __name__ == "__main__":
    main()
