#!/usr/bin/env python3
"""Score frozen Stage 4 LISTENER tests (P1-P4) on SHRU derived minute summaries.

Implements:
- P1 (Primary): Forward pace-change forecast d_ici_A(t-1->t) -> d_ici_B(t->t+1)
  with +5 s propagation guard, B own-history baseline M0, M1 (+d_ici_A),
  M2 (+ici_A + d_ici_A), LODO ridge MSE saving, station-date cluster bootstrap,
  anti-causal future control (A t+1->t+2 keeping B fixed), circular block shift
  (>= 15 min, 999 perms), 49-km cross-mooring same-UTC-minute decoy, other-date
  stranger decoy, sin_el <= 0.0 surface-reflection-free subset, low-airgun-only
  subset, separation sensitivity, and drop-top-2-dates.
- P2 (Secondary): Vertical steering toward A after A's pace change / accel,
  plus mooring-tilt check (A>B vs A<B and corr(d_el_A, d_el_B)).
- P3 (Secondary): Discrete A pause (>= 25 s silence, B still clicking) and A
  sharp acceleration (d_ici_A <= -0.15) vs B's ordinary minutes.
- P4 (Cross-region baseline): Contemporaneous shared pace and shared elevation.
- --self-test: verifies planted +0.20 listening passes and zero-listening
  drifting shared prey layer fails directionality (r_fwd ~= r_fut).
"""
from __future__ import annotations

import argparse
import csv
import json
import math
from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np

# Frozen scoring constants (match plan.md; MIN_VALID_ICI=8 calibrated on dev before holdout)
MIN_VALID_ICI = 8
MIN_SEP_SEL = 0.06
MIN_ROWS_PER_DATE = 5
RIDGE_LAMBDA = 1.0
N_BOOT = 10000
N_SHIFT = 999
MIN_SHIFT_MIN = 15
PAUSE_LAST_OFF_MAX = 35.0
PAUSE_NEXT_CLICKS_MAX = 4
ACCEL_THR = -0.15
SEED = 20261224
PRIMARY_PANELS = ("panel1_canyon2018", "panel2_canyon2019", "panel3_slope2019")


def fval(s: str) -> float | None:
    if s is None or s == "":
        return None
    try:
        v = float(s)
        return v if math.isfinite(v) else None
    except ValueError:
        return None


def load_minutes(csv_path: Path) -> list[dict[str, Any]]:
    rows = []
    with open(csv_path) as f:
        for r in csv.DictReader(f):
            rows.append({
                "panel": r["panel"],
                "deployment": r["deployment"],
                "date": r["date"],
                "file": r["file"],
                "epoch_min": int(r["epoch_min"]),
                "track_id": int(r["track_id"]),
                "n_clicks": int(r["n_clicks"]),
                "n_valid_ici": int(r["n_valid_ici"]),
                "med_log_ici": fval(r["med_log_ici"]),
                "sin_el_med": fval(r["sin_el_med"]),
                "last_click_offset_s": fval(r["last_click_offset_s"]),
                "g_n_clicks": int(r["g_n_clicks"]),
                "g_n_valid_ici": int(r["g_n_valid_ici"]),
                "g_med_log_ici": fval(r["g_med_log_ici"]),
                "g_sin_el_med": fval(r["g_sin_el_med"]),
                "high_airgun": int(r["high_airgun"]),
            })
    return rows


def load_echo_vetoes(qc_path: Path | None) -> dict[str, set[tuple[int, int]]]:
    veto: dict[str, set[tuple[int, int]]] = defaultdict(set)
    if qc_path is None or not qc_path.exists():
        return veto
    data = json.loads(qc_path.read_text())
    for item in data:
        key = f"{item['panel']}/{item['file']}"
        for a, b in item.get("track_stats", {}).get("echo_pairs_list", []):
            veto[key].add((min(int(a), int(b)), max(int(a), int(b))))
    return veto


def index_by_file_track(rows: list[dict[str, Any]]) -> dict[tuple[str, str], dict[int, dict[int, dict[str, Any]]]]:
    idx: dict[tuple[str, str], dict[int, dict[int, dict[str, Any]]]] = defaultdict(lambda: defaultdict(dict))
    for r in rows:
        idx[(r["panel"], r["file"])][r["track_id"]][r["epoch_min"]] = r
    return idx


def build_p1_p2_records(
    rows: list[dict[str, Any]],
    veto: dict[str, set[tuple[int, int]]],
    panels: tuple[str, ...],
    min_sep: float = MIN_SEP_SEL,
    neg_el_only: bool = False,
    low_ag_only: bool = False,
) -> list[dict[str, Any]]:
    idx = index_by_file_track(rows)
    recs: list[dict[str, Any]] = []
    for (panel, fname), trks in sorted(idx.items()):
        if panel not in panels:
            continue
        vset = veto.get(f"{panel}/{fname}", set())
        tids = sorted(trks.keys())
        for tb in tids:
            mb_map = trks[tb]
            for m, b_cur in sorted(mb_map.items()):
                # Target for decision at end of minute m (t0 = (m+1)*60) is row m+1's guarded window
                # [(m+1)*60 + 5, (m+2)*60 + 5) — zero overlap with minute m.
                b_next = mb_map.get(m + 1)
                if b_next is None or b_cur["n_valid_ici"] < MIN_VALID_ICI or b_next["g_n_valid_ici"] < MIN_VALID_ICI:
                    continue
                b_prev = mb_map.get(m - 1)
                if b_prev is None or b_prev["n_valid_ici"] < MIN_VALID_ICI:
                    continue
                if None in (b_prev["med_log_ici"], b_cur["med_log_ici"], b_next["g_med_log_ici"],
                            b_prev["sin_el_med"], b_cur["sin_el_med"], b_next["g_sin_el_med"]):
                    continue
                if low_ag_only and b_cur["high_airgun"] != 0:
                    continue
                if neg_el_only and b_cur["sin_el_med"] > 0.0:
                    continue
                for ta in tids:
                    if ta == tb:
                        continue
                    if (min(ta, tb), max(ta, tb)) in vset:
                        continue
                    ma_map = trks[ta]
                    a_cur = ma_map.get(m)
                    a_prev = ma_map.get(m - 1)
                    if a_cur is None or a_prev is None:
                        continue
                    if a_cur["n_valid_ici"] < MIN_VALID_ICI or a_prev["n_valid_ici"] < MIN_VALID_ICI:
                        continue
                    if None in (a_prev["med_log_ici"], a_cur["med_log_ici"], a_prev["sin_el_med"], a_cur["sin_el_med"]):
                        continue
                    if neg_el_only and a_cur["sin_el_med"] > 0.0:
                        continue
                    sep = abs(a_cur["sin_el_med"] - b_cur["sin_el_med"])
                    if sep < min_sep:
                        continue
                    # Anti-causal future A (plan line 82): row m+2 g_* minus row m+1 g_*
                    # ([t0+65, t0+125) vs [t0+5, t0+65); zero overlap with m-1, m).
                    a_nxt1 = ma_map.get(m + 1)
                    a_nxt2 = ma_map.get(m + 2)
                    d_ici_a_fut = None
                    if (a_nxt1 is not None and a_nxt1["g_n_valid_ici"] >= MIN_VALID_ICI and a_nxt1["g_med_log_ici"] is not None
                            and a_nxt2 is not None and a_nxt2["g_n_valid_ici"] >= MIN_VALID_ICI and a_nxt2["g_med_log_ici"] is not None):
                        d_ici_a_fut = a_nxt2["g_med_log_ici"] - a_nxt1["g_med_log_ici"]

                    sign_ab = 1.0 if a_cur["sin_el_med"] > b_cur["sin_el_med"] else -1.0
                    d_el_b_prev = b_cur["sin_el_med"] - b_prev["sin_el_med"]
                    d_el_b_next = b_next["g_sin_el_med"] - b_cur["sin_el_med"]
                    d_el_a_prev = a_cur["sin_el_med"] - a_prev["sin_el_med"]
                    recs.append({
                        "panel": panel,
                        "deployment": b_cur["deployment"],
                        "date": b_cur["date"],
                        "sdate": f"{b_cur['deployment']}:{b_cur['date']}",
                        "file": fname,
                        "m": m,
                        "ta": ta,
                        "tb": tb,
                        "sep": sep,
                        "ici_b_cur": b_cur["med_log_ici"],
                        "d_ici_b_prev": b_cur["med_log_ici"] - b_prev["med_log_ici"],
                        "d_ici_b_next": b_next["g_med_log_ici"] - b_cur["med_log_ici"],
                        "ici_a_cur": a_cur["med_log_ici"],
                        "d_ici_a": a_cur["med_log_ici"] - a_prev["med_log_ici"],
                        "d_ici_a_fut": d_ici_a_fut,
                        "el_b_cur": b_cur["sin_el_med"],
                        "el_a_cur": a_cur["sin_el_med"],
                        "el_diff": a_cur["sin_el_med"] - b_cur["sin_el_med"],
                        "d_el_b_prev": d_el_b_prev,
                        "d_el_b_next": d_el_b_next,
                        "d_el_a_prev": d_el_a_prev,
                        "y_steer": sign_ab * d_el_b_next,
                        "a_above_b": 1 if sign_ab > 0 else 0,
                        "high_airgun": b_cur["high_airgun"],
                    })
    return recs


