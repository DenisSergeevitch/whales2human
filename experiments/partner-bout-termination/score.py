#!/usr/bin/env python3
"""Pre-registered scorer: Does a partner's call predict focal bout termination?

Pure Python 3.11+ standard library only. Deterministic seeds.
"""

from __future__ import annotations

import argparse
import collections
import csv
import hashlib
import json
import math
import os
import pathlib
import random
import statistics
import subprocess
import sys

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
CODA_PAIRS_PATH = REPO_ROOT / "tools" / "coda-pairs.csv"
NO_ANSWER_SCRIPT = REPO_ROOT / "tools" / "no_answer.py"

EXPECTED_SHA256 = {
    "S19A": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "S01_dialogues": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "S01_dominica": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
}

INVALID_TYPES = {"", "NA", "N/A", "NAN", "NONE", "NOISE"}

PRIMARY_T_STOP = 30.0
PARTNER_WINDOW_MAX = 10.0
SW106A_DETACH_CUTOFF_S = 30625.0  # tools/s06.py:31 ("sw14_106a": 30625)
N_BOOT = 1000
N_PERM = 1000
BONFERRONI_ALPHA = 0.025
MAX_NULL_FALSE_ALARMS = 2

MONTH_MAP = {
    "ינו": 1, "ינואר": 1, "JAN": 1,
    "פבר": 2, "פברואר": 2, "FEB": 2,
    "מרץ": 3, "מרס": 3, "MAR": 3,
    "אפר": 4, "אפריל": 4, "APR": 4,
    "מאי": 5, "MAY": 5,
    "יונ": 6, "יוני": 6, "JUN": 6,
    "יול": 7, "יולי": 7, "JUL": 7,
    "אוג": 8, "אוגוסט": 8, "AUG": 8,
    "ספט": 9, "ספטמבר": 9, "SEP": 9,
    "אוק": 10, "אוקטובר": 10, "OCT": 10,
    "נוב": 11, "נובמבר": 11, "NOV": 11,
    "דצמ": 12, "דצמבר": 12, "DEC": 12,
}

SEEDS = {
    "ln_dur_partner": {"boot": 202612281, "perm": 202612282},
    "type_match": {"boot": 202612283, "perm": 202612284},
}


def normalize_date(raw: str) -> str:
    """Normalize S19A Date strings (including Hebrew month labels like מרץ/מאי) to ISO YYYY-MM-DD."""
    s = (raw or "").strip()
    if not s:
        return ""
    parts = s.split("-")
    if len(parts) != 3:
        raise ValueError(f"Unrecognized Date format: {raw!r}")
    if len(parts[0]) == 4 and parts[0].isdigit():
        yy, mm, dd = int(parts[0]), int(parts[1]), int(parts[2])
        return f"{yy:04d}-{mm:02d}-{dd:02d}"
    dd = int(parts[0])
    mm_tok = parts[1].strip()
    if mm_tok.isdigit():
        mm = int(mm_tok)
    elif mm_tok in MONTH_MAP:
        mm = MONTH_MAP[mm_tok]
    elif mm_tok.upper() in MONTH_MAP:
        mm = MONTH_MAP[mm_tok.upper()]
    else:
        raise ValueError(f"Unrecognized month token in Date: {raw!r}")
    yy = int(parts[2])
    return f"{yy:04d}-{mm:02d}-{dd:02d}"


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def load_coda_pairs_second(coda_pairs_csv: pathlib.Path) -> set[int]:
    """Return 1-indexed S19A file line numbers (header=1) to exclude as cross-tag duplicates."""
    second_lines: set[int] = set()
    with coda_pairs_csv.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            if row["table"] != "S19A":
                continue
            ct = int(row["click_twice"]) if row["click_twice"] else 0
            line = int(row["line"])
            other = int(row["other_line"])
            second_lines.add(ct or max(line, other))
    return second_lines


def parse_float(val: str) -> float | None:
    s = (val or "").strip()
    if not s:
        return None
    try:
        x = float(s)
    except ValueError:
        return None
    return x if math.isfinite(x) else None


def parse_focal(val: str) -> int | None:
    x = parse_float(val)
    if x is None:
        return None
    if x == 1.0:
        return 1
    if x == 0.0:
        return 0
    return None


def clean_type(val: str) -> str | None:
    s = (val or "").strip()
    if s.upper() in INVALID_TYPES:
        return None
    return s


def focal_key(tag: str, tsto: float, dur: float, n_clicks: int) -> tuple[str, float, float, int]:
    return (tag, round(tsto, 4), round(dur, 6), n_clicks)


