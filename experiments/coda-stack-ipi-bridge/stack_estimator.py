#!/usr/bin/env python3
"""Coda-stacked log-compressed envelope AC + tight-window coherent cepstrum IPI estimator (v2).

Fixes four failure modes diagnosed in v1 (experiments/single-click-ipi-bridge):
  1. Stacks all collision-free clicks of one coda (N >= 3) via zero-mean log-compressed envelope AC
     (log1p(clip(env - noise, 0) / noise)) combined with tight-window [-6, +12] ms coherent complex
     cepstrum (unit-RMS per click, no radial cap), lifting dual-path power while keeping 0% noise FP.
  2. Extends both envelope AC and wide-window [-2, +22] ms seabed-probe cepstrum to 20.5 ms so
     PHR_B h_bot = 14.5 m bounces (up to 19.3 ms, including 5.4-6.5 -> 10.8-13.5 ms) are caught.
  3. Enforces biological sub-multiple guard floor (>= 1.80 ms) jointly on zero-baseline rbar and
     coherent q_curve, eliminating v1's DC-bias IPI/2 & IPI/3 hijacks.
  4. Adds leave-one-click-out jackknife stability (max_loo_diff <= 0.12 ms) and widened [-14, +24] ms
     self-echo + catalog collision guard covering both noise and analysis windows.
"""
from __future__ import annotations

import bisect
import math
import pathlib
import struct
from datetime import datetime, timezone

import numpy as np
import soundfile as sf
from scipy.ndimage import gaussian_filter1d, median_filter
from scipy.signal import butter, hilbert, sosfiltfilt

# ---- Frozen constants (plan.md Section 3) ----
BAND_PRIMARY = (1500.0, 15000.0)
BAND_ALT = (2000.0, 20000.0)
PAD_S = 0.036
SEARCH_DIRECT_S = 0.002
SEARCH_ECHO_S = 0.006
ENV_PRE_S = 0.006
ENV_POST_S = 0.022
CEP_TIGHT_PRE_S = 0.006
CEP_TIGHT_POST_S = 0.012
CEP_WIDE_PRE_S = 0.002
CEP_WIDE_POST_S = 0.022
NOISE_PRE_S = 0.014
NOISE_POST_S = 0.007

LAG_LO_MS = 1.00
LAG_HI_MS = 20.50
LAG_STEP_MS = 0.02
SEARCH_LO_MS = 1.80
SEARCH_HI_MS = 10.00
EDGE_LO_MS = 1.84
EDGE_HI_MS = 9.96

MED_WIN_MS = 4.0
SMOOTH_AC_MS = 0.04
SMOOTH_CEP_MS = 0.06
EXCL_1X_MS = 0.35
EXCL_2X_MS = 0.45
EXCL_3X_MS = 0.55

MIN_CLEAN_CLICKS = 3
MIN_CLICK_SNR_DB = 6.0
AC_FLOOR = 0.025
CEP_FLOOR = 2.0
GUARD_AC_RATIO = 0.55
GUARD_AC_MIN = 0.05
GUARD_CEP_RATIO = 0.45
GUARD_TOL_FRAC = 0.04
JACKKNIFE_MAX_DIFF_MS = 0.12
JACKKNIFE_MIN_Q = 1.5

MATCH_TOL_MS = 0.15
DIFF_MIN_MS = 0.30
SEABED_SHIFT_TOL_MS = 0.50
SEABED_PROBE_MIN = 2.0
NEIGHBOR_PRE_S = 0.014
NEIGHBOR_POST_S = 0.024
HARP_REST_TOL_S = 0.05
M_PER_MS = 1.5
C_WATER = 1500.0
EPS = 1e-6

LAG_GRID = np.round(np.arange(LAG_LO_MS, LAG_HI_MS + 1e-9, LAG_STEP_MS), 4)
_SOS_CACHE: dict[tuple[int, float, float], np.ndarray] = {}
_WAVE_CACHE: dict[tuple[int, float, float, int], tuple[np.ndarray, np.ndarray]] = {}


def _bandpass_sos(fs: int, band: tuple[float, float]) -> np.ndarray:
    hi = min(band[1], 0.45 * fs)
    key = (int(fs), float(band[0]), float(hi))
    if key not in _SOS_CACHE:
        _SOS_CACHE[key] = butter(4, (band[0], hi), btype="bandpass", fs=fs, output="sos")
    return _SOS_CACHE[key]


