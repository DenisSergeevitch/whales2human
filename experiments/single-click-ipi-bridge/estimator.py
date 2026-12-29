#!/usr/bin/env python3
"""Minimal single-click waveform/envelope IPI extractor, dual-path matcher, and seabed-bounce guard.

Adapts envelope autocorrelation + odd-tooth sub-multiple guard + power-cepstrum/pulse-spacing
cross-check from experiments/audio_ipi.py (T-748) to single clicks on 120-200 kHz recordings.
Uses PHR B mooring height 14.5 m (experiments/seabed-copy/region.py:13; NOAA metadata lists 10 m)
and the T-3794 moving-bottom feasibility bound (experiments/moving-bottom/score.py).
"""
from __future__ import annotations

import bisect
import math
import pathlib
import struct
from datetime import datetime, timezone

import numpy as np
import soundfile as sf
from scipy.signal import butter, find_peaks, hilbert, sosfiltfilt

# ---- Frozen constants (plan.md Section 3) ----
BAND_PRIMARY = (2000.0, 20000.0)
BAND_ALT = (2000.0, 12000.0)
PAD_S = 0.030
SEARCH_DIRECT_S = 0.002
SEARCH_ECHO_S = 0.004
WIN_PRE_S = 0.006
WIN_POST_S = 0.016
NOISE_PRE_S = 0.014
NOISE_POST_S = 0.007

TAU_GUARD_LO_S = 0.0010
TAU_TOP_LO_S = 0.0020
TAU_TOP_HI_S = 0.0100
EDGE_LO_MS = 2.04
EDGE_HI_MS = 9.96

PULSE_REL = 0.10
PULSE_NOISE = 4.0
PULSE_SEP_S = 0.0005
GUARD_RATIO = 0.50
GUARD_ODD = 0.25
GUARD_TOL = 0.04
COMB_TOL_S = 0.00006
XCHECK_REFINE = 0.08
XCHECK_TOL_S = 0.00005

MIN_SNR_DB = 10.0
MIN_AC_R = 0.20
SEABED_PROBE_EXCESS = 0.15
MATCH_TOL_MS = 0.15
CALL_MAD_MAX_MS = 0.15
BIMODAL_DIFF_MS = 0.30
SEABED_SHIFT_TOL_MS = 0.50
XCORR_LAG_MAX_S = 0.002
XCORR_PRE_S = 0.003
XCORR_POST_S = 0.012
NEIGHBOR_PRE_S = 0.010
NEIGHBOR_POST_S = 0.020
HARP_REST_TOL_S = 0.05
M_PER_MS = 1.5
C_WATER = 1500.0
EPS = 1e-6

_SOS_CACHE: dict[tuple[int, float, float], np.ndarray] = {}


def _bandpass_sos(fs: int, band: tuple[float, float]) -> np.ndarray:
    hi = min(band[1], 0.45 * fs)
    key = (int(fs), float(band[0]), float(hi))
    if key not in _SOS_CACHE:
        _SOS_CACHE[key] = butter(4, (band[0], hi), btype="bandpass", fs=fs, output="sos")
    return _SOS_CACHE[key]


def _parabolic(y: np.ndarray, i: int) -> tuple[float, float]:
    if 0 < i < len(y) - 1:
        a, b, c = float(y[i - 1]), float(y[i]), float(y[i + 1])
        den = a - 2.0 * b + c
        if den != 0.0:
            off = 0.5 * (a - c) / den
            if abs(off) <= 1.0:
                return i + off, b - 0.25 * (a - c) * off
    return float(i), float(y[i])


def _local_max(y: np.ndarray, lo: int, hi: int) -> int | None:
    lo = max(lo, 1)
    hi = min(hi, len(y) - 2)
    best = None
    for i in range(lo, hi + 1):
        if y[i] >= y[i - 1] and y[i] > y[i + 1] and (best is None or y[i] > y[best]):
            best = i
    return best


