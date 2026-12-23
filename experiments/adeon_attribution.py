#!/usr/bin/env python3
"""
Pre-registered Stage 1 (HEAR) loudness-free 3D-DOA ground-truth benchmark of
single-hydrophone (mono Ch1) sperm whale click attribution on ADEON 4-channel
bottom landers (BLE & SAV). See experiments/adeon-attribution-plan.md.

Modes:
  --selftest               Synthetic end-to-end, #1127 O(3)/O(2), zero-leakage & SHA-256 audit
  --power-check            Dev-calibrated exact Student-t & Monte Carlo power/MDE audit
  --dev <AUDIO_DIR>        Run frozen benchmark on the 3 spent #1060 dev dates (7 FLACs)
  --eval <AUDIO_DIR>       Run frozen benchmark on the 26 pinned #1060 evaluation dates
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import tempfile
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.signal import find_peaks
from scipy.signal.windows import tukey
from scipy.stats import t as student_t

_THIS_DIR = str(Path(__file__).resolve().parent)
if _THIS_DIR not in sys.path:
    sys.path.insert(0, _THIS_DIR)
import adeon_listener as al  # noqa: E402

# ---------------------------------------------------------------------------
# Frozen constants (100% verbatim from experiments/adeon-attribution-plan.md)
# ---------------------------------------------------------------------------
FS = al.FS
OVERLAP_WIN_S = 10.0
MIN_SEP_DEG = 15.0
STRICT_SEP_DEG = 25.0
PAIR_DT_MIN_S = 0.05
PAIR_DT_MAX_S = 2.50
MIN_PAIRS_PER_CLASS_DATE = 50
MIN_PAIRS_PER_CLASS_SUBSET = 20

L2_REG = 1.0
DECISION_THR = 0.5
K_PERM_NULL = 999
PERM_SEED = 42
FLIP_SEED = 43
K_DATE_FLIPS_MC = 9999
EXACT_FLIP_MAX_N = 18

STREAM_MAX_GAP_S = 10.0
STREAM_MAX_COST = 1.50
STREAM_COST_CAP = 2.50

SYN_MIN_ISOLATED_CLICKS = 80
SYN_MIN_SNR_DB = 12.0
SYN_ISO_GUARD_S = 0.020
SYN_COLLISION_GUARD_S = 0.012
SYN_MAX_DUR_S = 240.0
SYN_SNIP_HALF = 256  # +-16 ms (512 samples)
SYN_TUKEY_ALPHA = 0.375  # flat +-10 ms, 6 ms cosine taper on each edge

MODEL_ORDER = ("M_ICI", "M_AMP", "M_ICI_AMP", "M_SPEC", "M_IPI_16K", "M_ALL")
STREAM_MODES = ("ICI", "AMP", "ICI_AMP", "ICI_AMP_SPEC")
ADEON4_SAV_DATES = frozenset({
    "2020-01-12", "2020-04-02", "2020-04-12", "2020-05-03",
    "2020-05-16", "2020-06-22", "2020-09-28", "2020-11-02",
})


# ---------------------------------------------------------------------------
# Purely Mono Ch1 Detection & Per-Click Feature Extraction (Zero 4-ch/GT Info)
# ---------------------------------------------------------------------------
def detect_mono_ch1_peaks(
    env0: np.ndarray,
    fs: int = FS,
    min_trig_snr_db: float = 8.0,
    min_peak_dist_ms: float = 12.0,
) -> np.ndarray:
    """Exact Ch1 trigger stage from adeon_listener.detect_coherent_clicks (strictly mono Ch1)."""
    n_samp = len(env0)
    block = 2 * fs
    n_blk = (n_samp + block - 1) // block
    noise_med = np.empty(n_blk, dtype=np.float32)
    noise_mad = np.empty(n_blk, dtype=np.float32)
    for b in range(n_blk):
        seg = env0[b * block : min((b + 1) * block, n_samp)]
        m = float(np.median(seg))
        mad = float(np.median(np.abs(seg - m))) * 1.4826 + 1e-12
        noise_med[b] = m
        noise_mad[b] = mad
    idx_blk = np.arange(n_samp) // block
    snr_thr = 10.0 ** (min_trig_snr_db / 20.0)
    thr_lin = noise_med[idx_blk] + snr_thr * noise_mad[idx_blk]
    snr_ratio = env0 / (noise_med[idx_blk] + 1e-12)
    score = np.where((env0 > thr_lin) & (snr_ratio >= snr_thr), env0, 0.0)
    dist = int(round(min_peak_dist_ms * 1e-3 * fs))
    peaks, _ = find_peaks(score, distance=dist)
    half = int(round(4.0 * 1e-3 * fs))
    peaks = peaks[(peaks >= half + 16) & (peaks + half + 16 < n_samp)]
    return peaks.astype(np.float64) / fs


def extract_click_mono_features(
    t_s: float,
    x_raw0: np.ndarray,
    x_bp0: np.ndarray,
    env0: np.ndarray,
    fs: int = FS,
) -> dict:
    """
    Extract strictly local mono-Ch1 features for one click at time t_s.
    - amp_pk_db, amp_rms_db: bandpass 2.0-7.5 kHz +-4.0 ms (pairwise diffs are gain-invariant).
    - spec_full (12 bins, 0.5-7.8 kHz), spec_bp (10 bins, 2.0-7.5 kHz), cent_bp: strictly gain-invariant.
    - ipi_env_ms, ipi_cep_ms (+-12 ms, lags 1.5-8.0 ms): strictly gain-invariant.
    """
    c = int(round(t_s * fs))
    n_tot = len(x_raw0)
    i0 = max(0, c - 64)
    i1 = min(n_tot, c + 64)
    eb = env0[i0:i1].astype(np.float64)
    xb = x_bp0[i0:i1].astype(np.float64)
    pk_amp = float(np.max(eb)) + 1e-12
    rms_amp = float(np.sqrt(np.mean(xb ** 2))) + 1e-12
    amp_pk_db = 20.0 * math.log10(pk_amp)
    amp_rms_db = 20.0 * math.log10(rms_amp)

    # Strictly gain-invariant spectral shape on +-4.0 ms (128 samples -> 256-pt rfft)
    if c >= 64 and c + 64 <= n_tot:
        seg = x_raw0[c - 64 : c + 64].astype(np.float64)
    else:
        seg = np.zeros(128, dtype=np.float64)
    seg = seg - np.mean(seg)
    seg_norm = float(np.linalg.norm(seg))
    if seg_norm > 0.0:
        seg = seg / seg_norm
    psd = np.abs(np.fft.rfft(seg * np.hanning(128), n=256)) ** 2
    fr = np.fft.rfftfreq(256, d=1.0 / fs)

    def make_spec_vec(f_lo: float, f_hi: float, n_bins: int) -> tuple[np.ndarray, float]:
        m = (fr >= f_lo) & (fr <= f_hi)
        pb = np.maximum(psd[m], 0.0)
        fb = fr[m]
        s_pb = float(np.sum(pb))
        p_norm = pb / s_pb if s_pb > 0.0 else np.full_like(pb, 1.0 / max(len(pb), 1))
        edges = np.linspace(f_lo, f_hi, n_bins + 1)
        vec = np.empty(n_bins, dtype=np.float64)
        for bi in range(n_bins):
            bm = (fb >= edges[bi]) & (fb <= edges[bi + 1] if bi == n_bins - 1 else fb < edges[bi + 1])
            vec[bi] = 10.0 * math.log10(float(np.mean(p_norm[bm])) + 1e-12)
        vec -= float(np.mean(vec))
        cent_khz = float(np.sum(fb * p_norm) / 1000.0)
        return vec, cent_khz

    spec_full, _ = make_spec_vec(500.0, 7800.0, 12)
    spec_bp, cent_bp = make_spec_vec(2000.0, 7500.0, 10)

    # Strictly gain-invariant 16 kHz IPI on +-12.0 ms (384 samples)
    half_i = 192
    if c >= half_i and c + half_i <= n_tot:
        eb_i = env0[c - half_i : c + half_i].astype(np.float64)
        xb_i = x_bp0[c - half_i : c + half_i].astype(np.float64)
    else:
        eb_i = np.zeros(2 * half_i, dtype=np.float64)
        xb_i = np.zeros(2 * half_i, dtype=np.float64)

    eb_z = eb_i - np.mean(eb_i)
    en = float(np.linalg.norm(eb_z))
    if en > 0.0:
        eb_z = eb_z / en
    ac = np.correlate(eb_z, eb_z, mode="full")[len(eb_z) - 1 :]
    lo_l = int(round(0.0015 * fs))  # 1.5 ms
    hi_l = int(round(0.0080 * fs))  # 8.0 ms
    ipi_env_ms = (lo_l + int(np.argmax(ac[lo_l : hi_l + 1]))) / fs * 1e3

    xw_i = (xb_i - np.mean(xb_i)) * np.hanning(len(xb_i))
    xn = float(np.linalg.norm(xw_i))
    if xn > 0.0:
        xw_i = xw_i / xn
    cep = np.abs(np.fft.irfft(np.log(np.abs(np.fft.rfft(xw_i, n=1024)) ** 2 + 1e-12), n=1024))
    ipi_cep_ms = (lo_l + int(np.argmax(cep[lo_l : hi_l + 1]))) / fs * 1e3

    return {
        "amp_pk_db": amp_pk_db,
        "amp_rms_db": amp_rms_db,
        "spec_full": spec_full,
        "spec_bp": spec_bp,
        "cent_bp": cent_bp,
        "ipi_env_ms": ipi_env_ms,
        "ipi_cep_ms": ipi_cep_ms,
    }


# ---------------------------------------------------------------------------
# Causal Streaming Mono Click-Train Tracker (Frozen Bounded Convex Formula)
# ---------------------------------------------------------------------------
def run_causal_mono_tracker(
    ts_arr: np.ndarray,
    feats: list[dict] | None,
    mode: str,
    max_gap_s: float = STREAM_MAX_GAP_S,
    max_cost: float = STREAM_MAX_COST,
    cost_cap: float = STREAM_COST_CAP,
) -> tuple[list[int], list[float]]:
    """
    Deterministic causal streaming single-hydrophone click-train tracker run over
    a sorted click stream from t=0 (ZERO ground-truth labels, ZERO 4-ch info).
    When mode == 'ICI', feats may be None (depends strictly on ts_arr only).
    """
    if mode != "ICI" and feats is None:
        raise ValueError(f"Mode {mode} requires mono click features")
    tracks: list[dict] = []
    assigned: list[int] = []
    pred_errs: list[float] = []

    for idx in range(len(ts_arr)):
        t = float(ts_arr[idx])
        amp = feats[idx]["amp_pk_db"] if feats is not None else 0.0
        spv = feats[idx]["spec_bp"] if feats is not None else None

        best_ti = -1
        best_cost = max_cost
        best_rel = 0.5

        for ti, tr in enumerate(tracks):
            dt = t - tr["last_t"]
            if dt <= 0.0 or dt > max_gap_s:
                continue

            if tr["ici_ema"] is not None:
                pred = tr["ici_ema"]
                if dt < 0.08 and pred < 0.12:
                    rel_err = abs(dt - pred) / max(pred, 0.015)
                    ici_raw = rel_err / 0.45
                else:
                    m_near = max(1, min(12, int(round(dt / max(pred, 0.05)))))
                    rel_err = abs(dt - m_near * pred) / max(pred, 0.10)
                    ici_raw = rel_err / 0.30 + 0.10 * math.log1p(m_near - 1)
            else:
                if 0.25 <= dt <= 1.50:
                    rel_err = 0.20
                    ici_raw = 0.70
                elif 0.012 <= dt <= 3.00:
                    rel_err = 0.35
                    ici_raw = 1.05
                else:
                    rel_err = 0.50
                    ici_raw = 1.80

            ici_cost = min(ici_raw, cost_cap)

            if mode == "ICI":
                cost = ici_cost
            else:
                amp_cost = min(abs(amp - tr["amp_ema"]) / 5.0 + 0.05 * math.log1p(dt), cost_cap)
                if mode == "AMP":
                    cost = amp_cost
                elif mode == "ICI_AMP":
                    cost = 0.35 * ici_cost + 0.65 * amp_cost
                elif mode == "ICI_AMP_SPEC":
                    assert spv is not None
                    spec_l2 = float(np.linalg.norm(spv - tr["spec_ema"]))
                    spec_cost = min(spec_l2 / 14.0 + 0.05 * math.log1p(dt), cost_cap)
                    cost = 0.20 * ici_cost + 0.35 * amp_cost + 0.45 * spec_cost
                else:
                    raise ValueError(f"Unknown streaming mode: {mode}")

            if cost < best_cost:
                best_cost = cost
                best_ti = ti
                best_rel = min(rel_err, 0.5)

        if best_ti >= 0:
            tr = tracks[best_ti]
            dt = t - tr["last_t"]
            if tr["ici_ema"] is None:
                if 0.012 <= dt <= 1.80:
                    tr["ici_ema"] = dt
            else:
                if dt < 0.10:
                    tr["ici_ema"] = 0.65 * tr["ici_ema"] + 0.35 * dt
                else:
                    m_near = max(1, min(6, int(round(dt / max(tr["ici_ema"], 0.05)))))
                    est = dt / m_near
                    if 0.012 <= est <= 2.0:
                        tr["ici_ema"] = 0.75 * tr["ici_ema"] + 0.25 * est
            if feats is not None:
                tr["amp_ema"] = 0.75 * tr["amp_ema"] + 0.25 * amp
                if spv is not None:
                    tr["spec_ema"] = 0.75 * tr["spec_ema"] + 0.25 * spv
            tr["last_t"] = t
            tr["n"] += 1
            assigned.append(best_ti)
            pred_errs.append(best_rel)
        else:
            tracks.append({
                "last_t": t,
                "ici_ema": None,
                "amp_ema": amp,
                "spec_ema": spv.copy() if spv is not None else None,
                "n": 1,
            })
            assigned.append(len(tracks) - 1)
            pred_errs.append(0.5)

    return assigned, pred_errs


def evaluate_streaming_assignments(gt_whales: list[int], pred_tracks: list[int]) -> dict:
    """Compute click-level clustering/tracking accuracy metrics without over-splitting bias."""
    n_c = len(gt_whales)
    if n_c == 0:
        return {}
    gt_ids = sorted(set(gt_whales))
    pr_ids = sorted(set(pred_tracks))
    g_map = {g: i for i, g in enumerate(gt_ids)}
    p_map = {p: i for i, p in enumerate(pr_ids)}
    C = np.zeros((len(gt_ids), len(pr_ids)), dtype=np.int64)
    for g, p in zip(gt_whales, pred_tracks):
        C[g_map[g], p_map[p]] += 1

    purity = float(np.sum(np.max(C, axis=0))) / n_c
    completeness = float(np.sum(np.max(C, axis=1))) / n_c
    f1 = 2.0 * purity * completeness / max(purity + completeness, 1e-12)
    r_ind, c_ind = linear_sum_assignment(-C)
    hungarian = float(C[r_ind, c_ind].sum()) / n_c

    def comb2(a: np.ndarray) -> float:
        return float(np.sum(a * (a - 1) / 2.0))

    sum_c = comb2(C)
    sum_g = comb2(np.sum(C, axis=1))
    sum_p = comb2(np.sum(C, axis=0))
    tot_c = n_c * (n_c - 1) / 2.0
    exp_idx = (sum_g * sum_p) / max(tot_c, 1.0)
    denom = 0.5 * (sum_g + sum_p) - exp_idx
    ari = (sum_c - exp_idx) / denom if abs(denom) > 1e-12 else 0.0

    n_sw, n_tr, last_g = 0, 0, {}
    for g, p in zip(gt_whales, pred_tracks):
        if p in last_g:
            n_tr += 1
            if last_g[p] != g:
                n_sw += 1
        last_g[p] = g

    n_sp, n_gt_tr, last_p = 0, 0, {}
    for g, p in zip(gt_whales, pred_tracks):
        if g in last_p:
            n_gt_tr += 1
            if last_p[g] != p:
                n_sp += 1
        last_p[g] = p

    return {
        "n_pred_tracks": len(pr_ids),
        "n_gt_whales": len(gt_ids),
        "purity": purity,
        "completeness": completeness,
        "f1": f1,
        "hungarian_acc": hungarian,
        "ari": ari,
        "switch_rate": n_sw / max(n_tr, 1),
        "false_split_rate": n_sp / max(n_gt_tr, 1),
    }


# ---------------------------------------------------------------------------
# Pairwise Feature Construction (Strictly Causal & Label-Free)
# ---------------------------------------------------------------------------
def compute_ici_pair_features(
    t_i: float,
    t_j: float,
    stream_ts: np.ndarray,
    ici_tr_i: int,
    ici_tr_j: int,
    ici_err_j: float,
) -> np.ndarray:
    """
    13 strictly causal timestamp-only features for ordered pair (t_i < t_j)
    using ONLY timestamps in stream_ts <= t_j and causal ICI tracker state.
    """
    dt = t_j - t_i
    log_dt = math.log(max(dt, 1e-4))
    in_sw_ici = 1.0 if (0.30 <= dt <= 1.30) else 0.0

    lo_b = int(np.searchsorted(stream_ts, t_i + 1e-6, side="left"))
    hi_b = int(np.searchsorted(stream_ts, t_j - 1e-6, side="right"))
    n_bet = max(0, hi_b - lo_b)

    lo_r = int(np.searchsorted(stream_ts, t_i - 5.0, side="left"))
    hi_r = int(np.searchsorted(stream_ts, t_i + 1e-6, side="right"))
    local_rate = max(hi_r - lo_r, 1) / 5.0
    exp_bet = dt * local_rate

    idx_i = int(np.searchsorted(stream_ts, t_i - 0.01, side="right"))
    past_ts = stream_ts[:idx_i]

    def p_err(tgt: float, per: float) -> float:
        if len(past_ts) == 0:
            return 0.5
        pos = int(np.searchsorted(past_ts, tgt))
        best = 1e9
        if pos < len(past_ts):
            best = min(best, abs(float(past_ts[pos]) - tgt))
        if pos > 0:
            best = min(best, abs(float(past_ts[pos - 1]) - tgt))
        return min(best / max(per, 0.05), 0.5)

    e1 = p_err(t_i - dt, dt)
    e2 = p_err(t_i - 2.0 * dt, dt)

    best_comb_excess = -1.0
    best_comb_err = 0.5
    tol_rel = 0.12
    for k_div in (1, 2, 3):
        P = dt / k_div
        if P < 0.15 or P > 1.80:
            continue
        hits = 0
        n_taps = 4 + (k_div - 1)
        errs = []
        for m in range(1, 5):
            em = p_err(t_i - m * P, P)
            errs.append(em)
            if em <= tol_rel:
                hits += 1
        if k_div > 1 and n_bet > 0:
            mid_ts = stream_ts[lo_b:hi_b]
            for m in range(1, k_div):
                tgt = t_i + m * P
                em = min(float(np.min(np.abs(mid_ts - tgt))) / P, 0.5)
                errs.append(em)
                if em <= tol_rel:
                    hits += 1
        elif k_div > 1:
            errs.extend([0.5] * (k_div - 1))
        p_rand = 1.0 - math.exp(-2.0 * tol_rel * P * local_rate)
        excess = (hits / n_taps) - p_rand
        if excess > best_comb_excess:
            best_comb_excess = excess
        mean_e = float(np.mean(errs))
        if mean_e < best_comb_err:
            best_comb_err = mean_e

    same_tr = 1.0 if (ici_tr_i == ici_tr_j) else 0.0
    return np.array([
        dt,
        log_dt,
        abs(log_dt - math.log(0.55)),
        in_sw_ici,
        float(n_bet),
        math.log1p(n_bet),
        exp_bet,
        e1,
        e2,
        best_comb_err,
        best_comb_excess,
        same_tr,
        ici_err_j,
    ], dtype=np.float64)


def compute_non_ici_pair_features(fi: dict, fj: dict) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Pure pairwise (M_AMP, M_SPEC, M_IPI_16K) difference/distance vectors."""
    f_amp = np.array([
        abs(fj["amp_pk_db"] - fi["amp_pk_db"]),
        abs(fj["amp_rms_db"] - fi["amp_rms_db"]),
    ], dtype=np.float64)

    def cos_dist(a: np.ndarray, b: np.ndarray) -> float:
        na = float(np.linalg.norm(a))
        nb = float(np.linalg.norm(b))
        if na <= 1e-12 or nb <= 1e-12:
            return 1.0
        return 1.0 - float(np.clip(np.dot(a, b) / (na * nb), -1.0, 1.0))

    f_spec = np.array([
        cos_dist(fi["spec_full"], fj["spec_full"]),
        float(np.linalg.norm(fj["spec_full"] - fi["spec_full"])),
        cos_dist(fi["spec_bp"], fj["spec_bp"]),
        float(np.linalg.norm(fj["spec_bp"] - fi["spec_bp"])),
        abs(fj["cent_bp"] - fi["cent_bp"]),
    ], dtype=np.float64)

    f_ipi = np.array([
        abs(fj["ipi_env_ms"] - fi["ipi_env_ms"]),
        abs(fj["ipi_cep_ms"] - fi["ipi_cep_ms"]),
    ], dtype=np.float64)
    return f_amp, f_spec, f_ipi


