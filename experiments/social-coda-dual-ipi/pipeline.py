#!/usr/bin/env python3
"""Frozen T04 (Track B.2) pipeline: Stage-A 30s social-coda Range screen, Stage-B coda+echo tracker,
4-disjoint-half cepstrum with seabed-bounce shift probe, and Stratum C T-2994 exchange extractor.

Every constant matches plan.md verbatim. Requires numpy, scipy, soundfile, and system `flac`.
"""
from __future__ import annotations

import argparse
import base64
import concurrent.futures
import csv
import gzip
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

# ---- Frozen constants (plan.md Section 3) ----
BUCKET_PUB = "https://storage.googleapis.com/noaa-passive-bioacoustic/"
STAGE_A_BYTES = 8_388_608
STAGE_A_DUR_S = 30.0
STAGE_A_MIN_DUR_S = 15.0
STAGE_A_SNR_DB = 12.0
STAGE_A_MIN_DIST_S = 0.024
STAGE_A_MIN_CLICKS = 10
STAGE_A_FAST_LO_S = 0.030
STAGE_A_FAST_HI_S = 0.250
STAGE_A_FAST_MIN = 8
STAGE_A_MAX_ERR_FRAC = 0.05

MAX_STAGE_B_PER_STRATUM = 60
MAX_STAGE_B_PER_DEPLOY = 6

BLOCK_LEN_S = 300.0
MIN_BLOCK_S = 30.0
HARP_REST_TOL_S = 0.05
ENERGY_CHUNK_S = 10.0
ENERGY_OVERLAP_S = 0.05

CLICK_MIN_SNR_DB = 8.0
ANCHOR_MIN_SNR_DB = 12.0
CLICK_MIN_DIST_S = 0.024
BURST_SNR_DB = 11.0
BURST_DIST_S = 0.008
BURST_MAX_GAP_S = 0.016
BURST_MIN_RUN = 5
BURST_MASK_HALF_S = 0.30

DT_LO_S = 0.035
DT_HI_CAP_S = 1.500
SOUND_MAX_SURFACE_MS = 1480.0
WIN_LEN_S = 90.0
WIN_STEP_S = 30.0
SLOPE_MAX = 0.0030
SLOPE_STEP = 0.0002
BIN_W_S = 0.001
SEED_MIN_H2 = 6
SEED_POISSON_MIN = 8.0
SEED_CHAIN_MAX = 0.25
GROW_GATE_S = 0.0015
GROW_GAP_MAX_S = 15.0
MIN_PAIRS = 16
MIN_DUR_S = 1.0
MAX_DUR_S = 90.0
FAST_GAP_S = 0.30
SOCIAL_FAST_FRAC = 0.25
MIXED_FAST_FRAC = 0.05
ICI_MULT_TOL = 0.05
TRACK_CHAIN_MAX = 0.20
ROUGH_HALF_WIN_S = 10.0
ROUGH_MAX_S = 0.0007
DEDUP_DT_MS = 10.0
DEDUP_GAP_S = 15.0

CUT_PRE_S = 0.002
CUT_POST_S = 0.020
CUT_POST_SHORT_S = 0.009
MIN_CLEAN_CUTS = 8
MIN_CLEAN_CUTS_BRIDGE = 5

IPI_FADE_IN_S = 0.0008
IPI_FADE_OUT_S = 0.0015
IPI_LAG_LO_MS = 2.20
IPI_LAG_HI_MS = 10.00
IPI_LAG_STEP_MS = 0.02
IPI_MED_WIN_MS = 4.0
IPI_SMOOTH_MS = 0.08
IPI_EXCL_MS = 0.35
IPI_BAND_PRIMARY = (1200.0, 10000.0)
IPI_BAND_ALT = (2000.0, 14000.0)
NOISE_OFFSETS_S = (-0.150, -0.210, -0.270, -0.330, -0.390, -0.450, -0.510, -0.570, -0.630, -0.690)
NOISE_GUARD_PRE_S = 0.025
NOISE_GUARD_POST_S = 0.045
BOT_SHIFT_TOL_MS = 0.50
STAGE_B_MAX_ERR_FRAC = 0.05

# Exact T-2994 level-caller exchanges (every-deep-caller.csv + exact click gaps from who-calls-next/calls.csv)
BRIDGE_CALLS = [
    ("PHR_B_13_200603_054500.x.flac", "enc32_20200603_0558", 834.7672, 227.0, "level", (92.1, 92.4, 113.4, 136.0, 147.2)),
    ("PHR_B_13_200603_054500.x.flac", "enc32_20200603_0558", 854.0570, 227.0, "level", (106.9, 116.1, 141.2, 149.9, 215.7)),
    ("PHR_B_13_200603_054500.x.flac", "enc32_20200603_0558", 892.7896, 224.0, "level", (164.7, 104.4, 145.2, 230.7, 290.9)),
    ("PHR_B_13_200603_054500.x.flac", "enc32_20200603_0558", 900.8727, 217.0, "cannot_tell", (120.3, 124.8, 120.2, 145.8, 212.6)),
    ("PHR_B_13_200603_054500.x.flac", "enc32_20200603_0558", 906.9058, 226.0, "level", (42.0, 49.8, 61.8, 112.3, 217.0, 293.3)),
    ("PHR_B_13_200607_214615.x.flac", "enc33_20200607_2146", 15.3206, 143.0, "level", (49.3, 45.4, 49.1, 60.7, 65.2, 160.7, 102.2)),
    ("PHR_B_13_200607_214615.x.flac", "enc33_20200607_2146", 24.6944, 143.0, "level", (59.9, 62.4, 72.2, 77.2, 77.8, 80.5)),
    ("PHR_B_16_240315_144230.x.flac", "enc51_20240315_1517", 2073.0827, 155.0, "level", (177.1, 178.2, 191.2, 250.9)),
    ("PHR_B_16_240315_144230.x.flac", "enc51_20240315_1517", 2074.7542, 155.0, "level", (56.1, 69.9, 135.0, 170.8, 171.7, 181.4)),
    ("PHR_B_16_240315_144230.x.flac", "enc51_20240315_1517", 2181.0738, 162.0, "level", (96.5, 156.5, 184.8, 199.6)),
    ("PHR_B_16_240315_144230.x.flac", "enc51_20240315_1517", 2184.3944, 165.0, "level", (40.6, 54.9, 115.2, 163.8, 169.3, 238.8)),
]

TRACK_FIELDS = [
    "stratum", "basin", "deployment", "iso_week", "date_utc", "file_name", "file_sha256",
    "block_idx", "block_utc", "track_idx", "track_start_s", "track_end_s", "track_class",
    "z_h_m", "h_bot_m", "h_bot_source", "n_pairs", "dur_s", "med_ici_s", "fast_gap_frac",
    "dt_med_ms", "dt_drift_ms", "rough_ms", "bot_shift_pred_ms",
    "d1_n", "d1_ipi_ms", "d1_q", "d1_p2_ratio",
    "d2_n", "d2_ipi_ms", "d2_q", "d2_p2_ratio",
    "e1_n", "e1_ipi_ms", "e1_q", "e1_p2_ratio", "e1_shift_d1_q",
    "e2_n", "e2_ipi_ms", "e2_q", "e2_p2_ratio", "e2_shift_d2_q",
    "d1_alt_ms", "d1_alt_q", "d2_alt_ms", "d2_alt_q",
    "e1_alt_ms", "e1_alt_q", "e2_alt_ms", "e2_alt_q",
    "d1_s9_ms", "d1_s9_q", "d2_s9_ms", "d2_s9_q",
    "e1_s9_ms", "e1_s9_q", "e2_s9_ms", "e2_s9_q",
    "noise_d1_n", "noise_d1_ms", "noise_d1_q", "noise_d2_n", "noise_d2_ms", "noise_d2_q",
    "noise_e1_n", "noise_e1_ms", "noise_e1_q", "noise_e2_n", "noise_e2_ms", "noise_e2_q",
]

