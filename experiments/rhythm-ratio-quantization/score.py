#!/usr/bin/env python3
"""Pre-registered W2-2 scorer: cross-ocean small-integer rhythm-ratio quantization.

Standard library only (Python 3.11+). Computes Roeske et al. (2020) adjacent-click
rhythm ratios r_k = ICI_k / (ICI_k + ICI_{k+1}) across S02, S782M, S01, S03, and S19A,
measuring on-integer vs flanking off-integer excess density on:
  - H1 (all_5): all nClicks >= 3 codas, targets {1/4, 1/3, 1/2, 2/3, 3/4}
  - H2 (noniso_4): non-regular codas (max(ICI)/min(ICI) >= 1.3), targets {1/4, 1/3, 2/3, 3/4}
with within-(date, nClicks) cross-coda ICI-pairing null (199 draws, seed 20261226)
and equal-date cluster bootstrap 95% CIs (B = 1000, seed 20261226).

Usage:
    python3 -I experiments/rhythm-ratio-quantization/score.py \
        --inputs-dir "$INPUTS_DIR" \
        --out experiments/rhythm-ratio-quantization/results.json
"""
from __future__ import annotations

import argparse
import bisect
import csv
import datetime
import hashlib
import json
import math
import random
import re
from collections import defaultdict
from pathlib import Path
from typing import Any

SEED = 20261226
N_NULL = 199
N_BOOT = 1000
MIN_ICI_S = 0.015
DUP_TOL_S = 0.002
REGULAR_RATIO_CUTOFF = 1.3
PRIMARY_DELTA = 0.020
FLANK_OFFSET = 1.0 / 24.0

TARGETS_ALL = [
    ("1:3", 1.0 / 4.0),
    ("1:2", 1.0 / 3.0),
    ("1:1", 1.0 / 2.0),
    ("2:1", 2.0 / 3.0),
    ("3:1", 3.0 / 4.0),
]
TARGETS_NONISO = [
    ("1:3", 1.0 / 4.0),
    ("1:2", 1.0 / 3.0),
    ("2:1", 2.0 / 3.0),
    ("3:1", 3.0 / 4.0),
]

EXPECTED_FILES = {
    "S02": (
        "S02/pacific_coda_data.csv",
        "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
        "Pacific",
    ),
    "S782M": (
        "S782M/data_MedSpermWhales_AnalysedCodas.csv",
        "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
        "Mediterranean",
    ),
    "S01": (
        "S01/DominicaCodas.csv",
        "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
        "Caribbean",
    ),
    "S03": (
        "S03/codasp.galapagos.20260423.csv",
        "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d",
        "Pacific",
    ),
    "S19A": (
        "S19A/dswp-2014-2016-retagged-maor-2025.csv",
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
        "Caribbean",
    ),
}

HEBREW_MONTHS = {
    "ינואר": "01",
    "פברואר": "02",
    "מרץ": "03",
    "אפריל": "04",
    "מאי": "05",
    "יוני": "06",
    "יולי": "07",
    "אוגוסט": "08",
    "ספטמבר": "09",
    "אוקטובר": "10",
    "נובמבר": "11",
    "דצמבר": "12",
}

UNCLASSIFIED_S01 = frozenset({"", "noise", "-noise", "i", "na", "#n/a"})
ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_float(val: str | None) -> float | None:
    s = (val or "").strip()
    if not s:
        return None
    try:
        v = float(s)
        return v if math.isfinite(v) else None
    except ValueError:
        return None


def parse_int(val: str | None) -> int | None:
    s = (val or "").strip()
    if not s:
        return None
    try:
        return int(s)
    except ValueError:
        f = parse_float(s)
        if f is not None and f.is_integer():
            return int(f)
        return None


def parse_dmy_or_iso(raw: str) -> str | None:
    s = (raw or "").strip()
    if not s:
        return None
    for fmt in ("%d/%m/%Y", "%d-%m-%Y", "%Y-%m-%d"):
        try:
            dt = datetime.datetime.strptime(s, fmt).date()
            return dt.isoformat()
        except ValueError:
            continue
    return None


def normalize_hebrew_date(raw: str) -> str:
    s = (raw or "").strip()
    for heb, num in HEBREW_MONTHS.items():
        if heb in s:
            s = s.replace(heb, num)
    return s


def read_icis(row: dict[str, str], nc: int) -> list[float] | None:
    """Gaps 1 to nc - 1 of a coda, or None if one is missing or below 15 ms."""
    icis = [parse_float(row.get(f"ICI{k}")) for k in range(1, nc)]
    return None if any(v is None or v < MIN_ICI_S for v in icis) else icis