def load_s19a_rows(
    csv_path: pathlib.Path,
    second_lines: set[int] | None = None,
    drop_cross_tag_before_timeline: bool = False,
    normalize_dates: bool = True,
) -> tuple[list[dict], dict[str, int], set[tuple[str, float, float, int]]]:
    """Load S19A rows, normalize dates, remove single-tag duplicates, and optionally collect cross-tag focal keys."""
    raw_by_tag: dict[str, list[dict]] = collections.defaultdict(list)
    stats = {
        "total_csv_rows": 0,
        "valid_rows": 0,
        "single_tag_dups_removed": 0,
        "cross_tag_pre_timeline_removed": 0,
    }
    cross_tag_focal_keys: set[tuple[str, float, float, int]] = set()

    with csv_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for line_no, row in enumerate(reader, start=2):
            stats["total_csv_rows"] += 1
            tag = (row.get("Tag") or "").strip()
            raw_date = (row.get("Date") or "").strip()
            tsto = parse_float(row.get("TsTo", ""))
            dur = parse_float(row.get("Duration", ""))
            focal = parse_focal(row.get("Focal", ""))
            n_clicks_f = parse_float(row.get("nClicks", ""))
            if not tag or not raw_date or tsto is None or dur is None or dur <= 0.0 or focal is None or n_clicks_f is None:
                continue
            date = normalize_date(raw_date) if normalize_dates else raw_date
            n_clicks = int(round(n_clicks_f))
            is_second = bool(second_lines is not None and line_no in second_lines)
            if is_second and focal == 1:
                cross_tag_focal_keys.add(focal_key(tag, tsto, dur, n_clicks))
            if drop_cross_tag_before_timeline and is_second:
                stats["cross_tag_pre_timeline_removed"] += 1
                continue
            icis: list[float] = []
            max_ici = min(max(n_clicks - 1, 0), 40)
            for k in range(1, max_ici + 1):
                g = parse_float(row.get(f"ICI{k}", ""))
                if g is not None and g > 0.0:
                    icis.append(g)
            rec = {
                "line_no": line_no,
                "tag": tag,
                "date": date,
                "tsto": tsto,
                "dur": dur,
                "focal": focal,
                "n_clicks": n_clicks,
                "icis": icis,
                "guy_type": clean_type(row.get("guy_coda_type", "")),
                "dt_type": clean_type(row.get("decision_tree_coda_type", "")),
                "fkey": focal_key(tag, tsto, dur, n_clicks),
            }
            raw_by_tag[tag].append(rec)
            stats["valid_rows"] += 1

    cleaned: list[dict] = []
    for tag in sorted(raw_by_tag):
        rows = sorted(raw_by_tag[tag], key=lambda r: (r["tsto"], r["line_no"]))
        kept: list[dict] = []
        for r in rows:
            if kept:
                prev = kept[-1]
                same_exact = (
                    abs(r["tsto"] - prev["tsto"]) <= 1e-9
                    and abs(r["dur"] - prev["dur"]) <= 1e-9
                    and r["n_clicks"] == prev["n_clicks"]
                )
                same_near = (
                    abs(r["tsto"] - prev["tsto"]) <= 0.15
                    and r["n_clicks"] == prev["n_clicks"]
                    and len(r["icis"]) == len(prev["icis"])
                    and len(r["icis"]) > 0
                    and all(abs(a - b) <= 0.005 for a, b in zip(r["icis"], prev["icis"]))
                )
                if same_exact or same_near:
                    stats["single_tag_dups_removed"] += 1
                    continue
            kept.append(r)
        cleaned.extend(kept)

    return cleaned, stats, cross_tag_focal_keys


def build_events(
    rows: list[dict],
    cross_tag_focal_keys: set[tuple[str, float, float, int]],
    t_stop: float = PRIMARY_T_STOP,
    partner_window_max: float = PARTNER_WINDOW_MAX,
) -> tuple[list[dict], dict[str, int]]:
    """Construct focal-with-partner events per Tag."""
    by_tag: dict[str, list[dict]] = collections.defaultdict(list)
    for r in rows:
        by_tag[r["tag"]].append(r)

    events: list[dict] = []
    counts = {
        "n_focal_total": 0,
        "n_focal_with_partner": 0,
        "n_focal_excluded_cross_tag": 0,
        "n_events_final": 0,
        "n_stops_total": 0,
        "n_stops_final_annotation_inf_gap": 0,
        "n_next_focal_precedes_partner_end": 0,
        "n_sw106a_post_detachment": 0,
    }

    for tag in sorted(by_tag):
        trows = by_tag[tag]
        focals = sorted((r for r in trows if r["focal"] == 1), key=lambda r: (r["tsto"], r["line_no"]))
        partners = sorted((r for r in trows if r["focal"] == 0), key=lambda r: (r["tsto"], r["line_no"]))
        counts["n_focal_total"] += len(focals)

        p_idx = 0
        n_p = len(partners)
        pos_in_bout = 0
        for i, f in enumerate(focals):
            t_i = f["tsto"]
            if i == 0 or (t_i - focals[i - 1]["tsto"]) > t_stop:
                pos_in_bout = 1
            else:
                pos_in_bout += 1

            t_next = focals[i + 1]["tsto"] if (i + 1 < len(focals)) else math.inf
            stop = 1 if (t_next - t_i) > t_stop else 0

            while p_idx < n_p and partners[p_idx]["tsto"] <= t_i:
                p_idx += 1

            partner = None
            if p_idx < n_p:
                cand = partners[p_idx]
                lag = cand["tsto"] - t_i
                if 0.0 < lag <= partner_window_max and cand["tsto"] < t_next:
                    partner = cand

            if partner is None:
                continue

            counts["n_focal_with_partner"] += 1
            if f["fkey"] in cross_tag_focal_keys:
                counts["n_focal_excluded_cross_tag"] += 1
                continue

            if stop == 1:
                counts["n_stops_total"] += 1
                if math.isinf(t_next):
                    counts["n_stops_final_annotation_inf_gap"] += 1
            if t_next < partner["tsto"] + partner["dur"]:
                counts["n_next_focal_precedes_partner_end"] += 1
            if tag == "sw106a" and (t_i >= SW106A_DETACH_CUTOFF_S or partner["tsto"] >= SW106A_DETACH_CUTOFF_S):
                counts["n_sw106a_post_detachment"] += 1

            ln_pos = math.log(pos_in_bout)
            events.append(
                {
                    "date": f["date"],
                    "tag": tag,
                    "stratum": (f["date"], tag),
                    "stop": stop,
                    "pos_in_bout": pos_in_bout,
                    "ln_pos": ln_pos,
                    "ln_pos2": ln_pos * ln_pos,
                    "lag": partner["tsto"] - t_i,
                    "ln_dur_focal": math.log(f["dur"]),
                    "ln_dur_partner": math.log(partner["dur"]),
                    "guy_focal": f["guy_type"],
                    "guy_partner": partner["guy_type"],
                    "dt_focal": f["dt_type"],
                    "dt_partner": partner["dt_type"],
                }
            )

    counts["n_events_final"] = len(events)
    return events, counts