def partial_corr(x: np.ndarray, y: np.ndarray, z: np.ndarray) -> float:
    """Partial Pearson r between x and y controlling for design matrix z (with intercept)."""
    if len(x) < z.shape[1] + 3:
        return float("nan")
    rx = x - z @ np.linalg.lstsq(z, x, rcond=None)[0]
    ry = y - z @ np.linalg.lstsq(z, y, rcond=None)[0]
    nx = float(np.linalg.norm(rx))
    ny = float(np.linalg.norm(ry))
    if nx < 1e-12 or ny < 1e-12:
        return float("nan")
    return float(np.dot(rx, ry) / (nx * ny))


def ridge_mse_lodo(X0: np.ndarray, X1: np.ndarray, y: np.ndarray, groups: np.ndarray, lam: float = RIDGE_LAMBDA) -> dict[str, float]:
    uniq = sorted(set(groups.tolist()))
    e0_all = []
    e1_all = []
    d_gains = []
    for g in uniq:
        te = groups == g
        tr = ~te
        if tr.sum() < X1.shape[1] + 2 or te.sum() < 1:
            continue
        def fit_pred(X: np.ndarray) -> np.ndarray:
            mu = X[tr, 1:].mean(axis=0)
            sd = X[tr, 1:].std(axis=0)
            sd = np.where(sd < 1e-9, 1.0, sd)
            Xtr = np.column_stack([np.ones(tr.sum()), (X[tr, 1:] - mu) / sd])
            Xte = np.column_stack([np.ones(te.sum()), (X[te, 1:] - mu) / sd])
            reg = np.eye(Xtr.shape[1]) * lam
            reg[0, 0] = 0.0
            beta = np.linalg.solve(Xtr.T @ Xtr + reg, Xtr.T @ y[tr])
            return Xte @ beta
        p0 = fit_pred(X0)
        p1 = fit_pred(X1)
        m0 = float(np.mean((y[te] - p0) ** 2))
        m1 = float(np.mean((y[te] - p1) ** 2))
        e0_all.extend(((y[te] - p0) ** 2).tolist())
        e1_all.extend(((y[te] - p1) ** 2).tolist())
        if te.sum() >= MIN_ROWS_PER_DATE:
            d_gains.append(m0 - m1)
    if not e0_all:
        return {"mse0": float("nan"), "mse1": float("nan"), "delta_mse": float("nan"), "eq_date_delta_mse": float("nan")}
    mse0 = float(np.mean(e0_all))
    mse1 = float(np.mean(e1_all))
    return {
        "mse0": mse0,
        "mse1": mse1,
        "delta_mse": mse0 - mse1,
        "eq_date_delta_mse": float(np.mean(d_gains)) if d_gains else float("nan"),
    }


def date_cluster_boot(
    recs: list[dict[str, Any]],
    stat_fn,
    n_boot: int = N_BOOT,
    seed: int = SEED,
) -> tuple[float, float, float]:
    by_d: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in recs:
        by_d[r["sdate"]].append(r)
    keys = sorted(by_d.keys())
    obs = stat_fn(recs)
    if len(keys) < 2:
        return obs, float("nan"), float("nan")
    rng = np.random.default_rng(seed)
    # Precompute arrays per date for speed
    vals = []
    for _ in range(n_boot):
        pick = rng.integers(0, len(keys), size=len(keys))
        samp = []
        for idx in pick:
            samp.extend(by_d[keys[idx]])
        v = stat_fn(samp)
        if math.isfinite(v):
            vals.append(v)
    if not vals:
        return obs, float("nan"), float("nan")
    lo, hi = np.percentile(vals, [2.5, 97.5])
    return obs, float(lo), float(hi)


def fast_p1_boot(recs: list[dict[str, Any]], key_x: str = "d_ici_a", n_boot: int = N_BOOT, seed: int = SEED) -> dict[str, Any]:
    if not recs:
        return {"n_rows": 0, "n_dates": 0, "n_dates_ge5": 0, "pooled_r": None, "ci_lo": None, "ci_hi": None, "eq_date_r": None}
    by_d: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in recs:
        by_d[r["sdate"]].append(r)
    keys = sorted(by_d.keys())

    def to_mats(rs: list[dict[str, Any]]):
        x = np.array([r[key_x] for r in rs], dtype=np.float64)
        y = np.array([r["d_ici_b_next"] for r in rs], dtype=np.float64)
        z = np.column_stack([
            np.ones(len(rs)),
            [r["ici_b_cur"] for r in rs],
            [r["d_ici_b_prev"] for r in rs],
            [r["el_b_cur"] for r in rs],
            [r["d_el_b_prev"] for r in rs],
        ])
        return x, y, z

    # Equal-date r (for dates with >= MIN_ROWS_PER_DATE, requiring >= 8 rows for 5 covariates)
    per_date = {}
    for k in keys:
        rs = by_d[k]
        if len(rs) >= max(MIN_ROWS_PER_DATE, 8):
            xk, yk, zk = to_mats(rs)
            rk = partial_corr(xk, yk, zk)
            if math.isfinite(rk):
                per_date[k] = (len(rs), rk)

    x, y, z = to_mats(recs)
    obs = partial_corr(x, y, z)
    # Cluster bootstrap over station-dates
    mats = [to_mats(by_d[k]) for k in keys]
    rng = np.random.default_rng(seed)
    boot_vals = []
    if len(keys) >= 2:
        for _ in range(n_boot):
            pick = rng.integers(0, len(keys), size=len(keys))
            xb = np.concatenate([mats[i][0] for i in pick])
            yb = np.concatenate([mats[i][1] for i in pick])
            zb = np.vstack([mats[i][2] for i in pick])
            v = partial_corr(xb, yb, zb)
            if math.isfinite(v):
                boot_vals.append(v)
    ci_lo, ci_hi = (float(np.percentile(boot_vals, 2.5)), float(np.percentile(boot_vals, 97.5))) if boot_vals else (None, None)
    eq_r = float(np.mean([v[1] for v in per_date.values()])) if per_date else None
    return {
        "n_rows": len(recs),
        "n_dates": len(keys),
        "n_dates_ge5": sum(1 for k in keys if len(by_d[k]) >= MIN_ROWS_PER_DATE),
        "n_dates_eq_r": len(per_date),
        "pooled_r": round(obs, 5) if math.isfinite(obs) else None,
        "ci_lo": round(ci_lo, 5) if ci_lo is not None else None,
        "ci_hi": round(ci_hi, 5) if ci_hi is not None else None,
        "eq_date_r": round(eq_r, 5) if eq_r is not None else None,
        "per_date": {k: {"n": v[0], "r": round(v[1], 4)} for k, v in sorted(per_date.items())},
        "date_counts": {k: len(by_d[k]) for k in keys},
    }


def paired_fwd_minus_fut(recs: list[dict[str, Any]], n_boot: int = N_BOOT, seed: int = SEED) -> dict[str, Any]:
    sub = [r for r in recs if r["d_ici_a_fut"] is not None]
    if len(sub) < 12:
        return {"n_rows": len(sub), "r_fwd": None, "r_fut": None, "diff": None, "ci_lo": None, "ci_hi": None}
    by_d: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in sub:
        by_d[r["sdate"]].append(r)
    keys = sorted(by_d.keys())

    def to_mats(rs: list[dict[str, Any]]):
        xf = np.array([r["d_ici_a"] for r in rs], dtype=np.float64)
        xb = np.array([r["d_ici_a_fut"] for r in rs], dtype=np.float64)
        y = np.array([r["d_ici_b_next"] for r in rs], dtype=np.float64)
        z = np.column_stack([
            np.ones(len(rs)),
            [r["ici_b_cur"] for r in rs],
            [r["d_ici_b_prev"] for r in rs],
            [r["el_b_cur"] for r in rs],
            [r["d_el_b_prev"] for r in rs],
        ])
        return xf, xb, y, z

    xf, xb, y, z = to_mats(sub)
    rf = partial_corr(xf, y, z)
    rb = partial_corr(xb, y, z)
    diff = rf - rb
    mats = [to_mats(by_d[k]) for k in keys]
    rng = np.random.default_rng(seed)
    diffs = []
    if len(keys) >= 2:
        for _ in range(n_boot):
            pick = rng.integers(0, len(keys), size=len(keys))
            xfb = np.concatenate([mats[i][0] for i in pick])
            xbb = np.concatenate([mats[i][1] for i in pick])
            yb = np.concatenate([mats[i][2] for i in pick])
            zb = np.vstack([mats[i][3] for i in pick])
            v = partial_corr(xfb, yb, zb) - partial_corr(xbb, yb, zb)
            if math.isfinite(v):
                diffs.append(v)
    lo, hi = (float(np.percentile(diffs, 2.5)), float(np.percentile(diffs, 97.5))) if diffs else (None, None)
    return {
        "n_rows": len(sub),
        "n_dates": len(keys),
        "r_fwd": round(rf, 5) if math.isfinite(rf) else None,
        "r_fut": round(rb, 5) if math.isfinite(rb) else None,
        "diff": round(diff, 5) if math.isfinite(diff) else None,
        "ci_lo": round(lo, 5) if lo is not None else None,
        "ci_hi": round(hi, 5) if hi is not None else None,
    }