def load_s02(path: Path) -> tuple[list[dict[str, Any]], dict[str, int]]:
    codas: list[dict[str, Any]] = []
    stats = {
        "rows_total": 0,
        "excluded_bad_date": 0,
        "excluded_bad_clan": 0,
        "excluded_nclicks": 0,
        "excluded_bad_ici": 0,
    }
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            stats["rows_total"] += 1
            date_s = (row.get("date") or "").strip()
            if not ISO_DATE_RE.match(date_s):
                stats["excluded_bad_date"] += 1
                continue
            try:
                datetime.date.fromisoformat(date_s)
            except ValueError:
                stats["excluded_bad_date"] += 1
                continue
            clan = (row.get("clan_name") or "").strip()
            if not clan or clan.lower() in {"#n/a", "na"}:
                stats["excluded_bad_clan"] += 1
                continue
            nc = parse_int(row.get("nclicks"))
            if nc is None or nc < 3 or nc > 31:
                stats["excluded_nclicks"] += 1
                continue
            icis = read_icis(row, nc)
            if icis is None:
                stats["excluded_bad_ici"] += 1
                continue
            codas.append({"date_unit": date_s, "nclicks": nc, "icis": icis, "clan": clan})
    stats["codas_kept"] = len(codas)
    return codas, stats


def load_s782m(path: Path) -> tuple[list[dict[str, Any]], dict[str, int]]:
    codas: list[dict[str, Any]] = []
    seen: dict[tuple[str, str, int], list[list[float]]] = defaultdict(list)
    stats = {
        "rows_total": 0,
        "excluded_contam": 0,
        "excluded_bad_date": 0,
        "excluded_nclicks": 0,
        "excluded_bad_ici": 0,
        "excluded_duplicate": 0,
    }
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            stats["rows_total"] += 1
            if (row.get("codacontam") or "").strip().lower() != "clean":
                stats["excluded_contam"] += 1
                continue
            y = parse_int(row.get("year"))
            m = parse_int(row.get("month"))
            d = parse_int(row.get("day"))
            if y is None or m is None or d is None:
                stats["excluded_bad_date"] += 1
                continue
            try:
                date_s = datetime.date(y, m, d).isoformat()
            except ValueError:
                stats["excluded_bad_date"] += 1
                continue
            nc = parse_int(row.get("nclicks"))
            if nc is None or nc < 3 or nc > 10:
                stats["excluded_nclicks"] += 1
                continue
            icis = read_icis(row, nc)
            if icis is None:
                stats["excluded_bad_ici"] += 1
                continue
            loc = (row.get("loc") or "").strip()
            key = (date_s, loc, nc)
            is_dup = False
            for prev in seen[key]:
                if max(abs(a - b) for a, b in zip(icis, prev)) <= DUP_TOL_S:
                    is_dup = True
                    break
            if is_dup:
                stats["excluded_duplicate"] += 1
                continue
            seen[key].append(icis)
            codas.append({"date_unit": date_s, "nclicks": nc, "icis": icis})
    stats["codas_kept"] = len(codas)
    return codas, stats


def load_s01(path: Path) -> tuple[list[dict[str, Any]], dict[str, int]]:
    codas: list[dict[str, Any]] = []
    stats = {
        "rows_total": 0,
        "excluded_bad_date": 0,
        "excluded_unclassified": 0,
        "excluded_nclicks": 0,
        "excluded_bad_ici": 0,
    }
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            stats["rows_total"] += 1
            date_s = parse_dmy_or_iso(row.get("Date") or "")
            if date_s is None:
                stats["excluded_bad_date"] += 1
                continue
            ct = (row.get("CodaType") or "").strip().lower()
            if ct in UNCLASSIFIED_S01 or ct.endswith("-noise"):
                stats["excluded_unclassified"] += 1
                continue
            nc = parse_int(row.get("nClicks"))
            if nc is None or nc < 3 or nc > 10:
                stats["excluded_nclicks"] += 1
                continue
            icis = read_icis(row, nc)
            if icis is None:
                stats["excluded_bad_ici"] += 1
                continue
            codas.append({"date_unit": date_s, "nclicks": nc, "icis": icis})
    stats["codas_kept"] = len(codas)
    return codas, stats


def load_s03(path: Path) -> tuple[list[dict[str, Any]], dict[str, int]]:
    codas: list[dict[str, Any]] = []
    stats = {
        "rows_total": 0,
        "excluded_bad_date": 0,
        "excluded_ici_hole": 0,
        "excluded_bad_ici": 0,
        "excluded_nclicks": 0,
    }
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            stats["rows_total"] += 1
            raw_date = (row.get("date") or "").strip()
            if len(raw_date) != 8 or not raw_date.isdigit():
                stats["excluded_bad_date"] += 1
                continue
            try:
                date_s = datetime.date(
                    int(raw_date[0:4]), int(raw_date[4:6]), int(raw_date[6:8])
                ).isoformat()
            except ValueError:
                stats["excluded_bad_date"] += 1
                continue
            icis: list[float] = []
            saw_empty = False
            hole = False
            bad_ici = False
            for k in range(1, 26):
                raw_v = (row.get(f"ICI{k}") or "").strip()
                if not raw_v:
                    saw_empty = True
                    continue
                if saw_empty:
                    hole = True
                    break
                v = parse_float(raw_v)
                if v is None or v < MIN_ICI_S:
                    bad_ici = True
                    break
                icis.append(v)
            if hole:
                stats["excluded_ici_hole"] += 1
                continue
            if bad_ici:
                stats["excluded_bad_ici"] += 1
                continue
            nc = len(icis) + 1
            if nc < 3:
                stats["excluded_nclicks"] += 1
                continue
            codas.append({"date_unit": date_s, "nclicks": nc, "icis": icis})
    stats["codas_kept"] = len(codas)
    return codas, stats