# ---------------------------------------------------------------------------
# LODO Logistic Regression & Exact Statistical Inference
# ---------------------------------------------------------------------------
def fit_logistic_l2(
    X: np.ndarray,
    y: np.ndarray,
    sample_weight: np.ndarray,
    reg: float = L2_REG,
) -> tuple[np.ndarray, float, np.ndarray, np.ndarray]:
    """Deterministic L2 logistic regression via Newton-IRLS (standardized on train only)."""
    mu = np.mean(X, axis=0)
    sd = np.std(X, axis=0)
    sd = np.where(sd > 1e-9, sd, 1.0)
    Xs = (X - mu) / sd
    n, d = Xs.shape
    X_aug = np.column_stack([Xs, np.ones(n, dtype=np.float64)])
    w = np.zeros(d + 1, dtype=np.float64)
    R = np.diag([reg] * d + [1e-6])
    for _ in range(30):
        z = np.clip(X_aug @ w, -30.0, 30.0)
        p = 1.0 / (1.0 + np.exp(-z))
        grad = X_aug.T @ (sample_weight * (p - y)) + R @ w
        wt = sample_weight * np.maximum(p * (1.0 - p), 1e-6)
        H = (X_aug.T * wt[None, :]) @ X_aug + R
        step = np.linalg.solve(H, grad)
        w -= step
        if float(np.max(np.abs(step))) < 1e-7:
            break
    return w[:-1], float(w[-1]), mu, sd


def predict_logistic(
    X: np.ndarray,
    w: np.ndarray,
    b: float,
    mu: np.ndarray,
    sd: np.ndarray,
) -> np.ndarray:
    z = np.clip(((X - mu) / sd) @ w + b, -30.0, 30.0)
    return 1.0 / (1.0 + np.exp(-z))


def roc_auc_exact(y_true: np.ndarray, scores: np.ndarray) -> float:
    y = np.asarray(y_true, dtype=np.int64)
    s = np.asarray(scores, dtype=np.float64)
    n1 = int(np.sum(y == 1))
    n0 = int(np.sum(y == 0))
    if n1 == 0 or n0 == 0:
        return 0.5
    order = np.argsort(s, kind="mergesort")
    s_sorted = s[order]
    y_sorted = y[order]
    ranks = np.empty(len(s), dtype=np.float64)
    i = 0
    while i < len(s):
        j = i + 1
        while j < len(s) and s_sorted[j] == s_sorted[i]:
            j += 1
        ranks[i:j] = 0.5 * (i + j - 1) + 1.0
        i = j
    return float((float(np.sum(ranks[y_sorted == 1])) - n1 * (n1 + 1) / 2.0) / (n1 * n0))


def pair_metrics(y_true: np.ndarray, probs: np.ndarray, thr: float = DECISION_THR) -> dict:
    y = np.asarray(y_true, dtype=np.int64)
    p = np.asarray(probs, dtype=np.float64)
    pred = (p >= thr).astype(np.int64)
    m1 = y == 1
    m0 = y == 0
    n1 = int(np.sum(m1))
    n0 = int(np.sum(m0))
    fp = int(np.sum((pred == 1) & m0))
    fn = int(np.sum((pred == 0) & m1))
    fpr = fp / max(n0, 1)
    fnr = fn / max(n1, 1)
    ber = 0.5 * (fpr + fnr)
    auc = roc_auc_exact(y, p)
    p_clip = np.clip(p, 1e-6, 1.0 - 1e-6)
    brier_bal = 0.5 * (
        float(np.mean((p[m1] - 1.0) ** 2)) if n1 > 0 else 0.0
    ) + 0.5 * (
        float(np.mean(p[m0] ** 2)) if n0 > 0 else 0.0
    )
    logloss_bal = 0.5 * (
        float(np.mean(-np.log(p_clip[m1]))) if n1 > 0 else 0.0
    ) + 0.5 * (
        float(np.mean(-np.log(1.0 - p_clip[m0]))) if n0 > 0 else 0.0
    )
    return {
        "ber": float(ber),
        "fpr": float(fpr),
        "fnr": float(fnr),
        "auc": float(auc),
        "brier_bal": float(brier_bal),
        "logloss_bal": float(logloss_bal),
    }


def exact_date_sign_flip_p(deltas: np.ndarray, seed: int = FLIP_SEED) -> tuple[float, str]:
    """
    Two-sided whole-date sign-flip randomization p-value.
    Uses exact enumeration over all 2^N sign vectors for N <= 18;
    deterministic 9,999-draw Monte Carlo for N > 18.
    """
    x = np.asarray(deltas, dtype=np.float64)
    n = len(x)
    if n == 0:
        return 1.0, "empty"
    obs = abs(float(np.mean(x)))
    if n <= EXACT_FLIP_MAX_N:
        total = 1 << n
        ge_count = 0
        chunk = min(total, 65536)
        bits = np.arange(n, dtype=np.uint32)
        for start in range(0, total, chunk):
            stop = min(total, start + chunk)
            ints = np.arange(start, stop, dtype=np.uint32)[:, None]
            signs = np.where(((ints >> bits[None, :]) & 1) == 1, 1.0, -1.0)
            means = np.abs(signs @ x) / n
            ge_count += int(np.sum(means >= obs - 1e-12))
        return float(ge_count / total), f"exact_2^{n}"
    rng = np.random.default_rng(seed)
    signs = rng.choice((-1.0, 1.0), size=(K_DATE_FLIPS_MC, n))
    means = np.abs(signs @ x) / n
    return float((1 + int(np.sum(means >= obs - 1e-12))) / (K_DATE_FLIPS_MC + 1)), f"mc_{K_DATE_FLIPS_MC}"