BRIDGE_FIELDS = [
    "file_name", "file_sha256", "exchange_id", "call_start_s", "echo_ms_t2994", "way_t2994",
    "z_h_m", "h_bot_m", "bot_shift_pred_ms", "n_dir_raw", "n_dir_clean", "n_echo_clean",
    "dir_ipi_ms", "dir_q", "dir_p2_ratio", "echo_ipi_ms", "echo_q", "echo_p2_ratio",
    "echo_shift_q", "dir_s9_ms", "dir_s9_q", "echo_s9_ms", "echo_s9_q", "error",
]

_CEP_CACHE: dict[tuple[int, float, float, float], tuple[np.ndarray, int, np.ndarray, np.ndarray, np.ndarray, int, int]] = {}


def _get_cep_tables(sr: int, f_lo: float, f_hi: float, post_s: float):
    key = (int(sr), float(f_lo), float(f_hi), float(post_s))
    if key in _CEP_CACHE:
        return _CEP_CACHE[key]
    n_pre = int(round(CUT_PRE_S * sr))
    n_post = int(round(post_s * sr))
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
    freqs = np.fft.rfftfreq(nfft, 1.0 / sr)
    band = (freqs > f_lo) & (freqs < f_hi)
    lag = np.arange(1.0, 20.5 + 1e-9, IPI_LAG_STEP_MS)
    wave = (np.hanning(int(band.sum()))[:, None] * np.exp(2j * np.pi * freqs[band][:, None] * lag * 1e-3)).astype(np.complex128)
    val = (taper, nfft, band, lag, wave, n_pre, n_post)
    _CEP_CACHE[key] = val
    return val