def load_s19a(path: Path) -> tuple[list[dict[str, Any]], dict[str, int]]:
    by_tag_day: dict[str, dict[str, list[dict[str, Any]]]] = defaultdict(lambda: defaultdict(list))
    stats = {
        "rows_total": 0,
        "excluded_nonfocal": 0,
        "excluded_bad_date": 0,
        "excluded_nclicks": 0,
        "excluded_bad_ici": 0,
        "excluded_tag_day_dedup": 0,
    }
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            stats["rows_total"] += 1
            focal = parse_float(row.get("Focal"))
            if focal is None or abs(focal - 1.0) >= 1e-9:
                stats["excluded_nonfocal"] += 1
                continue
            date_s = parse_dmy_or_iso(normalize_hebrew_date(row.get("Date") or ""))
            if date_s is None:
                stats["excluded_bad_date"] += 1
                continue
            nc = parse_int(row.get("nClicks"))
            if nc is None or nc < 3 or nc > 41:
                stats["excluded_nclicks"] += 1
                continue
            icis = read_icis(row, nc)
            if icis is None:
                stats["excluded_bad_ici"] += 1
                continue
            tag = (row.get("Tag") or "").strip()
            tag_day = tag[:-1] if len(tag) >= 2 and tag[-1].isalpha() else tag
            by_tag_day[tag_day][tag].append(
                {"date_unit": tag_day, "date_iso": date_s, "nclicks": nc, "icis": icis}
            )

    codas: list[dict[str, Any]] = []
    kept_tags: dict[str, str] = {}
    for tag_day in sorted(by_tag_day):
        tags_map = by_tag_day[tag_day]
        best_tag = min(tags_map.keys(), key=lambda t: (-len(tags_map[t]), t))
        kept_tags[tag_day] = best_tag
        for t, rows in tags_map.items():
            if t == best_tag:
                codas.extend(rows)
            else:
                stats["excluded_tag_day_dedup"] += len(rows)
    stats["codas_kept"] = len(codas)
    stats["tag_days_kept"] = len(kept_tags)
    return codas, stats


LOADERS = {
    "S02": load_s02,
    "S782M": load_s782m,
    "S01": load_s01,
    "S03": load_s03,
    "S19A": load_s19a,
}


def build_bins(targets: list[tuple[str, float]], delta: float) -> list[tuple[str, float, float, float, float, float, float]]:
    bins = []
    for name, t in targets:
        on_lo = t - delta
        on_hi = t + delta
        lf_lo = t - FLANK_OFFSET - delta
        lf_hi = t - FLANK_OFFSET + delta
        rf_lo = t + FLANK_OFFSET - delta
        rf_hi = t + FLANK_OFFSET + delta
        bins.append((name, on_lo, on_hi, lf_lo, lf_hi, rf_lo, rf_hi))
    return bins