def summarize_date_vector(vals: np.ndarray, run_sign_flip: bool = False, seed: int = FLIP_SEED) -> dict:
    x = np.asarray(vals, dtype=np.float64)
    n = len(x)
    if n == 0:
        return {
            "n_dates": 0, "mean": None, "sd": None, "se": None, "ci95": None,
            "min": None, "max": None,
        }
    mean_v = float(np.mean(x))
    out: dict = {
        "n_dates": int(n),
        "mean": round(mean_v, 4),
        "min": round(float(np.min(x)), 4),
        "max": round(float(np.max(x)), 4),
    }
    if n >= 2:
        sd_v = float(np.std(x, ddof=1))
        se_v = sd_v / math.sqrt(n)
        t_crit = float(student_t.ppf(0.975, df=n - 1))
        out["sd"] = round(sd_v, 4)
        out["se"] = round(se_v, 4)
        out["ci95"] = [round(mean_v - t_crit * se_v, 4), round(mean_v + t_crit * se_v, 4)]
    else:
        out["sd"] = None
        out["se"] = None
        out["ci95"] = None
    if run_sign_flip:
        p_val, method = exact_date_sign_flip_p(x, seed=seed)
        out["p_date_2sided"] = round(p_val, 5)
        out["p_date_method"] = method
        sgn = 1.0 if mean_v >= 0.0 else -1.0
        net_sum = abs(float(np.sum(x)))
        out["max_single_date_leverage"] = round(float(np.max(x * sgn) / net_sum), 4) if net_sum > 1e-12 else 1.0
        if n >= 2:
            lodo_means = [float(np.mean(np.delete(x, i))) for i in range(n)]
            out["lodo_min_max"] = [round(min(lodo_means), 4), round(max(lodo_means), 4)]
            out["lodo_same_sign"] = bool(all(v * sgn > 0.0 for v in lodo_means))
        else:
            out["lodo_min_max"] = None
            out["lodo_same_sign"] = False
    return out


# ---------------------------------------------------------------------------
# File-Level Extraction of 3D-DOA Ground Truth + Mono Ch1 Pairs + Streaming
# ---------------------------------------------------------------------------
def build_file_attribution_record(
    sp: al.FileSpec,
    x_raw0: np.ndarray,
    x_bp0: np.ndarray,
    env0: np.ndarray,
    p_floor: np.ndarray,
    coh: list[dict],
    L_eff_m: float,
) -> dict:
    """
    Extract #1060 exact 3D-DOA SW tracks, overlap click pairs, mono-Ch1 features
    (both echo-free direct-SW stream and realistic raw mono-Ch1 stream), streaming
    tracker assignments, and clean isolated high-SNR donor track for synthetic control.
    """
    phys = al.invert_3d_phys_clicks(coh, sp.c_mps, L_eff_m)
    major = al.track_whales_3d(phys)
    clusters = al.cluster_whales_no_chaining(phys, major)

    sw_whales = []
    file_species: Counter = Counter()
    for w in clusters:
        sr = al.classify_track_species(x_raw0, p_floor, w["ts"])
        file_species[sr["cls"]] += 1
        if sr["cls"] == "SW":
            sw_whales.append(w)

    mono_ts = detect_mono_ch1_peaks(env0)

    # Collect all confirmed SW direct-path clicks in the file (sorted by time)
    all_sw: list[dict] = []
    for wi, w in enumerate(sw_whales):
        ts_w = w["ts"]
        for k, pidx in enumerate(w["primary_idxs"]):
            t_s = float(ts_w[k])
            prev_dt = float(t_s - ts_w[k - 1]) if k > 0 else 9.9
            next_dt = float(ts_w[k + 1] - t_s) if k + 1 < len(ts_w) else 9.9
            feat = extract_click_mono_features(t_s, x_raw0, x_bp0, env0)
            all_sw.append({
                "t_s": t_s,
                "whale": wi,
                "u": w["us"][k],
                "az_deg": float(w["azs"][k]),
                "el_deg": float(w["els"][k]),
                "min_snr_db": float(phys[pidx]["min_snr_db"]),
                "is_reg": bool(prev_dt >= 0.20 and next_dt >= 0.20),
                "feat": feat,
            })
    all_sw.sort(key=lambda c: c["t_s"])

    # Clean isolated high-SNR donor candidate for Synthetic Cross-Date Control
    coh_ts = np.array([c["t_s"] for c in coh], dtype=np.float64)
    coh_ts.sort()
    best_donor = None
    for wi, w in enumerate(sw_whales):
        iso_ts = []
        for k, pidx in enumerate(w["primary_idxs"]):
            if phys[pidx]["min_snr_db"] < SYN_MIN_SNR_DB:
                continue
            t_s = float(w["ts"][k])
            c_idx = int(round(t_s * FS))
            if c_idx < SYN_SNIP_HALF + 16 or c_idx + SYN_SNIP_HALF + 16 >= len(x_raw0):
                continue
            lo = int(np.searchsorted(coh_ts, t_s - SYN_ISO_GUARD_S, side="left"))
            hi = int(np.searchsorted(coh_ts, t_s + SYN_ISO_GUARD_S, side="right"))
            if hi - lo == 1:  # strictly isolated: only this click in +-20 ms
                iso_ts.append(t_s)
        if len(iso_ts) >= SYN_MIN_ISOLATED_CLICKS:
            if best_donor is None or len(iso_ts) > len(best_donor["iso_ts"]):
                best_donor = {
                    "date": sp.date_utc,
                    "site": sp.site,
                    "deployment": sp.deployment,
                    "amar": sp.amar,
                    "filename": sp.filename,
                    "iso_ts": np.asarray(iso_ts, dtype=np.float64),
                }

    # Quiet ambient noise blocks (for synthetic cross-date mixer)
    quiet_blocks = _extract_quiet_blocks(x_raw0, coh_ts, n_blocks=6)

    if not all_sw:
        return {
            "spec": sp,
            "n_phys": len(phys),
            "n_sw_tracks": len(sw_whales),
            "species": dict(file_species),
            "n_sw_clicks": 0,
            "n_overlap_clicks": 0,
            "n_raw_mono_triggers": int(len(mono_ts)),
            "pairs": None,
            "stream": None,
            "excl": {},
            "donor": best_donor,
            "quiet_blocks": quiet_blocks,
        }

    # Track-level multipath links
    mp_pairs: set[tuple[int, int]] = set()
    for a in range(len(sw_whales)):
        for b in range(a + 1, len(sw_whales)):
            if al.check_multipath_link(phys, sw_whales[a]["primary_idxs"], sw_whales[b]["primary_idxs"]):
                mp_pairs.add((a, b))
                mp_pairs.add((b, a))

    # Active multi-whale overlap mask (on all_sw)
    ov_mask = []
    for c in all_sw:
        t0, w0, u0 = c["t_s"], c["whale"], c["u"]
        has_other = False
        for c2 in all_sw:
            if abs(c2["t_s"] - t0) > OVERLAP_WIN_S:
                continue
            if c2["whale"] != w0 and (w0, c2["whale"]) not in mp_pairs:
                if al.ang_dist_deg(u0, c2["u"]) >= MIN_SEP_DEG:
                    has_other = True
                    break
        ov_mask.append(has_other)

    n_ov = sum(1 for fl in ov_mask if fl)
    if n_ov < 2:
        return {
            "spec": sp,
            "n_phys": len(phys),
            "n_sw_tracks": len(sw_whales),
            "species": dict(file_species),
            "n_sw_clicks": len(all_sw),
            "n_overlap_clicks": n_ov,
            "n_raw_mono_triggers": int(len(mono_ts)),
            "pairs": None,
            "stream": None,
            "excl": {},
            "donor": best_donor,
            "quiet_blocks": quiet_blocks,
        }

    # Run causal streaming trackers sequentially on FULL all_sw stream from t=0 (zero overlap leakage!)
    all_ts = np.array([c["t_s"] for c in all_sw], dtype=np.float64)
    all_feats = [c["feat"] for c in all_sw]
    stream_metrics = {}
    ici_tr_all: list[int] = []
    ici_err_all: list[float] = []

    ov_indices = [k for k, fl in enumerate(ov_mask) if fl]
    ov_gt = [all_sw[k]["whale"] for k in ov_indices]

    for mode in STREAM_MODES:
        tr_ids, tr_errs = run_causal_mono_tracker(all_ts, None if mode == "ICI" else all_feats, mode)
        if mode == "ICI":
            ici_tr_all, ici_err_all = tr_ids, tr_errs
        ov_pred = [tr_ids[k] for k in ov_indices]
        stream_metrics[mode] = evaluate_streaming_assignments(ov_gt, ov_pred)

    # Also run causal ICI-only tracker on realistic raw mono-Ch1 stream (all >= 8 dB peaks)
    raw_ici_tr, raw_ici_err = run_causal_mono_tracker(mono_ts, None, "ICI")
    # Map each all_sw click to its exact/nearest raw mono-Ch1 trigger index
    raw_idx_map = []
    for t_s in all_ts:
        pos = int(np.searchsorted(mono_ts, t_s))
        best_p = 0
        best_d = 1e9
        for cand in (pos - 1, pos):
            if 0 <= cand < len(mono_ts):
                d = abs(float(mono_ts[cand]) - float(t_s))
                if d < best_d:
                    best_d = d
                    best_p = cand
        raw_idx_map.append(best_p)

    # Build ordered click pairs (i, j) inside overlap clicks
    excl: Counter = Counter()
    y_list, ici_list, ici_raw_list, amp_list, spec_list, ipi_list = [], [], [], [], [], []
    ang_list, min_snr_list, both_reg_list, d_el_list, d_az_list = [], [], [], [], []
    u_idx_list, v_idx_list = [], []

    for oi_local, idx_i in enumerate(ov_indices):
        ci = all_sw[idx_i]
        fi = ci["feat"]
        for oj_local in range(oi_local + 1, len(ov_indices)):
            idx_j = ov_indices[oj_local]
            cj = all_sw[idx_j]
            dt = cj["t_s"] - ci["t_s"]
            if dt < PAIR_DT_MIN_S:
                continue
            if dt > PAIR_DT_MAX_S:
                break
            same = (ci["whale"] == cj["whale"])
            ang = al.ang_dist_deg(ci["u"], cj["u"])
            if not same:
                if (ci["whale"], cj["whale"]) in mp_pairs:
                    excl["multipath_link"] += 1
                    continue
                if ang < MIN_SEP_DEG:
                    excl["sep<15deg"] += 1
                    continue
            fj = cj["feat"]
            f_ici = compute_ici_pair_features(
                ci["t_s"], cj["t_s"], all_ts, ici_tr_all[idx_i], ici_tr_all[idx_j], ici_err_all[idx_j]
            )
            ri, rj = raw_idx_map[idx_i], raw_idx_map[idx_j]
            f_ici_raw = compute_ici_pair_features(
                ci["t_s"], cj["t_s"], mono_ts, raw_ici_tr[ri], raw_ici_tr[rj], raw_ici_err[rj]
            )
            f_amp, f_spec, f_ipi = compute_non_ici_pair_features(fi, fj)

            y_list.append(1 if same else 0)
            ici_list.append(f_ici)
            ici_raw_list.append(f_ici_raw)
            amp_list.append(f_amp)
            spec_list.append(f_spec)
            ipi_list.append(f_ipi)
            ang_list.append(ang)
            min_snr_list.append(min(ci["min_snr_db"], cj["min_snr_db"]))
            both_reg_list.append(1 if (ci["is_reg"] and cj["is_reg"]) else 0)
            d_el_list.append(abs(cj["el_deg"] - ci["el_deg"]))
            d_az_list.append(al.az_diff_deg(ci["az_deg"], cj["az_deg"]))
            u_idx_list.append(oi_local)
            v_idx_list.append(oj_local)

    if not y_list:
        pairs_dict = None
    else:
        pairs_dict = {
            "y": np.asarray(y_list, dtype=np.int64),
            "ici": np.asarray(ici_list, dtype=np.float64),
            "ici_raw": np.asarray(ici_raw_list, dtype=np.float64),
            "amp": np.asarray(amp_list, dtype=np.float64),
            "spec": np.asarray(spec_list, dtype=np.float64),
            "ipi": np.asarray(ipi_list, dtype=np.float64),
            "ang": np.asarray(ang_list, dtype=np.float64),
            "min_snr": np.asarray(min_snr_list, dtype=np.float64),
            "both_reg": np.asarray(both_reg_list, dtype=np.int64),
            "d_el": np.asarray(d_el_list, dtype=np.float64),
            "d_az": np.asarray(d_az_list, dtype=np.float64),
            "u_idx": np.asarray(u_idx_list, dtype=np.int64),
            "v_idx": np.asarray(v_idx_list, dtype=np.int64),
            "ov_whales": np.asarray(ov_gt, dtype=np.int64),
        }

    return {
        "spec": sp,
        "n_phys": len(phys),
        "n_sw_tracks": len(sw_whales),
        "species": dict(file_species),
        "n_sw_clicks": len(all_sw),
        "n_overlap_clicks": n_ov,
        "n_raw_mono_triggers": int(len(mono_ts)),
        "pairs": pairs_dict,
        "stream": stream_metrics,
        "excl": dict(excl),
        "donor": best_donor,
        "quiet_blocks": quiet_blocks,
    }


def _extract_quiet_blocks(x_raw0: np.ndarray, coh_ts: np.ndarray, n_blocks: int = 6) -> list[np.ndarray]:
    """Extract up to n_blocks quietest 2.0-s raw Ch1 blocks for synthetic cross-date background."""
    blk = 2 * FS
    n_tot = len(x_raw0) // blk
    cands = []
    for b in range(n_tot):
        t0, t1 = b * 2.0, (b + 1) * 2.0
        lo = int(np.searchsorted(coh_ts, t0, side="left"))
        hi = int(np.searchsorted(coh_ts, t1, side="right"))
        seg = x_raw0[b * blk : (b + 1) * blk].astype(np.float64)
        rms = float(np.sqrt(np.mean(seg ** 2)))
        cands.append((hi - lo, rms, b))
    cands.sort(key=lambda z: (z[0] > 0, z[1]))
    chosen = cands[: min(n_blocks, len(cands))]
    return [x_raw0[b * blk : (b + 1) * blk].astype(np.float64).copy() for _, _, b in chosen]