def solve_linear_system(a_in: list[list[float]], b_in: list[float]) -> list[float] | None:
    """Solve dense linear system A x = b via Gaussian elimination with partial pivoting."""
    n = len(b_in)
    a = [row[:] for row in a_in]
    b = b_in[:]
    for col in range(n):
        piv_row = max(range(col, n), key=lambda r: abs(a[r][col]))
        piv = a[piv_row][col]
        if abs(piv) < 1e-12:
            return None
        if piv_row != col:
            a[col], a[piv_row] = a[piv_row], a[col]
            b[col], b[piv_row] = b[piv_row], b[col]
        inv_p = 1.0 / a[col][col]
        for j in range(col, n):
            a[col][j] *= inv_p
        b[col] *= inv_p
        for r in range(n):
            if r == col:
                continue
            factor = a[r][col]
            if factor == 0.0:
                continue
            for j in range(col, n):
                a[r][j] -= factor * a[col][j]
            b[r] -= factor * b[col]
    return b


def fe_ols_normal_eq_by_date(
    records: list[tuple[str, tuple[str, str], float, list[float]]],
) -> tuple[dict[str, tuple[list[list[float]], list[float]]], list[list[float]], list[float]]:
    """Compute exact within-(Date, Tag) demeaned X'X and X'y per Date and overall."""
    by_stratum: dict[tuple[str, str], list[tuple[str, float, list[float]]]] = collections.defaultdict(list)
    p = len(records[0][3])
    for date, strat, y, xvec in records:
        by_stratum[strat].append((date, y, xvec))

    per_date_m: dict[str, list[list[float]]] = {}
    per_date_v: dict[str, list[float]] = {}
    tot_m = [[0.0] * p for _ in range(p)]
    tot_v = [0.0] * p

    for strat, items in by_stratum.items():
        n = len(items)
        if n < 2:
            continue
        date = items[0][0]
        if date not in per_date_m:
            per_date_m[date] = [[0.0] * p for _ in range(p)]
            per_date_v[date] = [0.0] * p
        dm = per_date_m[date]
        dv = per_date_v[date]

        mean_y = sum(it[1] for it in items) / n
        mean_x = [sum(it[2][j] for it in items) / n for j in range(p)]

        for _, y, xvec in items:
            yd = y - mean_y
            xd = [xvec[j] - mean_x[j] for j in range(p)]
            for i in range(p):
                xi = xd[i]
                dv[i] += xi * yd
                tot_v[i] += xi * yd
                for j in range(i, p):
                    prod = xi * xd[j]
                    dm[i][j] += prod
                    tot_m[i][j] += prod

    for d, dm in per_date_m.items():
        for i in range(p):
            for j in range(i):
                dm[i][j] = dm[j][i]
    for i in range(p):
        for j in range(i):
            tot_m[i][j] = tot_m[j][i]

    per_date = {d: (per_date_m[d], per_date_v[d]) for d in per_date_m}
    return per_date, tot_m, tot_v