def score_ratios_by_date(
    ratios_by_date: dict[str, list[float]],
    targets: list[tuple[str, float]],
    delta: float,
) -> dict[str, Any]:
    bins = build_bins(targets, delta)
    dates = sorted(d for d, rs in ratios_by_date.items() if rs)
    n_dates = len(dates)
    if n_dates == 0:
        return {"n_dates": 0, "n_ratios": 0, "equal_date_excess": 0.0}

    date_excesses: list[float] = []
    date_on_sums: list[float] = []
    date_flank_sums: list[float] = []
    date_n_ratios: list[int] = []
    date_on_counts: list[int] = []
    date_flank_counts: list[float] = []

    per_target_date_excess = {name: [] for name, _ in targets}
    per_target_pooled_on = {name: 0 for name, _ in targets}
    per_target_pooled_flank = {name: 0.0 for name, _ in targets}

    total_ratios = 0
    for d in dates:
        rs = ratios_by_date[d]
        nr = len(rs)
        total_ratios += nr
        d_on_sum = 0.0
        d_flank_sum = 0.0
        d_on_cnt = 0
        d_flank_cnt = 0.0
        for name, on_lo, on_hi, lf_lo, lf_hi, rf_lo, rf_hi in bins:
            c_on = 0
            c_lf = 0
            c_rf = 0
            for r in rs:
                if on_lo <= r <= on_hi:
                    c_on += 1
                if lf_lo <= r <= lf_hi:
                    c_lf += 1
                if rf_lo <= r <= rf_hi:
                    c_rf += 1
            c_flank = 0.5 * (c_lf + c_rf)
            p_on = c_on / nr
            p_flank = c_flank / nr
            d_on_sum += p_on
            d_flank_sum += p_flank
            d_on_cnt += c_on
            d_flank_cnt += c_flank
            per_target_date_excess[name].append(p_on - p_flank)
            per_target_pooled_on[name] += c_on
            per_target_pooled_flank[name] += c_flank
        date_excesses.append(d_on_sum - d_flank_sum)
        date_on_sums.append(d_on_sum)
        date_flank_sums.append(d_flank_sum)
        date_n_ratios.append(nr)
        date_on_counts.append(d_on_cnt)
        date_flank_counts.append(d_flank_cnt)

    eq_excess = sum(date_excesses) / n_dates
    eq_on = sum(date_on_sums) / n_dates
    eq_flank = sum(date_flank_sums) / n_dates
    eq_density_excess = eq_excess / (2.0 * delta * len(targets))
    eq_ratio = (eq_on / eq_flank) if eq_flank > 0 else None

    pooled_on_total = sum(date_on_counts) / total_ratios
    pooled_flank_total = sum(date_flank_counts) / total_ratios
    pooled_excess = pooled_on_total - pooled_flank_total
    pooled_ratio = (pooled_on_total / pooled_flank_total) if pooled_flank_total > 0 else None

    per_target = {}
    for name, t_val in targets:
        p_on_p = per_target_pooled_on[name] / total_ratios
        p_fl_p = per_target_pooled_flank[name] / total_ratios
        per_target[name] = {
            "target": round(t_val, 6),
            "equal_date_excess": sum(per_target_date_excess[name]) / n_dates,
            "pooled_on": p_on_p,
            "pooled_flank": p_fl_p,
            "pooled_excess": p_on_p - p_fl_p,
            "pooled_on_off_ratio": (p_on_p / p_fl_p) if p_fl_p > 0 else None,
        }

    return {
        "n_dates": n_dates,
        "n_ratios": total_ratios,
        "equal_date_on": eq_on,
        "equal_date_flank": eq_flank,
        "equal_date_excess": eq_excess,
        "equal_date_density_excess": eq_density_excess,
        "equal_date_on_off_ratio": eq_ratio,
        "pooled_on": pooled_on_total,
        "pooled_flank": pooled_flank_total,
        "pooled_excess": pooled_excess,
        "pooled_on_off_ratio": pooled_ratio,
        "per_target": per_target,
        "_date_excesses": date_excesses,
        "_date_n_ratios": date_n_ratios,
        "_date_on_counts": date_on_counts,
        "_date_flank_counts": date_flank_counts,
    }


def run_bootstrap(
    date_excesses: list[float],
    date_n_ratios: list[int],
    date_on_counts: list[int],
    date_flank_counts: list[float],
    n_boot: int,
    seed: int,
) -> dict[str, Any]:
    rng = random.Random(seed)
    n_dates = len(date_excesses)
    if n_dates == 0:
        return {"eq_ci_lo": 0.0, "eq_ci_hi": 0.0, "pooled_ci_lo": 0.0, "pooled_ci_hi": 0.0}
    eq_draws: list[float] = []
    pooled_draws: list[float] = []
    for _ in range(n_boot):
        s_eq = 0.0
        s_nr = 0
        s_on = 0
        s_fl = 0.0
        for _ in range(n_dates):
            idx = rng.randrange(n_dates)
            s_eq += date_excesses[idx]
            s_nr += date_n_ratios[idx]
            s_on += date_on_counts[idx]
            s_fl += date_flank_counts[idx]
        eq_draws.append(s_eq / n_dates)
        pooled_draws.append((s_on - s_fl) / s_nr if s_nr > 0 else 0.0)
    eq_draws.sort()
    pooled_draws.sort()
    lo_i = int(0.025 * n_boot)
    hi_i = min(n_boot - 1, int(0.975 * n_boot))
    return {
        "n_boot": n_boot,
        "eq_ci_lo": eq_draws[lo_i],
        "eq_ci_hi": eq_draws[hi_i],
        "pooled_ci_lo": pooled_draws[lo_i],
        "pooled_ci_hi": pooled_draws[hi_i],
    }


