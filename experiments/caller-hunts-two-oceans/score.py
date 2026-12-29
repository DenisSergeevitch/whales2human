#!/usr/bin/env python3
"""Two-ocean coda-to-hunt onset scorer (SRHGOM + SPIPAN200) with IPI caller lock.

Frozen plan: experiments/caller-hunts-two-oceans/plan.md
Streams byte ranges strictly in RAM via HTTP Range + ffmpeg (zero raw audio saved).
Usage:
  python3 -I experiments/caller-hunts-two-oceans/score.py --ocean gulf|pacific|both --out-dir OUT
  python3 -I experiments/caller-hunts-two-oceans/score.py --check-only --out-dir OUT
"""
import argparse
import csv
import datetime
import http.client
import json
import math
import pathlib
import subprocess
import sys
import time
import urllib.parse
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from scipy.signal import butter, firwin, hilbert, sosfilt

HERE = pathlib.Path(__file__).resolve().parent
EXP_ROOT = HERE.parent

BUCKETS = {
    "gulf": "https://storage.googleapis.com/noaa-passive-bioacoustic/boem/audio/boem_ngomexpam/rockhopper/",
    "pacific": "https://storage.googleapis.com/noaa-passive-bioacoustic/pifsc/audio/pipan_200/",
}

# Frozen detector parameters (gulf-mended 64-bit energy, sperm-whale colour gate)
Q_DECIM = 4
FIR_TAPS = 56
LP_HZ = 20500.0
HP_HZ = 2500.0
WIN_ENERGY = 10
NOISE_HOP = 1028
PRIMARY_DB = 18.0
FAINT_DB = 12.0
REFRACT_S = 0.004
COLOUR_MAX_DB = -4.0
COPY_COLLAPSE_S = 0.12
IPI_CLICK_COLLAPSE_S = 0.020

# Frozen T-4223 scoring parameters
SILENT_PRE_S = 45.0
FORECAST_DELAY_S = 3.0
HUNT_MAX_S = 30.0
STEADY_WIN_S = 15.0
MIN_REG_IV = 6
IV_MIN_S = 0.4
IV_MAX_S = 2.0
IV_REL_TOL = 0.25
SLOW_MIN_S = 0.12
SLOW_MAX_S = 0.40
BOUT_GAP_S = 60.0
ROW_COOLDOWN_S = 30.0
ROW_EX_PRE_S = 0.01
ROW_EX_POST_S = 0.12
WIN_LEN_S = 360.0

# Frozen IPI parameters (Q3)
IPI_PRE_S = 0.002
IPI_POST_S = 0.012
IPI_MIN_MS = 2.0
IPI_MAX_MS = 9.0
IPI_EXCL_MS = 0.3
IPI_MIN_SNR = 3.0
IPI_MIN_CLICKS = 3
IPI_MAX_MAD_MS = 0.15
IPI_MATCH_MS = 0.15

# Permutation / bootstrap parameters
N_SHIFT_DRAWS = 9999
N_SIGN_DRAWS = 9999
N_BOOT_DRAWS = 2000
N_IPI_PERM = 10000

CRC = []
for _a in range(256):
    _c = _a
    for _ in range(8):
        _c = ((_c << 1) ^ 7) & 255 if _c & 128 else _c << 1
    CRC.append(_c)


# ------------------------------------------------------------------ FLAC streaming
def fetch_range(url, a, b):
    u = urllib.parse.urlsplit(url)
    err = None
    for k in range(6):
        conn = None
        try:
            conn = http.client.HTTPSConnection(u.hostname, timeout=120)
            conn.request("GET", u.path, headers={"Range": f"bytes={a}-{b - 1}"})
            r = conn.getresponse()
            d = r.read()
            if r.status not in (200, 206) or len(d) != b - a:
                raise OSError(f"HTTP {r.status}, {len(d)} of {b - a} bytes")
            return d
        except Exception as e:
            err = e
            time.sleep(0.5 + 1.5 * k)
        finally:
            if conn is not None:
                try:
                    conn.close()
                except Exception:
                    pass
    raise err


def parse_flac_head(url):
    b = fetch_range(url, 0, 200000)
    if b[:4] != b"fLaC":
        raise ValueError("Invalid FLAC header")
    p = 4
    info = None
    while True:
        t = b[p]
        n = int.from_bytes(b[p + 1 : p + 4], "big")
        if (t & 127) == 0:
            info = b[p + 4 : p + 4 + n]
        p += 4 + n
        if t >> 7:
            break
    block = int.from_bytes(info[:2], "big")
    fs = (info[10] << 12) | (info[11] << 4) | (info[12] >> 4)
    total_samples = int.from_bytes(info[13:18], "big") & ((1 << 36) - 1)
    mark = b[p : p + 4]
    return p, mark, info, block, fs, total_samples