def _cep_wave(fs: int, band: tuple[float, float], nfft: int) -> tuple[np.ndarray, np.ndarray]:
    hi = min(band[1], 0.45 * fs)
    key = (int(fs), float(band[0]), float(hi), int(nfft))
    if key not in _WAVE_CACHE:
        freqs = np.fft.rfftfreq(nfft, 1.0 / fs)
        bmask = (freqs > band[0]) & (freqs < hi)
        wave = (np.hanning(int(bmask.sum()))[:, None] * np.exp(2j * np.pi * freqs[bmask][:, None] * LAG_GRID * 1e-3)).astype(np.complex128)
        _WAVE_CACHE[key] = (bmask, wave)
    return _WAVE_CACHE[key]


def has_neighbor_collision(t_anchor: float, obstacles: list[float], ignore_time: float | None = None, ignore_tol: float = 1e-5) -> bool:
    """True if any obstacle (excluding exact own mark within ignore_tol) lies in [-14, +24] ms."""
    lo = bisect.bisect_left(obstacles, t_anchor - NEIGHBOR_PRE_S)
    hi = bisect.bisect_right(obstacles, t_anchor + NEIGHBOR_POST_S)
    for idx in range(lo, hi):
        tc = obstacles[idx]
        if ignore_time is not None and abs(tc - ignore_time) <= ignore_tol:
            continue
        return True
    return False


def solve_seabed_geometry(l_d_ms: float, dt_ms: float, z_h: float, h_bot: float) -> tuple[float, float, float] | None:
    """Return (l_e_ms, z_m, r_m) for stationary hard-bottom seabed bounce, or None if infeasible."""
    a = M_PER_MS * l_d_ms
    s = M_PER_MS * dt_ms
    if not (0.0 < a < 2.0 * h_bot and 0.0 < s < 2.0 * z_h):
        return None
    z = (2.0 * h_bot * (z_h + h_bot) / a - 0.5 * a + 0.5 * s) / (2.0 * z_h / s + 2.0 * h_bot / a)
    d = 2.0 * z_h * z / s - 0.5 * s
    if z <= 0.0 or z >= z_h or d <= abs(z_h - z):
        return None
    r2 = d * d - (z_h - z) ** 2
    if r2 < 0.0:
        return None
    e = math.sqrt(r2 + (z_h + z) ** 2)
    eb = math.sqrt(r2 + (z_h + 2.0 * h_bot + z) ** 2)
    return (eb - e) / M_PER_MS, z, math.sqrt(r2)


def exact_seabed_e_lag(l_d_ms: float, dt_ms: float, z_h: float, h_bot: float) -> float | None:
    sol = solve_seabed_geometry(l_d_ms, dt_ms, z_h, h_bot)
    return sol[0] if sol is not None else None


def exact_seabed_e_interval(l_d_ms: float, dt_ms: float, z_h: float, h_lo: float = 10.0, h_hi: float = 14.5) -> tuple[float, float] | None:
    hs = [h_lo] if h_hi <= h_lo else [h_lo + (h_hi - h_lo) * i / 16.0 for i in range(17)]
    vals = [v for h in hs if (v := exact_seabed_e_lag(l_d_ms, dt_ms, z_h, h)) is not None]
    return (min(vals), max(vals)) if vals else None


def extract_click_cut(
    x: np.ndarray, fs: int, t_mark: float, search_s: float, band: tuple[float, float] = BAND_PRIMARY,
) -> dict | None:
    """Extract anchor, SNR, log-compressed zero-mean env AC, tight cepstrum cut, and wide seabed cut."""
    p_pad = int(round(PAD_S * fs))
    c = int(round(t_mark * fs))
    if c - p_pad < 0 or c + p_pad > len(x):
        return None
    raw = np.asarray(x[c - p_pad : c + p_pad], dtype=np.float64)
    seg = sosfiltfilt(_bandpass_sos(fs, band), raw)
    env = np.abs(hilbert(seg))
    srch = int(round(search_s * fs))
    p = p_pad - srch + int(np.argmax(env[p_pad - srch : p_pad + srch + 1]))

    ea, eb = p - int(round(ENV_PRE_S * fs)), p + int(round(ENV_POST_S * fs))
    ta, tb = p - int(round(CEP_TIGHT_PRE_S * fs)), p + int(round(CEP_TIGHT_POST_S * fs))
    wa, wb = p - int(round(CEP_WIDE_PRE_S * fs)), p + int(round(CEP_WIDE_POST_S * fs))
    na, nb = p - int(round(NOISE_PRE_S * fs)), p - int(round(NOISE_POST_S * fs))
    if min(ea, ta, wa, na) < 0 or max(eb, tb, wb, nb) > len(seg) or nb <= na + 10:
        return None

    noise = max(float(np.median(env[na:nb])), 1e-12)
    peak = float(env[p])
    snr_db = 20.0 * math.log10(max(peak, 1e-12) / noise)
    t_anchor = t_mark + (p - p_pad) / float(fs)

    scale = max(noise, 0.05 * peak)
    e_log = np.log1p(np.clip(env[ea:eb] - noise, 0.0, None) / scale)
    e0 = e_log - float(np.mean(e_log))
    ac_full = np.correlate(e0, e0, mode="full")[len(e0) - 1 :]
    ac = ac_full / ac_full[0] if ac_full[0] > 0.0 else np.zeros_like(ac_full)
    ac_g = np.interp(LAG_GRID * 1e-3 * fs, np.arange(len(ac), dtype=np.float64), ac, left=0.0, right=0.0)
    ac_exc = ac_g - float(np.median(ac_g))

    cut_t = seg[ta:tb] * np.hanning(tb - ta)
    cut_w = seg[wa:wb] * np.hanning(wb - wa)
    return {
        "t_anchor_s": float(t_anchor),
        "snr_db": float(snr_db),
        "ac_exc": ac_exc,
        "cut_t": cut_t,
        "cut_w": cut_w,
    }