# ---------------------------------------------------------------------------
# Synthetic Zero-Circularity Cross-Date Same-Deployment Superposition Control
# ---------------------------------------------------------------------------
def build_synthetic_cross_date_mix(
    donor_a: dict,
    x_raw0_a: np.ndarray,
    env0_a: np.ndarray,
    donor_b: dict,
    x_raw0_b: np.ndarray,
    env0_b: np.ndarray,
    quiet_blocks: list[np.ndarray],
    equalize_snr: bool = False,
) -> dict:
    """
    Superpose real isolated high-SNR Ch1 click snippets (+-16 ms Tukey alpha=0.375)
    from two distinct UTC dates of the SAME deployment onto a shared real quiet
    ambient noise bed. Yields 100% mathematically exact speaker ground truth.
    """
    ta_rel = donor_a["iso_ts"] - donor_a["iso_ts"][0]
    tb_rel = donor_b["iso_ts"] - donor_b["iso_ts"][0]
    dur_syn = min(float(ta_rel[-1]), float(tb_rel[-1]), SYN_MAX_DUR_S)
    if dur_syn < 10.0 or not quiet_blocks:
        return {"ok": False}

    n_samp = int(math.ceil((dur_syn + 4.0) * FS))
    # Build smooth shared quiet noise track by cross-fading quiet 2-s blocks
    xf = int(round(0.10 * FS))  # 100 ms cross-fade
    bg = np.zeros(n_samp, dtype=np.float64)
    pos = 0
    bi = 0
    while pos < n_samp:
        blk = quiet_blocks[bi % len(quiet_blocks)]
        blk = blk - np.mean(blk)
        bi += 1
        L = len(blk)
        take = min(L, n_samp - pos)
        if pos == 0:
            bg[:take] = blk[:take]
            pos += take - xf
        else:
            ov = min(xf, take, n_samp - pos)
            if ov > 0:
                fade = np.linspace(0.0, 1.0, ov, dtype=np.float64)
                bg[pos : pos + ov] = (1.0 - fade) * bg[pos : pos + ov] + fade * blk[:ov]
            rem = take - ov
            if rem > 0:
                bg[pos + ov : pos + ov + rem] = blk[ov : ov + rem]
            pos += max(take - xf, 1)

    # Extract Tukey-windowed +-16 ms snippets and compute median bandpass peak for optional equalization
    win = tukey(2 * SYN_SNIP_HALF, alpha=SYN_TUKEY_ALPHA)

    def get_snips(
        x_raw0: np.ndarray, env0: np.ndarray, orig_ts: np.ndarray, rel_ts: np.ndarray
    ) -> tuple[list[float], list[np.ndarray], float]:
        ts_out, snips_out, pks = [], [], []
        for t_o, t_r in zip(orig_ts, rel_ts):
            if t_r > dur_syn:
                break
            c = int(round(float(t_o) * FS))
            if c < SYN_SNIP_HALF or c + SYN_SNIP_HALF > len(x_raw0):
                continue
            s = x_raw0[c - SYN_SNIP_HALF : c + SYN_SNIP_HALF].astype(np.float64)
            s = (s - np.mean(s)) * win
            ts_out.append(float(t_r) + 2.0)
            snips_out.append(s)
            pks.append(float(np.max(env0[max(0, c - 64) : min(len(env0), c + 64)])))
        return ts_out, snips_out, float(np.median(pks)) if pks else 1.0

    ts_a, snips_a, med_a = get_snips(x_raw0_a, env0_a, donor_a["iso_ts"], ta_rel)
    ts_b, snips_b, med_b = get_snips(x_raw0_b, env0_b, donor_b["iso_ts"], tb_rel)
    scale_b = (med_a / max(med_b, 1e-12)) if equalize_snr else 1.0

    x_mix = bg.copy()
    events = []
    for t_m, sn in zip(ts_a, snips_a):
        c = int(round(t_m * FS))
        if c >= SYN_SNIP_HALF and c + SYN_SNIP_HALF <= n_samp:
            x_mix[c - SYN_SNIP_HALF : c + SYN_SNIP_HALF] += sn
            events.append({"t_s": t_m, "whale": 0})
    for t_m, sn in zip(ts_b, snips_b):
        c = int(round(t_m * FS))
        if c >= SYN_SNIP_HALF and c + SYN_SNIP_HALF <= n_samp:
            x_mix[c - SYN_SNIP_HALF : c + SYN_SNIP_HALF] += scale_b * sn
            events.append({"t_s": t_m, "whale": 1})

    events.sort(key=lambda e: e["t_s"])
    # Remove ambiguous < 12 ms collisions
    clean = []
    for i, ev in enumerate(events):
        if i > 0 and (ev["t_s"] - events[i - 1]["t_s"]) < SYN_COLLISION_GUARD_S:
            continue
        if i + 1 < len(events) and (events[i + 1]["t_s"] - ev["t_s"]) < SYN_COLLISION_GUARD_S:
            continue
        clean.append(ev)

    if len(clean) < 40:
        return {"ok": False}

    x_bp_2d, env_2d = al.preprocess_bandpass_env(x_mix[:, None].astype(np.float32))
    x_bp0 = x_bp_2d[:, 0]
    env0 = env_2d[:, 0]
    for ev in clean:
        ev["feat"] = extract_click_mono_features(ev["t_s"], x_mix, x_bp0, env0)

    # Check actual median Ch1 peak dB gap after mixing
    pk0 = [ev["feat"]["amp_pk_db"] for ev in clean if ev["whale"] == 0]
    pk1 = [ev["feat"]["amp_pk_db"] for ev in clean if ev["whale"] == 1]
    med_pk_gap_db = abs(float(np.median(pk0)) - float(np.median(pk1))) if (pk0 and pk1) else 0.0

    # Causal streaming trackers on full synthetic mixture
    syn_ts = np.array([ev["t_s"] for ev in clean], dtype=np.float64)
    syn_feats = [ev["feat"] for ev in clean]
    syn_gt = [ev["whale"] for ev in clean]
    stream_res = {}
    ici_tr, ici_err = [], []
    for mode in STREAM_MODES:
        tr_ids, tr_errs = run_causal_mono_tracker(syn_ts, None if mode == "ICI" else syn_feats, mode)
        if mode == "ICI":
            ici_tr, ici_err = tr_ids, tr_errs
        stream_res[mode] = evaluate_streaming_assignments(syn_gt, tr_ids)

    # Pairwise features on dt in [0.05, 2.50] s
    y_l, ici_l, amp_l, spec_l, ipi_l = [], [], [], [], []
    for i in range(len(clean)):
        ci, fi = clean[i], clean[i]["feat"]
        for j in range(i + 1, len(clean)):
            cj = clean[j]
            dt = cj["t_s"] - ci["t_s"]
            if dt < PAIR_DT_MIN_S:
                continue
            if dt > PAIR_DT_MAX_S:
                break
            f_ici = compute_ici_pair_features(ci["t_s"], cj["t_s"], syn_ts, ici_tr[i], ici_tr[j], ici_err[j])
            f_amp, f_spec, f_ipi = compute_non_ici_pair_features(fi, cj["feat"])
            y_l.append(1 if ci["whale"] == cj["whale"] else 0)
            ici_l.append(f_ici)
            amp_l.append(f_amp)
            spec_l.append(f_spec)
            ipi_l.append(f_ipi)

    if not y_l:
        return {"ok": False}

    return {
        "ok": True,
        "date_a": donor_a["date"],
        "date_b": donor_b["date"],
        "amar": donor_a["amar"],
        "site": donor_a["site"],
        "equalize_snr": equalize_snr,
        "n_clicks": len(clean),
        "med_pk_gap_db": round(med_pk_gap_db, 2),
        "pairs": {
            "y": np.asarray(y_l, dtype=np.int64),
            "ici": np.asarray(ici_l, dtype=np.float64),
            "amp": np.asarray(amp_l, dtype=np.float64),
            "spec": np.asarray(spec_l, dtype=np.float64),
            "ipi": np.asarray(ipi_l, dtype=np.float64),
        },
        "stream": stream_res,
    }


# ---------------------------------------------------------------------------
# Feature Matrix Assembly & Cohort LODO Scoring Engine
# ---------------------------------------------------------------------------
def assemble_model_X(pdict: dict, model_name: str, use_raw_ici: bool = False) -> np.ndarray:
    ici_key = "ici_raw" if use_raw_ici else "ici"
    if model_name == "M_ICI":
        return pdict[ici_key]
    if model_name == "M_AMP":
        return pdict["amp"]
    if model_name == "M_ICI_AMP":
        return np.hstack([pdict[ici_key], pdict["amp"]])
    if model_name == "M_SPEC":
        return pdict["spec"]
    if model_name == "M_IPI_16K":
        return pdict["ipi"]
    if model_name == "M_ALL":
        return np.hstack([pdict[ici_key], pdict["amp"], pdict["spec"], pdict["ipi"]])
    raise ValueError(f"Unknown model: {model_name}")


def build_equal_date_weights(y_list: list[np.ndarray]) -> np.ndarray:
    """Equal total weight per training date, balanced 50/50 between same & diff within each date."""
    ws = []
    for yd in y_list:
        n1 = max(float(np.sum(yd == 1)), 1.0)
        n0 = max(float(np.sum(yd == 0)), 1.0)
        ws.append(np.where(yd == 1, 0.5 / n1, 0.5 / n0))
    sw = np.concatenate(ws)
    return sw / max(float(np.mean(sw)), 1e-12)


def run_within_date_label_shuffle_null(
    date_file_records: dict[str, list[dict]],
    dates: list[str],
    lodo_probs_by_date: dict[str, dict[str, np.ndarray]],
    k_perm: int = K_PERM_NULL,
    seed: int = PERM_SEED,
) -> dict:
    """
    K=999 within-file click-label permutation null preserving pair-graph correlation
    and exact whale-ID multiplicities. Fast exact float64 matmul across all 6 models.
    """
    rng = np.random.default_rng(seed)
    n_m = len(MODEL_ORDER)
    n_d = len(dates)
    ber_null = np.empty((n_m, n_d, k_perm), dtype=np.float64)

    for di, d in enumerate(dates):
        # Compute BER_perm per file (preventing multi-file Simpson's paradox on dev dates;
        # identical to date-level on all 1-file evaluation dates) and pair-weight across files.
        recs = [fr for fr in date_file_records[d] if fr["pairs"] is not None]
        pred_date = np.vstack([
            (lodo_probs_by_date[m][d] >= DECISION_THR).astype(np.float64)
            for m in MODEL_ORDER
        ])  # (n_m, P_date)
        p_tot_date = pred_date.shape[1]
        ber_date_acc = np.zeros((n_m, k_perm), dtype=np.float64)

        offset = 0
        for fr in recs:
            pd = fr["pairs"]
            p_f = len(pd["y"])
            pred_f = pred_date[:, offset : offset + p_f]
            offset += p_f
            n_pred1_f = np.sum(pred_f, axis=1)
            w_orig = pd["ov_whales"]
            u_i = pd["u_idx"]
            v_i = pd["v_idx"]
            weight_f = p_f / max(p_tot_date, 1)

            chunk = 100
            for s0 in range(0, k_perm, chunk):
                b_sz = min(chunk, k_perm - s0)
                Y_perm = np.empty((p_f, b_sz), dtype=np.float64)
                for b in range(b_sz):
                    w_sh = rng.permutation(w_orig)
                    Y_perm[:, b] = (w_sh[u_i] == w_sh[v_i]).astype(np.float64)
                n_pos = np.sum(Y_perm, axis=0)
                n_neg = p_f - n_pos
                tp = pred_f @ Y_perm
                fn = n_pos[None, :] - tp
                fp = n_pred1_f[:, None] - tp
                fpr = fp / np.maximum(n_neg[None, :], 1.0)
                fnr = fn / np.maximum(n_pos[None, :], 1.0)
                ber_date_acc[:, s0 : s0 + b_sz] += weight_f * (0.5 * (fpr + fnr))

        ber_null[:, di, :] = ber_date_acc

    mean_ber_null = np.mean(ber_null, axis=1)  # (n_m, k_perm)
    out_models = {}
    for mi, m in enumerate(MODEL_ORDER):
        out_models[m] = {
            "null_ber_mean": round(float(np.mean(mean_ber_null[mi])), 4),
            "null_ber_sd": round(float(np.std(mean_ber_null[mi], ddof=1)), 4),
        }

    idx_ici = MODEL_ORDER.index("M_ICI")
    idx_ia = MODEL_ORDER.index("M_ICI_AMP")
    idx_all = MODEL_ORDER.index("M_ALL")
    null_dber_amp = mean_ber_null[idx_ici] - mean_ber_null[idx_ia]
    null_dber_spec = mean_ber_null[idx_ia] - mean_ber_null[idx_all]
    return {
        "k_perm": int(k_perm),
        "models": out_models,
        "null_dber_amp_mean": round(float(np.mean(null_dber_amp)), 5),
        "null_dber_amp_sd": round(float(np.std(null_dber_amp, ddof=1)), 5),
        "null_dber_spec_mean": round(float(np.mean(null_dber_spec)), 5),
        "null_dber_spec_sd": round(float(np.std(null_dber_spec, ddof=1)), 5),
        "_null_dber_amp_draws": null_dber_amp,
        "_null_dber_spec_draws": null_dber_spec,
    }


def lodo_fit_predict_fold(
    date_data: dict[str, dict],
    dates: list[str],
    d_te: str,
    model_name: str,
    use_raw_ici: bool = False,
) -> tuple[np.ndarray, tuple[np.ndarray, float, np.ndarray, np.ndarray]]:
    """Fit L2 logistic regression strictly on dates != d_te and predict on d_te."""
    tr_dates = [d for d in dates if d != d_te]
    X_tr = np.vstack([assemble_model_X(date_data[d], model_name, use_raw_ici=use_raw_ici) for d in tr_dates])
    y_tr = np.concatenate([date_data[d]["y"] for d in tr_dates])
    sw_tr = build_equal_date_weights([date_data[d]["y"] for d in tr_dates])
    w, b, mu, sd = fit_logistic_l2(X_tr, y_tr, sw_tr, reg=L2_REG)
    p_te = predict_logistic(assemble_model_X(date_data[d_te], model_name, use_raw_ici=use_raw_ici), w, b, mu, sd)
    return p_te, (w, b, mu, sd)