def find_frames(b, mark):
    o = []
    i = b.find(mark)
    more = {12: 1, 13: 2, 14: 2}.get(mark[2] & 15, 0) + {6: 1, 7: 2}.get(mark[2] >> 4, 0)
    while 0 <= i < len(b) - 12:
        c = b[i + 4]
        n = 1 if c < 0x80 else 2 if c >> 5 == 6 else 3 if c >> 4 == 14 else 4 if c >> 3 == 30 else 0
        if n and i + 4 + n + more < len(b):
            v = c if n == 1 else c & (0xFF >> (n + 1))
            for k in range(1, n):
                v = (v << 6) | (b[i + 4 + k] & 63)
            s = 0
            for x in b[i : i + 4 + n + more]:
                s = CRC[s ^ x]
            if s == b[i + 4 + n + more]:
                o.append((i, v))
        i = b.find(mark, i + 2)
    return [x for x in o if sum(abs(x[1] - y[1]) <= len(b) // 1000 + 2 for y in o) > len(o) / 2]


def locate_byte(url, size, head_tuple, t):
    p0, mark, info, block, fs, total_samples = head_tuple
    dur = total_samples / fs
    if t <= 0.5:
        return p0
    lo, hi = (p0, 0.0), (size, dur)
    for _ in range(14):
        g = int(
            min(
                max(lo[0] + (hi[0] - lo[0]) * (t - 0.25 - lo[1]) / max(hi[1] - lo[1], 1e-6), lo[0]),
                max(lo[0], hi[0] - 9000),
            )
        )
        f = find_frames(fetch_range(url, g, min(size, g + 30000)), mark)
        if not f:
            break
        at, u = g + f[0][0], f[0][1] * block / fs
        if t - 0.5 <= u <= t:
            return at
        if u < t:
            lo = (at, u)
        else:
            hi = (at, u)
    return lo[0]


def fetch_window_audio(url, size, t0, t1):
    h = parse_flac_head(url)
    p0, mark, info, block, fs, total_samples = h
    dur = total_samples / fs
    a = locate_byte(url, size, h, max(0.0, t0))
    first = a <= p0
    a = 0 if first else a
    b = size if t1 >= dur - 1.0 else min(size, locate_byte(url, size, h, t1 + 0.6) + 30000)
    raw = fetch_range(url, a, b)
    fa = [(p0, 0)] if first else find_frames(raw[:200000], mark)
    q = max(0, len(raw) - 200000)
    fz = find_frames(raw[q:], mark)
    if not fa or not fz or fz[-1][1] <= fa[0][1]:
        raise RuntimeError(f"FLAC frame span not found for {url}")
    (o, v), (p_end, u) = fa[0], fz[-1]
    n_samp = (u - v) * block
    hdr = bytearray(info)
    hdr[13] = (hdr[13] & 0xF0) | (n_samp >> 32)
    hdr[14:18] = (n_samp & 0xFFFFFFFF).to_bytes(4, "big")
    hdr[18:34] = bytes(16)
    flac_bytes = b"fLaC\x80" + len(hdr).to_bytes(3, "big") + bytes(hdr) + raw[o : q + p_end]
    proc = subprocess.run(
        ["ffmpeg", "-v", "error", "-f", "flac", "-i", "pipe:0", "-f", "f32le", "-ac", "1", "pipe:1"],
        input=flac_bytes,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=True,
    )
    x = np.frombuffer(proc.stdout, dtype=np.float32)
    return x, v * block / fs, fs


# ------------------------------------------------------------------ Click detection & IPI
def _sliding_energy_f64(y, w):
    y2 = y.astype(np.float64) ** 2
    cs = np.empty(len(y2) + 1, dtype=np.float64)
    cs[0] = 0.0
    np.cumsum(y2, out=cs[1:])
    idx = np.arange(len(y2))
    lo = np.maximum(0, idx - w // 2)
    hi = np.minimum(len(y2), lo + w)
    e = (cs[hi] - cs[lo]) / float(w)
    return np.maximum(e, 1e-20)


def _detect_peaks(e, noise_block, bin_step, snr_db, refract_samp):
    thr = (10.0 ** (snr_db / 10.0)) * noise_block[np.minimum(np.arange(len(e)) // bin_step, len(noise_block) - 1)]
    cand = np.flatnonzero(e >= thr)
    if len(cand) == 0:
        return np.zeros(0, dtype=np.int64)
    order = cand[np.argsort(-e[cand], kind="mergesort")]
    keep = np.zeros(len(e), dtype=np.bool_)
    blocked = np.zeros(len(e), dtype=np.bool_)
    out = []
    n = len(e)
    for idx in order:
        if blocked[idx]:
            continue
        out.append(idx)
        keep[idx] = True
        blocked[max(0, idx - refract_samp) : min(n, idx + refract_samp + 1)] = True
    out.sort()
    return np.asarray(out, dtype=np.int64)


def _colour_db(x_full, peaks_dec, fs):
    if len(peaks_dec) == 0:
        return np.zeros(0, dtype=np.float64)
    n_fft = 512
    starts = np.clip(peaks_dec * Q_DECIM - 128, 0, max(0, len(x_full) - n_fft))
    win = np.hanning(n_fft).astype(np.float32)
    segs = x_full[starts[:, None] + np.arange(n_fft)] * win
    mag2 = np.abs(np.fft.rfft(segs, axis=1)) ** 2
    freqs = np.fft.rfftfreq(n_fft, 1.0 / fs)
    hi = np.maximum(
        mag2[:, (freqs >= 25e3) & (freqs < 40e3)].sum(axis=1),
        mag2[:, (freqs >= 40e3) & (freqs < 60e3)].sum(axis=1),
    )
    lo = np.maximum(
        mag2[:, (freqs >= 6e3) & (freqs < 10e3)].sum(axis=1),
        mag2[:, (freqs >= 10e3) & (freqs < 16e3)].sum(axis=1),
    )
    return 10.0 * np.log10(np.maximum(hi, 1e-20)) - 10.0 * np.log10(np.maximum(lo, 1e-20))


def _collapse_copies(t_arr, min_gap=COPY_COLLAPSE_S):
    if len(t_arr) == 0:
        return t_arr, np.zeros(0, dtype=np.int64)
    keep = [0]
    last = t_arr[0]
    for i in range(1, len(t_arr)):
        if t_arr[i] - last > min_gap:
            keep.append(i)
            last = t_arr[i]
    idx = np.asarray(keep, dtype=np.int64)
    return t_arr[idx], idx


def extract_click_ipi_ms(x_hp_full, fs, t_peak_s):
    """Hilbert-envelope autocorrelation IPI in [2.0, 9.0] ms with SNR >= 3.0."""
    i0 = int(round((t_peak_s - IPI_PRE_S) * fs))
    i1 = int(round((t_peak_s + IPI_POST_S) * fs))
    if i0 < 0 or i1 > len(x_hp_full) or i1 - i0 < int(0.012 * fs):
        return None
    seg = x_hp_full[i0:i1].astype(np.float64)
    env = np.abs(hilbert(seg))
    env -= env.mean()
    n = len(env)
    f = np.fft.rfft(env, n=2 * n)
    ac = np.fft.irfft(f * np.conj(f), n=2 * n)[:n]
    if ac[0] <= 1e-20:
        return None
    ac /= ac[0]
    l0 = int(round(IPI_MIN_MS * 1e-3 * fs))
    l1 = min(n - 1, int(round(IPI_MAX_MS * 1e-3 * fs)))
    if l1 <= l0 + 5:
        return None
    sl = ac[l0 : l1 + 1]
    pk = int(np.argmax(sl))
    pk_val = float(sl[pk])
    excl = int(round(IPI_EXCL_MS * 1e-3 * fs))
    mask = np.ones(len(sl), dtype=np.bool_)
    mask[max(0, pk - excl) : min(len(sl), pk + excl + 1)] = False
    bg = sl[mask]
    if len(bg) < 10:
        return None
    med_bg = float(np.median(bg))
    mad_bg = float(np.median(np.abs(bg - med_bg)))
    snr = (pk_val - med_bg) / max(1.4826 * mad_bg, 1e-9)
    if snr < IPI_MIN_SNR:
        return None
    return (l0 + pk) / fs * 1000.0


def summarize_ipi(vals):
    if len(vals) < IPI_MIN_CLICKS:
        return None
    arr = np.asarray(vals, dtype=np.float64)
    med = float(np.median(arr))
    mad = float(np.median(np.abs(arr - med)))
    if mad > IPI_MAX_MAD_MS:
        return None
    return med


def detect_clicks_in_window(x_full, fs):
    """Return uncollapsed primary click times, faint click times, and full-rate HPF waveform.

    Multipath <=0.12 s collapse is applied strictly inside steady-window regular-interval
    counting (matching T-4223 Rules 5-6), preserving fast-coda clicks for Q3 IPI and
    uncollapsed peaks for causal slow-click checks.
    """
    fir = firwin(FIR_TAPS, LP_HZ, fs=fs, window=("kaiser", 6.0)).astype(np.float32)
    y_lp = np.convolve(x_full, fir, mode="same")[::Q_DECIM].astype(np.float32)
    fs_d = fs / Q_DECIM
    sos_d = butter(4, HP_HZ, btype="high", fs=fs_d, output="sos")
    y_hp = sosfilt(sos_d, y_lp)
    e = _sliding_energy_f64(y_hp, WIN_ENERGY)
    bin_step = 12
    n_b = len(e) // bin_step
    if n_b < 8:
        return np.zeros(0), np.zeros(0), np.zeros(0, dtype=np.float32)
    b_max = e[: n_b * bin_step].reshape(n_b, bin_step).max(axis=1)
    m = n_b // NOISE_HOP + 1
    md = np.array(
        [np.median(b_max[max(0, k * NOISE_HOP - 4 * NOISE_HOP) : min(n_b, k * NOISE_HOP + 4 * NOISE_HOP) : 7]) for k in range(m)],
        dtype=np.float64,
    )
    noise_block = np.interp(np.arange(n_b), np.arange(m) * NOISE_HOP, md)
    refract = max(1, int(round(REFRACT_S * fs_d)))

    p_prim = _detect_peaks(e, noise_block, bin_step, PRIMARY_DB, refract)
    col_p = _colour_db(x_full, p_prim, fs)
    t_prim = p_prim[col_p <= COLOUR_MAX_DB] / fs_d

    p_faint = _detect_peaks(e, noise_block, bin_step, FAINT_DB, refract)
    col_f = _colour_db(x_full, p_faint, fs)
    t_faint = p_faint[col_f <= COLOUR_MAX_DB] / fs_d

    # Full-rate HPF retained strictly for lazy Q3 IPI extraction on Q1 hits
    sos_full = butter(4, HP_HZ, btype="high", fs=fs, output="sos")
    x_hp_full = sosfilt(sos_full, x_full)
    return t_prim, t_faint, x_hp_full


# ------------------------------------------------------------------ T-4223 core logic (pure!)
def regular_interval_endpoints(t, t_lo=None, t_hi=None):
    """Return sorted (ra, rb) arrays of regular intervals (T-4223 Rule 4-5).

    Applies <=0.12 s multipath copy collapse strictly inside steady-window interval
    counting. When t_lo/t_hi are given, pads the slice by ±40 clicks before collapsing
    so the ±6 neighbor rolling-median window matches the full-array result exactly.
    """
    if len(t) < 2:
        return np.zeros(0, dtype=np.float64), np.zeros(0, dtype=np.float64)
    if t_lo is not None and t_hi is not None:
        i0 = max(0, int(np.searchsorted(t, t_lo, side="left")) - 40)
        i1 = min(len(t), int(np.searchsorted(t, t_hi, side="right")) + 40)
        ts, _ = _collapse_copies(t[i0:i1], COPY_COLLAPSE_S)
    else:
        ts, _ = _collapse_copies(t, COPY_COLLAPSE_S)
    if len(ts) < 2:
        return np.zeros(0, dtype=np.float64), np.zeros(0, dtype=np.float64)
    g = np.diff(ts)
    m = len(g)
    # Fast exact 11-element rolling median
    if m <= 11:
        meds = np.array([np.median(g[max(0, i - 5) : min(m, i + 6)]) for i in range(m)], dtype=np.float64)
    else:
        meds = np.empty(m, dtype=np.float64)
        for i in range(5):
            meds[i] = np.median(g[: i + 6])
        for i in range(m - 5, m):
            meds[i] = np.median(g[i - 5 :])
        win = np.lib.stride_tricks.sliding_window_view(g, 11)
        meds[5 : m - 5] = np.median(win, axis=1)
    mask = (meds > IV_MIN_S) & (meds < IV_MAX_S) & (np.abs(g - meds) < IV_REL_TOL * meds)
    return ts[:-1][mask], ts[1:][mask]


def regular_interval_starts(t):
    """Return sorted start times of intervals that are regular (T-4223 Rule 4)."""
    ra, _ = regular_interval_endpoints(t)
    return ra


def _steady_in_range(ra, rb, s_lo, s_hi):
    """Return (has_steady, first_start_s) for integer s in [s_lo, s_hi]."""
    if s_hi < s_lo or len(ra) < MIN_REG_IV:
        return False, None
    s_grid = np.arange(s_lo, s_hi + 1, dtype=np.float64)
    lo = np.searchsorted(ra, s_grid, side="left")
    hi = np.searchsorted(rb, s_grid + STEADY_WIN_S, side="right")
    hits = np.flatnonzero((hi - lo) >= MIN_REG_IV)
    if len(hits) == 0:
        return False, None
    return True, int(s_grid[hits[0]])


def steady_window_flags(t, win_len=WIN_LEN_S, s_lo=0, s_hi=None):
    """Boolean array for integer seconds s in [s_lo, s_hi]: True if [s, s+15] has >= 6 regular intervals."""
    max_s = max(0, int(win_len) - int(STEADY_WIN_S))
    if s_hi is None:
        s_hi = max_s
    s_lo = max(0, int(s_lo))
    s_hi = min(max_s, int(s_hi))
    n_s = max(0, s_hi - s_lo + 1)
    flags = np.zeros(n_s, dtype=np.bool_)
    if n_s == 0 or len(t) < MIN_REG_IV + 1:
        return flags
    ra, rb = regular_interval_endpoints(t, s_lo, s_hi + STEADY_WIN_S)
    if len(ra) < MIN_REG_IV:
        return flags
    s_grid = np.arange(s_lo, s_hi + 1, dtype=np.float64)
    lo = np.searchsorted(ra, s_grid, side="left")
    hi = np.searchsorted(rb, s_grid + STEADY_WIN_S, side="right")
    flags[:] = (hi - lo) >= MIN_REG_IV
    return flags


def exclude_row_clicks(t_clicks, rows_to_exclude):
    """Drop clicks inside [a - 0.01, z + 0.12] for each (a, z) in rows_to_exclude."""
    if len(t_clicks) == 0 or not rows_to_exclude:
        return t_clicks
    keep = np.ones(len(t_clicks), dtype=np.bool_)
    for a, z in rows_to_exclude:
        i0 = int(np.searchsorted(t_clicks, a - ROW_EX_PRE_S, side="left"))
        i1 = int(np.searchsorted(t_clicks, z + ROW_EX_POST_S, side="right"))
        if i1 > i0:
            keep[i0:i1] = False
    return t_clicks[keep]


def has_slow_click_causal(t_clicks_before_cutoff, win_lo, win_hi):
    """True if any click in [win_lo, win_hi) has no neighbor within (0.12, 0.40] s among clicks < cutoff."""
    if len(t_clicks_before_cutoff) == 0:
        return False
    w0 = int(np.searchsorted(t_clicks_before_cutoff, win_lo, side="left"))
    w1 = int(np.searchsorted(t_clicks_before_cutoff, win_hi, side="left"))
    if w1 <= w0:
        return False
    # Only need clicks within [win_lo - SLOW_MAX_S, win_hi + SLOW_MAX_S] to check neighbors
    n0 = int(np.searchsorted(t_clicks_before_cutoff, win_lo - SLOW_MAX_S - 1e-9, side="left"))
    n1 = int(np.searchsorted(t_clicks_before_cutoff, win_hi + SLOW_MAX_S + 1e-9, side="right"))
    local = t_clicks_before_cutoff[n0:n1]
    for i in range(w0, w1):
        ti = t_clicks_before_cutoff[i]
        d = np.abs(local - ti)
        if not np.any((d > SLOW_MIN_S) & (d <= SLOW_MAX_S)):
            return True
    return False


def has_steady_wholly_in(flags, t_lo, t_hi):
    """True if any 15 s steady window [s, s+15] satisfies t_lo <= s and s + 15 <= t_hi."""
    s_lo = max(0, int(math.ceil(t_lo)))
    s_hi = min(len(flags) - 1, int(math.floor(t_hi - STEADY_WIN_S)))
    if s_hi < s_lo:
        return False
    return bool(np.any(flags[s_lo : s_hi + 1]))


def has_steady_starting_in(flags, t_lo, t_hi):
    """True if any 15 s steady window starts at whole second s in [t_lo, t_hi]."""
    s_lo = max(0, int(math.ceil(t_lo)))
    s_hi = min(len(flags) - 1, int(math.floor(t_hi)))
    if s_hi < s_lo:
        return False
    return bool(np.any(flags[s_lo : s_hi + 1]))


def eval_call_forward(t_clicks, all_rows, call_a, call_z, causal_rows_only=False, win_len=WIN_LEN_S):
    """Return (is_silent, hunt_begins, first_steady_start_s) for forward direction.

    When causal_rows_only=True, eligibility uses STRICTLY clicks < call_z + 3.0 and rows with z <= call_z.
    """
    cutoff = call_z + FORECAST_DELAY_S
    max_s = max(0, int(win_len) - int(STEADY_WIN_S))
    pre_lo = max(0, int(math.ceil(call_a - SILENT_PRE_S)))
    pre_hi = min(max_s, int(math.floor(cutoff - STEADY_WIN_S)))
    if causal_rows_only:
        rows_known = [(ra, rz) for ra, rz in all_rows if rz <= call_z and rz >= call_a - SILENT_PRE_S - 10.0]
    else:
        rows_known = [(ra, rz) for ra, rz in all_rows if rz >= call_a - SILENT_PRE_S - 10.0 and ra <= cutoff + 10.0]
    i_end = int(np.searchsorted(t_clicks, cutoff, side="left"))
    i_beg = max(0, int(np.searchsorted(t_clicks, call_a - SILENT_PRE_S - 10.0, side="left")) - 40)
    t_known = exclude_row_clicks(t_clicks[i_beg:i_end], rows_known)
    ra_pre, rb_pre = regular_interval_endpoints(t_known, pre_lo, pre_hi + STEADY_WIN_S)
    has_pre, _ = _steady_in_range(ra_pre, rb_pre, pre_lo, pre_hi)
    if has_pre:
        return False, False, None
    if has_slow_click_causal(t_known, call_z, cutoff):
        return False, False, None
    # Outcome: with all known rows excluded (matching T-4223 Rule 7)
    out_lo = max(0, int(math.ceil(call_z + FORECAST_DELAY_S)))
    out_hi = min(max_s, int(math.floor(call_z + HUNT_MAX_S)))
    if out_hi < out_lo:
        return True, False, None
    j_beg = max(0, int(np.searchsorted(t_clicks, out_lo - 10.0, side="left")) - 40)
    j_end = min(len(t_clicks), int(np.searchsorted(t_clicks, out_hi + STEADY_WIN_S + 10.0, side="right")) + 40)
    rows_out = [(ra, rz) for ra, rz in all_rows if rz >= out_lo - 15.0 and ra <= out_hi + STEADY_WIN_S + 15.0]
    t_out = exclude_row_clicks(t_clicks[j_beg:j_end], rows_out)
    ra_out, rb_out = regular_interval_endpoints(t_out, out_lo, out_hi + STEADY_WIN_S)
    has_hit, first_s = _steady_in_range(ra_out, rb_out, out_lo, out_hi)
    return True, has_hit, first_s


def eval_call_reverse(t_clicks, all_rows, call_a, call_z, causal_rows_only=False, win_len=WIN_LEN_S):
    """Exact time-reversed mirror image (t -> win_len - t)."""
    rt = win_len - t_clicks[::-1]
    rrows = [(win_len - rz, win_len - ra) for ra, rz in all_rows]
    ra, rz = win_len - call_z, win_len - call_a
    sil, hit, _ = eval_call_forward(rt, rrows, ra, rz, causal_rows_only, win_len)
    return sil, hit


def select_q2_forecasts(rows, reverse=False):
    """Select causal Q2 rows with 30 s cooldown (T-4223 Rule 2)."""
    if not reverse:
        ordered = sorted(rows, key=lambda r: (r[1], r[0]))
        kept = []
        last_z = None
        for a, z in ordered:
            if last_z is None or a - last_z >= ROW_COOLDOWN_S:
                kept.append((a, z))
                last_z = z
        return kept
    ordered = sorted(rows, key=lambda r: (-r[0], -r[1]))
    kept = []
    last_a = None
    for a, z in ordered:
        if last_a is None or last_a - z >= ROW_COOLDOWN_S:
            kept.append((a, z))
            last_a = a
    return kept


def _precompute_q1_steady_cs(t_clean_ext, ext_len):
    """Precompute prefix sum of per-second steady-window flags on t_clean_ext."""
    steady = steady_window_flags(t_clean_ext, win_len=ext_len)
    cs_steady = np.empty(len(steady) + 1, dtype=np.int64)
    cs_steady[0] = 0
    np.cumsum(steady, out=cs_steady[1:])
    return cs_steady


def shift_profile(t_clicks, all_rows, calls_to_score, causal_rows_only=False, reverse=False, win_len=WIN_LEN_S):
    """Compute per-shift hit count across integer shifts s in 0..int(win_len)-1.

    At s == 0 evaluates directly unwrapped (manifest guarantees 45 s edge room).
    For s > 0 uses circularly extended sorted array t_ext = [t_clicks, t_clicks + win_len]
    (exact modular equivalence, zero re-sorting).
    """
    n_shifts = int(win_len)
    # First evaluate s = 0 strictly unwrapped
    obs_silent = 0
    obs_hits = 0
    for ca, cz in calls_to_score:
        if reverse:
            sil, hit = eval_call_reverse(t_clicks, all_rows, ca, cz, causal_rows_only, win_len)
        else:
            sil, hit, _ = eval_call_forward(t_clicks, all_rows, ca, cz, causal_rows_only, win_len)
        if sil:
            obs_silent += 1
            obs_hits += int(hit)
    if obs_silent == 0:
        return 0, 0, []

    valid_hits = [obs_hits]
    ext_len = 2.0 * win_len
    if reverse:
        t_base = win_len - t_clicks[::-1]
        r_base = sorted([(win_len - rz, win_len - ra) for ra, rz in all_rows])
        c_base = [(win_len - cz, win_len - ca) for ca, cz in calls_to_score]
    else:
        t_base = t_clicks
        r_base = sorted(all_rows)
        c_base = list(calls_to_score)

    t_ext = np.r_[t_base, t_base + win_len]
    rows_ext = r_base + [(ra + win_len, rz + win_len) for ra, rz in r_base]

    if not causal_rows_only:
        # Exact vectorized shift lookups on precomputed clean circular stream
        t_clean_ext = exclude_row_clicks(t_ext, rows_ext)
        cs_steady = _precompute_q1_steady_cs(t_clean_ext, ext_len)
        max_s = len(cs_steady) - 2
        shifts = np.arange(1, n_shifts, dtype=np.float64)
        all_sil = np.ones(len(shifts), dtype=np.bool_)
        sh_hits = np.zeros(len(shifts), dtype=np.int64)
        has_clicks = len(t_clean_ext) > 0
        for ca, cz in c_base:
            cas = ca + shifts
            czs = cz + shifts
            cutoffs = czs + FORECAST_DELAY_S
            pre_lo = np.maximum(0, np.ceil(cas - SILENT_PRE_S).astype(np.int64))
            pre_hi = np.minimum(max_s, np.floor(cutoffs - STEADY_WIN_S).astype(np.int64))
            bad_pre = (pre_hi >= pre_lo) & ((cs_steady[pre_hi + 1] - cs_steady[pre_lo]) > 0)
            all_sil &= ~bad_pre
            if has_clicks:
                w0s = np.searchsorted(t_clean_ext, czs, side="left")
                w1s = np.searchsorted(t_clean_ext, cutoffs, side="left")
                for idx in np.flatnonzero(all_sil & (w1s > w0s)):
                    w0, w1 = int(w0s[idx]), int(w1s[idx])
                    n0 = int(np.searchsorted(t_clean_ext, czs[idx] - SLOW_MAX_S - 1e-9, side="left"))
                    local = t_clean_ext[n0:w1]
                    for i in range(w0, w1):
                        d = np.abs(local - t_clean_ext[i])
                        if not np.any((d > SLOW_MIN_S) & (d <= SLOW_MAX_S)):
                            all_sil[idx] = False
                            break
            out_lo = np.maximum(0, np.ceil(cutoffs).astype(np.int64))
            out_hi = np.minimum(max_s, np.floor(czs + HUNT_MAX_S).astype(np.int64))
            hit_mask = all_sil & (out_hi >= out_lo) & ((cs_steady[out_hi + 1] - cs_steady[out_lo]) > 0)
            sh_hits += hit_mask.astype(np.int64)
        valid_hits.extend(int(v) for v in sh_hits[all_sil])
        return obs_silent, obs_hits, valid_hits

    # Causal Q2 shifts: local sliced evaluation on t_ext (already sorted!)
    for s in range(1, n_shifts):
        all_sil = True
        sh_hits = 0
        for ca, cz in c_base:
            sil, hit, _ = eval_call_forward(t_ext, rows_ext, ca + s, cz + s, True, ext_len)
            if not sil:
                all_sil = False
                break
            sh_hits += int(hit)
        if all_sil:
            valid_hits.append(sh_hits)
    return obs_silent, obs_hits, valid_hits


def score_collection(win_records, seed_shift, seed_sign, seed_boot):
    """Aggregate shift p-value, mirror-image p_turn, encounter bootstrap CI, LOO, and sign test."""
    rng_s = np.random.default_rng(seed_shift)
    rng_t = np.random.default_rng(seed_sign)
    rng_b = np.random.default_rng(seed_boot)

    # Filter windows with >=1 silent forward call
    fwd_w = [w for w in win_records if w["fwd_silent"] > 0]
    n_sil = sum(w["fwd_silent"] for w in fwd_w)
    n_hits = sum(w["fwd_hits"] for w in fwd_w)
    usual = sum(float(np.mean(w["fwd_shifts"])) for w in fwd_w if w["fwd_shifts"])
    excess_total = n_hits - usual
    excess_rate = excess_total / n_sil if n_sil else 0.0

    # p_shift (per-window independent draw)
    if fwd_w:
        shift_arrays = [np.asarray(w["fwd_shifts"], dtype=np.float64) for w in fwd_w]
        sim_totals = np.zeros(N_SHIFT_DRAWS, dtype=np.float64)
        for arr in shift_arrays:
            sim_totals += arr[rng_s.integers(0, len(arr), size=N_SHIFT_DRAWS)]
        p_shift = float((1 + np.sum(sim_totals >= n_hits)) / (1 + N_SHIFT_DRAWS))
    else:
        p_shift = 1.0

    # Encounter-level aggregation (<= 2-day encounters)
    by_e2 = defaultdict(lambda: [0, 0.0, 0, 0.0])  # fwd_h, fwd_u, rev_h, rev_u
    sil_by_e2 = defaultdict(int)
    for w in win_records:
        e2 = w["encounter_2d"]
        if w["fwd_silent"] > 0 and w["fwd_shifts"]:
            by_e2[e2][0] += w["fwd_hits"]
            by_e2[e2][1] += float(np.mean(w["fwd_shifts"]))
            sil_by_e2[e2] += w["fwd_silent"]
        if w["rev_silent"] > 0 and w["rev_shifts"]:
            by_e2[e2][2] += w["rev_hits"]
            by_e2[e2][3] += float(np.mean(w["rev_shifts"]))

    e2_keys = sorted(by_e2.keys())
    n_e2 = len([k for k in e2_keys if sil_by_e2[k] > 0])
    # p_turn: sign-flip on D_e = (fwd_h - fwd_u) - (rev_h - rev_u)
    D = np.array([(by_e2[k][0] - by_e2[k][1]) - (by_e2[k][2] - by_e2[k][3]) for k in e2_keys], dtype=np.float64)
    obs_D = float(D.sum())
    if len(D) > 0:
        signs = rng_t.choice([-1.0, 1.0], size=(N_SIGN_DRAWS, len(D)))
        sim_D = signs @ D
        p_turn = float((1 + np.sum(sim_D >= obs_D - 1e-12)) / (1 + N_SIGN_DRAWS))
    else:
        p_turn = 1.0

    # Encounter bootstrap 95% CI on excess rate
    fwd_e2 = [k for k in e2_keys if sil_by_e2[k] > 0]
    if len(fwd_e2) >= 2:
        ev = np.array([by_e2[k][0] - by_e2[k][1] for k in fwd_e2], dtype=np.float64)
        es = np.array([sil_by_e2[k] for k in fwd_e2], dtype=np.float64)
        idx = rng_b.integers(0, len(fwd_e2), size=(N_BOOT_DRAWS, len(fwd_e2)))
        br = ev[idx].sum(axis=1) / es[idx].sum(axis=1)
        ci_lo, ci_hi = float(np.percentile(br, 2.5)), float(np.percentile(br, 97.5))
        # LOO min remaining excess share
        if abs(excess_total) > 1e-12:
            loo_shares = [float((excess_total - ev[i]) / excess_total) for i in range(len(fwd_e2))]
            loo_min = min(loo_shares)
        else:
            loo_min = 0.0
        # Encounter sign test on fwd excess > 0
        pos_e = int(np.sum(ev > 1e-12))
        neg_e = int(np.sum(ev < -1e-12))
        n_nz = pos_e + neg_e
        if n_nz > 0:
            p_enc_sign = sum(math.comb(n_nz, k) for k in range(pos_e, n_nz + 1)) / (2.0 ** n_nz)
        else:
            p_enc_sign = 1.0
    else:
        ci_lo, ci_hi, loo_min, p_enc_sign, pos_e, neg_e = float("nan"), float("nan"), 0.0, 1.0, 0, 0

    return {
        "n_silent": n_sil,
        "n_hits": n_hits,
        "usual": round(usual, 4),
        "excess_rate": round(excess_rate, 6),
        "ci_lo": round(ci_lo, 6) if math.isfinite(ci_lo) else None,
        "ci_hi": round(ci_hi, 6) if math.isfinite(ci_hi) else None,
        "p_shift": round(p_shift, 6),
        "p_turn": round(p_turn, 6),
        "obs_D": round(obs_D, 4),
        "n_enc_2d": n_e2,
        "loo_min_share": round(loo_min, 4),
        "p_enc_sign": round(p_enc_sign, 6),
        "pos_enc": pos_e,
        "neg_enc": neg_e,
    }


def ipi_permutation_test(pairs, seed=50204):
    """Cross-encounter permutation test on |IPI_hunt - IPI_coda| <= 0.15 ms."""
    if len(pairs) < 2:
        return {"n_pairs": len(pairs), "n_match": 0, "match_rate": None, "expected_rate": None, "p_ipi": 1.0}
    rng = np.random.default_rng(seed)
    coda_ipi = np.array([p["coda_ipi"] for p in pairs], dtype=np.float64)
    hunt_ipi = np.array([p["hunt_ipi"] for p in pairs], dtype=np.float64)
    encs = [p["encounter_2d"] for p in pairs]
    obs_match = int(np.sum(np.abs(hunt_ipi - coda_ipi) <= IPI_MATCH_MS))
    n = len(pairs)
    uniq_encs = sorted(set(encs))
    if len(uniq_encs) < 2:
        return {"n_pairs": n, "n_match": obs_match, "match_rate": round(obs_match / n, 4), "expected_rate": None, "p_ipi": 1.0}
    # Draw random hunt IPI from a different encounter for each coda
    other_pools = [np.array([p["hunt_ipi"] for p in pairs if p["encounter_2d"] != encs[i]], dtype=np.float64) for i in range(n)]
    sim_matches = np.zeros(N_IPI_PERM, dtype=np.int64)
    for i in range(n):
        pool = other_pools[i]
        draws = pool[rng.integers(0, len(pool), size=N_IPI_PERM)]
        sim_matches += (np.abs(draws - coda_ipi[i]) <= IPI_MATCH_MS)
    exp_rate = float(np.mean(sim_matches) / n)
    p_ipi = float((1 + np.sum(sim_matches >= obs_match)) / (1 + N_IPI_PERM))
    return {
        "n_pairs": n,
        "n_match": obs_match,
        "match_rate": round(obs_match / n, 4),
        "expected_rate": round(exp_rate, 4),
        "p_ipi": round(p_ipi, 6),
    }


# ------------------------------------------------------------------ Manifest & row loading
def load_all_rows_by_key():
    """Load exact coda row (start_s, end_s, is_eye) per (ocean, deployment, file)."""
    g_eye = set()
    for rel in ["gulf-fast-start/looks.csv", "gulf-fast-start/whole-looks.csv", "group-turns/looks.csv"]:
        with open(EXP_ROOT / rel) as f:
            for r in csv.DictReader(f):
                if r["eye"].strip() == "call":
                    g_eye.add(r["call"])
    g_seen = {}
    for rel in ["gulf-fast-start/calls.csv", "group-turns/calls.csv"]:
        with open(EXP_ROOT / rel) as f:
            for r in csv.DictReader(f):
                k = (r["deployment"], r["file"], round(float(r["start"]), 2))
                if k not in g_seen:
                    gaps = [float(x) for x in r["gaps"].split()] if r.get("gaps") else []
                    a = float(r["start"])
                    z = a + sum(gaps) / 1000.0
                    g_seen[k] = (a, z, f"{r['file']}@{r['start']}" in g_eye)
    by_key = defaultdict(list)
    for (dep, f_st, _), val in g_seen.items():
        by_key[("gulf", dep, f_st)].append(val)

    whole_gaps = {}
    with open(EXP_ROOT / "deep-callers/whole.csv") as f:
        for r in csv.DictReader(f):
            wk = (r["deployment"], r["file"], round(float(r["start"]), 2))
            gaps = [float(x) for x in r["gaps"].split()] if r.get("gaps") else []
            whole_gaps[wk] = sum(gaps) / 1000.0

    with open(EXP_ROOT / "deep-callers/every-call.csv") as f:
        for r in csv.DictReader(f):
            if r["eye"].strip() == "not":
                continue
            f_st, t_s = r["call"].split("@")
            a = float(t_s)
            wk = (r["recorder"], f_st, round(a, 2))
            dur = whole_gaps.get(wk, 0.6)
            by_key[("pacific", r["recorder"], f_st)].append((a, a + dur, r["eye"].strip() == "call"))
    for k in by_key:
        by_key[k].sort()
    return by_key


def rows_to_bouts(rows):
    """Merge sorted (a, z, is_eye) rows with < 60 s gap into (a, z, has_eye) bouts."""
    bouts = []
    for a, z, eye in sorted(rows):
        if not bouts or a - bouts[-1][1] >= BOUT_GAP_S:
            bouts.append([a, z, bool(eye)])
        else:
            bouts[-1][1] = max(bouts[-1][1], z)
            bouts[-1][2] = bouts[-1][2] or bool(eye)
    return [(b[0], b[1], b[2]) for b in bouts]


def process_one_window(job):
    m_row, local_rows = job
    ocean = m_row["ocean"]
    url = BUCKETS[ocean] + m_row["flac_path"]
    ws = float(m_row["win_start_s"])
    we = float(m_row["win_end_s"])
    win_len = we - ws
    x, t0_actual, fs = fetch_window_audio(url, int(m_row["bytes"]), ws, we)
    # Trim exact [ws, we] window
    i0 = max(0, int(round((ws - t0_actual) * fs)))
    i1 = min(len(x), i0 + int(round(win_len * fs)))
    xw = x[i0:i1]
    t_prim, t_faint, x_hp_full = detect_clicks_in_window(xw, fs)

    # Shift rows into [0, win_len)
    win_rows_full = [(a - ws, z - ws, eye) for a, z, eye in local_rows if (z - ws) >= 0.0 and (a - ws) <= win_len]
    all_rows_az = [(a, z) for a, z, _ in win_rows_full]
    bouts = rows_to_bouts(win_rows_full)
    bouts_in = [(a, z, eye) for a, z, eye in bouts if a >= SILENT_PRE_S and z <= win_len - SILENT_PRE_S]
    q1_calls = [(a, z) for a, z, _ in bouts_in]

    # Q1 shift profiles
    q1_fs, q1_fh, q1_fsh = shift_profile(t_prim, all_rows_az, q1_calls, False, False, win_len)
    q1_rs, q1_rh, q1_rsh = shift_profile(t_prim, all_rows_az, q1_calls, False, True, win_len)

    # Q1 eye-verified subset
    eye_calls = [(a, z) for a, z, eye in bouts_in if eye]
    if eye_calls:
        e_fs, e_fh, e_fsh = shift_profile(t_prim, all_rows_az, eye_calls, False, False, win_len)
        e_rs, e_rh, e_rsh = shift_profile(t_prim, all_rows_az, eye_calls, False, True, win_len)
    else:
        e_fs, e_fh, e_fsh, e_rs, e_rh, e_rsh = 0, 0, [], 0, 0, []

    # Q2 strictly causal per-row forecast
    rows_in = [(a, z) for a, z, _ in win_rows_full if a >= SILENT_PRE_S and z <= win_len - SILENT_PRE_S]
    q2_fwd_rows = select_q2_forecasts(rows_in, reverse=False)
    q2_rev_rows = select_q2_forecasts(rows_in, reverse=True)
    q2_fs, q2_fh, q2_fsh = shift_profile(t_prim, all_rows_az, q2_fwd_rows, True, False, win_len)
    q2_rs, q2_rh, q2_rsh = shift_profile(t_prim, all_rows_az, q2_rev_rows, True, True, win_len)

    # Q3 lazy IPI pairs (uncollapsed coda clicks vs 0.12s-collapsed hunt clicks) + Q4 faint prior audit
    ipi_pairs = []
    q1_hit_click_ipis = []
    q4_hits = 0
    q4_faint_prior = 0
    faint_flags = steady_window_flags(exclude_row_clicks(t_faint, all_rows_az), win_len=win_len)
    for ca, cz in q1_calls:
        sil, hit, s_first = eval_call_forward(t_prim, all_rows_az, ca, cz, False, win_len)
        if sil and hit and s_first is not None:
            q4_hits += 1
            if has_steady_wholly_in(faint_flags, ca - SILENT_PRE_S, cz + FORECAST_DELAY_S):
                q4_faint_prior += 1
            c_raw = t_prim[(t_prim >= ca - ROW_EX_PRE_S) & (t_prim <= cz + ROW_EX_POST_S)]
            c_clicks, _ = _collapse_copies(c_raw, IPI_CLICK_COLLAPSE_S)
            h_raw = t_prim[(t_prim >= s_first) & (t_prim <= s_first + STEADY_WIN_S)]
            h_clicks, _ = _collapse_copies(h_raw, COPY_COLLAPSE_S)
            c_vals = [v for tc in c_clicks if (v := extract_click_ipi_ms(x_hp_full, fs, float(tc))) is not None]
            h_vals = [v for th in h_clicks if (v := extract_click_ipi_ms(x_hp_full, fs, float(th))) is not None]
            c_ipi = summarize_ipi(c_vals)
            h_ipi = summarize_ipi(h_vals)
            q1_hit_click_ipis.append({
                "ca": round(ca, 4), "cz": round(cz, 4), "s_first": int(s_first),
                "coda_vals": [round(v, 4) for v in c_vals],
                "hunt_vals": [round(v, 4) for v in h_vals],
            })
            if c_ipi is not None and h_ipi is not None:
                ipi_pairs.append({
                    "encounter_6h": m_row["encounter_6h"],
                    "encounter_2d": m_row["encounter_2d"],
                    "coda_ipi": round(c_ipi, 4),
                    "hunt_ipi": round(h_ipi, 4),
                })

    result = {
        "ocean": ocean,
        "encounter_6h": m_row["encounter_6h"],
        "encounter_2d": m_row["encounter_2d"],
        "has_eye_call": int(m_row["has_eye_call"]),
        "n_clicks_prim": int(len(t_prim)),
        "n_clicks_faint": int(len(t_faint)),
        "n_bouts_in": len(bouts_in),
        "n_rows_in": len(rows_in),
        "q1": {
            "encounter_2d": m_row["encounter_2d"],
            "fwd_silent": q1_fs, "fwd_hits": q1_fh, "fwd_shifts": q1_fsh,
            "rev_silent": q1_rs, "rev_hits": q1_rh, "rev_shifts": q1_rsh,
        },
        "eye": {
            "encounter_2d": m_row["encounter_2d"],
            "fwd_silent": e_fs, "fwd_hits": e_fh, "fwd_shifts": e_fsh,
            "rev_silent": e_rs, "rev_hits": e_rh, "rev_shifts": e_rsh,
        },
        "q2": {
            "encounter_2d": m_row["encounter_2d"],
            "fwd_silent": q2_fs, "fwd_hits": q2_fh, "fwd_shifts": q2_fsh,
            "rev_silent": q2_rs, "rev_hits": q2_rh, "rev_shifts": q2_rsh,
        },
        "ipi_pairs": ipi_pairs,
        "q4_hits": q4_hits,
        "q4_faint_prior": q4_faint_prior,
    }
    clicks_dump = {
        "ocean": ocean,
        "encounter_6h": m_row["encounter_6h"],
        "encounter_2d": m_row["encounter_2d"],
        "ws": ws,
        "we": we,
        "all_rows_local": [[round(a, 4), round(z, 4), int(eye)] for a, z, eye in win_rows_full],
        "t_prim": [round(float(t), 4) for t in t_prim],
        "t_faint": [round(float(t), 4) for t in t_faint],
        "q1_hit_click_ipis": q1_hit_click_ipis,
    }
    return result, clicks_dump


def evaluate_ocean(results, ocean):
    rs = [r for r in results if r["ocean"] == ocean]
    q1 = score_collection([r["q1"] for r in rs], [5020, 0], [5020, 2], [5020, 3])
    eye = score_collection([r["eye"] for r in rs], [5020, 10], [5020, 12], [5020, 13])
    q2 = score_collection([r["q2"] for r in rs], [5020, 1], [5020, 22], [5020, 23])
    all_ipi = [p for r in rs for p in r["ipi_pairs"]]
    q3 = ipi_permutation_test(all_ipi, seed=50204)
    q4_h = sum(r["q4_hits"] for r in rs)
    q4_f = sum(r["q4_faint_prior"] for r in rs)

    eye_ok = True if eye["n_silent"] < 10 else (eye["excess_rate"] >= 0.5 * q1["excess_rate"])
    q1_held = (
        q1["n_silent"] >= 40
        and q1["n_enc_2d"] >= 10
        and q1["p_shift"] <= 0.05
        and q1["ci_lo"] is not None
        and q1["ci_lo"] > 0.0
        and q1["loo_min_share"] >= 0.5
        and q1["p_turn"] <= 0.05
        and eye_ok
    )
    return {
        "ocean": ocean,
        "n_windows": len(rs),
        "q1": q1,
        "eye": eye,
        "eye_gate": "PASS" if eye_ok else "FAIL",
        "q1_verdict": "HELD" if q1_held else "NOT_HELD",
        "q2": q2,
        "q2_verdict": ("HELD" if (q1_held and q2["p_shift"] <= 0.05 and (q2["ci_lo"] or -1) > 0 and q2["p_turn"] <= 0.05) else "NOT_HELD") if q1_held else "NO_READING",
        "q3_ipi": q3,
        "q4_faint": {"q1_hits": q4_h, "faint_prior": q4_f, "share": round(q4_f / q4_h, 4) if q4_h else None},
    }


def _safe_process_one(job):
    m_row, local_rows = job
    try:
        res, clicks = process_one_window(job)
        return True, res, clicks, None
    except Exception as exc:
        return False, None, None, {"encounter_6h": m_row["encounter_6h"], "ocean": m_row["ocean"], "flac_path": m_row["flac_path"], "error": f"{type(exc).__name__}: {exc}"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ocean", choices=["gulf", "pacific", "both"], default="both")
    ap.add_argument("--out-dir", type=pathlib.Path, required=True)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--check-only", action="store_true")
    args = ap.parse_args()

    args.out_dir.mkdir(parents=True, exist_ok=True)
    raw_json = args.out_dir / "window_results.jsonl"
    clicks_json = args.out_dir / "window_clicks.jsonl"
    failed_json = args.out_dir / "failed_windows.jsonl"

    if not args.check_only:
        manifest = list(csv.DictReader(open(HERE / "manifest.csv")))
        if args.ocean != "both":
            manifest = [m for m in manifest if m["ocean"] == args.ocean]
        rows_by_key = load_all_rows_by_key()
        done_ids = set()
        if raw_json.exists():
            for line in raw_json.read_text().splitlines():
                if line.strip():
                    done_ids.add(json.loads(line)["encounter_6h"])
        jobs = [
            (m, rows_by_key[(m["ocean"], m["deployment"], m["file"])])
            for m in manifest
            if m["encounter_6h"] not in done_ids
        ]
        print(f"Processing {len(jobs)} remaining windows ({len(done_ids)} already cached)...", flush=True)
        n_ok = 0
        n_fail = 0
        with ThreadPoolExecutor(max_workers=args.workers) as pool, open(raw_json, "a") as out_f, open(clicks_json, "a") as clk_f, open(failed_json, "a") as err_f:
            for i, (ok, res, clicks, err) in enumerate(pool.map(_safe_process_one, jobs), 1):
                if ok:
                    n_ok += 1
                    out_f.write(json.dumps(res) + "\n")
                    out_f.flush()
                    clk_f.write(json.dumps(clicks) + "\n")
                    clk_f.flush()
                    if i % 10 == 0 or i == len(jobs):
                        print(f"  [{i}/{len(jobs)}] OK {res['ocean']} {res['encounter_6h']} clicks={res['n_clicks_prim']} q1_sil={res['q1']['fwd_silent']} q1_hit={res['q1']['fwd_hits']}", flush=True)
                else:
                    n_fail += 1
                    err_f.write(json.dumps(err) + "\n")
                    err_f.flush()
                    print(f"  [{i}/{len(jobs)}] FAIL {err['ocean']} {err['encounter_6h']}: {err['error']}", flush=True)
        print(f"Stream pass complete: {n_ok} ok, {n_fail} failed.", flush=True)

    results = [json.loads(line) for line in raw_json.read_text().splitlines() if line.strip()]
    oceans = sorted(set(r["ocean"] for r in results))
    summary = {oc: evaluate_ocean(results, oc) for oc in oceans}
    out_sum = args.out_dir / "summary.json"
    out_sum.write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
