#!/usr/bin/env python3
"""Pre-registered scorer for within-whale and matched-type retrospective
length-conditioned closing-gap scaling (T6 follow-up to T-1291 / #2850).

Standard library only (Python 3.11+). Reads pinned S19A and S01 CSVs outside
the checkout, verifies SHA-256 digests, runs all 6 pre-registered subsets from
experiments/opening-tempo-within-whale/plan.md, and writes results.json.

Usage:
    python3 -I experiments/opening-tempo-within-whale/score.py \
        "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" \
        "$D/S01/DominicaCodas.csv" \
        --out experiments/opening-tempo-within-whale/results.json
"""
from __future__ import annotations

import argparse
import csv
import datetime
import hashlib
import json
import math
import random
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

EXPECTED_SHAS = {
    "S19A": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "S01": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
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

UNCLASSIFIED_TYPES = frozenset({"", "noise", "-noise", "i", "na", "#n/a"})
MIN_NCLICKS = 4
MAX_NCLICKS = 10
MIN_GAP_S = 0.015
DUP_TOL_S = 0.002
MIN_TRAIN_CELL_N = 2
MIN_HET_CELL_N = 10
BOOT_B = 1000
BOOT_SEED = 20261225
SHUFFLE_R = 199
SHUFFLE_SEED = 20261226


@dataclass(frozen=True)
class CodaRow:
    row_idx: int
    date: str
    tag: str
    tag_day: str
    idn: int
    clan: str
    coda_type: str
    nclicks: int
    gaps: tuple[float, ...]
    x_open: float
    y_close: float


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest().lower()


def parse_float(val: str | None) -> float | None:
    s = (val or "").strip()
    if not s:
        return None
    try:
        v = float(s)
        return v if math.isfinite(v) else None
    except ValueError:
        return None


def parse_int_exact(val: str | None) -> int | None:
    v = parse_float(val)
    if v is None:
        return None
    r = round(v)
    if abs(v - r) > 1e-9:
        return None
    return int(r)


def is_unclassified_type(val: str | None) -> bool:
    ct = (val or "").strip().lower()
    return ct in UNCLASSIFIED_TYPES or ct.endswith("-noise")


def normalize_date_iso(raw_date: str | None, replace_hebrew: bool = False) -> tuple[str | None, bool]:
    s = (raw_date or "").strip()
    if not s:
        return None, False
    had_non_ascii = any(ord(ch) > 127 for ch in s)
    if replace_hebrew:
        for heb, num in HEBREW_MONTHS.items():
            if heb in s:
                s = s.replace(heb, num)
    s = s.replace("/", "-")
    parts = s.split("-")
    if len(parts) != 3:
        return None, had_non_ascii
    try:
        if len(parts[0]) == 4:
            year, month, day = int(parts[0]), int(parts[1]), int(parts[2])
        else:
            day, month, year = int(parts[0]), int(parts[1]), int(parts[2])
        dt = datetime.date(year, month, day)
        return dt.isoformat(), had_non_ascii
    except ValueError:
        return None, had_non_ascii


def tag_day_key(tag: str) -> str:
    t = tag.strip()
    return t[:-1] if len(t) >= 2 and t[-1].isalpha() else t


def extract_gaps_and_xy(row: dict[str, str], nclicks: int) -> tuple[tuple[float, ...], float, float] | None:
    m = nclicks - 1
    gaps: list[float] = []
    for k in range(1, m + 1):
        v = parse_float(row.get(f"ICI{k}"))
        if v is None or v < MIN_GAP_S:
            return None
        gaps.append(v)
    open_gaps = gaps[: m - 2]
    x_open = math.log(sum(open_gaps) / len(open_gaps))
    y_close = math.log(gaps[m - 1])
    return tuple(gaps), x_open, y_close


def load_s19a(path: Path, exclude_tag_lower: str | None = None) -> tuple[list[CodaRow], dict[str, int]]:
    counts: dict[str, int] = defaultdict(int)
    rows: list[CodaRow] = []
    with path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for idx, r in enumerate(reader, start=1):
            counts["total_rows"] += 1
            tag = (r.get("Tag") or "").strip()
            if exclude_tag_lower is not None and tag.lower() == exclude_tag_lower:
                counts["excluded_tag"] += 1
                continue
            focal = parse_float(r.get("Focal"))
            if focal != 1.0:
                counts["excluded_non_focal"] += 1
                continue
            iso_date, had_non_ascii = normalize_date_iso(r.get("Date"), replace_hebrew=True)
            if had_non_ascii:
                counts["hebrew_or_non_ascii_dates"] += 1
            if iso_date is None:
                counts["excluded_bad_date"] += 1
                continue
            nc = parse_int_exact(r.get("nClicks"))
            if nc is None or nc < MIN_NCLICKS or nc > MAX_NCLICKS:
                counts["excluded_nclicks"] += 1
                continue
            ct = (r.get("guy_coda_type") or "").strip()
            if is_unclassified_type(ct):
                counts["excluded_unclassified_type"] += 1
                continue
            parsed = extract_gaps_and_xy(r, nc)
            if parsed is None:
                counts["excluded_bad_or_short_ici"] += 1
                continue
            gaps, x_open, y_close = parsed
            idn_val = parse_int_exact(r.get("IDN"))
            idn = idn_val if (idn_val is not None and idn_val > 0) else 0
            rows.append(
                CodaRow(
                    row_idx=idx,
                    date=iso_date,
                    tag=tag,
                    tag_day=tag_day_key(tag),
                    idn=idn,
                    clan="",
                    coda_type=ct,
                    nclicks=nc,
                    gaps=gaps,
                    x_open=x_open,
                    y_close=y_close,
                )
            )
    counts["eligible_focal_pre_dedup"] = len(rows)
    return rows, dict(counts)


def dedup_s19a_cross_tag(rows: list[CodaRow]) -> tuple[list[CodaRow], list[CodaRow], dict[str, int]]:
    """Detect cross-tag duplicates within (tag_day, nclicks) at tol <= DUP_TOL_S.
    Returns (keep_one_rows, drop_both_rows, dedup_stats).
    """
    by_group: dict[tuple[str, int], list[int]] = defaultdict(list)
    for pos, r in enumerate(rows):
        by_group[(r.tag_day, r.nclicks)].append(pos)

    parent = list(range(len(rows)))

    def find(a: int) -> int:
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    def union(a: int, b: int) -> None:
        ra, rb = find(a), find(b)
        if ra != rb:
            if rows[ra].row_idx < rows[rb].row_idx:
                parent[rb] = ra
            else:
                parent[ra] = rb

    flagged: set[int] = set()
    pair_count = 0
    for idxs in by_group.values():
        n = len(idxs)
        for i in range(n):
            pi = idxs[i]
            ri = rows[pi]
            gi = ri.gaps
            for j in range(i + 1, n):
                pj = idxs[j]
                rj = rows[pj]
                if ri.tag == rj.tag:
                    continue
                if max(abs(a - b) for a, b in zip(gi, rj.gaps)) <= DUP_TOL_S:
                    flagged.add(pi)
                    flagged.add(pj)
                    union(pi, pj)
                    pair_count += 1

    keep_one: list[CodaRow] = []
    drop_both: list[CodaRow] = []
    for pos, r in enumerate(rows):
        if pos not in flagged:
            keep_one.append(r)
            drop_both.append(r)
        elif find(pos) == pos:
            keep_one.append(r)

    stats = {
        "cross_tag_dup_pairs": pair_count,
        "cross_tag_dup_flagged_rows": len(flagged),
        "cross_tag_keep_one_dropped": len(rows) - len(keep_one),
        "cross_tag_drop_both_dropped": len(rows) - len(drop_both),
    }
    return keep_one, drop_both, stats


def load_s01(path: Path) -> tuple[list[CodaRow], dict[str, int]]:
    counts: dict[str, int] = defaultdict(int)
    rows: list[CodaRow] = []
    with path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for idx, r in enumerate(reader, start=1):
            counts["total_rows"] += 1
            iso_date, _ = normalize_date_iso(r.get("Date"), replace_hebrew=False)
            if iso_date is None:
                counts["excluded_bad_date"] += 1
                continue
            nc = parse_int_exact(r.get("nClicks"))
            if nc is None or nc < MIN_NCLICKS or nc > MAX_NCLICKS:
                counts["excluded_nclicks"] += 1
                continue
            ct = (r.get("CodaType") or "").strip()
            if is_unclassified_type(ct):
                counts["excluded_unclassified_type"] += 1
                continue
            parsed = extract_gaps_and_xy(r, nc)
            if parsed is None:
                counts["excluded_bad_or_short_ici"] += 1
                continue
            gaps, x_open, y_close = parsed
            idn_val = parse_int_exact(r.get("IDN"))
            idn = idn_val if (idn_val is not None and idn_val > 0) else 0
            clan = (r.get("Clan") or "").strip().upper()
            rows.append(
                CodaRow(
                    row_idx=idx,
                    date=iso_date,
                    tag="",
                    tag_day="",
                    idn=idn,
                    clan=clan,
                    coda_type=ct,
                    nclicks=nc,
                    gaps=gaps,
                    x_open=x_open,
                    y_close=y_close,
                )
            )
    counts["eligible_classified_rows"] = len(rows)
    return rows, dict(counts)


def percentile_linear(sorted_vals: list[float], p: float) -> float:
    n = len(sorted_vals)
    if n == 0:
        return math.nan
    if n == 1:
        return sorted_vals[0]
    idx = p * (n - 1)
    lo = int(math.floor(idx))
    hi = int(math.ceil(idx))
    if lo == hi:
        return sorted_vals[lo]
    frac = idx - lo
    return sorted_vals[lo] + frac * (sorted_vals[hi] - sorted_vals[lo])


def evaluate_lodo(
    items: list[tuple[str, str, float, float]],
) -> dict:
    """Run exact LODO M0 vs M1 using cell-centered sufficient statistics.
    items: list of (date, cell_key, x, y).
    """
    # Compute global cell means to shift u = x - x0_c, v = y - y0_c (prevents cancellation)
    cell_x_sum: dict[str, float] = defaultdict(float)
    cell_y_sum: dict[str, float] = defaultdict(float)
    cell_n_all: dict[str, int] = defaultdict(int)
    for d, c, x, y in items:
        cell_n_all[c] += 1
        cell_x_sum[c] += x
        cell_y_sum[c] += y
    x0 = {c: cell_x_sum[c] / n for c, n in cell_n_all.items()}
    y0 = {c: cell_y_sum[c] / n for c, n in cell_n_all.items()}

    # Global cell sums in shifted coordinates (sum_u = 0, sum_v = 0)
    tot_n: dict[str, int] = defaultdict(int)
    tot_u: dict[str, float] = defaultdict(float)
    tot_v: dict[str, float] = defaultdict(float)
    tot_uu: dict[str, float] = defaultdict(float)
    tot_uv: dict[str, float] = defaultdict(float)

    # Per-date, per-cell sums and row lists
    dc_stats: dict[str, dict[str, list[float]]] = defaultdict(dict)
    by_date_rows: dict[str, list[tuple[str, float, float]]] = defaultdict(list)

    for d, c, x, y in items:
        u = x - x0[c]
        v = y - y0[c]
        tot_n[c] += 1
        tot_u[c] += u
        tot_v[c] += v
        tot_uu[c] += u * u
        tot_uv[c] += u * v
        by_date_rows[d].append((c, x, y))
        st = dc_stats[d].get(c)
        if st is None:
            dc_stats[d][c] = [1, u, v, u * u, u * v]
        else:
            st[0] += 1
            st[1] += u
            st[2] += v
            st[3] += u * u
            st[4] += u * v

    # Full-sample pooled within-cell OLS
    full_sxx = 0.0
    full_sxy = 0.0
    full_n_rows = 0
    full_n_cells = 0
    for c, n in tot_n.items():
        if n >= MIN_TRAIN_CELL_N:
            su, sv = tot_u[c], tot_v[c]
            full_sxx += tot_uu[c] - (su * su) / n
            full_sxy += tot_uv[c] - (su * sv) / n
            full_n_rows += n
            full_n_cells += 1
    full_beta = (full_sxy / full_sxx) if full_sxx > 1e-12 else 0.0

    # Precompute global sum of within-cell sxx and sxy for all cells with n >= 2
    # For each held-out date d, only cells touched on date d change!
    cell_contrib_sxx: dict[str, float] = {}
    cell_contrib_sxy: dict[str, float] = {}
    for c, n in tot_n.items():
        if n >= MIN_TRAIN_CELL_N:
            su, sv = tot_u[c], tot_v[c]
            cell_contrib_sxx[c] = tot_uu[c] - (su * su) / n
            cell_contrib_sxy[c] = tot_uv[c] - (su * sv) / n
        else:
            cell_contrib_sxx[c] = 0.0
            cell_contrib_sxy[c] = 0.0

    dates_sorted = sorted(by_date_rows.keys())
    per_date: list[dict] = []
    n_rows_scored = 0
    n_rows_abstained = 0
    n_dates_abstained = 0

    for d in dates_sorted:
        touched = dc_stats[d]
        sxx_fold = full_sxx
        sxy_fold = full_sxy
        train_means: dict[str, tuple[float, float]] = {}

        for c, st in touched.items():
            n_rem = tot_n[c] - int(st[0])
            sxx_fold -= cell_contrib_sxx[c]
            sxy_fold -= cell_contrib_sxy[c]
            if n_rem >= MIN_TRAIN_CELL_N:
                su_rem = tot_u[c] - st[1]
                sv_rem = tot_v[c] - st[2]
                suu_rem = tot_uu[c] - st[3]
                suv_rem = tot_uv[c] - st[4]
                sxx_fold += suu_rem - (su_rem * su_rem) / n_rem
                sxy_fold += suv_rem - (su_rem * sv_rem) / n_rem
                train_means[c] = (x0[c] + su_rem / n_rem, y0[c] + sv_rem / n_rem)

        beta_fold = (sxy_fold / sxx_fold) if sxx_fold > 1e-12 else 0.0

        err0_sum = 0.0
        err1_sum = 0.0
        d_scored = 0
        d_abstained = 0
        for c, x, y in by_date_rows[d]:
            tm = train_means.get(c)
            if tm is None:
                d_abstained += 1
                continue
            xbar_c, ybar_c = tm
            yhat0 = ybar_c
            yhat1 = ybar_c + beta_fold * (x - xbar_c)
            err0_sum += abs(y - yhat0)
            err1_sum += abs(y - yhat1)
            d_scored += 1

        n_rows_scored += d_scored
        n_rows_abstained += d_abstained
        if d_scored == 0:
            n_dates_abstained += 1
            continue
        mae0 = err0_sum / d_scored
        mae1 = err1_sum / d_scored
        per_date.append(
            {
                "date": d,
                "n_scored": d_scored,
                "n_abstained": d_abstained,
                "beta_fold": beta_fold,
                "mae_0": mae0,
                "mae_1": mae1,
                "delta_mae": mae0 - mae1,
            }
        )

    n_scored_dates = len(per_date)
    lodo_mae_0 = sum(r["mae_0"] for r in per_date) / n_scored_dates if n_scored_dates else math.nan
    lodo_mae_1 = sum(r["mae_1"] for r in per_date) / n_scored_dates if n_scored_dates else math.nan
    lodo_delta = sum(r["delta_mae"] for r in per_date) / n_scored_dates if n_scored_dates else math.nan

    return {
        "n_rows": len(items),
        "n_dates": len(dates_sorted),
        "n_cells": len(tot_n),
        "n_dates_scored": n_scored_dates,
        "n_dates_abstained": n_dates_abstained,
        "n_rows_scored": n_rows_scored,
        "n_rows_abstained": n_rows_abstained,
        "lodo_mae_0": lodo_mae_0,
        "lodo_mae_1": lodo_mae_1,
        "lodo_delta_mae": lodo_delta,
        "dates_won": sum(1 for r in per_date if r["delta_mae"] > 0.0),
        "dates_lost": sum(1 for r in per_date if r["delta_mae"] < 0.0),
        "dates_tied": sum(1 for r in per_date if r["delta_mae"] == 0.0),
        "pooled_beta": full_beta,
        "pooled_n_rows": full_n_rows,
        "pooled_n_cells": full_n_cells,
        "pooled_sxx": full_sxx,
        "pooled_sxy": full_sxy,
        "per_date": per_date,
        "_dc_stats": dc_stats,
        "_dates_sorted": dates_sorted,
    }


def date_bootstrap_delta_mae(per_date: list[dict], n_boot: int, seed: int) -> list[float]:
    deltas = [r["delta_mae"] for r in per_date]
    n = len(deltas)
    if n == 0:
        return [math.nan, math.nan]
    rng = random.Random(seed)
    boot_means: list[float] = []
    for _ in range(n_boot):
        s = 0.0
        for _ in range(n):
            s += deltas[rng.randrange(n)]
        boot_means.append(s / n)
    boot_means.sort()
    return [percentile_linear(boot_means, 0.025), percentile_linear(boot_means, 0.975)]


def date_cluster_refit_beta_ci(
    dc_stats: dict[str, dict[str, list[float]]],
    dates_sorted: list[str],
    n_boot: int,
    seed: int,
) -> dict:
    """Resample dates with replacement and REFIT pooled within-cell OLS beta from scratch."""
    n_dates = len(dates_sorted)
    if n_dates == 0:
        return {"ci95": [math.nan, math.nan], "n_valid_draws": 0, "boot_mean": math.nan, "boot_sd": math.nan}
    # Convert per-date dicts to lists of tuples for fast iteration
    date_tuples = [
        [(c, int(st[0]), st[1], st[2], st[3], st[4]) for c, st in dc_stats[d].items()]
        for d in dates_sorted
    ]
    rng = random.Random(seed)
    betas: list[float] = []
    for _ in range(n_boot):
        # Count multiplicity of each sampled date
        mult: dict[int, int] = defaultdict(int)
        for _ in range(n_dates):
            mult[rng.randrange(n_dates)] += 1
        c_n: dict[str, int] = defaultdict(int)
        c_u: dict[str, float] = defaultdict(float)
        c_v: dict[str, float] = defaultdict(float)
        c_uu: dict[str, float] = defaultdict(float)
        c_uv: dict[str, float] = defaultdict(float)
        for d_idx, w in mult.items():
            for c, n, su, sv, suu, suv in date_tuples[d_idx]:
                c_n[c] += w * n
                c_u[c] += w * su
                c_v[c] += w * sv
                c_uu[c] += w * suu
                c_uv[c] += w * suv
        sxx = 0.0
        sxy = 0.0
        for c, n in c_n.items():
            if n >= MIN_TRAIN_CELL_N:
                su = c_u[c]
                sv = c_v[c]
                sxx += c_uu[c] - (su * su) / n
                sxy += c_uv[c] - (su * sv) / n
        if sxx > 1e-12:
            betas.append(sxy / sxx)
    betas.sort()
    b_mean = sum(betas) / len(betas) if betas else math.nan
    b_sd = (
        math.sqrt(sum((b - b_mean) ** 2 for b in betas) / (len(betas) - 1))
        if len(betas) >= 2
        else math.nan
    )
    return {
        "ci95": [percentile_linear(betas, 0.025), percentile_linear(betas, 0.975)],
        "n_valid_draws": len(betas),
        "boot_mean": b_mean,
        "boot_sd": b_sd,
    }


def run_within_date_cell_shuffle_null(
    items: list[tuple[str, str, float, float]],
    obs_delta_mae: float,
    n_draws: int,
    seed: int,
) -> dict:
    """199-draw within-(date, cell) last-gap shuffle null.
    Permutes y within each (date, cell) group of size >= 2; re-runs exact LODO M0 vs M1.
    """
    # Group items by (date, cell) in deterministic sorted order
    by_dc: dict[tuple[str, str], list[tuple[float, float]]] = defaultdict(list)
    for d, c, x, y in items:
        by_dc[(d, c)].append((x, y))
    dc_keys = sorted(by_dc.keys())
    dc_xs = [tuple(p[0] for p in by_dc[k]) for k in dc_keys]
    dc_ys_orig = [list(p[1] for p in by_dc[k]) for k in dc_keys]

    # Precompute invariants (since permuting y within (date, cell) preserves n, sum_x, sum_y, sum_xx!)
    cell_x_sum: dict[str, float] = defaultdict(float)
    cell_y_sum: dict[str, float] = defaultdict(float)
    cell_n_all: dict[str, int] = defaultdict(int)
    for (d, c), pairs in by_dc.items():
        cell_n_all[c] += len(pairs)
        for x, y in pairs:
            cell_x_sum[c] += x
            cell_y_sum[c] += y
    x0 = {c: cell_x_sum[c] / n for c, n in cell_n_all.items()}
    y0 = {c: cell_y_sum[c] / n for c, n in cell_n_all.items()}

    # Precompute shifted u = x - x0[c], v_orig = y - y0[c], and invariant LODO quantities
    dc_us = [tuple(x - x0[dc_keys[i][1]] for x in dc_xs[i]) for i in range(len(dc_keys))]
    dc_vs_orig = [list(y - y0[dc_keys[i][1]] for y in dc_ys_orig[i]) for i in range(len(dc_keys))]

    tot_u: dict[str, float] = defaultdict(float)
    tot_v: dict[str, float] = defaultdict(float)
    tot_uu: dict[str, float] = defaultdict(float)
    dc_u_sum: list[float] = []
    dc_v_sum: list[float] = []
    dc_uu_sum: list[float] = []
    by_date_dc_indices: dict[str, list[int]] = defaultdict(list)

    for idx, (d, c) in enumerate(dc_keys):
        us = dc_us[idx]
        vs = dc_vs_orig[idx]
        su = sum(us)
        sv = sum(vs)
        suu = sum(u * u for u in us)
        tot_u[c] += su
        tot_v[c] += sv
        tot_uu[c] += suu
        dc_u_sum.append(su)
        dc_v_sum.append(sv)
        dc_uu_sum.append(suu)
        by_date_dc_indices[d].append(idx)

    # Precompute fold-invariant sxx_fold, train_means, and mae_0 per scored date
    full_sxx = 0.0
    cell_contrib_sxx: dict[str, float] = {}
    for c, n in cell_n_all.items():
        if n >= MIN_TRAIN_CELL_N:
            su = tot_u[c]
            val = tot_uu[c] - (su * su) / n
            cell_contrib_sxx[c] = val
            full_sxx += val
        else:
            cell_contrib_sxx[c] = 0.0

    dates_sorted = sorted(by_date_dc_indices.keys())
    fold_info: list[tuple[str, float, list[tuple[int, str, int, float, float, float]], int, float]] = []
    # Each entry: (date, sxx_fold, [(dc_idx, c, n_rem, su_rem, sv_rem, xbar_c, ybar_c)...], d_scored, mae0)
    # Wait: store compactly
    scored_folds = []
    for d in dates_sorted:
        d_idxs = by_date_dc_indices[d]
        sxx_fold = full_sxx
        touched_info = []
        d_scored = 0
        err0_sum = 0.0
        for dc_idx in d_idxs:
            _, c = dc_keys[dc_idx]
            n_dc = len(dc_xs[dc_idx])
            n_rem = cell_n_all[c] - n_dc
            sxx_fold -= cell_contrib_sxx[c]
            if n_rem >= MIN_TRAIN_CELL_N:
                su_rem = tot_u[c] - dc_u_sum[dc_idx]
                sv_rem = tot_v[c] - dc_v_sum[dc_idx]
                suu_rem = tot_uu[c] - dc_uu_sum[dc_idx]
                sxx_fold += suu_rem - (su_rem * su_rem) / n_rem
                xbar_c = x0[c] + su_rem / n_rem
                ybar_c = y0[c] + sv_rem / n_rem
                # Precompute x - xbar_c for rows in this (date, cell)
                dx_list = tuple(x - xbar_c for x in dc_xs[dc_idx])
                err0_sum += sum(abs(y - ybar_c) for y in dc_ys_orig[dc_idx])
                d_scored += n_dc
                touched_info.append((dc_idx, c, n_rem, su_rem, sv_rem, ybar_c, dx_list))
            else:
                touched_info.append((dc_idx, c, n_rem, 0.0, 0.0, 0.0, ()))
        if d_scored > 0:
            scored_folds.append((sxx_fold, touched_info, d_scored, err0_sum / d_scored))

    # Precompute invariant su*sv/n term for each cell with n >= 2
    cell_suv_corr: dict[str, float] = {
        c: (tot_u[c] * tot_v[c]) / n if n >= MIN_TRAIN_CELL_N else 0.0
        for c, n in cell_n_all.items()
    }

    rng = random.Random(seed)
    null_deltas: list[float] = []
    n_ge = 0

    for _ in range(n_draws):
        # Shuffle v (= y - y0[c]) within each (date, cell) of size >= 2
        dc_vs_shuf: list[list[float]] = []
        dc_uv_sum: list[float] = [0.0] * len(dc_keys)
        tot_uv: dict[str, float] = defaultdict(float)
        for idx, (_d, c) in enumerate(dc_keys):
            vs = list(dc_vs_orig[idx])
            if len(vs) >= 2:
                rng.shuffle(vs)
            dc_vs_shuf.append(vs)
            us = dc_us[idx]
            suv = sum(u * v for u, v in zip(us, vs))
            dc_uv_sum[idx] = suv
            tot_uv[c] += suv

        full_sxy = 0.0
        cell_contrib_sxy: dict[str, float] = {}
        for c, n in cell_n_all.items():
            if n >= MIN_TRAIN_CELL_N:
                val = tot_uv[c] - cell_suv_corr[c]
                cell_contrib_sxy[c] = val
                full_sxy += val
            else:
                cell_contrib_sxy[c] = 0.0

        delta_sum = 0.0
        for sxx_fold, touched_info, d_scored, mae0 in scored_folds:
            sxy_fold = full_sxy
            for dc_idx, c, n_rem, su_rem, sv_rem, _ybar_c, _dx_list in touched_info:
                sxy_fold -= cell_contrib_sxy[c]
                if n_rem >= MIN_TRAIN_CELL_N:
                    suv_rem = tot_uv[c] - dc_uv_sum[dc_idx]
                    sxy_fold += suv_rem - (su_rem * sv_rem) / n_rem
            beta_fold = (sxy_fold / sxx_fold) if sxx_fold > 1e-12 else 0.0

            err1_sum = 0.0
            for dc_idx, c, n_rem, _su_rem, _sv_rem, ybar_c, dx_list in touched_info:
                if n_rem < MIN_TRAIN_CELL_N:
                    continue
                y0_c = y0[c]
                vs = dc_vs_shuf[dc_idx]
                for dx, v in zip(dx_list, vs):
                    y_shuf = y0_c + v
                    yhat1 = ybar_c + beta_fold * dx
                    err1_sum += abs(y_shuf - yhat1)
            delta_sum += mae0 - (err1_sum / d_scored)

        d_null = delta_sum / len(scored_folds)
        null_deltas.append(d_null)
        if d_null >= obs_delta_mae - 1e-15:
            n_ge += 1

    null_deltas_sorted = sorted(null_deltas)
    null_mean = sum(null_deltas) / len(null_deltas)
    null_sd = math.sqrt(sum((v - null_mean) ** 2 for v in null_deltas) / (len(null_deltas) - 1))
    return {
        "n_draws": n_draws,
        "seed": seed,
        "p_null": (1 + n_ge) / (n_draws + 1),
        "n_ge_obs": n_ge,
        "null_mean": null_mean,
        "null_sd": null_sd,
        "null_p95": percentile_linear(null_deltas_sorted, 0.95),
        "null_min": null_deltas_sorted[0],
        "null_max": null_deltas_sorted[-1],
        "excess_delta_mae": obs_delta_mae - null_mean,
    }


def compute_cell_heterogeneity(items: list[tuple[str, str, float, float]]) -> dict:
    by_cell: dict[str, list[tuple[str, float, float]]] = defaultdict(list)
    for d, c, x, y in items:
        by_cell[c].append((d, x, y))

    qualifying: list[dict] = []
    for c in sorted(by_cell.keys()):
        rows = by_cell[c]
        n = len(rows)
        if n < MIN_HET_CELL_N:
            continue
        xbar = sum(r[1] for r in rows) / n
        ybar = sum(r[2] for r in rows) / n
        sxx = sum((r[1] - xbar) ** 2 for r in rows)
        if sxx <= 1e-8:
            continue
        syy = sum((r[2] - ybar) ** 2 for r in rows)
        sxy = sum((r[1] - xbar) * (r[2] - ybar) for r in rows)
        beta_c = sxy / sxx
        r_c = (sxy / math.sqrt(sxx * syy)) if syy > 1e-12 else 0.0
        n_dates = len({r[0] for r in rows})
        qualifying.append(
            {
                "cell": c,
                "n_rows": n,
                "n_dates": n_dates,
                "beta": beta_c,
                "r": r_c,
            }
        )

    betas_sorted = sorted(q["beta"] for q in qualifying)
    n_q = len(qualifying)
    n_pos = sum(1 for q in qualifying if q["beta"] > 0.0)
    by_n = sorted(qualifying, key=lambda q: (-q["n_rows"], q["cell"]))
    by_beta = sorted(qualifying, key=lambda q: (q["beta"], q["cell"]))

    return {
        "min_n": MIN_HET_CELL_N,
        "n_qualifying_cells": n_q,
        "n_pos_beta": n_pos,
        "frac_pos_beta": (n_pos / n_q) if n_q else math.nan,
        "median_beta": percentile_linear(betas_sorted, 0.50),
        "q25_beta": percentile_linear(betas_sorted, 0.25),
        "q75_beta": percentile_linear(betas_sorted, 0.75),
        "min_beta": betas_sorted[0] if betas_sorted else math.nan,
        "max_beta": betas_sorted[-1] if betas_sorted else math.nan,
        "top_cells_by_n": by_n[:10],
        "lowest_beta_cells": by_beta[:3],
        "highest_beta_cells": list(reversed(by_beta[-3:])),
    }


def analyze_subset(
    subset_id: str,
    role: str,
    source: str,
    cell_desc: str,
    rows: list[CodaRow],
    cell_fn,
) -> dict:
    items = [(r.date, cell_fn(r), r.x_open, r.y_close) for r in rows]
    lodo = evaluate_lodo(items)
    delta_ci95 = date_bootstrap_delta_mae(lodo["per_date"], BOOT_B, BOOT_SEED)
    beta_refit = date_cluster_refit_beta_ci(lodo["_dc_stats"], lodo["_dates_sorted"], BOOT_B, BOOT_SEED)
    shuffle = run_within_date_cell_shuffle_null(items, lodo["lodo_delta_mae"], SHUFFLE_R, SHUFFLE_SEED)
    het = compute_cell_heterogeneity(items)

    per_date_deltas = sorted(r["delta_mae"] for r in lodo["per_date"])
    worst_dates = sorted(lodo["per_date"], key=lambda r: (r["delta_mae"], r["date"]))[:3]
    best_dates = sorted(lodo["per_date"], key=lambda r: (-r["delta_mae"], r["date"]))[:3]

    return {
        "subset_id": subset_id,
        "role": role,
        "source": source,
        "cell_key": cell_desc,
        "n_rows": lodo["n_rows"],
        "n_dates": lodo["n_dates"],
        "n_cells": lodo["n_cells"],
        "n_dates_scored": lodo["n_dates_scored"],
        "n_dates_abstained": lodo["n_dates_abstained"],
        "n_rows_scored": lodo["n_rows_scored"],
        "n_rows_abstained": lodo["n_rows_abstained"],
        "lodo_mae_0": lodo["lodo_mae_0"],
        "lodo_mae_1": lodo["lodo_mae_1"],
        "lodo_delta_mae": lodo["lodo_delta_mae"],
        "delta_mae_ci95": delta_ci95,
        "dates_won": lodo["dates_won"],
        "dates_lost": lodo["dates_lost"],
        "dates_tied": lodo["dates_tied"],
        "pooled_beta": lodo["pooled_beta"],
        "pooled_n_rows": lodo["pooled_n_rows"],
        "pooled_n_cells": lodo["pooled_n_cells"],
        "pooled_sxx": lodo["pooled_sxx"],
        "pooled_sxy": lodo["pooled_sxy"],
        "beta_cluster_refit_ci95": beta_refit["ci95"],
        "beta_cluster_refit_valid_draws": beta_refit["n_valid_draws"],
        "beta_cluster_refit_mean": beta_refit["boot_mean"],
        "beta_cluster_refit_sd": beta_refit["boot_sd"],
        "shuffle_null": shuffle,
        "cell_heterogeneity": het,
        "per_date_summary": {
            "min_delta_mae": per_date_deltas[0] if per_date_deltas else math.nan,
            "median_delta_mae": percentile_linear(per_date_deltas, 0.50),
            "max_delta_mae": per_date_deltas[-1] if per_date_deltas else math.nan,
            "worst_dates": worst_dates,
            "best_dates": best_dates,
        },
    }


def evaluate_verdict(subsets: dict[str, dict]) -> dict:
    def core_pass(s: dict) -> bool:
        return (
            s["lodo_delta_mae"] > 0.0
            and s["delta_mae_ci95"][0] > 0.0
            and s["pooled_beta"] > 0.0
            and s["beta_cluster_refit_ci95"][0] > 0.0
            and s["shuffle_null"]["p_null"] <= 0.025
        )

    s19a_core = core_pass(subsets["S19A_FOCAL_BY_IDN_TYPE"])
    s19a_drop_both_ok = (
        subsets["S19A_FOCAL_DROP_BOTH_DUPS"]["lodo_delta_mae"] > 0.0
        and subsets["S19A_FOCAL_DROP_BOTH_DUPS"]["pooled_beta"] > 0.0
    )
    s19a_no_133b_ok = (
        subsets["S19A_FOCAL_NO_SW133B"]["lodo_delta_mae"] > 0.0
        and subsets["S19A_FOCAL_NO_SW133B"]["pooled_beta"] > 0.0
    )
    s19a_pass = s19a_core and s19a_drop_both_ok and s19a_no_133b_ok
    s01_pass = core_pass(subsets["S01_NAMED_BY_IDN_TYPE"])

    if s19a_pass and s01_pass:
        verdict = "REPLICATED_BOTH"
    elif s19a_pass or s01_pass:
        verdict = "PARTIAL_ONE"
    else:
        verdict = "NULL_BOTH"

    return {
        "verdict": verdict,
        "s19a_primary_pass": s19a_pass,
        "s19a_core_pass": s19a_core,
        "s19a_drop_both_guard_pass": s19a_drop_both_ok,
        "s19a_no_sw133b_guard_pass": s19a_no_133b_ok,
        "s01_primary_pass": s01_pass,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Score T6 within-whale opening-tempo closing-gap scaling.")
    parser.add_argument("s19a_csv", type=Path, help="Path to S19A dswp-2014-2016-retagged-maor-2025.csv")
    parser.add_argument("s01_csv", type=Path, help="Path to S01 DominicaCodas.csv")
    parser.add_argument(
        "--out",
        type=Path,
        default=Path("experiments/opening-tempo-within-whale/results.json"),
        help="Output JSON path",
    )
    args = parser.parse_args()

    sha_s19a = sha256_file(args.s19a_csv)
    if sha_s19a != EXPECTED_SHAS["S19A"]:
        raise SystemExit(f"S19A SHA-256 mismatch: got {sha_s19a}, expected {EXPECTED_SHAS['S19A']}")
    sha_s01 = sha256_file(args.s01_csv)
    if sha_s01 != EXPECTED_SHAS["S01"]:
        raise SystemExit(f"S01 SHA-256 mismatch: got {sha_s01}, expected {EXPECTED_SHAS['S01']}")

    # Load S19A (all focal, and excluding sw133b prior to dedup)
    s19a_rows_all, s19a_counts = load_s19a(args.s19a_csv, exclude_tag_lower=None)
    s19a_keep_one, s19a_drop_both, s19a_dedup_stats = dedup_s19a_cross_tag(s19a_rows_all)

    s19a_rows_no133b, s19a_no133b_counts = load_s19a(args.s19a_csv, exclude_tag_lower="sw133b")
    s19a_no133b_keep_one, _, s19a_no133b_dedup_stats = dedup_s19a_cross_tag(s19a_rows_no133b)

    # Filter IDN > 0 for S19A subsets
    s19a_primary_rows = [r for r in s19a_keep_one if r.idn > 0]
    s19a_drop_both_rows = [r for r in s19a_drop_both if r.idn > 0]
    s19a_no133b_rows = [r for r in s19a_no133b_keep_one if r.idn > 0]

    # Load S01
    s01_rows_all, s01_counts = load_s01(args.s01_csv)
    s01_named_rows = [r for r in s01_rows_all if r.idn > 0]
    s01_ec1_rows = [r for r in s01_rows_all if r.clan == "EC1"]
    s01_ec2_rows = [r for r in s01_rows_all if r.clan == "EC2"]

    idn_type_fn = lambda r: f"{r.idn}|{r.coda_type}"
    type_only_fn = lambda r: r.coda_type

    subset_specs = [
        ("S19A_FOCAL_BY_IDN_TYPE", "primary", "S19A", "(IDN, guy_coda_type)", s19a_primary_rows, idn_type_fn),
        ("S19A_FOCAL_DROP_BOTH_DUPS", "sensitivity", "S19A", "(IDN, guy_coda_type)", s19a_drop_both_rows, idn_type_fn),
        ("S19A_FOCAL_NO_SW133B", "sensitivity", "S19A", "(IDN, guy_coda_type)", s19a_no133b_rows, idn_type_fn),
        ("S01_NAMED_BY_IDN_TYPE", "primary", "S01", "(IDN, CodaType)", s01_named_rows, idn_type_fn),
        ("S01_EC1_BY_TYPE", "clan_sensitivity", "S01", "CodaType", s01_ec1_rows, type_only_fn),
        ("S01_EC2_BY_TYPE", "clan_sensitivity", "S01", "CodaType", s01_ec2_rows, type_only_fn),
    ]

    subsets_out: dict[str, dict] = {}
    for sid, role, src, cdesc, srows, cfn in subset_specs:
        subsets_out[sid] = analyze_subset(sid, role, src, cdesc, srows, cfn)

    verdict_info = evaluate_verdict(subsets_out)

    # Compute exact Dominica date overlap between S19A primary and S01 primary
    s19a_dates = {r.date for r in s19a_primary_rows}
    s01_dates = {r.date for r in s01_named_rows}
    overlap_dates = sorted(s19a_dates & s01_dates)

    result = {
        "schema_version": "1.0",
        "plan_commit": "77f848578",
        "inputs": {
            "S19A": {
                "filename": args.s19a_csv.name,
                "sha256": sha_s19a,
                "load_counts": s19a_counts,
                "dedup_stats": s19a_dedup_stats,
                "idn_zero_dropped_keep_one": len(s19a_keep_one) - len(s19a_primary_rows),
                "no_sw133b_load_counts": s19a_no133b_counts,
                "no_sw133b_dedup_stats": s19a_no133b_dedup_stats,
            },
            "S01": {
                "filename": args.s01_csv.name,
                "sha256": sha_s01,
                "load_counts": s01_counts,
                "idn_positive_rows": len(s01_named_rows),
                "ec1_rows": len(s01_ec1_rows),
                "ec2_rows": len(s01_ec2_rows),
            },
            "dominica_primary_date_overlap": {
                "s19a_primary_dates": len(s19a_dates),
                "s01_primary_dates": len(s01_dates),
                "shared_dates": len(overlap_dates),
                "shared_date_list": overlap_dates,
            },
        },
        "constants": {
            "min_nclicks": MIN_NCLICKS,
            "max_nclicks": MAX_NCLICKS,
            "min_gap_s": MIN_GAP_S,
            "dup_tol_s": DUP_TOL_S,
            "min_train_cell_n": MIN_TRAIN_CELL_N,
            "min_het_cell_n": MIN_HET_CELL_N,
            "boot_b": BOOT_B,
            "boot_seed": BOOT_SEED,
            "shuffle_r": SHUFFLE_R,
            "shuffle_seed": SHUFFLE_SEED,
        },
        "verdict": verdict_info,
        "subsets": subsets_out,
    }

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")

    print(f"VERDICT: {verdict_info['verdict']} (S19A={verdict_info['s19a_primary_pass']}, S01={verdict_info['s01_primary_pass']})")
    print(f"Date overlap (S19A primary vs S01 primary): {len(overlap_dates)}/{len(s19a_dates)} S19A dates also in S01")
    for sid in [spec[0] for spec in subset_specs]:
        s = subsets_out[sid]
        sn = s["shuffle_null"]
        het = s["cell_heterogeneity"]
        print(
            f"{sid:26s} | n={s['n_rows']:5d} dates={s['n_dates_scored']:3d}/{s['n_dates']:3d} "
            f"dMAE={s['lodo_delta_mae']:+.6f} [{s['delta_mae_ci95'][0]:+.6f},{s['delta_mae_ci95'][1]:+.6f}] "
            f"won={s['dates_won']:3d}/{s['n_dates_scored']:3d} "
            f"beta={s['pooled_beta']:+.6f} [{s['beta_cluster_refit_ci95'][0]:+.6f},{s['beta_cluster_refit_ci95'][1]:+.6f}] "
            f"p_null={sn['p_null']:.4f} het+={het['n_pos_beta']}/{het['n_qualifying_cells']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