def run_cohort_benchmark(
    file_records: list[dict],
    audio_by_filename: dict[str, tuple[np.ndarray, np.ndarray]],
    calibrations: dict[str, dict],
    calib_all_ok: bool,
    k_perm: int = K_PERM_NULL,
) -> dict:
    """Run complete frozen LODO pair benchmark, streaming summary, controls, sensitivities, and verdict."""
    # Group file records by UTC date
    by_date_recs: dict[str, list[dict]] = defaultdict(list)
    excl_total: Counter = Counter()
    for fr in file_records:
        by_date_recs[fr["spec"].date_utc].append(fr)
        excl_total.update(fr["excl"])

    all_dates = sorted(by_date_recs.keys())
    date_data: dict[str, dict] = {}
    date_meta: dict[str, dict] = {}
    excluded_dates: list[dict] = []

    for d in all_dates:
        recs = by_date_recs[d]
        sp0 = recs[0]["spec"]
        pair_recs = [r["pairs"] for r in recs if r["pairs"] is not None]
        if not pair_recs:
            excluded_dates.append({
                "date": d, "site": sp0.site, "deployment": sp0.deployment,
                "n_same": 0, "n_diff": 0, "reason": "no_overlap_pairs",
            })
            continue
        merged = {}
        for key in ("y", "ici", "ici_raw", "amp", "spec", "ipi", "ang", "min_snr", "both_reg", "d_el", "d_az"):
            merged[key] = np.concatenate([pr[key] for pr in pair_recs], axis=0)
        n_same = int(np.sum(merged["y"] == 1))
        n_diff = int(np.sum(merged["y"] == 0))
        if n_same < MIN_PAIRS_PER_CLASS_DATE or n_diff < MIN_PAIRS_PER_CLASS_DATE:
            excluded_dates.append({
                "date": d, "site": sp0.site, "deployment": sp0.deployment,
                "n_same": n_same, "n_diff": n_diff,
                "reason": f"below_floor(<{MIN_PAIRS_PER_CLASS_DATE}_per_class)",
            })
            continue
        date_data[d] = merged
        date_meta[d] = {
            "date": d,
            "site": sp0.site,
            "deployment": sp0.deployment,
            "amar": sp0.amar,
            "n_files": len(recs),
            "n_sw_clicks": int(sum(r["n_sw_clicks"] for r in recs)),
            "n_overlap_clicks": int(sum(r["n_overlap_clicks"] for r in recs)),
            "n_same": n_same,
            "n_diff": n_diff,
            "n_pairs": n_same + n_diff,
        }

    dates = sorted(date_data.keys())
    n_dates = len(dates)
    n_ble = sum(1 for d in dates if date_meta[d]["site"] == "BLE")
    n_sav = sum(1 for d in dates if date_meta[d]["site"] == "SAV")
    n_same_tot = sum(date_meta[d]["n_same"] for d in dates)
    n_diff_tot = sum(date_meta[d]["n_diff"] for d in dates)
    n_pairs_tot = n_same_tot + n_diff_tot

    if n_dates < 2:
        return {
            "n_eligible_dates": n_dates,
            "n_ble_dates": n_ble,
            "n_sav_dates": n_sav,
            "n_total_pairs": n_pairs_tot,
            "n_same_pairs": n_same_tot,
            "n_diff_pairs": n_diff_tot,
            "excluded_dates": excluded_dates,
            "exclusions": dict(excl_total),
            "coverage_gate_passed": False,
            "verdict": f"INCONCLUSIVE (coverage gap: {n_dates} eligible dates, need >= 2 for LODO and >= 10 for formal gate)",
        }

    # 1. Strict LODO fitting & out-of-sample prediction for all 6 primary models + raw-mono sensitivity
    lodo_probs: dict[str, dict[str, np.ndarray]] = {m: {} for m in MODEL_ORDER}
    lodo_metrics: dict[str, dict[str, dict]] = {m: {} for m in MODEL_ORDER}

    for mname in MODEL_ORDER:
        for d_te in dates:
            p_te, _ = lodo_fit_predict_fold(date_data, dates, d_te, mname, use_raw_ici=False)
            lodo_probs[mname][d_te] = p_te
            lodo_metrics[mname][d_te] = pair_metrics(date_data[d_te]["y"], p_te)

    # Raw mono-Ch1 stream sensitivity (M_ICI_RAW and M_ICI_RAW_AMP)
    raw_ici_bers, raw_ia_bers = [], []
    for d_te in dates:
        for mname, out_arr in (("M_ICI", raw_ici_bers), ("M_ICI_AMP", raw_ia_bers)):
            p_te, _ = lodo_fit_predict_fold(date_data, dates, d_te, mname, use_raw_ici=True)
            out_arr.append(pair_metrics(date_data[d_te]["y"], p_te)["ber"])
    raw_ici_arr = np.asarray(raw_ici_bers, dtype=np.float64)
    raw_ia_arr = np.asarray(raw_ia_bers, dtype=np.float64)

    # 2. Model-level summaries & primary/secondary contrasts
    model_summaries = {}
    ber_vecs = {}
    for mname in MODEL_ORDER:
        bers = np.array([lodo_metrics[mname][d]["ber"] for d in dates], dtype=np.float64)
        aucs = np.array([lodo_metrics[mname][d]["auc"] for d in dates], dtype=np.float64)
        briers = np.array([lodo_metrics[mname][d]["brier_bal"] for d in dates], dtype=np.float64)
        lls = np.array([lodo_metrics[mname][d]["logloss_bal"] for d in dates], dtype=np.float64)
        ber_vecs[mname] = bers
        model_summaries[mname] = {
            "ber": summarize_date_vector(bers, run_sign_flip=False),
            "auc": summarize_date_vector(aucs, run_sign_flip=False),
            "brier_bal": summarize_date_vector(briers, run_sign_flip=False),
            "logloss_bal": summarize_date_vector(lls, run_sign_flip=False),
        }

    dber_amp_vec = ber_vecs["M_ICI"] - ber_vecs["M_ICI_AMP"]
    dber_spec_vec = ber_vecs["M_ICI_AMP"] - ber_vecs["M_ALL"]
    dber_amp_sum = summarize_date_vector(dber_amp_vec, run_sign_flip=True, seed=FLIP_SEED)
    dber_spec_sum = summarize_date_vector(dber_spec_vec, run_sign_flip=True, seed=FLIP_SEED + 1)

    # 3. Within-date click-label permutation null (K=999)
    perm_raw = run_within_date_label_shuffle_null(by_date_recs, dates, lodo_probs, k_perm=k_perm, seed=PERM_SEED)
    p_perm_amp = float(
        (1 + int(np.sum(np.abs(perm_raw["_null_dber_amp_draws"]) >= abs(float(np.mean(dber_amp_vec))) - 1e-12)))
        / (k_perm + 1)
    )
    p_perm_spec = float(
        (1 + int(np.sum(np.abs(perm_raw["_null_dber_spec_draws"]) >= abs(float(np.mean(dber_spec_vec))) - 1e-12)))
        / (k_perm + 1)
    )
    perm_null_summary = {
        "k_perm": perm_raw["k_perm"],
        "models": perm_raw["models"],
        "null_dber_amp_mean": perm_raw["null_dber_amp_mean"],
        "null_dber_amp_sd": perm_raw["null_dber_amp_sd"],
        "p_perm_dber_amp_2sided": round(p_perm_amp, 4),
        "null_dber_spec_mean": perm_raw["null_dber_spec_mean"],
        "null_dber_spec_sd": perm_raw["null_dber_spec_sd"],
        "p_perm_dber_spec_2sided": round(p_perm_spec, 4),
    }

    # 4. Sensitivity subsets & station/deployment splits
    def eval_subset(mask_fn) -> dict:
        v_ici, v_ia, v_sp, v_all, auc_sp_bp = [], [], [], [], []
        for d in dates:
            dd = date_data[d]
            m = mask_fn(dd)
            y_s = dd["y"][m]
            if int(np.sum(y_s == 1)) >= MIN_PAIRS_PER_CLASS_SUBSET and int(np.sum(y_s == 0)) >= MIN_PAIRS_PER_CLASS_SUBSET:
                v_ici.append(pair_metrics(y_s, lodo_probs["M_ICI"][d][m])["ber"])
                v_ia.append(pair_metrics(y_s, lodo_probs["M_ICI_AMP"][d][m])["ber"])
                v_sp.append(pair_metrics(y_s, lodo_probs["M_SPEC"][d][m])["ber"])
                v_all.append(pair_metrics(y_s, lodo_probs["M_ALL"][d][m])["ber"])
                # Single-feature in-band 2.0-7.5 kHz spectral L2 AUC (-distance -> higher = same)
                auc_sp_bp.append(roc_auc_exact(y_s, -dd["spec"][m, 3]))
        if not v_ici:
            return {"n_dates": 0, "ber_ici": None, "ber_ici_amp": None, "ber_spec": None, "ber_all": None, "dber_amp": None, "auc_spec_bp_l2": None}
        a_ici, a_ia = np.asarray(v_ici), np.asarray(v_ia)
        return {
            "n_dates": len(v_ici),
            "ber_ici": round(float(np.mean(a_ici)), 4),
            "ber_ici_amp": round(float(np.mean(a_ia)), 4),
            "ber_spec": round(float(np.mean(v_sp)), 4),
            "ber_all": round(float(np.mean(v_all)), 4),
            "dber_amp": round(float(np.mean(a_ici - a_ia)), 4),
            "auc_spec_bp_l2": round(float(np.mean(auc_sp_bp)), 4),
        }

    sensitivities = {
        "strict_sep_ge_25deg": eval_subset(lambda dd: (dd["y"] == 1) | (dd["ang"] >= STRICT_SEP_DEG)),
        "snr_ge_12db": eval_subset(lambda dd: dd["min_snr"] >= 12.0),
        "snr_ge_18db": eval_subset(lambda dd: dd["min_snr"] >= 18.0),
        "no_buzz_reg_ici_ge_0p20s": eval_subset(lambda dd: dd["both_reg"] == 1),
        "amp_matched_dpk_le_2db": eval_subset(lambda dd: dd["amp"][:, 0] <= 2.0),
        "same_elevation_del_lt_2deg": eval_subset(lambda dd: (dd["d_el"] < 2.0) & ((dd["y"] == 1) | (dd["d_az"] >= 20.0))),
        "raw_mono_ch1_stream": {
            "n_dates": n_dates,
            "ber_ici_raw": round(float(np.mean(raw_ici_arr)), 4),
            "ber_ici_raw_amp": round(float(np.mean(raw_ia_arr)), 4),
            "dber_amp_raw": summarize_date_vector(raw_ici_arr - raw_ia_arr, run_sign_flip=True, seed=FLIP_SEED + 2),
        },
        "drop_2019_05_01": summarize_date_vector(
            np.array([dber_amp_vec[i] for i, d in enumerate(dates) if d != "2019-05-01"], dtype=np.float64),
            run_sign_flip=True, seed=FLIP_SEED + 3,
        ),
        "exclude_adeon4_sav": summarize_date_vector(
            np.array([dber_amp_vec[i] for i, d in enumerate(dates) if d not in ADEON4_SAV_DATES], dtype=np.float64),
            run_sign_flip=True, seed=FLIP_SEED + 4,
        ),
    }

    def subgroup_dber(pred_fn) -> dict:
        idxs = [i for i, d in enumerate(dates) if pred_fn(date_meta[d])]
        if not idxs:
            return {"n_dates": 0, "ber_ici": None, "ber_ici_amp": None, "ber_all": None, "dber_amp": None}
        return {
            "n_dates": len(idxs),
            "ber_ici": round(float(np.mean(ber_vecs["M_ICI"][idxs])), 4),
            "ber_ici_amp": round(float(np.mean(ber_vecs["M_ICI_AMP"][idxs])), 4),
            "ber_all": round(float(np.mean(ber_vecs["M_ALL"][idxs])), 4),
            "dber_amp": round(float(np.mean(dber_amp_vec[idxs])), 4),
            "dber_spec": round(float(np.mean(dber_spec_vec[idxs])), 4),
        }

    subgroups = {
        "BLE": subgroup_dber(lambda m: m["site"] == "BLE"),
        "SAV": subgroup_dber(lambda m: m["site"] == "SAV"),
        "ADEON3": subgroup_dber(lambda m: m["deployment"] == "ADEON3"),
        "ADEON4": subgroup_dber(lambda m: m["deployment"] == "ADEON4"),
    }

    # 5. Secondary Streaming Causal Mono Click-Train Attribution Summary (equal-date mean)
    stream_summary = {}
    stream_keys = ("n_pred_tracks", "purity", "completeness", "f1", "hungarian_acc", "ari", "switch_rate", "false_split_rate")
    for mode in STREAM_MODES:
        per_key = {}
        for k in stream_keys:
            d_vals = []
            for d in dates:
                ms = [r["stream"][mode][k] for r in by_date_recs[d] if r["stream"] is not None]
                if ms:
                    d_vals.append(float(np.mean(ms)))
            per_key[k] = summarize_date_vector(np.asarray(d_vals, dtype=np.float64), run_sign_flip=False)
        stream_summary[mode] = per_key

    # 6. Control 1: Synthetic Zero-Circularity Cross-Date Same-Deployment Superposition
    syn_control = _run_synthetic_cross_date_control(file_records, audio_by_filename, date_data, dates)

    # 7. Pre-registered Verdict Rules (100% verbatim from experiments/adeon-attribution-plan.md)
    elig_amars = {date_meta[d]["amar"] for d in dates}
    calib_elig_ok = all(calibrations[a]["passed"] for a in elig_amars if a in calibrations) and calib_all_ok
    null_cal_ok = (
        abs(perm_null_summary["models"]["M_ICI"]["null_ber_mean"] - 0.50) <= 0.02
        and abs(perm_null_summary["models"]["M_ICI_AMP"]["null_ber_mean"] - 0.50) <= 0.02
    )
    cov_ok = (
        n_dates >= 10 and n_ble >= 4 and n_sav >= 4
        and n_pairs_tot >= 5000 and n_same_tot >= 1000 and n_diff_tot >= 1000
        and calib_elig_ok and null_cal_ok
    )

    if not cov_ok:
        verdict = "INCONCLUSIVE (coverage or null-calibration gap)"
    else:
        dber_mean = float(np.mean(dber_amp_vec))
        p_date = dber_amp_sum["p_date_2sided"]
        ci_lo = dber_amp_sum["ci95"][0] if dber_amp_sum["ci95"] is not None else -1.0
        primary_sig = (dber_mean >= 0.050 and p_date <= 0.05 and ci_lo > 0.0)
        if not primary_sig:
            verdict = "FAIL"
        else:
            site_dep_ok = all(
                subgroups[k]["dber_amp"] is not None and subgroups[k]["dber_amp"] > 0.0
                for k in ("BLE", "SAV", "ADEON3", "ADEON4")
            )
            drop_0501 = sensitivities["drop_2019_05_01"]["mean"]
            stab_ok = (
                bool(dber_amp_sum["lodo_same_sign"])
                and dber_amp_sum["max_single_date_leverage"] <= 0.35
                and (drop_0501 is not None and drop_0501 > 0.0)
            )
            sens_ok = all(
                sensitivities[k]["dber_amp"] is not None and sensitivities[k]["dber_amp"] > 0.0
                for k in ("strict_sep_ge_25deg", "snr_ge_12db", "no_buzz_reg_ici_ge_0p20s")
            )
            syn_nat_dber = syn_control["natural_snr"]["dber_amp_mean"]
            syn_ok = (syn_nat_dber is not None and syn_nat_dber > 0.0)
            if site_dep_ok and stab_ok and sens_ok and syn_ok:
                verdict = "PASS"
            else:
                verdict = "INCONCLUSIVE (primary passed but stability/subgroup/sensitivity/synthetic check failed)"

    per_date_rows = []
    for i, d in enumerate(dates):
        m = date_meta[d]
        per_date_rows.append({
            **m,
            "ber_ici": round(float(ber_vecs["M_ICI"][i]), 4),
            "ber_amp": round(float(ber_vecs["M_AMP"][i]), 4),
            "ber_ici_amp": round(float(ber_vecs["M_ICI_AMP"][i]), 4),
            "ber_spec": round(float(ber_vecs["M_SPEC"][i]), 4),
            "ber_ipi_16k": round(float(ber_vecs["M_IPI_16K"][i]), 4),
            "ber_all": round(float(ber_vecs["M_ALL"][i]), 4),
            "dber_amp": round(float(dber_amp_vec[i]), 4),
            "dber_spec": round(float(dber_spec_vec[i]), 4),
            "auc_ici": round(float(lodo_metrics["M_ICI"][d]["auc"]), 4),
            "auc_ici_amp": round(float(lodo_metrics["M_ICI_AMP"][d]["auc"]), 4),
            "auc_all": round(float(lodo_metrics["M_ALL"][d]["auc"]), 4),
        })

    return {
        "n_eligible_dates": n_dates,
        "n_ble_dates": n_ble,
        "n_sav_dates": n_sav,
        "n_total_pairs": n_pairs_tot,
        "n_same_pairs": n_same_tot,
        "n_diff_pairs": n_diff_tot,
        "coverage_gate_passed": cov_ok,
        "calib_elig_ok": calib_elig_ok,
        "null_cal_ok": null_cal_ok,
        "models": model_summaries,
        "primary_dber_amp": dber_amp_sum,
        "secondary_dber_spec": dber_spec_sum,
        "perm_null": perm_null_summary,
        "subgroups": subgroups,
        "sensitivities": sensitivities,
        "streaming": stream_summary,
        "synthetic_cross_date": syn_control,
        "excluded_dates": excluded_dates,
        "exclusions": dict(excl_total),
        "per_date": per_date_rows,
        "verdict": verdict,
    }