def _cep_z_matrix(cuts: list[np.ndarray], fs: int, band: tuple[float, float]) -> np.ndarray:
    arr = np.asarray(cuts, dtype=np.float64)
    nfft = 1
    while nfft < arr.shape[1] * 2:
        nfft *= 2
    nfft = max(nfft, 8192)
    bmask, wave = _cep_wave(fs, band, nfft)
    spec = np.log(np.abs(np.fft.rfft(arr, nfft, axis=1)[:, bmask]) ** 2 + 1e-18)
    z = (spec - spec.mean(axis=1, keepdims=True)) @ wave
    z /= np.sqrt((np.abs(z) ** 2).mean(axis=1, keepdims=True)) + 1e-18
    return z


def _q_curve_from_z(z: np.ndarray) -> np.ndarray:
    h = np.abs(z.sum(axis=0)) ** 2 / float(len(z))
    h_norm = h / np.maximum(median_filter(h, round(MED_WIN_MS / LAG_STEP_MS) + 1), 1.0)
    return gaussian_filter1d(h_norm, SMOOTH_CEP_MS / LAG_STEP_MS)


def _stacked_rbar(cuts: list[dict]) -> np.ndarray:
    rb = gaussian_filter1d(np.mean([c["ac_exc"] for c in cuts], axis=0), SMOOTH_AC_MS / LAG_STEP_MS)
    return rb - median_filter(rb, round(MED_WIN_MS / LAG_STEP_MS) + 1)


def _pick_joint(a_v: np.ndarray, q_v: np.ndarray, lr: np.ndarray) -> tuple[float, float, float, float, float, int, float, float]:
    a_norm = np.maximum(a_v, 0.0) / max(float(np.percentile(np.maximum(a_v, 0.0), 75)), 0.015)
    q_norm = np.sqrt(np.maximum(q_v, 0.0) / max(float(np.median(q_v)), 1.0))
    k = int(np.argmax(a_norm + q_norm))
    tau1 = float(lr[k])
    ipi = tau1
    guard = 0

    tm = tau1 / 2.0
    if tm >= SEARCH_LO_MS:
        sm = (lr >= tm * (1.0 - GUARD_TOL_FRAC)) & (lr <= tm * (1.0 + GUARD_TOL_FRAC))
        if np.any(sm):
            ks = int(np.argmax(a_v[sm]))
            if (
                float(a_v[sm][ks]) >= GUARD_AC_RATIO * max(float(a_v[k]), 1e-6)
                and float(a_v[sm][ks]) >= GUARD_AC_MIN
                and float(q_v[sm][ks]) >= GUARD_CEP_RATIO * float(q_v[k])
            ):
                ipi = float(lr[sm][ks])
                guard = 2

    ksel = int(np.argmin(np.abs(lr - ipi)))
    far = (
        (np.abs(lr - ipi) > EXCL_1X_MS)
        & (np.abs(lr - 2.0 * ipi) > EXCL_2X_MS)
        & (np.abs(lr - 3.0 * ipi) > EXCL_3X_MS)
    )
    a_far = max(float(a_v[far].max()) if np.any(far) else 0.0, AC_FLOOR)
    q_far = max(float(q_v[far].max()) if np.any(far) else 1.0, CEP_FLOOR)
    q_ac = float(a_v[ksel]) / a_far
    q_cep = float(q_v[ksel]) / q_far
    top2_ms = float(lr[far][int(np.argmax(a_norm[far] + q_norm[far]))]) if np.any(far) else float("nan")
    top2_q_ac = float(a_v[far].max()) / max(float(a_v[ksel]), 1e-6) if np.any(far) else 0.0
    return ipi, tau1, q_ac, q_cep, float(a_v[ksel]), guard, top2_ms, top2_q_ac


