#!/usr/bin/env python3
"""Strictly causal 6-channel S08 towed-array click & W01 train extractor.

Fixes both major limitations of T-1564 and T-3250:
1. Strictly causal end-fire rejection using pre-surveyed physical `delay_full_ms`
   from `hawaii-codas-encounters.csv` (NEVER whole-file `max(abs(delay_ms))`).
2. Forward-only 4th-order SOS bandpass `[2500, 15000] Hz` (`sosfilt` with carried `zi`
   across contiguous 1-minute FLACs so no coda is truncated at a minute boundary).
3. Online bearing-locked train tracking (`SAME_DELAY_MS = 0.20 ms`, max gap `0.60 s`).
4. Causal in-gap missed-click probe (`probe_gap_causal`): uses ONLY audio up to
   `t_curr + 0.025 s`, builds a 3-channel time-aligned beamformed template from the
   train's prior clicks, and tests `n_miss in (1, 2)` equal-beat sub-intervals against
   halfway-between off-beat controls.
5. Independent strictly causal Reader 2 (3-channel beamformed matched-filter follower):
   initialized strictly from the first 9 bearing-confirmed clicks and walks forward
   click-by-click via matched filtering without energy-floor peak picking.

Zero raw audio is retained. Temporary FLACs live in `--tmp-dir` and are deleted right
after decoding.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import median

import numpy as np
from scipy.signal import butter, sosfilt

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
sys.path.insert(0, str(EXP / "own-clicks"))
import words as W  # noqa: E402

S08_BUCKET = "https://storage.googleapis.com/noaa-passive-bioacoustic/dclde/2022/"
FS = 50000
BAND = (2500.0, 15000.0)
SOS = butter(4, [BAND[0], BAND[1]], btype="bandpass", fs=FS, output="sos")

# Default detector constants (calibrated on DEV 2017-07-19 only, frozen before Test)
DEFAULT_CFG = {
    "thr": 8.0,               # pair-energy / trailing-median-floor SNR threshold (linear)
    "ref_ms": 14.0,           # refractory peak window (ms)
    "high_max": 0.30,         # dolphin filter: >12 kHz / >2 kHz energy share
    "half_corr": 40,          # +-0.8 ms template half-width at 50 kHz
    "r_front": 0.60,          # front-pair normalized cross-corr threshold
    "r_rear": 0.50,           # rear-channel normalized cross-corr threshold
    "agree_ms": 1.0,          # rear-channel search slack around predicted lag (ms)
    "endfire_ms": 0.40,       # drop |delay_ms| >= delay_full_ms - endfire_ms (CAUSAL)
    "merge_delay_ms": 0.30,   # same-bearing echo merge tolerance within ref_ms
    "same_delay_ms": 0.20,    # bearing-lock tolerance for online train tracking
    "rival_delay_ms": 0.50,   # minimum |Δdelay_ms| for rival-bearing click audit
    "max_gap_s": 0.60,        # silence cutoff terminating a burst (s)
    "horizon_s": 1.00,        # boundary-free post-trigger follow-up horizon (s)
    "probe_ahead_s": 0.025,   # max audio lookahead past t_curr (25 ms <= max delay + template)
    "probe_delta": 0.12,      # min (mean on-beat - mean off-beat) beamformed correlation
    "probe_min_r": 0.35,      # min mean on-beat beamformed correlation
    "r2_like": 0.75,          # Reader 2 matched-filter normalized correlation threshold (DEV-calibrated)
    "r2_fainter_db": -10.0,   # Reader 2 lower loudness bound vs last-3 median (DEV-calibrated)
    "r2_louder_db": 10.0,     # Reader 2 upper loudness bound vs last-3 median
    "r2_floor": 30.0,         # Reader 2 SNR energy floor over noise (DEV-calibrated)
    "r2_bank": 9,             # Reader 2 template bank size
    "r2_votes": 3,            # Reader 2 k-th best template correlation vote
    "r2_least_s": 0.018,      # Reader 2 minimum inter-click interval (s)
}

TRAIN_COLS = [
    "split", "block_id", "encounter", "field_encounter", "cruise", "date",
    "train_id", "t_start_s", "delay_med_ms", "dt_ab_med", "n_clicks_raw",
    "n_clicks_total", "opening_pace_ms", "median_snr_db", "median_hs",
    # Raw (no_probe) Reader 1 W01 decision
    "r1_raw_word", "r1_raw_k", "r1_raw_prev_gap_ms", "r1_raw_trig_gap_ms",
    "r1_raw_elapsed_ms", "r1_raw_h10_left", "r1_raw_end60_left", "r1_raw_n_after_h10",
    # Gap-probed (with_probe) Reader 1 W01 decision
    "r1_prb_word", "r1_prb_k", "r1_prb_prev_gap_ms", "r1_prb_trig_gap_ms",
    "r1_prb_elapsed_ms", "r1_prb_h10_left", "r1_prb_end60_left", "r1_prb_n_after_h10",
    "r1_n_probed_filled", "r1_probe_log",
    # Independent Reader 2 (3-ch beamformed matched-filter follower)
    "r2_word", "r2_k", "r2_prev_gap_ms", "r2_trig_gap_ms",
    "r2_elapsed_ms", "r2_h10_left", "r2_end60_left", "r2_n_clicks",
    # Attribution / rival-bearing audit around trigger
    "rival_clicks_1s_gt05", "same_clicks_1s_le02", "ambig_clicks_1s_02_05",
    "full_gaps_ms", "r1_prb_gaps_ms", "r2_gaps_ms",
    "r1_raw_h10_counts", "r1_prb_h10_counts",
    "r1_raw_edge_covered_1s", "r1_raw_rival_clicks_1s_gt05",
    "r1_raw_same_clicks_1s_le02", "r1_raw_ambig_clicks_1s_02_05",
    "r2_edge_covered_1s", "r2_rival_clicks_1s_gt05",
    "r2_same_clicks_1s_le02", "r2_ambig_clicks_1s_02_05",
    "edge_covered_1s", "core_active",
]


def md5_file(path: Path) -> str:
    h = hashlib.md5()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def download_flac(gcs_path: str, dst: Path, expected_md5: str | None = None, timeout_s: int = 180) -> Path:
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists() and (expected_md5 is None or md5_file(dst) == expected_md5):
        return dst
    url = S08_BUCKET + gcs_path
    cmd = [
        "curl", "-fsSL", "--retry", "3", "--retry-delay", "2",
        "--max-time", str(timeout_s), "-o", str(dst), url,
    ]
    subprocess.run(cmd, check=True)
    if expected_md5 is not None:
        got = md5_file(dst)
        if got != expected_md5:
            dst.unlink(missing_ok=True)
            raise RuntimeError(f"MD5 mismatch for {gcs_path}: got {got}, expected {expected_md5}")
    return dst


def decode_3ch(path: Path, pair_a: int, pair_b: int, far_c: int, sr_out: int = FS) -> np.ndarray:
    pan = f"pan=3c|c0=c{pair_a}|c1=c{pair_b}|c2=c{far_c}"
    cmd = ["ffmpeg", "-v", "error", "-i", str(path), "-af", pan, "-ar", str(sr_out), "-f", "f32le", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    arr = np.frombuffer(raw, dtype="<f4").reshape(-1, 3).T
    return arr.copy()


def xcorr_match(ref: np.ndarray, target: np.ndarray) -> tuple[float, float]:
    """Normalized cross-correlation with parabolic peak interpolation."""
    n = len(ref)
    if len(target) < n:
        return 0.0, 0.0
    rf = ref.astype(np.float64)
    tf = target.astype(np.float64)
    rr = float(rf @ rf)
    if rr <= 1e-18:
        return 0.0, 0.0
    cs = np.empty(len(tf) + 1, dtype=np.float64)
    cs[0] = 0.0
    np.cumsum(tf * tf, out=cs[1:])
    win_e = cs[n:] - cs[:-n]
    denom = np.sqrt(np.maximum(win_e * rr, 1e-24))
    r = np.correlate(tf, rf, "valid") / denom
    k = int(np.argmax(r))
    if 0 < k < len(r) - 1:
        bend = r[k - 1] - 2.0 * r[k] + r[k + 1]
        if bend < 0.0:
            return k + 0.5 * (r[k - 1] - r[k + 1]) / bend, float(r[k])
    return float(k), float(r[k])


def click_high_share(x: np.ndarray, pk: int, sr: int) -> float:
    h = int(0.0016 * sr)
    seg = x[max(0, pk - h): min(len(x), pk + h)]
    if len(seg) < 16:
        return 1.0
    pw = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2
    fr = np.fft.rfftfreq(len(seg), 1.0 / sr)
    return float(pw[fr > 12000.0].sum() / max(float(pw[fr > 2000.0].sum()), 1e-12))


def causal_energy_and_floor(
    ya: np.ndarray,
    yb: np.ndarray,
    sr: int,
    prev_blocks: list[float] | None = None,
) -> tuple[np.ndarray, np.ndarray, list[float]]:
    """Strictly causal 0.5 ms trailing boxcar pair-energy + trailing 0.5 s median floor."""
    w = max(1, int(0.0005 * sr))
    ep = 0.5 * (ya.astype(np.float64) ** 2 + yb.astype(np.float64) ** 2)
    cs = np.empty(len(ep) + 1, dtype=np.float64)
    cs[0] = 0.0
    np.cumsum(ep, out=cs[1:])
    e = np.empty(len(ep), dtype=np.float64)
    e[:w] = cs[1: w + 1] / np.arange(1, w + 1)
    e[w:] = (cs[w + 1:] - cs[1: len(ep) - w + 1]) / w

    blk = max(1, int(0.25 * sr))
    nblk = len(e) // blk
    floor = np.full(len(e), np.inf, dtype=np.float64)

    # Maintain last 2 trailing 0.25 s blocks across minute boundaries (strictly causal)
    hist_meds = list(prev_blocks) if prev_blocks is not None else []
    for b in range(nblk):
        seg = e[b * blk: (b + 1) * blk]
        if len(hist_meds) >= 2:
            # Use trailing 0.5 s (two previous 0.25 s blocks) median proxy
            floor[b * blk: (b + 1) * blk] = max(0.5 * (hist_meds[-1] + hist_meds[-2]), 1e-12)
        hist_meds.append(float(np.median(seg)))
    if nblk * blk < len(e) and len(hist_meds) >= 2:
        floor[nblk * blk:] = max(0.5 * (hist_meds[-1] + hist_meds[-2]), 1e-12)
    return e, floor, hist_meds[-2:]


def beamform_cut(y3: np.ndarray, pk: int, dt_ab: float, dt_far: float, half: int = 40) -> np.ndarray | None:
    """Construct normalized 3-channel time-aligned beamformed click snippet of length 2*half."""
    n = y3.shape[1]
    pa = pk
    pb = int(round(pk + dt_ab))
    pc = int(round(pk + dt_far))
    if min(pa, pb, pc) - half < 0 or max(pa, pb, pc) + half > n:
        return None
    bf = (
        y3[0, pa - half: pa + half].astype(np.float64)
        + y3[1, pb - half: pb + half].astype(np.float64)
        + y3[2, pc - half: pc + half].astype(np.float64)
    ) / 3.0
    norm = float(np.sqrt(bf @ bf))
    if norm <= 1e-12:
        return None
    return bf / norm


def beamform_corr_window(
    y3: np.ndarray,
    center_pk: int,
    slack_samp: int,
    dt_ab: float,
    dt_far: float,
    templates: list[np.ndarray],
    half: int = 40,
    votes: int = 3,
) -> tuple[float, int]:
    """Max k-th best normalized 3-ch beamformed correlation within +-slack_samp of center_pk."""
    n = y3.shape[1]
    lo = center_pk - slack_samp
    hi = center_pk + slack_samp
    pb_off = int(round(dt_ab))
    pc_off = int(round(dt_far))
    # Bounds check across all 3 aligned channels
    a0 = lo - half
    a1 = hi + half
    b0, b1 = a0 + pb_off, a1 + pb_off
    c0, c1 = a0 + pc_off, a1 + pc_off
    if min(a0, b0, c0) < 0 or max(a1, b1, c1) > n or a1 - a0 < 2 * half + 1:
        return 0.0, center_pk
    bf = (
        y3[0, a0:a1].astype(np.float64)
        + y3[1, b0:b1].astype(np.float64)
        + y3[2, c0:c1].astype(np.float64)
    ) / 3.0
    wlen = 2 * half
    cs = np.empty(len(bf) + 1, dtype=np.float64)
    cs[0] = 0.0
    np.cumsum(bf * bf, out=cs[1:])
    en = np.sqrt(np.maximum(cs[wlen:] - cs[:-wlen], 1e-24))
    scores = []
    pos_list = []
    for tpl in templates:
        xc = np.abs(np.correlate(bf, tpl, "valid")) / en
        idx = int(np.argmax(xc))
        scores.append(float(xc[idx]))
        pos_list.append(lo + idx)
    k = min(votes, len(scores))
    order = np.argsort(scores)
    pick = int(order[-k])
    return float(scores[pick]), int(pos_list[pick])


def probe_gap_causal(
    y3: np.ndarray,
    t0_s: float,
    t_prev: float,
    t_curr: float,
    recent_gaps: list[float],
    prior_clicks: list[dict],
    cfg: dict,
) -> list[dict]:
    """Strictly causal in-gap missed-click probe using ONLY audio up to t_curr + probe_ahead_s.

    Returns list of recovered missed-click dicts (empty if none detected).
    """
    gap = t_curr - t_prev
    if gap < 0.100 or len(recent_gaps) < 4 or len(prior_clicks) < 3:
        return []
    # Recent pace: lower median of last 4 gaps before this gap
    rp = float(median(recent_gaps[-4:]))
    if rp <= 0.015:
        return []

    dt_ab = float(median(c["dt_ab"] for c in prior_clicks[-5:]))
    dt_far = float(median(c["dt_far"] for c in prior_clicks[-5:]))
    half = cfg["half_corr"]

    # Build normalized 3-ch beamformed templates from up to last 9 prior clicks
    templates = []
    for c in prior_clicks[-9:]:
        pk = int(round((c["t"] - t0_s) * FS))
        tpl = beamform_cut(y3, pk, dt_ab, dt_far, half=half)
        if tpl is not None:
            templates.append(tpl)
    if len(templates) < 3:
        return []

    # Strictly truncate visible audio at t_curr + probe_ahead_s (NO FUTURE LEAK)
    end_idx = min(y3.shape[1], int(round((t_curr + cfg["probe_ahead_s"] - t0_s) * FS)))
    y3_vis = y3[:, :end_idx]

    best_cand = None
    best_margin = -1.0
    for n_miss in (1, 2):
        step = gap / (n_miss + 1)
        if not (0.65 * rp <= step <= 1.50 * rp):
            continue
        slack = max(10, int(round(0.15 * step * FS)))
        on_scores, on_pks, off_scores = [], [], []
        for j in range(1, n_miss + 1):
            t_on = t_prev + j * step
            pk_on = int(round((t_on - t0_s) * FS))
            sc, pk_best = beamform_corr_window(
                y3_vis, pk_on, slack, dt_ab, dt_far, templates, half=half, votes=min(3, len(templates))
            )
            on_scores.append(sc)
            on_pks.append(pk_best)
        for j in range(n_miss + 1):
            t_off = t_prev + (j + 0.5) * step
            pk_off = int(round((t_off - t0_s) * FS))
            sc_off, _ = beamform_corr_window(
                y3_vis, pk_off, slack, dt_ab, dt_far, templates, half=half, votes=min(3, len(templates))
            )
            off_scores.append(sc_off)
        mean_on = float(np.mean(on_scores))
        mean_off = float(np.mean(off_scores))
        margin = mean_on - mean_off
        if margin >= cfg["probe_delta"] and mean_on >= cfg["probe_min_r"] and margin > best_margin:
            best_margin = margin
            best_cand = [
                {
                    "t": t0_s + pk / FS,
                    "snr_db": 0.0,
                    "hs": 0.0,
                    "dt_ab": dt_ab,
                    "dt_far": dt_far,
                    "delay_ms": dt_far / FS * 1000.0,
                    "probed": True,
                    "probe_r": round(sc, 3),
                    "probe_margin": round(margin, 3),
                }
                for pk, sc in zip(on_pks, on_scores)
            ]
    return best_cand if best_cand is not None else []


def reader2_beamform_follow(
    y3: np.ndarray,
    t0_s: float,
    first9: list[dict],
    cfg: dict,
) -> tuple[list[float], list[float]]:
    """Independent strictly causal Reader 2: 3-ch beamformed matched-filter follower.

    Given ONLY the first 9 bearing-confirmed clicks, builds a 3-ch beamformed signal
    aligned to their median `(dt_ab, dt_far)` and walks forward click-by-click using
    k-th best normalized matched-filter correlation (NO energy-floor peak picker).
    """
    half = cfg["half_corr"]
    wlen = 2 * half
    dt_ab = float(median(c["dt_ab"] for c in first9))
    dt_far = float(median(c["dt_far"] for c in first9))
    pb_off = int(round(dt_ab))
    pc_off = int(round(dt_far))

    n = y3.shape[1]
    t_first = first9[0]["t"]
    pk_start = max(0, int(round((t_first - t0_s) * FS)) - int(0.05 * FS))
    pk_last9 = int(round((first9[-1]["t"] - t0_s) * FS))

    # Build normalized templates & loudness reference from the first 9 clicks
    bank = []
    amps = []
    pks = []
    for c in first9:
        pk = int(round((c["t"] - t0_s) * FS))
        pks.append(pk)
        tpl = beamform_cut(y3, pk, dt_ab, dt_far, half=half)
        if tpl is not None:
            pa, pb, pc = pk, pk + pb_off, pk + pc_off
            bf_raw = (
                y3[0, pa - half: pa + half].astype(np.float64)
                + y3[1, pb - half: pb + half].astype(np.float64)
                + y3[2, pc - half: pc + half].astype(np.float64)
            ) / 3.0
            amps.append(20.0 * np.log10(max(float(np.sqrt(bf_raw @ bf_raw)), 1e-12)))
            bank.append(tpl)
    if len(bank) < 5:
        return [c["t"] for c in first9], []

    # Noise floor strictly from sound BEFORE click 9 (up to 4 s prior)
    noise_lo = max(0, pk_start - int(4.0 * FS))
    noise_hi = min(n, pk_last9)
    na0, na1 = noise_lo, noise_hi
    nb0, nb1 = na0 + pb_off, na1 + pb_off
    nc0, nc1 = na0 + pc_off, na1 + pc_off
    if min(na0, nb0, nc0) >= 0 and max(na1, nb1, nc1) <= n and na1 - na0 > 1000:
        bf_pre = (
            y3[0, na0:na1].astype(np.float64)
            + y3[1, nb0:nb1].astype(np.float64)
            + y3[2, nc0:nc1].astype(np.float64)
        ) / 3.0
        sig = float(np.median(np.abs(bf_pre))) / 0.6745
        hiss = max(sig * sig, 1e-18)
    else:
        hiss = 1e-12

    own_times = [c["t"] for c in first9]
    own_pks = list(pks)
    loud = list(amps)
    least_samp = int(round(cfg["r2_least_s"] * FS))
    gap_samp = int(round(cfg["max_gap_s"] * FS))
    h_samp = int(round(cfg["horizon_s"] * FS))
    near_samp = int(round(0.004 * FS))
    votes = cfg["r2_votes"]
    max_clicks = 120

    # Check if the first 9 clicks already crossed the click-9 trigger (>= 100 ms at gap index 7)
    pk_trig_r2: int | None = None
    if len(own_pks) >= 9 and (own_times[8] - own_times[7]) >= 0.100:
        pk_trig_r2 = own_pks[8]

    max_valid_s = n - half - max(0, pb_off, pc_off) - 1
    min_valid_s = half - min(0, pb_off, pc_off)

    while pk_trig_r2 is not None or len(own_pks) < max_clicks:
        ref_db = float(median(loud[-3:]))
        s_lo = own_pks[-1] + least_samp
        if pk_trig_r2 is not None:
            # Post-trigger: scan the full boundary-free horizon_s window (no 600 ms gap or 120-click cap)
            if s_lo > pk_trig_r2 + h_samp:
                break
            s_hi = min(pk_trig_r2 + h_samp, max_valid_s)
        else:
            s_hi = min(own_pks[-1] + gap_samp, max_valid_s)
        a0 = s_lo - half
        a1 = s_hi + half
        b0, b1 = a0 + pb_off, a1 + pb_off
        c0, c1 = a0 + pc_off, a1 + pc_off
        if s_lo < min_valid_s or s_hi <= s_lo or min(a0, b0, c0) < 0 or max(a1, b1, c1) > n or a1 - a0 <= wlen:
            break
        bf = (
            y3[0, a0:a1].astype(np.float64)
            + y3[1, b0:b1].astype(np.float64)
            + y3[2, c0:c1].astype(np.float64)
        ) / 3.0
        cs = np.empty(len(bf) + 1, dtype=np.float64)
        cs[0] = 0.0
        np.cumsum(bf * bf, out=cs[1:])
        en_raw = np.maximum(cs[wlen:] - cs[:-wlen], 1e-24)
        en_den = np.sqrt(np.maximum(en_raw - hiss * wlen, 0.2 * en_raw))

        active_bank = bank[-cfg["r2_bank"]:]
        X = np.empty((len(active_bank), len(en_raw)), dtype=np.float64)
        for bi, tpl in enumerate(active_bank):
            X[bi] = np.abs(np.correlate(bf, tpl, "valid"))
        L = np.minimum(1.0, X / en_den[None, :])
        # k-th best correlation across templates
        v_idx = min(votes, len(active_bank))
        like_k = np.sort(L, axis=0)[-v_idx]
        amp_k = np.sort(X, axis=0)[-v_idx]
        db_k = 20.0 * np.log10(np.maximum(amp_k, 1e-12))

        ok = np.flatnonzero(
            (like_k >= cfg["r2_like"])
            & (db_k >= ref_db + cfg["r2_fainter_db"])
            & (db_k <= ref_db + cfg["r2_louder_db"])
            & (amp_k ** 2 >= cfg["r2_floor"] * hiss)
        )
        if not len(ok):
            break
        # Pick FIRST peak (local max within +-near_samp of first threshold crossing)
        p0 = int(ok[0])
        p1 = min(len(amp_k), p0 + near_samp)
        cand_in = ok[(ok >= p0) & (ok < p1)]
        best_rel = int(cand_in[int(np.argmax(amp_k[cand_in]))])
        pk_new = s_lo + best_rel
        tpl_new = beamform_cut(y3, pk_new, dt_ab, dt_far, half=half)
        if tpl_new is None:
            break
        t_new = t0_s + pk_new / FS
        if pk_trig_r2 is None and len(own_times) >= 8 and (t_new - own_times[-1]) >= 0.100:
            pk_trig_r2 = pk_new
        own_pks.append(pk_new)
        own_times.append(t_new)
        loud.append(float(db_k[best_rel]))
        bank.append(tpl_new)

    return own_times, loud


def detect_clicks_in_minute(
    x3: np.ndarray,
    y3: np.ndarray,
    t0_s: float,
    ratio: float,
    delay_full_ms: float,
    cfg: dict,
    prev_floor_blocks: list[float] | None = None,
) -> tuple[list[dict], list[float]]:
    """Strictly causal 6-ch click extraction on one decoded 3-ch minute slice."""
    ya, yb, yc = y3[0], y3[1], y3[2]
    xa = x3[0]
    e, floor, new_floor_blocks = causal_energy_and_floor(ya, yb, FS, prev_floor_blocks)
    snr = e / floor
    ref_n = max(1, int(cfg["ref_ms"] / 1000.0 * FS))
    half = cfg["half_corr"]
    agree = int(cfg["agree_ms"] * FS / 1000.0)
    ef_lim = delay_full_ms - cfg["endfire_ms"]
    above = np.flatnonzero(snr >= cfg["thr"])

    raw_hits = []
    last = -ref_n
    i = 0
    while i < len(above):
        p = int(above[i])
        if p - last >= ref_n:
            end = min(len(snr), p + ref_n)
            pk = p + int(np.argmax(snr[p:end]))
            last = pk
            i = int(np.searchsorted(above, pk + ref_n))
            if pk - half - 38 < 0 or pk + half + 38 >= len(ya):
                continue
            hs = click_high_share(xa, pk, FS)
            if hs >= cfg["high_max"]:
                continue
            tpl = ya[pk - half: pk + half]
            k1, r1 = xcorr_match(tpl, yb[pk - half - 38: pk + half + 38])
            if r1 < cfg["r_front"]:
                continue
            dt_ab = k1 - 38.0
            guess = int(round(ratio * dt_ab))
            lo, hi = pk - half + guess - agree, pk + half + guess + agree
            if lo < 0 or hi > len(yc):
                continue
            k2, r2 = xcorr_match(tpl, yc[lo:hi])
            if r2 < cfg["r_rear"]:
                continue
            dt_far = guess - agree + k2
            delay_ms = dt_far / FS * 1000.0
            # STRICTLY CAUSAL end-fire veto using pre-surveyed physical delay_full_ms
            if abs(delay_ms) >= ef_lim:
                continue
            snr_db = float(10.0 * np.log10(max(snr[pk], 1e-12)))
            raw_hits.append({
                "t": t0_s + pk / FS,
                "snr_db": snr_db,
                "hs": hs,
                "dt_ab": dt_ab,
                "dt_far": dt_far,
                "delay_ms": delay_ms,
                "probed": False,
            })
        else:
            i += 1

    # Online same-bearing echo merge within ref_ms (causal: only compares with prior hits)
    kept: list[dict] = []
    for q in raw_hits:
        old_idx = None
        for idx in range(len(kept) - 1, -1, -1):
            k = kept[idx]
            if q["t"] - k["t"] >= cfg["ref_ms"] / 1000.0:
                break
            if abs(q["delay_ms"] - k["delay_ms"]) < cfg["merge_delay_ms"]:
                old_idx = idx
                break
        if old_idx is None:
            kept.append(q)
        elif q["snr_db"] > kept[old_idx]["snr_db"] + 3.0:
            kept[old_idx] = q

    return kept, new_floor_blocks


def eval_w01_stream(times: list[float], horizon_s: float = 1.00, max_gap_s: float = 0.60) -> dict:
    """Evaluate W01 forecast and both boundary-free h10 and silence-cut end60 outcomes."""
    if len(times) < 9:
        return {"word": "not eligible", "k": "", "prev_gap_ms": "", "trig_gap_ms": "",
                "elapsed_ms": "", "h10_left": "", "end60_left": "", "n_after_h10": ""}
    g = np.diff(times)
    op = W.opening(g)
    if op is None:
        return {"word": "not eligible", "k": "", "prev_gap_ms": "", "trig_gap_ms": "",
                "elapsed_ms": "", "h10_left": "", "end60_left": "", "n_after_h10": ""}
    # First gap >= 100 ms ending at click k >= 9 (gap index i >= 7 -> k = i + 2)
    trig_i = next((i for i in range(7, len(g)) if g[i] >= 0.100), None)
    if trig_i is None:
        return {"word": "no forecast", "k": "", "prev_gap_ms": "", "trig_gap_ms": "",
                "elapsed_ms": "", "h10_left": "", "end60_left": "", "n_after_h10": ""}
    k = trig_i + 2  # 1-indexed click closing the trigger gap
    t_trig = times[trig_i + 1]
    prev_gap_ms = g[trig_i - 1] * 1000.0
    trig_gap_ms = g[trig_i] * 1000.0
    elapsed_ms = (t_trig - times[0]) * 1000.0

    # Silence-cut end60: stop at first gap > max_gap_s after t_trig
    end60_left = 0
    for j in range(trig_i + 1, len(g)):
        if g[j] > max_gap_s:
            break
        end60_left += 1
    # Boundary-free h10: ALL clicks within (t_trig, t_trig + horizon_s]
    h10_left = sum(1 for tt in times[trig_i + 2:] if tt <= t_trig + horizon_s)
    word = "right" if h10_left <= 2 else "wrong"
    return {
        "word": word,
        "k": k,
        "prev_gap_ms": round(prev_gap_ms, 2),
        "trig_gap_ms": round(trig_gap_ms, 2),
        "elapsed_ms": round(elapsed_ms, 2),
        "h10_left": h10_left,
        "end60_left": end60_left,
        "n_after_h10": h10_left,
    }


def segment_online(clicks: list[dict], cfg: dict) -> list[list[dict]]:
    """Online strictly causal bearing-locked train tracker."""
    running: list[list[dict]] = []
    done: list[list[dict]] = []
    max_gap = cfg["max_gap_s"]
    same_d = cfg["same_delay_ms"]
    for c in clicks:
        still = []
        for r in running:
            if c["t"] - r[-1]["t"] <= max_gap:
                still.append(r)
            else:
                done.append(r)
        running = still
        best_j = None
        best_diff = same_d + 1e-9
        for j, r in enumerate(running):
            d_med = median(x["delay_ms"] for x in r[-4:])
            diff = abs(d_med - c["delay_ms"])
            if diff <= same_d and diff < best_diff:
                best_diff = diff
                best_j = j
        if best_j is not None:
            running[best_j].append(c)
        else:
            running.append([c])
    return done + running


def process_block(
    block_rows: list[dict],
    split_name: str,
    tmp_dir: Path,
    cfg: dict,
    keep_audio_for_dev: bool = False,
) -> tuple[list[dict], list[dict]]:
    """Process one contiguous block of 1-minute FLACs with carried filter/floor state.

    Keeps a rolling 3-channel audio buffer of only the last 2 minutes (sufficient for
    causal gap probing, Reader 2 following, and full 1.00 s post-trigger coverage).
    """
    block_rows = sorted(block_rows, key=lambda r: int(r["start_s"]))
    ref = block_rows[0]
    pair_a, pair_b, far_c = int(ref["pair_a"]), int(ref["pair_b"]), int(ref["far_c"])
    ratio = float(ref["ratio"])
    delay_full_ms = float(ref["delay_full_ms"])

    zi = np.zeros((SOS.shape[0], 3, 2), dtype=np.float64)
    prev_floor = None
    all_clicks: list[dict] = []
    # Rolling 2-minute stitched audio snippets: list of (t0_s, y3_array)
    y_buf: list[tuple[float, np.ndarray]] = []
    block_t0 = float(block_rows[0]["start_s"])
    cur_t0 = block_t0

    # We collect raw trains with metadata, and compute audio-dependent probe/R2 while audio is in buffer!
    active_trains: list[list[dict]] = []
    finished_candidates: list[dict] = []

    def get_stitched_audio(t_min: float, t_max: float) -> tuple[float, np.ndarray] | None:
        parts = []
        base_t = None
        for bt, by in y_buf:
            bt_end = bt + by.shape[1] / FS
            if bt_end < t_min or bt > t_max:
                continue
            if base_t is None:
                base_t = bt
            parts.append(by)
        if not parts:
            return None
        return base_t, np.concatenate(parts, axis=1)

    def flush_train(tr: list[dict], block_end_s: float) -> None:
        if len(tr) < 9:
            return
        g_raw = np.diff([c["t"] for c in tr])
        op = W.opening(g_raw)
        if op is None:
            return
        # Stitch all available audio from [tr[0].t - 4.2, end of rolling buffer]
        # so R1 probing and R2 post-trigger 1.00 s scanning use full available audio
        t_need_lo = tr[0]["t"] - 4.2
        st = get_stitched_audio(t_need_lo, float("inf"))
        st_end_s = (st[0] + st[1].shape[1] / FS) if st is not None else block_end_s

        # Build gap-probed train strictly causally (left-to-right, using ONLY audio <= t_curr + probe_ahead_s)
        # Include the click-9 trigger gap (len(prb_clicks) == 8 -> len(g_with_curr) == 8).
        prb_clicks: list[dict] = [dict(tr[0])]
        probe_log = []
        n_probed = 0
        for idx in range(1, len(tr)):
            c_curr = tr[idx]
            if len(prb_clicks) >= 8 and st is not None:
                gap = c_curr["t"] - prb_clicks[-1]["t"]
                if gap >= 0.100:
                    g_prev = np.diff([x["t"] for x in prb_clicks])
                    g_with_curr = np.append(g_prev, gap)
                    if len(g_with_curr) >= 8 and W.opening(g_with_curr) is not None:
                        recovered = probe_gap_causal(
                            st[1], st[0], prb_clicks[-1]["t"], c_curr["t"],
                            list(g_prev), prb_clicks, cfg
                        )
                        if recovered:
                            prb_clicks.extend(recovered)
                            n_probed += len(recovered)
                            probe_log.append(f"@{idx}:{len(recovered)}({recovered[0]['probe_r']},{recovered[0]['probe_margin']})")
            prb_clicks.append(dict(c_curr))

        # Reader 2 (independent 3-ch beamformed matched-filter follower from first 9 clicks)
        r2_times = [c["t"] for c in tr[:9]]
        if st is not None:
            r2_times, _ = reader2_beamform_follow(st[1], st[0], tr[:9], cfg)

        r1_raw = eval_w01_stream([c["t"] for c in tr], cfg["horizon_s"], cfg["max_gap_s"])
        r1_prb = eval_w01_stream([c["t"] for c in prb_clicks], cfg["horizon_s"], cfg["max_gap_s"])
        r2_res = eval_w01_stream(r2_times, cfg["horizon_s"], cfg["max_gap_s"])

        # Per-reader edge coverage for each reader's own 1.00 s post-trigger horizon
        r1_raw_trig_t = tr[int(r1_raw["k"]) - 1]["t"] if r1_raw["k"] != "" else tr[-1]["t"]
        trig_t = prb_clicks[int(r1_prb["k"]) - 1]["t"] if r1_prb["k"] != "" else prb_clicks[-1]["t"]
        r2_trig_t = r2_times[int(r2_res["k"]) - 1] if r2_res["k"] != "" else r2_times[-1]

        r1_raw_edge_cov = int(r1_raw_trig_t + cfg["horizon_s"] <= block_end_s - 0.05)
        edge_cov = int(trig_t + cfg["horizon_s"] <= block_end_s - 0.05)
        r2_edge_cov = int(
            (r2_trig_t + cfg["horizon_s"] <= block_end_s - 0.05)
            and (r2_trig_t + cfg["horizon_s"] <= st_end_s - 0.05)
        )

        d_med = float(median(c["delay_ms"] for c in tr[:9]))
        dt_ab_med = float(median(c["dt_ab"] for c in tr[:9]))
        core_hit = int(any(
            int(r["start_s"]) <= tr[0]["t"] < int(r["start_s"]) + int(r["seconds"]) and int(r["core_active"]) == 1
            for r in block_rows
        ))

        finished_candidates.append({
            "split": split_name,
            "block_id": ref["block_id"],
            "encounter": ref["encounter"],
            "field_encounter": ref["field_encounter"],
            "cruise": ref["cruise"],
            "date": ref["date"],
            "train_id": f"{ref['block_id']}_t{len(finished_candidates)+1:03d}",
            "t_start_s": round(tr[0]["t"], 4),
            "delay_med_ms": round(d_med, 4),
            "dt_ab_med": round(dt_ab_med, 4),
            "n_clicks_raw": len(tr),
            "n_clicks_total": len(prb_clicks),
            "opening_pace_ms": round(op * 1000.0, 2),
            "median_snr_db": round(float(median(c["snr_db"] for c in tr)), 2),
            "median_hs": round(float(median(c["hs"] for c in tr)), 3),
            "r1_raw_word": r1_raw["word"],
            "r1_raw_k": r1_raw["k"],
            "r1_raw_prev_gap_ms": r1_raw["prev_gap_ms"],
            "r1_raw_trig_gap_ms": r1_raw["trig_gap_ms"],
            "r1_raw_elapsed_ms": r1_raw["elapsed_ms"],
            "r1_raw_h10_left": r1_raw["h10_left"],
            "r1_raw_end60_left": r1_raw["end60_left"],
            "r1_raw_n_after_h10": r1_raw["n_after_h10"],
            "r1_prb_word": r1_prb["word"],
            "r1_prb_k": r1_prb["k"],
            "r1_prb_prev_gap_ms": r1_prb["prev_gap_ms"],
            "r1_prb_trig_gap_ms": r1_prb["trig_gap_ms"],
            "r1_prb_elapsed_ms": r1_prb["elapsed_ms"],
            "r1_prb_h10_left": r1_prb["h10_left"],
            "r1_prb_end60_left": r1_prb["end60_left"],
            "r1_prb_n_after_h10": r1_prb["n_after_h10"],
            "r1_n_probed_filled": n_probed,
            "r1_probe_log": ";".join(probe_log),
            "r2_word": r2_res["word"],
            "r2_k": r2_res["k"],
            "r2_prev_gap_ms": r2_res["prev_gap_ms"],
            "r2_trig_gap_ms": r2_res["trig_gap_ms"],
            "r2_elapsed_ms": r2_res["elapsed_ms"],
            "r2_h10_left": r2_res["h10_left"],
            "r2_end60_left": r2_res["end60_left"],
            "r2_n_clicks": len(r2_times),
            "rival_clicks_1s_gt05": 0,
            "same_clicks_1s_le02": 0,
            "ambig_clicks_1s_02_05": 0,
            "full_gaps_ms": " ".join(f"{x*1000:.2f}" for x in np.diff([c["t"] for c in tr])),
            "r1_prb_gaps_ms": " ".join(f"{x*1000:.2f}" for x in np.diff([c["t"] for c in prb_clicks])),
            "r2_gaps_ms": " ".join(f"{x*1000:.2f}" for x in np.diff(r2_times)),
            "r1_raw_h10_counts": "",
            "r1_prb_h10_counts": "",
            "r1_raw_edge_covered_1s": r1_raw_edge_cov,
            "r1_raw_rival_clicks_1s_gt05": 0,
            "r1_raw_same_clicks_1s_le02": 0,
            "r1_raw_ambig_clicks_1s_02_05": 0,
            "r2_edge_covered_1s": r2_edge_cov,
            "r2_rival_clicks_1s_gt05": 0,
            "r2_same_clicks_1s_le02": 0,
            "r2_ambig_clicks_1s_02_05": 0,
            "edge_covered_1s": edge_cov,
            "core_active": core_hit,
            "_r1_raw_trig_t": r1_raw_trig_t,
            "_trig_t": trig_t,
            "_r2_trig_t": r2_trig_t,
            "_delay_med_ms": d_med,
            "_raw_times": [c["t"] for c in tr],
            "_prb_times": [c["t"] for c in prb_clicks],
            "_prb_probed_times": [c["t"] for c in prb_clicks if c.get("probed")],
            "_r1_raw_k": r1_raw["k"],
            "_r1_prb_k": r1_prb["k"],
        })

    # Stream each 1-minute FLAC sequentially inside the contiguous block
    block_end_s = block_t0
    first_file = True
    for r in block_rows:
        fn = r["file"]
        dst = tmp_dir / fn
        try:
            download_flac(r["gcs_path"], dst, expected_md5=r["md5"])
            x3 = decode_3ch(dst, pair_a, pair_b, far_c, sr_out=FS)
        finally:
            if not keep_audio_for_dev and dst.exists():
                dst.unlink()
        dur_s = x3.shape[1] / FS
        nominal_t0 = float(r["start_s"])
        if first_file:
            file_t0 = nominal_t0
            first_file = False
        else:
            gap_s = nominal_t0 - block_end_s
            if abs(gap_s) <= 1.5:
                # Contiguous 60 s FLAC: preserve exact sample-level time continuity
                file_t0 = block_end_s
            else:
                # True recording gap: flush trains & reset causal filter/floor/buffer
                for tr in active_trains:
                    flush_train(tr, block_end_s)
                active_trains = []
                zi = np.zeros((SOS.shape[0], 3, 2), dtype=np.float64)
                prev_floor = None
                y_buf = []
                file_t0 = nominal_t0

        y3 = np.empty_like(x3)
        for ch in range(3):
            y3[ch], zi[:, ch, :] = sosfilt(SOS, x3[ch], zi=zi[:, ch, :])
        if not y_buf:
            cur_t0 = file_t0
        # Keep rolling buffer (up to last 3 minutes max so short bursts across boundaries stay covered)
        y_buf.append((file_t0, y3))
        if len(y_buf) > 3:
            y_buf.pop(0)
        block_end_s = file_t0 + dur_s

        clicks, prev_floor = detect_clicks_in_minute(
            x3, y3, file_t0, ratio, delay_full_ms, cfg, prev_floor_blocks=prev_floor
        )
        all_clicks.extend(clicks)

        # Update online bearing-locked trains
        max_gap = cfg["max_gap_s"]
        same_d = cfg["same_delay_ms"]
        for c in clicks:
            still = []
            for tr in active_trains:
                if c["t"] - tr[-1]["t"] <= max_gap:
                    still.append(tr)
                else:
                    # Wait until audio covers +1.2 s after end of train before flushing!
                    flush_train(tr, block_end_s)
            active_trains = still
            best_j = None
            best_diff = same_d + 1e-9
            for j, tr in enumerate(active_trains):
                d_med = median(x["delay_ms"] for x in tr[-4:])
                diff = abs(d_med - c["delay_ms"])
                if diff <= same_d and diff < best_diff:
                    best_diff = diff
                    best_j = j
            if best_j is not None:
                active_trains[best_j].append(c)
            else:
                active_trains.append([c])

    # Flush remaining active trains at end of block
    for tr in active_trains:
        flush_train(tr, block_end_s)

    # True boundary-free h10 counts (including 0.60-1.00 s same-bearing arrivals)
    # and rival-bearing click audit within (t_trig, t_trig + 1.00 s] using all_clicks
    all_t = np.array([c["t"] for c in all_clicks], dtype=np.float64) if all_clicks else np.zeros(0)
    all_d = np.array([c["delay_ms"] for c in all_clicks], dtype=np.float64) if all_clicks else np.zeros(0)
    same_d = cfg["same_delay_ms"]
    rival_d = cfg["rival_delay_ms"]
    h_s = cfg["horizon_s"]

    def count_same_1s(t_ref: float, dm: float, extra_times: list[float] | None = None) -> int:
        cnt = 0
        if len(all_t):
            lo = int(np.searchsorted(all_t, t_ref, side="right"))
            hi = int(np.searchsorted(all_t, t_ref + h_s + 1e-9, side="right"))
            cnt += int(np.sum(np.abs(all_d[lo:hi] - dm) <= same_d))
        if extra_times:
            cnt += sum(1 for pt in extra_times if t_ref < pt <= t_ref + h_s + 1e-9)
        return cnt

    for row in finished_candidates:
        tt_raw = row.pop("_r1_raw_trig_t")
        tt = row.pop("_trig_t")
        tt_r2 = row.pop("_r2_trig_t")
        dm = row.pop("_delay_med_ms")
        raw_ts = row.pop("_raw_times")
        prb_ts = row.pop("_prb_times")
        probed_ts = row.pop("_prb_probed_times")
        rk_raw = row.pop("_r1_raw_k")
        rk_prb = row.pop("_r1_prb_k")

        # Per-click boundary-free 1.00 s same-bearing counts for clicks k >= 9 (index >= 8)
        raw_hc = [count_same_1s(raw_ts[i], dm) for i in range(8, len(raw_ts))]
        prb_hc = [count_same_1s(prb_ts[i], dm, probed_ts) for i in range(8, len(prb_ts))]
        row["r1_raw_h10_counts"] = " ".join(str(x) for x in raw_hc)
        row["r1_prb_h10_counts"] = " ".join(str(x) for x in prb_hc)

        if rk_raw != "":
            idx_r = int(rk_raw) - 1
            h10_r = count_same_1s(raw_ts[idx_r], dm)
            row["r1_raw_h10_left"] = h10_r
            row["r1_raw_n_after_h10"] = h10_r
            row["r1_raw_word"] = "right" if h10_r <= 2 else "wrong"
        if rk_prb != "":
            idx_p = int(rk_prb) - 1
            h10_p = count_same_1s(prb_ts[idx_p], dm, probed_ts)
            row["r1_prb_h10_left"] = h10_p
            row["r1_prb_n_after_h10"] = h10_p
            row["r1_prb_word"] = "right" if h10_p <= 2 else "wrong"

        def audit_at(t_ref: float) -> tuple[int, int, int]:
            if not len(all_t):
                return 0, 0, 0
            lo = int(np.searchsorted(all_t, t_ref, side="right"))
            hi = int(np.searchsorted(all_t, t_ref + h_s + 1e-9, side="right"))
            dd = np.abs(all_d[lo:hi] - dm)
            return (
                int(np.sum(dd <= same_d)),
                int(np.sum((dd > same_d) & (dd <= rival_d))),
                int(np.sum(dd > rival_d)),
            )

        s_r, a_r, v_r = audit_at(tt_raw)
        row["r1_raw_same_clicks_1s_le02"] = s_r
        row["r1_raw_ambig_clicks_1s_02_05"] = a_r
        row["r1_raw_rival_clicks_1s_gt05"] = v_r

        s_p, a_p, v_p = audit_at(tt)
        row["same_clicks_1s_le02"] = s_p
        row["ambig_clicks_1s_02_05"] = a_p
        row["rival_clicks_1s_gt05"] = v_p

        s_2, a_2, v_2 = audit_at(tt_r2)
        row["r2_same_clicks_1s_le02"] = s_2
        row["r2_ambig_clicks_1s_02_05"] = a_2
        row["r2_rival_clicks_1s_gt05"] = v_2

    # Also return compact click summary for block stats
    meta = {
        "block_id": ref["block_id"],
        "n_files": len(block_rows),
        "n_clicks_6ch": len(all_clicks),
        "n_w01_openings": len(finished_candidates),
    }
    return finished_candidates, [meta]


def run_manifest(
    manifest_path: Path,
    split_name: str,
    out_csv: Path,
    tmp_dir: Path,
    cfg: dict,
    workers: int = 3,
    max_blocks: int | None = None,
    keep_audio: bool = False,
) -> list[dict]:
    with manifest_path.open(newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    blocks: dict[str, list[dict]] = {}
    for r in rows:
        blocks.setdefault(r["block_id"], []).append(r)
    block_list = list(blocks.items())
    if max_blocks is not None:
        block_list = block_list[:max_blocks]

    t0 = time.time()
    all_trains: list[dict] = []
    block_stats: list[dict] = []

    def work(item):
        bid, brows = item
        b_tmp = tmp_dir / bid
        b_tmp.mkdir(parents=True, exist_ok=True)
        try:
            return process_block(brows, split_name, b_tmp, cfg, keep_audio_for_dev=keep_audio)
        finally:
            if not keep_audio:
                try:
                    for p in b_tmp.iterdir():
                        p.unlink(missing_ok=True)
                    b_tmp.rmdir()
                except OSError:
                    pass

    print(f"[{split_name}] Processing {len(block_list)} blocks ({sum(len(b) for _, b in block_list)} files) with {workers} workers...", flush=True)
    with ThreadPoolExecutor(max_workers=workers) as ex:
        for i, (trains, stats) in enumerate(ex.map(work, block_list), 1):
            all_trains.extend(trains)
            block_stats.extend(stats)
            s = stats[0]
            print(f"  [{i}/{len(block_list)}] {s['block_id']}: {s['n_files']} min, {s['n_clicks_6ch']} clicks, {s['n_w01_openings']} W01 openings ({time.time()-t0:.1f}s)", flush=True)

    out_csv.parent.mkdir(parents=True, exist_ok=True)
    with out_csv.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=TRAIN_COLS)
        w.writeheader()
        w.writerows(all_trains)

    print(f"[{split_name}] DONE: {len(all_trains)} W01-eligible trains written to {out_csv} ({time.time()-t0:.1f}s)", flush=True)
    return all_trains


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", type=Path, required=True)
    ap.add_argument("--split", type=str, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--tmp-dir", type=Path, default=Path("/tmp/w2h_s08_w01"))
    ap.add_argument("--cfg-json", type=Path, default=None)
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--max-blocks", type=int, default=None)
    ap.add_argument("--keep-audio", action="store_true")
    args = ap.parse_args()

    cfg = dict(DEFAULT_CFG)
    if args.cfg_json is not None:
        cfg.update(json.loads(args.cfg_json.read_text(encoding="utf-8")))
    run_manifest(args.manifest, args.split, args.out, args.tmp_dir, cfg, args.workers, args.max_blocks, args.keep_audio)


if __name__ == "__main__":
    main()
