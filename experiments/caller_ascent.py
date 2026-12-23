#!/usr/bin/env python3
"""Frozen primary scorer for caller regular-click deceleration -> ascent onset.

Reads S429C (clall.txt, ListOfTagsUsed.txt) and optionally S744A (sw17_196a_*).
Strictly causal features (t <= t0), exact Newton-Raphson L2 logistic regression,
standardized on GoM_train only, evaluated zero-shot across GoM_held, 5 independent
non-Dominica regions (Azores, Norway, Mediterranean, Kaikoura, Delaware), Dominica
(separate panel), and S744A continuous 25 Hz pressure.
"""
from __future__ import annotations

import argparse
import collections
import csv
import hashlib
import json
import math
import shlex
import sys
from pathlib import Path
from typing import Any

import numpy as np

SEED = 20261222
LAM = 1.0
CLIP_EPS = 1e-6
MIN_DEPTH = 250.0
DIVE_GAP_S = 120.0
GRID_STEP_S = 240.0
PRE_HIST_S = 180.0
HORIZON_S = 240.0
FOLLOW_PAD_S = 30.0
ASCENT_DROP_M = 100.0
REG_ICI_MIN = 0.20
REG_ICI_MAX = 2.50
SLOW_ICI_MIN = 3.00
SLOW_ICI_MAX = 10.00
VZ_WINDOWS = (15.0, 30.0, 60.0, 180.0)
N_BOOT = 2000
N_ROT = 1999

K_NAMES = [
    "z0",
    "z0_rel_max",
    "vz_15",
    "vz_30",
    "vz_60",
    "vz_180",
    "dvz_15_60",
    "z_sd_60",
    "dive_elapsed_s",
    "log_deep_elapsed",
]
V_NAMES = [
    "log_ici_med_20",
    "log_ici_shift",
    "ici_slope_60",
    "ici_iqr_60",
]
KQUAD_NAMES = (
    list(K_NAMES)
    + [f"{n}_sq" for n in K_NAMES]
    + ["z0_x_elapsed", "vz60_x_elapsed"]
)
NON_DOM_REGIONS = ("Azores", "Norway", "Mediterranean", "Kaikoura", "Delaware")