def stack_coda_path(
    cuts: list[dict], fs: int, band: tuple[float, float] = BAND_PRIMARY,
    min_clicks: int = MIN_CLEAN_CLICKS, probe_interval: tuple[float, float] | None = None,
    d_ref_ms: float | None = None,
) -> dict:
    """Stack clean clicks of one path (D or E) with joint log-env AC + tight cepstrum + LOO jackknife."""
    valid = [c for c in cuts if c["snr_db"] >= MIN_CLICK_SNR_DB]
    n = len(valid)
    if n < min_clicks:
        return {
            "n_valid": n, "ipi_ms": float("nan"), "tau1_ms": float("nan"),
            "q_ac": 0.0, "q_cep": 0.0, "ac_pk": 0.0, "guard": 0,
            "loo_max_diff_ms": float("nan"), "jackknife_ok": False,
            "top2_ms": float("nan"), "top2_q_ac": 0.0,
            "probe_ac": float("nan"), "probe_q": float("nan"), "probe_lag_ms": float("nan"),
            "conf": "abstain", "reason": "too_few_clicks",
        }

    rbar = _stacked_rbar(valid)
    z_t = _cep_z_matrix([c["cut_t"] for c in valid], fs, band)
    q_c = _q_curve_from_z(z_t)
    in_r = (LAG_GRID >= SEARCH_LO_MS) & (LAG_GRID <= SEARCH_HI_MS)
    lr = LAG_GRID[in_r]

    ipi, tau1, q_ac, q_cep, ac_pk, guard, top2_ms, top2_q_ac = _pick_joint(rbar[in_r], q_c[in_r], lr)

    loo_diffs: list[float] = []
    loo_qs: list[float] = []
    for drop in range(n):
        idx = [i for i in range(n) if i != drop]
        rb_s = _stacked_rbar([valid[i] for i in idx])
        qc_s = _q_curve_from_z(z_t[idx])
        r_s = _pick_joint(rb_s[in_r], qc_s[in_r], lr)
        loo_diffs.append(abs(r_s[0] - ipi))
        loo_qs.append(max(r_s[2], r_s[3]))
    loo_max = max(loo_diffs)
    jk_ok = math.isfinite(loo_max) and loo_max <= JACKKNIFE_MAX_DIFF_MS and min(loo_qs) >= JACKKNIFE_MIN_Q

    non_edge = EDGE_LO_MS < ipi < EDGE_HI_MS
    qual_ok = (
        (q_ac >= 2.0 and ac_pk >= 0.04 and q_cep >= 1.1)
        or (q_cep >= 2.0 and q_ac >= 1.3 and ac_pk >= 0.03)
        or (q_ac >= 2.8 and ac_pk >= 0.07)
    )
    if not non_edge:
        conf, reason = "low", "edge_or_out_of_range"
    elif not qual_ok:
        conf, reason = "low", "low_joint_quality"
    elif not jk_ok:
        conf, reason = "low", "jackknife_unstable"
    else:
        conf, reason = "confident", "ok"

    probe_ac = probe_q = probe_lag = float("nan")
    if probe_interval is not None and d_ref_ms is not None and math.isfinite(d_ref_ms):
        lo_p, hi_p = probe_interval[0] - SEABED_SHIFT_TOL_MS, min(20.0, probe_interval[1] + SEABED_SHIFT_TOL_MS)
        harm_excl = (
            (np.abs(LAG_GRID - d_ref_ms) > EXCL_1X_MS)
            & (np.abs(LAG_GRID - 2.0 * d_ref_ms) > EXCL_2X_MS)
            & (np.abs(LAG_GRID - 3.0 * d_ref_ms) > EXCL_3X_MS)
        )
        pm = (LAG_GRID >= lo_p) & (LAG_GRID <= hi_p) & harm_excl
        if np.any(pm):
            pfar = in_r & ((LAG_GRID < lo_p) | (LAG_GRID > hi_p)) & (np.abs(LAG_GRID - ipi) > EXCL_1X_MS) & (np.abs(LAG_GRID - d_ref_ms) > EXCL_1X_MS)
            a_pf = max(float(rbar[pfar].max()) if np.any(pfar) else 0.0, AC_FLOOR)
            ka_p = int(np.argmax(rbar[pm]))
            probe_ac = float(rbar[pm][ka_p]) / a_pf
            probe_lag = float(LAG_GRID[pm][ka_p])
            qw = _q_curve_from_z(_cep_z_matrix([c["cut_w"] for c in valid], fs, band))
            q_pf = max(float(qw[pfar].max()) if np.any(pfar) else 1.0, CEP_FLOOR)
            probe_q = float(qw[pm].max()) / q_pf

    return {
        "n_valid": n, "ipi_ms": ipi, "tau1_ms": tau1,
        "q_ac": q_ac, "q_cep": q_cep, "ac_pk": ac_pk, "guard": guard,
        "loo_max_diff_ms": loo_max, "jackknife_ok": jk_ok,
        "top2_ms": top2_ms, "top2_q_ac": top2_q_ac,
        "probe_ac": probe_ac, "probe_q": probe_q, "probe_lag_ms": probe_lag,
        "conf": conf, "reason": reason,
    }