def _comb_energy(pulses: list[tuple[float, float]], tau: float, tol: float) -> float:
    on = 0.0
    for t, amp in pulses:
        if abs(t) < max(1e-9, tol):
            continue
        k = round(t / tau)
        if k != 0 and abs(t - k * tau) <= max(tol, 0.02 * abs(k) * tau):
            on += amp * amp
    return on


def has_neighbor_collision(t_anchor: float, obstacle_times: list[float], ignore_time: float | None = None, ignore_tol: float = 1e-5) -> bool:
    """True if any obstacle time (excluding exact own mark within ignore_tol) lies in [-10, +20] ms."""
    lo = bisect.bisect_left(obstacle_times, t_anchor - NEIGHBOR_PRE_S)
    hi = bisect.bisect_right(obstacle_times, t_anchor + NEIGHBOR_POST_S)
    for idx in range(lo, hi):
        tc = obstacle_times[idx]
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


def exact_seabed_e_interval(l_d_ms: float, dt_ms: float, z_h: float, h_lo: float, h_hi: float) -> tuple[float, float] | None:
    hs = [h_lo] if h_hi <= h_lo else [h_lo + (h_hi - h_lo) * i / 16.0 for i in range(17)]
    vals = [v for h in hs if (v := exact_seabed_e_lag(l_d_ms, dt_ms, z_h, h)) is not None]
    return (min(vals), max(vals)) if vals else None


def check_seabed_shift(
    d_ipi: float | None, e_ipi: float | None, e_ok: bool, e_ac: np.ndarray | None,
    e_snr_db: float, fs: int, dt_ms: float, z_h: float, h_lo: float = 10.0, h_hi: float = 14.5,
) -> tuple[bool, tuple[float, float] | None, float]:
    """Return (seabed_shift, interval, probe_ac_peak) excluding 1x/2x/3x d_ipi harmonics and DC baseline."""
    if d_ipi is None or not math.isfinite(d_ipi):
        return False, None, float("nan")
    iv = exact_seabed_e_interval(d_ipi, dt_ms, z_h, h_lo, h_hi)
    if iv is None:
        return False, None, float("nan")
    lo_p, hi_p = iv[0] - SEABED_SHIFT_TOL_MS, iv[1] + SEABED_SHIFT_TOL_MS
    probe_ac = float("nan")
    if e_ac is not None and len(e_ac) > 2:
        i0 = max(1, int(math.floor(lo_p * 1e-3 * fs)))
        i1 = min(len(e_ac) - 2, int(math.ceil(hi_p * 1e-3 * fs)))
        best = -1.0
        for idx in range(i0, i1 + 1):
            if not (e_ac[idx] >= e_ac[idx - 1] and e_ac[idx] > e_ac[idx + 1]):
                continue
            lag_ms = 1000.0 * idx / float(fs)
            if abs(lag_ms - d_ipi) <= 0.35 or abs(lag_ms - 2.0 * d_ipi) <= 0.45 or abs(lag_ms - 3.0 * d_ipi) <= 0.55:
                continue
            if float(e_ac[idx]) > best:
                best = float(e_ac[idx])
        if best >= 0.0:
            probe_ac = best
    e_differs = e_ipi is None or not math.isfinite(e_ipi) or abs(e_ipi - d_ipi) > MATCH_TOL_MS
    hit_peak = e_ok and e_ipi is not None and e_differs and (lo_p <= e_ipi <= hi_p)
    ac_bg = 0.0
    if e_ac is not None and len(e_ac) > int(0.010 * fs):
        ac_bg = float(np.median(e_ac[int(0.001 * fs) : int(0.010 * fs)]))
    hit_probe = (
        e_snr_db >= MIN_SNR_DB
        and (iv[1] - d_ipi) > SEABED_SHIFT_TOL_MS
        and math.isfinite(probe_ac)
        and probe_ac >= MIN_AC_R
        and (probe_ac - ac_bg) >= SEABED_PROBE_EXCESS
        and (not e_ok or e_differs)
    )
    return bool(hit_peak or hit_probe), iv, probe_ac