def _run_synthetic_cross_date_control(
    file_records: list[dict],
    audio_by_filename: dict[str, tuple[np.ndarray, np.ndarray]],
    date_data: dict[str, dict],
    elig_dates: list[str],
) -> dict:
    """Pair distinct UTC dates strictly within the same deployment (amar) without reuse."""
    # Pick best donor track per date
    donor_by_date: dict[str, tuple[dict, list[np.ndarray]]] = {}
    for fr in file_records:
        don = fr["donor"]
        if don is None:
            continue
        d = don["date"]
        if d not in donor_by_date or len(don["iso_ts"]) > len(donor_by_date[d][0]["iso_ts"]):
            donor_by_date[d] = (don, fr["quiet_blocks"])

    by_amar: dict[str, list[str]] = defaultdict(list)
    for d, (don, _) in sorted(donor_by_date.items()):
        by_amar[don["amar"]].append(d)

    # Disjoint consecutive pairs within each deployment
    pair_specs: list[tuple[str, str]] = []
    for amar in sorted(by_amar.keys()):
        ds = sorted(by_amar[amar])
        for i in range(0, len(ds) - 1, 2):
            pair_specs.append((ds[i], ds[i + 1]))

    results_out = {}
    for mode_key, eq_flag in (("natural_snr", False), ("equalized_snr", True)):
        pair_rows = []
        for d_a, d_b in pair_specs:
            don_a, qb_a = donor_by_date[d_a]
            don_b, _ = donor_by_date[d_b]
            xa_raw, xa_env = audio_by_filename[don_a["filename"]]
            xb_raw, xb_env = audio_by_filename[don_b["filename"]]
            mix = build_synthetic_cross_date_mix(
                don_a, xa_raw, xa_env,
                don_b, xb_raw, xb_env,
                qb_a, equalize_snr=eq_flag,
            )
            if not mix["ok"]:
                continue
            # Strictly out-of-sample LODO weights trained ONLY on real dates != d_a and != d_b
            tr_dates = [d for d in elig_dates if d not in (d_a, d_b)]
            if not tr_dates:
                continue
            y_tr = np.concatenate([date_data[d]["y"] for d in tr_dates])
            sw_tr = build_equal_date_weights([date_data[d]["y"] for d in tr_dates])
            mp_syn = mix["pairs"]
            m_bers = {}
            m_aucs = {}
            for mname in MODEL_ORDER:
                X_tr = np.vstack([assemble_model_X(date_data[d], mname) for d in tr_dates])
                w, b, mu, sd = fit_logistic_l2(X_tr, y_tr, sw_tr, reg=L2_REG)
                p_syn = predict_logistic(assemble_model_X(mp_syn, mname), w, b, mu, sd)
                pm = pair_metrics(mp_syn["y"], p_syn)
                m_bers[mname] = round(pm["ber"], 4)
                m_aucs[mname] = round(pm["auc"], 4)
            pair_rows.append({
                "pair": f"{d_a}+{d_b}",
                "amar": mix["amar"],
                "site": mix["site"],
                "n_clicks": mix["n_clicks"],
                "n_pairs": int(len(mp_syn["y"])),
                "med_pk_gap_db": mix["med_pk_gap_db"],
                "ber": m_bers,
                "auc": m_aucs,
                "dber_amp": round(m_bers["M_ICI"] - m_bers["M_ICI_AMP"], 4),
                "dber_spec": round(m_bers["M_ICI_AMP"] - m_bers["M_ALL"], 4),
                "stream_ari": {sm: round(mix["stream"][sm]["ari"], 4) for sm in STREAM_MODES},
                "stream_hung": {sm: round(mix["stream"][sm]["hungarian_acc"], 4) for sm in STREAM_MODES},
            })

        if pair_rows:
            mean_ber = {m: round(float(np.mean([r["ber"][m] for r in pair_rows])), 4) for m in MODEL_ORDER}
            mean_auc = {m: round(float(np.mean([r["auc"][m] for r in pair_rows])), 4) for m in MODEL_ORDER}
            dber_amp_m = round(float(np.mean([r["dber_amp"] for r in pair_rows])), 4)
            dber_spec_m = round(float(np.mean([r["dber_spec"] for r in pair_rows])), 4)
            mean_ari = {sm: round(float(np.mean([r["stream_ari"][sm] for r in pair_rows])), 4) for sm in STREAM_MODES}
        else:
            mean_ber, mean_auc, dber_amp_m, dber_spec_m, mean_ari = None, None, None, None, None
        results_out[mode_key] = {
            "n_mixtures": len(pair_rows),
            "mean_ber": mean_ber,
            "mean_auc": mean_auc,
            "dber_amp_mean": dber_amp_m,
            "dber_spec_mean": dber_spec_m,
            "stream_ari_mean": mean_ari,
            "mixtures": pair_rows,
        }
    return results_out


# ---------------------------------------------------------------------------
# End-to-End File Set Runner (shared by --dev and --eval)
# ---------------------------------------------------------------------------
def process_cohort(
    specs: tuple[al.FileSpec, ...],
    audio_dir: Path,
    sha_map: dict[str, str] | None,
) -> dict:
    t0 = time.time()
    raw_items = []
    audio_by_fn: dict[str, tuple[np.ndarray, np.ndarray]] = {}
    clicks_by_dep: dict[str, list[dict]] = defaultdict(list)
    c_by_dep: dict[str, float] = {}

    for sp in specs:
        fpath = audio_dir / sp.filename
        exp_sha = al.resolve_expected_sha(sp, sha_map)
        x_raw = al.load_flac_4ch(fpath, expected_sha=exp_sha)
        p_floor = al.quiet_floor_psd(x_raw[:, 0])
        x_bp, env = al.preprocess_bandpass_env(x_raw)
        coh, n_trig = al.detect_coherent_clicks(x_bp, env)
        clicks_by_dep[sp.amar].extend(coh)
        c_by_dep[sp.amar] = sp.c_mps
        x_raw0 = x_raw[:, 0].copy()
        env0 = env[:, 0].copy()
        audio_by_fn[sp.filename] = (x_raw0, env0)
        raw_items.append({
            "spec": sp,
            "x_raw0": x_raw0,
            "x_bp0": x_bp[:, 0].copy(),
            "env0": env0,
            "p_floor": p_floor,
            "coh": coh,
            "n_trig": n_trig,
        })
        print(f"  [detect] {sp.site} {sp.date_utc} {sp.filename}: trig={n_trig:6d} coh={len(coh):5d}", flush=True)

    calibrations: dict[str, dict] = {}
    calib_all_ok = True
    for amar, cl in sorted(clicks_by_dep.items()):
        cal = al.calibrate_deployment_geometry(cl, c_by_dep[amar], strict=False)
        calibrations[amar] = cal
        if not cal["passed"]:
            calib_all_ok = False
        print(
            f"  [calib]  {amar}: n={cal['n_calib_clicks']} corner={cal['best_corner_idx']} "
            f"L_eff={cal['L_eff_m']*100:.2f}cm CV={cal['rob_cv_pct']:.2f}% leg_CV={cal['arm_leg_cv_pct']:.2f}% "
            f"pass={cal['passed']}",
            flush=True,
        )

    file_records = []
    file_diag = []
    for item in raw_items:
        sp = item["spec"]
        L_m = calibrations[sp.amar]["L_eff_m"]
        rec = build_file_attribution_record(
            sp, item["x_raw0"], item["x_bp0"], item["env0"], item["p_floor"], item["coh"], L_m
        )
        file_records.append(rec)
        n_p = int(len(rec["pairs"]["y"])) if rec["pairs"] is not None else 0
        file_diag.append({
            "date": sp.date_utc,
            "site": sp.site,
            "deployment": sp.deployment,
            "filename": sp.filename,
            "n_phys": rec["n_phys"],
            "n_sw_tracks": rec["n_sw_tracks"],
            "species": rec["species"],
            "n_sw_clicks": rec["n_sw_clicks"],
            "n_overlap_clicks": rec["n_overlap_clicks"],
            "n_raw_mono_triggers": rec["n_raw_mono_triggers"],
            "n_pairs": n_p,
        })

    bench = run_cohort_benchmark(file_records, audio_by_fn, calibrations, calib_all_ok, k_perm=K_PERM_NULL)
    return {
        "elapsed_s": round(time.time() - t0, 2),
        "calibrations": calibrations,
        "file_diagnostics": file_diag,
        "benchmark": bench,
    }