def _pair_motion_limits(
    lag_d: float, lag_e: float, z_h: float, h_bot: float, dur_s: float,
    dt_med_ms: float, dt_drift_ms: float, stress: bool,
) -> tuple[bool, bool, float, float] | None:
    """PR #3794 G(d, R, r) moving-bottom bound (matches experiments/moving-bottom/score.py)."""
    v_max, tol_ms, pad_s = (20.0, 0.50, 2.01) if stress else (10.0, 0.25, 0.01)
    a = M_PER_MS * (lag_d - tol_ms)
    b = M_PER_MS * (lag_e + tol_ms)
    s0 = M_PER_MS * (dt_med_ms - 1.0)
    s1 = M_PER_MS * max(0.0, dt_med_ms - dt_drift_ms - 1.0)
    if not (0.0 <= a < 2.0 * h_bot and 0.0 <= b < 2.0 * h_bot and 0.0 <= s1 <= s0 < 2.0 * z_h):
        return None

    def slope(d: float, r: float) -> float:
        return d / math.sqrt(4.0 * r * r - d * d)

    A, B, P, Q = slope(a, h_bot), slope(b, h_bot), slope(s0, z_h), slope(s1, z_h)
    U = z_h + h_bot
    u, v = math.hypot(1.0, A), math.hypot(1.0, B)
    factor = max(0.0, B - P) / (A + P)
    budget = v_max * (dur_s + pad_s) / (1.0 - v_max / C_WATER)
    med_rej = ((U - b / 2.0 - factor * U) / (v + u * factor) - budget) * (v + u * factor) > EPS
    radial = (U - b / 2.0) / (B - Q) - U / (A + Q) if B > Q else math.inf
    return med_rej, med_rej or (radial - budget > EPS), max(0.0, radial), budget


def check_t3794_dual(
    d1: float | None, d2: float | None, e1: float | None, e2: float | None,
    z_h: float, dur_s: float, dt_med_ms: float, dt_drift_ms: float,
    heights: tuple[float, ...] = (10.0, 14.5), stress: bool = False,
) -> dict:
    if d1 is not None and e2 is not None:
        ld, le = d1, e2
    elif d2 is not None and e1 is not None:
        ld, le = d2, e1
    else:
        return {"abstain": True, "median": False, "range": False, "union_same_half": False}
    res = []
    for h in heights:
        main = _pair_motion_limits(ld, le, z_h, h, dur_s, dt_med_ms, dt_drift_ms, stress)
        if main is None:
            res.append((True, False, False, False))
            continue
        med_r, rng_r, _rad, budget = main
        same = 0.0
        for li, lj in ((d1, e1), (d2, e2)):
            if li is not None and lj is not None:
                sh = _pair_motion_limits(li, lj, z_h, h, dur_s, dt_med_ms, dt_drift_ms, stress)
                if sh is not None:
                    same += sh[2]
        res.append((False, med_r, rng_r, rng_r or (same > budget + EPS)))
    return {
        "abstain": any(r[0] for r in res),
        "median": all(r[1] for r in res),
        "range": all(r[2] for r in res),
        "union_same_half": all(r[3] for r in res),
    }


def _half_ipi(cuts: list[dict], fs: int, band: tuple[float, float]) -> float | None:
    valid = [c for c in cuts if c["snr_db"] >= MIN_CLICK_SNR_DB]
    if not valid:
        return None
    rbar = _stacked_rbar(valid)
    q_c = _q_curve_from_z(_cep_z_matrix([c["cut_t"] for c in valid], fs, band))
    in_r = (LAG_GRID >= SEARCH_LO_MS) & (LAG_GRID <= SEARCH_HI_MS)
    ipi = _pick_joint(rbar[in_r], q_c[in_r], LAG_GRID[in_r])[0]
    return ipi if (EDGE_LO_MS < ipi < EDGE_HI_MS) else None