def extract_click(
    x: np.ndarray, fs: int, t_mark: float, search_s: float = SEARCH_DIRECT_S,
    band: tuple[float, float] = BAND_PRIMARY, neighbor_collision: bool = False,
    return_arrays: bool = False,
) -> dict | None:
    """Measure one click near t_mark (s). Returns None only if window falls outside signal."""
    p_pad = int(round(PAD_S * fs))
    c = int(round(t_mark * fs))
    if c - p_pad < 0 or c + p_pad > len(x):
        return None
    raw = np.asarray(x[c - p_pad : c + p_pad], dtype=np.float64)
    seg = sosfiltfilt(_bandpass_sos(fs, band), raw)
    env = np.abs(hilbert(seg))
    srch = int(round(search_s * fs))
    p = p_pad - srch + int(np.argmax(env[p_pad - srch : p_pad + srch + 1]))
    a = p - int(round(WIN_PRE_S * fs))
    b = p + int(round(WIN_POST_S * fs))
    na = p - int(round(NOISE_PRE_S * fs))
    nb = p - int(round(NOISE_POST_S * fs))
    if a < 0 or b > len(env) or na < 0 or nb <= na + 10:
        return None

    noise = max(float(np.median(env[na:nb])), 1e-12)
    peak = float(env[p])
    snr_db = 20.0 * math.log10(max(peak, 1e-12) / noise)
    t_anchor = t_mark + (p - p_pad) / float(fs)

    w_raw = raw[a:b]
    m_abs = float(np.max(np.abs(w_raw)))
    near = np.abs(w_raw) >= 0.999 * max(m_abs, 1e-12)
    run = best_run = 0
    for val in near:
        run = run + 1 if val else 0
        if run > best_run:
            best_run = run
    clipped = bool(m_abs >= 0.995 or best_run >= 3)

    e = env[a:b]
    h_thr = max(PULSE_REL * peak, PULSE_NOISE * noise)
    pidx, _ = find_peaks(e, height=h_thr, distance=max(1, int(PULSE_SEP_S * fs)))
    pulses: list[tuple[float, float]] = []
    for idx in pidx:
        pos, val = _parabolic(e, int(idx))
        pulses.append(((a + pos - p) / float(fs), float(val)))

    e0 = np.clip(e - noise, 0.0, None)
    ac_full = np.correlate(e0, e0, mode="full")[len(e0) - 1 :]
    ac = ac_full / ac_full[0] if ac_full[0] > 0.0 else ac_full
    nmax = int(round((TAU_TOP_HI_S + 0.0005) * fs)) + 2
    ac = ac[:nmax] if len(ac) >= nmax else np.pad(ac, (0, nmax - len(ac)))

    k1 = _local_max(ac, int(round(TAU_TOP_LO_S * fs)), int(round(TAU_TOP_HI_S * fs)))
    out = {
        "t_anchor_s": float(t_anchor),
        "snr_db": float(snr_db),
        "clipped": clipped,
        "neighbor_collision": bool(neighbor_collision),
        "ipi_ms": float("nan"),
        "tau1_ms": float("nan"),
        "ac_r": 0.0,
        "guard": 0,
        "ok_cep": False,
        "ok_sp": False,
        "cep_ms": float("nan"),
        "sp_ms": float("nan"),
        "conf": "abstain",
        "reason": "no_ac_peak",
    }
    if return_arrays:
        out["_seg"] = seg
        out["_env"] = env
        out["_p"] = p
        out["_noise"] = noise
        out["_ac"] = ac

    if k1 is None:
        return out
    tau1 = _parabolic(ac, k1)[0] / float(fs)
    out["tau1_ms"] = 1000.0 * tau1
    tau_c = tau1
    k_sel = k1

    for m in (3, 2):
        tm = tau1 / m
        if tm < TAU_GUARD_LO_S:
            continue
        km = _local_max(ac, int(tm * (1.0 - GUARD_TOL) * fs), int(math.ceil(tm * (1.0 + GUARD_TOL) * fs)))
        if km is None or ac[km] < GUARD_RATIO * ac[k1]:
            continue
        tm_ref = _parabolic(ac, km)[0] / float(fs)
        top_e = _comb_energy(pulses, tau1, COMB_TOL_S)
        odd_e = _comb_energy(pulses, tm_ref, COMB_TOL_S) - top_e
        if (top_e > 0.0 and odd_e / top_e >= GUARD_ODD) or (top_e == 0.0 and odd_e > 0.0):
            tau_c = tm_ref
            k_sel = km
            out["guard"] = m
            break

    ipi_s = tau_c
    ac_r = float(ac[k_sel])
    out["ipi_ms"] = 1000.0 * ipi_s
    out["ac_r"] = ac_r

    n_win = b - a
    nfft = 1 << int(math.ceil(math.log2(4 * n_win)))
    spec = np.abs(np.fft.rfft(seg[a:b] * np.hanning(n_win), nfft)) ** 2
    freqs = np.fft.rfftfreq(nfft, 1.0 / fs)
    hi_hz = min(band[1], 0.45 * fs)
    bmask = (freqs > band[0]) & (freqs < hi_hz)
    logp = np.log(spec + 1e-20 * max(float(spec.max()), 1e-30) + 1e-30)
    logp = np.where(bmask, logp - float(logp[bmask].mean()), 0.0)
    cep = np.fft.irfft(logp) ** 2
    c_lo = max(1, int(ipi_s * (1.0 - XCHECK_REFINE) * fs))
    c_hi = min(len(cep) - 2, int(math.ceil(ipi_s * (1.0 + XCHECK_REFINE) * fs)))
    ok_cep = False
    if c_hi >= c_lo:
        kc = c_lo + int(np.argmax(cep[c_lo : c_hi + 1]))
        qc = _parabolic(cep, kc)[0] / float(fs)
        out["cep_ms"] = 1000.0 * qc
        ok_cep = abs(qc - ipi_s) <= XCHECK_TOL_S and (kc == _local_max(cep, kc - 1, kc + 1))
    out["ok_cep"] = bool(ok_cep)

    teeth = sorted(t for t, _ in pulses if abs(t - round(t / ipi_s) * ipi_s) <= max(COMB_TOL_S, 0.02 * abs(round(t / ipi_s)) * ipi_s))
    sp = [t2 - t1 for t1, t2 in zip(teeth, teeth[1:]) if abs((t2 - t1) / ipi_s - 1.0) <= XCHECK_REFINE]
    ok_sp = False
    if sp:
        sp_med = float(np.median(sp))
        out["sp_ms"] = 1000.0 * sp_med
        ok_sp = abs(sp_med - ipi_s) <= XCHECK_TOL_S
    out["ok_sp"] = bool(ok_sp)

    ipi_ms = out["ipi_ms"]
    if neighbor_collision:
        out["conf"], out["reason"] = "low", "neighbor_collision"
    elif snr_db < MIN_SNR_DB:
        out["conf"], out["reason"] = "low", "low_snr"
    elif ac_r < MIN_AC_R:
        out["conf"], out["reason"] = "low", "low_ac_r"
    elif not (EDGE_LO_MS < ipi_ms < EDGE_HI_MS):
        out["conf"], out["reason"] = "low", "edge_or_out_of_range"
    elif not (ok_cep or ok_sp):
        out["conf"], out["reason"] = "low", "xcheck_fail"
    else:
        out["conf"], out["reason"] = "confident", "ok"
    return out