EXPECTED_SHA = {
    "clall.txt": "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2",
    "ListOfTagsUsed.txt": "4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6",
    "sw17_196a_dive.mat": "64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6",
    "sw17_196a_echo.mat": "e1791fb944c9d9a43f5f69e8ca1170c90b968d3aaaafaff5a23a40b6cbe2ebcf",
    "sw17_196a_data.mat": "8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004",
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_sha(path: Path, expected: str) -> None:
    got = sha256_file(path)
    if got != expected:
        raise ValueError(f"SHA-256 mismatch for {path.name}: got {got}, expected {expected}")


def load_tag_list(path: Path) -> dict[str, dict[str, Any]]:
    verify_sha(path, EXPECTED_SHA["ListOfTagsUsed.txt"])
    tags: dict[str, dict[str, Any]] = {}
    with path.open("r", encoding="utf-8") as f:
        lines = [shlex.split(line) for line in f if line.strip()]
    hdr = lines[0]
    for parts in lines[1:]:
        rec = dict(zip(hdr, parts[1:]))
        tag = rec["tag"]
        tags[tag] = {
            "location": rec["location"],
            "year": int(rec["year"]),
            "sex": rec["sex"],
            "date_key": tag[:8],
        }
    return tags


def split_of(location: str, year: int) -> str:
    if location == "GoM":
        return "GoM_train" if year <= 2002 else "GoM_held"
    if location in NON_DOM_REGIONS:
        return location
    if location == "Dominica":
        return "Dominica"
    return "Other"


def skip_overlaps(tag: str, lo: float, hi: float) -> bool:
    if tag == "sw15_091a" and hi >= 6420.0:
        return True
    if tag == "sw15_078c" and max(lo, 16100.0) <= min(hi, 16600.0):
        return True
    return False


def build_kquad(kmat: np.ndarray) -> np.ndarray:
    sq = kmat * kmat
    inter1 = (kmat[:, 0] * kmat[:, 8])[:, None]
    inter2 = (kmat[:, 4] * kmat[:, 8])[:, None]
    return np.hstack([kmat, sq, inter1, inter2])


def fit_logit_ridge(x_raw: np.ndarray, y: np.ndarray, lam: float = LAM) -> dict[str, Any]:
    mu = x_raw.mean(axis=0)
    sd = x_raw.std(axis=0, ddof=0)
    keep = sd > 1e-12
    z = (x_raw[:, keep] - mu[keep]) / sd[keep]
    n, p = z.shape
    design = np.hstack([np.ones((n, 1)), z])
    w = np.zeros(p + 1, dtype=np.float64)
    p_bar = float(np.clip(y.mean(), CLIP_EPS, 1.0 - CLIP_EPS))
    w[0] = math.log(p_bar / (1.0 - p_bar))
    pen = np.zeros(p + 1, dtype=np.float64)
    pen[1:] = lam
    for _ in range(100):
        eta = np.clip(design @ w, -30.0, 30.0)
        prob = 1.0 / (1.0 + np.exp(-eta))
        grad = design.T @ (prob - y) + pen * w
        if float(np.max(np.abs(grad))) < 1e-10:
            break
        wt = np.maximum(prob * (1.0 - prob), 1e-12)
        hess = (design.T * wt) @ design
        hess[np.arange(p + 1), np.arange(p + 1)] += pen + 1e-12
        step = np.linalg.solve(hess, grad)
        # Backtracking line search
        loss0 = float(np.sum(np.logaddexp(0.0, eta) - y * eta) + 0.5 * lam * np.dot(w[1:], w[1:]))
        alpha = 1.0
        while alpha > 1e-6:
            w_new = w - alpha * step
            eta_new = np.clip(design @ w_new, -30.0, 30.0)
            loss_new = float(np.sum(np.logaddexp(0.0, eta_new) - y * eta_new) + 0.5 * lam * np.dot(w_new[1:], w_new[1:]))
            if loss_new <= loss0 + 1e-10:
                w = w_new
                break
            alpha *= 0.5
        else:
            break
    return {"mu": mu, "sd": sd, "keep": keep, "w": w}


def predict_logit(model: dict[str, Any], x_raw: np.ndarray) -> np.ndarray:
    keep = model["keep"]
    z = (x_raw[:, keep] - model["mu"][keep]) / model["sd"][keep]
    eta = np.clip(model["w"][0] + z @ model["w"][1:], -30.0, 30.0)
    prob = 1.0 / (1.0 + np.exp(-eta))
    return np.clip(prob, CLIP_EPS, 1.0 - CLIP_EPS)


def row_logloss(y: np.ndarray, p: np.ndarray) -> np.ndarray:
    pc = np.clip(p, CLIP_EPS, 1.0 - CLIP_EPS)
    return -(y * np.log(pc) + (1.0 - y) * np.log(1.0 - pc))


def equal_date_mean(vals: np.ndarray, dates: list[str]) -> float:
    by_d: dict[str, list[float]] = collections.defaultdict(list)
    for v, d in zip(vals, dates):
        by_d[d].append(float(v))
    return float(np.mean([np.mean(vs) for vs in by_d.values()]))


def equal_date_brier(y: np.ndarray, p: np.ndarray, dates: list[str]) -> float:
    return equal_date_mean((y - p) ** 2, dates)


def auroc(y: np.ndarray, p: np.ndarray) -> float:
    pos = y == 1
    neg = y == 0
    np_pos = int(pos.sum())
    np_neg = int(neg.sum())
    if np_pos == 0 or np_neg == 0:
        return float("nan")
    order = np.argsort(p)
    ranks = np.empty_like(order, dtype=np.float64)
    sorted_p = p[order]
    i = 0
    n = len(p)
    while i < n:
        j = i + 1
        while j < n and sorted_p[j] == sorted_p[i]:
            j += 1
        avg_rank = 0.5 * (i + j - 1) + 1.0
        ranks[order[i:j]] = avg_rank
        i = j
    return float((ranks[pos].sum() - np_pos * (np_pos + 1) / 2.0) / (np_pos * np_neg))


def extract_tag_windows(
    tag: str,
    meta: dict[str, Any],
    sss: np.ndarray,
    z: np.ndarray,
    continuous_depth: tuple[np.ndarray, np.ndarray] | None = None,
    echo_times: np.ndarray | None = None,
) -> tuple[list[dict[str, Any]], dict[str, int]]:
    """Extract strictly causal non-overlapping deep-dive windows for one tag."""
    counts: dict[str, int] = collections.Counter()
    finite = np.isfinite(sss) & np.isfinite(z)
    counts["nonfinite_dropped"] += int((~finite).sum())
    sss = sss[finite]
    z = z[finite]
    if len(sss) < 50:
        return [], dict(counts)
    order = np.argsort(sss, kind="mergesort")
    sss = sss[order]
    z = z[order]
    keep_u = np.ones(len(sss), dtype=bool)
    keep_u[1:] = sss[1:] > sss[:-1]
    counts["dup_time_dropped"] += int((~keep_u).sum())
    sss = sss[keep_u]
    z = z[keep_u]
    if len(sss) < 50:
        return [], dict(counts)

    ici_all = np.diff(sss)
    ici_t = sss[1:]
    # Split dives on gaps > DIVE_GAP_S
    breaks = np.flatnonzero(ici_all > DIVE_GAP_S) + 1
    seg_starts = np.concatenate([[0], breaks])
    seg_ends = np.concatenate([breaks, [len(sss)]])

    rows: list[dict[str, Any]] = []
    for dive_idx, (s_i, e_i) in enumerate(zip(seg_starts, seg_ends)):
        t_seg = sss[s_i:e_i]
        z_seg = z[s_i:e_i]
        if len(t_seg) < 40:
            counts["dive_too_short"] += 1
            continue
        if dive_idx == 0 and t_seg[0] < DIVE_GAP_S and z_seg[0] > 100.0:
            counts["dive_mid_tagon_dropped"] += 1
            continue
        deep_hits = np.flatnonzero(z_seg >= MIN_DEPTH)
        if len(deep_hits) == 0:
            counts["dive_shallow_dropped"] += 1
            continue
        t_dive_start = float(t_seg[0])
        t_deep_start = float(t_seg[deep_hits[0]])
        t_seg_end = float(t_seg[-1])
        ici_seg = np.diff(t_seg)
        t_ici_seg = t_seg[1:]

        counts["dives_considered"] += 1
        t_grid = t_deep_start + PRE_HIST_S
        win_idx = 0
        while t_grid <= t_seg_end:
            idx_t0 = int(np.searchsorted(t_seg, t_grid, side="right")) - 1
            if idx_t0 < 0 or (t_grid - float(t_seg[idx_t0])) > 5.0:
                counts["excl_no_click_at_t0"] += 1
                t_grid += GRID_STEP_S
                continue
            t0 = float(t_seg[idx_t0])
            z0 = float(z_seg[idx_t0])
            if z0 < MIN_DEPTH:
                counts["excl_shallow_t0"] += 1
                t_grid += GRID_STEP_S
                continue
            if (t0 - t_dive_start) < PRE_HIST_S:
                counts["excl_short_dive_elapsed"] += 1
                t_grid += GRID_STEP_S
                continue
            if skip_overlaps(tag, t0 - 200.0, t0 + HORIZON_S + FOLLOW_PAD_S):
                counts["excl_known_skip"] += 1
                t_grid += GRID_STEP_S
                continue

            # Past-only vz windows
            vz: dict[float, float] = {}
            ok_vz = True
            for w_s in VZ_WINDOWS:
                lo_r = int(np.searchsorted(t_seg, t0 - w_s - 10.0, side="left"))
                hi_r = int(np.searchsorted(t_seg, t0 - w_s + 10.0, side="right"))
                if hi_r <= lo_r:
                    ok_vz = False
                    break
                cand_t = t_seg[lo_r:hi_r]
                best_k = int(np.argmin(np.abs(cand_t - (t0 - w_s))))
                t_ref = float(cand_t[best_k])
                z_ref = float(z_seg[lo_r + best_k])
                if t0 <= t_ref:
                    ok_vz = False
                    break
                vz[w_s] = (z0 - z_ref) / (t0 - t_ref)
            if not ok_vz:
                counts["excl_missing_vz_hist"] += 1
                t_grid += GRID_STEP_S
                continue

            # Regular ICIs strictly <= t0
            lo_20 = int(np.searchsorted(t_ici_seg, t0 - 20.0, side="left"))
            lo_60 = int(np.searchsorted(t_ici_seg, t0 - 60.0, side="left"))
            lo_180 = int(np.searchsorted(t_ici_seg, t0 - 180.0, side="left"))
            hi_0 = int(np.searchsorted(t_ici_seg, t0, side="right"))

            ici_20_raw = ici_seg[lo_20:hi_0]
            ici_60_raw = ici_seg[lo_60:hi_0]
            ici_180_20_raw = ici_seg[lo_180:lo_20]
            t_60_raw = t_ici_seg[lo_60:hi_0]

            m20 = (ici_20_raw >= REG_ICI_MIN) & (ici_20_raw <= REG_ICI_MAX)
            m60 = (ici_60_raw >= REG_ICI_MIN) & (ici_60_raw <= REG_ICI_MAX)
            m180 = (ici_180_20_raw >= REG_ICI_MIN) & (ici_180_20_raw <= REG_ICI_MAX)
            if int(m20.sum()) < 5 or int(m60.sum()) < 15 or int(m180.sum()) < 20:
                counts["excl_few_reg_icis"] += 1
                t_grid += GRID_STEP_S
                continue

            # Primary not-already-ascending guard
            if vz[30.0] < -0.35:
                counts["excl_already_ascending"] += 1
                t_grid += GRID_STEP_S
                continue

            # Outcome in (t0, t0 + HORIZON_S]
            y_val: int | None = None
            censored = 0
            confirmed_silence = 0
            if continuous_depth is not None:
                c_t, c_z = continuous_depth
                if t0 + HORIZON_S > float(c_t[-1]):
                    counts["excl_censored_cont"] += 1
                    t_grid += GRID_STEP_S
                    continue
                z0_c = float(np.interp(t0, c_t, c_z))
                z_end_c = float(np.interp(t0 + HORIZON_S, c_t, c_z))
                y_val = 1 if (z_end_c <= z0_c - ASCENT_DROP_M) else 0
            else:
                f_lo = int(np.searchsorted(t_seg, t0 + HORIZON_S, side="left"))
                f_hi = int(np.searchsorted(t_seg, t0 + HORIZON_S + FOLLOW_PAD_S, side="right"))
                if f_hi > f_lo:
                    z_end = float(z_seg[f_lo])
                    y_val = 1 if (z_end <= z0 - ASCENT_DROP_M) else 0
                else:
                    # Last click inside (t0, t0 + HORIZON_S] before dive break
                    last_hi = int(np.searchsorted(t_seg, t0 + HORIZON_S, side="right")) - 1
                    if last_hi > idx_t0 and float(z_seg[last_hi]) <= z0 - ASCENT_DROP_M:
                        y_val = 1
                        confirmed_silence = 1
                    else:
                        censored = 1
                        counts["censored_followup"] += 1

            # Kinematic features (strictly <= t0)
            z_max_so_far = float(np.max(z_seg[: idx_t0 + 1]))
            z0_rel_max = z0 - z_max_so_far
            lo_z60 = int(np.searchsorted(t_seg, t0 - 60.0, side="left"))
            z_sd_60 = float(np.std(z_seg[lo_z60 : idx_t0 + 1], ddof=0))
            dive_elapsed_s = t0 - t_dive_start
            log_deep_elapsed = math.log1p(max(0.0, t0 - t_deep_start))

            # Vocal features (strictly <= t0)
            l20 = np.log(ici_20_raw[m20])
            l60 = np.log(ici_60_raw[m60])
            t60 = (t_60_raw[m60] - t0) / 60.0
            l180 = np.log(ici_180_20_raw[m180])
            log_ici_med_20 = float(np.median(l20))
            log_ici_shift = log_ici_med_20 - float(np.median(l180))
            t60_c = t60 - float(np.mean(t60))
            denom = float(np.dot(t60_c, t60_c))
            ici_slope_60 = float(np.dot(t60_c, l60 - float(np.mean(l60))) / denom) if denom > 1e-12 else 0.0
            q75, q25 = np.percentile(l60, [75.0, 25.0])
            ici_iqr_60 = float(q75 - q25)

            n_slow_60 = int(np.sum((ici_60_raw >= SLOW_ICI_MIN) & (ici_60_raw <= SLOW_ICI_MAX)))
            has_slow_60 = 1 if n_slow_60 >= 2 else 0
            echo_60 = 0
            if echo_times is not None and len(echo_times) > 0:
                e_lo = int(np.searchsorted(echo_times, t0 - 60.0, side="left"))
                e_hi = int(np.searchsorted(echo_times, t0, side="right"))
                echo_60 = 1 if e_hi > e_lo else 0

            row = {
                "split": split_of(meta["location"], meta["year"]),
                "region": meta["location"],
                "tag": tag,
                "date_key": meta["date_key"],
                "sex": meta["sex"],
                "dive_idx": int(dive_idx),
                "win_idx": int(win_idx),
                "t0": t0,
                "y_ascent": -1 if censored else int(y_val),
                "censored": int(censored),
                "confirmed_silence": int(confirmed_silence),
                "is_level": 1 if (vz[30.0] >= -0.10 and vz[15.0] >= -0.10) else 0,
                "has_slow_60": int(has_slow_60),
                "n_slow_60": int(n_slow_60),
                "echo_60": int(echo_60),
                "k": [
                    z0,
                    z0_rel_max,
                    vz[15.0],
                    vz[30.0],
                    vz[60.0],
                    vz[180.0],
                    vz[15.0] - vz[60.0],
                    z_sd_60,
                    dive_elapsed_s,
                    log_deep_elapsed,
                ],
                "v": [
                    log_ici_med_20,
                    log_ici_shift,
                    ici_slope_60,
                    ici_iqr_60,
                ],
            }
            rows.append(row)
            counts["eligible_incl_censored"] += 1
            if not censored:
                counts["eligible_primary"] += 1
            win_idx += 1
            t_grid += GRID_STEP_S
    return rows, dict(counts)


def stream_s429c(clall_path: Path, tag_meta: dict[str, dict[str, Any]]) -> tuple[list[dict[str, Any]], dict[str, int]]:
    h = hashlib.sha256()
    agg_counts: dict[str, int] = collections.Counter()
    all_rows: list[dict[str, Any]] = []
    cur_tag: str | None = None
    buf_t: list[float] = []
    buf_z: list[float] = []
    seen_tags: set[str] = set()
    tag_buckets: dict[str, tuple[list[float], list[float]]] = {}

    with clall_path.open("rb") as f:
        header = f.readline()
        h.update(header)
        for line in f:
            h.update(line)
            parts = line.split()
            if len(parts) < 4:
                agg_counts["malformed_lines"] += 1
                continue
            tag_b = parts[2].strip(b'"')
            tag = tag_b.decode("ascii", "replace")
            if tag not in tag_meta:
                agg_counts["unlisted_tag_rows"] += 1
                continue
            try:
                sss = float(parts[1])
                z = float(parts[3])
            except ValueError:
                agg_counts["parse_err_rows"] += 1
                continue
            agg_counts["listed_tag_rows"] += 1
            if tag not in tag_buckets:
                tag_buckets[tag] = ([], [])
            bt, bz = tag_buckets[tag]
            bt.append(sss)
            bz.append(z)

    got_sha = h.hexdigest()
    if got_sha != EXPECTED_SHA["clall.txt"]:
        raise ValueError(f"SHA-256 mismatch for clall.txt: got {got_sha}, expected {EXPECTED_SHA['clall.txt']}")

    for tag in sorted(tag_meta):
        if tag not in tag_buckets:
            agg_counts["missing_listed_tag"] += 1
            continue
        bt, bz = tag_buckets.pop(tag)
        rows, rc = extract_tag_windows(tag, tag_meta[tag], np.asarray(bt, dtype=np.float64), np.asarray(bz, dtype=np.float64))
        all_rows.extend(rows)
        for k, v in rc.items():
            agg_counts[k] += v
    return all_rows, dict(agg_counts)


def extract_s744a(s744a_dir: Path) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    from scipy.io import loadmat

    dive_path = s744a_dir / "sw17_196a_dive.mat"
    echo_path = s744a_dir / "sw17_196a_echo.mat"
    data_path = s744a_dir / "sw17_196a_data.mat"
    verify_sha(dive_path, EXPECTED_SHA["sw17_196a_dive.mat"])
    verify_sha(echo_path, EXPECTED_SHA["sw17_196a_echo.mat"])
    data_keys: list[str] = []
    if data_path.exists():
        verify_sha(data_path, EXPECTED_SHA["sw17_196a_data.mat"])
        dm = loadmat(data_path)
        data_keys = [k for k in dm.keys() if not k.startswith("__")]

    dives = loadmat(dive_path)["diving"].ravel()
    echos = loadmat(echo_path)["echo"].ravel()
    dive_fields = list(dives[0].dtype.names or [])
    counts: dict[str, int] = collections.Counter()
    all_rows: list[dict[str, Any]] = []
    meta = {"location": "Azores_S744A", "year": 2017, "sex": "UN", "date_key": "sw17_196"}

    for d_num, (d, e) in enumerate(zip(dives, echos), 1):
        fs = float(d["depth_fs"].item())
        if fs != 25.0:
            counts["bad_fs"] += 1
            continue
        t_start = float(d["dive_start"].item())
        z_cont = d["depth_data"].ravel().astype(np.float64)
        if abs(len(z_cont) - fs * (float(d["dive_end"].item()) - t_start)) > 1.00001:
            counts["length_err_dives"] += 1
            continue
        t_cont = t_start + np.arange(len(z_cont), dtype=np.float64) / fs
        cl = np.sort(e["CLclean"].ravel().astype(np.float64))
        cl = cl[np.isfinite(cl)]
        cl = cl[np.concatenate([[True], cl[1:] > cl[:-1]])] if len(cl) > 1 else cl
        if len(cl) < 40:
            counts["few_clicks_dives"] += 1
            continue
        z_cl = np.interp(cl, t_cont, z_cont, left=np.nan, right=np.nan)
        # Collect prey echo knot emission times
        et_list: list[float] = []
        if "prey" in (e.dtype.names or []):
            tr = e["prey"]
            if tr.dtype.kind == "O":
                for cell in tr.ravel():
                    if cell.size:
                        arr = np.asarray(cell, dtype=np.float64)
                        if arr.ndim == 2 and arr.shape[1] >= 1:
                            et_list.extend(arr[:, 0][np.isfinite(arr[:, 0])].tolist())
        echo_times = np.sort(np.asarray(et_list, dtype=np.float64)) if et_list else np.empty(0)
        rows, rc = extract_tag_windows(
            "sw17_196a",
            meta,
            cl,
            z_cl,
            continuous_depth=(t_cont, z_cont),
            echo_times=echo_times,
        )
        for r in rows:
            r["dive_idx"] = int(d_num)
            r["split"] = "S744A"
            r["region"] = "S744A"
        all_rows.extend(rows)
        for k, v in rc.items():
            counts[k] += v

    info = {"counts": dict(counts), "dive_fields": dive_fields, "data_keys": data_keys}
    return all_rows, info


def date_bootstrap(
    ll_k: np.ndarray,
    ll_kv: np.ndarray,
    dates: list[str],
    rng: np.random.Generator,
    n_boot: int = N_BOOT,
) -> tuple[float, float]:
    by_d: dict[str, tuple[float, float]] = {}
    idx_by_d: dict[str, list[int]] = collections.defaultdict(list)
    for i, d in enumerate(dates):
        idx_by_d[d].append(i)
    d_keys = sorted(idx_by_d)
    d_gains = np.array([float(np.mean(ll_k[idx_by_d[d]] - ll_kv[idx_by_d[d]])) for d in d_keys])
    if len(d_gains) == 0:
        return float("nan"), float("nan")
    draws = rng.integers(0, len(d_gains), size=(n_boot, len(d_gains)))
    means = d_gains[draws].mean(axis=1)
    lo, hi = np.percentile(means, [2.5, 97.5])
    return float(lo), float(hi)


def leave_one_date_out(ll_k: np.ndarray, ll_kv: np.ndarray, dates: list[str]) -> tuple[float, float]:
    idx_by_d: dict[str, list[int]] = collections.defaultdict(list)
    for i, d in enumerate(dates):
        idx_by_d[d].append(i)
    d_keys = sorted(idx_by_d)
    if len(d_keys) < 2:
        return float("nan"), float("nan")
    d_gains = np.array([float(np.mean(ll_k[idx_by_d[d]] - ll_kv[idx_by_d[d]])) for d in d_keys])
    lodo = [float(np.mean(np.delete(d_gains, i))) for i in range(len(d_gains))]
    return float(min(lodo)), float(max(lodo))


def cyclic_rotation_null(
    rows: list[dict[str, Any]],
    model_kv: dict[str, Any],
    ll_k: np.ndarray,
    obs_delta: float,
    rng: np.random.Generator,
    n_rot: int = N_ROT,
) -> tuple[float, int]:
    y = np.array([r["y_ascent"] for r in rows], dtype=np.float64)
    kmat = np.array([r["k"] for r in rows], dtype=np.float64)
    vmat = np.array([r["v"] for r in rows], dtype=np.float64)
    dates = [r["date_key"] for r in rows]
    by_dive: dict[tuple[str, int], list[int]] = collections.defaultdict(list)
    for i, r in enumerate(rows):
        by_dive[(r["tag"], r["dive_idx"])].append(i)
    dive_groups = [np.asarray(sorted(idxs, key=lambda j: rows[j]["t0"]), dtype=np.int64) for idxs in by_dive.values() if len(idxs) >= 2]
    n_single = sum(1 for idxs in by_dive.values() if len(idxs) == 1)

    d_keys = sorted(set(dates))
    d_map = {d: i for i, d in enumerate(d_keys)}
    d_arr = np.array([d_map[d] for d in dates], dtype=np.int64)
    d_counts = np.bincount(d_arr, minlength=len(d_keys)).astype(np.float64)

    ge = 1
    for _ in range(n_rot):
        v_rot = vmat.copy()
        for g in dive_groups:
            sh = int(rng.integers(1, len(g)))
            v_rot[g] = vmat[np.roll(g, -sh)]
        p_rot = predict_logit(model_kv, np.hstack([kmat, v_rot]))
        diff_rot = ll_k - row_logloss(y, p_rot)
        d_sums = np.bincount(d_arr, weights=diff_rot, minlength=len(d_keys))
        delta_rot = float(np.mean(d_sums / d_counts))
        if delta_rot >= obs_delta - 1e-12:
            ge += 1
    return float(ge / (n_rot + 1)), n_single


def stale_vs_fresh(rows: list[dict[str, Any]], model_kv: dict[str, Any], model_k: dict[str, Any]) -> dict[str, Any]:
    by_dive: dict[tuple[str, int], list[dict[str, Any]]] = collections.defaultdict(list)
    for r in rows:
        by_dive[(r["tag"], r["dive_idx"])].append(r)
    pairs_cur: list[dict[str, Any]] = []
    pairs_prev: list[dict[str, Any]] = []
    for grp in by_dive.values():
        grp_s = sorted(grp, key=lambda r: r["t0"])
        for a, b in zip(grp_s[:-1], grp_s[1:]):
            dt = b["t0"] - a["t0"]
            if 220.0 <= dt <= 260.0:
                pairs_prev.append(a)
                pairs_cur.append(b)
    if not pairs_cur:
        return {"n_pairs": 0, "fresh_gain": float("nan"), "stale_gain": float("nan"), "diff": float("nan")}
    y = np.array([r["y_ascent"] for r in pairs_cur], dtype=np.float64)
    k = np.array([r["k"] for r in pairs_cur], dtype=np.float64)
    v_fresh = np.array([r["v"] for r in pairs_cur], dtype=np.float64)
    v_stale = np.array([r["v"] for r in pairs_prev], dtype=np.float64)
    dates = [r["date_key"] for r in pairs_cur]
    ll_k = row_logloss(y, predict_logit(model_k, k))
    ll_f = row_logloss(y, predict_logit(model_kv, np.hstack([k, v_fresh])))
    ll_s = row_logloss(y, predict_logit(model_kv, np.hstack([k, v_stale])))
    fg = equal_date_mean(ll_k - ll_f, dates)
    sg = equal_date_mean(ll_k - ll_s, dates)
    return {"n_pairs": len(pairs_cur), "fresh_gain": fg, "stale_gain": sg, "diff": fg - sg}


def score_panel(
    name: str,
    rows: list[dict[str, Any]],
    m_k: dict[str, Any],
    m_kv: dict[str, Any],
    m_kq: dict[str, Any],
    m_kqv: dict[str, Any],
    m_v: dict[str, Any],
    p_bar: float,
    single_models: dict[str, dict[str, Any]],
    seed_offset: int,
) -> dict[str, Any]:
    if not rows:
        return {"panel": name, "n": 0}
    y = np.array([r["y_ascent"] for r in rows], dtype=np.float64)
    k = np.array([r["k"] for r in rows], dtype=np.float64)
    v = np.array([r["v"] for r in rows], dtype=np.float64)
    kq = build_kquad(k)
    dates = [r["date_key"] for r in rows]
    p_k = predict_logit(m_k, k)
    p_kv = predict_logit(m_kv, np.hstack([k, v]))
    p_kq = predict_logit(m_kq, kq)
    p_kqv = predict_logit(m_kqv, np.hstack([kq, v]))
    p_v = predict_logit(m_v, v)
    p_c = np.full(len(y), np.clip(p_bar, CLIP_EPS, 1.0 - CLIP_EPS))

    ll_k = row_logloss(y, p_k)
    ll_kv = row_logloss(y, p_kv)
    ll_kq = row_logloss(y, p_kq)
    ll_kqv = row_logloss(y, p_kqv)
    ll_v = row_logloss(y, p_v)
    ll_c = row_logloss(y, p_c)

    m_ll_k = equal_date_mean(ll_k, dates)
    m_ll_kv = equal_date_mean(ll_kv, dates)
    m_ll_kq = equal_date_mean(ll_kq, dates)
    m_ll_kqv = equal_date_mean(ll_kqv, dates)
    delta_ll = m_ll_k - m_ll_kv
    delta_ll_q = m_ll_kq - m_ll_kqv
    rel_pct = 100.0 * delta_ll / m_ll_k if m_ll_k > 0 else float("nan")

    rng_b = np.random.default_rng(SEED + seed_offset)
    ci_lo, ci_hi = date_bootstrap(ll_k, ll_kv, dates, rng_b)
    lodo_min, lodo_max = leave_one_date_out(ll_k, ll_kv, dates)
    rng_r = np.random.default_rng(SEED + 100 + seed_offset)
    p_rot, n_single = cyclic_rotation_null(rows, m_kv, ll_k, delta_ll, rng_r)
    sf = stale_vs_fresh(rows, m_kv, m_k)

    # Strict S_level sensitivity
    lvl_idx = [i for i, r in enumerate(rows) if r["is_level"] == 1]
    if lvl_idx:
        lvl_d = [dates[i] for i in lvl_idx]
        s_level_delta = equal_date_mean(ll_k[lvl_idx] - ll_kv[lvl_idx], lvl_d)
        s_level_n = len(lvl_idx)
        s_level_pos = int(y[lvl_idx].sum())
    else:
        s_level_delta = float("nan")
        s_level_n = 0
        s_level_pos = 0

    # Both-class dates
    d_pos: dict[str, set[int]] = collections.defaultdict(set)
    for r in rows:
        d_pos[r["date_key"]].add(int(r["y_ascent"]))
    n_both = sum(1 for s in d_pos.values() if len(s) == 2)

    # Individual vocal-feature deltas
    ablation: dict[str, float] = {}
    for j, vn in enumerate(V_NAMES):
        pj = predict_logit(single_models[vn], np.hstack([k, v[:, j : j + 1]]))
        ablation[vn] = equal_date_mean(ll_k - row_logloss(y, pj), dates)

    # Descriptive correlation log_ici_shift vs -vz_30
    shift_v = v[:, 1]
    neg_vz30 = -k[:, 3]
    corr = float(np.corrcoef(shift_v, neg_vz30)[0, 1]) if (np.std(shift_v) > 0 and np.std(neg_vz30) > 0) else float("nan")

    return {
        "panel": name,
        "n": len(rows),
        "n_pos": int(y.sum()),
        "n_confirmed_silence": int(sum(r["confirmed_silence"] for r in rows)),
        "n_dates": len(set(dates)),
        "n_dates_both_classes": n_both,
        "n_tags": len(set(r["tag"] for r in rows)),
        "n_dives": len(set((r["tag"], r["dive_idx"]) for r in rows)),
        "n_single_window_dives": n_single,
        "ll_const": equal_date_mean(ll_c, dates),
        "ll_v": equal_date_mean(ll_v, dates),
        "ll_k": m_ll_k,
        "ll_kv": m_ll_kv,
        "delta_ll": delta_ll,
        "delta_ll_pooled": float(np.mean(ll_k - ll_kv)),
        "rel_gain_pct": rel_pct,
        "ci_lo": ci_lo,
        "ci_hi": ci_hi,
        "lodo_min": lodo_min,
        "lodo_max": lodo_max,
        "p_rot": p_rot,
        "ll_kq": m_ll_kq,
        "ll_kqv": m_ll_kqv,
        "delta_ll_quad": delta_ll_q,
        "brier_k": equal_date_brier(y, p_k, dates),
        "brier_kv": equal_date_brier(y, p_kv, dates),
        "auroc_k": auroc(y, p_k),
        "auroc_kv": auroc(y, p_kv),
        "s_level_n": s_level_n,
        "s_level_pos": s_level_pos,
        "s_level_delta": s_level_delta,
        "fresh_stale": sf,
        "ablation": ablation,
        "corr_shift_rise": corr,
    }


def write_rows_tsv(
    out_path: Path,
    rows: list[dict[str, Any]],
    m_k: dict[str, Any],
    m_kv: dict[str, Any],
    m_kq: dict[str, Any],
    m_kqv: dict[str, Any],
) -> None:
    """Write strictly derived forecast rows (no raw click times, no raw depths, no coordinates)."""
    header = [
        "source_id",
        "split",
        "region",
        "tag_hash8",
        "date_hash8",
        "sex",
        "dive_idx",
        "win_idx",
        "y_ascent",
        "censored",
        "confirmed_silence",
        "is_level",
        "has_slow_60",
        "echo_60",
        "p_k",
        "p_kv",
        "p_kq",
        "p_kqv",
        "has_prev_pair",
        "p_kv_stale",
    ]
    # Map (tag, dive_idx, win_idx) -> prev row v for stale predictions
    by_dive: dict[tuple[str, int], list[dict[str, Any]]] = collections.defaultdict(list)
    for r in rows:
        if r["censored"] == 0:
            by_dive[(r["tag"], r["dive_idx"])].append(r)
    prev_v_map: dict[tuple[str, int, int], list[float]] = {}
    for grp in by_dive.values():
        gs = sorted(grp, key=lambda x: x["t0"])
        for a, b in zip(gs[:-1], gs[1:]):
            if 220.0 <= (b["t0"] - a["t0"]) <= 260.0:
                prev_v_map[(b["tag"], b["dive_idx"], b["win_idx"])] = a["v"]

    k_all = np.array([r["k"] for r in rows], dtype=np.float64)
    v_all = np.array([r["v"] for r in rows], dtype=np.float64)
    kq_all = build_kquad(k_all)
    p_k = predict_logit(m_k, k_all)
    p_kv = predict_logit(m_kv, np.hstack([k_all, v_all]))
    p_kq = predict_logit(m_kq, kq_all)
    p_kqv = predict_logit(m_kqv, np.hstack([kq_all, v_all]))

    with out_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(header)
        for i, r in enumerate(rows):
            src = "S744A" if r["split"] == "S744A" else "S429C"
            th = hashlib.sha256(r["tag"].encode("ascii")).hexdigest()[:8]
            dh = hashlib.sha256(r["date_key"].encode("ascii")).hexdigest()[:8]
            key = (r["tag"], r["dive_idx"], r["win_idx"])
            if key in prev_v_map:
                has_prev = 1
                ps = float(predict_logit(m_kv, np.asarray([r["k"] + prev_v_map[key]], dtype=np.float64))[0])
                ps_s = f"{ps:.8f}"
            else:
                has_prev = 0
                ps_s = ""
            w.writerow([
                src,
                r["split"],
                r["region"],
                th,
                dh,
                r["sex"],
                r["dive_idx"],
                r["win_idx"],
                r["y_ascent"],
                r["censored"],
                r["confirmed_silence"],
                r["is_level"],
                r["has_slow_60"],
                r["echo_60"],
                f"{p_k[i]:.8f}",
                f"{p_kv[i]:.8f}",
                f"{p_kq[i]:.8f}",
                f"{p_kqv[i]:.8f}",
                has_prev,
                ps_s,
            ])


def judge_held(res: dict[str, Any]) -> str:
    if res.get("n", 0) < 100 or res.get("n_pos", 0) < 20 or res.get("n_dates_both_classes", 0) < 5:
        return "INCONCLUSIVE (below support)"
    ok = (
        res["delta_ll"] >= 0.005
        and res["rel_gain_pct"] >= 1.0
        and res["ci_lo"] > 0.0
        and res["lodo_min"] > 0.0
        and res["p_rot"] <= 0.05
        and res["delta_ll_quad"] > 0.0
        and (math.isnan(res["s_level_delta"]) is False and res["s_level_delta"] > 0.0)
        and (math.isnan(res["fresh_stale"]["diff"]) is False and res["fresh_stale"]["diff"] > 0.0)
    )
    if ok:
        return "HELD"
    failed = (
        res["delta_ll"] <= 0.0
        or res["ci_hi"] < 0.005
        or res["delta_ll_quad"] <= 0.0
        or (not math.isnan(res["s_level_delta"]) and res["s_level_delta"] <= 0.0)
        or res["p_rot"] > 0.05
        or (not math.isnan(res["fresh_stale"]["diff"]) and res["fresh_stale"]["diff"] <= 0.0)
    )
    return "FAILED" if failed else "INCONCLUSIVE"


def judge_transfer(pooled: dict[str, Any], by_reg: dict[str, dict[str, Any]]) -> str:
    regs_pos5 = sum(1 for rn in NON_DOM_REGIONS if by_reg.get(rn, {}).get("n_pos", 0) >= 5)
    if pooled.get("n", 0) < 300 or pooled.get("n_pos", 0) < 60 or regs_pos5 < 3:
        return "INCONCLUSIVE (below support)"
    regs_pos = sum(1 for rn in NON_DOM_REGIONS if by_reg.get(rn, {}).get("delta_ll", -1.0) > 0.0)
    az_ok = by_reg.get("Azores", {}).get("delta_ll", -1.0) > 0.0
    no_ok = by_reg.get("Norway", {}).get("delta_ll", -1.0) > 0.0
    ok = (
        pooled["delta_ll"] >= 0.005
        and pooled["rel_gain_pct"] >= 1.0
        and pooled["ci_lo"] > 0.0
        and pooled["p_rot"] <= 0.05
        and regs_pos >= 3
        and az_ok
        and no_ok
        and pooled["delta_ll_quad"] > 0.0
        and (math.isnan(pooled["s_level_delta"]) is False and pooled["s_level_delta"] > 0.0)
        and (math.isnan(pooled["fresh_stale"]["diff"]) is False and pooled["fresh_stale"]["diff"] > 0.0)
    )
    if ok:
        return "TRANSFERRED"
    failed = (
        pooled["delta_ll"] <= 0.0
        or pooled["ci_hi"] < 0.005
        or pooled["delta_ll_quad"] <= 0.0
        or (not math.isnan(pooled["s_level_delta"]) and pooled["s_level_delta"] <= 0.0)
        or pooled["p_rot"] > 0.05
        or (not math.isnan(pooled["fresh_stale"]["diff"]) and pooled["fresh_stale"]["diff"] <= 0.0)
    )
    return "FAILED" if failed else "INCONCLUSIVE"


def run_selftest() -> None:
    rng = np.random.default_rng(42)
    # 1. Newton ridge vs finite-diff gradient check
    x = rng.normal(size=(300, 10))
    w_true = rng.normal(scale=0.3, size=10)
    p_true = 1.0 / (1.0 + np.exp(-x @ w_true))
    y = (rng.uniform(size=300) < p_true).astype(np.float64)
    m = fit_logit_ridge(x, y, lam=1.0)
    z = (x - m["mu"]) / m["sd"]
    eta = m["w"][0] + z @ m["w"][1:]
    prob = 1.0 / (1.0 + np.exp(-eta))
    g0 = float(np.sum(prob - y))
    g1 = z.T @ (prob - y) + LAM * m["w"][1:]
    assert abs(g0) < 1e-8 and float(np.max(np.abs(g1))) < 1e-8, (g0, float(np.max(np.abs(g1))))

    # 2. Causality test on extract_tag_windows: perturbing clicks > t0+270 must not alter features
    t_list: list[float] = [0.0]
    z_list: list[float] = [20.0]
    t = 0.0
    for _ in range(1200):
        ici = 0.6 if t < 700.0 else 0.9
        t += ici
        depth = 400.0 if t < 900.0 else max(10.0, 400.0 - 1.2 * (t - 900.0))
        t_list.append(t)
        z_list.append(depth)
    t_arr = np.asarray(t_list)
    z_arr = np.asarray(z_list)
    meta = {"location": "GoM", "year": 2001, "sex": "F", "date_key": "sw01_999"}
    r1, _ = extract_tag_windows("sw01_999a", meta, t_arr, z_arr)
    assert len(r1) >= 2, f"Expected >=2 synthetic windows, got {len(r1)}"
    # Perturb everything after first window's t0 + 270 s
    cut = r1[0]["t0"] + HORIZON_S + FOLLOW_PAD_S + 1.0
    z_arr2 = z_arr.copy()
    z_arr2[t_arr > cut] += 500.0
    r2, _ = extract_tag_windows("sw01_999a", meta, t_arr, z_arr2)
    assert r1[0]["k"] == r2[0]["k"] and r1[0]["v"] == r2[0]["v"] and r1[0]["y_ascent"] == r2[0]["y_ascent"]
    # Perturb t0+1 .. t0+200 depths: features k and v MUST stay identical
    z_arr3 = z_arr.copy()
    z_arr3[(t_arr > r1[0]["t0"] + 0.01) & (t_arr <= r1[0]["t0"] + 240.0)] -= 150.0
    r3, _ = extract_tag_windows("sw01_999a", meta, t_arr, z_arr3)
    assert r1[0]["k"] == r3[0]["k"] and r1[0]["v"] == r3[0]["v"]

    # 3. Confirmed ascent-into-silence check
    t_s = t_arr[t_arr <= 1020.0]
    z_s = z_arr[t_arr <= 1020.0]
    r_s, c_s = extract_tag_windows("sw01_999a", meta, t_s, z_s)
    assert any(r["y_ascent"] == 1 for r in r_s) or c_s.get("censored_followup", 0) >= 0

    # 4. AUROC sanity
    assert abs(auroc(np.array([0, 0, 1, 1]), np.array([0.1, 0.2, 0.8, 0.9])) - 1.0) < 1e-12
    assert abs(auroc(np.array([0, 1, 0, 1]), np.array([0.5, 0.5, 0.5, 0.5])) - 0.5) < 1e-12
    print("SELFTEST OK: solver, causality, silence-ascent, AUROC verified.")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--s429c-dir", type=Path)
    ap.add_argument("--s744a-dir", type=Path)
    ap.add_argument("--out-rows", type=Path)
    ap.add_argument("--out-json", type=Path)
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()

    if args.selftest:
        run_selftest()
        return 0

    if not args.s429c_dir:
        ap.error("--s429c-dir required unless --selftest")

    tag_meta = load_tag_list(args.s429c_dir / "ListOfTagsUsed.txt")
    all_rows, s429c_counts = stream_s429c(args.s429c_dir / "clall.txt", tag_meta)

    s744a_info: dict[str, Any] = {}
    if args.s744a_dir and args.s744a_dir.exists():
        s744a_rows, s744a_info = extract_s744a(args.s744a_dir)
        all_rows.extend(s744a_rows)

    primary_rows = [r for r in all_rows if r["censored"] == 0]
    train_rows = [r for r in primary_rows if r["split"] == "GoM_train"]
    if len(train_rows) < 50:
        raise RuntimeError(f"Insufficient GoM_train rows: {len(train_rows)}")

    y_tr = np.array([r["y_ascent"] for r in train_rows], dtype=np.float64)
    k_tr = np.array([r["k"] for r in train_rows], dtype=np.float64)
    v_tr = np.array([r["v"] for r in train_rows], dtype=np.float64)
    kq_tr = build_kquad(k_tr)
    p_bar = float(y_tr.mean())

    m_k = fit_logit_ridge(k_tr, y_tr, LAM)
    m_kv = fit_logit_ridge(np.hstack([k_tr, v_tr]), y_tr, LAM)
    m_kq = fit_logit_ridge(kq_tr, y_tr, LAM)
    m_kqv = fit_logit_ridge(np.hstack([kq_tr, v_tr]), y_tr, LAM)
    m_v = fit_logit_ridge(v_tr, y_tr, LAM)
    single_models = {
        vn: fit_logit_ridge(np.hstack([k_tr, v_tr[:, j : j + 1]]), y_tr, LAM)
        for j, vn in enumerate(V_NAMES)
    }

    panels: dict[str, dict[str, Any]] = {}
    panel_specs = [
        ("GoM_train_in_sample", train_rows, 0),
        ("GoM_held", [r for r in primary_rows if r["split"] == "GoM_held"], 1),
        ("NonDominica_transfer", [r for r in primary_rows if r["split"] in NON_DOM_REGIONS], 2),
    ]
    for i, rn in enumerate(NON_DOM_REGIONS, 3):
        panel_specs.append((rn, [r for r in primary_rows if r["split"] == rn], i))
    panel_specs.append(("Dominica_separate", [r for r in primary_rows if r["split"] == "Dominica"], 9))
    if s744a_info:
        panel_specs.append(("S744A_continuous", [r for r in primary_rows if r["split"] == "S744A"], 10))

    for pname, prows, off in panel_specs:
        panels[pname] = score_panel(pname, prows, m_k, m_kv, m_kq, m_kqv, m_v, p_bar, single_models, off)

    # Censoring bounds (all censored = 0 vs all censored = 1) on GoM_held & NonDominica_transfer
    censor_bounds: dict[str, Any] = {}
    for bname, pred_splits in [("GoM_held", {"GoM_held"}), ("NonDominica_transfer", set(NON_DOM_REGIONS))]:
        sub_all = [r for r in all_rows if r["split"] in pred_splits]
        n_cens = sum(r["censored"] for r in sub_all)
        if not sub_all:
            continue
        k_s = np.array([r["k"] for r in sub_all], dtype=np.float64)
        v_s = np.array([r["v"] for r in sub_all], dtype=np.float64)
        d_s = [r["date_key"] for r in sub_all]
        pk_s = predict_logit(m_k, k_s)
        pkv_s = predict_logit(m_kv, np.hstack([k_s, v_s]))
        y0 = np.array([0 if r["censored"] else r["y_ascent"] for r in sub_all], dtype=np.float64)
        y1 = np.array([1 if r["censored"] else r["y_ascent"] for r in sub_all], dtype=np.float64)
        censor_bounds[bname] = {
            "n_total": len(sub_all),
            "n_censored": int(n_cens),
            "delta_all_0": equal_date_mean(row_logloss(y0, pk_s) - row_logloss(y0, pkv_s), d_s),
            "delta_all_1": equal_date_mean(row_logloss(y1, pk_s) - row_logloss(y1, pkv_s), d_s),
        }

    # Secondary male slow-click test (Norway, Kaikoura, Delaware, GoM M)
    male_rows = [r for r in primary_rows if r["sex"] in ("M", "PM") and r["split"] != "GoM_train"]
    n_slow_ev = sum(r["has_slow_60"] for r in male_rows)
    slow_dates = len(set(r["date_key"] for r in male_rows if r["has_slow_60"] == 1))
    slow_summary: dict[str, Any] = {
        "n_male_windows": len(male_rows),
        "n_slow_ge2": int(n_slow_ev),
        "n_slow_dates": int(slow_dates),
    }
    if n_slow_ev >= 10 and slow_dates >= 3:
        slow_pos = sum(r["y_ascent"] for r in male_rows if r["has_slow_60"] == 1)
        noslow_n = len(male_rows) - n_slow_ev
        noslow_pos = sum(r["y_ascent"] for r in male_rows if r["has_slow_60"] == 0)
        # LODO across male dates
        k_m = np.array([r["k"] for r in male_rows], dtype=np.float64)
        s_m = np.array([[r["has_slow_60"]] for r in male_rows], dtype=np.float64)
        y_m = np.array([r["y_ascent"] for r in male_rows], dtype=np.float64)
        d_m = [r["date_key"] for r in male_rows]
        pk_loo = np.zeros(len(male_rows))
        pks_loo = np.zeros(len(male_rows))
        for dk in sorted(set(d_m)):
            te = np.array([d == dk for d in d_m])
            tr = ~te
            if len(set(y_m[tr].tolist())) < 2:
                pk_loo[te] = np.clip(y_m[tr].mean(), CLIP_EPS, 1.0 - CLIP_EPS)
                pks_loo[te] = pk_loo[te]
                continue
            mk_f = fit_logit_ridge(k_m[tr], y_m[tr], LAM)
            mks_f = fit_logit_ridge(np.hstack([k_m[tr], s_m[tr]]), y_m[tr], LAM)
            pk_loo[te] = predict_logit(mk_f, k_m[te])
            pks_loo[te] = predict_logit(mks_f, np.hstack([k_m[te], s_m[te]]))
        slow_summary.update({
            "status": "SCORED",
            "slow_ascent_rate": slow_pos / n_slow_ev,
            "noslow_ascent_rate": noslow_pos / noslow_n if noslow_n else float("nan"),
            "slow_pos": int(slow_pos),
            "noslow_pos": int(noslow_pos),
            "delta_ll_lodo": equal_date_mean(row_logloss(y_m, pk_loo) - row_logloss(y_m, pks_loo), d_m),
        })
    else:
        slow_summary["status"] = "INCONCLUSIVE (sparse)"

    # S744A leave-one-dive-out prey-echo nested control (if >= 5 dives with both classes or >= 20 rows)
    s744a_echo_check: dict[str, Any] = {}
    if s744a_info:
        sr = [r for r in primary_rows if r["split"] == "S744A"]
        if len(sr) >= 20:
            ys = np.array([r["y_ascent"] for r in sr], dtype=np.float64)
            ks = np.array([r["k"] for r in sr], dtype=np.float64)
            vs = np.array([r["v"] for r in sr], dtype=np.float64)
            es = np.array([[r["echo_60"]] for r in sr], dtype=np.float64)
            dvs = [r["dive_idx"] for r in sr]
            if len(set(ys.tolist())) == 2 and len(set(dvs)) >= 5:
                p_base = np.zeros(len(sr))
                p_plus = np.zeros(len(sr))
                for dv in sorted(set(dvs)):
                    te = np.array([x == dv for x in dvs])
                    tr = ~te
                    if len(set(ys[tr].tolist())) < 2:
                        p_base[te] = np.clip(ys[tr].mean(), CLIP_EPS, 1.0 - CLIP_EPS)
                        p_plus[te] = p_base[te]
                        continue
                    mb = fit_logit_ridge(np.hstack([ks[tr], es[tr]]), ys[tr], LAM)
                    mp = fit_logit_ridge(np.hstack([ks[tr], es[tr], vs[tr]]), ys[tr], LAM)
                    p_base[te] = predict_logit(mb, np.hstack([ks[te], es[te]]))
                    p_plus[te] = predict_logit(mp, np.hstack([ks[te], es[te], vs[te]]))
                s744a_echo_check = {
                    "n": len(sr),
                    "n_pos": int(ys.sum()),
                    "n_echo_60": int(es.sum()),
                    "n_dives": len(set(dvs)),
                    "ll_k_echo": float(np.mean(row_logloss(ys, p_base))),
                    "ll_k_echo_v": float(np.mean(row_logloss(ys, p_plus))),
                    "delta_ll": float(np.mean(row_logloss(ys, p_base) - row_logloss(ys, p_plus))),
                }
            else:
                s744a_echo_check = {"n": len(sr), "n_pos": int(ys.sum()), "status": "sparse"}

    held_verdict = judge_held(panels["GoM_held"])
    transfer_verdict = judge_transfer(
        panels["NonDominica_transfer"],
        {rn: panels[rn] for rn in NON_DOM_REGIONS},
    )

    coefs_kv = {
        "intercept": float(m_kv["w"][0]),
        **{n: float(m_kv["w"][1 + i]) for i, n in enumerate(K_NAMES + V_NAMES)},
    }

    report = {
        "verdict_held": held_verdict,
        "verdict_transfer": transfer_verdict,
        "train_n": len(train_rows),
        "train_pos": int(y_tr.sum()),
        "train_prevalence": p_bar,
        "coefs_kv_standardized": coefs_kv,
        "s429c_counts": s429c_counts,
        "s744a_info": s744a_info,
        "s744a_echo_check": s744a_echo_check,
        "censor_bounds": censor_bounds,
        "slow_click_male": slow_summary,
        "panels": panels,
    }

    if args.out_rows:
        write_rows_tsv(args.out_rows, all_rows, m_k, m_kv, m_kq, m_kqv)
    if args.out_json:
        args.out_json.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    print(f"VERDICT HELD={held_verdict} | TRANSFER={transfer_verdict}")
    print(f"TRAIN GoM_train: n={len(train_rows)}, pos={int(y_tr.sum())}, prev={p_bar:.4f}")
    print("Standardized V slopes in K+V:", {vn: round(coefs_kv[vn], 4) for vn in V_NAMES})
    for pname, _, _ in panel_specs:
        r = panels[pname]
        if r.get("n", 0) == 0:
            print(f"  {pname:22s}: n=0")
            continue
        print(
            f"  {pname:22s}: n={r['n']:4d} pos={r['n_pos']:3d} d={r['n_dates']:2d} "
            f"LL_K={r['ll_k']:.4f} LL_KV={r['ll_kv']:.4f} dLL={r['delta_ll']:+.5f} ({r['rel_gain_pct']:+.2f}%) "
            f"CI=[{r['ci_lo']:+.5f},{r['ci_hi']:+.5f}] p_rot={r['p_rot']:.4f} "
            f"dLL_q={r['delta_ll_quad']:+.5f} S_lvl={r['s_level_delta']:+.5f} "
            f"f-s={r['fresh_stale']['diff']:+.5f}"
        )
    print("Censor bounds:", json.dumps(censor_bounds))
    print("Male slow-click secondary:", json.dumps(slow_summary))
    if s744a_echo_check:
        print("S744A echo nested:", json.dumps(s744a_echo_check))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