def process_call_stack(
    x: np.ndarray, fs: int, w0_s: float, click_times_abs: list[float], echo_ms: float,
    z_h: float, direct_obstacles_abs: list[float],
    h_lo: float = 10.0, h_hi: float = 14.5, include_alt: bool = False,
) -> tuple[dict, list[dict]]:
    """Shared coda-stack D/E extraction used identically by validate.py and eval_t2994.py.

    Always locates surface echoes via nominal echo_ms +/- SEARCH_ECHO_S (never oracle times).
    Returns (call_summary_dict, per_click_audit_rows).
    """
    own_echoes = sorted(t + echo_ms * 1e-3 for t in click_times_abs)
    all_obs = sorted(direct_obstacles_abs + own_echoes)
    dur_s = float(click_times_abs[-1] - click_times_abs[0]) if len(click_times_abs) >= 2 else 0.0

    d_cuts: list[dict] = []
    e_cuts: list[dict] = []
    d_cuts_alt: list[dict] = []
    e_cuts_alt: list[dict] = []
    echo_lags: list[float] = []
    click_audit: list[dict] = []
    n_d_col = n_e_col = 0

    for ci, t_abs in enumerate(click_times_abs):
        d_col = has_neighbor_collision(t_abs, all_obs, ignore_time=t_abs)
        dc = extract_click_cut(x, fs, t_abs - w0_s, SEARCH_DIRECT_S, BAND_PRIMARY)
        t_d_abs = w0_s + dc["t_anchor_s"] if dc else t_abs
        if dc is not None and not d_col and has_neighbor_collision(t_d_abs, all_obs, ignore_time=t_abs):
            d_col = True
        if d_col:
            n_d_col += 1
        elif dc is not None:
            d_cuts.append({**dc, "click_idx": ci})
            if include_alt:
                dca = extract_click_cut(x, fs, t_abs - w0_s, SEARCH_DIRECT_S, BAND_ALT)
                if dca is not None:
                    d_cuts_alt.append(dca)

        t_e_own = t_abs + echo_ms * 1e-3
        t_e_nom = t_d_abs + echo_ms * 1e-3
        e_col = has_neighbor_collision(t_e_nom, all_obs, ignore_time=t_e_own)
        ec = extract_click_cut(x, fs, t_e_nom - w0_s, SEARCH_ECHO_S, BAND_PRIMARY)
        if ec is not None and not e_col and has_neighbor_collision(w0_s + ec["t_anchor_s"], all_obs, ignore_time=t_e_own):
            e_col = True
        if e_col:
            n_e_col += 1
        elif ec is not None:
            e_cuts.append({**ec, "click_idx": ci})
            if include_alt:
                eca = extract_click_cut(x, fs, t_e_nom - w0_s, SEARCH_ECHO_S, BAND_ALT)
                if eca is not None:
                    e_cuts_alt.append(eca)

        elag = (ec["t_anchor_s"] - dc["t_anchor_s"]) * 1000.0 if (dc is not None and ec is not None and not d_col and not e_col) else float("nan")
        if math.isfinite(elag):
            echo_lags.append(elag)
        click_audit.append({
            "click_idx": ci, "t_mark_s": t_abs,
            "d_collision": int(d_col), "e_collision": int(e_col),
            "d_snr_db": dc["snr_db"] if dc else float("nan"),
            "e_snr_db": ec["snr_db"] if ec else float("nan"),
            "echo_lag_ms": elag,
        })

    d_res = stack_coda_path(d_cuts, fs, BAND_PRIMARY)
    d_ok = d_res["conf"] == "confident"
    d_ipi = d_res["ipi_ms"] if math.isfinite(d_res["ipi_ms"]) else None
    iv = exact_seabed_e_interval(d_ipi, echo_ms, z_h, h_lo, h_hi) if (d_ok and d_ipi is not None) else None
    probe_iv = iv if (iv is not None and d_ipi is not None and (iv[1] - d_ipi) > SEABED_SHIFT_TOL_MS) else None
    e_res = stack_coda_path(e_cuts, fs, BAND_PRIMARY, probe_interval=probe_iv, d_ref_ms=d_ipi if d_ok else None)
    e_ok = e_res["conf"] == "confident"
    e_ipi = e_res["ipi_ms"] if math.isfinite(e_res["ipi_ms"]) else None

    d_alt = stack_coda_path(d_cuts_alt, fs, BAND_ALT) if include_alt else None
    e_alt = stack_coda_path(e_cuts_alt, fs, BAND_ALT) if include_alt else None

    # Diagnostic seabed-shift classifier (separates shifted_seabed from direct_only_conf / disagreed_other;
    # verified_dual is guarded directly by D/E agreement + LOO jackknife + T-3794).
    seabed_shift = False
    if d_ok and d_ipi is not None and iv is not None:
        e_diff = e_ipi is None or round(abs(e_ipi - d_ipi), 6) > MATCH_TOL_MS
        hit_e_peak = e_ok and e_ipi is not None and e_diff and (iv[0] - SEABED_SHIFT_TOL_MS <= e_ipi <= iv[1] + SEABED_SHIFT_TOL_MS)
        hit_probe = (
            probe_iv is not None
            and (
                (math.isfinite(e_res["probe_ac"]) and e_res["probe_ac"] >= SEABED_PROBE_MIN)
                or (math.isfinite(e_res["probe_q"]) and e_res["probe_q"] >= SEABED_PROBE_MIN)
            )
            and (not e_ok or e_diff)
        )
        seabed_shift = bool(hit_e_peak or hit_probe)

    if d_ok and e_ok and d_ipi is not None and e_ipi is not None and round(abs(d_ipi - e_ipi), 6) <= MATCH_TOL_MS:
        status = "verified_dual"
    elif d_ok and seabed_shift:
        status = "shifted_seabed"
    elif d_ok and e_ok and d_ipi is not None and e_ipi is not None and round(abs(d_ipi - e_ipi), 6) > MATCH_TOL_MS:
        status = "disagreed_other"
    elif d_ok:
        status = "direct_only_conf"
    else:
        status = "unclear"

    nh_d = len(d_cuts) // 2
    nh_e = len(e_cuts) // 2
    d1 = _half_ipi(d_cuts[:nh_d], fs, BAND_PRIMARY) if nh_d >= 1 else None
    d2 = _half_ipi(d_cuts[nh_d:], fs, BAND_PRIMARY) if len(d_cuts) - nh_d >= 1 else None
    e1 = _half_ipi(e_cuts[:nh_e], fs, BAND_PRIMARY) if nh_e >= 1 else None
    e2 = _half_ipi(e_cuts[nh_e:], fs, BAND_PRIMARY) if len(e_cuts) - nh_e >= 1 else None
    dt_drift = max(1.0, float(np.ptp(echo_lags))) if len(echo_lags) >= 2 else 4.0
    t3794_nom = check_t3794_dual(d1, d2, e1, e2, z_h, dur_s, echo_ms, dt_drift, (h_lo, h_hi), stress=False)
    t3794_str = check_t3794_dual(d1, d2, e1, e2, z_h, dur_s, echo_ms, dt_drift, (h_lo, h_hi), stress=True)

    summary = {
        "n_clicks": len(click_times_abs), "dur_s": dur_s, "dt_drift_ms": dt_drift,
        "n_d_col": n_d_col, "n_e_col": n_e_col,
        "n_d_valid": d_res["n_valid"], "n_e_valid": e_res["n_valid"],
        "d_ipi_ms": d_ipi, "d_q_ac": d_res["q_ac"], "d_q_cep": d_res["q_cep"],
        "d_ac_pk": d_res["ac_pk"], "d_guard": d_res["guard"],
        "d_loo_ms": d_res["loo_max_diff_ms"], "d_jk_ok": int(d_res["jackknife_ok"]),
        "d_conf": d_res["conf"], "d_reason": d_res["reason"],
        "d_top2_ms": d_res["top2_ms"], "d_top2_q_ac": d_res["top2_q_ac"],
        "e_ipi_ms": e_ipi, "e_q_ac": e_res["q_ac"], "e_q_cep": e_res["q_cep"],
        "e_ac_pk": e_res["ac_pk"], "e_guard": e_res["guard"],
        "e_loo_ms": e_res["loo_max_diff_ms"], "e_jk_ok": int(e_res["jackknife_ok"]),
        "e_conf": e_res["conf"], "e_reason": e_res["reason"],
        "e_top2_ms": e_res["top2_ms"], "e_top2_q_ac": e_res["top2_q_ac"],
        "e_probe_ac": e_res["probe_ac"], "e_probe_q": e_res["probe_q"], "e_probe_lag_ms": e_res["probe_lag_ms"],
        "d_alt_ms": d_alt["ipi_ms"] if d_alt else float("nan"),
        "d_alt_conf": d_alt["conf"] if d_alt else "",
        "e_alt_ms": e_alt["ipi_ms"] if e_alt else float("nan"),
        "e_alt_conf": e_alt["conf"] if e_alt else "",
        "seabed_iv_lo_ms": iv[0] if iv else None,
        "seabed_iv_hi_ms": iv[1] if iv else None,
        "seabed_shift": int(seabed_shift), "status": status,
        "d1_ms": d1, "d2_ms": d2, "e1_ms": e1, "e2_ms": e2,
        "t3794_nom_abstain": int(t3794_nom["abstain"]),
        "t3794_nom_union_excl": int(t3794_nom["union_same_half"]),
        "t3794_str_union_excl": int(t3794_str["union_same_half"]),
    }
    return summary, click_audit