def run_cross_coda_null(
    codas: list[dict[str, Any]],
    targets: list[tuple[str, float]],
    delta: float,
    obs_eq_excess: float,
    n_null: int,
    seed: int,
) -> dict[str, Any]:
    rng = random.Random(seed)
    bins = build_bins(targets, delta)
    # Build (date_unit, nclicks) strata
    strata_map: dict[tuple[str, int], list[list[float]]] = defaultdict(list)
    dates_set: set[str] = set()
    for c in codas:
        d = c["date_unit"]
        dates_set.add(d)
        strata_map[(d, c["nclicks"])].append(c["icis"])

    dates = sorted(dates_set)
    date_to_idx = {d: i for i, d in enumerate(dates)}
    n_dates = len(dates)

    # Pre-build column arrays per stratum in sorted key order
    strata_list: list[tuple[int, int, list[list[float]]]] = []
    ratios_per_date = [0] * n_dates
    for (d, nc) in sorted(strata_map.keys()):
        d_idx = date_to_idx[d]
        rows = strata_map[(d, nc)]
        m = len(rows)
        n_icis = nc - 1
        ratios_per_date[d_idx] += m * (n_icis - 1)
        cols = [[rows[i][k] for i in range(m)] for k in range(n_icis)]
        strata_list.append((d_idx, m, cols))

    bin_tuples = [(on_lo, on_hi, lf_lo, lf_hi, rf_lo, rf_hi) for _, on_lo, on_hi, lf_lo, lf_hi, rf_lo, rf_hi in bins]

    null_draws: list[float] = []
    ge_count = 0
    for _ in range(n_null):
        date_diff = [0.0] * n_dates
        for d_idx, m, cols in strata_list:
            if m >= 2:
                perm_cols = []
                for col in cols:
                    pc = col[:]
                    rng.shuffle(pc)
                    perm_cols.append(pc)
            else:
                perm_cols = cols
            n_icis = len(perm_cols)
            local_diff = 0.0
            for k in range(n_icis - 1):
                c1 = perm_cols[k]
                c2 = perm_cols[k + 1]
                for i in range(m):
                    a = c1[i]
                    r = a / (a + c2[i])
                    for on_lo, on_hi, lf_lo, lf_hi, rf_lo, rf_hi in bin_tuples:
                        if on_lo <= r <= on_hi:
                            local_diff += 1.0
                        elif lf_lo <= r <= lf_hi:
                            local_diff -= 0.5
                        elif rf_lo <= r <= rf_hi:
                            local_diff -= 0.5
            date_diff[d_idx] += local_diff
        eq_val = sum(date_diff[i] / ratios_per_date[i] for i in range(n_dates)) / n_dates
        null_draws.append(eq_val)
        if eq_val >= obs_eq_excess:
            ge_count += 1

    null_draws.sort()
    null_mean = sum(null_draws) / n_null
    null_p95 = null_draws[min(n_null - 1, int(0.95 * n_null))]
    p_val = (1 + ge_count) / (n_null + 1)
    return {
        "n_null": n_null,
        "null_mean": null_mean,
        "null_p95": null_p95,
        "null_adjusted_excess": obs_eq_excess - null_mean,
        "ge_count": ge_count,
        "p_value": p_val,
    }


def evaluate_subset(
    codas: list[dict[str, Any]],
    targets: list[tuple[str, float]],
    delta: float,
    run_null_and_boot: bool = True,
) -> dict[str, Any]:
    ratios_by_date: dict[str, list[float]] = defaultdict(list)
    codas_per_date: dict[str, int] = defaultdict(int)
    for c in codas:
        d = c["date_unit"]
        icis = c["icis"]
        codas_per_date[d] += 1
        rs = ratios_by_date[d]
        for k in range(len(icis) - 1):
            rs.append(icis[k] / (icis[k] + icis[k + 1]))

    base = score_ratios_by_date(ratios_by_date, targets, delta)
    out: dict[str, Any] = {k: v for k, v in base.items() if not k.startswith("_")}
    out["n_codas"] = len(codas)

    if run_null_and_boot and base["n_dates"] > 0:
        out["bootstrap"] = run_bootstrap(
            base["_date_excesses"],
            base["_date_n_ratios"],
            base["_date_on_counts"],
            base["_date_flank_counts"],
            N_BOOT,
            SEED,
        )
        out["cross_coda_null"] = run_cross_coda_null(
            codas, targets, delta, base["equal_date_excess"], N_NULL, SEED
        )
        # Leave-largest-date-out sensitivity
        if base["n_dates"] >= 2:
            largest_date = min(codas_per_date.keys(), key=lambda d: (-codas_per_date[d], d))
            lodo_ratios = {d: rs for d, rs in ratios_by_date.items() if d != largest_date}
            lodo = score_ratios_by_date(lodo_ratios, targets, delta)
            out["leave_largest_date_out"] = {
                "dropped_date": largest_date,
                "dropped_codas": codas_per_date[largest_date],
                "remaining_dates": lodo["n_dates"],
                "equal_date_excess": lodo["equal_date_excess"],
                "pooled_excess": lodo["pooled_excess"],
            }
        # Half-width sensitivity
        bw_sens = {}
        for d_alt in (0.015, 0.025):
            alt = score_ratios_by_date(ratios_by_date, targets, d_alt)
            bw_sens[f"delta_{d_alt:.3f}"] = {
                "equal_date_excess": alt["equal_date_excess"],
                "equal_date_density_excess": alt["equal_date_density_excess"],
                "pooled_excess": alt["pooled_excess"],
            }
        out["bandwidth_sensitivity"] = bw_sens

    return out


# ---- Added after scoring, 2026-12-27. Not in the plan. Written by --after. ----
AFTER_SEED = SEED + 1  # new shuffles, not those of the planned test
AFTER_NULL = 999
AFTER_NULL_S782M_H2 = 9999
PLANT_NULL = 199