def split_harp_pieces(raws: list[tuple[float, float, float, int]], max_dur: float) -> list[tuple[float, float, str, int]]:
    """Split raw HARP pieces at any sample-rate change or UTC discontinuity > HARP_REST_TOL_S."""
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

    blocks: list[tuple[float, float, str, int]] = []
    for cs0, cs1, cu0, csr in cont:
        hi = min(cs1, max_dur)
        pos = cs0
        while hi - pos >= MIN_BLOCK_S:
            end = min(hi, pos + BLOCK_LEN_S)
            iso = datetime.fromtimestamp(cu0 + (pos - cs0), tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            blocks.append((pos, end, iso, csr))
            pos = end
    return blocks


def parse_harp_blocks(flac_path: pathlib.Path) -> list[tuple[float, float, str, int]]:
    """Parse XWAV 'harp' metadata block inside .x.flac. Fails closed if missing or malformed."""
    raws: list[tuple[float, float, float, int]] = []
    found_harp = False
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
                found_harp = True
                c = data[data.find(b"harp"):]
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
    if not found_harp or not raws:
        raise ValueError("missing_or_invalid_harp")
    info = sf.info(str(flac_path))
    return split_harp_pieces(raws, float(info.duration))


def chunked_mean_power_f64(y: np.ndarray, sr: int, win_s: float, dec: int) -> np.ndarray:
    """Chunk-local float64 running mean power (prevents cross-chunk rounding drift from loud spikes)."""
    n = len(y)
    win = max(1, int(round(win_s * sr)))
    half = win // 2
    chunk = max(win * 4, int(round(ENERGY_CHUNK_S * sr)))
    ov = max(win, int(round(ENERGY_OVERLAP_S * sr)))
    out_len = (n + dec - 1) // dec
    out = np.empty(out_len, dtype=np.float64)
    for c0 in range(0, n, chunk):
        c1 = min(n, c0 + chunk)
        p0 = max(0, c0 - ov)
        p1 = min(n, c1 + ov)
        seg = np.asarray(y[p0:p1], dtype=np.float64)
        p = seg * seg
        cs = np.empty(len(p) + 1, dtype=np.float64)
        cs[0] = 0.0
        np.cumsum(p, out=cs[1:])
        first_dec = ((c0 + dec - 1) // dec) * dec
        idx = np.arange(first_dec, c1, dec)
        if len(idx) == 0:
            continue
        loc = idx - p0
        lo = np.maximum(0, loc - half)
        hi = np.minimum(len(p), loc + (win - half))
        out[idx // dec] = (cs[hi] - cs[lo]) / np.maximum(hi - lo, 1)
    if not np.all(np.isfinite(out)):
        raise ValueError("non_finite_energy")
    return out


def _burst_centers(elo: np.ndarray, med: float, sr_d: float) -> np.ndarray:
    """Mark every peak inside a maximal run of >= BURST_MIN_RUN consecutive gaps <= BURST_MAX_GAP_S."""
    p_fine, _ = signal.find_peaks(elo, height=med * (10.0 ** (BURST_SNR_DB / 10.0)), distance=max(1, int(round(BURST_DIST_S * sr_d))))
    if len(p_fine) < BURST_MIN_RUN:
        return np.empty(0, dtype=np.float64)
    t_fine = p_fine / sr_d
    centers: list[float] = []
    run_start = 0
    for i in range(1, len(t_fine)):
        if t_fine[i] - t_fine[i - 1] > BURST_MAX_GAP_S:
            if i - run_start >= BURST_MIN_RUN:
                centers.extend(t_fine[run_start:i].tolist())
            run_start = i
    if len(t_fine) - run_start >= BURST_MIN_RUN:
        centers.extend(t_fine[run_start:].tolist())
    return np.asarray(centers, dtype=np.float64)


def detect_clicks(x: np.ndarray, sr: int) -> tuple[np.ndarray, np.ndarray]:
    """Bandpass click detector using chunk-local float64 running power and fine-grid burst masking."""
    x64 = np.asarray(x, dtype=np.float64)
    sos_lo = signal.butter(4, [2000.0, 14000.0], btype="bandpass", fs=sr, output="sos")
    sos_hi = signal.butter(4, [25000.0, 60000.0], btype="bandpass", fs=sr, output="sos")
    xlo = signal.sosfiltfilt(sos_lo, x64)
    xhi = signal.sosfiltfilt(sos_hi, x64)

    dec = max(1, int(round(sr / 20000.0)))
    elo = chunked_mean_power_f64(xlo, sr, 0.001, dec)
    ehi = chunked_mean_power_f64(xhi, sr, 0.001, dec)
    sr_d = sr / float(dec)

    blk = int(round(10.0 * sr_d))
    min_dist = max(1, int(round(CLICK_MIN_DIST_S * sr_d)))
    margin = int(round(0.025 * sr_d))
    hw = int(round(0.0015 * sr_d))
    thr_lin = 10.0 ** (CLICK_MIN_SNR_DB / 10.0)

    t_list: list[float] = []
    snr_list: list[float] = []
    burst_list: list[np.ndarray] = []
    for b0 in range(0, len(elo), blk):
        seg = elo[b0 : b0 + blk]
        if len(seg) < 200:
            continue
        med = float(np.median(seg)) + 1e-30
        bt = _burst_centers(seg, med, sr_d)
        if len(bt) > 0:
            burst_list.append(bt + b0 / sr_d)
        pks, _ = signal.find_peaks(seg, height=med * thr_lin, distance=min_dist)
        for p in pks:
            idx = b0 + int(p)
            if idx < margin or idx >= len(elo) - margin:
                continue
            if float(np.max(elo[idx - hw : idx + hw + 1])) <= float(np.max(ehi[idx - hw : idx + hw + 1])):
                continue
            t_list.append(idx / sr_d)
            snr_list.append(10.0 * math.log10((float(elo[idx]) + 1e-30) / med))

    t = np.asarray(t_list, dtype=np.float64)
    snr = np.asarray(snr_list, dtype=np.float64)
    if len(t) > 0 and burst_list:
        burst_t = np.sort(np.concatenate(burst_list))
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
    n = len(h2)
    cs = np.empty(n + 1, dtype=np.float64)
    cs[0] = 0.0
    np.cumsum(h2, out=cs[1:])
    idx = np.arange(n)
    s41 = cs[np.minimum(n, idx + 21)] - cs[np.maximum(0, idx - 20)]
    s5 = cs[np.minimum(n, idx + 3)] - cs[np.maximum(0, idx - 2)]
    return np.maximum((s41 - s5) / 36.0, 0.05)


def _chained_fraction(t: np.ndarray, t_dir: np.ndarray, t_echo: np.ndarray, dt: np.ndarray | float) -> float:
    """Fraction of pairs chained at +-dt or evenly subdivided at m in (2,3,4,5) (kills coda k*ICI self-locks)."""
    if len(t_dir) == 0:
        return 1.0
    chained = 0
    for k, (a, b_t) in enumerate(zip(t_dir, t_echo)):
        dv = float(dt[k]) if isinstance(dt, np.ndarray) else float(dt)
        hit = (np.searchsorted(t, b_t + dv - 0.0025) < np.searchsorted(t, b_t + dv + 0.0025)) or (
            np.searchsorted(t, a - dv - 0.0025) < np.searchsorted(t, a - dv + 0.0025)
        )
        if not hit:
            for m in (2, 3, 4, 5):
                step = dv / m
                if step < CLICK_MIN_DIST_S:
                    break
                if all(np.searchsorted(t, a + q * step - 0.0025) < np.searchsorted(t, a + q * step + 0.0025) for q in range(1, m)):
                    hit = True
                    break
        if hit:
            chained += 1
    return chained / float(len(t_dir))


def find_echo_tracks(t: np.ndarray, snr: np.ndarray, seg_dur: float, z_h: float) -> list[dict]:
    """Pure arrival-time direct-to-surface-echo tracker (zero IPI used; permits social-coda ICIs)."""
    if len(t) < MIN_PAIRS:
        return []
    dt_lo = DT_LO_S
    dt_hi = min(DT_HI_CAP_S, 2.0 * z_h / SOUND_MAX_SURFACE_MS - 0.050)
    if dt_hi <= dt_lo + 0.020:
        return []
    slopes = np.arange(-SLOPE_MAX, SLOPE_MAX + 1e-9, SLOPE_STEP)
    nbins = int(round((dt_hi - dt_lo) / BIN_W_S)) + 2

    seeds: list[tuple[float, float, float, float]] = []
    win_starts = [0.0] if seg_dur <= WIN_LEN_S else list(np.arange(0.0, max(1.0, seg_dur - (WIN_LEN_S - 10.0)), WIN_STEP_S))
    for t0 in win_starts:
        t1 = min(seg_dur, t0 + WIN_LEN_S)
        idx = np.flatnonzero((t >= t0) & (t < t1) & (snr >= ANCHOR_MIN_SNR_DB))
        if len(idx) < 8:
            continue
        if len(idx) > 300:
            idx = np.sort(idx[np.argsort(-snr[idx])[:300]])
        t_mid = 0.5 * (t0 + t1)
        for sign in (1, -1):
            pair_i: list[int] = []
            pair_j: list[int] = []
            for i in idx:
                if sign > 0:
                    l = np.searchsorted(t, t[i] + dt_lo)
                    r = np.searchsorted(t, t[i] + dt_hi)
                else:
                    l = np.searchsorted(t, t[i] - dt_hi)
                    r = np.searchsorted(t, t[i] - dt_lo)
                if r > l:
                    pair_i.extend([int(i)] * (r - l))
                    pair_j.extend(range(int(l), int(r)))
            if len(pair_i) < SEED_MIN_H2:
                continue
            ia = np.asarray(pair_i, dtype=int)
            ja = np.asarray(pair_j, dtype=int)
            di_s = ia if sign > 0 else ja
            ei_s = ja if sign > 0 else ia
            tau = t[ei_s] - t[di_s]
            u = t[di_s] - t_mid
            cands_w: list[tuple[float, float, float]] = []
            for s in slopes:
                b = ((tau - s * u - dt_lo) / BIN_W_S).astype(int)
                m = (b >= 0) & (b < nbins)
                h = np.bincount(b[m], minlength=nbins)
                h2 = h[:-1] + h[1:]
                if int(h2.max()) < SEED_MIN_H2:
                    continue
                bg = _fast_bg41(h2)
                mm = h2 >= SEED_MIN_H2
                v = np.zeros_like(h2, dtype=np.float64)
                v[mm] = np.minimum(-poisson.logsf(h2[mm] - 1, bg[mm]) / math.log(10.0), 300.0)
                k = int(v.argmax())
                if v[k] >= SEED_POISSON_MIN:
                    cands_w.append((float(v[k]), float(s), dt_lo + (k + 1) * BIN_W_S))
                # Also allow secondary peaks (e.g. surface echo masked by a stronger chained coda ICI peak)
                for _ in range(4):
                    lo_m = max(0, k - 5)
                    hi_m = min(len(v), k + 6)
                    v[lo_m:hi_m] = 0.0
                    k = int(v.argmax())
                    if v[k] < SEED_POISSON_MIN:
                        break
                    cands_w.append((float(v[k]), float(s), dt_lo + (k + 1) * BIN_W_S))
            cands_w.sort(reverse=True)
            picked_d0: list[float] = []
            for v_best, s_best, d0 in cands_w:
                if any(abs(d0 - pd) < 0.005 for pd in picked_d0):
                    continue
                hit = np.abs(tau - (d0 + s_best * u)) <= 0.0018
                if _chained_fraction(t, t[di_s[hit]], t[ei_s[hit]], d0) <= SEED_CHAIN_MAX:
                    seeds.append((v_best, t_mid, d0, s_best))
                    picked_d0.append(d0)
                    if len(picked_d0) >= 5:
                        break

    seeds.sort(reverse=True)
    used_clicks: set[int] = set()
    raw_tracks: list[dict] = []
    for _v, t_mid, d0, s0 in seeds:
        w_lo = max(0.0, t_mid - WIN_LEN_S / 2.0)
        w_hi = min(seg_dur, t_mid + WIN_LEN_S / 2.0)
        got: dict[int, int] = {}
        for i_np in np.flatnonzero((t >= w_lo) & (t < w_hi)):
            i = int(i_np)
            if i in used_clicks:
                continue
            pred = d0 + s0 * (t[i] - t_mid)
            if pred < dt_lo or pred > dt_hi:
                continue
            l = np.searchsorted(t, t[i] + pred - GROW_GATE_S)
            r = np.searchsorted(t, t[i] + pred + GROW_GATE_S)
            cands = [j for j in range(l, r) if j != i and j not in used_clicks and max(snr[i], snr[j]) >= ANCHOR_MIN_SNR_DB]
            if cands:
                got[i] = min(cands, key=lambda c: abs((t[c] - t[i]) - pred))
        if len(got) < 8:
            continue
        for way in (1, -1):
            pts = [(t[i], t[got[i]] - t[i]) for i in sorted(got)]
            if way < 0:
                pts = pts[::-1]
            edge = pts[-1][0]
            cand_i = np.flatnonzero((t > edge) & (t < w_hi)) if way > 0 else np.flatnonzero((t < edge) & (t >= w_lo))[::-1]
            for i_np in cand_i:
                i = int(i_np)
                if i in used_clicks or i in got:
                    continue
                if abs(t[i] - pts[-1][0]) > GROW_GAP_MAX_S:
                    break
                u_pts = np.asarray([p for p in pts[-40:] if abs(p[0] - pts[-1][0]) <= GROW_GAP_MAX_S])
                if len(u_pts) < 5:
                    break
                dx = u_pts[:, 0] - u_pts[-1, 0]
                sl = float(np.clip(np.polyfit(dx, u_pts[:, 1], 1)[0], -0.004, 0.004)) if float(np.ptp(dx)) > 2.0 else 0.0
                pred = float(np.median(u_pts[:, 1] - sl * dx)) + sl * (t[i] - u_pts[-1, 0])
                if pred < dt_lo or pred > dt_hi:
                    continue
                l = np.searchsorted(t, t[i] + pred - GROW_GATE_S)
                r = np.searchsorted(t, t[i] + pred + GROW_GATE_S)
                cands = [j for j in range(l, r) if j != i and j not in used_clicks and j not in got and max(snr[i], snr[j]) >= ANCHOR_MIN_SNR_DB]
                if cands:
                    j = min(cands, key=lambda c: abs((t[c] - t[i]) - pred))
                    got[i] = j
                    pts.append((t[i], t[j] - t[i]))
        di_clean, ei_clean = [], []
        seen_d: set[int] = set()
        seen_e: set[int] = set()
        for i in sorted(got):
            j = got[i]
            if i not in seen_e and j not in seen_d and j not in seen_e:
                di_clean.append(i)
                ei_clean.append(j)
                seen_d.add(i)
                seen_e.add(j)
        if len(di_clean) < MIN_PAIRS:
            continue
        di = np.asarray(di_clean, dtype=int)
        ei = np.asarray(ei_clean, dtype=int)
        t_dir = t[di]
        t_echo = t[ei]
        dur_tr = float(t_dir[-1] - t_dir[0])
        if dur_tr < MIN_DUR_S:
            continue
        d_vec = t_echo - t_dir
        gaps = np.diff(t_dir)
        med_ici = float(np.median(gaps))
        fast_frac = float(np.mean(gaps < FAST_GAP_S))
        if fast_frac >= SOCIAL_FAST_FRAC:
            t_cls = "social"
        elif fast_frac >= MIXED_FAST_FRAC:
            t_cls = "mixed"
        else:
            t_cls = "foraging"
        dt_med = float(np.median(d_vec))
        if t_cls == "foraging" and any(abs(dt_med - k * med_ici) <= ICI_MULT_TOL * med_ici for k in (1, 2)):
            continue
        if _chained_fraction(t, t_dir, t_echo, d_vec) > TRACK_CHAIN_MAX:
            continue
        rough = local_linear_roughness(t_dir, d_vec)
        if rough > ROUGH_MAX_S:
            continue
        used_clicks |= set(di.tolist()) | set(ei.tolist())
        raw_tracks.append({
            "di": di,
            "ei": ei,
            "track_start_s": float(t_dir[0]),
            "track_end_s": float(t_dir[-1]),
            "track_class": t_cls,
            "n_pairs": int(len(di)),
            "dur_s": dur_tr,
            "med_ici_s": med_ici,
            "fast_gap_frac": fast_frac,
            "dt_med_ms": dt_med * 1000.0,
            "dt_drift_ms": float(np.ptp(median_filter(d_vec, size=5)) * 1000.0),
            "rough_ms": rough * 1000.0,
        })

    raw_tracks.sort(key=lambda r: (-r["n_pairs"], r["dt_med_ms"], r["track_start_s"]))
    kept: list[dict] = []
    for tr in raw_tracks:
        dup = False
        for o in kept:
            if abs(tr["dt_med_ms"] - o["dt_med_ms"]) <= DEDUP_DT_MS:
                if tr["track_start_s"] <= o["track_end_s"] + DEDUP_GAP_S and o["track_start_s"] <= tr["track_end_s"] + DEDUP_GAP_S:
                    dup = True
                    break
        if not dup:
            kept.append(tr)
    return kept


def pick_clean_noise_times(times_s: np.ndarray, all_clicks_s: np.ndarray, seg_dur_s: float) -> np.ndarray:
    """For each click time, choose the nearest preceding offset free of any detected click."""
    out: list[float] = []
    for tc in times_s:
        for off in NOISE_OFFSETS_S:
            tn = float(tc) + off
            if tn - CUT_PRE_S < 0.005 or tn + CUT_POST_S >= seg_dur_s - 0.005:
                continue
            l = np.searchsorted(all_clicks_s, tn - NOISE_GUARD_PRE_S)
            r = np.searchsorted(all_clicks_s, tn + NOISE_GUARD_POST_S)
            if l == r:
                out.append(tn)
                break
    return np.asarray(out, dtype=np.float64)


def candidate_height_range(h_bot: float, h_bot_source: str) -> tuple[float, float]:
    if h_bot_source == "dclde_dual_10_20m":
        return 10.0, 20.0
    if h_bot_source == "phrb_dual_10_14.5m":
        return 10.0, 14.5
    return float(h_bot), float(h_bot)


def exact_seabed_e_lag(l_d_ms: float, dt_ms: float, z_h: float, h_bot: float) -> float | None:
    """Exact stationary hard-bottom seabed bounce echo lag for (l_d_ms, dt_ms, z_h, h_bot)."""
    a = 1.5 * l_d_ms
    s = 1.5 * dt_ms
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
    return (eb - e) / 1.5


def exact_seabed_e_interval(l_d_ms: float, dt_ms: float, z_h: float, h_lo: float, h_hi: float) -> tuple[float, float] | None:
    hs = [h_lo] if h_hi <= h_lo else [h_lo + (h_hi - h_lo) * i / 16.0 for i in range(17)]
    vals = [v for h in hs if (v := exact_seabed_e_lag(l_d_ms, dt_ms, z_h, h)) is not None]
    if not vals:
        return None
    return min(vals), max(vals)


def coherent_cepstrum(
    times_s: np.ndarray,
    x_seg: np.ndarray,
    sr: int,
    band_hz: tuple[float, float] = IPI_BAND_PRIMARY,
    post_s: float = CUT_POST_S,
    min_cuts: int = MIN_CLEAN_CUTS,
    probe_lag_ms: float | list[float] | tuple[float, float] | None = None,
) -> tuple[float, float, float, float, int]:
    """Return (ipi_ms, qual, p2_ratio, probe_q_at_shift, n_cuts)."""
    taper, nfft, band, lag, wave, n_pre, n_post = _get_cep_tables(sr, band_hz[0], band_hz[1], post_s)
    cuts = []
    n_x = len(x_seg)
    for tc in times_s:
        idx = int(round(float(tc) * sr))
        if idx - n_pre < 0 or idx + n_post >= n_x:
            continue
        seg = np.asarray(x_seg[idx - n_pre : idx + n_post], dtype=np.float64)
        seg -= float(np.mean(seg))
        cuts.append(seg)
    if len(cuts) < min_cuts:
        return float("nan"), 0.0, float("nan"), float("nan"), len(cuts)
    arr = np.asarray(cuts, dtype=np.float64) * taper
    spec = np.log(np.abs(np.fft.rfft(arr, nfft, axis=1)[:, band]) ** 2 + 1e-18)
    z = (spec - spec.mean(axis=1, keepdims=True)) @ wave
    z /= np.sqrt((np.abs(z) ** 2).mean(axis=1, keepdims=True)) + 1e-18
    z *= np.minimum(1.0, 2.0 / np.maximum(np.abs(z), 1e-18))
    h = np.abs(z.sum(axis=0)) ** 2 / float(len(z))
    h_norm = h / np.maximum(median_filter(h, round(IPI_MED_WIN_MS / IPI_LAG_STEP_MS) + 1), 1.0)
    q_curve = gaussian_filter1d(h_norm, IPI_SMOOTH_MS / IPI_LAG_STEP_MS)

    in_r = (lag >= IPI_LAG_LO_MS) & (lag <= IPI_LAG_HI_MS)
    l_r, q_r = lag[in_r], q_curve[in_r]
    k = int(np.argmax(q_r))
    ipi = float(l_r[k])
    pk = float(q_r[k])
    far = (
        (np.abs(l_r - ipi) > IPI_EXCL_MS)
        & (np.abs(l_r - 2.0 * ipi) > 0.45)
        & (np.abs(l_r - 3.0 * ipi) > 0.55)
    )
    rival_floor = max(float(q_r[far].max()) if np.any(far) else 1.0, 3.0)
    qual = pk / rival_floor

    p2_mask = np.abs(lag - 2.0 * ipi) <= 0.25
    q_med = max(float(np.median(q_r)), 0.1)
    p2_ratio = float(q_curve[p2_mask].max() / q_med) if (2.0 * ipi <= 20.0 and np.any(p2_mask)) else float("nan")

    probe_q = float("nan")
    if probe_lag_ms is not None:
        if isinstance(probe_lag_ms, tuple) and len(probe_lag_ms) == 2:
            lo_p, hi_p = float(probe_lag_ms[0]), float(probe_lag_ms[1])
            if math.isfinite(lo_p) and math.isfinite(hi_p) and lo_p <= 20.0:
                pm = (lag >= lo_p - BOT_SHIFT_TOL_MS) & (lag <= min(20.0, hi_p + BOT_SHIFT_TOL_MS))
                if np.any(pm):
                    p_far = ((lag < lo_p - BOT_SHIFT_TOL_MS) | (lag > hi_p + BOT_SHIFT_TOL_MS)) & (np.abs(lag - ipi) > IPI_EXCL_MS)
                    p_floor = max(float(q_curve[in_r & p_far].max()) if np.any(in_r & p_far) else 1.0, 3.0)
                    probe_q = float(q_curve[pm].max() / p_floor)
        else:
            pl_list = probe_lag_ms if isinstance(probe_lag_ms, list) else [probe_lag_ms]
            best_pq = -1.0
            for pl in pl_list:
                if not (math.isfinite(pl) and pl <= 20.0):
                    continue
                pm = np.abs(lag - pl) <= BOT_SHIFT_TOL_MS
                if np.any(pm):
                    p_far = (np.abs(lag - pl) > BOT_SHIFT_TOL_MS) & (np.abs(lag - ipi) > IPI_EXCL_MS)
                    p_floor = max(float(q_curve[in_r & p_far].max()) if np.any(in_r & p_far) else 1.0, 3.0)
                    pq = float(q_curve[pm].max() / p_floor)
                    if pq > best_pq:
                        best_pq = pq
            if best_pq >= 0.0:
                probe_q = best_pq
    return ipi, qual, p2_ratio, probe_q, len(cuts)


def _fmt(v: float, nd: int = 3) -> str:
    return "" if not math.isfinite(v) else f"{v:.{nd}f}"


def analyze_block(x: np.ndarray, sr: int, z_h: float, h_bot: float, meta: dict, block_idx: int, block_utc: str) -> list[dict]:
    dur_s = len(x) / float(sr)
    t, snr = detect_clicks(x, sr)
    tracks = find_echo_tracks(t, snr, dur_s, z_h)
    rows: list[dict] = []
    for ti, tr in enumerate(tracks):
        di, ei = tr["di"], tr["ei"]
        nh = len(di) // 2
        td1 = t[di[:nh]]
        td2 = t[di[nh:]]
        te1 = t[ei[:nh]]
        te2 = t[ei[nh:]]
        h_lo, h_hi = candidate_height_range(h_bot, meta.get("h_bot_source", "metadata_json"))
        d1_i, d1_q, d1_p2, _, d1_n = coherent_cepstrum(td1, x, sr)
        d2_i, d2_q, d2_p2, _, d2_n = coherent_cepstrum(td2, x, sr)
        iv1 = exact_seabed_e_interval(d1_i, tr["dt_med_ms"], z_h, h_lo, h_hi) if math.isfinite(d1_i) else None
        iv2 = exact_seabed_e_interval(d2_i, tr["dt_med_ms"], z_h, h_lo, h_hi) if math.isfinite(d2_i) else None
        p1 = iv1 if (iv1 is not None and iv1[1] - d1_i > BOT_SHIFT_TOL_MS) else None
        p2 = iv2 if (iv2 is not None and iv2[1] - d2_i > BOT_SHIFT_TOL_MS) else None
        bot_shift = (iv1[1] - d1_i) if (iv1 is not None and math.isfinite(d1_i)) else (2.0 * h_hi / z_h) * tr["dt_med_ms"]
        e1_i, e1_q, e1_p2, e1_shq, e1_n = coherent_cepstrum(te1, x, sr, probe_lag_ms=p1)
        e2_i, e2_q, e2_p2, e2_shq, e2_n = coherent_cepstrum(te2, x, sr, probe_lag_ms=p2)

        d1_ai, d1_aq, _, _, _ = coherent_cepstrum(td1, x, sr, IPI_BAND_ALT)
        d2_ai, d2_aq, _, _, _ = coherent_cepstrum(td2, x, sr, IPI_BAND_ALT)
        e1_ai, e1_aq, _, _, _ = coherent_cepstrum(te1, x, sr, IPI_BAND_ALT)
        e2_ai, e2_aq, _, _, _ = coherent_cepstrum(te2, x, sr, IPI_BAND_ALT)

        d1_si, d1_sq, _, _, _ = coherent_cepstrum(td1, x, sr, IPI_BAND_PRIMARY, CUT_POST_SHORT_S)
        d2_si, d2_sq, _, _, _ = coherent_cepstrum(td2, x, sr, IPI_BAND_PRIMARY, CUT_POST_SHORT_S)
        e1_si, e1_sq, _, _, _ = coherent_cepstrum(te1, x, sr, IPI_BAND_PRIMARY, CUT_POST_SHORT_S)
        e2_si, e2_sq, _, _, _ = coherent_cepstrum(te2, x, sr, IPI_BAND_PRIMARY, CUT_POST_SHORT_S)

        nd1_i, nd1_q, _, _, nd1_n = coherent_cepstrum(pick_clean_noise_times(td1, t, dur_s), x, sr)
        nd2_i, nd2_q, _, _, nd2_n = coherent_cepstrum(pick_clean_noise_times(td2, t, dur_s), x, sr)
        ne1_i, ne1_q, _, _, ne1_n = coherent_cepstrum(pick_clean_noise_times(te1, t, dur_s), x, sr)
        ne2_i, ne2_q, _, _, ne2_n = coherent_cepstrum(pick_clean_noise_times(te2, t, dur_s), x, sr)

        rows.append({
            **meta,
            "block_idx": block_idx,
            "block_utc": block_utc,
            "track_idx": ti,
            "track_start_s": _fmt(tr["track_start_s"], 2),
            "track_end_s": _fmt(tr["track_end_s"], 2),
            "track_class": tr["track_class"],
            "z_h_m": _fmt(z_h, 1),
            "h_bot_m": _fmt(h_bot, 1),
            "h_bot_source": meta.get("h_bot_source", "metadata_json"),
            "n_pairs": tr["n_pairs"],
            "dur_s": _fmt(tr["dur_s"], 2),
            "med_ici_s": _fmt(tr["med_ici_s"], 3),
            "fast_gap_frac": _fmt(tr["fast_gap_frac"], 4),
            "dt_med_ms": _fmt(tr["dt_med_ms"], 2),
            "dt_drift_ms": _fmt(tr["dt_drift_ms"], 2),
            "rough_ms": _fmt(tr["rough_ms"], 3),
            "bot_shift_pred_ms": _fmt(bot_shift, 3),
            "d1_n": d1_n, "d1_ipi_ms": _fmt(d1_i), "d1_q": _fmt(d1_q), "d1_p2_ratio": _fmt(d1_p2),
            "d2_n": d2_n, "d2_ipi_ms": _fmt(d2_i), "d2_q": _fmt(d2_q), "d2_p2_ratio": _fmt(d2_p2),
            "e1_n": e1_n, "e1_ipi_ms": _fmt(e1_i), "e1_q": _fmt(e1_q), "e1_p2_ratio": _fmt(e1_p2), "e1_shift_d1_q": _fmt(e1_shq),
            "e2_n": e2_n, "e2_ipi_ms": _fmt(e2_i), "e2_q": _fmt(e2_q), "e2_p2_ratio": _fmt(e2_p2), "e2_shift_d2_q": _fmt(e2_shq),
            "d1_alt_ms": _fmt(d1_ai), "d1_alt_q": _fmt(d1_aq),
            "d2_alt_ms": _fmt(d2_ai), "d2_alt_q": _fmt(d2_aq),
            "e1_alt_ms": _fmt(e1_ai), "e1_alt_q": _fmt(e1_aq),
            "e2_alt_ms": _fmt(e2_ai), "e2_alt_q": _fmt(e2_aq),
            "d1_s9_ms": _fmt(d1_si), "d1_s9_q": _fmt(d1_sq),
            "d2_s9_ms": _fmt(d2_si), "d2_s9_q": _fmt(d2_sq),
            "e1_s9_ms": _fmt(e1_si), "e1_s9_q": _fmt(e1_sq),
            "e2_s9_ms": _fmt(e2_si), "e2_s9_q": _fmt(e2_sq),
            "noise_d1_n": nd1_n, "noise_d1_ms": _fmt(nd1_i), "noise_d1_q": _fmt(nd1_q),
            "noise_d2_n": nd2_n, "noise_d2_ms": _fmt(nd2_i), "noise_d2_q": _fmt(nd2_q),
            "noise_e1_n": ne1_n, "noise_e1_ms": _fmt(ne1_i), "noise_e1_q": _fmt(ne1_q),
            "noise_e2_n": ne2_n, "noise_e2_ms": _fmt(ne2_i), "noise_e2_q": _fmt(ne2_q),
        })
    return rows


def extract_bridge_calls(
    flac_path: pathlib.Path, sha256_hex: str, z_h: float, h_bot: float,
    calls: list[tuple] | None = None,
) -> list[dict]:
    """Targeted single-coda extractor for Stratum C T-2994 level-caller exchanges (exploratory).

    Uses exact click times (start + cumulative gaps from who-calls-next/calls.csv), snapped one-to-one
    within +-5 ms to detected direct clicks, and strictly disjoint surface-echo clicks at echo_ms +- 4 ms.
    """
    src_calls = BRIDGE_CALLS if calls is None else calls
    targets = [c for c in src_calls if c[0] == flac_path.name]
    if not targets:
        return []
    blocks = parse_harp_blocks(flac_path)
    out: list[dict] = []
    for fname, ex_id, call_s, echo_ms, way, gaps_ms in targets:
        coda_dur_s = sum(gaps_ms) / 1000.0
        match_blk = next(((s0, s1, sr) for s0, s1, _iso, sr in blocks if s0 <= call_s and (call_s + coda_dur_s + echo_ms / 1000.0) < s1), None)
        if match_blk is None:
            out.append({
                "file_name": fname, "file_sha256": sha256_hex, "exchange_id": ex_id,
                "call_start_s": _fmt(call_s, 4), "echo_ms_t2994": _fmt(echo_ms, 1), "way_t2994": way,
                "z_h_m": _fmt(z_h, 1), "h_bot_m": _fmt(h_bot, 1), "bot_shift_pred_ms": _fmt((2.0 * h_bot / z_h) * echo_ms),
                "n_dir_raw": 0, "n_dir_clean": 0, "n_echo_clean": 0,
                "dir_ipi_ms": "", "dir_q": "0.000", "dir_p2_ratio": "",
                "echo_ipi_ms": "", "echo_q": "0.000", "echo_p2_ratio": "",
                "echo_shift_q": "", "dir_s9_ms": "", "dir_s9_q": "0.000",
                "echo_s9_ms": "", "echo_s9_q": "0.000", "error": "across_or_outside_harp_block",
            })
            continue
        bs0, bs1, sr = match_blk
        w0 = max(bs0, call_s - 0.5)
        w1 = min(bs1, call_s + coda_dur_s + 0.8 + echo_ms / 1000.0)
        x, sr_r = sf.read(str(flac_path), start=int(round(w0 * sr)), stop=int(round(w1 * sr)), dtype="float64")
        if x.ndim > 1:
            x = x[:, 0]
        t, snr = detect_clicks(x, int(sr_r))
        # Exact expected coda click times relative to w0 (strictly 1-to-1 snapped within +-5 ms)
        exp_t = [call_s - w0]
        for g_ms in gaps_ms:
            exp_t.append(exp_t[-1] + g_ms / 1000.0)
        dir_idxs: list[int] = []
        used_dir: set[int] = set()
        for te in exp_t:
            l = np.searchsorted(t, te - 0.005)
            r = np.searchsorted(t, te + 0.005)
            cands = [j for j in range(l, r) if j not in used_dir and snr[j] >= 8.0]
            if cands:
                j = min(cands, key=lambda jj: abs(t[jj] - te))
                dir_idxs.append(j)
                used_dir.add(j)
        # Pair each direct click with a STRICTLY DISJOINT echo click near echo_ms +- 4.0 ms
        td_p, te_p = [], []
        used_e: set[int] = set()
        for j_d in dir_idxs:
            tc = float(t[j_d])
            l = np.searchsorted(t, tc + (echo_ms - 4.0) / 1000.0)
            r = np.searchsorted(t, tc + (echo_ms + 4.0) / 1000.0)
            cands = [j for j in range(l, r) if j not in used_dir and j not in used_e and snr[j] >= 8.0]
            if cands:
                j = min(cands, key=lambda jj: abs((t[jj] - tc) * 1000.0 - echo_ms))
                td_p.append(tc)
                te_p.append(float(t[j]))
                used_e.add(j)
        td_c = np.asarray(td_p, dtype=np.float64)
        te_c = np.asarray(te_p, dtype=np.float64)
        h_lo, h_hi = min(10.0, float(h_bot)), max(10.0, float(h_bot))
        di, dq, dp2, _, nd = coherent_cepstrum(td_c, x, int(sr_r), min_cuts=MIN_CLEAN_CUTS_BRIDGE)
        iv = exact_seabed_e_interval(di, echo_ms, z_h, h_lo, h_hi) if math.isfinite(di) else None
        probe = iv if (iv is not None and iv[1] - di > BOT_SHIFT_TOL_MS) else None
        bot_shift = (iv[1] - di) if (iv is not None and math.isfinite(di)) else (2.0 * h_hi / z_h) * echo_ms
        ei, eq, ep2, eshq, ne = coherent_cepstrum(te_c, x, int(sr_r), min_cuts=MIN_CLEAN_CUTS_BRIDGE, probe_lag_ms=probe)
        dsi, dsq, _, _, _ = coherent_cepstrum(td_c, x, int(sr_r), IPI_BAND_PRIMARY, CUT_POST_SHORT_S, MIN_CLEAN_CUTS_BRIDGE)
        esi, esq, _, _, _ = coherent_cepstrum(te_c, x, int(sr_r), IPI_BAND_PRIMARY, CUT_POST_SHORT_S, MIN_CLEAN_CUTS_BRIDGE)
        out.append({
            "file_name": fname, "file_sha256": sha256_hex, "exchange_id": ex_id,
            "call_start_s": _fmt(call_s, 4), "echo_ms_t2994": _fmt(echo_ms, 1), "way_t2994": way,
            "z_h_m": _fmt(z_h, 1), "h_bot_m": _fmt(h_bot, 1), "bot_shift_pred_ms": _fmt(bot_shift),
            "n_dir_raw": len(dir_idxs), "n_dir_clean": nd, "n_echo_clean": ne,
            "dir_ipi_ms": _fmt(di), "dir_q": _fmt(dq), "dir_p2_ratio": _fmt(dp2),
            "echo_ipi_ms": _fmt(ei), "echo_q": _fmt(eq), "echo_p2_ratio": _fmt(ep2),
            "echo_shift_q": _fmt(eshq), "dir_s9_ms": _fmt(dsi), "dir_s9_q": _fmt(dsq),
            "echo_s9_ms": _fmt(esi), "echo_s9_q": _fmt(esq), "error": "",
        })
    return out


def process_local_flac(
    flac_path: pathlib.Path, stratum: str, basin: str, deployment: str,
    iso_week: str, date_utc: str, z_h: float, h_bot: float, sha256_hex: str,
    h_bot_source: str = "metadata_json", blocked_dates: set[str] | None = None,
) -> tuple[list[dict], int]:
    blocks = parse_harp_blocks(flac_path)
    meta = {
        "stratum": stratum,
        "basin": basin,
        "deployment": deployment,
        "iso_week": iso_week,
        "date_utc": date_utc,
        "file_name": flac_path.name,
        "file_sha256": sha256_hex,
        "h_bot_source": h_bot_source,
    }
    all_rows: list[dict] = []
    for bi, (s0, s1, iso, sr) in enumerate(blocks):
        if stratum in ("A", "B") and blocked_dates and len(iso) >= 10 and iso[:10] in blocked_dates:
            continue
        x, sr_r = sf.read(str(flac_path), start=int(round(s0 * sr)), stop=int(round(s1 * sr)), dtype="float64")
        if x.ndim > 1:
            x = x[:, 0]
        if len(x) < int(MIN_BLOCK_S * sr_r):
            continue
        all_rows.extend(analyze_block(x, int(sr_r), z_h, h_bot, meta, bi, iso))
    return all_rows, len(blocks)


def stage_a_screen_one(row: dict) -> dict:
    url = BUCKET_PUB + urllib.parse.quote(row["gcs_object"])
    req = urllib.request.Request(url, headers={"User-Agent": "whales2human-t04/1.0", "Range": f"bytes=0-{STAGE_A_BYTES - 1}"})
    blob = b""
    err = ""
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                if resp.status not in (200, 206):
                    raise OSError(f"HTTP {resp.status}")
                blob = resp.read()
            err = ""
            break
        except Exception as exc:
            err = str(exc)
            time.sleep(1.5 * (attempt + 1))
    if not blob:
        return {**row, "screen_dur_s": "0.00", "screen_sw_clicks": "0", "screen_fast_gaps": "0", "screen_pass": "0", "screen_err": err or "empty_body"}

    proc = subprocess.run(
        ["flac", "-d", "-F", "-s", "--stdout", "--force-raw-format", "--endian=little", "--sign=signed", "-"],
        input=blob, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, check=False,
    )
    pcm = np.frombuffer(proc.stdout, dtype=np.int16).astype(np.float64) / 32768.0
    sr = 200000
    n_cap = int(STAGE_A_DUR_S * sr)
    if len(pcm) > n_cap:
        pcm = pcm[:n_cap]
    dur = len(pcm) / float(sr)
    if dur < STAGE_A_MIN_DUR_S:
        return {**row, "screen_dur_s": f"{dur:.2f}", "screen_sw_clicks": "0", "screen_fast_gaps": "0", "screen_pass": "0", "screen_err": "short_decode"}

    sos_lo = signal.butter(4, [2000.0, 14000.0], btype="bandpass", fs=sr, output="sos")
    sos_hi = signal.butter(4, [25000.0, 60000.0], btype="bandpass", fs=sr, output="sos")
    xlo = signal.sosfiltfilt(sos_lo, pcm)
    xhi = signal.sosfiltfilt(sos_hi, pcm)
    dec = 20  # 10 kHz
    elo = chunked_mean_power_f64(xlo, sr, 0.001, dec)
    ehi = chunked_mean_power_f64(xhi, sr, 0.001, dec)
    sr_d = sr / float(dec)
    med = float(np.median(elo)) + 1e-30
    burst_t = _burst_centers(elo, med, sr_d)

    pks, _ = signal.find_peaks(elo, height=med * (10.0 ** (STAGE_A_SNR_DB / 10.0)), distance=max(1, int(round(STAGE_A_MIN_DIST_S * sr_d))))
    hw = int(round(0.0015 * sr_d))
    kept_t = []
    for p in pks:
        idx = int(p)
        if idx < hw or idx >= len(elo) - hw:
            continue
        tp = idx / sr_d
        if len(burst_t) > 0 and (np.searchsorted(burst_t, tp + BURST_MASK_HALF_S) > np.searchsorted(burst_t, tp - BURST_MASK_HALF_S)):
            continue
        if float(np.max(elo[idx - hw : idx + hw + 1])) > float(np.max(ehi[idx - hw : idx + hw + 1])):
            kept_t.append(tp)
    arr_t = np.asarray(kept_t, dtype=np.float64)
    gaps = np.diff(arr_t) if len(arr_t) > 1 else np.empty(0, dtype=np.float64)
    fast_gaps = int(((gaps >= STAGE_A_FAST_LO_S) & (gaps <= STAGE_A_FAST_HI_S)).sum())
    passed = int(len(arr_t) >= STAGE_A_MIN_CLICKS)
    return {
        **row,
        "screen_dur_s": f"{dur:.2f}",
        "screen_sw_clicks": str(len(arr_t)),
        "screen_fast_gaps": str(fast_gaps),
        "screen_pass": str(passed),
        "screen_err": "",
    }


def select_stage_b(screen_rows: list[dict]) -> list[dict]:
    """Select Stage-B files deterministically: Stratum C always; A & B capped & prioritized by fast_gaps."""
    selected: list[dict] = []
    for stratum in ("A", "B"):
        hits = [r for r in screen_rows if r["stratum"] == stratum and r.get("screen_err", "") == "" and int(r["screen_pass"]) == 1]
        # Round 1: pick the best hit from each distinct (deployment, iso_week) up to per-deployment cap
        hits.sort(key=lambda r: (-(int(r["screen_fast_gaps"]) >= STAGE_A_FAST_MIN), -int(r["screen_fast_gaps"]), r["date_utc"], r["file_name"]))
        dep_cnt: dict[str, int] = {}
        seen_dw: set[tuple[str, str]] = set()
        chosen: list[dict] = []
        chosen_objs: set[str] = set()
        for r in hits:
            if len(chosen) >= MAX_STAGE_B_PER_STRATUM:
                break
            dw = (r["deployment"], r["iso_week"])
            if dw in seen_dw or dep_cnt.get(r["deployment"], 0) >= MAX_STAGE_B_PER_DEPLOY:
                continue
            seen_dw.add(dw)
            dep_cnt[r["deployment"]] = dep_cnt.get(r["deployment"], 0) + 1
            chosen.append(r)
            chosen_objs.add(r["gcs_object"])
        # Round 2: fill remaining budget with highest fast_gaps hits respecting per-deployment cap
        for r in hits:
            if len(chosen) >= MAX_STAGE_B_PER_STRATUM:
                break
            if r["gcs_object"] in chosen_objs or dep_cnt.get(r["deployment"], 0) >= MAX_STAGE_B_PER_DEPLOY:
                continue
            dep_cnt[r["deployment"]] = dep_cnt.get(r["deployment"], 0) + 1
            chosen.append(r)
            chosen_objs.add(r["gcs_object"])
        selected.extend(chosen)
    return selected


def download_and_verify(obj_name: str, expected_size: int, expected_md5_b64: str, dst: pathlib.Path) -> tuple[str, int]:
    url = BUCKET_PUB + urllib.parse.quote(obj_name)
    req = urllib.request.Request(url, headers={"User-Agent": "whales2human-t04/1.0"})
    for attempt in range(3):
        h_sha = hashlib.sha256()
        h_md5 = hashlib.md5()
        nbytes = 0
        try:
            with urllib.request.urlopen(req, timeout=180) as resp, open(dst, "wb") as f:
                if resp.status != 200:
                    raise OSError(f"HTTP {resp.status}")
                while True:
                    chunk = resp.read(1 << 20)
                    if not chunk:
                        break
                    f.write(chunk)
                    h_sha.update(chunk)
                    h_md5.update(chunk)
                    nbytes += len(chunk)
            if expected_size > 0 and nbytes != expected_size:
                raise ValueError(f"size_mismatch:{nbytes}!={expected_size}")
            got_md5 = base64.b64encode(h_md5.digest()).decode("ascii")
            if expected_md5_b64 and got_md5 != expected_md5_b64:
                raise ValueError(f"md5_mismatch:{got_md5}!={expected_md5_b64}")
            return h_sha.hexdigest(), nbytes
        except Exception:
            if attempt == 2:
                raise
            time.sleep(2.0 * (attempt + 1))
    raise RuntimeError("unreachable")


def _safe_single_filename(raw_name: str) -> str:
    """Validate that a schedule filename is a single safe basename with no path traversal."""
    if not raw_name or "\x00" in raw_name or "/" in raw_name or "\\" in raw_name:
        raise ValueError(f"invalid_schedule_filename:{raw_name!r}")
    p = pathlib.PurePosixPath(raw_name)
    if p.is_absolute() or len(p.parts) != 1 or p.name in ("", ".", ".."):
        raise ValueError(f"invalid_schedule_filename:{raw_name!r}")
    return p.name


def _stage_b_worker(task: tuple[dict, str, set[str]]) -> tuple[dict, list[dict], list[dict]]:
    row, tmp_dir, dep_blocked = task
    t0 = time.time()
    try:
        safe_name = _safe_single_filename(row["file_name"])
        with tempfile.TemporaryDirectory(prefix="task_", dir=tmp_dir) as task_dir:
            task_root = pathlib.Path(task_dir).resolve()
            dst = task_root / safe_name
            if dst.parent != task_root:
                raise ValueError(f"invalid_schedule_filename:{row['file_name']!r}")
            sha, nbytes = download_and_verify(row["gcs_object"], int(row["size_bytes"]), row["gcs_md5"], dst)
            tracks, n_blocks = process_local_flac(
                dst, row["stratum"], row["basin"], row["deployment"], row["iso_week"],
                row["date_utc"], float(row["z_h_m"]), float(row["h_bot_m"]), sha,
                h_bot_source=row.get("h_bot_source", "metadata_json"),
                blocked_dates=dep_blocked,
            )
            bridge = extract_bridge_calls(dst, sha, float(row["z_h_m"]), float(row["h_bot_m"])) if row["stratum"] == "C" else []
        proc = {
            "stratum": row["stratum"], "basin": row["basin"], "deployment": row["deployment"],
            "iso_week": row["iso_week"], "date_utc": row["date_utc"], "file_name": safe_name,
            "gcs_object": row["gcs_object"], "size_bytes": str(nbytes), "gcs_md5": row["gcs_md5"],
            "file_sha256": sha, "n_blocks": str(n_blocks), "n_tracks": str(len(tracks)),
            "elapsed_s": f"{time.time() - t0:.1f}", "error": "",
        }
        return proc, tracks, bridge
    except Exception as exc:
        proc = {
            "stratum": row["stratum"], "basin": row["basin"], "deployment": row["deployment"],
            "iso_week": row["iso_week"], "date_utc": row["date_utc"], "file_name": row["file_name"],
            "gcs_object": row["gcs_object"], "size_bytes": "0", "gcs_md5": row["gcs_md5"],
            "file_sha256": "", "n_blocks": "0", "n_tracks": "0",
            "elapsed_s": f"{time.time() - t0:.1f}", "error": str(exc),
        }
        return proc, [], []


def write_tsv(path: pathlib.Path, fieldnames: list[str], rows: list[dict]) -> None:
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main() -> int:
    ap = argparse.ArgumentParser(description="Frozen T04 social-coda dual-path IPI pipeline")
    ap.add_argument("--schedule", type=pathlib.Path, required=True)
    ap.add_argument("--out-dir", type=pathlib.Path, required=True)
    ap.add_argument("--screen-workers", type=int, default=16)
    ap.add_argument("--proc-workers", type=int, default=4)
    args = ap.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)

    sched_opener = (lambda p: gzip.open(p, "rt", encoding="utf-8", newline="")) if args.schedule.suffix == ".gz" else (lambda p: p.open(encoding="utf-8", newline=""))
    with sched_opener(args.schedule) as f:
        sched = list(csv.DictReader(f, delimiter="\t"))
    for r in sched:
        _safe_single_filename(r["file_name"])
    ab_sched = [r for r in sched if r["stratum"] in ("A", "B")]
    c_sched = [r for r in sched if r["stratum"] == "C"]

    screen_path = args.out_dir / "screen.tsv"
    print(f"[Stage A] Screening {len(ab_sched)} Stratum A/B files ({args.screen_workers} threads)...", flush=True)
    t0 = time.time()
    screen_rows: list[dict] = []
    hits = 0
    errs = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.screen_workers) as ex:
        for done, res in enumerate(ex.map(stage_a_screen_one, ab_sched), 1):
            screen_rows.append(res)
            if res["screen_err"]:
                errs += 1
            elif int(res["screen_pass"]) == 1:
                hits += 1
            if done % 200 == 0 or done == len(ab_sched):
                print(f"  Stage A {done}/{len(ab_sched)} hits={hits} errs={errs} ({time.time() - t0:.1f}s)", flush=True)
    s_fields = ["stratum", "deployment", "file_name", "screen_dur_s", "screen_sw_clicks", "screen_fast_gaps", "screen_pass", "screen_err"]
    write_tsv(screen_path, s_fields, [{k: r[k] for k in s_fields} for r in screen_rows])
    if ab_sched and errs / float(len(ab_sched)) > STAGE_A_MAX_ERR_FRAC:
        raise RuntimeError(f"Stage A failed closed: {errs}/{len(ab_sched)} errors exceed {STAGE_A_MAX_ERR_FRAC:.0%}")

    selected = select_stage_b(screen_rows) + c_sched
    print(f"[Stage B] Selected {len(selected)} files (incl. {len(c_sched)} Stratum C bridge files)", flush=True)
    proc_fields = [
        "stratum", "basin", "deployment", "iso_week", "date_utc", "file_name",
        "gcs_object", "size_bytes", "gcs_md5", "file_sha256", "n_blocks", "n_tracks", "elapsed_s", "error",
    ]
    proc_rows: list[dict] = []
    track_rows: list[dict] = []
    bridge_rows: list[dict] = []
    blocked_map: dict[str, set[str]] = {}
    repo_root = pathlib.Path(__file__).resolve().parents[2]
    if (repo_root / "experiments/who-calls-next/stretches.csv").is_file():
        sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
        import build_schedule
        _u, blocked_map, _bg = build_schedule.load_prior_exclusions(repo_root)
    with tempfile.TemporaryDirectory(prefix="w2h_t04_") as tmp_dir:
        with concurrent.futures.ProcessPoolExecutor(max_workers=args.proc_workers) as ex:
            tasks = [(r, tmp_dir, blocked_map.get(r["deployment"], set())) for r in selected]
            for done, (pr, trs, brs) in enumerate(ex.map(_stage_b_worker, tasks), 1):
                proc_rows.append(pr)
                track_rows.extend(trs)
                bridge_rows.extend(brs)
                print(f"  [Stage B {done}/{len(selected)}] {pr['stratum']} {pr['deployment']} {pr['file_name']} -> {pr['n_tracks']} tracks ({pr['elapsed_s']}s) {pr['error']}", flush=True)
                if done % 5 == 0 or done == len(selected):
                    write_tsv(args.out_dir / "processed.tsv", proc_fields, proc_rows)
                    write_tsv(args.out_dir / "tracks.tsv", TRACK_FIELDS, track_rows)
                    write_tsv(args.out_dir / "bridge_calls.tsv", BRIDGE_FIELDS, bridge_rows)
    n_b_err = sum(1 for r in proc_rows if r["error"])
    n_c_err = sum(1 for r in proc_rows if r["stratum"] == "C" and r["error"])
    print(f"[Stage B] Done: {len(proc_rows)} files ({n_b_err} errors, {n_c_err} Stratum-C), {len(track_rows)} tracks, {len(bridge_rows)} bridge calls", flush=True)
    if n_c_err > 0:
        print(f"FAIL CLOSED: {n_c_err} Stratum C bridge file(s) failed", flush=True)
        return 1
    if proc_rows and n_b_err / float(len(proc_rows)) > STAGE_B_MAX_ERR_FRAC:
        print(f"FAIL CLOSED: Stage B error rate {n_b_err}/{len(proc_rows)} exceeds {STAGE_B_MAX_ERR_FRAC:.0%}", flush=True)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