def exchange_verdict(call_rows: list[dict], noise_ok: bool = True) -> dict:
    """Classify an exchange strictly from jackknife-stable verified_dual calls passing T-3794."""
    elig = [
        c for c in call_rows
        if c["in_exchange"] == 1
        and c["status"] == "verified_dual"
        and c["d_jk_ok"] == 1
        and c["e_jk_ok"] == 1
        and c["t3794_nom_union_excl"] == 1
        and c["d_ipi_ms"] is not None
    ]
    vals = [float(c["d_ipi_ms"]) for c in elig]
    span = round(max(vals) - min(vals), 6) if len(elig) >= 2 else None
    if not noise_ok:
        return {"n_elig": len(elig), "span_ms": round(span, 4) if span is not None else None, "verdict": "invalidated_by_noise_control"}
    if len(elig) < 2 or span is None:
        return {"n_elig": len(elig), "span_ms": None, "verdict": "unresolved"}
    verdict = "multi_caller" if span >= DIFF_MIN_MS else ("single_consistent" if span <= MATCH_TOL_MS else "unresolved")
    return {"n_elig": len(elig), "span_ms": round(span, 4), "verdict": verdict}


def split_harp_pieces(raws: list[tuple[float, float, float, int]], max_dur: float) -> list[tuple[float, float, str, int]]:
    if not raws:
        raise ValueError("missing_or_invalid_harp")
    cont: list[tuple[float, float, float, int]] = []
    s0, s1, u0, sr0 = raws[0]
    u_end = u0 + (s1 - s0)
    for r_s0, r_s1, r_u0, r_sr in raws[1:]:
        if r_sr == sr0 and abs(r_u0 - u_end) <= HARP_REST_TOL_S:
            s1 = r_s1
            u_end = r_u0 + (r_s1 - r_s0)
        else:
            cont.append((s0, s1, u0, sr0))
            s0, s1, u0, sr0 = r_s0, r_s1, r_u0, r_sr
            u_end = r_u0 + (r_s1 - r_s0)
    cont.append((s0, s1, u0, sr0))
    return [
        (cs0, min(cs1, max_dur), datetime.fromtimestamp(cu0, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), csr)
        for cs0, cs1, cu0, csr in cont
        if min(cs1, max_dur) > cs0
    ]