def ratios_of(codas: list[dict[str, Any]]) -> dict[str, list[float]]:
    by_date: dict[str, list[float]] = defaultdict(list)
    for c in codas:
        g = c["icis"]
        by_date[c["date_unit"]].extend(a / (a + b) for a, b in zip(g, g[1:]))
    return by_date


def shuffle_each_ratio(codas: list[dict[str, Any]], targets: list[tuple[str, float]], n_null: int) -> dict[str, Any]:
    """The planned shuffle, scored for each ratio alone and for their sum."""
    bins = []
    for j, (_, on_lo, on_hi, lf_lo, lf_hi, rf_lo, rf_hi) in enumerate(build_bins(targets, PRIMARY_DELTA)):
        bins += [(on_lo, on_hi, j, 1.0), (lf_lo, lf_hi, j, -0.5), (rf_lo, rf_hi, j, -0.5)]
    # Two ratios can share a flank (1:3 and 1:2 share the one at 7/24), so one place can count for both.
    cuts = sorted({x for lo, hi, _, _ in bins for x in (lo, math.nextafter(hi, 1.0))})
    slot = [[]] + [[(j, w) for lo, hi, j, w in bins if lo <= x <= hi] for x in cuts]

    strata: dict[tuple[str, int], list[list[float]]] = defaultdict(list)
    for c in codas:
        strata[(c["date_unit"], c["nclicks"])].append(c["icis"])
    groups = [(d, [list(col) for col in zip(*strata[(d, n)])]) for d, n in sorted(strata)]
    n_ratios: dict[str, int] = defaultdict(int)
    for d, cols in groups:
        n_ratios[d] += len(cols[0]) * (len(cols) - 1)

    def score() -> list[float]:
        by_date = {d: [0.0] * len(targets) for d in n_ratios}
        for d, cols in groups:
            for left, right in zip(cols, cols[1:]):
                for a, b in zip(left, right):
                    for j, w in slot[bisect.bisect_right(cuts, a / (a + b))]:
                        by_date[d][j] += w
        each = [sum(v[j] / n_ratios[d] for d, v in by_date.items()) / len(n_ratios) for j in range(len(targets))]
        return each + [sum(sum(v) / n_ratios[d] for d, v in by_date.items()) / len(n_ratios)]

    observed = score()
    rng = random.Random(AFTER_SEED)
    above = [0] * len(observed)
    total = [0.0] * len(observed)
    for _ in range(n_null):
        for _, cols in groups:
            if len(cols[0]) >= 2:
                for col in cols:
                    rng.shuffle(col)
        for j, x in enumerate(score()):
            total[j] += x
            above[j] += x >= observed[j]
    names = [name for name, _ in targets] + ["sum"]
    return {
        name: {"equal_date_excess": observed[j], "null_mean": total[j] / n_null, "n_null": n_null, "p_value": (1 + above[j]) / (n_null + 1)}
        for j, name in enumerate(names)
    }


def interval(codas: list[dict[str, Any]], targets: list[tuple[str, float]]) -> list[float]:
    base = score_ratios_by_date(ratios_of(codas), targets, PRIMARY_DELTA)
    b = run_bootstrap(base["_date_excesses"], base["_date_n_ratios"], base["_date_on_counts"], base["_date_flank_counts"], N_BOOT, SEED)
    return [b["eq_ci_lo"], b["eq_ci_hi"]]


def leave_each_date_out(codas: list[dict[str, Any]], targets: list[tuple[str, float]]) -> dict[str, float]:
    base = score_ratios_by_date(ratios_of(codas), targets, PRIMARY_DELTA)["_date_excesses"]
    dates = sorted({c["date_unit"] for c in codas})
    return {d: (sum(base) - e) / (len(base) - 1) for d, e in zip(dates, base)}


def planted(codas: list[dict[str, Any]], gaps: tuple[int, ...], spread: float | None) -> dict[str, Any]:
    """Locked codas on the dates and in the numbers of the given ones. Tempo: own duration, or random with this spread."""
    rng = random.Random(AFTER_SEED)
    out = []
    for c in codas:
        t = sum(c["icis"]) if spread is None else math.exp(rng.gauss(0.0, spread))
        out.append({"date_unit": c["date_unit"], "nclicks": len(gaps) + 1, "icis": [t * g / sum(gaps) for g in gaps]})
    r = shuffle_each_ratio(out, TARGETS_NONISO, PLANT_NULL)["1:2"]
    return {**r, "share_kept_by_null": r["null_mean"] / r["equal_date_excess"]}