def percentile(sorted_vals: list[float], q: float) -> float:
    n = len(sorted_vals)
    if n == 0:
        return math.nan
    pos = q * (n - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return sorted_vals[lo]
    frac = pos - lo
    return sorted_vals[lo] * (1.0 - frac) + sorted_vals[hi] * frac


def evaluate_fe_ols(
    records: list[tuple[str, tuple[str, str], float, list[float]]],
    seed_boot: int,
    seed_perm: int,
    n_boot: int = N_BOOT,
    n_perm: int = N_PERM,
) -> dict:
    """Fit FE-OLS with date-cluster bootstrap CI, within-stratum permutation p, and LODO."""
    dates = sorted({r[0] for r in records})
    strata = sorted({r[1] for r in records})
    n_events = len(records)
    stop_rate = sum(r[2] for r in records) / n_events if n_events else math.nan
    p = len(records[0][3]) if records else 0

    per_date, tot_m, tot_v = fe_ols_normal_eq_by_date(records)
    coef_obs = solve_linear_system(tot_m, tot_v)
    beta_obs = coef_obs[0] if coef_obs is not None else None

    # Date-cluster bootstrap
    rng_boot = random.Random(seed_boot)
    boot_betas: list[float] = []
    n_dates = len(dates)
    zero_m = [[0.0] * p for _ in range(p)]
    zero_v = [0.0] * p
    for _ in range(n_boot):
        counts = collections.Counter(rng_boot.choice(dates) for _ in range(n_dates))
        bm = [[0.0] * p for _ in range(p)]
        bv = [0.0] * p
        for d, mult in counts.items():
            dm, dv = per_date.get(d, (zero_m, zero_v))
            for i in range(p):
                bv[i] += mult * dv[i]
                for j in range(p):
                    bm[i][j] += mult * dm[i][j]
        c = solve_linear_system(bm, bv)
        if c is not None:
            boot_betas.append(c[0])

    boot_betas.sort()
    ci_low = percentile(boot_betas, 0.025) if boot_betas else math.nan
    ci_high = percentile(boot_betas, 0.975) if boot_betas else math.nan
    ci_excludes_zero = bool(
        math.isfinite(ci_low) and math.isfinite(ci_high) and (ci_low > 0.0 or ci_high < 0.0)
    )

    # LODO
    lodo: dict[str, float | None] = {}
    for d in dates:
        dm, dv = per_date.get(d, (zero_m, zero_v))
        lm = [[tot_m[i][j] - dm[i][j] for j in range(p)] for i in range(p)]
        lv = [tot_v[i] - dv[i] for i in range(p)]
        c = solve_linear_system(lm, lv)
        lodo[d] = c[0] if c is not None else None

    lodo_same_sign = bool(
        beta_obs is not None
        and len(dates) >= 2
        and all(v is not None and (v * beta_obs > 0.0) for v in lodo.values())
    )

    # Within-(Date, Tag) permutation of predictor x (column 0), holding y and z fixed
    by_strat: dict[tuple[str, str], list[tuple[float, list[float]]]] = collections.defaultdict(list)
    for _, st, y, xvec in records:
        by_strat[st].append((y, xvec))

    strat_precomp: list[tuple[list[float], list[float], list[list[float]]]] = []
    # Precompute Z'Z (bottom-right (p-1)x(p-1)) and Z'y (bottom p-1)
    zz = [[tot_m[i][j] for j in range(1, p)] for i in range(1, p)]
    zy = [tot_v[i] for i in range(1, p)]
    for st in strata:
        items = by_strat[st]
        n = len(items)
        if n < 2:
            continue
        mean_y = sum(it[0] for it in items) / n
        mean_x = sum(it[1][0] for it in items) / n
        mean_z = [sum(it[1][j] for it in items) / n for j in range(1, p)]
        yd = [it[0] - mean_y for it in items]
        xd = [it[1][0] - mean_x for it in items]
        zd = [[it[1][j] - mean_z[j - 1] for j in range(1, p)] for it in items]
        strat_precomp.append((xd, yd, zd))

    rng_perm = random.Random(seed_perm)
    exceed = 0
    valid_perms = 0
    abs_obs = abs(beta_obs) if beta_obs is not None else math.inf
    for _ in range(n_perm):
        s_xx = 0.0
        s_xy = 0.0
        s_xz = [0.0] * (p - 1)
        for xd, yd, zd in strat_precomp:
            xperm = xd[:]
            rng_perm.shuffle(xperm)
            for xv, yv, zv in zip(xperm, yd, zd):
                s_xx += xv * xv
                s_xy += xv * yv
                for k in range(p - 1):
                    s_xz[k] += xv * zv[k]
        pm = [[0.0] * p for _ in range(p)]
        pm[0][0] = s_xx
        for k in range(p - 1):
            pm[0][k + 1] = s_xz[k]
            pm[k + 1][0] = s_xz[k]
            for j in range(p - 1):
                pm[k + 1][j + 1] = zz[k][j]
        pv = [s_xy] + zy
        c = solve_linear_system(pm, pv)
        if c is not None:
            valid_perms += 1
            if abs(c[0]) >= abs_obs - 1e-15:
                exceed += 1

    p_perm = (1 + exceed) / (valid_perms + 1) if valid_perms > 0 else 1.0
    passed_real_gate = bool(
        beta_obs is not None
        and ci_excludes_zero
        and (p_perm < BONFERRONI_ALPHA)
        and lodo_same_sign
    )

    return {
        "n_events": n_events,
        "n_dates": n_dates,
        "n_strata": len(strata),
        "stop_rate": stop_rate,
        "beta": beta_obs,
        "ci_95": [ci_low, ci_high],
        "ci_excludes_zero": ci_excludes_zero,
        "n_boot_valid": len(boot_betas),
        "p_perm": p_perm,
        "perm_exceed": exceed,
        "n_perm_valid": valid_perms,
        "lodo_same_sign": lodo_same_sign,
        "lodo_min": min((v for v in lodo.values() if v is not None), default=None),
        "lodo_max": max((v for v in lodo.values() if v is not None), default=None),
        "lodo_by_date": lodo,
        "passed_real_gate": passed_real_gate,
    }


def fit_ridge_logistic_irls(
    records: list[tuple[str, tuple[str, str], float, list[float]]],
    ridge_lambda: float = 1e-4,
    max_iter: int = 35,
) -> dict:
    """Secondary diagnostic: ridge-stabilized logistic regression with (Date, Tag) indicators."""
    strata = sorted({r[1] for r in records})
    s_map = {st: idx for idx, st in enumerate(strata)}
    p_cov = len(records[0][3])
    n_s = len(strata)
    dim = p_cov + n_s
    beta = [0.0] * dim

    converged = False
    for _ in range(max_iter):
        h = [[0.0] * dim for _ in range(dim)]
        g = [0.0] * dim
        for i in range(dim):
            h[i][i] = ridge_lambda
            g[i] = -ridge_lambda * beta[i]
        for _, st, y, xvec in records:
            si = p_cov + s_map[st]
            eta = beta[si]
            for j in range(p_cov):
                eta += beta[j] * xvec[j]
            eta = max(-30.0, min(30.0, eta))
            prob = 1.0 / (1.0 + math.exp(-eta))
            w = max(prob * (1.0 - prob), 1e-9)
            diff = y - prob
            g[si] += diff
            h[si][si] += w
            for j in range(p_cov):
                xj = xvec[j]
                g[j] += diff * xj
                h[j][si] += w * xj
                h[si][j] += w * xj
                for k in range(j, p_cov):
                    h[j][k] += w * xj * xvec[k]
        for j in range(p_cov):
            for k in range(j):
                h[j][k] = h[k][j]
        step = solve_linear_system(h, g)
        if step is None:
            return {"converged": False, "beta_logit": None, "se_logit": None, "z_stat": None}
        max_step = max(abs(v) for v in step)
        for i in range(dim):
            beta[i] += step[i]
        if max_step < 1e-8:
            converged = True
            break

    # Compute SE for beta[0] via solving H * e0 = [1, 0, ...]
    e0 = [0.0] * dim
    e0[0] = 1.0
    col0 = solve_linear_system(h, e0)
    se0 = math.sqrt(col0[0]) if (col0 is not None and col0[0] > 0.0) else None
    z_stat = (beta[0] / se0) if (se0 is not None and se0 > 0.0) else None
    return {
        "converged": converged,
        "beta_logit": beta[0],
        "se_logit": se0,
        "z_stat": z_stat,
    }


def make_predictor_records(
    events: list[dict],
    predictor: str,
    type_source: str = "guy",
    extra_controls: bool = False,
) -> list[tuple[str, tuple[str, str], float, list[float]]]:
    """Extract (date, stratum, stop, [x, ln_pos, ln_pos2, ...]) records for a predictor."""
    recs: list[tuple[str, tuple[str, str], float, list[float]]] = []
    for ev in events:
        if predictor == "ln_dur_partner":
            x = ev["ln_dur_partner"]
        elif predictor == "type_match":
            tf = ev["guy_focal"] if type_source == "guy" else ev["dt_focal"]
            tp = ev["guy_partner"] if type_source == "guy" else ev["dt_partner"]
            if tf is None or tp is None:
                continue
            x = 1.0 if tf == tp else 0.0
        else:
            raise ValueError(f"Unknown predictor: {predictor}")
        covs = [x, ev["ln_pos"], ev["ln_pos2"]]
        if extra_controls:
            covs.extend([ev["ln_dur_focal"], ev["lag"]])
        recs.append((ev["date"], ev["stratum"], float(ev["stop"]), covs))
    return recs


def score_single_table(
    csv_path: pathlib.Path,
    cross_tag_focal_keys: set[tuple[str, float, float, int]],
    t_stop: float = PRIMARY_T_STOP,
) -> dict:
    """Run primary evaluation on a single S19A-format CSV (real or null world)."""
    rows, load_stats, _ = load_s19a_rows(csv_path)
    events, ev_counts = build_events(rows, cross_tag_focal_keys, t_stop=t_stop)
    out = {
        "load_stats": load_stats,
        "event_counts": ev_counts,
        "predictors": {},
    }
    for pred in ("ln_dur_partner", "type_match"):
        recs = make_predictor_records(events, pred, type_source="guy", extra_controls=False)
        out["predictors"][pred] = evaluate_fe_ols(
            recs,
            seed_boot=SEEDS[pred]["boot"],
            seed_perm=SEEDS[pred]["perm"],
            n_boot=N_BOOT,
            n_perm=N_PERM,
        )
    return out


def ensure_null_worlds(data_dir: pathlib.Path, null_dir: pathlib.Path) -> None:
    """Generate the 40 tools/no_answer.py null worlds if not already present."""
    s19a = data_dir / "S19A" / "dswp-2014-2016-retagged-maor-2025.csv"
    s01_dial = data_dir / "S01" / "sperm-whale-dialogues.csv"
    s01_dom = data_dir / "S01" / "DominicaCodas.csv"
    for world in ("turned", "family"):
        missing = [
            seed
            for seed in range(1, 21)
            if not (null_dir / f"{world}{seed:02d}" / "retag.csv").is_file()
        ]
        if missing:
            cmd = [
                sys.executable,
                "-I",
                str(NO_ANSWER_SCRIPT),
                str(null_dir),
                str(s19a),
                str(s01_dial),
                str(s01_dom),
                "--world",
                world,
                "--tables",
                "20",
                "--first",
                "1",
            ]
            subprocess.run(cmd, check=True)


def run_self_test() -> None:
    """Synthetic self-test of FE-OLS, bootstrap, permutation, LODO, and dedup."""
    rng = random.Random(42)
    # 1. Known positive signal across 8 dates
    recs_sig: list[tuple[str, tuple[str, str], float, list[float]]] = []
    for d_idx in range(8):
        date = f"2020-01-{d_idx + 1:02d}"
        st = (date, f"tag{d_idx}")
        alpha = 0.2 + 0.05 * d_idx
        for i in range(60):
            x = rng.gauss(0.0, 1.0)
            ln_p = math.log((i % 10) + 1)
            prob = max(0.05, min(0.95, alpha + 0.20 * x + 0.05 * ln_p))
            y = 1.0 if rng.random() < prob else 0.0
            recs_sig.append((date, st, y, [x, ln_p, ln_p * ln_p]))
    res_sig = evaluate_fe_ols(recs_sig, seed_boot=101, seed_perm=102, n_boot=200, n_perm=200)
    assert res_sig["beta"] is not None and res_sig["beta"] > 0.10, f"Unexpected beta: {res_sig['beta']}"
    assert res_sig["passed_real_gate"], f"Expected synthetic signal to pass: {res_sig}"

    # 2. Known null across 8 dates
    recs_null: list[tuple[str, tuple[str, str], float, list[float]]] = []
    for d_idx in range(8):
        date = f"2020-02-{d_idx + 1:02d}"
        st = (date, f"tag{d_idx}")
        for i in range(60):
            x = rng.gauss(0.0, 1.0)
            ln_p = math.log((i % 10) + 1)
            prob = 0.3 + 0.05 * ln_p
            y = 1.0 if rng.random() < prob else 0.0
            recs_null.append((date, st, y, [x, ln_p, ln_p * ln_p]))
    res_null = evaluate_fe_ols(recs_null, seed_boot=201, seed_perm=202, n_boot=200, n_perm=200)
    assert not res_null["passed_real_gate"], f"Expected synthetic null to fail: {res_null}"

    # 3. Logistic IRLS sanity
    log_sig = fit_ridge_logistic_irls(recs_sig)
    assert log_sig["converged"] and log_sig["beta_logit"] > 0.5, f"Logistic failed: {log_sig}"

    # 4. Date normalization & even-length median sanity
    assert normalize_date("02-03-2015") == "2015-03-02"
    assert normalize_date("02-מרץ-2015") == "2015-03-02"
    assert normalize_date("12-מאי-2016") == "2016-05-12"
    assert normalize_date("2015-03-02") == "2015-03-02"
    assert abs(statistics.median([1.0, 2.0, 3.0, 4.0]) - 2.5) < 1e-12

    print("SELF_TEST_PASS")


def main() -> None:
    parser = argparse.ArgumentParser(description="Score partner bout termination experiment.")
    parser.add_argument("--data-dir", type=pathlib.Path, default=None, help="External data directory ($DATA_DIR).")
    parser.add_argument(
        "--null-dir",
        type=pathlib.Path,
        default=pathlib.Path("/tmp/partner_bout_termination_nulls"),
        help="Directory for the 40 tools/no_answer.py null worlds (outside repo).",
    )
    parser.add_argument(
        "--json-out",
        type=pathlib.Path,
        default=REPO_ROOT / "experiments" / "partner-bout-termination" / "results.json",
        help="Output JSON path.",
    )
    parser.add_argument("--self-test", action="store_true", help="Run synthetic self-test and exit.")
    args = parser.parse_args()

    if args.self_test:
        run_self_test()
        return

    data_dir = args.data_dir
    if data_dir is None:
        env_dir = os.environ.get("DATA_DIR") or os.environ.get("WHALES_DATA_DIR")
        if not env_dir:
            sys.exit("Provide --data-dir or set DATA_DIR environment variable.")
        data_dir = pathlib.Path(env_dir)

    s19a_path = data_dir / "S19A" / "dswp-2014-2016-retagged-maor-2025.csv"
    s01_dial_path = data_dir / "S01" / "sperm-whale-dialogues.csv"
    s01_dom_path = data_dir / "S01" / "DominicaCodas.csv"

    actual_hashes = {
        "S19A": sha256_file(s19a_path),
        "S01_dialogues": sha256_file(s01_dial_path),
        "S01_dominica": sha256_file(s01_dom_path),
    }
    for k, exp in EXPECTED_SHA256.items():
        if actual_hashes[k] != exp:
            sys.exit(f"SHA-256 mismatch for {k}: got {actual_hashes[k]}, expected {exp}")

    second_lines = load_coda_pairs_second(CODA_PAIRS_PATH)
    real_rows, real_load_stats, cross_tag_focal_keys = load_s19a_rows(
        s19a_path, second_lines=second_lines, normalize_dates=True
    )

    # Step 1: Pre-calibrate on 40 tools/no_answer.py null worlds BEFORE unblinding real data
    ensure_null_worlds(data_dir, args.null_dir)
    null_calibration: dict[str, dict] = {"turned": {"worlds": []}, "family": {"worlds": []}}
    for world in ("turned", "family"):
        for seed in range(1, 21):
            w_path = args.null_dir / f"{world}{seed:02d}" / "retag.csv"
            w_res = score_single_table(w_path, cross_tag_focal_keys, t_stop=PRIMARY_T_STOP)
            summary = {
                "world": f"{world}{seed:02d}",
                "n_events": w_res["event_counts"]["n_events_final"],
                "predictors": {
                    pred: {
                        "n_events": w_res["predictors"][pred]["n_events"],
                        "n_dates": w_res["predictors"][pred]["n_dates"],
                        "stop_rate": w_res["predictors"][pred]["stop_rate"],
                        "beta": w_res["predictors"][pred]["beta"],
                        "ci_95": w_res["predictors"][pred]["ci_95"],
                        "ci_excludes_zero": w_res["predictors"][pred]["ci_excludes_zero"],
                        "p_perm": w_res["predictors"][pred]["p_perm"],
                        "lodo_same_sign": w_res["predictors"][pred]["lodo_same_sign"],
                        "passed_real_gate": w_res["predictors"][pred]["passed_real_gate"],
                    }
                    for pred in ("ln_dur_partner", "type_match")
                },
            }
            null_calibration[world]["worlds"].append(summary)

        null_calibration[world]["false_alarms"] = {
            pred: sum(1 for w in null_calibration[world]["worlds"] if w["predictors"][pred]["passed_real_gate"])
            for pred in ("ln_dur_partner", "type_match")
        }
        null_calibration[world]["median_beta"] = {
            pred: statistics.median(w["predictors"][pred]["beta"] for w in null_calibration[world]["worlds"])
            for pred in ("ln_dur_partner", "type_match")
        }

    # Step 2: Unblind on real S19A (canonical ISO calendar dates)
    real_events, real_ev_counts = build_events(real_rows, cross_tag_focal_keys, t_stop=PRIMARY_T_STOP)
    real_primary: dict[str, dict] = {}
    for pred in ("ln_dur_partner", "type_match"):
        recs = make_predictor_records(real_events, pred, type_source="guy", extra_controls=False)
        real_primary[pred] = evaluate_fe_ols(
            recs,
            seed_boot=SEEDS[pred]["boot"],
            seed_perm=SEEDS[pred]["perm"],
            n_boot=N_BOOT,
            n_perm=N_PERM,
        )

    # Step 3: Sensitivities on real S19A
    sensitivities: dict[str, dict] = {}
    for t_alt in (15.0, 60.0):
        ev_alt, ev_alt_counts = build_events(real_rows, cross_tag_focal_keys, t_stop=t_alt)
        sensitivities[f"t_stop_{int(t_alt)}s"] = {
            "event_counts": ev_alt_counts,
            "predictors": {
                pred: evaluate_fe_ols(
                    make_predictor_records(ev_alt, pred, type_source="guy", extra_controls=False),
                    seed_boot=SEEDS[pred]["boot"],
                    seed_perm=SEEDS[pred]["perm"],
                    n_boot=N_BOOT,
                    n_perm=N_PERM,
                )
                for pred in ("ln_dur_partner", "type_match")
            },
        }

    # decision_tree_coda_type sensitivity
    sensitivities["decision_tree_coda_type"] = evaluate_fe_ols(
        make_predictor_records(real_events, "type_match", type_source="dt", extra_controls=False),
        seed_boot=SEEDS["type_match"]["boot"],
        seed_perm=SEEDS["type_match"]["perm"],
        n_boot=N_BOOT,
        n_perm=N_PERM,
    )

    # Extra controls (+ ln_dur_focal + lag)
    sensitivities["extra_controls_focal_dur_and_lag"] = {
        pred: evaluate_fe_ols(
            make_predictor_records(real_events, pred, type_source="guy", extra_controls=True),
            seed_boot=SEEDS[pred]["boot"],
            seed_perm=SEEDS[pred]["perm"],
            n_boot=N_BOOT,
            n_perm=N_PERM,
        )
        for pred in ("ln_dur_partner", "type_match")
    }

    # Ridge logistic regression
    sensitivities["ridge_logistic_irls"] = {
        pred: fit_ridge_logistic_irls(
            make_predictor_records(real_events, pred, type_source="guy", extra_controls=False)
        )
        for pred in ("ln_dur_partner", "type_match")
    }

    # Pre-timeline cross-tag deduplication
    pre_rows, pre_load_stats, _ = load_s19a_rows(
        s19a_path, second_lines=second_lines, drop_cross_tag_before_timeline=True, normalize_dates=True
    )
    pre_events, pre_ev_counts = build_events(pre_rows, set(), t_stop=PRIMARY_T_STOP)
    sensitivities["pre_timeline_cross_tag_dedup"] = {
        "load_stats": pre_load_stats,
        "event_counts": pre_ev_counts,
        "predictors": {
            pred: evaluate_fe_ols(
                make_predictor_records(pre_events, pred, type_source="guy", extra_controls=False),
                seed_boot=SEEDS[pred]["boot"],
                seed_perm=SEEDS[pred]["perm"],
                n_boot=N_BOOT,
                n_perm=N_PERM,
            )
            for pred in ("ln_dur_partner", "type_match")
        },
    }

    # Post-hoc attached-whale sensitivity: exclude sw106a rows at/after detachment cutoff (30625 s, tools/s06.py:31)
    att_rows = [
        r for r in real_rows if not (r["tag"] == "sw106a" and r["tsto"] >= SW106A_DETACH_CUTOFF_S)
    ]
    att_events, att_ev_counts = build_events(att_rows, cross_tag_focal_keys, t_stop=PRIMARY_T_STOP)
    sensitivities["sw106a_attachment_cutoff_30625s"] = {
        "cutoff_s": SW106A_DETACH_CUTOFF_S,
        "rows_excluded": len(real_rows) - len(att_rows),
        "event_counts": att_ev_counts,
        "predictors": {
            pred: evaluate_fe_ols(
                make_predictor_records(att_events, pred, type_source="guy", extra_controls=False),
                seed_boot=SEEDS[pred]["boot"],
                seed_perm=SEEDS[pred]["perm"],
                n_boot=N_BOOT,
                n_perm=N_PERM,
            )
            for pred in ("ln_dur_partner", "type_match")
        },
    }

    # Provenance: original unnormalized raw Date strings (17 raw labels / 20 raw strata)
    raw_rows, _, _ = load_s19a_rows(s19a_path, second_lines=second_lines, normalize_dates=False)
    raw_events, raw_ev_counts = build_events(raw_rows, cross_tag_focal_keys, t_stop=PRIMARY_T_STOP)
    provenance_raw_date_strings = {
        "note": "Original pre-review unnormalized Date strings (17 raw labels across 14 calendar dates; retained for provenance only).",
        "event_counts": raw_ev_counts,
        "predictors": {
            pred: evaluate_fe_ols(
                make_predictor_records(raw_events, pred, type_source="guy", extra_controls=False),
                seed_boot=SEEDS[pred]["boot"],
                seed_perm=SEEDS[pred]["perm"],
                n_boot=N_BOOT,
                n_perm=N_PERM,
            )
            for pred in ("ln_dur_partner", "type_match")
        },
    }

    # Step 4: Pre-registered gates & verdict
    gates: dict[str, dict] = {}
    for pred in ("ln_dur_partner", "type_match"):
        fa_turned = null_calibration["turned"]["false_alarms"][pred]
        fa_family = null_calibration["family"]["false_alarms"][pred]
        null_pass = (fa_turned <= MAX_NULL_FALSE_ALARMS) and (fa_family <= MAX_NULL_FALSE_ALARMS)
        real_pass = real_primary[pred]["passed_real_gate"]
        gates[pred] = {
            "real_gate_pass": real_pass,
            "null_turned_false_alarms": fa_turned,
            "null_family_false_alarms": fa_family,
            "null_gate_pass": null_pass,
            "predictor_supported": bool(real_pass and null_pass),
        }

    verdict = (
        "SUPPORTED_PARTNER_TERMINATION"
        if any(g["predictor_supported"] for g in gates.values())
        else "NULL_OR_NO_ANSWER_ARTIFACT"
    )

    result = {
        "experiment": "partner-bout-termination",
        "sha256": actual_hashes,
        "config": {
            "primary_t_stop_s": PRIMARY_T_STOP,
            "partner_window_max_s": PARTNER_WINDOW_MAX,
            "sw106a_detach_cutoff_s": SW106A_DETACH_CUTOFF_S,
            "date_normalization": "canonical_iso_calendar_dates",
            "n_boot": N_BOOT,
            "n_perm": N_PERM,
            "bonferroni_alpha": BONFERRONI_ALPHA,
            "max_null_false_alarms": MAX_NULL_FALSE_ALARMS,
            "seeds": SEEDS,
        },
        "coda_pairs_second_count": len(second_lines),
        "cross_tag_focal_keys_count": len(cross_tag_focal_keys),
        "real_load_stats": real_load_stats,
        "real_event_counts": real_ev_counts,
        "null_calibration": null_calibration,
        "real_primary": real_primary,
        "sensitivities": sensitivities,
        "provenance_raw_date_strings": provenance_raw_date_strings,
        "gates": gates,
        "verdict": verdict,
    }

    args.json_out.parent.mkdir(parents=True, exist_ok=True)
    args.json_out.write_text(json.dumps(result, indent=2, sort_keys=False) + "\n", encoding="utf-8")
    print(f"VERDICT={verdict}")
    for pred in ("ln_dur_partner", "type_match"):
        rp = real_primary[pred]
        g = gates[pred]
        print(
            f"{pred}: n={rp['n_events']} dates={rp['n_dates']} stop_rate={rp['stop_rate']:.4f} "
            f"beta={rp['beta']:+.5f} CI=[{rp['ci_95'][0]:+.5f}, {rp['ci_95'][1]:+.5f}] "
            f"p_perm={rp['p_perm']:.4f} lodo_same_sign={rp['lodo_same_sign']} "
            f"real_pass={g['real_gate_pass']} "
            f"null_fa(turned={g['null_turned_false_alarms']}/20, family={g['null_family_false_alarms']}/20)"
        )


if __name__ == "__main__":
    main()