def xcorr_direct_echo(d_res: dict, e_res: dict, fs: int) -> float:
    """Normalized Hilbert-envelope cross-correlation (diagnostic) allowing +-2 ms anchor shift."""
    n_pre = int(round(XCORR_PRE_S * fs))
    n_post = int(round(XCORR_POST_S * fs))
    max_lag = int(round(XCORR_LAG_MAX_S * fs))
    dp, ep = d_res["_p"], e_res["_p"]
    d_env = np.clip(d_res["_env"][dp - n_pre : dp + n_post] - d_res["_noise"], 0.0, None)
    e_env = np.clip(e_res["_env"][ep - n_pre : ep + n_post] - e_res["_noise"], 0.0, None)
    if len(d_env) != n_pre + n_post or len(e_env) != n_pre + n_post:
        return float("nan")
    a0 = d_env - float(np.mean(d_env))
    b0 = e_env - float(np.mean(e_env))
    den = math.sqrt(float(np.dot(a0, a0)) * float(np.dot(b0, b0)))
    if den <= 1e-30:
        return float("nan")
    xc = np.correlate(a0, b0, mode="full") / den
    mid = len(a0) - 1
    return float(np.max(xc[mid - max_lag : mid + max_lag + 1]))


def process_call_clicks(
    x: np.ndarray, fs: int, w0_s: float, click_times_abs: list[float], echo_ms: float,
    z_h: float, direct_obstacles_abs: list[float], echo_times_abs: list[float] | None = None,
    h_lo: float = 10.0, h_hi: float = 14.5, include_alt: bool = False,
) -> list[dict]:
    """Single shared D/E click extraction loop used by both validate.py and eval_t2994.py.

    Direct clicks check collisions against ALL other direct catalog marks AND all expected surface
    echo arrivals of this call (echo_times_abs, defaulting to click_times_abs + echo_ms).
    Echo clicks check collisions against ALL direct catalog marks AND all other echo arrivals.
    """
    own_echoes = sorted(echo_times_abs) if echo_times_abs is not None else sorted(t + echo_ms * 1e-3 for t in click_times_abs)
    all_obs_d = sorted(direct_obstacles_abs + own_echoes)
    all_obs_e = sorted(direct_obstacles_abs + own_echoes)
    c_rows: list[dict] = []
    for ci, t_abs in enumerate(click_times_abs):
        d_col = has_neighbor_collision(t_abs, all_obs_d, ignore_time=t_abs)
        rd = extract_click(x, fs, t_abs - w0_s, SEARCH_DIRECT_S, BAND_PRIMARY, d_col, return_arrays=True)
        t_d_abs = w0_s + rd["t_anchor_s"] if rd else t_abs
        if rd is not None and not d_col and has_neighbor_collision(t_d_abs, all_obs_d, ignore_time=t_abs):
            d_col = True
            rd["neighbor_collision"] = True
            rd["conf"], rd["reason"] = "low", "neighbor_collision"
        rd_alt = extract_click(x, fs, t_abs - w0_s, SEARCH_DIRECT_S, BAND_ALT, d_col) if include_alt else None

        t_e_own = echo_times_abs[ci] if (echo_times_abs is not None and ci < len(echo_times_abs)) else (t_abs + echo_ms * 1e-3)
        t_e_nom = (t_e_own if echo_times_abs is not None else (t_d_abs + echo_ms * 1e-3))
        e_col = has_neighbor_collision(t_e_nom, all_obs_e, ignore_time=t_e_own)
        re_ = extract_click(x, fs, t_e_nom - w0_s, SEARCH_ECHO_S, BAND_PRIMARY, e_col, return_arrays=True)
        if re_ is not None and not e_col and has_neighbor_collision(w0_s + re_["t_anchor_s"], all_obs_e, ignore_time=t_e_own):
            e_col = True
            re_["neighbor_collision"] = True
            re_["conf"], re_["reason"] = "low", "neighbor_collision"
        re_alt = extract_click(x, fs, t_e_nom - w0_s, SEARCH_ECHO_S, BAND_ALT, e_col) if include_alt else None

        r_env = xcorr_direct_echo(rd, re_, fs) if (rd and re_) else float("nan")
        d_ipi = rd["ipi_ms"] if rd else float("nan")
        e_ipi = re_["ipi_ms"] if re_ else float("nan")
        d_ok = bool(rd and rd["conf"] == "confident")
        e_ok = bool(re_ and re_["conf"] == "confident")
        sh, _iv, probe_ac = check_seabed_shift(
            d_ipi if d_ok else None, e_ipi if math.isfinite(e_ipi) else None, e_ok,
            re_["_ac"] if (re_ and not e_col) else None, re_["snr_db"] if re_ else 0.0,
            fs, echo_ms, z_h, h_lo, h_hi,
        )
        echo_lag_ms = (re_["t_anchor_s"] - rd["t_anchor_s"]) * 1000.0 if (rd and re_) else float("nan")
        c_rows.append({
            "click_idx": ci,
            "t_mark_s": t_abs,
            "echo_lag_ms": echo_lag_ms,
            "d_conf": rd["conf"] if rd else "oob",
            "d_reason": rd["reason"] if rd else "oob",
            "d_collision": int(d_col),
            "d_clipped": int(rd["clipped"]) if rd else 0,
            "d_snr_db": rd["snr_db"] if rd else float("nan"),
            "d_ipi_ms": d_ipi,
            "d_ac_r": rd["ac_r"] if rd else 0.0,
            "d_guard": rd["guard"] if rd else 0,
            "d_alt_ms": rd_alt["ipi_ms"] if rd_alt else float("nan"),
            "d_alt_conf": rd_alt["conf"] if rd_alt else "",
            "e_conf": re_["conf"] if re_ else "oob",
            "e_reason": re_["reason"] if re_ else "oob",
            "e_collision": int(e_col),
            "e_clipped": int(re_["clipped"]) if re_ else 0,
            "e_snr_db": re_["snr_db"] if re_ else float("nan"),
            "e_ipi_ms": e_ipi,
            "e_ac_r": re_["ac_r"] if re_ else 0.0,
            "e_guard": re_["guard"] if re_ else 0,
            "e_alt_ms": re_alt["ipi_ms"] if re_alt else float("nan"),
            "e_alt_conf": re_alt["conf"] if re_alt else "",
            "r_env_de": r_env,
            "seabed_probe_ac": probe_ac,
            "seabed_shift": int(sh),
            "click_dual": int(d_ok and e_ok and not sh and abs(d_ipi - e_ipi) <= MATCH_TOL_MS),
        })
    return c_rows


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
    """Require T-3794 exclusion across ALL candidate mooring heights (dual {10, 14.5} m for PHR B)."""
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