def after_scoring(data: dict[str, list[dict[str, Any]]]) -> dict[str, Any]:
    uneven = {ds: [c for c in codas if max(c["icis"]) / min(c["icis"]) >= REGULAR_RATIO_CUTOFF] for ds, codas in data.items()}
    out: dict[str, Any] = {"note": "Added after scoring. Not in the plan.", "seed": AFTER_SEED, "each_ratio": {}, "leave_each_date_out_h2": {}}
    for ds, codas in data.items():
        h1 = shuffle_each_ratio(codas, TARGETS_ALL, AFTER_NULL)
        h2 = shuffle_each_ratio(uneven[ds], TARGETS_NONISO, AFTER_NULL_S782M_H2 if ds == "S782M" else AFTER_NULL)
        row = {"1:1": h1["1:1"], **{name: h2[name] for name, _ in TARGETS_NONISO}}
        for name, t in TARGETS_ALL:
            row[name]["ci"] = interval(codas if name == "1:1" else uneven[ds], [(name, t)])
            row[name]["meets_limits"] = (
                row[name]["equal_date_excess"] > (0.020 if name == "1:1" else 0.010)
                and row[name]["ci"][0] > 0
                and row[name]["p_value"] <= 0.05
            )
        out["each_ratio"][ds] = {**row, "h1_sum": h1["sum"], "h2_sum": h2["sum"]}
        left = leave_each_date_out(uneven[ds], TARGETS_NONISO)
        out["leave_each_date_out_h2"][ds] = {
            f"{end}_without": [d, left[d]] for end, d in (("lowest", min(left, key=left.get)), ("highest", max(left, key=left.get)))
        }

    four = [c for c in uneven["S782M"] if c["nclicks"] == 4]
    out["planted_s782m"] = {
        **{f"1:2, tempo spread {s:.0%}": planted(uneven["S782M"], (1, 2), s) for s in (0.03, 0.05, 0.10)},
        **{f"1:1:2, tempo spread {s:.0%}": planted(four, (1, 1, 2), s) for s in (0.03, 0.05, 0.10)},
        "1:1:2, own durations": planted(four, (1, 1, 2), None),
    }

    no115 = [c for c in uneven["S19A"] if c["date_unit"] != "sw115"]
    r = shuffle_each_ratio(no115, TARGETS_NONISO, AFTER_NULL)
    out["s19a_without_sw115_h2"] = {
        "dropped_codas": len(uneven["S19A"]) - len(no115),
        "sum": {**r["sum"], "ci": interval(no115, TARGETS_NONISO)},
        "2:1": {**r["2:1"], "ci": interval(no115, [TARGETS_NONISO[2]])},
    }

    s01: dict[tuple[str, int], list[list[float]]] = defaultdict(list)
    for c in data["S01"]:
        s01[(c["date_unit"], c["nclicks"])].append(c["icis"])
    twin = sum(
        any(max(abs(a - b) for a, b in zip(c["icis"], g)) <= DUP_TOL_S for g in s01[(c["date_iso"], c["nclicks"])])
        for c in data["S19A"]
    )
    out["s19a_codas_also_in_s01"] = {"matched": twin, "of": len(data["S19A"])}

    window = lambda c: "1992-06" <= c["date_unit"][:7] <= "1993-04"
    out["s02_without_1992_06_to_1993_04"] = {
        "dropped_codas": sum(map(window, data["S02"])),
        "h1": shuffle_each_ratio([c for c in data["S02"] if not window(c)], TARGETS_ALL, PLANT_NULL)["sum"],
        "h2": shuffle_each_ratio([c for c in uneven["S02"] if not window(c)], TARGETS_NONISO, PLANT_NULL)["sum"],
    }
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Score W2-2 rhythm-ratio quantization across 5 datasets.")
    parser.add_argument("--inputs-dir", type=Path, required=True, help="Directory containing S02/, S782M/, S01/, S03/, S19A/")
    parser.add_argument("--out", type=Path, required=True, help="Output JSON path")
    parser.add_argument("--after", action="store_true", help="Write the analyses added after scoring instead of the planned ones")
    args = parser.parse_args()

    if args.after:
        data = {}
        for ds_id, (rel_path, expected_sha, _) in EXPECTED_FILES.items():
            if sha256_file(args.inputs_dir / rel_path) != expected_sha:
                raise ValueError(f"SHA-256 mismatch for {ds_id}")
            data[ds_id] = LOADERS[ds_id](args.inputs_dir / rel_path)[0]
        args.out.write_text(json.dumps(after_scoring(data), indent=2) + "\n", encoding="utf-8")
        return

    results: dict[str, Any] = {
        "protocol": {
            "seed": SEED,
            "n_null": N_NULL,
            "n_boot": N_BOOT,
            "min_ici_s": MIN_ICI_S,
            "dup_tol_s": DUP_TOL_S,
            "regular_ratio_cutoff": REGULAR_RATIO_CUTOFF,
            "primary_delta": PRIMARY_DELTA,
            "flank_offset": FLANK_OFFSET,
            "h1_targets": [name for name, _ in TARGETS_ALL],
            "h2_targets": [name for name, _ in TARGETS_NONISO],
        },
        "datasets": {},
    }

    h1_pass_datasets: list[str] = []
    h2_pass_datasets: list[str] = []
    h2_pass_basins: set[str] = set()

    for ds_id, (rel_path, expected_sha, basin) in EXPECTED_FILES.items():
        fpath = args.inputs_dir / rel_path
        if not fpath.is_file():
            raise FileNotFoundError(f"Missing input file for {ds_id}: {rel_path}")
        actual_sha = sha256_file(fpath)
        if actual_sha != expected_sha:
            raise ValueError(f"SHA-256 mismatch for {ds_id}: got {actual_sha}, expected {expected_sha}")

        codas, stats = LOADERS[ds_id](fpath)
        regular_codas = []
        nonregular_codas = []
        for c in codas:
            icis = c["icis"]
            if max(icis) / min(icis) < REGULAR_RATIO_CUTOFF:
                regular_codas.append(c)
            else:
                nonregular_codas.append(c)

        h1 = evaluate_subset(codas, TARGETS_ALL, PRIMARY_DELTA, run_null_and_boot=True)
        h2 = evaluate_subset(nonregular_codas, TARGETS_NONISO, PRIMARY_DELTA, run_null_and_boot=True)

        h1_pass = (
            h1["equal_date_excess"] > 0.020
            and h1["bootstrap"]["eq_ci_lo"] > 0.0
            and h1["cross_coda_null"]["p_value"] <= 0.05
        )
        h2_pass = (
            h2["equal_date_excess"] > 0.010
            and h2["bootstrap"]["eq_ci_lo"] > 0.0
            and h2["cross_coda_null"]["p_value"] <= 0.05
        )
        h1["pass"] = h1_pass
        h2["pass"] = h2_pass

        if h1_pass:
            h1_pass_datasets.append(ds_id)
        if h2_pass:
            h2_pass_datasets.append(ds_id)
            h2_pass_basins.add(basin)

        ds_entry: dict[str, Any] = {
            "source_id": ds_id,
            "file": rel_path,
            "sha256": actual_sha,
            "basin": basin,
            "cleaning": stats,
            "n_regular_codas": len(regular_codas),
            "n_nonregular_codas": len(nonregular_codas),
            "frac_regular_codas": len(regular_codas) / len(codas) if codas else 0.0,
            "h1_all_5": h1,
            "h2_noniso_4": h2,
        }

        if ds_id == "S02":
            by_clan_all: dict[str, list[dict[str, Any]]] = defaultdict(list)
            by_clan_nonreg: dict[str, list[dict[str, Any]]] = defaultdict(list)
            for c in codas:
                by_clan_all[c["clan"]].append(c)
            for c in nonregular_codas:
                by_clan_nonreg[c["clan"]].append(c)
            clan_summary = {}
            for clan in sorted(by_clan_all):
                c_h1 = evaluate_subset(by_clan_all[clan], TARGETS_ALL, PRIMARY_DELTA, run_null_and_boot=False)
                c_h2 = evaluate_subset(by_clan_nonreg[clan], TARGETS_NONISO, PRIMARY_DELTA, run_null_and_boot=False)
                clan_summary[clan] = {
                    "n_codas": len(by_clan_all[clan]),
                    "n_nonregular_codas": len(by_clan_nonreg[clan]),
                    "h1_equal_date_excess": c_h1["equal_date_excess"],
                    "h2_equal_date_excess": c_h2["equal_date_excess"],
                    "h2_pooled_excess": c_h2["pooled_excess"],
                    "h2_n_dates": c_h2["n_dates"],
                }
            ds_entry["s02_by_clan"] = clan_summary

        results["datasets"][ds_id] = ds_entry

    h2_lodo_positive = sum(
        1
        for ds_id in h2_pass_datasets
        if results["datasets"][ds_id]["h2_noniso_4"].get("leave_largest_date_out", {}).get("equal_date_excess", 0.0) > 0.0
    )

    if len(h2_pass_datasets) >= 4 and len(h2_pass_basins) >= 3 and h2_lodo_positive >= 4:
        verdict = "SUPPORTED"
    # The plan names these three labels but gives no rule that separates them.
    # The rule below was written with this program, after the plan was frozen.
    elif len(h1_pass_datasets) >= 4 and len(h2_pass_datasets) == 0:
        verdict = "ISOCHRONY_ONLY"
    elif len(h2_pass_datasets) > 0:
        verdict = "MIXED"
    else:
        verdict = "NULL"

    results["summary"] = {
        "h1_pass_count": len(h1_pass_datasets),
        "h1_pass_datasets": h1_pass_datasets,
        "h2_pass_count": len(h2_pass_datasets),
        "h2_pass_datasets": h2_pass_datasets,
        "h2_pass_basins": sorted(h2_pass_basins),
        "overall_verdict": verdict,
    }

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(results, indent=2, sort_keys=False) + "\n", encoding="utf-8")
    print(f"VERDICT: {verdict} (H1 pass {len(h1_pass_datasets)}/5: {h1_pass_datasets}; H2 pass {len(h2_pass_datasets)}/5: {h2_pass_datasets})")


if __name__ == "__main__":
    main()