def parse_harp_blocks(flac_path: pathlib.Path) -> list[tuple[float, float, str, int]]:
    """Parse XWAV 'harp' metadata block inside .x.flac. Fails closed if missing or malformed."""
    raws: list[tuple[float, float, float, int]] = []
    found = False
    with open(flac_path, "rb") as f:
        if f.read(4) != b"fLaC":
            raise ValueError("not_a_flac_file")
        while True:
            hdr = f.read(4)
            if len(hdr) < 4:
                break
            is_last = bool(hdr[0] & 0x80)
            btype = hdr[0] & 0x7F
            blen = (hdr[1] << 16) | (hdr[2] << 8) | hdr[3]
            data = f.read(blen)
            if len(data) != blen:
                raise ValueError("truncated_flac_metadata")
            if btype == 2 and b"harp" in data:
                found = True
                c = data[data.find(b"harp") :]
                if len(c) < 64:
                    raise ValueError("missing_or_invalid_harp")
                nraw = struct.unpack_from("<H", c, 44)[0]
                if nraw <= 0:
                    raise ValueError("missing_or_invalid_harp")
                cum_s = 0.0
                for k in range(nraw):
                    off = 64 + 32 * k
                    if off + 32 > len(c):
                        raise ValueError("missing_or_invalid_harp")
                    yr, mo, dy, hr, mn, sc, ticks, _bl, blen_r, _wl, srate, _g = struct.unpack_from("<BBBBBBHIIIIB", c, off)
                    if srate <= 0 or blen_r <= 0 or ticks >= 1000:
                        raise ValueError("missing_or_invalid_harp")
                    dur_s = blen_r / (2.0 * srate)
                    u_ts = datetime(2000 + yr, mo, dy, hr, mn, sc, ticks * 1000, tzinfo=timezone.utc).timestamp()
                    raws.append((cum_s, cum_s + dur_s, u_ts, int(srate)))
                    cum_s += dur_s
            if is_last:
                break
    if not found or not raws:
        raise ValueError("missing_or_invalid_harp")
    return split_harp_pieces(raws, float(sf.info(str(flac_path)).duration))