def _med_mad(vals: list[float]) -> tuple[float | None, float | None]:
    if not vals:
        return None, None
    arr = np.asarray(vals, dtype=np.float64)
    m = float(np.median(arr))
    return m, float(np.median(np.abs(arr - m)))


def summarize_call(click_rows: list[dict], echo_ms: float, z_h: float, dur_s: float, h_lo: float = 10.0, h_hi: float = 14.5) -> dict:
    """Aggregate per-click records of one call into call-level dual-path status and T-3794 checks."""
    d_conf = [r["d_ipi_ms"] for r in click_rows if r["d_conf"] == "confident"]
    e_conf = [r["e_ipi_ms"] for r in click_rows if r["e_conf"] == "confident"]
    d_med, d_mad = _med_mad(d_conf)
    e_med, e_mad = _med_mad(e_conf)
    d_ok = len(d_conf) >= 2 and d_mad is not None and d_mad <= CALL_MAD_MAX_MS
    e_ok = len(e_conf) >= 2 and e_mad is not None and e_mad <= CALL_MAD_MAX_MS
    bimodal = len(d_conf) >= 2 and (max(d_conf) - min(d_conf)) >= BIMODAL_DIFF_MS

    seabed_shift = False
    iv = None
    if d_med is not None:
        iv = exact_seabed_e_interval(d_med, echo_ms, z_h, h_lo, h_hi)
        if iv is not None:
            e_diff = e_med is None or abs(e_med - d_med) > MATCH_TOL_MS
            hit_med = e_ok and e_med is not None and e_diff and (iv[0] - SEABED_SHIFT_TOL_MS <= e_med <= iv[1] + SEABED_SHIFT_TOL_MS)
            n_sh_clicks = sum(1 for r in click_rows if r["d_conf"] == "confident" and r.get("seabed_shift") == 1)
            seabed_shift = bool(hit_med or (n_sh_clicks >= 2 and e_diff and (iv[1] - d_med) > SEABED_SHIFT_TOL_MS))

    if d_ok and e_ok and d_med is not None and e_med is not None and abs(d_med - e_med) <= MATCH_TOL_MS and not seabed_shift:
        status = "verified_dual"
    elif d_ok and seabed_shift:
        status = "shifted_seabed"
    elif d_ok and e_ok and d_med is not None and e_med is not None and abs(d_med - e_med) > MATCH_TOL_MS:
        status = "disagreed_other"
    elif d_ok:
        status = "direct_only_conf"
    else:
        status = "unclear"

    nh = len(click_rows) // 2
    d1, _ = _med_mad([r["d_ipi_ms"] for r in click_rows[:nh] if r["d_conf"] == "confident"])
    d2, _ = _med_mad([r["d_ipi_ms"] for r in click_rows[nh:] if r["d_conf"] == "confident"])
    e1, _ = _med_mad([r["e_ipi_ms"] for r in click_rows[:nh] if r["e_conf"] == "confident"])
    e2, _ = _med_mad([r["e_ipi_ms"] for r in click_rows[nh:] if r["e_conf"] == "confident"])
    echo_lags = [r["echo_lag_ms"] for r in click_rows if r.get("echo_lag_ms") is not None and math.isfinite(r["echo_lag_ms"])]
    dt_drift = max(1.0, float(np.ptp(echo_lags))) if len(echo_lags) >= 2 else 4.0
    t3794_nom = check_t3794_dual(d1, d2, e1, e2, z_h, dur_s, echo_ms, dt_drift, (h_lo, h_hi), stress=False)
    t3794_str = check_t3794_dual(d1, d2, e1, e2, z_h, dur_s, echo_ms, dt_drift, (h_lo, h_hi), stress=True)

    return {
        "n_clicks": len(click_rows),
        "n_d_conf": len(d_conf),
        "n_e_conf": len(e_conf),
        "n_click_dual": sum(1 for r in click_rows if r.get("click_dual") == 1),
        "d_med_ms": d_med,
        "d_mad_ms": d_mad,
        "e_med_ms": e_med,
        "e_mad_ms": e_mad,
        "d_span_ms": (max(d_conf) - min(d_conf)) if len(d_conf) >= 2 else None,
        "bimodal_call": int(bimodal),
        "seabed_iv_lo_ms": iv[0] if iv else None,
        "seabed_iv_hi_ms": iv[1] if iv else None,
        "seabed_shift": int(seabed_shift),
        "status": status,
        "d1_ms": d1, "d2_ms": d2, "e1_ms": e1, "e2_ms": e2,
        "dt_drift_ms": dt_drift,
        "t3794_nom_abstain": int(t3794_nom["abstain"]),
        "t3794_nom_union_excl": int(t3794_nom["union_same_half"]),
        "t3794_str_union_excl": int(t3794_str["union_same_half"]),
    }


def exchange_verdict(call_rows: list[dict]) -> dict:
    """Classify an exchange's caller count strictly from non-bimodal verified_dual calls passing T-3794."""
    elig = [
        c for c in call_rows
        if c["in_exchange"] == 1
        and c["status"] == "verified_dual"
        and c["bimodal_call"] == 0
        and c["t3794_nom_union_excl"] == 1
        and c["d_med_ms"] is not None
    ]
    if len(elig) < 2:
        return {"n_elig": len(elig), "span_ms": None, "verdict": "unresolved"}
    vals = [float(c["d_med_ms"]) for c in elig]
    span = max(vals) - min(vals)
    if span >= BIMODAL_DIFF_MS:
        verdict = "multi_caller"
    elif span <= MATCH_TOL_MS:
        verdict = "single_consistent"
    else:
        verdict = "unresolved"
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