# ---------------------------------------------------------------------------
# --selftest: Comprehensive Zero-File Synthetic, Invariance & Leakage Suite
# ---------------------------------------------------------------------------
def _make_distinct_sw_templates() -> tuple[np.ndarray, np.ndarray]:
    """Two broadband sperm whale click templates with distinct spectral tilt & IPI."""
    n = 512
    t = (np.arange(n) - n // 2) / FS
    # Whale A: brighter spectrum (stronger 3.5-5.5 kHz), 3.0 ms IPI
    env1 = np.exp(-0.5 * (t / 0.00070) ** 2)
    env2 = np.exp(-0.5 * ((t - 0.0030) / 0.00055) ** 2)
    w_a = (
        env1 * (0.45 * np.cos(2 * math.pi * 1500 * t + 0.3)
                + 0.70 * np.cos(2 * math.pi * 2800 * t + 1.2)
                + 0.95 * np.cos(2 * math.pi * 4300 * t + 2.1)
                + 0.65 * np.cos(2 * math.pi * 5600 * t + 0.7))
        + 0.45 * env2 * (0.80 * np.cos(2 * math.pi * 3800 * (t - 0.0030) + 1.0))
    )
    w_a /= np.max(np.abs(w_a))

    # Whale B: lower-centroid spectrum (stronger 1.2-2.6 kHz), 4.8 ms IPI
    env1b = np.exp(-0.5 * (t / 0.00080) ** 2)
    env2b = np.exp(-0.5 * ((t - 0.0048) / 0.00060) ** 2)
    w_b = (
        env1b * (0.95 * np.cos(2 * math.pi * 1250 * t + 0.6)
                 + 0.95 * np.cos(2 * math.pi * 2150 * t + 1.9)
                 + 0.35 * np.cos(2 * math.pi * 3400 * t + 2.8)
                 + 0.15 * np.cos(2 * math.pi * 4900 * t + 0.4))
        + 0.45 * env2b * (0.80 * np.cos(2 * math.pi * 1950 * (t - 0.0048) + 0.8))
    )
    w_b /= np.max(np.abs(w_b))
    return w_a, w_b


def run_selftest() -> int:
    print("=== RUNNING ADEON STAGE 1 HEAR CLICK-ATTRIBUTION --selftest ===", flush=True)
    rng = np.random.default_rng(202612)
    c_mps = 1494.2
    L_true = 0.490
    P, _, _ = al.build_orthogonal_geometry(L_true)
    tpl_a, tpl_b = _make_distinct_sw_templates()

    def synth_4ch_scene(seed: int, amp_a: float, amp_b: float, az_a: float, az_b: float, rate_a: float = 0.56, rate_b: float = 0.64) -> np.ndarray:
        r_loc = np.random.default_rng(seed)
        dur_s = 120.0
        n_s = int(dur_s * FS)
        white = r_loc.standard_normal((n_s, 4))
        F = np.fft.rfft(white, axis=0)
        freqs = np.fft.rfftfreq(n_s, d=1.0 / FS)
        wenz = 1.0 / np.maximum(freqs / 500.0, 0.25) ** 0.85
        wenz[0] = 0.0
        buf = np.fft.irfft(F * wenz[:, None], n=n_s, axis=0)
        buf = (buf / (np.std(buf) + 1e-12) * 0.012).astype(np.float64)

        ua = al._unit_from_az_el(az_a, 14.0)
        ub = al._unit_from_az_el(az_b, 22.0)
        t = 3.0
        while t < 115.0:
            al._inject_plane_wave(buf, t, ua, tpl_a, P, c_mps, amp=amp_a * float(r_loc.uniform(0.85, 1.15)))
            t += float(r_loc.uniform(rate_a * 0.80, rate_a * 1.25))
        t = 3.25
        while t < 115.0:
            al._inject_plane_wave(buf, t, ub, tpl_b, P, c_mps, amp=amp_b * float(r_loc.uniform(0.85, 1.15)))
            t += float(r_loc.uniform(rate_b * 0.80, rate_b * 1.25))
        for az_c, el_c, t0_c in (
            (210.0, 35.0, 5.0), (295.0, 28.0, 28.0), (75.0, 44.0, 52.0),
            (160.0, 48.0, 76.0), (350.0, 38.0, 98.0),
        ):
            uc = al._unit_from_az_el(az_c, el_c)
            for k in range(12):
                al._inject_plane_wave(buf, t0_c + k * 0.81, uc, tpl_a, P, c_mps, amp=0.60)
        return buf.astype(np.float32)

    # 1. Generate 3 synthetic dates (Date 0 donor: loud Whale B 0.80 tpl_b; Date 1 donor: quieter Whale A 0.32 tpl_a)
    syn_records = []
    syn_audio: dict[str, tuple[np.ndarray, np.ndarray]] = {}
    cals_syn = {}
    syn_x_list = []
    scene_params = (
        ("2099-01-01", "BLE", "ADEON3", "syn1", 0.32, 0.80, 0.85, 0.48),
        ("2099-01-02", "SAV", "ADEON3", "syn1", 0.32, 0.80, 0.48, 0.85),
        ("2099-01-03", "BLE", "ADEON4", "syn1", 0.32, 0.80, 0.56, 0.64),
    )
    for di, (d_str, site, dep, amar, aa, ab, ra, rb) in enumerate(scene_params):
        x_raw = synth_4ch_scene(100 + di, amp_a=aa, amp_b=ab, az_a=40.0 + 15 * di, az_b=135.0 + 15 * di, rate_a=ra, rate_b=rb)
        syn_x_list.append(x_raw)
        sp = al.FileSpec(d_str, dep, site, amar, 868.0, c_mps, f"SYN_{d_str}.flac")
        p_floor = al.quiet_floor_psd(x_raw[:, 0])
        x_bp, env = al.preprocess_bandpass_env(x_raw)
        coh, _ = al.detect_coherent_clicks(x_bp, env)
        cal = al.calibrate_deployment_geometry(coh, c_mps, strict=True)
        cals_syn[amar] = cal
        rec = build_file_attribution_record(sp, x_raw[:, 0], x_bp[:, 0], env[:, 0], p_floor, coh, cal["L_eff_m"])
        syn_records.append(rec)
        syn_audio[sp.filename] = (x_raw[:, 0].copy(), env[:, 0].copy())

    bench_syn = run_cohort_benchmark(syn_records, syn_audio, cals_syn, True, k_perm=199)
    b_ici = bench_syn["models"]["M_ICI"]["ber"]["mean"]
    b_ia = bench_syn["models"]["M_ICI_AMP"]["ber"]["mean"]
    b_sp = bench_syn["models"]["M_SPEC"]["ber"]["mean"]
    b_all = bench_syn["models"]["M_ALL"]["ber"]["mean"]
    dber_syn = bench_syn["primary_dber_amp"]["mean"]
    null_ici = bench_syn["perm_null"]["models"]["M_ICI"]["null_ber_mean"]
    null_ia = bench_syn["perm_null"]["models"]["M_ICI_AMP"]["null_ber_mean"]
    print(
        f"  1. Synthetic 2-whale : BER ICI={b_ici:.4f} ICI+AMP={b_ia:.4f} SPEC={b_sp:.4f} ALL={b_all:.4f} "
        f"| dBER={dber_syn:+.4f} | null BER={null_ici:.4f}/{null_ia:.4f}"
    )
    assert b_ia < b_ici - 0.10 and b_all < 0.15 and abs(null_ici - 0.50) <= 0.02 and abs(null_ia - 0.50) <= 0.02

    # 2. #1127 Orthogonal Invariance:
    # (2a) End-to-end raw 4-ch waveform Ch2 <-> Ch4 swap (horizontal reflection in O(2))
    x0 = syn_x_list[0]
    x0_swap = x0[:, [0, 3, 2, 1]].copy()  # swap Ch2 (idx 1) and Ch4 (idx 3) on raw audio!
    xb_a, ev_a = al.preprocess_bandpass_env(x0)
    xb_b, ev_b = al.preprocess_bandpass_env(x0_swap)
    coh_a, _ = al.detect_coherent_clicks(xb_a, ev_a)
    coh_b, _ = al.detect_coherent_clicks(xb_b, ev_b)
    cal_a = al.calibrate_deployment_geometry(coh_a, c_mps, strict=True)
    cal_b = al.calibrate_deployment_geometry(coh_b, c_mps, strict=True)
    phys_a = al.invert_3d_phys_clicks(coh_a, c_mps, cal_a["L_eff_m"])
    phys_b = al.invert_3d_phys_clicks(coh_b, c_mps, cal_b["L_eff_m"])
    assert len(phys_a) == len(phys_b)
    max_ang_swap = max(
        abs(al.ang_dist_deg(phys_a[i]["u"], phys_a[j]["u"]) - al.ang_dist_deg(phys_b[i]["u"], phys_b[j]["u"]))
        for i in range(0, min(len(phys_a), 80), 2)
        for j in range(i + 1, min(len(phys_a), 80), 3)
    )
    cl_a = al.cluster_whales_no_chaining(phys_a, al.track_whales_3d(phys_a))
    cl_b = al.cluster_whales_no_chaining(phys_b, al.track_whales_3d(phys_b))
    swap_clusters_identical = ([w["primary_idxs"] for w in cl_a] == [w["primary_idxs"] for w in cl_b])
    rec_a = build_file_attribution_record(syn_records[0]["spec"], x0[:, 0], xb_a[:, 0], ev_a[:, 0], al.quiet_floor_psd(x0[:, 0]), coh_a, cal_a["L_eff_m"])
    rec_b = build_file_attribution_record(syn_records[0]["spec"], x0_swap[:, 0], xb_b[:, 0], ev_b[:, 0], al.quiet_floor_psd(x0_swap[:, 0]), coh_b, cal_b["L_eff_m"])
    swap_labels_identical = bool(np.array_equal(rec_a["pairs"]["y"], rec_b["pairs"]["y"]))

    # (2b) Full O(3) improper rotation (det = -1) + exact signed axis permutation (x<->y, z->-z) on u
    Q_o3, _ = np.linalg.qr(rng.standard_normal((3, 3)))
    Q_o3[:, 0] *= -1.0
    phys_o3 = [{**c, "u": Q_o3 @ c["u"]} for c in phys_a]
    Q_perm = np.array([[0.0, 1.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, -1.0]], dtype=np.float64)
    phys_perm = [{**c, "u": Q_perm @ c["u"]} for c in phys_a]
    max_ang_o3 = max(
        abs(al.ang_dist_deg(phys_a[i]["u"], phys_a[j]["u"]) - al.ang_dist_deg(phys_o3[i]["u"], phys_o3[j]["u"]))
        for i in range(0, min(len(phys_a), 80), 2)
        for j in range(i + 1, min(len(phys_a), 80), 3)
    )
    max_ang_perm = max(
        abs(al.ang_dist_deg(phys_a[i]["u"], phys_a[j]["u"]) - al.ang_dist_deg(phys_perm[i]["u"], phys_perm[j]["u"]))
        for i in range(0, min(len(phys_a), 80), 2)
        for j in range(i + 1, min(len(phys_a), 80), 3)
    )
    o3_tracks_identical = (al.track_whales_3d(phys_a) == al.track_whales_3d(phys_o3) == al.track_whales_3d(phys_perm))
    print(
        f"  2. #1127 O(3)/O(2)   : raw Ch2<->Ch4 swap max_ang_diff={max_ang_swap:.2e}deg "
        f"clusters_eq={swap_clusters_identical} labels_eq={swap_labels_identical} | "
        f"signed-perm={max_ang_perm:.1e}deg full O(3)={max_ang_o3:.2e}deg tracks_eq={o3_tracks_identical}"
    )
    assert max_ang_swap < 1e-10 and swap_clusters_identical and swap_labels_identical
    assert max_ang_perm == 0.0 and max_ang_o3 < 1e-10 and o3_tracks_identical

    # 3. Feature Hygiene: Gain invariance (10x float64 scaling) & Strict Causality of M_ICI (future clicks)
    t_test1, t_test2 = 10.5, 11.2
    x0_64 = x0[:, 0].astype(np.float64)
    xb_64 = xb_a[:, 0].astype(np.float64)
    ev_64 = ev_a[:, 0].astype(np.float64)
    f1_a = extract_click_mono_features(t_test1, x0_64, xb_64, ev_64)
    f2_a = extract_click_mono_features(t_test2, x0_64, xb_64, ev_64)
    f1_g = extract_click_mono_features(t_test1, x0_64 * 10.0, xb_64 * 10.0, ev_64 * 10.0)
    f2_g = extract_click_mono_features(t_test2, x0_64 * 10.0, xb_64 * 10.0, ev_64 * 10.0)
    pa_1, ps_1, pi_1 = compute_non_ici_pair_features(f1_a, f2_a)
    pa_g, ps_g, pi_g = compute_non_ici_pair_features(f1_g, f2_g)
    amp_gain_diff = float(np.max(np.abs(pa_1 - pa_g)))
    spec_ipi_gain_diff = max(float(np.max(np.abs(ps_1 - ps_g))), float(np.max(np.abs(pi_1 - pi_g))))
    ts_base = np.array([1.0, 1.6, 2.2, 2.8, 3.4, 4.0], dtype=np.float64)
    ts_future = np.array([1.0, 1.6, 2.2, 2.8, 3.4, 4.0, 4.15, 4.30, 5.0, 6.0], dtype=np.float64)
    tr_b, er_b = run_causal_mono_tracker(ts_base, None, "ICI")
    tr_f, er_f = run_causal_mono_tracker(ts_future, None, "ICI")
    ici_b = compute_ici_pair_features(2.8, 3.4, ts_base, tr_b[3], tr_b[4], er_b[4])
    ici_f = compute_ici_pair_features(2.8, 3.4, ts_future, tr_f[3], tr_f[4], er_f[4])
    causality_diff = float(np.max(np.abs(ici_b - ici_f)))
    print(
        f"  3. Feature hygiene   : 10x gain spec/ipi_diff={spec_ipi_gain_diff:.2e} amp_diff={amp_gain_diff:.2e} | "
        f"M_ICI future-click diff={causality_diff:.2e}"
    )
    assert spec_ipi_gain_diff < 1e-12 and amp_gain_diff < 1e-8 and causality_diff == 0.0

    # 4. Strict LODO Fold Isolation Check (actually mutating held-out fold inside lodo_fit_predict_fold)
    syn_dd = {r["spec"].date_utc: r["pairs"] for r in syn_records}
    syn_dates = sorted(syn_dd.keys())
    d_hold = syn_dates[2]
    _, (w_orig, b_orig, mu_orig, sd_orig) = lodo_fit_predict_fold(syn_dd, syn_dates, d_hold, "M_ALL")
    syn_dd_corrupt = dict(syn_dd)
    syn_dd_corrupt[d_hold] = {
        k: (1 - v if k == "y" else (v * 999.0 + 123.0 if v.dtype == np.float64 else v))
        for k, v in syn_dd[d_hold].items()
    }
    _, (w_cor, b_cor, mu_cor, sd_cor) = lodo_fit_predict_fold(syn_dd_corrupt, syn_dates, d_hold, "M_ALL")
    # Also confirm fold 0 DOES change when date 2 is in fold 0's training set (proves mutation is active!)
    _, (w_f0_orig, _, _, _) = lodo_fit_predict_fold(syn_dd, syn_dates, syn_dates[0], "M_ALL")
    _, (w_f0_cor, _, _, _) = lodo_fit_predict_fold(syn_dd_corrupt, syn_dates, syn_dates[0], "M_ALL")
    assert np.array_equal(w_orig, w_cor) and b_orig == b_cor and np.array_equal(mu_orig, mu_cor) and np.array_equal(sd_orig, sd_cor)
    assert not np.array_equal(w_f0_orig, w_f0_cor)
    print("  4. LODO isolation    : mutating held-out fold changes its train (w,b,mu,sd) by 0.0 while changing other folds (pass=True)")

    # 5. Synthetic Zero-Circularity Cross-Date Mixer Check (natural_snr vs equalized_snr)
    syn_nat = bench_syn["synthetic_cross_date"]["natural_snr"]
    syn_eq = bench_syn["synthetic_cross_date"]["equalized_snr"]
    print(
        f"  5. Cross-date mixer  : natural_snr n={syn_nat['n_mixtures']} gap={syn_nat['mixtures'][0]['med_pk_gap_db']}dB "
        f"dBER_amp={syn_nat['dber_amp_mean']:+.4f} | "
        f"equalized_snr n={syn_eq['n_mixtures']} gap={syn_eq['mixtures'][0]['med_pk_gap_db']}dB "
        f"BER_spec={syn_eq['mean_ber']['M_SPEC']:.4f}"
    )
    assert syn_nat["n_mixtures"] >= 1 and syn_eq["n_mixtures"] >= 1
    assert syn_nat["dber_amp_mean"] > 0.15 and syn_nat["mixtures"][0]["med_pk_gap_db"] >= 1.5
    assert syn_eq["mixtures"][0]["med_pk_gap_db"] <= 0.5 and syn_eq["mean_ber"]["M_SPEC"] < 0.10

    # 6. SHA-256 Tamper, Missing-Entry, and --eval without --sha256 Loud Failure Guards
    try:
        main(["--eval", "."])
        raise AssertionError("Expected ValueError for --eval without --sha256")
    except ValueError:
        pass
    try:
        al.resolve_expected_sha(al.HOLDOUT_MANIFEST[0], {})
        raise AssertionError("Expected ValueError for missing SHA-256 entry")
    except ValueError:
        pass
    with tempfile.TemporaryDirectory() as tmpd:
        bad_f = Path(tmpd) / "bad.flac"
        bad_f.write_bytes(b"tampered-audio-bytes")
        try:
            al.load_flac_4ch(bad_f, expected_sha="0" * 64)
            raise AssertionError("Expected ValueError for tampered SHA-256")
        except ValueError:
            pass
    print("  6. SHA-256 guards    : --eval without --sha256, missing entry, and tamper all raise ValueError (pass=True)")

    # 7. Edge-Case Printing & allow_nan=False Serialization Safety (N=0 and N=1 dates)
    for n_sub in (0, 1):
        edge = run_cohort_benchmark(syn_records[:n_sub], syn_audio, cals_syn, True, k_perm=19)
        s_json = json.dumps(edge, allow_nan=False)
        assert "INCONCLUSIVE" in edge["verdict"] and len(s_json) > 10
        print_summary({"elapsed_s": 0.1, "benchmark": edge}, show_details=True)
    # Full synthetic JSON allow_nan=False check
    _ = json.dumps(bench_syn, allow_nan=False)
    print("  7. Edge/JSON safety  : N=0, N=1, and full cohort pass allow_nan=False & safe printing (pass=True)")
    print("=== SELFTEST PASSED ALL 7 STAGE-1 HEAR, #1127, CAUSALITY, LODO & SAFETY LOCKS ===", flush=True)
    return 0


# ---------------------------------------------------------------------------
# --power-check: Dev-Calibrated Precision, Exact Sign-Flip & Student-t Audit
# ---------------------------------------------------------------------------
def run_power_check(n_sims: int = 2000) -> int:
    """
    Honest dev-calibrated power & precision audit at N in {12, 16, 18} independent
    multi-whale evaluation dates using between-date SD(Delta BER) calibrated from
    the 3 spent dev dates (SD = 0.0771, df = 2). Explicitly reports 95% t-CI
    half-width and 80%-power MDE without overclaiming exclusion of smaller effects.
    """
    dev_sd = 0.0771
    print(f"=== RUNNING DEV-CALIBRATED --power-check (dev SD={dev_sd:.4f}, M={n_sims} sims) ===", flush=True)
    print("  Analytical Student-t precision (two-sided alpha=0.05):")
    for n_d in (12, 16, 18):
        se = dev_sd / math.sqrt(n_d)
        t_crit = float(student_t.ppf(0.975, df=n_d - 1))
        mde_80 = (t_crit + 0.8416) * se
        print(f"    N={n_d:2d} dates: SE={se:.4f} | 95% t-CI half-width=+-{t_crit*se:.4f} | 80%-power MDE={mde_80:.4f}")

    rng = np.random.default_rng(2026)
    n_expected = 16
    print(f"\n  Monte Carlo power & Type-I audit at expected N={n_expected} dates (gate: dBER>=0.050, p_date<=0.05, CI_lo>0):")
    rates = {}
    for label, true_eff in (
        ("H0 (null dBER=0.00)", 0.00),
        ("H1_small (dBER=+0.05)", 0.05),
        ("H1_mde (dBER=+0.07)", 0.07),
        ("H1_mod (dBER=+0.10)", 0.10),
        ("H1_dev (dBER=+0.15)", 0.15),
    ):
        n_hit = 0
        for _ in range(n_sims):
            xs = rng.normal(true_eff, dev_sd, size=n_expected)
            m = float(np.mean(xs))
            sd = float(np.std(xs, ddof=1))
            se = sd / math.sqrt(n_expected)
            t_crit = float(student_t.ppf(0.975, df=n_expected - 1))
            ci_lo = m - t_crit * se
            # Fast randomized sign-flip approximation inside Monte Carlo loop
            signs = rng.choice((-1.0, 1.0), size=(499, n_expected))
            p_sf = (1 + int(np.sum(np.abs(signs @ xs) / n_expected >= abs(m) - 1e-12))) / 500.0
            if m >= 0.050 and p_sf <= 0.05 and ci_lo > 0.0:
                n_hit += 1
        rate = n_hit / n_sims
        rates[label] = rate
        print(f"    {label:24s} -> pass_rate={rate*100:5.1f}%")

    assert rates["H0 (null dBER=0.00)"] < 0.05
    assert rates["H1_mod (dBER=+0.10)"] >= 0.80
    assert rates["H1_dev (dBER=+0.15)"] >= 0.95
    print("=== POWER-CHECK PASSED (H0 FP < 5%; >=80% power at dBER>=+0.10; honest MDE ~0.057 at N=16) ===", flush=True)
    return 0


# ---------------------------------------------------------------------------
# Summary Printing & CLI Entrypoint
# ---------------------------------------------------------------------------
def _fmt_ci(s: dict | None) -> str:
    if not s or s.get("mean") is None:
        return "n/a"
    ci = s.get("ci95")
    if ci is None:
        return f"{s['mean']:.4f} (n={s['n_dates']})"
    return f"{s['mean']:.4f} [{ci[0]:.4f}, {ci[1]:.4f}]"


def print_summary(out: dict, show_details: bool = False) -> None:
    b = out["benchmark"]
    print("\n================ ADEON STAGE 1 HEAR ATTRIBUTION SUMMARY ================")
    print(
        f"  Elapsed       : {out['elapsed_s']:.1f} s | Eligible dates: {b['n_eligible_dates']} "
        f"(BLE={b['n_ble_dates']}, SAV={b['n_sav_dates']}) | Pairs: {b['n_total_pairs']} "
        f"(same={b['n_same_pairs']}, diff={b['n_diff_pairs']}) | cov_gate={b['coverage_gate_passed']}"
    )
    if b["n_eligible_dates"] >= 2:
        print("  LODO Click-Pair Models (equal-date mean [95% Student-t CI]):")
        for m in MODEL_ORDER:
            ms = b["models"][m]
            print(
                f"    {m:10s} | BER={_fmt_ci(ms['ber']):25s} | AUC={_fmt_ci(ms['auc']):25s} | "
                f"Brier={ms['brier_bal']['mean']:.4f} | LogLoss={ms['logloss_bal']['mean']:.4f}"
            )
        da = b["primary_dber_amp"]
        ds = b["secondary_dber_spec"]
        print(
            f"  Primary dBER  : M_ICI - M_ICI_AMP = {da['mean']:+.4f} (95% CI {da['ci95']}, "
            f"p_date={da['p_date_2sided']:.5f} [{da['p_date_method']}], "
            f"LODO={da['lodo_min_max']}, max_lev={da['max_single_date_leverage']:.3f})"
        )
        print(
            f"  Secondary Spec: M_ICI_AMP - M_ALL = {ds['mean']:+.4f} (95% CI {ds['ci95']}, "
            f"p_date={ds['p_date_2sided']:.5f} [{ds['p_date_method']}])"
        )
        pn = b["perm_null"]
        print(
            f"  Label Null    : K={pn['k_perm']} | null BER ICI={pn['models']['M_ICI']['null_ber_mean']:.4f}, "
            f"ICI+AMP={pn['models']['M_ICI_AMP']['null_ber_mean']:.4f}, ALL={pn['models']['M_ALL']['null_ber_mean']:.4f} | "
            f"p_perm(dBER_amp)={pn['p_perm_dber_amp_2sided']:.4f}"
        )
        print(f"  Subgroups     : {b['subgroups']}")
        print("  Sensitivities :")
        for k, v in b["sensitivities"].items():
            print(f"    {k:28s}: {v}")
        print("  Streaming Causal Mono Trackers (equal-date mean):")
        for sm in STREAM_MODES:
            st = b["streaming"][sm]
            print(
                f"    {sm:13s} | tr={st['n_pred_tracks']['mean']:5.1f} pur={st['purity']['mean']:.4f} "
                f"comp={st['completeness']['mean']:.4f} F1={st['f1']['mean']:.4f} "
                f"hung={st['hungarian_acc']['mean']:.4f} ARI={st['ari']['mean']:.4f} | "
                f"sw={st['switch_rate']['mean']:.4f} split={st['false_split_rate']['mean']:.4f}"
            )
        print("  Synthetic Zero-Circularity Cross-Date Control:")
        for mk in ("natural_snr", "equalized_snr"):
            sc = b["synthetic_cross_date"][mk]
            print(
                f"    {mk:14s}: n={sc['n_mixtures']} dBER_amp={sc['dber_amp_mean']} "
                f"dBER_spec={sc['dber_spec_mean']} BER={sc['mean_ber']} ARI={sc['stream_ari_mean']}"
            )
        if show_details:
            print("  Per-Date Breakdown:")
            for r in b["per_date"]:
                print(
                    f"    {r['date']} {r['site']} {r['deployment']:6s} pairs={r['n_pairs']:5d} "
                    f"(s={r['n_same']:5d},d={r['n_diff']:5d}) | ICI={r['ber_ici']:.4f} AMP={r['ber_amp']:.4f} "
                    f"I+A={r['ber_ici_amp']:.4f} SP={r['ber_spec']:.4f} IPI={r['ber_ipi_16k']:.4f} "
                    f"ALL={r['ber_all']:.4f} | dAMP={r['dber_amp']:+.4f}"
                )
    if b["excluded_dates"]:
        print(f"  Excluded Dates: {len(b['excluded_dates'])} ({[r['date'] + ':' + r['reason'] for r in b['excluded_dates']]})")
    print(f"  Exclusions    : {b['exclusions']}")
    print(f"  VERDICT       : {b['verdict']}")
    print("========================================================================", flush=True)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="ADEON Stage 1 HEAR single-hydrophone click-attribution benchmark.")
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--selftest", action="store_true", help="Run synthetic, #1127 invariance & leakage self-test")
    mode.add_argument("--power-check", action="store_true", help="Run dev-calibrated power & precision audit")
    mode.add_argument("--dev", type=Path, metavar="DIR", help="Run on the 3 spent #1060 dev dates (7 FLACs) in DIR")
    mode.add_argument("--eval", type=Path, metavar="DIR", help="Run on the 26 pinned #1060 evaluation dates in DIR")
    ap.add_argument("--sha256", type=Path, default=None, help="SHA-256 checksum manifest (required for --eval)")
    ap.add_argument("--details", action="store_true", help="Print per-date breakdown")
    ap.add_argument("--json-out", type=Path, default=None, help="Optional path to write JSON output (allow_nan=False)")
    args = ap.parse_args(argv)

    if args.selftest:
        return run_selftest()
    if args.power_check:
        return run_power_check()

    if args.eval is not None and args.sha256 is None:
        raise ValueError("--eval requires --sha256 checksum manifest")

    sha_map = al.load_sha256_map(args.sha256) if args.sha256 is not None else None
    specs = al.DEV_MANIFEST if args.dev is not None else al.HOLDOUT_MANIFEST
    audio_dir = args.dev if args.dev is not None else args.eval
    out = process_cohort(specs, audio_dir, sha_map=sha_map)
    print_summary(out, show_details=args.details)
    if args.json_out is not None:
        args.json_out.write_text(json.dumps(out, indent=2, allow_nan=False), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
