#!/usr/bin/env python3
"""Frozen Stage-A (30s broadband click screen) and Stage-B (full-file dual-viewpoint direct vs
surface-echo IPI extraction) pipeline for experiments/dual-viewpoint-ipi.

Every constant and rule matches experiments/dual-viewpoint-ipi/plan.md verbatim.
Requires: numpy, scipy, soundfile, and system `flac` binary for Stage-A partial stream decoding.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import csv
import hashlib
import math
import pathlib
import struct
import subprocess
import sys
import tempfile
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone

import numpy as np
import soundfile as sf
from scipy import signal
from scipy.ndimage import gaussian_filter1d, median_filter
from scipy.stats import poisson

# ---- Frozen constants (plan.md Rules 1-16) ----
STAGE_A_BYTES = 8_388_608          # 8 MiB HTTP Range GET
STAGE_A_DUR_S = 30.0               # exact 30.0 s truncated window in both oceans
STAGE_A_SNR_DB = 12.0              # 12 dB power SNR over window median
STAGE_A_MIN_DIST_S = 0.20          # 200 ms refractory so echoes do not inflate click count
STAGE_A_MIN_CLICKS = 10            # >= 10 sperm-like clicks in 30.0 s

CAP_PER_WEEK = {"Atlantic": 4, "Pacific": 5}

BLOCK_LEN_S = 300.0                # 5-minute continuous analysis block
MIN_BLOCK_S = 90.0                 # ignore shorter trailing continuous fragments
UTC_GAP_MAX_S = 2.0                # max gap between consecutive HARP raw sectors

CLICK_MIN_SNR_DB = 8.0             # companion-echo detection floor (power dB over 10 s median)
ANCHOR_MIN_SNR_DB = 13.0           # anchor-click SNR floor
CLICK_MIN_DIST_S = 0.028           # 28 ms refractory (skips P1/P2 up to 20 ms & 20m seabed bounce <=26.7 ms; keeps echoes >= 35 ms!)
BURST_SNR_DB = 11.0                # burst detector threshold (HARP 75s disk-write & feeding buzzes)
BURST_HALF_WIN_S = 0.25            # +/- 0.25 s window
BURST_MIN_COUNT = 7                # >= 7 clicks >= 11 dB in +/- 0.25 s -> burst
BURST_MASK_HALF_S = 0.30           # mask all clicks within +/- 0.30 s of burst center

DT_LO_S = 0.035                    # strictly above 2 * 20 m / 1500 m/s = 26.7 ms seabed ceiling
DT_HI_CAP_S = 1.500                # upper search cap (or 2*z_h/1480 - 0.050, whichever smaller)
SOUND_MAX_SURFACE_MS = 1480.0      # conservative sound speed for surface-echo ceiling
SEED_WIN_S = 40.0
SEED_STEP_S = 20.0
SLOPE_MAX = 0.0030                 # +/- 3.0 ms/s
SLOPE_STEP = 0.0002                # 0.2 ms/s
BIN_W_S = 0.001                    # 1.0 ms Hough delay bin
SEED_POISSON_MIN = 11.0            # -log10(p) >= 11
SEED_CHAIN_MAX = 0.25
GROW_GATE_S = 0.0015               # +/- 1.5 ms arrival-time tracking gate
GROW_GAP_MAX_S = 15.0              # max silence gap while growing a line
MIN_PAIRS = 30                     # >= 30 disjoint (direct, echo) pairs -> >= 15 per half
MIN_DUR_S = 30.0
ICI_MIN_S = 0.30
ICI_MAX_S = 2.50
FAST_GAP_S = 0.30
FAST_GAP_FRAC_MAX = 0.05           # single-whale purity (T-2788 rule; zero IPI used)
ICI_MULT_TOL = 0.05                # reject dt within 5% of 1x or 2x median ICI
TRACK_CHAIN_MAX = 0.20
ROUGH_HALF_WIN_S = 10.0
ROUGH_MAX_S = 0.0007               # 0.7 ms local-linear-detrended MAD
DEDUP_DT_MS = 10.0                 # keep longest track within 10 ms delay band in one 300 s block

IPI_PRE_S = 0.002                  # -2 ms before click peak
IPI_POST_S = 0.022                 # +22 ms after click peak (24 ms cut < 35 ms min echo delay!)
IPI_FADE_IN_S = 0.0008
IPI_FADE_OUT_S = 0.0015
IPI_LAG_LO_MS = 2.2                # covers females/juveniles (<4.3 ms) and large males up to 10 ms
IPI_LAG_HI_MS = 10.0
IPI_LAG_STEP_MS = 0.02
IPI_MED_WIN_MS = 4.0
IPI_SMOOTH_MS = 0.08
IPI_EXCL_MS = 0.35
IPI_BAND_PRIMARY = (1200.0, 10000.0)
IPI_BAND_ALT = (2000.0, 14000.0)
NOISE_SHIFT_S = -0.15

TRACK_FIELDS = [
    "ocean", "deployment", "iso_week", "date_utc", "file_name", "file_sha256",
    "block_idx", "block_utc", "track_idx", "z_h_m", "h_bot_m",
    "n_pairs", "dur_s", "med_ici_s", "fast_gap_frac",
    "dt_med_ms", "dt_drift_ms", "rough_ms",
    "snr_dir_med_db", "snr_echo_med_db", "dsnr_min_db", "dsnr_max_db", "dsnr_swing_db", "dsnr_sign_flip",
    "bot_shift_pred_ms",
    "d1_ipi_ms", "d1_q", "d1_p2_ratio",
    "e2_ipi_ms", "e2_q", "e2_p2_ratio",
    "e1_ipi_ms", "e1_q", "e1_p2_ratio",
    "d2_ipi_ms", "d2_q", "d2_p2_ratio",
    "d1_alt_ms", "d1_alt_q", "e2_alt_ms", "e2_alt_q",
    "e1_alt_ms", "e1_alt_q", "d2_alt_ms", "d2_alt_q",
    "noise_d1_ipi_ms", "noise_d1_q", "noise_e2_ipi_ms", "noise_e2_q",
    "noise_e1_ipi_ms", "noise_e1_q", "noise_d2_ipi_ms", "noise_d2_q",
]

# Precomputed cepstrum cache keyed by (sr, f_lo, f_hi)
_CEP_CACHE: dict[tuple[int, float, float], tuple[np.ndarray, int, np.ndarray, np.ndarray, np.ndarray, np.ndarray]] = {}


def _get_cep_tables(sr: int, f_lo: float, f_hi: float):
    key = (int(sr), float(f_lo), float(f_hi))
    if key in _CEP_CACHE:
        return _CEP_CACHE[key]
    n_pre = int(round(IPI_PRE_S * sr))
    n_post = int(round(IPI_POST_S * sr))
    n_win = n_pre + n_post
    taper = np.ones(n_win, dtype=np.float64)
    n_in = max(1, int(round(IPI_FADE_IN_S * sr)))
    n_out = max(1, int(round(IPI_FADE_OUT_S * sr)))
    taper[:n_in] = 0.5 - 0.5 * np.cos(np.pi * np.arange(n_in) / n_in)
    taper[-n_out:] = 0.5 + 0.5 * np.cos(np.pi * np.arange(n_out) / n_out)
    nfft = 1
    while nfft < n_win * 2:
        nfft *= 2
    nfft = max(nfft, 16384 if sr >= 150000 else 8192)
    F = np.fft.rfftfreq(nfft, 1.0 / sr)
    band = (F > f_lo) & (F < f_hi)
    lag = np.arange(1.0, 20.5 + 1e-9, IPI_LAG_STEP_MS)
    wave = (np.hanning(int(band.sum()))[:, None] * np.exp(2j * np.pi * F[band][:, None] * lag * 1e-3)).astype(np.complex128)
    _CEP_CACHE[key] = (taper, nfft, band, lag, wave, np.array([n_pre, n_post], dtype=int))
    return _CEP_CACHE[key]


def parse_harp_blocks(flac_path: pathlib.Path) -> list[tuple[float, float, str, int]]:
    """Parse XWAV 'harp' metadata block inside .x.flac into strictly continuous <= 300 s blocks."""
    raws = []
    with open(flac_path, "rb") as f:
        if f.read(4) == b"fLaC":
            while True:
                hdr = f.read(4)
                if len(hdr) < 4:
                    break
                is_last = bool(hdr[0] & 0x80)
                btype = hdr[0] & 0x7F
                blen = (hdr[1] << 16) | (hdr[2] << 8) | hdr[3]
                data = f.read(blen)
                if btype == 2 and b"harp" in data:
                    c = data[data.find(b"harp"):]
                    nraw = struct.unpack_from("<H", c, 44)[0]
                    cum_s = 0.0
                    for k in range(nraw):
                        off = 64 + 32 * k
                        if off + 32 > len(c):
                            break
                        yr, mo, dy, hr, mn, sc, ticks, _bl, blen_r, _wl, srate, _g = struct.unpack_from("<BBBBBBHIIIIB", c, off)
                        if srate <= 0:
                            continue
                        dur_s = blen_r / (2.0 * srate)
                        try:
                            dt_utc = datetime(2000 + yr, mo, dy, hr, mn, sc, min(ticks * 1000, 999999), tzinfo=timezone.utc)
                            u_ts = dt_utc.timestamp()
                        except ValueError:
                            u_ts = 0.0
                        raws.append((cum_s, cum_s + dur_s, u_ts, int(srate)))
                        cum_s += dur_s
                if is_last:
                    break
    info = sf.info(str(flac_path))
    if not raws:
        raws = [(0.0, float(info.duration), 0.0, int(info.samplerate))]

    cont = []
    s0, s1, u0, sr0 = raws[0]
    u_end = u0 + (s1 - s0)
    for r_s0, r_s1, r_u0, r_sr in raws[1:]:
        if r_sr == sr0 and (u0 == 0.0 or abs(r_u0 - u_end) <= UTC_GAP_MAX_S):
            s1 = r_s1
            u_end = r_u0 + (r_s1 - r_s0)
        else:
            cont.append((s0, s1, u0, sr0))
            s0, s1, u0, sr0 = r_s0, r_s1, r_u0, r_sr
            u_end = r_u0 + (r_s1 - r_s0)
    cont.append((s0, s1, u0, sr0))

    blocks = []
    max_dur = float(info.duration)
    for cs0, cs1, cu0, csr in cont:
        cs1 = min(cs1, max_dur)
        pos = cs0
        while cs1 - pos >= MIN_BLOCK_S:
            end = min(cs1, pos + BLOCK_LEN_S)
            iso = datetime.fromtimestamp(cu0 + (pos - cs0), tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ") if cu0 > 0 else "unknown"
            blocks.append((pos, end, iso, csr))
            pos = end
    return blocks


def detect_clicks(x: np.ndarray, sr: int) -> tuple[np.ndarray, np.ndarray]:
    """Bandpass click detection (2-14 kHz vs 25-60 kHz sperm-band ratio + HARP burst mask)."""
    sos_lo = signal.butter(4, [2000.0, 14000.0], btype="bandpass", fs=sr, output="sos")
    sos_hi = signal.butter(4, [25000.0, 60000.0], btype="bandpass", fs=sr, output="sos")
    xlo = signal.sosfiltfilt(sos_lo, x).astype(np.float32)
    xhi = signal.sosfiltfilt(sos_hi, x).astype(np.float32)

    win = max(1, int(round(0.001 * sr)))
    dec = max(1, int(round(sr / 20000.0)))  # 20 kHz (0.05 ms envelope grid)
    elo = np.convolve(xlo * xlo, np.ones(win, np.float32) / win, mode="same")[::dec]
    ehi = np.convolve(xhi * xhi, np.ones(win, np.float32) / win, mode="same")[::dec]
    sr_d = sr / float(dec)

    blk = int(round(10.0 * sr_d))
    min_dist = int(round(CLICK_MIN_DIST_S * sr_d))
    margin = int(round(0.025 * sr_d))
    hw = int(round(0.0015 * sr_d))
    thr_lin = 10.0 ** (CLICK_MIN_SNR_DB / 10.0)

    t_list, snr_list = [], []
    for b0 in range(0, len(elo), blk):
        seg = elo[b0 : b0 + blk]
        if len(seg) < 200:
            continue
        med = float(np.median(seg)) + 1e-24
        pks, _ = signal.find_peaks(seg, height=med * thr_lin, distance=min_dist)
        for p in pks:
            idx = b0 + p
            if idx < margin or idx >= len(elo) - margin:
                continue
            if float(np.max(elo[idx - hw : idx + hw + 1])) < float(np.max(ehi[idx - hw : idx + hw + 1])):
                continue
            t_list.append(idx / sr_d)
            snr_list.append(10.0 * math.log10((float(elo[idx]) + 1e-24) / med))

    t = np.array(t_list, dtype=np.float64)
    snr = np.array(snr_list, dtype=np.float64)
    if len(t) > 0:
        t_hi = t[snr >= BURST_SNR_DB]
        if len(t_hi) >= BURST_MIN_COUNT:
            l = np.searchsorted(t_hi, t_hi - BURST_HALF_WIN_S)
            r = np.searchsorted(t_hi, t_hi + BURST_HALF_WIN_S)
            burst_t = t_hi[(r - l) >= BURST_MIN_COUNT]
            if len(burst_t) > 0:
                bl = np.searchsorted(burst_t, t - BURST_MASK_HALF_S)
                br = np.searchsorted(burst_t, t + BURST_MASK_HALF_S)
                keep = (br - bl) == 0
                t, snr = t[keep], snr[keep]
    return t, snr


def local_linear_roughness(T: np.ndarray, D: np.ndarray) -> float:
    res = []
    for a in T:
        m = np.abs(T - a) <= ROUGH_HALF_WIN_S
        cnt = int(m.sum())
        if cnt >= 4 and float(np.ptp(T[m])) > 1.0:
            p = np.polyfit(T[m] - a, D[m], 1)
            res.append(float(np.median(np.abs(D[m] - np.polyval(p, T[m] - a)))))
        elif cnt >= 2:
            res.append(float(np.median(np.abs(D[m] - np.median(D[m])))))
    return float(np.median(res)) if res else 999.0


def _fast_bg41(h2: np.ndarray) -> np.ndarray:
    """Exact same background estimate as (convolve(h2, ones(41), 'same') - convolve(h2, ones(5), 'same')) / 36."""
    n = len(h2)
    cs = np.empty(n + 1, dtype=np.float64)
    cs[0] = 0.0
    np.cumsum(h2, out=cs[1:])
    idx = np.arange(n)
    s41 = cs[np.minimum(n, idx + 21)] - cs[np.maximum(0, idx - 20)]
    s5 = cs[np.minimum(n, idx + 3)] - cs[np.maximum(0, idx - 2)]
    return np.maximum((s41 - s5) / 36.0, 0.05)


def find_echo_tracks(t: np.ndarray, snr: np.ndarray, seg_dur: float, z_h: float) -> list[dict]:
    """Pure arrival-time direct-to-surface-echo tracker (ZERO IPI used!)."""
    if len(t) < MIN_PAIRS:
        return []
    dt_lo = DT_LO_S
    dt_hi = min(DT_HI_CAP_S, 2.0 * z_h / SOUND_MAX_SURFACE_MS - 0.050)
    if dt_hi <= dt_lo + 0.020:
        return []
    slopes = np.arange(-SLOPE_MAX, SLOPE_MAX + 1e-9, SLOPE_STEP)
    nbins = int(round((dt_hi - dt_lo) / BIN_W_S)) + 2

    seeds = []
    for t0 in np.arange(0.0, max(1.0, seg_dur - (SEED_WIN_S - 5.0)), SEED_STEP_S):
        idx = np.flatnonzero((t >= t0) & (t < t0 + SEED_WIN_S) & (snr >= ANCHOR_MIN_SNR_DB))
        if len(idx) < 10:
            continue
        if len(idx) > 250:
            idx = np.sort(idx[np.argsort(-snr[idx])[:250]])
        for sign in (1, -1):
            I, J = [], []
            for i in idx:
                if sign > 0:
                    l = np.searchsorted(t, t[i] + dt_lo)
                    r = np.searchsorted(t, t[i] + dt_hi)
                else:
                    l = np.searchsorted(t, t[i] - dt_hi)
                    r = np.searchsorted(t, t[i] - dt_lo)
                if r > l:
                    I.extend([i] * (r - l))
                    J.extend(range(l, r))
            if len(I) < 8:
                continue
            I_a = np.array(I, dtype=int)
            J_a = np.array(J, dtype=int)
            D_i = I_a if sign > 0 else J_a
            E_j = J_a if sign > 0 else I_a
            tau = t[E_j] - t[D_i]
            u = t[D_i] - (t0 + SEED_WIN_S / 2.0)
            best = (0.0, 0.0, 0.0, 0)
            for s in slopes:
                b = ((tau - s * u - dt_lo) / BIN_W_S).astype(int)
                m = (b >= 0) & (b < nbins)
                h = np.bincount(b[m], minlength=nbins)
                h2 = h[:-1] + h[1:]
                if int(h2.max()) < 8:
                    continue
                bg = _fast_bg41(h2)
                mm = h2 >= 8
                v = np.zeros_like(h2, dtype=np.float64)
                v[mm] = np.minimum(-poisson.logsf(h2[mm] - 1, bg[mm]) / math.log(10.0), 300.0)
                k = int(v.argmax())
                if v[k] > best[0]:
                    best = (float(v[k]), float(s), dt_lo + (k + 1) * BIN_W_S, int(h2[k]))
            v, s, d0, _cnt = best
            if v < SEED_POISSON_MIN:
                continue
            hit = np.abs(tau - (d0 + s * u)) <= 0.0018
            ti_h, tj_h = t[D_i[hit]], t[E_j[hit]]
            chained = sum(
                1 for a, b_t in zip(ti_h, tj_h)
                if (np.searchsorted(t, b_t + d0 - 0.0025) < np.searchsorted(t, b_t + d0 + 0.0025))
                or (np.searchsorted(t, a - d0 - 0.0025) < np.searchsorted(t, a - d0 + 0.0025))
            )
            if chained / max(len(ti_h), 1) <= SEED_CHAIN_MAX:
                seeds.append((v, t0 + SEED_WIN_S / 2.0, d0, s))

    seeds.sort(reverse=True)
    used_clicks: set[int] = set()
    raw_tracks = []
    for _v, t_mid, d0, s0 in seeds:
        got: dict[int, int] = {}
        for i in np.flatnonzero((t >= t_mid - SEED_WIN_S / 2.0) & (t < t_mid + SEED_WIN_S / 2.0)):
            if int(i) in used_clicks:
                continue
            pred = d0 + s0 * (t[i] - t_mid)
            if pred < dt_lo or pred > dt_hi:
                continue
            l = np.searchsorted(t, t[i] + pred - GROW_GATE_S)
            r = np.searchsorted(t, t[i] + pred + GROW_GATE_S)
            cands = [j for j in range(l, r) if j != int(i) and j not in used_clicks and max(snr[i], snr[j]) >= ANCHOR_MIN_SNR_DB]
            if cands:
                j = min(cands, key=lambda c: abs((t[c] - t[i]) - pred))
                got[int(i)] = int(j)
        if len(got) < 10:
            continue
        for way in (1, -1):
            K = sorted(got.keys())
            pts = [(t[i], t[got[i]] - t[i]) for i in K]
            if way < 0:
                pts = pts[::-1]
            edge = pts[-1][0]
            cand_i = np.flatnonzero(t > edge) if way > 0 else np.flatnonzero(t < edge)[::-1]
            for i_np in cand_i:
                i = int(i_np)
                if i in used_clicks or i in got:
                    continue
                if abs(t[i] - pts[-1][0]) > GROW_GAP_MAX_S:
                    break
                u = np.array([p for p in pts[-40:] if abs(p[0] - pts[-1][0]) <= GROW_GAP_MAX_S])
                if len(u) < 5:
                    break
                dx = u[:, 0] - u[-1, 0]
                sl = float(np.clip(np.polyfit(dx, u[:, 1], 1)[0], -0.004, 0.004)) if float(np.ptp(dx)) > 2.0 else 0.0
                intercept = float(np.median(u[:, 1] - sl * dx))
                pred = intercept + sl * (t[i] - u[-1, 0])
                if pred < dt_lo or pred > dt_hi:
                    continue
                l = np.searchsorted(t, t[i] + pred - GROW_GATE_S)
                r = np.searchsorted(t, t[i] + pred + GROW_GATE_S)
                cands = [j for j in range(l, r) if j != i and j not in used_clicks and j not in got and max(snr[i], snr[j]) >= ANCHOR_MIN_SNR_DB]
                if cands:
                    j = min(cands, key=lambda c: abs((t[c] - t[i]) - pred))
                    got[i] = int(j)
                    pts.append((t[i], t[j] - t[i]))
        di_raw = sorted(got.keys())
        di_clean, ei_clean, seen_d, seen_e = [], [], set(), set()
        for i in di_raw:
            j = got[i]
            if i not in seen_e and j not in seen_d and j not in seen_e:
                di_clean.append(i)
                ei_clean.append(j)
                seen_d.add(i)
                seen_e.add(j)
        if len(di_clean) < MIN_PAIRS:
            continue
        di = np.array(di_clean, dtype=int)
        ei = np.array(ei_clean, dtype=int)
        T = t[di]
        D = t[ei] - t[di]
        dur = float(T[-1] - T[0])
        if dur < MIN_DUR_S:
            continue
        gaps = np.diff(T)
        med_ici = float(np.median(gaps))
        if not (ICI_MIN_S <= med_ici <= ICI_MAX_S):
            continue
        fast_frac = float(np.mean(gaps < FAST_GAP_S))
        if fast_frac >= FAST_GAP_FRAC_MAX:
            continue
        dt_med = float(np.median(D))
        if any(abs(dt_med - k * med_ici) <= ICI_MULT_TOL * med_ici for k in (1, 2)):
            continue
        tr_chained = sum(
            1 for a, b_t, d_v in zip(T, t[ei], D)
            if (np.searchsorted(t, b_t + d_v - 0.0025) < np.searchsorted(t, b_t + d_v + 0.0025))
            or (np.searchsorted(t, a - d_v - 0.0025) < np.searchsorted(t, a - d_v + 0.0025))
        )
        if tr_chained / len(T) > TRACK_CHAIN_MAX:
            continue
        rough = local_linear_roughness(T, D)
        if rough > ROUGH_MAX_S:
            continue
        used_clicks |= set(di.tolist()) | set(ei.tolist())
        dsnr = snr[di] - snr[ei]
        dsnr_sm = median_filter(dsnr, size=5)
        dt_sm = median_filter(D, size=5)
        raw_tracks.append({
            "di": di,
            "ei": ei,
            "n_pairs": int(len(di)),
            "dur_s": dur,
            "med_ici_s": med_ici,
            "fast_gap_frac": fast_frac,
            "dt_med_ms": dt_med * 1000.0,
            "dt_drift_ms": float(np.ptp(dt_sm) * 1000.0),
            "rough_ms": rough * 1000.0,
            "snr_dir_med_db": float(np.median(snr[di])),
            "snr_echo_med_db": float(np.median(snr[ei])),
            "dsnr_min_db": float(dsnr_sm.min()),
            "dsnr_max_db": float(dsnr_sm.max()),
            "dsnr_swing_db": float(np.ptp(dsnr_sm)),
            "dsnr_sign_flip": int(float(dsnr_sm.min()) < 0.0 and float(dsnr_sm.max()) > 0.0),
        })

    # Within-block deduplication: if two fragments lie within DEDUP_DT_MS, keep only the longer one (zero IPI used)
    raw_tracks.sort(key=lambda r: (-r["n_pairs"], r["dt_med_ms"]))
    kept = []
    for tr in raw_tracks:
        if all(abs(tr["dt_med_ms"] - o["dt_med_ms"]) > DEDUP_DT_MS for o in kept):
            kept.append(tr)
    return kept


def coherent_ipi(times_s: np.ndarray, x_seg: np.ndarray, sr: int, band_hz: tuple[float, float] = IPI_BAND_PRIMARY) -> tuple[float, float, float]:
    """Coherent complex cepstrum IPI estimator (T-2686 voices.py style), plus 2*IPI (P2) ratio."""
    taper, nfft, band, lag, wave, bounds = _get_cep_tables(sr, band_hz[0], band_hz[1])
    n_pre, n_post = int(bounds[0]), int(bounds[1])
    cuts = []
    n_x = len(x_seg)
    for tc in times_s:
        idx = int(round(float(tc) * sr))
        if idx - n_pre < 0 or idx + n_post >= n_x:
            continue
        seg = x_seg[idx - n_pre : idx + n_post].astype(np.float64)
        seg -= float(np.mean(seg))
        cuts.append(seg)
    if len(cuts) < 10:
        return float("nan"), 0.0, float("nan")
    arr = np.asarray(cuts, dtype=np.float64) * taper
    spec = np.log(np.abs(np.fft.rfft(arr, nfft, axis=1)[:, band]) ** 2 + 1e-18)
    z = (spec - spec.mean(axis=1, keepdims=True)) @ wave
    z /= np.sqrt((np.abs(z) ** 2).mean(axis=1, keepdims=True)) + 1e-18
    z *= np.minimum(1.0, 2.0 / np.maximum(np.abs(z), 1e-18))
    h = np.abs(z.sum(axis=0)) ** 2 / float(len(z))
    h_norm = h / np.maximum(median_filter(h, round(IPI_MED_WIN_MS / IPI_LAG_STEP_MS) + 1), 1.0)
    q = gaussian_filter1d(h_norm, IPI_SMOOTH_MS / IPI_LAG_STEP_MS)

    in_r = (lag >= IPI_LAG_LO_MS) & (lag <= IPI_LAG_HI_MS)
    l_r, q_r = lag[in_r], q[in_r]
    k = int(np.argmax(q_r))
    ipi = float(l_r[k])
    pk = float(q_r[k])
    # Exclude fundamental peak and its own higher harmonics (2*IPI, 3*IPI) when measuring rival peak height;
    # never exclude IPI/2 so a harmonic mispick is still penalized by the true fundamental!
    far = (
        (np.abs(l_r - ipi) > IPI_EXCL_MS)
        & (np.abs(l_r - 2.0 * ipi) > 0.45)
        & (np.abs(l_r - 3.0 * ipi) > 0.55)
    )
    nxt = float(q_r[far].max()) if np.any(far) else 1.0
    qual = pk / max(nxt, 3.0)

    # P2 third-pulse harmonic check at 2*IPI relative to baseline median of q_r
    p2_mask = np.abs(lag - 2.0 * ipi) <= 0.25
    q_med = max(float(np.median(q_r)), 0.1)
    p2_ratio = float(q[p2_mask].max() / q_med) if (2.0 * ipi <= 20.0 and np.any(p2_mask)) else float("nan")
    return ipi, qual, p2_ratio


def analyze_block(
    x: np.ndarray, sr: int, z_h: float, h_bot: float,
    meta: dict, block_idx: int, block_utc: str,
) -> list[dict]:
    """Run full frozen extraction on one continuous <= 300 s audio block."""
    dur_s = len(x) / float(sr)
    t, snr = detect_clicks(x, sr)
    tracks = find_echo_tracks(t, snr, dur_s, z_h)
    rows = []
    for ti, tr in enumerate(tracks):
        di, ei = tr["di"], tr["ei"]
        nh = len(di) // 2
        td1, td2 = t[di[:nh]], t[di[nh:]]
        te1, te2 = t[ei[:nh]], t[ei[nh:]]

        d1_i, d1_q, d1_p2 = coherent_ipi(td1, x, sr, IPI_BAND_PRIMARY)
        e2_i, e2_q, e2_p2 = coherent_ipi(te2, x, sr, IPI_BAND_PRIMARY)
        e1_i, e1_q, e1_p2 = coherent_ipi(te1, x, sr, IPI_BAND_PRIMARY)
        d2_i, d2_q, d2_p2 = coherent_ipi(td2, x, sr, IPI_BAND_PRIMARY)

        d1_ai, d1_aq, _ = coherent_ipi(td1, x, sr, IPI_BAND_ALT)
        e2_ai, e2_aq, _ = coherent_ipi(te2, x, sr, IPI_BAND_ALT)
        e1_ai, e1_aq, _ = coherent_ipi(te1, x, sr, IPI_BAND_ALT)
        d2_ai, d2_aq, _ = coherent_ipi(td2, x, sr, IPI_BAND_ALT)

        nd1_i, nd1_q, _ = coherent_ipi(td1 + NOISE_SHIFT_S, x, sr, IPI_BAND_PRIMARY)
        ne2_i, ne2_q, _ = coherent_ipi(te2 + NOISE_SHIFT_S, x, sr, IPI_BAND_PRIMARY)
        ne1_i, ne1_q, _ = coherent_ipi(te1 + NOISE_SHIFT_S, x, sr, IPI_BAND_PRIMARY)
        nd2_i, nd2_q, _ = coherent_ipi(td2 + NOISE_SHIFT_S, x, sr, IPI_BAND_PRIMARY)

        bot_shift = (2.0 * h_bot / z_h) * tr["dt_med_ms"]
        rows.append({
            **meta,
            "block_idx": block_idx,
            "block_utc": block_utc,
            "track_idx": ti,
            "z_h_m": round(z_h, 1),
            "h_bot_m": round(h_bot, 1),
            "n_pairs": tr["n_pairs"],
            "dur_s": round(tr["dur_s"], 2),
            "med_ici_s": round(tr["med_ici_s"], 3),
            "fast_gap_frac": round(tr["fast_gap_frac"], 4),
            "dt_med_ms": round(tr["dt_med_ms"], 2),
            "dt_drift_ms": round(tr["dt_drift_ms"], 2),
            "rough_ms": round(tr["rough_ms"], 3),
            "snr_dir_med_db": round(tr["snr_dir_med_db"], 2),
            "snr_echo_med_db": round(tr["snr_echo_med_db"], 2),
            "dsnr_min_db": round(tr["dsnr_min_db"], 2),
            "dsnr_max_db": round(tr["dsnr_max_db"], 2),
            "dsnr_swing_db": round(tr["dsnr_swing_db"], 2),
            "dsnr_sign_flip": tr["dsnr_sign_flip"],
            "bot_shift_pred_ms": round(bot_shift, 3),
            "d1_ipi_ms": round(d1_i, 3) if not math.isnan(d1_i) else "",
            "d1_q": round(d1_q, 3),
            "d1_p2_ratio": round(d1_p2, 3) if not math.isnan(d1_p2) else "",
            "e2_ipi_ms": round(e2_i, 3) if not math.isnan(e2_i) else "",
            "e2_q": round(e2_q, 3),
            "e2_p2_ratio": round(e2_p2, 3) if not math.isnan(e2_p2) else "",
            "e1_ipi_ms": round(e1_i, 3) if not math.isnan(e1_i) else "",
            "e1_q": round(e1_q, 3),
            "e1_p2_ratio": round(e1_p2, 3) if not math.isnan(e1_p2) else "",
            "d2_ipi_ms": round(d2_i, 3) if not math.isnan(d2_i) else "",
            "d2_q": round(d2_q, 3),
            "d2_p2_ratio": round(d2_p2, 3) if not math.isnan(d2_p2) else "",
            "d1_alt_ms": round(d1_ai, 3) if not math.isnan(d1_ai) else "",
            "d1_alt_q": round(d1_aq, 3),
            "e2_alt_ms": round(e2_ai, 3) if not math.isnan(e2_ai) else "",
            "e2_alt_q": round(e2_aq, 3),
            "e1_alt_ms": round(e1_ai, 3) if not math.isnan(e1_ai) else "",
            "e1_alt_q": round(e1_aq, 3),
            "d2_alt_ms": round(d2_ai, 3) if not math.isnan(d2_ai) else "",
            "d2_alt_q": round(d2_aq, 3),
            "noise_d1_ipi_ms": round(nd1_i, 3) if not math.isnan(nd1_i) else "",
            "noise_d1_q": round(nd1_q, 3),
            "noise_e2_ipi_ms": round(ne2_i, 3) if not math.isnan(ne2_i) else "",
            "noise_e2_q": round(ne2_q, 3),
            "noise_e1_ipi_ms": round(ne1_i, 3) if not math.isnan(ne1_i) else "",
            "noise_e1_q": round(ne1_q, 3),
            "noise_d2_ipi_ms": round(nd2_i, 3) if not math.isnan(nd2_i) else "",
            "noise_d2_q": round(nd2_q, 3),
        })
    return rows


def process_local_flac(
    flac_path: pathlib.Path, ocean: str, deployment: str, iso_week: str, date_utc: str,
    z_h: float, h_bot: float, sha256_hex: str,
) -> tuple[list[dict], int]:
    """Process all continuous <= 300 s blocks of a local .x.flac file."""
    blocks = parse_harp_blocks(flac_path)
    meta = {
        "ocean": ocean,
        "deployment": deployment,
        "iso_week": iso_week,
        "date_utc": date_utc,
        "file_name": flac_path.name,
        "file_sha256": sha256_hex,
    }
    all_rows = []
    for bi, (s0, s1, iso, sr) in enumerate(blocks):
        x, sr_r = sf.read(str(flac_path), start=int(round(s0 * sr)), stop=int(round(s1 * sr)), dtype="float32")
        if x.ndim > 1:
            x = x[:, 0]
        if len(x) < int(MIN_BLOCK_S * sr_r):
            continue
        all_rows.extend(analyze_block(x, int(sr_r), z_h, h_bot, meta, bi, iso))
    return all_rows, len(blocks)


def stage_a_screen_one(row: dict) -> dict:
    """Stage A: 8 MiB HTTP Range GET -> decode first 30.0 s -> burst-masked broadband sperm-click count."""
    obj = row["gcs_object"]
    url = "https://storage.googleapis.com/noaa-passive-bioacoustic/" + urllib.parse.quote(obj)
    req = urllib.request.Request(url, headers={"User-Agent": "whales2human-dual-viewpoint/1.0", "Range": f"bytes=0-{STAGE_A_BYTES - 1}"})
    blob = b""
    err = ""
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                blob = resp.read()
            err = ""
            break
        except Exception as exc:
            err = str(exc)
            time.sleep(1.5 * (attempt + 1))
    if not blob:
        return {**row, "screen_dur_s": 0.0, "screen_sw_clicks": 0, "screen_pass": 0, "screen_err": err}

    proc = subprocess.run(
        ["flac", "-d", "-F", "-s", "--stdout", "--force-raw-format", "--endian=little", "--sign=signed", "-"],
        input=blob, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
    )
    pcm = np.frombuffer(proc.stdout, dtype=np.int16).astype(np.float32) / 32768.0
    sr = 200000
    n_cap = int(STAGE_A_DUR_S * sr)
    if len(pcm) > n_cap:
        pcm = pcm[:n_cap]
    dur = len(pcm) / float(sr)
    if dur < 15.0:
        return {**row, "screen_dur_s": round(dur, 2), "screen_sw_clicks": 0, "screen_pass": 0, "screen_err": "short_decode"}

    # Burst mask first using 15 ms spacing at 11 dB so HARP 75s disk-write never triggers Stage A!
    sos_lo = signal.butter(4, [2000.0, 14000.0], btype="bandpass", fs=sr, output="sos")
    sos_hi = signal.butter(4, [25000.0, 60000.0], btype="bandpass", fs=sr, output="sos")
    xlo = signal.sosfiltfilt(sos_lo, pcm).astype(np.float32)
    xhi = signal.sosfiltfilt(sos_hi, pcm).astype(np.float32)
    win = int(0.001 * sr)
    elo = np.convolve(xlo * xlo, np.ones(win, np.float32) / win, mode="same")[::20]  # 10 kHz
    ehi = np.convolve(xhi * xhi, np.ones(win, np.float32) / win, mode="same")[::20]
    sr_d = sr / 20.0
    med = float(np.median(elo)) + 1e-24

    # Detect bursts on fine grid
    p_fine, _ = signal.find_peaks(elo, height=med * (10.0 ** (BURST_SNR_DB / 10.0)), distance=int(0.015 * sr_d))
    t_fine = p_fine / sr_d
    burst_t = np.array([], dtype=np.float64)
    if len(t_fine) >= BURST_MIN_COUNT:
        l = np.searchsorted(t_fine, t_fine - BURST_HALF_WIN_S)
        r = np.searchsorted(t_fine, t_fine + BURST_HALF_WIN_S)
        burst_t = t_fine[(r - l) >= BURST_MIN_COUNT]

    # Count sperm-like clicks on 200 ms refractory grid (>= 12 dB, E_lo > E_hi, outside bursts)
    pks, _ = signal.find_peaks(elo, height=med * (10.0 ** (STAGE_A_SNR_DB / 10.0)), distance=int(STAGE_A_MIN_DIST_S * sr_d))
    hw = int(0.0015 * sr_d)
    sw_cnt = 0
    for p in pks:
        if p < hw or p >= len(elo) - hw:
            continue
        tp = p / sr_d
        if len(burst_t) > 0 and (np.searchsorted(burst_t, tp + BURST_MASK_HALF_S) > np.searchsorted(burst_t, tp - BURST_MASK_HALF_S)):
            continue
        if float(np.max(elo[p - hw : p + hw + 1])) > float(np.max(ehi[p - hw : p + hw + 1])):
            sw_cnt += 1
    passed = int(sw_cnt >= STAGE_A_MIN_CLICKS)
    return {**row, "screen_dur_s": round(dur, 2), "screen_sw_clicks": sw_cnt, "screen_pass": passed, "screen_err": ""}


def download_and_hash(obj_name: str, dst: pathlib.Path) -> tuple[str, int]:
    url = "https://storage.googleapis.com/noaa-passive-bioacoustic/" + urllib.parse.quote(obj_name)
    req = urllib.request.Request(url, headers={"User-Agent": "whales2human-dual-viewpoint/1.0"})
    for attempt in range(3):
        h = hashlib.sha256()
        nbytes = 0
        try:
            with urllib.request.urlopen(req, timeout=180) as resp, open(dst, "wb") as f:
                while True:
                    chunk = resp.read(1 << 20)
                    if not chunk:
                        break
                    f.write(chunk)
                    h.update(chunk)
                    nbytes += len(chunk)
            return h.hexdigest(), nbytes
        except Exception:
            if attempt == 2:
                raise
            time.sleep(2.0 * (attempt + 1))
    raise RuntimeError("unreachable")


def _stage_b_worker(task: tuple[dict, str]) -> tuple[dict, list[dict]]:
    row, tmp_dir = task
    fname = row["gcs_object"].split("/")[-1]
    dst = pathlib.Path(tmp_dir) / fname
    t0 = time.time()
    try:
        sha, nbytes = download_and_hash(row["gcs_object"], dst)
        tracks, n_blocks = process_local_flac(
            dst, row["ocean"], row["deployment"], row["iso_week"], row["date_utc"],
            float(row["z_h_m"]), float(row["h_bot_m"]), sha,
        )
        proc_row = {
            "ocean": row["ocean"],
            "deployment": row["deployment"],
            "iso_week": row["iso_week"],
            "date_utc": row["date_utc"],
            "file_name": fname,
            "gcs_object": row["gcs_object"],
            "size_bytes": nbytes,
            "gcs_md5": row["gcs_md5"],
            "file_sha256": sha,
            "n_blocks": n_blocks,
            "n_tracks": len(tracks),
            "elapsed_s": round(time.time() - t0, 1),
            "error": "",
        }
        return proc_row, tracks
    except Exception as exc:
        proc_row = {
            "ocean": row["ocean"],
            "deployment": row["deployment"],
            "iso_week": row["iso_week"],
            "date_utc": row["date_utc"],
            "file_name": fname,
            "gcs_object": row["gcs_object"],
            "size_bytes": 0,
            "gcs_md5": row["gcs_md5"],
            "file_sha256": "",
            "n_blocks": 0,
            "n_tracks": 0,
            "elapsed_s": round(time.time() - t0, 1),
            "error": str(exc),
        }
        return proc_row, []
    finally:
        if dst.exists():
            dst.unlink()


def main():
    ap = argparse.ArgumentParser(description="Dual-viewpoint IPI frozen pipeline (Stage A + Stage B)")
    ap.add_argument("--schedule", type=pathlib.Path, help="Frozen schedule.tsv for blind GCS run")
    ap.add_argument("--out-dir", type=pathlib.Path, required=True, help="Output directory for screen.tsv, processed.tsv, tracks.tsv")
    ap.add_argument("--screen-workers", type=int, default=16, help="Threads for Stage-A HTTP Range screening")
    ap.add_argument("--proc-workers", type=int, default=4, help="Processes for Stage-B download + DSP")
    ap.add_argument("--cap-atlantic", type=int, default=CAP_PER_WEEK["Atlantic"], help="Max Stage-B files per Atlantic ISO week")
    ap.add_argument("--cap-pacific", type=int, default=CAP_PER_WEEK["Pacific"], help="Max Stage-B files per Pacific ISO week")
    ap.add_argument("--skip-stage-a", action="store_true", help="Reuse existing screen.tsv in out-dir and run Stage B")
    ap.add_argument("--local-manifest", type=pathlib.Path, help="Optional local TSV (ocean,deployment,iso_week,date_utc,local_path,z_h_m,h_bot_m) for DEV or replay")
    args = ap.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)

    if args.local_manifest:
        tracks_out = args.out_dir / "tracks.tsv"
        all_tracks = []
        with open(args.local_manifest) as f:
            for row in csv.DictReader(f, delimiter="\t"):
                fp = pathlib.Path(row["local_path"])
                h = hashlib.sha256()
                with open(fp, "rb") as bf:
                    for ch in iter(lambda: bf.read(1 << 20), b""):
                        h.update(ch)
                tr, nb = process_local_flac(
                    fp, row["ocean"], row["deployment"], row["iso_week"], row["date_utc"],
                    float(row["z_h_m"]), float(row["h_bot_m"]), h.hexdigest(),
                )
                all_tracks.extend(tr)
                print(f"[local] {fp.name}: {nb} blocks -> {len(tr)} tracks", flush=True)
        with open(tracks_out, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=TRACK_FIELDS, delimiter="\t")
            w.writeheader()
            w.writerows(all_tracks)
        print(f"Wrote {len(all_tracks)} tracks to {tracks_out}")
        return

    assert args.schedule is not None, "--schedule required unless --local-manifest is set"
    screen_path = args.out_dir / "screen.tsv"
    proc_path = args.out_dir / "processed.tsv"
    tracks_path = args.out_dir / "tracks.tsv"

    if not args.skip_stage_a:
        with open(args.schedule) as f:
            sched = list(csv.DictReader(f, delimiter="\t"))
        print(f"[Stage A] Screening {len(sched)} scheduled blind files ({args.screen_workers} threads)...", flush=True)
        t0 = time.time()
        screen_rows = []
        done = 0
        hits = 0
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.screen_workers) as ex:
            for res in ex.map(stage_a_screen_one, sched):
                screen_rows.append(res)
                done += 1
                if res["screen_pass"]:
                    hits += 1
                if done % 100 == 0 or done == len(sched):
                    print(f"  Stage A progress: {done}/{len(sched)} screened, {hits} hits ({time.time() - t0:.1f}s)", flush=True)
        s_fields = list(sched[0].keys()) + ["screen_dur_s", "screen_sw_clicks", "screen_pass", "screen_err"]
        with open(screen_path, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=s_fields, delimiter="\t")
            w.writeheader()
            w.writerows(screen_rows)
        print(f"[Stage A] Done: {hits}/{len(sched)} passed -> {screen_path}", flush=True)
    else:
        with open(screen_path) as f:
            screen_rows = list(csv.DictReader(f, delimiter="\t"))

    # Select up to cap_by_ocean[ocean] Stage-A hits per (ocean, iso_week) in deterministic chronological order
    cap_by_ocean = {"Atlantic": args.cap_atlantic, "Pacific": args.cap_pacific}
    by_ow: dict[tuple[str, str], list[dict]] = {}
    for r in screen_rows:
        if int(r["screen_pass"]) == 1:
            by_ow.setdefault((r["ocean"], r["iso_week"]), []).append(r)
    selected = []
    for (oc, wk), grp in sorted(by_ow.items()):
        grp.sort(key=lambda r: (r["date_utc"], r["gcs_object"].split("/")[-1], r["deployment"]))
        selected.extend(grp[: cap_by_ocean[oc]])
    print(f"[Stage B] Selected {len(selected)} files across {len(by_ow)} active ocean-weeks (Atlantic cap={cap_by_ocean['Atlantic']}/wk, Pacific cap={cap_by_ocean['Pacific']}/wk)", flush=True)

    # Resume support if processed.tsv already exists
    done_objs: set[str] = set()
    proc_rows: list[dict] = []
    all_tracks: list[dict] = []
    if proc_path.exists() and tracks_path.exists():
        with open(proc_path) as f:
            for r in csv.DictReader(f, delimiter="\t"):
                if not r.get("error"):
                    done_objs.add(r["gcs_object"])
                    proc_rows.append(r)
        with open(tracks_path) as f:
            for r in csv.DictReader(f, delimiter="\t"):
                all_tracks.append(r)
        print(f"[Stage B] Resuming: {len(done_objs)} files already complete, {len(all_tracks)} tracks loaded", flush=True)

    todo = [r for r in selected if r["gcs_object"] not in done_objs]
    p_fields = ["ocean", "deployment", "iso_week", "date_utc", "file_name", "gcs_object", "size_bytes", "gcs_md5", "file_sha256", "n_blocks", "n_tracks", "elapsed_s", "error"]
    t0_b = time.time()
    with tempfile.TemporaryDirectory(prefix="w2h_dv_") as tmp_dir:
        with concurrent.futures.ProcessPoolExecutor(max_workers=args.proc_workers) as ex:
            tasks = [(r, tmp_dir) for r in todo]
            for idx_done, (pr, trs) in enumerate(ex.map(_stage_b_worker, tasks), 1):
                proc_rows.append(pr)
                all_tracks.extend(trs)
                print(f"  [Stage B {idx_done}/{len(todo)}] {pr['ocean']:8s} {pr['iso_week']} {pr['file_name']} -> {pr['n_tracks']} tracks ({pr['elapsed_s']}s) {pr['error']}", flush=True)
                # Checkpoint after every 5 files so zero work is ever lost
                if idx_done % 5 == 0 or idx_done == len(todo):
                    with open(proc_path, "w", newline="") as f:
                        w = csv.DictWriter(f, fieldnames=p_fields, delimiter="\t")
                        w.writeheader()
                        w.writerows(proc_rows)
                    with open(tracks_path, "w", newline="") as f:
                        w = csv.DictWriter(f, fieldnames=TRACK_FIELDS, delimiter="\t")
                        w.writeheader()
                        w.writerows(all_tracks)
    print(f"[Stage B] Complete in {time.time() - t0_b:.1f}s: {len(proc_rows)} files, {len(all_tracks)} tracks -> {tracks_path}", flush=True)


if __name__ == "__main__":
    main()