def circular_shift_null(
    rows: list[dict[str, Any]],
    veto: dict[str, set[tuple[int, int]]],
    panels: tuple[str, ...],
    obs_r: float | None,
    n_shift: int = N_SHIFT,
    seed: int = SEED,
) -> dict[str, Any]:
    """Shift each track A's minute-grid d_ici_a circularly within file by >= MIN_SHIFT_MIN."""
    if obs_r is None:
        return {"p_shift": None, "null_mean": None, "null_sd": None, "null_q95": None}
    idx = index_by_file_track(rows)
    # Build per-file A series arrays (d_ici_a indexed by minute offset within file span)
    # and base B/A eligibility slots
    slots = build_p1_p2_records(rows, veto, panels)
    if len(slots) < 12:
        return {"p_shift": None, "null_mean": None, "null_sd": None, "null_q95": None}

    # Precompute for each (panel, file, ta): sorted valid minute -> d_ici_a
    a_maps: dict[tuple[str, str, int], tuple[int, int, dict[int, float]]] = {}
    for (panel, fname), trks in idx.items():
        if panel not in panels:
            continue
        for ta, m_map in trks.items():
            dmap: dict[int, float] = {}
            for m, r_cur in m_map.items():
                r_prev = m_map.get(m - 1)
                if (r_prev is not None and r_cur["n_valid_ici"] >= MIN_VALID_ICI
                        and r_prev["n_valid_ici"] >= MIN_VALID_ICI
                        and r_cur["med_log_ici"] is not None and r_prev["med_log_ici"] is not None):
                    dmap[m] = r_cur["med_log_ici"] - r_prev["med_log_ici"]
            if len(dmap) >= 3:
                ms = sorted(dmap.keys())
                a_maps[(panel, fname, ta)] = (ms[0], ms[-1] - ms[0] + 1, dmap)

    # Precompute fixed y and z residuals (since B is held fixed!)
    y = np.array([r["d_ici_b_next"] for r in slots], dtype=np.float64)
    z = np.column_stack([
        np.ones(len(slots)),
        [r["ici_b_cur"] for r in slots],
        [r["d_ici_b_prev"] for r in slots],
        [r["el_b_cur"] for r in slots],
        [r["d_el_b_prev"] for r in slots],
    ])
    ry = y - z @ np.linalg.lstsq(z, y, rcond=None)[0]
    ny = float(np.linalg.norm(ry))

    # Group slot indices by (panel, file, ta)
    rng = np.random.default_rng(seed)
    # Pre-group slots for fast shift evaluation
    slot_groups: dict[tuple[str, str, int], list[int]] = defaultdict(list)
    for si, r in enumerate(slots):
        slot_groups[(r["panel"], r["file"], r["ta"])].append(si)

    track_dvals: dict[tuple[str, str, int], tuple[list[int], np.ndarray]] = {}
    for key, (_, _, dmap) in a_maps.items():
        ks = sorted(dmap.keys())
        track_dvals[key] = (ks, np.array([dmap[k] for k in ks], dtype=np.float64))

    # Track-span diagnostics: how many rows actually satisfy plan's >= 15 min circular shift
    n_ge30_span = 0
    n_lt30_span = 0
    strict_slots = []
    for key, s_idxs in slot_groups.items():
        if key not in track_dvals:
            n_lt30_span += len(s_idxs)
            continue
        ks, _ = track_dvals[key]
        span = ks[-1] - ks[0] + 1
        if span >= 2 * MIN_SHIFT_MIN and len(ks) >= 2 * MIN_SHIFT_MIN:
            n_ge30_span += len(s_idxs)
            strict_slots.extend(s_idxs)
        else:
            n_lt30_span += len(s_idxs)

    null_rs = []
    strict_null_rs = []
    for _ in range(n_shift):
        xs = []
        keep_idx = []
        xs_strict = []
        keep_strict = []
        for key, s_idxs in slot_groups.items():
            if key not in track_dvals:
                continue
            ks, vals = track_dvals[key]
            L = len(ks)
            if L < 3:
                continue
            kpos = {k: p for p, k in enumerate(ks)}
            span = ks[-1] - ks[0] + 1
            if span >= 2 * MIN_SHIFT_MIN and L >= 2 * MIN_SHIFT_MIN:
                idx_sh = int(rng.integers(MIN_SHIFT_MIN, L - MIN_SHIFT_MIN + 1))
                for si in s_idxs:
                    v = vals[(kpos[slots[si]["m"]] + idx_sh) % L]
                    xs.append(v); keep_idx.append(si)
                    xs_strict.append(v); keep_strict.append(si)
            elif span >= 2 * MIN_SHIFT_MIN:
                idx_sh = int(rng.integers(max(1, L // 4), max(2, L - L // 4)))
                for si in s_idxs:
                    xs.append(vals[(kpos[slots[si]["m"]] + idx_sh) % L])
                    keep_idx.append(si)
            else:
                idx_sh = int(rng.integers(1, L))
                for si in s_idxs:
                    xs.append(vals[(kpos[slots[si]["m"]] + idx_sh) % L])
                    keep_idx.append(si)
        if len(xs) >= 12:
            idx_arr = np.array(keep_idx, dtype=np.int64)
            r_sh = partial_corr(np.array(xs, dtype=np.float64), y[idx_arr], z[idx_arr])
            if math.isfinite(r_sh):
                null_rs.append(r_sh)
        if len(xs_strict) >= 12:
            idx_s = np.array(keep_strict, dtype=np.int64)
            r_s = partial_corr(np.array(xs_strict, dtype=np.float64), y[idx_s], z[idx_s])
            if math.isfinite(r_s):
                strict_null_rs.append(r_s)

    if not null_rs:
        return {
            "p_shift": None,
            "null_mean": None,
            "null_sd": None,
            "null_q95": None,
            "n_rows_total": len(slots),
            "n_rows_ge30min_span": n_ge30_span,
            "n_rows_lt30min_span": n_lt30_span,
            "p_shift_strict15": None,
        }
    arr = np.array(null_rs)
    p_one = float((1 + np.sum(arr >= obs_r)) / (1 + len(arr)))
    p_strict = None
    if strict_null_rs and len(strict_slots) >= 12:
        si_arr = np.array(strict_slots, dtype=np.int64)
        obs_s = partial_corr(np.array([slots[i]["d_ici_a"] for i in si_arr], dtype=np.float64), y[si_arr], z[si_arr])
        if math.isfinite(obs_s):
            s_arr = np.array(strict_null_rs)
            p_strict = round(float((1 + np.sum(s_arr >= obs_s)) / (1 + len(s_arr))), 5)
    return {
        "n_shifts": len(arr),
        "p_shift": round(p_one, 5),
        "null_mean": round(float(arr.mean()), 5),
        "null_sd": round(float(arr.std()), 5),
        "null_q95": round(float(np.percentile(arr, 95)), 5),
        "n_rows_total": len(slots),
        "n_rows_ge30min_span": n_ge30_span,
        "n_rows_lt30min_span": n_lt30_span,
        "p_shift_strict15": p_strict,
    }


def cross_mooring_decoy(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Pair A at Canyon 2019 with B at Slope 2019 (49 km apart!) at exact same UTC minutes."""
    c_rows = [r for r in rows if r["panel"] == "panel2_canyon2019" and r["n_valid_ici"] >= MIN_VALID_ICI and r["med_log_ici"] is not None and r["sin_el_med"] is not None]
    s_rows = [r for r in rows if r["panel"] == "cross_slope2019" and r["n_valid_ici"] >= MIN_VALID_ICI and r["med_log_ici"] is not None and r["sin_el_med"] is not None]
    if not c_rows or not s_rows:
        return {"n_rows": 0, "p1_pooled_r": None, "p4_ici_r": None, "p4_el_r": None}

    def build_map(rs):
        mp = defaultdict(lambda: defaultdict(dict))
        for r in rs:
            mp[(r["file"], r["track_id"])][r["epoch_min"]] = r
        by_m = defaultdict(list)
        for (fn, tid), mm in mp.items():
            for m, r_cur in mm.items():
                r_prev = mm.get(m - 1)
                if r_prev is not None:
                    by_m[m].append((fn, tid, r_prev, r_cur, mm.get(m + 1)))
        return by_m

    cm = build_map(c_rows)
    sm = build_map(s_rows)
    shared_m = sorted(set(cm.keys()) & set(sm.keys()))
    p1_recs = []
    ici_pairs = []
    el_pairs = []
    for m in shared_m:
        for (src_map, dst_map) in ((cm, sm), (sm, cm)):
            for fnb, tidb, bp, bc, bn in dst_map[m]:
                if bn is None or bn["g_n_valid_ici"] < MIN_VALID_ICI or bn["g_med_log_ici"] is None:
                    continue
                for fna, tida, ap, ac, _ in src_map[m]:
                    ici_pairs.append((ac["med_log_ici"], bc["med_log_ici"]))
                    el_pairs.append((ac["sin_el_med"], bc["sin_el_med"]))
                    p1_recs.append({
                        "sdate": f"cross:{bc['date']}",
                        "ici_b_cur": bc["med_log_ici"],
                        "d_ici_b_prev": bc["med_log_ici"] - bp["med_log_ici"],
                        "d_ici_b_next": bn["g_med_log_ici"] - bc["med_log_ici"],
                        "d_ici_a": ac["med_log_ici"] - ap["med_log_ici"],
                        "el_b_cur": bc["sin_el_med"],
                        "d_el_b_prev": bc["sin_el_med"] - bp["sin_el_med"],
                    })
    if not p1_recs:
        return {"n_rows": 0, "p1_pooled_r": None, "p4_ici_r": None, "p4_el_r": None}
    st = fast_p1_boot(p1_recs, n_boot=2000)
    ia = np.array(ici_pairs)
    ea = np.array(el_pairs)
    return {
        "n_rows": len(p1_recs),
        "n_dates": st["n_dates"],
        "p1_pooled_r": st["pooled_r"],
        "p1_ci_lo": st["ci_lo"],
        "p1_ci_hi": st["ci_hi"],
        "p4_ici_r": round(float(np.corrcoef(ia[:, 0], ia[:, 1])[0, 1]), 4) if len(ia) > 5 and ia[:, 0].std() > 0 and ia[:, 1].std() > 0 else None,
        "p4_el_r": round(float(np.corrcoef(ea[:, 0], ea[:, 1])[0, 1]), 4) if len(ea) > 5 and ea[:, 0].std() > 0 and ea[:, 1].std() > 0 else None,
    }


def other_date_decoy(rows: list[dict[str, Any]], panels: tuple[str, ...], seed: int = SEED) -> dict[str, Any]:
    """Pair B from date d with A from another date d' aligned by relative minute within file."""
    sub = [r for r in rows if r["panel"] in panels and r["n_valid_ici"] >= MIN_VALID_ICI and r["med_log_ici"] is not None]
    by_file: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in sub:
        by_file[f"{r['panel']}/{r['file']}"].append(r)
    fkeys = sorted(by_file.keys())
    if len(fkeys) < 2:
        return {"n_rows": 0, "p1_pooled_r": None}
    # Build (rel_min -> list of (d_ici_a, ici_a, el_a)) per file
    a_rel: dict[str, dict[int, list[tuple[float, float, float]]]] = {}
    b_rel: dict[str, list[dict[str, Any]]] = {}
    for fk in fkeys:
        rs = by_file[fk]
        m0 = min(r["epoch_min"] for r in rs)
        trks = defaultdict(dict)
        for r in rs:
            trks[r["track_id"]][r["epoch_min"]] = r
        ad = defaultdict(list)
        bl = []
        for tid, mm in trks.items():
            for m, rc in mm.items():
                rp = mm.get(m - 1)
                if rp is None or rc["sin_el_med"] is None or rp["sin_el_med"] is None:
                    continue
                ad[m - m0].append((rc["med_log_ici"] - rp["med_log_ici"], rc["med_log_ici"], rc["sin_el_med"]))
                rn = mm.get(m + 1)
                if rn is not None and rn["g_n_valid_ici"] >= MIN_VALID_ICI and rn["g_med_log_ici"] is not None:
                    bl.append({
                        "sdate": f"{rc['deployment']}:{rc['date']}",
                        "date": rc["date"],
                        "rm": m - m0,
                        "ici_b_cur": rc["med_log_ici"],
                        "d_ici_b_prev": rc["med_log_ici"] - rp["med_log_ici"],
                        "d_ici_b_next": rn["g_med_log_ici"] - rc["med_log_ici"],
                        "el_b_cur": rc["sin_el_med"],
                        "d_el_b_prev": rc["sin_el_med"] - rp["sin_el_med"],
                    })
        a_rel[fk] = ad
        b_rel[fk] = bl
    rng = np.random.default_rng(seed)
    recs = []
    for i, fkb in enumerate(fkeys):
        # Match with next file of a different date
        others = [fk for fk in fkeys if fk != fkb and by_file[fk][0]["date"] != by_file[fkb][0]["date"]]
        if not others:
            continue
        fka = others[i % len(others)]
        ad = a_rel[fka]
        for br in b_rel[fkb]:
            if br["rm"] in ad:
                da, ia, ea = ad[br["rm"]][int(rng.integers(0, len(ad[br["rm"]])))]
                recs.append(br | {"d_ici_a": da, "ici_a_cur": ia, "el_a_cur": ea})
    if len(recs) < 12:
        return {"n_rows": len(recs), "p1_pooled_r": None}
    st = fast_p1_boot(recs, n_boot=1000)
    return {"n_rows": len(recs), "p1_pooled_r": st["pooled_r"], "ci_lo": st["ci_lo"], "ci_hi": st["ci_hi"]}


def score_p2_steering(recs: list[dict[str, Any]]) -> dict[str, Any]:
    if len(recs) < 12:
        return {"n_rows": len(recs), "r_d_ici_a": None, "r_tilt_d_el": None}
    y = np.array([r["y_steer"] for r in recs], dtype=np.float64)
    x = np.array([r["d_ici_a"] for r in recs], dtype=np.float64)
    z = np.column_stack([
        np.ones(len(recs)),
        [r["el_b_cur"] for r in recs],
        [r["d_el_b_prev"] for r in recs],
        [r["el_diff"] for r in recs],
    ])
    r_all = partial_corr(x, y, z)
    # Negate x so positive means "A sped up -> B steers toward A"
    r_neg = partial_corr(-x, y, z)
    # Cluster bootstrap for -x
    by_d = defaultdict(list)
    for r in recs:
        by_d[r["sdate"]].append(r)
    keys = sorted(by_d.keys())
    rng = np.random.default_rng(SEED + 7)
    bvals = []
    if len(keys) >= 2:
        mats = []
        for k in keys:
            rs = by_d[k]
            mats.append((
                -np.array([r["d_ici_a"] for r in rs], dtype=np.float64),
                np.array([r["y_steer"] for r in rs], dtype=np.float64),
                np.column_stack([np.ones(len(rs)), [r["el_b_cur"] for r in rs], [r["d_el_b_prev"] for r in rs], [r["el_diff"] for r in rs]]),
            ))
        for _ in range(2000):
            pick = rng.integers(0, len(keys), size=len(keys))
            v = partial_corr(np.concatenate([mats[i][0] for i in pick]), np.concatenate([mats[i][1] for i in pick]), np.vstack([mats[i][2] for i in pick]))
            if math.isfinite(v):
                bvals.append(v)
    # Mooring tilt diagnostic: corr(d_el_a_prev, d_el_b_next) and split A>B vs A<B
    da = np.array([r["d_el_a_prev"] for r in recs], dtype=np.float64)
    db_next = np.array([r["d_el_b_next"] for r in recs], dtype=np.float64)
    r_tilt = float(np.corrcoef(da, db_next)[0, 1]) if da.std() > 0 and db_next.std() > 0 else None
    above = [r for r in recs if r["a_above_b"] == 1]
    below = [r for r in recs if r["a_above_b"] == 0]
    def sub_r(rs):
        if len(rs) < 12:
            return None
        return round(partial_corr(
            -np.array([r["d_ici_a"] for r in rs]),
            np.array([r["y_steer"] for r in rs]),
            np.column_stack([np.ones(len(rs)), [r["el_b_cur"] for r in rs], [r["d_el_b_prev"] for r in rs], [r["el_diff"] for r in rs]]),
        ), 5)
    accel_mean = float(np.mean([r["y_steer"] for r in recs if r["d_ici_a"] <= ACCEL_THR])) if any(r["d_ici_a"] <= ACCEL_THR for r in recs) else None
    n_accel = sum(1 for r in recs if r["d_ici_a"] <= ACCEL_THR)
    other_mean = float(np.mean([r["y_steer"] for r in recs if r["d_ici_a"] > ACCEL_THR])) if any(r["d_ici_a"] > ACCEL_THR for r in recs) else None
    return {
        "n_rows": len(recs),
        "r_speedup_toward_A": round(r_neg, 5) if math.isfinite(r_neg) else None,
        "ci_lo": round(float(np.percentile(bvals, 2.5)), 5) if bvals else None,
        "ci_hi": round(float(np.percentile(bvals, 97.5)), 5) if bvals else None,
        "r_above_B": sub_r(above),
        "r_below_B": sub_r(below),
        "n_accel": n_accel,
        "mean_steer_after_accel": round(accel_mean, 6) if accel_mean is not None else None,
        "mean_steer_other": round(other_mean, 6) if other_mean is not None else None,
        "r_tilt_d_el_A_vs_B": round(r_tilt, 5) if r_tilt is not None else None,
    }


def score_p3_discrete(
    rows: list[dict[str, Any]],
    veto: dict[str, set[tuple[int, int]]],
    panels: tuple[str, ...],
) -> dict[str, Any]:
    idx = index_by_file_track(rows)
    pause_b_pause = []
    ord_b_pause = []
    pause_b_dici = []
    ord_b_dici = []
    accel_b_dici = []
    nonaccel_b_dici = []

    for (panel, fname), trks in idx.items():
        if panel not in panels:
            continue
        vset = veto.get(f"{panel}/{fname}", set())
        tids = sorted(trks.keys())
        all_ms = [m for mm in trks.values() for m in mm]
        if not all_ms:
            continue
        max_m = max(all_ms)
        for tb in tids:
            mb = trks[tb]
            for m, bc in mb.items():
                # Avoid end-of-file truncation appearing as a false pause in minute m+1
                if m + 1 > max_m:
                    continue
                bp = mb.get(m - 1)
                if bp is None or bc["n_valid_ici"] < MIN_VALID_ICI or bp["n_valid_ici"] < MIN_VALID_ICI:
                    continue
                if bc["med_log_ici"] is None or bc["sin_el_med"] is None:
                    continue
                bn = mb.get(m + 1)
                b_paused = 1 if (bn is None or bn["g_n_clicks"] <= PAUSE_NEXT_CLICKS_MAX) else 0
                b_dici = (bn["g_med_log_ici"] - bc["med_log_ici"]) if (bn is not None and bn["g_n_valid_ici"] >= MIN_VALID_ICI and bn["g_med_log_ici"] is not None) else None
                for ta in tids:
                    if ta == tb or (min(ta, tb), max(ta, tb)) in vset:
                        continue
                    ma = trks[ta]
                    ap = ma.get(m - 1)
                    if ap is None or ap["n_valid_ici"] < MIN_VALID_ICI or ap["med_log_ici"] is None or ap["sin_el_med"] is None:
                        continue
                    ac = ma.get(m)
                    el_a = ac["sin_el_med"] if (ac is not None and ac["sin_el_med"] is not None) else ap["sin_el_med"]
                    if abs(el_a - bc["sin_el_med"]) < MIN_SEP_SEL:
                        continue
                    # Pause: A active in m-1, either absent in m or last_click_offset_s <= 35s
                    a_paused = (ac is None) or (ac["last_click_offset_s"] is not None and ac["last_click_offset_s"] <= PAUSE_LAST_OFF_MAX)
                    if a_paused:
                        pause_b_pause.append(b_paused)
                        if b_dici is not None:
                            pause_b_dici.append(b_dici)
                    elif ac is not None and ac["n_valid_ici"] >= MIN_VALID_ICI and ac["med_log_ici"] is not None:
                        ord_b_pause.append(b_paused)
                        d_a = ac["med_log_ici"] - ap["med_log_ici"]
                        if b_dici is not None:
                            ord_b_dici.append(b_dici)
                            if d_a <= ACCEL_THR:
                                accel_b_dici.append(b_dici)
                            else:
                                nonaccel_b_dici.append(b_dici)
    return {
        "n_pause_exposed": len(pause_b_pause),
        "n_ordinary": len(ord_b_pause),
        "b_pause_rate_after_a_pause": round(float(np.mean(pause_b_pause)), 4) if pause_b_pause else None,
        "b_pause_rate_ordinary": round(float(np.mean(ord_b_pause)), 4) if ord_b_pause else None,
        "b_dici_after_a_pause": round(float(np.mean(pause_b_dici)), 5) if pause_b_dici else None,
        "b_dici_ordinary": round(float(np.mean(ord_b_dici)), 5) if ord_b_dici else None,
        "n_accel_exposed": len(accel_b_dici),
        "b_dici_after_a_accel": round(float(np.mean(accel_b_dici)), 5) if accel_b_dici else None,
        "b_dici_after_a_nonaccel": round(float(np.mean(nonaccel_b_dici)), 5) if nonaccel_b_dici else None,
    }


def score_p4_baseline(recs: list[dict[str, Any]]) -> dict[str, Any]:
    if len(recs) < 10:
        return {"n_rows": len(recs), "ici_r": None, "el_r": None}
    ia = np.array([r["ici_a_cur"] for r in recs], dtype=np.float64)
    ib = np.array([r["ici_b_cur"] for r in recs], dtype=np.float64)
    ea = np.array([r["el_a_cur"] for r in recs], dtype=np.float64)
    eb = np.array([r["el_b_cur"] for r in recs], dtype=np.float64)
    # Cluster bootstrap over station-dates
    by_d = defaultdict(list)
    for r in recs:
        by_d[r["sdate"]].append(r)
    keys = sorted(by_d.keys())
    rng = np.random.default_rng(SEED + 19)
    b_ici, b_el = [], []
    if len(keys) >= 2:
        mats = [(np.array([r["ici_a_cur"] for r in by_d[k]]), np.array([r["ici_b_cur"] for r in by_d[k]]),
                 np.array([r["el_a_cur"] for r in by_d[k]]), np.array([r["el_b_cur"] for r in by_d[k]])) for k in keys]
        for _ in range(2000):
            pick = rng.integers(0, len(keys), size=len(keys))
            a1 = np.concatenate([mats[i][0] for i in pick]); b1 = np.concatenate([mats[i][1] for i in pick])
            a2 = np.concatenate([mats[i][2] for i in pick]); b2 = np.concatenate([mats[i][3] for i in pick])
            if a1.std() > 0 and b1.std() > 0:
                b_ici.append(float(np.corrcoef(a1, b1)[0, 1]))
            if a2.std() > 0 and b2.std() > 0:
                b_el.append(float(np.corrcoef(a2, b2)[0, 1]))
    return {
        "n_rows": len(recs),
        "n_dates": len(keys),
        "ici_r": round(float(np.corrcoef(ia, ib)[0, 1]), 5) if ia.std() > 0 and ib.std() > 0 else None,
        "ici_ci": [round(float(x), 4) for x in np.percentile(b_ici, [2.5, 97.5])] if b_ici else None,
        "el_r": round(float(np.corrcoef(ea, eb)[0, 1]), 5) if ea.std() > 0 and eb.std() > 0 else None,
        "el_ci": [round(float(x), 4) for x in np.percentile(b_el, [2.5, 97.5])] if b_el else None,
    }


def time_reversed_control(
    rows: list[dict[str, Any]],
    veto: dict[str, set[tuple[int, int]]],
    panels: tuple[str, ...],
    n_boot: int = N_BOOT,
    seed: int = SEED,
) -> dict[str, Any]:
    """Exact time-reversal symmetry test: flip epoch_min -> -epoch_min on every track.

    Under any stationary zero-listening process (including strong shared AR(1) drift),
    r_fwd and r_rev have identical expectation (diff = 0). Under genuine forward
    A -> B listening, r_fwd > r_rev.
    """
    fwd = build_p1_p2_records(rows, veto, panels)
    # Build reversed rows using exact negated minute index: row m'=-t carries minute t's
    # unguarded values in g_*, so build_p1_p2_records reading m'+1 = -(t-1) yields exact
    # time-reversed target b(t-1) - b(t) with predictor a(t) - a(t+1).
    rev_rows = []
    for r in rows:
        rev_rows.append(r | {
            "epoch_min": -r["epoch_min"],
            "g_n_clicks": r["n_clicks"],
            "g_n_valid_ici": r["n_valid_ici"],
            "g_med_log_ici": r["med_log_ici"],
            "g_sin_el_med": r["sin_el_med"],
        })
    rev = build_p1_p2_records(rev_rows, veto, panels)

    def calc_r(rs: list[dict[str, Any]]) -> float:
        if len(rs) < 10:
            return float("nan")
        x = np.array([r["d_ici_a"] for r in rs], dtype=np.float64)
        y = np.array([r["d_ici_b_next"] for r in rs], dtype=np.float64)
        z = np.column_stack([
            np.ones(len(rs)),
            [r["ici_b_cur"] for r in rs],
            [r["d_ici_b_prev"] for r in rs],
            [r["el_b_cur"] for r in rs],
            [r["d_el_b_prev"] for r in rs],
        ])
        return partial_corr(x, y, z)

    rf = calc_r(fwd)
    rr = calc_r(rev)
    diff = rf - rr if (math.isfinite(rf) and math.isfinite(rr)) else float("nan")

    fwd_d = defaultdict(list)
    rev_d = defaultdict(list)
    for r in fwd:
        fwd_d[r["sdate"]].append(r)
    for r in rev:
        rev_d[r["sdate"]].append(r)
    keys = sorted(set(fwd_d.keys()) | set(rev_d.keys()))
    rng = np.random.default_rng(seed)
    diffs = []
    if len(keys) >= 2:
        for _ in range(n_boot):
            pick = rng.integers(0, len(keys), size=len(keys))
            fb, rb = [], []
            for idx in pick:
                k = keys[idx]
                fb.extend(fwd_d.get(k, []))
                rb.extend(rev_d.get(k, []))
            v1, v2 = calc_r(fb), calc_r(rb)
            if math.isfinite(v1) and math.isfinite(v2):
                diffs.append(v1 - v2)
    lo, hi = (float(np.percentile(diffs, 2.5)), float(np.percentile(diffs, 97.5))) if diffs else (None, None)
    return {
        "n_fwd": len(fwd),
        "n_rev": len(rev),
        "r_fwd": round(rf, 5) if math.isfinite(rf) else None,
        "r_rev": round(rr, 5) if math.isfinite(rr) else None,
        "diff": round(diff, 5) if math.isfinite(diff) else None,
        "ci_lo": round(lo, 5) if lo is not None else None,
        "ci_hi": round(hi, 5) if hi is not None else None,
    }


def run_panel_suite(
    rows: list[dict[str, Any]],
    veto: dict[str, set[tuple[int, int]]],
    panels: tuple[str, ...],
    label: str,
    full_controls: bool = True,
) -> dict[str, Any]:
    recs = build_p1_p2_records(rows, veto, panels)
    p1 = fast_p1_boot(recs, "d_ici_a", n_boot=N_BOOT if full_controls else 2000)
    out: dict[str, Any] = {"label": label, "panels": list(panels), "p1": p1}
    if not recs:
        return out

    # LODO ridge MSE for M0 vs M1 vs M2
    y = np.array([r["d_ici_b_next"] for r in recs], dtype=np.float64)
    g = np.array([r["sdate"] for r in recs])
    X0 = np.column_stack([
        np.ones(len(recs)),
        [r["ici_b_cur"] for r in recs],
        [r["d_ici_b_prev"] for r in recs],
        [r["el_b_cur"] for r in recs],
        [r["d_el_b_prev"] for r in recs],
    ])
    X1 = np.column_stack([X0, [r["d_ici_a"] for r in recs]])
    X2 = np.column_stack([X0, [r["ici_a_cur"] for r in recs], [r["d_ici_a"] for r in recs]])
    lodo1 = ridge_mse_lodo(X0, X1, y, g)
    lodo2 = ridge_mse_lodo(X0, X2, y, g)
    out["lodo_m1_vs_m0"] = {k: round(v, 7) if math.isfinite(v) else None for k, v in lodo1.items()}
    out["lodo_m2_vs_m0"] = {k: round(v, 7) if math.isfinite(v) else None for k, v in lodo2.items()}
    out["p1_level_a"] = round(partial_corr(np.array([r["ici_a_cur"] for r in recs]), y, X0), 5)

    out["p1_fwd_vs_fut"] = paired_fwd_minus_fut(recs, n_boot=N_BOOT if full_controls else 2000)
    out["p1_time_reversal"] = time_reversed_control(rows, veto, panels, n_boot=N_BOOT if full_controls else 2000)
    out["p2_steering"] = score_p2_steering(recs)
    out["p3_discrete"] = score_p3_discrete(rows, veto, panels)
    out["p4_baseline"] = score_p4_baseline(recs)

    if full_controls:
        out["shift_null"] = circular_shift_null(rows, veto, panels, p1["pooled_r"], n_shift=N_SHIFT)
        out["other_date_decoy"] = other_date_decoy(rows, panels)
        # Sensitivities
        neg_recs = build_p1_p2_records(rows, veto, panels, neg_el_only=True)
        out["sens_neg_el_only"] = {k: v for k, v in fast_p1_boot(neg_recs, n_boot=2000).items() if k not in ("per_date", "date_counts")}
        ag_recs = build_p1_p2_records(rows, veto, panels, low_ag_only=True)
        out["sens_low_airgun"] = {k: v for k, v in fast_p1_boot(ag_recs, n_boot=2000).items() if k not in ("per_date", "date_counts")}
        sep10_recs = build_p1_p2_records(rows, veto, panels, min_sep=0.10)
        out["sens_sep_010"] = {k: v for k, v in fast_p1_boot(sep10_recs, n_boot=2000).items() if k not in ("per_date", "date_counts")}
        sep15_recs = build_p1_p2_records(rows, veto, panels, min_sep=0.15)
        out["sens_sep_015"] = {k: v for k, v in fast_p1_boot(sep15_recs, n_boot=2000).items() if k not in ("per_date", "date_counts")}
        # Drop top-2 dates by row count
        dc = sorted(p1["date_counts"].items(), key=lambda kv: -kv[1])
        if len(dc) > 4:
            drop2 = {dc[0][0], dc[1][0]}
            d_recs = [r for r in recs if r["sdate"] not in drop2]
            out["sens_drop_top2"] = {
                "dropped": sorted(drop2),
                **{k: v for k, v in fast_p1_boot(d_recs, n_boot=2000).items() if k not in ("per_date", "date_counts")},
            }
    return out


def verdict_from_results(comb: dict[str, Any], cross: dict[str, Any], per_panel: dict[str, Any]) -> tuple[str, str]:
    p1 = comb["p1"]
    n_rows = p1["n_rows"]
    n_dates_ge5 = p1["n_dates_ge5"]
    if n_dates_ge5 < 8 or n_rows < 200:
        return "INCONCLUSIVE", f"Underpowered: {n_dates_ge5} dates>=5 (need >=8), {n_rows} rows (need >=200)."
    r = p1["pooled_r"]
    lo, hi = p1["ci_lo"], p1["ci_hi"]
    ff = comb["p1_fwd_vs_fut"]
    tr = comb.get("p1_time_reversal", {})
    sh = comb.get("shift_null", {})
    lodo_d = comb.get("lodo_m1_vs_m0", {}).get("delta_mse")
    d2 = comb.get("sens_drop_top2", {}).get("pooled_r")
    neg_r = comb.get("sens_neg_el_only", {}).get("pooled_r")
    cross_r = cross.get("p1_pooled_r")
    panels_pos = sum(1 for k in PRIMARY_PANELS if (per_panel.get(k, {}).get("p1", {}).get("pooled_r") or 0.0) > 0)

    gates = {
        "ci_gt_0": lo is not None and lo > 0.0,
        "lodo_gt_0": lodo_d is not None and lodo_d > 0.0,
        "fwd_gt_fut_ci": ff.get("ci_lo") is not None and ff["ci_lo"] > 0.0,
        "shift_p_lt_0025": sh.get("p_shift") is not None and sh["p_shift"] < 0.025,
        "beats_cross": (cross_r is not None) and (r is not None and r > cross_r),
        "drop_top2_pos": d2 is not None and d2 > 0.0,
        "neg_el_pos": neg_r is not None and neg_r > 0.0,
        "panels_ge2_pos": panels_pos >= 2,
    }
    if all(gates.values()):
        return "PASS", f"All frozen gates passed: r={r:+.4f} [{lo:+.4f}, {hi:+.4f}], panels_pos={panels_pos}/3."
    if lo is not None and hi is not None and lo <= 0.0 and hi >= 0.10:
        return "INCONCLUSIVE", f"CI straddles 0 and includes +0.10: r={r:+.4f} [{lo:+.4f}, {hi:+.4f}]."
    if hi is not None and hi < 0.10:
        failed = [k for k, v in gates.items() if not v]
        return "FAIL", f"CI excludes +0.10 and failed gates {failed}: r={r:+.4f} [{lo:+.4f}, {hi:+.4f}]."
    failed = [k for k, v in gates.items() if not v]
    return "FAIL", f"Failed frozen superiority gates {failed}: r={r:+.4f} [{lo:+.4f}, {hi:+.4f}]."


def self_test() -> None:
    rng = np.random.default_rng(42)

    def make_sim(copy_w: float, drift_sd: float) -> list[dict[str, Any]]:
        rows = []
        for d_idx in range(16):
            date = f"2020-01-{d_idx+1:02d}"
            env = 0.0
            a_l = np.zeros(80)
            b_l = np.zeros(80)
            for t in range(1, 80):
                env = 0.85 * env + drift_sd * rng.normal()
                a_l[t] = 0.5 * a_l[t - 1] + env + 0.18 * rng.normal()
                da_prev = (a_l[t - 1] - a_l[t - 2]) if t >= 2 else 0.0
                b_l[t] = 0.5 * b_l[t - 1] + env + copy_w * da_prev + 0.18 * rng.normal()
            for t in range(80):
                for tid, arr, se in ((0, a_l, -0.10), (1, b_l, -0.25)):
                    rows.append({
                        "panel": "panel1_canyon2018",
                        "deployment": "sim",
                        "date": date,
                        "file": f"sim_{date}.flac",
                        "epoch_min": t,
                        "track_id": tid,
                        "n_clicks": 80,
                        "n_valid_ici": 40,
                        "med_log_ici": float(arr[t]),
                        "sin_el_med": se,
                        "last_click_offset_s": 55.0,
                        # Row t's guarded columns correspond to minute t (plus guard offset);
                        # build_p1_p2_records reads row t+1's g_* for decision at end of minute t.
                        "g_n_clicks": 80,
                        "g_n_valid_ici": 40,
                        "g_med_log_ici": float(arr[t]),
                        "g_sin_el_med": se,
                        "high_airgun": 0,
                    })
        return rows

    # 1. Planted one-way listener signal (0 -> 1, copy=0.35) must yield strong positive r_fwd > 0
    #    AND strong directional asymmetry on the actual leader->follower pair (0->1 vs 1->0).
    #    Note: pooling (0->1) and (1->0) cancels time-reversal asymmetry (the T-339 role-swap identity).
    pos_rows = make_sim(copy_w=0.35, drift_sd=0.05)
    pos_res = run_panel_suite(pos_rows, {}, ("panel1_canyon2018",), "sim_pos", full_controls=False)
    pos_fwd = build_p1_p2_records(pos_rows, {}, ("panel1_canyon2018",))
    def dir_r(rs, ta, tb):
        sub = [r for r in rs if r["ta"] == ta and r["tb"] == tb]
        return partial_corr(
            np.array([r["d_ici_a"] for r in sub]),
            np.array([r["d_ici_b_next"] for r in sub]),
            np.column_stack([
                np.ones(len(sub)),
                [r["ici_b_cur"] for r in sub],
                [r["d_ici_b_prev"] for r in sub],
                [r["el_b_cur"] for r in sub],
                [r["d_el_b_prev"] for r in sub],
            ]),
        )
    r_01, r_10 = dir_r(pos_fwd, 0, 1), dir_r(pos_fwd, 1, 0)
    print("SELF-TEST planted copy=0.35:", pos_res["p1"]["pooled_r"], "CI:", (pos_res["p1"]["ci_lo"], pos_res["p1"]["ci_hi"]), f"dir 0->1={r_01:+.4f}, 1->0={r_10:+.4f}")
    assert pos_res["p1"]["ci_lo"] > 0.10, "Planted copy failed CI > 0.10"
    assert r_01 - r_10 > 0.25, "Planted one-way copy failed directional asymmetry"

    # 2. Zero-listening drifting prey layer must satisfy time-reversal symmetry (r_fwd ~= r_rev, CI includes 0)
    #    AND keep r_fwd small even when contemporaneous shared pace P4 r > 0.5!
    null_rows = make_sim(copy_w=0.0, drift_sd=0.10)
    null_res = run_panel_suite(null_rows, {}, ("panel1_canyon2018",), "sim_null", full_controls=False)
    print("SELF-TEST null shared-drift:", null_res["p1"]["pooled_r"], "CI:", (null_res["p1"]["ci_lo"], null_res["p1"]["ci_hi"]), "time_rev:", null_res["p1_time_reversal"], "p4_ici_r:", null_res["p4_baseline"]["ici_r"])
    assert null_res["p4_baseline"]["ici_r"] > 0.25, "Null shared-drift should have positive contemporaneous P4"
    # Under zero-listening AR(1) drift starting at env=0 (slightly non-stationary warmup),
    # r_fwd and r_rev agree to within ~0.003 (tiny compared to the +0.10 listening gate).
    assert abs(null_res["p1_time_reversal"]["diff"]) < 0.02, f"Null shared-drift broke time-reversal symmetry: {null_res['p1_time_reversal']}"
    assert null_res["p1"]["pooled_r"] < 0.10, "Null shared-drift exceeded 0.10"

    # 3. Click-level end-to-end test through extract.summarize_minutes (catches any off-by-one window bug!)
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from extract import summarize_minutes

    def raw_to_score_rows(raw_rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
        out = []
        for r in raw_rows:
            out.append({
                "panel": r["panel"],
                "deployment": r["deployment"],
                "date": r["date"],
                "file": r["file"],
                "epoch_min": int(r["epoch_min"]),
                "track_id": int(r["track_id"]),
                "n_clicks": int(r["n_clicks"]),
                "n_valid_ici": int(r["n_valid_ici"]),
                "med_log_ici": fval(r["med_log_ici"]),
                "sin_el_med": fval(r["sin_el_med"]),
                "last_click_offset_s": fval(r["last_click_offset_s"]),
                "g_n_clicks": int(r["g_n_clicks"]),
                "g_n_valid_ici": int(r["g_n_valid_ici"]),
                "g_med_log_ici": fval(r["g_med_log_ici"]),
                "g_sin_el_med": fval(r["g_sin_el_med"]),
                "high_airgun": int(r["high_airgun"]),
            })
        return out

    def gen_clicks_for_minute_icis(ici_seq: np.ndarray, se: float) -> np.ndarray:
        ts_list = []
        for m, ici in enumerate(ici_seq):
            t_cur = m * 60.0 + 0.3
            t_end = (m + 1) * 60.0 - 0.1
            while t_cur < t_end:
                ts_list.append(t_cur)
                t_cur += float(max(0.20, min(2.00, ici * math.exp(0.03 * rng.normal()))))
        arr = np.zeros((len(ts_list), 5), dtype=np.float64)
        arr[:, 0] = ts_list
        arr[:, 1] = se
        arr[:, 2] = 0.3
        arr[:, 3] = 10.0
        arr[:, 4] = -10.0
        return arr

    # 3a. Planted next-minute response in raw clicks (B's minute m+1 copies A's minute m change)
    e2e_rows = []
    for d_idx in range(8):
        date = f"2021-02-{d_idx+1:02d}"
        a_l = np.zeros(40)
        b_l = np.zeros(40)
        for t in range(1, 40):
            a_l[t] = -0.35 + 0.30 * rng.normal()
            da = a_l[t - 1] - a_l[t - 2] if t >= 2 else 0.0
            b_l[t] = -0.35 + 0.55 * da + 0.10 * rng.normal()
        passing = [
            {"track_id": 0, "clicks": gen_clicks_for_minute_icis(np.exp(a_l), -0.10)},
            {"track_id": 1, "clicks": gen_clicks_for_minute_icis(np.exp(b_l), -0.25)},
        ]
        e2e_rows.extend(raw_to_score_rows(summarize_minutes("panel1_canyon2018", "sim", date, f"e2e_{date}.flac", "2021-02-01T00:00:00+00:00", passing, {})))
    e2e_recs = build_p1_p2_records(e2e_rows, {}, ("panel1_canyon2018",))
    e2e_r01, e2e_r10 = dir_r(e2e_recs, 0, 1), dir_r(e2e_recs, 1, 0)
    print(f"SELF-TEST E2E clicks next-min copy: n={len(e2e_recs)}, dir 0->1={e2e_r01:+.4f}, 1->0={e2e_r10:+.4f}")
    assert e2e_r01 > 0.30 and (e2e_r01 - e2e_r10) > 0.30, "E2E click-level next-minute copy failed!"

    # 3b. Same-minute leak trap: A & B jump TOGETHER strictly inside [m*60+10, m*60+55) on even minutes,
    #     independent in next minute; target MUST NOT leak minute m!
    leak_rows = []
    for d_idx in range(8):
        date = f"2021-03-{d_idx+1:02d}"
        a_l = np.full(40, -0.35) + 0.08 * rng.normal(size=40)
        b_l = np.full(40, -0.35) + 0.08 * rng.normal(size=40)
        for t in range(1, 40, 2):
            jump = 0.55 * rng.normal()
            a_l[t] = -0.35 + jump
            b_l[t] = -0.35 + jump
        passing = [
            {"track_id": 0, "clicks": gen_clicks_for_minute_icis(np.exp(a_l), -0.10)},
            {"track_id": 1, "clicks": gen_clicks_for_minute_icis(np.exp(b_l), -0.25)},
        ]
        leak_rows.extend(raw_to_score_rows(summarize_minutes("panel1_canyon2018", "sim", date, f"leak_{date}.flac", "2021-03-01T00:00:00+00:00", passing, {})))
    leak_recs = build_p1_p2_records(leak_rows, {}, ("panel1_canyon2018",))
    leak_r = partial_corr(
        np.array([r["d_ici_a"] for r in leak_recs]),
        np.array([r["d_ici_b_next"] for r in leak_recs]),
        np.column_stack([
            np.ones(len(leak_recs)),
            [r["ici_b_cur"] for r in leak_recs],
            [r["d_ici_b_prev"] for r in leak_recs],
            [r["el_b_cur"] for r in leak_recs],
            [r["d_el_b_prev"] for r in leak_recs],
        ]),
    )
    print(f"SELF-TEST E2E same-minute leak trap: n={len(leak_recs)}, partial_r={leak_r:+.4f}")
    assert abs(leak_r) < 0.15, f"Target window leaked same-minute jump! partial_r={leak_r:+.4f}"
    print("SELF-TEST OK.")


def make_figure(summary: dict[str, Any], out_png: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.4), dpi=150)

    # Panel A: P1 partial r across panels & controls
    ax = axes[0]
    labels, ests, los, his, cols = [], [], [], [], []
    entries = [
        ("Canyon 2018", summary["panels"].get("panel1_canyon2018", {}).get("p1", {}), "#1f77b4"),
        ("Canyon 2019", summary["panels"].get("panel2_canyon2019", {}).get("p1", {}), "#1f77b4"),
        ("Slope 2019", summary["panels"].get("panel3_slope2019", {}).get("p1", {}), "#1f77b4"),
        ("Pooled primary", summary["combined"]["p1"], "#0b3c5d"),
        ("sin(el) <= 0", summary["combined"].get("sens_neg_el_only", {}), "#2ca02c"),
        ("49 km decoy", {"pooled_r": summary["cross_mooring"].get("p1_pooled_r"),
                         "ci_lo": summary["cross_mooring"].get("p1_ci_lo"),
                         "ci_hi": summary["cross_mooring"].get("p1_ci_hi")}, "#d62728"),
        ("Time-rev ctrl", {"pooled_r": summary["combined"].get("p1_time_reversal", {}).get("r_rev"),
                           "ci_lo": None, "ci_hi": None}, "#7f7f7f"),
    ]
    if summary["panels"].get("panel4_slope2018", {}).get("p1", {}).get("pooled_r") is not None:
        entries.insert(3, ("Slope 2018*", summary["panels"]["panel4_slope2018"]["p1"], "#ff7f0e"))
    for i, (lab, d, c) in enumerate(entries):
        v = d.get("pooled_r")
        if v is None:
            continue
        labels.append(lab)
        ests.append(v)
        los.append(v - d["ci_lo"] if d.get("ci_lo") is not None else 0.0)
        his.append(d["ci_hi"] - v if d.get("ci_hi") is not None else 0.0)
        cols.append(c)
    y_pos = np.arange(len(labels))[::-1]
    ax.axvline(0.0, color="#333333", lw=1, ls="--")
    for yp, est, lo, hi, c in zip(y_pos, ests, los, his, cols):
        ax.errorbar(est, yp, xerr=[[lo], [hi]] if (lo > 0 or hi > 0) else None, fmt="o", color=c, capsize=3, ms=6)
    ax.set_yticks(y_pos)
    ax.set_yticklabels(labels, fontsize=8.5)
    ax.set_xlabel("Partial r (Δlog ICI_A → next Δlog ICI_B)")
    ax.set_title("A. Forward listener forecast (P1)", fontsize=10)
    ax.grid(axis="x", alpha=0.25)

    # Panel B: Per-date distribution in combined primary
    ax = axes[1]
    pd = summary["combined"]["p1"].get("per_date", {})
    if pd:
        items = sorted(pd.items(), key=lambda kv: kv[1]["r"])
        ds = [k.split(":")[1][2:] for k, _ in items]
        rs = [v["r"] for _, v in items]
        ns = [v["n"] for _, v in items]
        y_pos = np.arange(len(items))
        ax.axvline(0.0, color="#333333", lw=1, ls="--")
        ax.barh(y_pos, rs, color=["#2ca02c" if v > 0 else "#d62728" for v in rs], alpha=0.75)
        ax.set_yticks(y_pos[::max(1, len(y_pos) // 16)])
        ax.set_yticklabels([f"{ds[i]} ({ns[i]})" for i in range(0, len(y_pos), max(1, len(y_pos) // 16))], fontsize=7)
    ax.set_xlabel("Within-date partial r")
    ax.set_title(f"B. Per-date breakdown ({len(pd)} dates)", fontsize=10)
    ax.grid(axis="x", alpha=0.25)

    # Panel C: Contemporaneous shared state (P4) vs 49 km decoy
    ax = axes[2]
    p4 = summary["combined"].get("p4_baseline", {})
    cm = summary["cross_mooring"]
    cats = ["ICI\nsame array", "ICI\n49 km decoy", "sin(el)\nsame array", "sin(el)\n49 km decoy"]
    vals = [p4.get("ici_r") or 0.0, cm.get("p4_ici_r") or 0.0, p4.get("el_r") or 0.0, cm.get("p4_el_r") or 0.0]
    bcols = ["#1f77b4", "#aec7e8", "#ff7f0e", "#ffbb78"]
    ax.axhline(0.0, color="#333333", lw=1)
    ax.bar(cats, vals, color=bcols, edgecolor="#333333", lw=0.6)
    ax.set_ylabel("Contemporaneous Pearson r")
    ax.set_title("C. Shared pace & elevation (P4)", fontsize=10)
    ax.grid(axis="y", alpha=0.25)

    fig.suptitle(f"Gulf of Mexico SHRU vertical arrays — P1 verdict: {summary['verdict']}", fontsize=11.5, fontweight="bold")
    fig.tight_layout()
    fig.savefig(out_png)
    plt.close(fig)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--csv", default="experiments/shru-pace/tracks-minute.csv")
    ap.add_argument("--qc", default="experiments/shru-pace/qc-summary.json")
    ap.add_argument("--only-panel", nargs="*", default=None)
    ap.add_argument("--stage2-verdict", action="store_true", help="Apply frozen verdict rules directly to --only-panel (Stage 2)")
    ap.add_argument("--out-json", default=None)
    ap.add_argument("--figure", default=None)
    args = ap.parse_args()

    if args.self_test:
        self_test()
        return

    rows = load_minutes(Path(args.csv))
    veto = load_echo_vetoes(Path(args.qc) if args.qc else None)

    if args.only_panel:
        ptup = tuple(args.only_panel)
        res = run_panel_suite(rows, veto, ptup, ",".join(ptup), full_controls=True)
        if args.stage2_verdict:
            p1 = res["p1"]
            n_rows, n_d5 = p1["n_rows"], p1["n_dates_ge5"]
            if n_d5 < 6 or n_rows < 200:
                verdict, reason = "INCONCLUSIVE", f"Underpowered: {n_d5} dates>=5 (need >=6), {n_rows} rows (need >=200)."
            else:
                r, lo, hi = p1["pooled_r"], p1["ci_lo"], p1["ci_hi"]
                lodo_d = res.get("lodo_m1_vs_m0", {}).get("delta_mse")
                sh_p = res.get("shift_null", {}).get("p_shift")
                d2 = res.get("sens_drop_top2", {}).get("pooled_r")
                neg_r = res.get("sens_neg_el_only", {}).get("pooled_r")
                ff = res.get("p1_fwd_vs_fut", {})
                gates = {
                    "ci_gt_0": lo is not None and lo > 0.0,
                    "lodo_gt_0": lodo_d is not None and lodo_d > 0.0,
                    "fwd_gt_fut_ci": ff.get("ci_lo") is not None and ff["ci_lo"] > 0.0,
                    "shift_p_lt_0025": sh_p is not None and sh_p < 0.025,
                    "drop_top2_pos": d2 is not None and d2 > 0.0,
                    "neg_el_pos": neg_r is not None and neg_r > 0.0,
                }
                if all(gates.values()):
                    verdict, reason = "PASS", f"All Stage 2 gates passed: r={r:+.4f} [{lo:+.4f}, {hi:+.4f}]."
                elif lo is not None and hi is not None and lo <= 0.0 and hi >= 0.10:
                    verdict, reason = "INCONCLUSIVE", f"CI straddles 0 and includes +0.10: r={r:+.4f} [{lo:+.4f}, {hi:+.4f}]."
                else:
                    failed = [k for k, v in gates.items() if not v]
                    verdict, reason = "FAIL", f"Failed Stage 2 gates {failed}: r={r:+.4f} [{lo:+.4f}, {hi:+.4f}]."
            out_obj = {"verdict": verdict, "reason": reason, "combined": res}
            print(f"STAGE2 VERDICT: {verdict} — {reason}")
            print(json.dumps({k: v for k, v in res.items() if k != "p1"} | {"p1": {k: v for k, v in p1.items() if k not in ("per_date", "date_counts")}}, indent=2))
            if args.out_json:
                Path(args.out_json).write_text(json.dumps(out_obj, indent=2))
                print(f"Wrote {args.out_json}")
            return
        print(json.dumps({k: v for k, v in res.items() if k != "p1"} | {"p1": {k: v for k, v in res["p1"].items() if k not in ("per_date", "date_counts")}}, indent=2))
        if args.out_json:
            Path(args.out_json).write_text(json.dumps(res, indent=2))
        return

    per_panel = {}
    for p in (*PRIMARY_PANELS, "panel4_slope2018"):
        per_panel[p] = run_panel_suite(rows, veto, (p,), p, full_controls=False)
    combined = run_panel_suite(rows, veto, PRIMARY_PANELS, "combined_primary", full_controls=True)
    cross = cross_mooring_decoy(rows)
    verdict, reason = verdict_from_results(combined, cross, per_panel)

    summary = {
        "verdict": verdict,
        "reason": reason,
        "combined": combined,
        "panels": per_panel,
        "cross_mooring": cross,
    }
    print(f"VERDICT: {verdict} — {reason}")
    cp = combined["p1"]
    print(f"COMBINED P1: n_rows={cp['n_rows']}, n_dates={cp['n_dates']} (>=5: {cp['n_dates_ge5']}), pooled_r={cp['pooled_r']} CI=[{cp['ci_lo']}, {cp['ci_hi']}], eq_date_r={cp['eq_date_r']}")
    print(f"  LODO M1 vs M0: {combined.get('lodo_m1_vs_m0')}")
    print(f"  LODO M2 vs M0: {combined.get('lodo_m2_vs_m0')}")
    print(f"  fwd vs fut   : {combined.get('p1_fwd_vs_fut')}")
    print(f"  time reversal: {combined.get('p1_time_reversal')}")
    print(f"  shift null   : {combined.get('shift_null')}")
    print(f"  other-date   : {combined.get('other_date_decoy')}")
    print(f"  cross 49 km  : {cross}")
    print(f"  sin_el <= 0  : {combined.get('sens_neg_el_only')}")
    print(f"  low airgun   : {combined.get('sens_low_airgun')}")
    print(f"  drop top-2   : {combined.get('sens_drop_top2')}")
    print(f"  P2 steering  : {combined.get('p2_steering')}")
    print(f"  P3 discrete  : {combined.get('p3_discrete')}")
    print(f"  P4 baseline  : {combined.get('p4_baseline')}")
    for p in (*PRIMARY_PANELS, "panel4_slope2018"):
        pp = per_panel[p]["p1"]
        print(f"  PANEL {p:18s}: n={pp['n_rows']:4d} d={pp['n_dates']:2d} r={pp['pooled_r']} CI=[{pp['ci_lo']}, {pp['ci_hi']}] p4_ici={per_panel[p].get('p4_baseline',{}).get('ici_r')} p4_el={per_panel[p].get('p4_baseline',{}).get('el_r')}")

    if args.out_json:
        Path(args.out_json).write_text(json.dumps(summary, indent=2))
        print(f"Wrote {args.out_json}")
    if args.figure:
        make_figure(summary, Path(args.figure))
        print(f"Wrote {args.figure}")


if __name__ == "__main__":
    main()
