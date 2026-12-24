#!/usr/bin/env python3
"""
Pre-registered Stage 4 (LISTENER) 3D foraging spatial-response scorer for ADEON
4-channel AMAR bottom landers (BLE & SAV). See experiments/adeon-listener-plan.md.

Modes:
  --selftest               Synthetic 4-ch orthogonal-triad audio verification (zero files)
  --power-check            Dev-calibrated synthetic power (>=80%) & null/#244 FP (<5%) audit
  --dev <AUDIO_DIR>        Run frozen pipeline on the 3 spent dev dates (7 FLACs)
  --holdout <AUDIO_DIR>    Run frozen pipeline on the 26 pre-registered holdout dates
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
import time
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, find_peaks, hilbert, sosfiltfilt

# ---------------------------------------------------------------------------
# Frozen constants & manifests (matching experiments/adeon-listener-plan.md)
# ---------------------------------------------------------------------------
FS = 16000
PAIRS = ((0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3))
TRIANGLES = ((0, 1, 2), (0, 1, 3), (0, 2, 3), (1, 2, 3))
PAIR_IDX = {p: i for i, p in enumerate(PAIRS)}

W_HORIZON_S = 30.0
RHO_PAST = 0.20  # Frozen from dev dates (r_dev=0.235, rho_dev=0.193)
MIN_SEP_DEG = 15.0
MIN_CLICKS_HALF = 10
MIN_SPAN_FRAC = 0.65
K_SHIFTS = 999
K_DATE_FLIPS = 9999
SHIFT_SEED = 42
FLIP_SEED = 43
SHIFT_MIN_S = 45.0

SPENT_DATES = frozenset({
    "2019-02-14",
    "2019-03-29",
    "2019-04-16",
    "2019-07-31",
    "2019-11-02",
})


@dataclass(frozen=True)
class FileSpec:
    date_utc: str
    deployment: str
    site: str
    amar: str
    depth_m: float
    c_mps: float
    filename: str
    sha256: str | None = None


DEV_MANIFEST: tuple[FileSpec, ...] = (
    FileSpec("2019-04-16", "ADEON3", "BLE", "amar384", 868.0, 1494.2,
             "AMAR384.20190416T170618Z.flac",
             "9695994a0f34e4c7e1afd7c9b7f2fc4d0a6127079c5b1444e188c6704f8ad6a6"),
    FileSpec("2019-04-16", "ADEON3", "BLE", "amar384", 868.0, 1494.2,
             "AMAR384.20190416T174618Z.flac",
             "df6bf149260d4229b1b66a9947b6258d1b16e3dc9029c25dc33dc1b1fef4160b"),
    FileSpec("2019-04-16", "ADEON3", "BLE", "amar384", 868.0, 1494.2,
             "AMAR384.20190416T180618Z.flac",
             "4d5527ddae226dd6bbd7faab04122f24f316da820abf83004621627c60300241"),
    FileSpec("2019-11-02", "ADEON3", "BLE", "amar384", 868.0, 1494.2,
             "AMAR384.20191102T180618Z.flac",
             "5b26ebd2183d83dc46399f45cd8bcf873194e17f8f283135d6d989dfec35521a"),
    FileSpec("2019-11-02", "ADEON3", "BLE", "amar384", 868.0, 1494.2,
             "AMAR384.20191102T184618Z.flac",
             "18e30070257f13d65b61a01695f7923c4887ce0a363899a883ec63a13c8fb243"),
    FileSpec("2019-07-31", "ADEON3", "SAV", "amar509", 790.0, 1488.1,
             "AMAR509.20190731T160141Z.flac",
             "e2299ed1d92e28d190d33d9f3be165e8cd9a0f6620b12ab1a67fce970e2a795c"),
    FileSpec("2019-07-31", "ADEON3", "SAV", "amar509", 790.0, 1488.1,
             "AMAR509.20190731T164141Z.flac",
             "517cf34ed53344d96275faacb5762faafdd1e8ef0d35a3266853b99ffb2a5ad1"),
)

HOLDOUT_MANIFEST: tuple[FileSpec, ...] = (
    FileSpec("2018-11-29", "ADEON3", "BLE", "amar384", 868.0, 1494.2, "AMAR384.20181129T070618Z.flac"),
    FileSpec("2018-12-18", "ADEON3", "BLE", "amar384", 868.0, 1494.2, "AMAR384.20181218T210618Z.flac"),
    FileSpec("2019-01-30", "ADEON3", "BLE", "amar384", 868.0, 1494.2, "AMAR384.20190130T230618Z.flac"),
    FileSpec("2019-02-21", "ADEON3", "BLE", "amar384", 868.0, 1494.2, "AMAR384.20190221T010618Z.flac"),
    FileSpec("2019-08-26", "ADEON3", "BLE", "amar384", 868.0, 1494.2, "AMAR384.20190826T050618Z.flac"),
    FileSpec("2019-10-15", "ADEON3", "BLE", "amar384", 868.0, 1494.2, "AMAR384.20191015T230618Z.flac"),
    FileSpec("2019-10-30", "ADEON4", "BLE", "amar705", 900.0, 1494.2, "AMAR705.20191030T095956Z.flac"),
    FileSpec("2019-11-05", "ADEON4", "BLE", "amar705", 900.0, 1494.2, "AMAR705.20191105T175958Z.flac"),
    FileSpec("2020-04-14", "ADEON4", "BLE", "amar705", 900.0, 1494.2, "AMAR705.20200414T085958Z.flac"),
    FileSpec("2020-06-08", "ADEON4", "BLE", "amar705", 900.0, 1494.2, "AMAR705.20200608T215958Z.flac"),
    FileSpec("2020-06-15", "ADEON4", "BLE", "amar705", 900.0, 1494.2, "AMAR705.20200615T175956Z.flac"),
    FileSpec("2020-08-16", "ADEON4", "BLE", "amar705", 900.0, 1494.2, "AMAR705.20200816T165956Z.flac"),
    FileSpec("2020-10-24", "ADEON4", "BLE", "amar705", 900.0, 1494.2, "AMAR705.20201024T085956Z.flac"),
    FileSpec("2019-04-17", "ADEON3", "SAV", "amar509", 790.0, 1488.1, "AMAR509.20190417T160141Z.flac"),
    FileSpec("2019-04-30", "ADEON3", "SAV", "amar509", 790.0, 1488.1, "AMAR509.20190430T130141Z.flac"),
    FileSpec("2019-05-01", "ADEON3", "SAV", "amar509", 790.0, 1488.1, "AMAR509.20190501T030141Z.flac"),
    FileSpec("2019-06-07", "ADEON3", "SAV", "amar509", 790.0, 1488.1, "AMAR509.20190607T180141Z.flac"),
    FileSpec("2019-06-16", "ADEON3", "SAV", "amar509", 790.0, 1488.1, "AMAR509.20190616T080141Z.flac"),
    FileSpec("2020-01-12", "ADEON4", "SAV", "amar679", 814.0, 1488.1, "AMAR679.20200112T205359Z.flac"),
    FileSpec("2020-04-02", "ADEON4", "SAV", "amar679", 814.0, 1488.1, "AMAR679.20200402T055401Z.flac"),
    FileSpec("2020-04-12", "ADEON4", "SAV", "amar679", 814.0, 1488.1, "AMAR679.20200412T025401Z.flac"),
    FileSpec("2020-05-03", "ADEON4", "SAV", "amar679", 814.0, 1488.1, "AMAR679.20200503T075401Z.flac"),
    FileSpec("2020-05-16", "ADEON4", "SAV", "amar679", 814.0, 1488.1, "AMAR679.20200516T005359Z.flac"),
    FileSpec("2020-06-22", "ADEON4", "SAV", "amar679", 814.0, 1488.1, "AMAR679.20200622T195401Z.flac"),
    FileSpec("2020-09-28", "ADEON4", "SAV", "amar679", 814.0, 1488.1, "AMAR679.20200928T215401Z.flac"),
    FileSpec("2020-11-02", "ADEON4", "SAV", "amar679", 814.0, 1488.1, "AMAR679.20201102T105359Z.flac"),
)

# Enforce holdout hygiene invariant at import time
assert len({f.date_utc for f in HOLDOUT_MANIFEST}) == len(HOLDOUT_MANIFEST) == 26
assert not ({f.date_utc for f in HOLDOUT_MANIFEST} & SPENT_DATES)


# ---------------------------------------------------------------------------
# I/O & SHA-256 verification
# ---------------------------------------------------------------------------
def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_sha256_map(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if len(parts) >= 2:
            out[Path(parts[1]).name] = parts[0].lower()
    return out


def resolve_expected_sha(sp: FileSpec, sha_map: dict[str, str] | None) -> str | None:
    if sha_map is None:
        return sp.sha256
    if sp.filename not in sha_map:
        raise ValueError(f"Missing SHA-256 entry for {sp.filename} in provided checksum file")
    return sha_map[sp.filename]


def load_flac_4ch(path: Path, expected_sha: str | None = None) -> np.ndarray:
    if not path.is_file():
        raise FileNotFoundError(f"Missing audio file: {path}")
    if expected_sha is not None:
        actual = sha256_file(path)
        if actual != expected_sha.lower():
            raise ValueError(f"SHA-256 mismatch for {path.name}: got {actual}, expected {expected_sha}")
    x, sr = sf.read(str(path), dtype="float32", always_2d=True)
    if sr != FS or x.shape[1] != 4:
        raise ValueError(f"Expected 4-ch {FS} Hz FLAC for {path.name}, got shape={x.shape}, sr={sr}")
    return x


# ---------------------------------------------------------------------------
# 4-Channel Click Detection & Batched 16x Sub-Sample 6-Pair TDOA
# ---------------------------------------------------------------------------
def compute_tdoa_batch(
    x_wins: np.ndarray,
    e_wins: np.ndarray,
    fs: int = FS,
    max_lag_ms: float = 0.85,
    upsample: int = 16,
) -> dict[str, np.ndarray]:
    """
    Vectorized 6-pair sub-sample GCC-PHAT (2-7.5 kHz), waveform NCC, and Hilbert
    envelope NCC over a batch of click windows of shape (B, N_win, 4).
    Sign convention: tau_ij = t_j - t_i (ms; positive if ch j lags ch i).
    """
    b_sz, n_win, _ = x_wins.shape
    n_fft = 1 << int(math.ceil(math.log2(2 * n_win)))
    n_up = n_fft * upsample
    max_lag_up = int(math.ceil((max_lag_ms * 1e-3) * fs * upsample))

    win = np.hanning(n_win).astype(np.float64)[None, :, None]
    xw = x_wins.astype(np.float64) * win
    ew = e_wins.astype(np.float64) * win
    ew -= np.mean(ew, axis=1, keepdims=True)

    X = np.fft.rfft(xw, n=n_fft, axis=1)
    E = np.fft.rfft(ew, n=n_fft, axis=1)
    x_norm = np.sqrt(np.sum(xw ** 2, axis=1)) + 1e-15  # (B, 4)
    e_norm = np.sqrt(np.sum(ew ** 2, axis=1)) + 1e-15

    freqs = np.fft.rfftfreq(n_fft, d=1.0 / fs)
    band_mask = ((freqs >= 2000.0) & (freqs <= 7500.0)).astype(np.float64)[None, :]
    n_bins = X.shape[1]

    tau_phat = np.zeros((b_sz, 6), dtype=np.float64)
    tau_wav = np.zeros((b_sz, 6), dtype=np.float64)
    wav_r = np.zeros((b_sz, 6), dtype=np.float64)
    env_r = np.zeros((b_sz, 6), dtype=np.float64)

    n_seg = 2 * max_lag_up + 1
    b_idx = np.arange(b_sz)

    def parabolic_vec(seg: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        k = np.argmax(seg, axis=1)
        pk_val = seg[b_idx, k]
        kf = k.astype(np.float64)
        mid = (k > 0) & (k < n_seg - 1)
        if np.any(mid):
            km = k[mid]
            bm = b_idx[mid]
            y0 = seg[bm, km - 1]
            y1 = seg[bm, km]
            y2 = seg[bm, km + 1]
            denom = y0 - 2.0 * y1 + y2
            ok = np.abs(denom) > 1e-12
            delta = np.zeros_like(denom)
            delta[ok] = 0.5 * (y0[ok] - y2[ok]) / denom[ok]
            delta = np.where(np.abs(delta) <= 1.0, delta, 0.0)
            kf[mid] = km + delta
        lag_ms = (kf - max_lag_up) / (fs * upsample) * 1e3
        return lag_ms, pk_val

    for p_i, (i, j) in enumerate(PAIRS):
        G = X[:, :, j] * np.conj(X[:, :, i])

        # 1. Band-limited GCC-PHAT
        mag = np.abs(G)
        G_phat = np.where(mag > 1e-15, (G / (mag + 1e-12)) * band_mask, 0.0)
        G_pad = np.zeros((b_sz, n_up // 2 + 1), dtype=np.complex128)
        G_pad[:, :n_bins] = G_phat
        G_pad[:, n_bins - 1] *= 0.5
        cc_p = np.fft.irfft(G_pad, n=n_up, axis=1) * upsample
        seg_p = np.concatenate([cc_p[:, -max_lag_up:], cc_p[:, : max_lag_up + 1]], axis=1)
        tau_phat[:, p_i], _ = parabolic_vec(seg_p)

        # 2. Waveform NCC
        G_pad.fill(0.0)
        G_pad[:, :n_bins] = G
        G_pad[:, n_bins - 1] *= 0.5
        cc_w = np.fft.irfft(G_pad, n=n_up, axis=1) * upsample / (x_norm[:, i] * x_norm[:, j])[:, None]
        seg_w = np.concatenate([cc_w[:, -max_lag_up:], cc_w[:, : max_lag_up + 1]], axis=1)
        tau_wav[:, p_i], wav_r[:, p_i] = parabolic_vec(seg_w)

        # 3. Hilbert Envelope NCC
        Ge = E[:, :, j] * np.conj(E[:, :, i])
        G_pad.fill(0.0)
        G_pad[:, :n_bins] = Ge
        G_pad[:, n_bins - 1] *= 0.5
        cc_e = np.fft.irfft(G_pad, n=n_up, axis=1) * upsample / (e_norm[:, i] * e_norm[:, j])[:, None]
        seg_e = np.concatenate([cc_e[:, -max_lag_up:], cc_e[:, : max_lag_up + 1]], axis=1)
        _, env_r[:, p_i] = parabolic_vec(seg_e)

    clos_p = np.zeros(b_sz, dtype=np.float64)
    for i, j, k in TRIANGLES:
        c_tri = np.abs(tau_phat[:, PAIR_IDX[(i, j)]] + tau_phat[:, PAIR_IDX[(j, k)]] - tau_phat[:, PAIR_IDX[(i, k)]])
        clos_p = np.maximum(clos_p, c_tri)

    return {
        "tau_phat": tau_phat,
        "tau_wav": tau_wav,
        "wav_r": wav_r,
        "env_r": env_r,
        "clos_phat": clos_p,
    }


def preprocess_bandpass_env(x_raw: np.ndarray, fs: int = FS) -> tuple[np.ndarray, np.ndarray]:
    sos = butter(4, [2000.0, 7500.0], btype="bandpass", fs=fs, output="sos")
    x_bp = sosfiltfilt(sos, x_raw.astype(np.float64), axis=0).astype(np.float32)
    env = np.abs(hilbert(x_bp, axis=0)).astype(np.float32)
    return x_bp, env


def detect_coherent_clicks(
    x_bp: np.ndarray,
    env_4ch: np.ndarray,
    shifts_s: tuple[float, float, float, float] = (0.0, 0.0, 0.0, 0.0),
    fs: int = FS,
    min_trig_snr_db: float = 8.0,
    min_peak_dist_ms: float = 12.0,
    win_half_ms: float = 4.0,
    batch_size: int = 256,
) -> tuple[list[dict], int]:
    """
    Detect candidate peaks on Ch1 (idx 0) and apply frozen pre-geometry 4-ch coherence gate.
    Returns (coherent_clicks, n_raw_triggers).
    """
    if any(s != 0.0 for s in shifts_s):
        xb = np.empty_like(x_bp)
        ev = np.empty_like(env_4ch)
        for c, sh in enumerate(shifts_s):
            k = int(round(sh * fs))
            xb[:, c] = np.roll(x_bp[:, c], k)
            ev[:, c] = np.roll(env_4ch[:, c], k)
    else:
        xb, ev = x_bp, env_4ch

    e0 = ev[:, 0]
    n_samp = len(e0)
    block = 2 * fs
    n_blk = (n_samp + block - 1) // block
    noise_med = np.empty(n_blk, dtype=np.float32)
    noise_mad = np.empty(n_blk, dtype=np.float32)
    for b in range(n_blk):
        seg = e0[b * block : min((b + 1) * block, n_samp)]
        m = float(np.median(seg))
        mad = float(np.median(np.abs(seg - m))) * 1.4826 + 1e-12
        noise_med[b] = m
        noise_mad[b] = mad

    idx_blk = np.arange(n_samp) // block
    snr_thr = 10.0 ** (min_trig_snr_db / 20.0)
    thr_lin = noise_med[idx_blk] + snr_thr * noise_mad[idx_blk]
    snr_ratio = e0 / (noise_med[idx_blk] + 1e-12)
    score = np.where((e0 > thr_lin) & (snr_ratio >= snr_thr), e0, 0.0)

    dist = int(round(min_peak_dist_ms * 1e-3 * fs))
    peaks, _ = find_peaks(score, distance=dist)
    half = int(round(win_half_ms * 1e-3 * fs))
    peaks = peaks[(peaks >= half + 16) & (peaks + half + 16 < n_samp)]
    n_trig = int(len(peaks))
    if n_trig == 0:
        return [], 0

    ch_med = np.median(ev[::16], axis=0).astype(np.float64) + 1e-12
    ch_scale = ch_med / ch_med[0]
    offsets = np.arange(-half, half)

    clicks: list[dict] = []
    for s0 in range(0, n_trig, batch_size):
        p_chunk = peaks[s0 : s0 + batch_size]
        idx_mat = p_chunk[:, None] + offsets[None, :]
        x_wins = xb[idx_mat, :]  # (B, 2*half, 4)
        e_wins = ev[idx_mat, :]

        loc_med0 = noise_med[p_chunk // block].astype(np.float64)[:, None] + 1e-12
        pk_amp = np.max(e_wins, axis=1).astype(np.float64)
        snr_ch = 20.0 * np.log10((pk_amp / (loc_med0 * ch_scale[None, :])) + 1e-12)
        min_snr = np.min(snr_ch, axis=1)

        res = compute_tdoa_batch(x_wins, e_wins, fs=fs)
        min_env = np.min(res["env_r"], axis=1)
        min_wav = np.min(res["wav_r"], axis=1)
        max_lag = np.max(np.abs(res["tau_phat"]), axis=1)
        max_pw = np.max(np.abs(res["tau_phat"] - res["tau_wav"]), axis=1)
        clos = res["clos_phat"]

        keep = (
            (min_snr >= 6.0)
            & (min_env >= 0.70)
            & (min_wav >= 0.45)
            & (clos <= 0.030)
            & (max_pw <= 0.080)
            & (max_lag <= 0.55)
        )
        for j in np.flatnonzero(keep):
            clicks.append({
                "t_s": float(p_chunk[j]) / fs,
                "min_snr_db": float(min_snr[j]),
                "min_env_r": float(min_env[j]),
                "min_wav_r": float(min_wav[j]),
                "clos_ms": float(clos[j]),
                "tau_phat": res["tau_phat"][j].copy(),
            })
    return clicks, n_trig


# ---------------------------------------------------------------------------
# Per-Deployment Deterministic 6-DOF Orthogonal-Triad Calibration & 3D DOA
# ---------------------------------------------------------------------------
def build_orthogonal_geometry(L_m: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Canonical operational ADEON3/ADEON4 right-angle orthogonal triad:
      Ch1 (idx 0) = (0, 0, +L)  top vertical mast (+Z)
      Ch2 (idx 1) = (+L, 0, 0)  horizontal arm (+X)
      Ch3 (idx 2) = (0, 0, 0)   corner origin
      Ch4 (idx 3) = (0, +L, 0)  horizontal arm (+Y)
    tau_ij = t_j - t_i = -((P_j - P_i) . u) / c.
    """
    P = np.array([
        [0.0, 0.0, L_m],
        [L_m, 0.0, 0.0],
        [0.0, 0.0, 0.0],
        [0.0, L_m, 0.0],
    ], dtype=np.float64)
    M = np.array([-(P[j] - P[i]) for i, j in PAIRS], dtype=np.float64)
    return P, M, np.linalg.pinv(M)


def calibrate_deployment_geometry(
    all_clicks: list[dict],
    c_mps: float,
    strict: bool = True,
) -> dict:
    """
    Deterministic 6-DOF orthogonal-triad calibration from pooled high-SNR clicks
    of a deployment (purely acoustic geometry; zero behavioral outcomes).
    """
    hi = [
        c["tau_phat"]
        for c in all_clicks
        if c["min_snr_db"] >= 12.0 and c["min_env_r"] >= 0.78
        and c["min_wav_r"] >= 0.50 and c["clos_ms"] <= 0.025
    ]
    if len(hi) < 20:
        raise RuntimeError(f"Insufficient high-SNR clicks for 6-DOF calibration (n={len(hi)})")

    taus = np.asarray(hi, dtype=np.float64)  # (N, 6) ms

    def tau_signed(a: int, b: int) -> np.ndarray:
        if a < b:
            return taus[:, PAIR_IDX[(a, b)]] * 1e-3
        return -taus[:, PAIR_IDX[(b, a)]] * 1e-3

    # Test all 4 candidate corners: under orthogonal triad, sum of squared lags from true corner = (L/c)^2
    corner_stats = {}
    corner_raw = {}
    for c_idx in range(4):
        others = [k for k in range(4) if k != c_idx]
        t_legs = np.column_stack([tau_signed(c_idx, o) for o in others])
        L_est = c_mps * np.sqrt(np.sum(t_legs ** 2, axis=1))
        med = float(np.median(L_est))
        iqr = float(np.percentile(L_est, 75) - np.percentile(L_est, 25))
        cv = float(iqr / 1.349 / max(med, 1e-9)) * 100.0
        corner_raw[c_idx] = {"L_med_m": med, "rob_cv_pct": cv}
        corner_stats[c_idx] = {"L_med_m": round(med, 4), "rob_cv_pct": round(cv, 2)}

    best_corner = min(corner_raw, key=lambda k: corner_raw[k]["rob_cv_pct"])

    # Unconstrained 6-DOF ellipsoid anchored at corner Ch3 (idx 2) -> (Ch1, Ch2, Ch4)
    t3 = np.column_stack([tau_signed(2, 0), tau_signed(2, 1), tau_signed(2, 3)])
    D = np.column_stack([
        t3[:, 0] ** 2, t3[:, 1] ** 2, t3[:, 2] ** 2,
        2.0 * t3[:, 0] * t3[:, 1], 2.0 * t3[:, 0] * t3[:, 2], 2.0 * t3[:, 1] * t3[:, 2],
    ])
    a, _, _, _ = np.linalg.lstsq(D, np.ones(len(t3)), rcond=None)
    A = np.array([[a[0], a[3], a[4]], [a[3], a[1], a[5]], [a[4], a[5], a[2]]], dtype=np.float64)
    eigs = np.linalg.eigvalsh(A)
    if np.min(eigs) <= 0:
        raise RuntimeError(f"Non-PSD 6-DOF calibration ellipsoid (eigs={eigs})")
    G = np.linalg.inv(A) * (c_mps ** 2)  # m^2
    L31, L32, L34 = math.sqrt(G[0, 0]), math.sqrt(G[1, 1]), math.sqrt(G[2, 2])
    legs_arr = np.array([L31, L32, L34], dtype=np.float64)
    arm_leg_cv_pct = float(np.std(legs_arr) / max(float(np.mean(legs_arr)), 1e-9)) * 100.0
    ang_zx = math.degrees(math.acos(max(-1.0, min(1.0, G[0, 1] / (L31 * L32)))))
    ang_zy = math.degrees(math.acos(max(-1.0, min(1.0, G[0, 2] / (L31 * L34)))))
    ang_xy = math.degrees(math.acos(max(-1.0, min(1.0, G[1, 2] / (L32 * L34)))))

    L_eff_m = corner_raw[2]["L_med_m"]
    cv_pct = corner_raw[2]["rob_cv_pct"]
    # tau_13 = t_3 - t_1 = taus[:, PAIR_IDX[(0, 2)]]; upper-hemisphere asymmetry checks Ch1 (+Z) faces water column
    tau_13 = taus[:, PAIR_IDX[(0, 2)]]
    tau_13_p05 = float(np.percentile(tau_13, 5))
    tau_13_med = float(np.median(tau_13))
    tau_13_p95 = float(np.percentile(tau_13, 95))

    cal = {
        "n_calib_clicks": int(len(taus)),
        "best_corner_idx": int(best_corner),
        "corner_stats": corner_stats,
        "L_eff_m": round(L_eff_m, 4),
        "rob_cv_pct": round(cv_pct, 2),
        "arm_leg_cv_pct": round(arm_leg_cv_pct, 2),
        "legs_cm": [round(L31 * 100.0, 2), round(L32 * 100.0, 2), round(L34 * 100.0, 2)],
        "angles_deg": [round(ang_zx, 1), round(ang_zy, 1), round(ang_xy, 1)],
        "tau_13_p05_p50_p95_ms": [round(tau_13_p05, 4), round(tau_13_med, 4), round(tau_13_p95, 4)],
        "passed": (
            best_corner == 2
            and cv_pct < 6.0
            and arm_leg_cv_pct < 6.0
            and 0.44 <= L_eff_m <= 0.56
            and all(80.0 <= ang <= 100.0 for ang in (ang_zx, ang_zy, ang_xy))
            and tau_13_p95 >= 0.10
            and (tau_13_p95 + tau_13_p05) >= 0.05
        ),
    }
    if strict and not cal["passed"]:
        raise RuntimeError(f"6-DOF deployment geometry calibration FAILED: {cal}")
    return cal


def invert_3d_phys_clicks(raw_clicks: list[dict], c_mps: float, L_m: float) -> list[dict]:
    if not raw_clicks:
        return []
    _, M, pinv_M = build_orthogonal_geometry(L_m)
    tau_s = np.asarray([c["tau_phat"] for c in raw_clicks], dtype=np.float64) * 1e-3
    u_raw = c_mps * (tau_s @ pinv_M.T)
    u_norm = np.linalg.norm(u_raw, axis=1)
    u_unit = u_raw / np.maximum(u_norm[:, None], 1e-12)
    tau_pred = (u_unit / c_mps) @ M.T
    fit_rms_us = np.sqrt(np.mean((tau_s - tau_pred) ** 2, axis=1)) * 1e6
    az = np.degrees(np.arctan2(u_unit[:, 1], u_unit[:, 0])) % 360.0
    el = np.degrees(np.arcsin(np.clip(u_unit[:, 2], -1.0, 1.0)))

    out: list[dict] = []
    for k, c in enumerate(raw_clicks):
        if 0.88 <= u_norm[k] <= 1.12 and fit_rms_us[k] <= 25.0:
            out.append({
                "t_s": c["t_s"],
                "min_snr_db": c["min_snr_db"],
                "u": u_unit[k],
                "az_deg": float(az[k]),
                "el_deg": float(el[k]),
                "fit_rms_us": float(fit_rms_us[k]),
            })
    return out


# ---------------------------------------------------------------------------
# 3D Tracking, Non-Chaining Multipath Collapse & Full-Band Species Filter
# ---------------------------------------------------------------------------
def ang_dist_deg(u1: np.ndarray, u2: np.ndarray) -> float:
    return float(math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(u1, u2)))))))


def az_diff_deg(a1: float, a2: float) -> float:
    return abs((a1 - a2 + 180.0) % 360.0 - 180.0)


def track_whales_3d(clicks: list[dict], max_dt: float = 10.0, max_ang_deg: float = 6.5) -> list[list[int]]:
    tracks: list[dict] = []
    for idx, c in enumerate(clicks):
        u = c["u"]
        t = c["t_s"]
        best_ti = -1
        best_ang = max_ang_deg
        for ti, tr in enumerate(tracks):
            dt = t - tr["last_t"]
            if 0.0 <= dt <= max_dt:
                ang = ang_dist_deg(u, tr["u_ema"])
                if ang < best_ang:
                    best_ang = ang
                    best_ti = ti
        if best_ti >= 0:
            tr = tracks[best_ti]
            tr["idxs"].append(idx)
            u_new = 0.85 * tr["u_ema"] + 0.15 * u
            tr["u_ema"] = u_new / (np.linalg.norm(u_new) + 1e-12)
            tr["last_t"] = t
        else:
            tracks.append({"idxs": [idx], "u_ema": u.copy(), "last_t": t})

    return [tr["idxs"] for tr in tracks if len(tr["idxs"]) >= 20]


def check_multipath_link(clicks: list[dict], idxs_a: list[int], idxs_b: list[int]) -> bool:
    ta = np.array([clicks[i]["t_s"] for i in idxs_a], dtype=np.float64)
    tb = np.array([clicks[i]["t_s"] for i in idxs_b], dtype=np.float64)
    dts = []
    for t in tb:
        lo = np.searchsorted(ta, t - 1.15)
        hi = np.searchsorted(ta, t + 1.15)
        for p in range(lo, hi):
            dt = t - ta[p]
            if 0.025 <= abs(dt) <= 1.15:
                dts.append(dt)
    if len(dts) < 10:
        return False
    arr = np.asarray(dts, dtype=np.float64)
    hist, edges = np.histogram(arr, bins=np.linspace(-1.15, 1.15, 116))
    k = int(np.argmax(hist))
    enrich = float(hist[k]) / (float(np.median(hist)) + 0.5)
    w_lo, w_hi = edges[max(0, k - 1)], edges[min(len(edges) - 1, k + 2)]
    in_w = int(np.sum((arr >= w_lo) & (arr <= w_hi)))
    return bool(in_w >= 10 and enrich >= 5.0)


def cluster_whales_no_chaining(clicks: list[dict], major_tracks: list[list[int]]) -> list[dict]:
    """Non-chaining azimuth-anchor + multipath collapse selecting lowest-elevation direct track."""
    meta = []
    for idxs in major_tracks:
        az_r = np.radians([clicks[i]["az_deg"] for i in idxs])
        az_m = float(np.degrees(np.arctan2(np.mean(np.sin(az_r)), np.mean(np.cos(az_r)))) % 360.0)
        el_m = float(np.mean([clicks[i]["el_deg"] for i in idxs]))
        meta.append({"idxs": idxs, "n": len(idxs), "az": az_m, "el": el_m})

    order = sorted(range(len(meta)), key=lambda i: -meta[i]["n"])
    clusters: list[dict] = []
    for mi in order:
        az = meta[mi]["az"]
        best_ci = -1
        best_d = 1e9
        for ci, cl in enumerate(clusters):
            daz = az_diff_deg(az, cl["anchor_az"])
            if daz <= 10.0 and daz < best_d:
                best_d = daz
                best_ci = ci
            elif daz <= 16.0 and daz < best_d:
                if check_multipath_link(clicks, meta[cl["members"][0]]["idxs"], meta[mi]["idxs"]):
                    best_d = daz
                    best_ci = ci
        if best_ci >= 0:
            clusters[best_ci]["members"].append(mi)
        else:
            clusters.append({"anchor_az": az, "members": [mi]})

    whales = []
    for cl in clusters:
        ms = cl["members"]
        max_n = max(meta[i]["n"] for i in ms)
        big = [i for i in ms if meta[i]["n"] >= 0.25 * max_n]
        prim = min(big, key=lambda i: meta[i]["el"])
        pidxs = meta[prim]["idxs"]
        whales.append({
            "primary_idxs": pidxs,
            "n_layers": len(ms),
            "az_deg": meta[prim]["az"],
            "el_deg": meta[prim]["el"],
            "ts": np.array([clicks[i]["t_s"] for i in pidxs], dtype=np.float64),
            "us": np.array([clicks[i]["u"] for i in pidxs], dtype=np.float64),
            "azs": np.array([clicks[i]["az_deg"] for i in pidxs], dtype=np.float64),
            "els": np.array([clicks[i]["el_deg"] for i in pidxs], dtype=np.float64),
        })

    # Post-clustering multipath guard across final direct-path representatives:
    # lowest-elevation direct paths first; absorb higher-elevation time-locked echoes within 16 deg azimuth.
    whales.sort(key=lambda w: (w["el_deg"], -len(w["primary_idxs"])))
    deduped: list[dict] = []
    for w in whales:
        absorbed = False
        for kept in deduped:
            if az_diff_deg(w["az_deg"], kept["az_deg"]) <= 16.0:
                if check_multipath_link(clicks, kept["primary_idxs"], w["primary_idxs"]):
                    kept["n_layers"] += w["n_layers"]
                    absorbed = True
                    break
        if not absorbed:
            deduped.append(w)
    return deduped


def quiet_floor_psd(x_ch0: np.ndarray, n_fft: int = 1024) -> np.ndarray:
    """20th-percentile PSD across 400 evenly spaced 512-sample Hanning blocks."""
    win = np.hanning(512)
    hi = max(1001, len(x_ch0) - 2000)
    lo = min(1000, max(0, hi - 512))
    idxs = np.linspace(lo, max(lo, len(x_ch0) - 513), 400).astype(int)
    ps = np.empty((len(idxs), n_fft // 2 + 1), dtype=np.float64)
    for k, i in enumerate(idxs):
        seg = x_ch0[i : i + 512].astype(np.float64)
        seg -= np.mean(seg)
        ps[k] = np.abs(np.fft.rfft(seg * win, n=n_fft)) ** 2
    return np.percentile(ps, 20, axis=0)


def classify_track_species(x_ch0: np.ndarray, p_floor: np.ndarray, click_times: np.ndarray) -> dict:
    """
    Deterministic full-band (50 Hz - 7.8 kHz) uniform-track species classifier
    with quiet-floor-referenced HF-delphinid and low-frequency minke acoustic vetoes.
    """
    n_c = len(click_times)
    if n_c == 0:
        return {"cls": "EMPTY"}
    if n_c > 120:
        sample_ts = click_times[np.linspace(0, n_c - 1, 120).astype(int)]
    else:
        sample_ts = click_times

    n_fft = 1024
    fr = np.fft.rfftfreq(n_fft, 1.0 / FS)
    win = np.hanning(512)
    specs = []
    for ct in sample_ts:
        c = int(round(float(ct) * FS))
        if c - 256 < 0 or c + 256 >= len(x_ch0):
            continue
        seg = x_ch0[c - 256 : c + 256].astype(np.float64)
        seg -= np.mean(seg)
        specs.append(np.abs(np.fft.rfft(seg * win, n=n_fft)) ** 2)
    if not specs:
        return {"cls": "EMPTY"}

    spec_arr = np.asarray(specs, dtype=np.float64)
    p_med = np.median(spec_arr, axis=0)
    p_p75 = np.percentile(spec_arr, 75, axis=0)

    def band_stats(p_sig: np.ndarray, f0: float, f1: float) -> tuple[float, float]:
        m = (fr >= f0) & (fr < f1)
        s = float(np.mean(p_sig[m]))
        b = float(np.mean(p_floor[m]))
        return 10.0 * math.log10((s + 1e-25) / (b + 1e-25)), max(s - b, 1e-25)

    s200_m, _ = band_stats(p_med, 200, 500)
    s500_m, _ = band_stats(p_med, 500, 2000)
    _, e1to4p5_m = band_stats(p_med, 1000, 4500)
    _, e6p5_m = band_stats(p_med, 6500, 7800)
    exc_mh_m = 10.0 * math.log10((e1to4p5_m + 1e-25) / (e6p5_m + 1e-25))

    s200_75, e200_75 = band_stats(p_p75, 200, 500)
    s500_75, _ = band_stats(p_p75, 500, 2000)
    s2k_75, e2k_75 = band_stats(p_p75, 2000, 4500)
    _, e1to4p5_75 = band_stats(p_p75, 1000, 4500)
    _, e6p5_75 = band_stats(p_p75, 6500, 7800)
    exc_mh_75 = 10.0 * math.log10((e1to4p5_75 + 1e-25) / (e6p5_75 + 1e-25))

    sos = butter(4, [1500.0, 7500.0], btype="bandpass", fs=FS, output="sos")
    fwhm_ts = sample_ts if len(sample_ts) <= 25 else sample_ts[np.linspace(0, len(sample_ts) - 1, 25).astype(int)]
    fwhms = []
    for ct in fwhm_ts:
        c = int(round(float(ct) * FS))
        if c - 800 < 0 or c + 800 >= len(x_ch0):
            continue
        seg = sosfiltfilt(sos, x_ch0[c - 800 : c + 800].astype(np.float64))
        e = np.abs(hilbert(seg))
        w = e[800 - 80 : 800 + 80]
        pk = int(np.argmax(w))
        v0 = float(w[pk]) + 1e-12
        ab = np.flatnonzero(w[max(0, pk - 40) : min(len(w), pk + 40)] >= 0.5 * v0)
        if len(ab) >= 1:
            fwhms.append((ab[-1] - ab[0] + 1) / FS * 1e3)
    fwhm_med = float(np.median(fwhms)) if fwhms else 0.0

    minke_veto = (
        (s200_75 > s500_75 + 3.5 and s200_75 >= 10.0)
        or (s200_m > s500_m + 3.5 and s200_m >= 9.0)
        or (e200_75 > e2k_75 * 10.0 and s200_75 >= 11.0)
    )
    hf_veto = (fwhm_med < 0.55) or (exc_mh_75 < 5.0 and exc_mh_m < 5.0)
    sw_ok = (not minke_veto) and (not hf_veto) and (max(s500_75, s2k_75) >= 8.0) and (exc_mh_75 >= 6.0)
    cls = "MINKE" if minke_veto else ("HF_DELPH" if hf_veto else ("SW" if sw_ok else "WEAK"))
    return {
        "cls": cls,
        "fwhm_ms": round(fwhm_med, 2),
        "exc_mh_75_db": round(exc_mh_75, 1),
        "s200_75": round(s200_75, 1),
        "s500_75": round(s500_75, 1),
        "s2k_75": round(s2k_75, 1),
    }


def extract_lloyd_mirror_points(
    all_phys: list[dict],
    whale: dict,
    depth_m: float,
    c_mps: float,
) -> dict[str, np.ndarray]:
    """
    Flat-bottom single-lander Lloyd's mirror (r, z) extraction strictly restricted to
    el_d >= +3.0 deg (excluding downslope Blake Escarpment tracks) and geometric
    surface-elevation closure |el_s_meas - el_s_pred| <= 1.0 deg.
    """
    if float(np.median(whale["els"])) < 3.0 or not all_phys:
        return {"t": np.empty(0), "z": np.empty(0), "r": np.empty(0), "el_err": np.empty(0)}

    all_t = np.array([c["t_s"] for c in all_phys], dtype=np.float64)
    all_az = np.array([c["az_deg"] for c in all_phys], dtype=np.float64)
    all_el = np.array([c["el_deg"] for c in all_phys], dtype=np.float64)

    ts_o, zs_o, rs_o, errs_o = [], [], [], []
    for t0, az0, el0 in zip(whale["ts"], whale["azs"], whale["els"]):
        if el0 < 3.0:
            continue
        lo = int(np.searchsorted(all_t, t0 + 0.04))
        hi = int(np.searchsorted(all_t, t0 + 0.95))
        best = None
        for j in range(lo, hi):
            if az_diff_deg(float(all_az[j]), float(az0)) <= 10.0 and all_el[j] >= el0 + 2.5:
                dt = float(all_t[j] - t0)
                ed_r = math.radians(float(el0))
                L = c_mps * dt
                zw = (2.0 * depth_m * L / math.sin(ed_r) + L ** 2) / (4.0 * depth_m + 2.0 * L / math.sin(ed_r))
                if 5.0 <= zw <= depth_m - 10.0:
                    rw = (depth_m - zw) / math.tan(ed_r)
                    ep = math.degrees(math.atan2(depth_m + zw, max(rw, 1.0)))
                    err = abs(float(all_el[j]) - ep)
                    if err <= 1.0 and (best is None or err < best[3]):
                        best = (float(t0), float(zw), float(rw), float(err))
        if best is not None:
            ts_o.append(best[0])
            zs_o.append(best[1])
            rs_o.append(best[2])
            errs_o.append(best[3])
    return {
        "t": np.asarray(ts_o, dtype=np.float64),
        "z": np.asarray(zs_o, dtype=np.float64),
        "r": np.asarray(rs_o, dtype=np.float64),
        "el_err": np.asarray(errs_o, dtype=np.float64),
    }


# ---------------------------------------------------------------------------
# Stage 4 Causal Cue Detection, Robust Kinematics & Cohort Inference
# ---------------------------------------------------------------------------
def theil_sen_slope(t: np.ndarray, y: np.ndarray) -> float:
    """Exact pairwise median slope (29.3% breakdown point)."""
    if len(t) < 2:
        return 0.0
    dt = t[:, None] - t[None, :]
    dy = y[:, None] - y[None, :]
    mask = dt > 1e-4
    if not np.any(mask):
        return 0.0
    return float(np.median(dy[mask] / dt[mask]))


def robust_tangent_vel(ts: np.ndarray, us: np.ndarray, t_ref: float, u_ref: np.ndarray) -> tuple[np.ndarray, float, float]:
    z_axis = np.array([0.0, 0.0, 1.0])
    e_az = np.cross(z_axis, u_ref)
    n_az = float(np.linalg.norm(e_az))
    e_az = e_az / n_az if n_az >= 1e-6 else np.array([1.0, 0.0, 0.0])
    e_el = np.cross(u_ref, e_az)
    e_el /= np.linalg.norm(e_el)

    dots = np.clip(us @ u_ref, -1.0, 1.0)
    angs = np.degrees(np.arccos(dots))
    tang = us - dots[:, None] * u_ref[None, :]
    tnorm = np.linalg.norm(tang, axis=1, keepdims=True)
    vec = tang * np.where(tnorm > 1e-9, angs[:, None] / np.maximum(tnorm, 1e-9), 0.0)
    dt_min = (ts - t_ref) / 60.0
    vaz = theil_sen_slope(dt_min, vec @ e_az)
    vel = theil_sen_slope(dt_min, vec @ e_el)
    return vaz * e_az + vel * e_el, vaz, vel


def extract_forage_cues(ts: np.ndarray, dur_s: float) -> list[tuple[float, str]]:
    """Extract strictly causal A_ACCEL and A_PAUSE foraging transitions (30 s refractory per subtype)."""
    cues: list[tuple[float, str]] = []
    if len(ts) < 8:
        return cues
    icis = np.diff(ts)

    # A_ACCEL: 6 regular prior ICIs -> 3 consecutive accelerated ICIs (<= 0.72x median)
    last_a = -1e9
    for i in range(6, len(ts) - 3):
        prev = icis[i - 6 : i]
        if float(np.max(prev)) > 2.5:
            continue
        med_p = float(np.median(prev))
        iqr_p = float(np.percentile(prev, 75) - np.percentile(prev, 25))
        if not (0.40 <= med_p <= 1.50 and iqr_p <= 0.35 * med_p):
            continue
        cur = icis[i : i + 3]
        if float(np.mean(cur)) <= 0.72 * med_p and float(np.max(cur)) <= 0.85 * med_p:
            t0 = float(ts[i + 3])
            if t0 - last_a >= W_HORIZON_S:
                cues.append((t0, "A_ACCEL"))
                last_a = t0

    # A_PAUSE: >= 6 clicks in preceding 10 s followed by >= 8.0 s silence (causal t0 = t_last + 8.0)
    last_p = -1e9
    for i in range(5, len(ts)):
        next_gap = float(ts[i + 1] - ts[i]) if i + 1 < len(ts) else float(dur_s - ts[i])
        if next_gap >= 8.0:
            n_prev = int(np.sum((ts >= ts[i] - 10.0) & (ts <= ts[i])))
            if n_prev >= 6:
                t0 = float(ts[i] + 8.0)
                if t0 - last_p >= W_HORIZON_S:
                    cues.append((t0, "A_PAUSE"))
                    last_p = t0

    cues.sort(key=lambda x: x[0])
    return cues


def score_file_events(
    whales: list[dict],
    dur_s: float,
    date_utc: str,
    site: str,
    deployment: str,
    c_mps: float,
    depth_m: float,
    shift_s: float = 0.0,
    pre_cue_offset: float = 0.0,
    guard_s: float = 0.0,
    count_exclusions: bool = False,
) -> tuple[list[dict], Counter]:
    """Evaluate all eligible non-overlapping (A -> B) events in a single file."""
    excl: Counter = Counter()
    all_cues = []
    for ai, wa in enumerate(whales):
        for t0_orig, ctype in wa["cues"]:
            t_eval = ((t0_orig + shift_s) % dur_s) + pre_cue_offset
            all_cues.append((t_eval, ai, ctype))
    all_cues.sort(key=lambda x: x[0])

    rows: list[dict] = []
    last_b: dict[int, float] = {}
    is_shifted = (shift_s != 0.0) or (pre_cue_offset != 0.0)

    for t_eval, ai, ctype in all_cues:
        if t_eval < W_HORIZON_S + 2.0 or t_eval > dur_s - W_HORIZON_S - guard_s - 2.0:
            if count_exclusions:
                excl["edge"] += max(len(whales) - 1, 0)
            continue

        wa = whales[ai]
        ia = np.flatnonzero((wa["ts"] >= t_eval - 20.0) & (wa["ts"] <= t_eval))
        if len(ia) >= 2:
            ua = np.mean(wa["us"][ia[-5:]], axis=0)
        elif is_shifted:
            ua = wa["u_med"]
        else:
            if count_exclusions:
                excl["sparse_A"] += max(len(whales) - 1, 0)
            continue
        ua = ua / (np.linalg.norm(ua) + 1e-12)

        for bi, wb in enumerate(whales):
            if bi == ai:
                continue
            if t_eval - last_b.get(bi, -1e9) < W_HORIZON_S:
                if count_exclusions:
                    excl["refractory_B"] += 1
                continue

            m_pre = (wb["ts"] >= t_eval - W_HORIZON_S) & (wb["ts"] <= t_eval)
            m_post = (wb["ts"] > t_eval + guard_s) & (wb["ts"] <= t_eval + guard_s + W_HORIZON_S)
            if int(np.sum(m_pre)) < MIN_CLICKS_HALF:
                if count_exclusions:
                    excl["sparse_pre"] += 1
                continue
            if int(np.sum(m_post)) < MIN_CLICKS_HALF:
                if count_exclusions:
                    excl["sparse_post"] += 1
                continue
            t_pre, u_pre = wb["ts"][m_pre], wb["us"][m_pre]
            t_post, u_post = wb["ts"][m_post], wb["us"][m_post]
            if (t_pre[-1] - t_pre[0]) < MIN_SPAN_FRAC * W_HORIZON_S:
                if count_exclusions:
                    excl["span_pre"] += 1
                continue
            if (t_post[-1] - t_post[0]) < MIN_SPAN_FRAC * W_HORIZON_S:
                if count_exclusions:
                    excl["span_post"] += 1
                continue

            u_ref = np.mean(u_pre[-5:], axis=0)
            u_ref /= np.linalg.norm(u_ref) + 1e-12
            sep = ang_dist_deg(ua, u_ref)
            if sep < MIN_SEP_DEG:
                if count_exclusions:
                    excl["sep<15deg"] += 1
                continue

            v_pre, _, vel_pre = robust_tangent_vel(t_pre, u_pre, t_eval, u_ref)
            v_post, _, vel_post = robust_tangent_vel(t_post, u_post, t_eval + guard_s, u_ref)
            tang_ab = ua - float(np.dot(ua, u_ref)) * u_ref
            e_ab = tang_ab / (np.linalg.norm(tang_ab) + 1e-12)

            y_pre = float(np.dot(v_pre, e_ab))
            y_post = float(np.dot(v_post, e_ab))
            resid = y_post - RHO_PAST * y_pre
            a_twd = y_post - y_pre
            turn_mag = float(np.linalg.norm(v_post - v_pre))
            ici_pre = float(np.median(np.diff(t_pre)))
            ici_post = float(np.median(np.diff(t_post)))

            # Optional secondary Lloyd's mirror depth-rate & t_emit propagation lag check (observed cues only)
            dz_rate_delta = None
            t_prop_s = None
            first_post_after_tprop = None
            lm_b = wb.get("lm") if not is_shifted else None
            if lm_b is not None and len(lm_b["t"]) >= 12:
                mb0 = (lm_b["t"] >= t_eval - W_HORIZON_S) & (lm_b["t"] <= t_eval)
                mb1 = (lm_b["t"] > t_eval + guard_s) & (lm_b["t"] <= t_eval + guard_s + W_HORIZON_S)
                if int(np.sum(mb0)) >= 6 and int(np.sum(mb1)) >= 6:
                    dz0 = theil_sen_slope((lm_b["t"][mb0] - t_eval) / 60.0, lm_b["z"][mb0])
                    dz1 = theil_sen_slope((lm_b["t"][mb1] - t_eval) / 60.0, lm_b["z"][mb1])
                    dz_rate_delta = float(dz1 - dz0)
                    # Compute acoustic propagation delay (|AB| + |BL| - |AL|)/c using strictly past-only LM range
                    lm_a = wa.get("lm")
                    if lm_a is not None and len(lm_a["t"]) >= 6:
                        ma = (lm_a["t"] >= t_eval - W_HORIZON_S) & (lm_a["t"] <= t_eval)
                        if np.any(ma):
                            ra = float(np.median(lm_a["r"][ma]))
                            za = float(np.median(lm_a["z"][ma]))
                            rb = float(np.median(lm_b["r"][mb0]))
                            zb = float(np.median(lm_b["z"][mb0]))
                            d_al = math.hypot(ra, depth_m - za)
                            d_bl = math.hypot(rb, depth_m - zb)
                            # 3D position vectors from lander in (x, y, z_up) using causal pre-cue azimuths
                            az_a = math.atan2(float(ua[1]), float(ua[0]))
                            az_b = math.atan2(float(u_ref[1]), float(u_ref[0]))
                            pa = np.array([ra * math.cos(az_a), ra * math.sin(az_a), depth_m - za])
                            pb = np.array([rb * math.cos(az_b), rb * math.sin(az_b), depth_m - zb])
                            d_ab = float(np.linalg.norm(pa - pb))
                            t_prop_s = float((d_ab + d_bl - d_al) / c_mps)
                            first_post_after_tprop = bool((float(t_post[0]) - t_eval) >= t_prop_s)

            last_b[bi] = t_eval
            rows.append({
                "date": date_utc,
                "site": site,
                "deployment": deployment,
                "t0": round(t_eval, 2),
                "ctype": ctype,
                "sep_deg": round(sep, 1),
                "y_pre": y_pre,
                "y_post": y_post,
                "resid": resid,
                "a_twd": a_twd,
                "turn_mag": turn_mag,
                "del_rate": float(vel_post - vel_pre),
                "d_ici": float(ici_post - ici_pre),
                "n_pre": int(len(t_pre)),
                "n_post": int(len(t_post)),
                "dz_rate_delta": dz_rate_delta,
                "t_prop_s": t_prop_s,
                "first_post_after_tprop": first_post_after_tprop,
            })
    return rows, excl


def date_sign_flip_p(deltas: np.ndarray, seed: int = FLIP_SEED, n_draws: int = K_DATE_FLIPS) -> float:
    n = len(deltas)
    if n == 0:
        return 1.0
    obs = abs(float(np.mean(deltas)))
    rng = np.random.default_rng(seed)
    signs = rng.choice((-1.0, 1.0), size=(n_draws, n))
    null_means = np.abs(signs @ deltas) / n
    return float((1 + int(np.sum(null_means >= obs - 1e-12))) / (n_draws + 1))


def run_cohort_inference(
    file_records: list[dict],
    k_shifts: int = K_SHIFTS,
    placebo_summary: dict | None = None,
    calib_ok: bool = True,
) -> dict:
    """
    Run the complete frozen primary score, circular-shift null, whole-date sign flips,
    pre-cue symmetry, zero-shrinkage co-check, LODO forecast skill, stability/leverage,
    +3 s propagation guard band, subgroups, and pre-registered verdict rules.
    """
    real_events: list[dict] = []
    pre_events: list[dict] = []
    guard_events: list[dict] = []
    excl_total: Counter = Counter()

    for fr in file_records:
        ev, ex = score_file_events(
            fr["whales"], fr["dur_s"], fr["date"], fr["site"], fr["deployment"],
            fr["c_mps"], fr["depth_m"], shift_s=0.0, pre_cue_offset=0.0, guard_s=0.0,
            count_exclusions=True,
        )
        real_events.extend(ev)
        excl_total.update(ex)
        ev_pre, _ = score_file_events(
            fr["whales"], fr["dur_s"], fr["date"], fr["site"], fr["deployment"],
            fr["c_mps"], fr["depth_m"], shift_s=0.0, pre_cue_offset=-W_HORIZON_S, guard_s=0.0,
        )
        pre_events.extend(ev_pre)
        ev_g, _ = score_file_events(
            fr["whales"], fr["dur_s"], fr["date"], fr["site"], fr["deployment"],
            fr["c_mps"], fr["depth_m"], shift_s=0.0, pre_cue_offset=0.0, guard_s=3.0,
        )
        guard_events.extend(ev_g)

    by_date_real: dict[str, list[dict]] = defaultdict(list)
    by_date_pre: dict[str, list[dict]] = defaultdict(list)
    by_date_guard: dict[str, list[dict]] = defaultdict(list)
    for e in real_events:
        by_date_real[e["date"]].append(e)
    for e in pre_events:
        by_date_pre[e["date"]].append(e)
    for e in guard_events:
        by_date_guard[e["date"]].append(e)

    dates = sorted(by_date_real.keys())
    n_dates = len(dates)
    n_events = len(real_events)
    date_site = {d: by_date_real[d][0]["site"] for d in dates}
    n_ble = sum(1 for d in dates if date_site[d] == "BLE")
    n_sav = sum(1 for d in dates if date_site[d] == "SAV")

    if n_dates == 0:
        return {
            "n_scored_dates": 0, "n_ble_dates": 0, "n_sav_dates": 0, "n_events": 0,
            "exclusions": dict(excl_total), "verdict": "INCONCLUSIVE (coverage gap: 0 scored dates)",
        }

    # Within-bout circular shift null (K_SHIFTS draws, deterministic RNG seed 42)
    rng = np.random.default_rng(SHIFT_SEED)
    shift_date_resid: dict[str, list[float]] = {d: [] for d in dates}
    shift_date_atwd: dict[str, list[float]] = {d: [] for d in dates}
    shift_date_turn: dict[str, list[float]] = {d: [] for d in dates}
    t_shift_resid = np.empty(k_shifts, dtype=np.float64)
    t_shift_atwd = np.empty(k_shifts, dtype=np.float64)
    t_shift_turn = np.empty(k_shifts, dtype=np.float64)

    for k in range(k_shifts):
        by_d_k: dict[str, list[dict]] = defaultdict(list)
        for fr in file_records:
            if not fr["whales"]:
                continue
            hi_s = max(SHIFT_MIN_S + 1.0, fr["dur_s"] - SHIFT_MIN_S)
            sh = float(rng.uniform(SHIFT_MIN_S, hi_s))
            ev_k, _ = score_file_events(
                fr["whales"], fr["dur_s"], fr["date"], fr["site"], fr["deployment"],
                fr["c_mps"], fr["depth_m"], shift_s=sh,
            )
            by_d_k[fr["date"]].extend(ev_k)
        vals_r, vals_a, vals_t = [], [], []
        for d in dates:
            if by_d_k[d]:
                mr = float(np.mean([e["resid"] for e in by_d_k[d]]))
                ma = float(np.mean([e["a_twd"] for e in by_d_k[d]]))
                mt = float(np.mean([e["turn_mag"] for e in by_d_k[d]]))
                shift_date_resid[d].append(mr)
                shift_date_atwd[d].append(ma)
                shift_date_turn[d].append(mt)
                vals_r.append(mr)
                vals_a.append(ma)
                vals_t.append(mt)
        t_shift_resid[k] = float(np.mean(vals_r)) if vals_r else 0.0
        t_shift_atwd[k] = float(np.mean(vals_a)) if vals_a else 0.0
        t_shift_turn[k] = float(np.mean(vals_t)) if vals_t else 0.0

    # Date-equal observed means & shift-adjusted deltas
    r_obs_d = np.array([float(np.mean([e["resid"] for e in by_date_real[d]])) for d in dates])
    r_sh_bar_d = np.array([float(np.mean(shift_date_resid[d])) if shift_date_resid[d] else 0.0 for d in dates])
    delta_d = r_obs_d - r_sh_bar_d

    a_obs_d = np.array([float(np.mean([e["a_twd"] for e in by_date_real[d]])) for d in dates])
    a_sh_bar_d = np.array([float(np.mean(shift_date_atwd[d])) if shift_date_atwd[d] else 0.0 for d in dates])
    delta_a_d = a_obs_d - a_sh_bar_d

    tm_obs_d = np.array([float(np.mean([e["turn_mag"] for e in by_date_real[d]])) for d in dates])
    tm_sh_bar_d = np.array([float(np.mean(shift_date_turn[d])) if shift_date_turn[d] else 0.0 for d in dates])
    delta_tm_d = tm_obs_d - tm_sh_bar_d

    t_obs_r = float(np.mean(r_obs_d))
    t_sh_mean_r = float(np.mean(t_shift_resid))
    delta_hat = float(np.mean(delta_d))
    p_shift = float((1 + int(np.sum(np.abs(t_shift_resid - t_sh_mean_r) >= abs(t_obs_r - t_sh_mean_r) - 1e-12))) / (k_shifts + 1))
    p_date = date_sign_flip_p(delta_d)

    t_obs_a = float(np.mean(a_obs_d))
    t_sh_mean_a = float(np.mean(t_shift_atwd))
    delta_atwd = float(np.mean(delta_a_d))
    p_shift_acc = float((1 + int(np.sum(np.abs(t_shift_atwd - t_sh_mean_a) >= abs(t_obs_a - t_sh_mean_a) - 1e-12))) / (k_shifts + 1))

    # Pre-cue symmetry [-W, 0] vs [0, +W]
    pre_paired_obs, pre_paired_pre = [], []
    for i, d in enumerate(dates):
        if by_date_pre[d]:
            pre_val = float(np.mean([e["resid"] for e in by_date_pre[d]])) - r_sh_bar_d[i]
            pre_paired_obs.append(delta_d[i])
            pre_paired_pre.append(pre_val)
    pre_obs_arr = np.asarray(pre_paired_obs, dtype=np.float64)
    pre_pre_arr = np.asarray(pre_paired_pre, dtype=np.float64)
    delta_pre = float(np.mean(pre_pre_arr)) if len(pre_pre_arr) else 0.0
    delta_pre_diff = float(np.mean(pre_obs_arr - pre_pre_arr)) if len(pre_pre_arr) else 0.0
    p_pre_diff = date_sign_flip_p(pre_obs_arr - pre_pre_arr, seed=FLIP_SEED + 1) if len(pre_pre_arr) else 1.0

    # Leave-One-Date-Out (LODO) forecast skill (M0 vs M1) & stability / leverage
    lodo_mse_m0, lodo_mse_m1, lodo_mae_m0, lodo_mae_m1, lodo_deltas = [], [], [], [], []
    for i, d in enumerate(dates):
        other = np.delete(delta_d, i)
        alpha_m = float(np.mean(other)) if len(other) else 0.0
        lodo_deltas.append(alpha_m)
        y_p = np.array([e["y_post"] for e in by_date_real[d]])
        y_0 = RHO_PAST * np.array([e["y_pre"] for e in by_date_real[d]])
        y_1 = y_0 + alpha_m
        lodo_mse_m0.append(float(np.mean((y_p - y_0) ** 2)))
        lodo_mse_m1.append(float(np.mean((y_p - y_1) ** 2)))
        lodo_mae_m0.append(float(np.mean(np.abs(y_p - y_0))))
        lodo_mae_m1.append(float(np.mean(np.abs(y_p - y_1))))

    mse_gain = float(np.mean(lodo_mse_m0) - np.mean(lodo_mse_m1))
    mae_gain = float(np.mean(lodo_mae_m0) - np.mean(lodo_mae_m1))
    sgn = 1.0 if delta_hat >= 0 else -1.0
    net_sum = abs(float(np.sum(delta_d)))
    max_leverage = float(np.max(delta_d * sgn) / net_sum) if net_sum > 1e-12 else 1.0
    lodo_same_sign = all((v * sgn) > 0 for v in lodo_deltas) if n_dates > 1 else False

    # Guard-band (+3 s) sensitivity & adjacent-date (2019-05-01) sensitivity
    guard_deltas = [
        float(np.mean([e["resid"] for e in by_date_guard[d]])) - r_sh_bar_d[i]
        for i, d in enumerate(dates) if by_date_guard[d]
    ]
    delta_guard = float(np.mean(guard_deltas)) if guard_deltas else 0.0
    no_adj_deltas = [delta_d[i] for i, d in enumerate(dates) if d != "2019-05-01"]
    delta_no_adj = float(np.mean(no_adj_deltas)) if no_adj_deltas else delta_hat

    # Subgroup diagnostics (date-equal shift-adjusted)
    def subgroup_delta(pred) -> dict:
        ds = []
        n_ev = 0
        for i, d in enumerate(dates):
            sub = [e["resid"] for e in by_date_real[d] if pred(e)]
            if sub:
                ds.append(float(np.mean(sub)) - r_sh_bar_d[i])
                n_ev += len(sub)
        return {"n_dates": len(ds), "n_events": n_ev, "delta": round(float(np.mean(ds)), 4) if ds else None}

    subgroups = {
        "BLE": subgroup_delta(lambda e: e["site"] == "BLE"),
        "SAV": subgroup_delta(lambda e: e["site"] == "SAV"),
        "ADEON3": subgroup_delta(lambda e: e["deployment"] == "ADEON3"),
        "ADEON4": subgroup_delta(lambda e: e["deployment"] == "ADEON4"),
        "A_ACCEL": subgroup_delta(lambda e: e["ctype"] == "A_ACCEL"),
        "A_PAUSE": subgroup_delta(lambda e: e["ctype"] == "A_PAUSE"),
    }

    # Secondary Lloyd's mirror dz/dt & t_emit propagation lag + click-rate d_ici
    lm_dz = [e["dz_rate_delta"] for e in real_events if e["dz_rate_delta"] is not None]
    lm_prop = [e["t_prop_s"] for e in real_events if e["t_prop_s"] is not None]
    lm_after_prop = [e["first_post_after_tprop"] for e in real_events if e["first_post_after_tprop"] is not None]
    d_ici_all = [e["d_ici"] for e in real_events]

    # Placebo gate check: formal verdict requires dual shift placebos to have run and passed
    if placebo_summary is None:
        placebo_ok = False
    else:
        placebo_ok = (
            placebo_summary.get("s1_collapse_pct", 0.0) >= 99.0
            and placebo_summary.get("s1_sw_tracks", 1) == 0
            and placebo_summary.get("s1_events", 1) == 0
            and placebo_summary.get("multi_collapse_pct", 0.0) >= 99.0
            and placebo_summary.get("multi_sw_tracks", 1) == 0
            and placebo_summary.get("multi_events", 1) == 0
        )

    # Pre-registered verdict logic (100% verbatim from experiments/adeon-listener-plan.md)
    cov_ok = (n_dates >= 12 and n_ble >= 4 and n_sav >= 4 and n_events >= 100 and calib_ok and placebo_ok)
    if placebo_summary is None:
        verdict = "INCONCLUSIVE (placebo not run)"
    elif not cov_ok:
        verdict = "INCONCLUSIVE (coverage gap)"
    else:
        primary_sig = (abs(delta_hat) >= 0.35 and p_shift <= 0.05 and p_date <= 0.05)
        sym_ok = (abs(delta_hat) > abs(delta_pre) and p_pre_diff <= 0.05 and (delta_pre_diff * sgn) > 0)
        acc_ok = ((delta_atwd * sgn) > 0 and p_shift_acc <= 0.05)
        lodo_ok = (mse_gain > 0.0 and lodo_same_sign and max_leverage <= 0.35)
        ble_d = subgroups["BLE"]["delta"]
        sav_d = subgroups["SAV"]["delta"]
        acc_sub_d = subgroups["A_ACCEL"]["delta"]
        sub_ok = (
            ble_d is not None and sav_d is not None and acc_sub_d is not None
            and (ble_d * sgn) > 0 and (sav_d * sgn) > 0 and (acc_sub_d * sgn) > 0
        )
        if not primary_sig or not (abs(delta_hat) > abs(delta_pre)):
            verdict = "FAIL"
        elif sym_ok and acc_ok and lodo_ok and sub_ok:
            verdict = "PASS"
        else:
            verdict = "INCONCLUSIVE (primary sig failed stability/control cross-check)"

    r_sh_eq_mean = float(np.mean(r_sh_bar_d))
    min_valid_shifts = min(len(shift_date_resid[d]) for d in dates)

    per_date_rows = [
        {
            "date": d,
            "site": date_site[d],
            "deployment": by_date_real[d][0]["deployment"],
            "n_events": len(by_date_real[d]),
            "n_valid_shifts": int(len(shift_date_resid[d])),
            "r_obs": round(float(r_obs_d[i]), 4),
            "r_shift_bar": round(float(r_sh_bar_d[i]), 4),
            "delta": round(float(delta_d[i]), 4),
            "delta_atwd": round(float(delta_a_d[i]), 4),
        }
        for i, d in enumerate(dates)
    ]

    return {
        "n_scored_dates": n_dates,
        "n_ble_dates": n_ble,
        "n_sav_dates": n_sav,
        "n_events": n_events,
        "coverage_gate_passed": cov_ok,
        "delta_hat_deg_per_min": round(delta_hat, 4),
        "r_obs_mean": round(t_obs_r, 4),
        "r_shift_mean_perm": round(t_sh_mean_r, 4),
        "r_shift_mean_eq_dates": round(r_sh_eq_mean, 4),
        "min_valid_shifts_per_date": int(min_valid_shifts),
        "p_shift_2sided": round(p_shift, 4),
        "p_date_flip_2sided": round(p_date, 4),
        "pre_cue_n_events": len(pre_events),
        "pre_cue_n_dates": int(len(pre_pre_arr)),
        "pre_cue_delta": round(delta_pre, 4),
        "pre_cue_diff": round(delta_pre_diff, 4),
        "p_pre_diff_2sided": round(p_pre_diff, 4),
        "zero_shrink_atwd_delta": round(delta_atwd, 4),
        "p_shift_atwd_2sided": round(p_shift_acc, 4),
        "lodo_mse_m0": round(float(np.mean(lodo_mse_m0)), 4),
        "lodo_mse_m1": round(float(np.mean(lodo_mse_m1)), 4),
        "lodo_mse_gain": round(mse_gain, 4),
        "lodo_mae_gain": round(mae_gain, 4),
        "lodo_delta_min_max": [round(min(lodo_deltas), 4), round(max(lodo_deltas), 4)],
        "lodo_same_sign": lodo_same_sign,
        "max_single_date_leverage": round(max_leverage, 3),
        "guard_3s_delta": round(delta_guard, 4),
        "drop_2019_05_01_delta": round(delta_no_adj, 4),
        "subgroups": subgroups,
        "secondary": {
            "turn_mag_shift_adj_delta": round(float(np.mean(delta_tm_d)), 4),
            "lloyd_mirror_n_depth": len(lm_dz),
            "lloyd_mirror_n_prop": len(lm_prop),
            "lloyd_mirror_n_first_post_after_tprop": int(sum(1 for v in lm_after_prop if v)),
            "lloyd_mirror_n_tprop_gt_3s": int(sum(1 for v in lm_prop if v > 3.0)),
            "lloyd_mirror_dz_rate_delta_m_per_min": round(float(np.mean(lm_dz)), 2) if lm_dz else None,
            "lloyd_mirror_t_prop_med_s": round(float(np.median(lm_prop)), 3) if lm_prop else None,
            "lloyd_mirror_t_prop_min_s": round(float(np.min(lm_prop)), 3) if lm_prop else None,
            "d_ici_mean_s": round(float(np.mean(d_ici_all)), 4),
        },
        "exclusions": dict(excl_total),
        "per_date": per_date_rows,
        "verdict": verdict,
    }


# ---------------------------------------------------------------------------
# End-to-End File Cohort Runner (shared by --dev and --holdout)
# ---------------------------------------------------------------------------
def process_file_set(
    specs: tuple[FileSpec, ...],
    audio_dir: Path,
    sha_map: dict[str, str] | None = None,
    run_placebo: bool = False,
) -> dict:
    t_start = time.time()

    # Pass 1: load each FLAC, compute quiet floor, bandpass/env, and coherent 4-ch clicks
    raw_by_file: list[dict] = []
    clicks_by_dep: dict[str, list[dict]] = defaultdict(list)
    c_by_dep: dict[str, float] = {}

    placebo_counts = {
        "real_3d": 0,
        "s1_3d": 0, "s1_sw_tracks": 0, "s1_events": 0,
        "multi_3d": 0, "multi_sw_tracks": 0, "multi_events": 0,
    }

    for sp in specs:
        fpath = audio_dir / sp.filename
        exp_sha = resolve_expected_sha(sp, sha_map)
        x_raw = load_flac_4ch(fpath, expected_sha=exp_sha)
        dur_s = len(x_raw) / FS
        p_floor = quiet_floor_psd(x_raw[:, 0])
        x_bp, env = preprocess_bandpass_env(x_raw)
        coh, n_trig = detect_coherent_clicks(x_bp, env)
        clicks_by_dep[sp.amar].extend(coh)
        c_by_dep[sp.amar] = sp.c_mps

        pl_s1_coh, pl_multi_coh = [], []
        if run_placebo:
            pl_s1_coh, _ = detect_coherent_clicks(x_bp, env, shifts_s=(0.0, 0.0, 0.0, 1.037))
            pl_multi_coh, _ = detect_coherent_clicks(x_bp, env, shifts_s=(0.0, 1.037, 2.173, 3.419))

        raw_by_file.append({
            "spec": sp,
            "dur_s": dur_s,
            "x_ch0": x_raw[:, 0].copy(),
            "p_floor": p_floor,
            "coh": coh,
            "n_trig": n_trig,
            "pl_s1_coh": pl_s1_coh,
            "pl_multi_coh": pl_multi_coh,
        })
        print(f"  [detect] {sp.site} {sp.date_utc} {sp.filename}: trig={n_trig:6d} coh={len(coh):5d}", flush=True)

    # Pass 2: Per-deployment 6-DOF orthogonal-triad calibration
    calibrations = {}
    calib_all_ok = True
    for amar, cl_list in sorted(clicks_by_dep.items()):
        cal = calibrate_deployment_geometry(cl_list, c_by_dep[amar], strict=False)
        calibrations[amar] = cal
        if not cal["passed"]:
            calib_all_ok = False
        print(
            f"  [calib]  {amar}: n={cal['n_calib_clicks']} corner={cal['best_corner_idx']} "
            f"L_eff={cal['L_eff_m']*100:.2f}cm CV={cal['rob_cv_pct']:.2f}% leg_CV={cal['arm_leg_cv_pct']:.2f}% "
            f"angles={cal['angles_deg']} tau13_p05/50/95={cal['tau_13_p05_p50_p95_ms']}ms pass={cal['passed']}",
            flush=True,
        )

    # Pass 3: 3D DOA inversion, tracking, multipath collapse, species filter, Lloyd's mirror, cues
    file_records = []
    file_diagnostics = []
    species_counts: Counter = Counter()
    for item in raw_by_file:
        sp: FileSpec = item["spec"]
        L_m = calibrations[sp.amar]["L_eff_m"]
        phys = invert_3d_phys_clicks(item["coh"], sp.c_mps, L_m)
        placebo_counts["real_3d"] += len(phys)

        major = track_whales_3d(phys)
        clusters = cluster_whales_no_chaining(phys, major)
        sw_whales = []
        file_sp: Counter = Counter()
        for w in clusters:
            sp_res = classify_track_species(item["x_ch0"], item["p_floor"], w["ts"])
            species_counts[sp_res["cls"]] += 1
            file_sp[sp_res["cls"]] += 1
            if sp_res["cls"] == "SW":
                w["species"] = sp_res
                w["u_med"] = np.median(w["us"], axis=0)
                w["u_med"] /= np.linalg.norm(w["u_med"]) + 1e-12
                w["cues"] = extract_forage_cues(w["ts"], item["dur_s"])
                w["lm"] = extract_lloyd_mirror_points(phys, w, sp.depth_m, sp.c_mps)
                sw_whales.append(w)

        file_records.append({
            "date": sp.date_utc,
            "site": sp.site,
            "deployment": sp.deployment,
            "filename": sp.filename,
            "dur_s": item["dur_s"],
            "c_mps": sp.c_mps,
            "depth_m": sp.depth_m,
            "n_phys": len(phys),
            "whales": sw_whales,
        })
        file_diagnostics.append({
            "date": sp.date_utc,
            "site": sp.site,
            "deployment": sp.deployment,
            "filename": sp.filename,
            "n_trig": int(item["n_trig"]),
            "n_coherent": int(len(item["coh"])),
            "n_phys_3d": int(len(phys)),
            "n_clusters": int(len(clusters)),
            "species": dict(file_sp),
        })

        # Run exact same 3D-phys -> track -> species -> event pipeline on shift placebos
        if run_placebo:
            for tag, p_coh in (("s1", item["pl_s1_coh"]), ("multi", item["pl_multi_coh"])):
                p_phys = invert_3d_phys_clicks(p_coh, sp.c_mps, L_m)
                placebo_counts[f"{tag}_3d"] += len(p_phys)
                p_maj = track_whales_3d(p_phys)
                p_cl = cluster_whales_no_chaining(p_phys, p_maj)
                p_sw = []
                for w in p_cl:
                    if classify_track_species(item["x_ch0"], item["p_floor"], w["ts"])["cls"] == "SW":
                        w["u_med"] = np.median(w["us"], axis=0)
                        w["u_med"] /= np.linalg.norm(w["u_med"]) + 1e-12
                        w["cues"] = extract_forage_cues(w["ts"], item["dur_s"])
                        p_sw.append(w)
                placebo_counts[f"{tag}_sw_tracks"] += len(p_sw)
                if len(p_sw) >= 2:
                    p_ev, _ = score_file_events(p_sw, item["dur_s"], sp.date_utc, sp.site, sp.deployment, sp.c_mps, sp.depth_m)
                    placebo_counts[f"{tag}_events"] += len(p_ev)

    placebo_summary = None
    if run_placebo:
        r3d = max(placebo_counts["real_3d"], 1)
        placebo_summary = {
            "real_3d_clicks": placebo_counts["real_3d"],
            "s1_3d_clicks": placebo_counts["s1_3d"],
            "s1_collapse_pct": round((1.0 - placebo_counts["s1_3d"] / r3d) * 100.0, 3),
            "s1_sw_tracks": placebo_counts["s1_sw_tracks"],
            "s1_events": placebo_counts["s1_events"],
            "multi_3d_clicks": placebo_counts["multi_3d"],
            "multi_collapse_pct": round((1.0 - placebo_counts["multi_3d"] / r3d) * 100.0, 3),
            "multi_sw_tracks": placebo_counts["multi_sw_tracks"],
            "multi_events": placebo_counts["multi_events"],
        }

    inference = run_cohort_inference(file_records, k_shifts=K_SHIFTS, placebo_summary=placebo_summary, calib_ok=calib_all_ok)
    return {
        "elapsed_s": round(time.time() - t_start, 2),
        "calibrations": calibrations,
        "species_counts": dict(species_counts),
        "file_diagnostics": file_diagnostics,
        "placebos": placebo_summary,
        "inference": inference,
    }


# ---------------------------------------------------------------------------
# --selftest: End-to-End Synthetic 4-Ch Orthogonal-Triad Audio Verification
# ---------------------------------------------------------------------------
def _inject_plane_wave(
    buf: np.ndarray,
    t_s: float,
    u: np.ndarray,
    wave: np.ndarray,
    P: np.ndarray,
    c_mps: float,
    amp: float,
) -> None:
    """Inject a sub-sample fractional-delay plane wave across all 4 hydrophones."""
    # Arrival at channel i relative to origin: t_i = t_s - (P_i . u) / c
    # (consistent with tau_ij = t_j - t_i = -((P_j - P_i) . u) / c)
    n_w = len(wave)
    W_f = np.fft.rfft(wave)
    freqs = np.fft.rfftfreq(n_w, d=1.0 / FS)
    n_tot = len(buf)
    for ch in range(4):
        t_ch = t_s - float(np.dot(P[ch], u)) / c_mps
        s_float = t_ch * FS
        s_int = int(math.floor(s_float))
        frac = s_float - s_int
        shifted = np.fft.irfft(W_f * np.exp(-2j * math.pi * freqs * (frac / FS)), n=n_w)
        i0 = s_int - n_w // 2
        i1 = i0 + n_w
        if 0 <= i0 and i1 <= n_tot:
            buf[i0:i1, ch] += amp * shifted


def _make_templates() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    n = 512
    t = (np.arange(n) - n // 2) / FS
    # 1. Broadband sperm whale click: multi-cycle damped pulse (random-phase broadband 1-6.5 kHz, FWHM ~1.4 ms) + 2.8 ms IPI
    env_main = np.exp(-0.5 * (t / 0.00075) ** 2)
    env_ipi = np.exp(-0.5 * ((t - 0.0028) / 0.00060) ** 2)
    sw = (
        env_main * (
            0.85 * np.cos(2 * math.pi * 1300 * t + 0.4)
            + 0.95 * np.cos(2 * math.pi * 2350 * t + 1.7)
            + 0.65 * np.cos(2 * math.pi * 3650 * t + 3.1)
            + 0.35 * np.cos(2 * math.pi * 5100 * t + 4.8)
            + 0.22 * np.cos(2 * math.pi * 6300 * t + 0.9)
        )
        + 0.45 * env_ipi * (
            0.80 * np.cos(2 * math.pi * 2200 * (t - 0.0028) + 1.1)
            + 0.40 * np.cos(2 * math.pi * 3900 * (t - 0.0028) + 2.5)
        )
    )
    sw /= np.max(np.abs(sw))

    # 2. North Atlantic minke pulse: strong 350 Hz + broadband 2-6 kHz impulsive harmonic leakage, 500-2000 Hz notch
    mk = (
        1.40 * np.exp(-0.5 * (t / 0.0045) ** 2) * np.cos(2 * math.pi * 350 * t)
        + 0.45 * np.exp(-0.5 * (t / 0.00018) ** 2) * np.cos(2 * math.pi * 4200 * t)
    )
    mk /= np.max(np.abs(mk))

    # 3. HF delphinid click: ultra-short 0.22 ms FWHM, 6.8 kHz dominant (broadband enough to trigger 2-7.5 kHz)
    dl = np.exp(-0.5 * (t / 0.000095) ** 2) * np.cos(2 * math.pi * 6800 * t)
    dl /= np.max(np.abs(dl))
    return sw, mk, dl


def _unit_from_az_el(az_deg: float, el_deg: float) -> np.ndarray:
    a, e = math.radians(az_deg), math.radians(el_deg)
    return np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)], dtype=np.float64)


def run_selftest() -> int:
    print("=== RUNNING ADEON STAGE 4 LISTENER END-TO-END --selftest ===", flush=True)
    rng = np.random.default_rng(1234)
    c_mps = 1494.2
    depth_m = 868.0
    L_true = 0.490
    dur_s = 260.0
    n_samp = int(dur_s * FS)
    P, _, _ = build_orthogonal_geometry(L_true)
    sw_tpl, mk_tpl, dl_tpl = _make_templates()

    # Realistic Wenz-sloped ambient noise (-16 dB/decade)
    white = rng.standard_normal((n_samp, 4))
    F = np.fft.rfft(white, axis=0)
    freqs = np.fft.rfftfreq(n_samp, d=1.0 / FS)
    wenz = 1.0 / np.maximum(freqs / 500.0, 0.25) ** 0.85
    wenz[0] = 0.0
    buf = np.fft.irfft(F * wenz[:, None], n=n_samp, axis=0)
    buf = (buf / (np.std(buf) + 1e-12) * 0.015).astype(np.float64)

    # Plant 2 sperm whales + surface echoes on whale B + 1 minke + 1 HF dolphin
    # Whale A at az=120 deg, el=+12 deg with planted A_ACCEL at t~65s and A_PAUSE at t~165s (causal t0~173s)
    ts_a = []
    t = 5.0
    while t < 250.0:
        if 62.0 <= t < 66.0:
            t += 0.34  # abrupt acceleration (0.65 -> 0.34 s)
        elif 165.0 <= t < 174.2:
            t = 174.2  # 9.2 s pause (within causal max_dt=10 s) -> causal t0 ~ 173.0 s
        else:
            t += 0.65 + float(rng.uniform(-0.02, 0.02))
        if t < 250.0:
            ts_a.append(t)

    # Whale B at az=30 deg -> turns +2.0 deg/min toward A (increasing az toward 120 deg) strictly AFTER t0=65s and t0=173s!
    z_b_true, r_b_true = 300.0, 2200.0
    el_b_true = math.degrees(math.atan2(depth_m - z_b_true, r_b_true))
    el_s_true = math.degrees(math.atan2(depth_m + z_b_true, r_b_true))
    dt_surf_true = (math.hypot(r_b_true, depth_m + z_b_true) - math.hypot(r_b_true, depth_m - z_b_true)) / c_mps

    def az_b_of_t(t_val: float) -> float:
        az = 30.0
        for t_cue in (65.0, 173.0):
            if t_val > t_cue:
                az += 2.2 * min(t_val - t_cue, 35.0) / 60.0
        return az

    ts_b = np.arange(5.3, 252.0, 0.72)
    true_u_a = _unit_from_az_el(120.0, 12.0)
    for ta in ts_a:
        _inject_plane_wave(buf, ta, true_u_a, sw_tpl, P, c_mps, amp=0.55)

    for tb in ts_b:
        ab = az_b_of_t(float(tb))
        ub = _unit_from_az_el(ab, el_b_true)
        us = _unit_from_az_el(ab, el_s_true)
        _inject_plane_wave(buf, float(tb), ub, sw_tpl, P, c_mps, amp=0.60)
        _inject_plane_wave(buf, float(tb) + dt_surf_true, us, -sw_tpl, P, c_mps, amp=0.35)

    # Inject 45 minke pulses at az=240 deg, el=+20 deg (must be 100% vetoed!)
    u_mk = _unit_from_az_el(240.0, 20.0)
    for tm in np.arange(20.0, 92.0, 1.6):
        _inject_plane_wave(buf, float(tm), u_mk, mk_tpl, P, c_mps, amp=0.70)

    # Inject 45 HF delphinid clicks at az=310 deg, el=+8 deg (must be 100% vetoed!)
    u_dl = _unit_from_az_el(310.0, 8.0)
    for td in np.arange(110.0, 146.0, 0.8):
        _inject_plane_wave(buf, float(td), u_dl, dl_tpl, P, c_mps, amp=0.55)

    # Inject 3 brief passing calibration bursts (12 clicks each, < 20 so never tracked) spanning 3D sphere
    # so the unconstrained 6-DOF calibration ellipsoid has full rank 6!
    for az_c, el_c, t_st in ((200.0, 35.0, 10.0), (280.0, 28.0, 150.0), (65.0, 42.0, 220.0)):
        uc = _unit_from_az_el(az_c, el_c)
        for k in range(12):
            _inject_plane_wave(buf, t_st + k * 0.77, uc, sw_tpl, P, c_mps, amp=0.55)

    x_raw = buf.astype(np.float32)
    p_floor = quiet_floor_psd(x_raw[:, 0])
    x_bp, env = preprocess_bandpass_env(x_raw)
    coh, _ = detect_coherent_clicks(x_bp, env)
    cal = calibrate_deployment_geometry(coh, c_mps, strict=True)
    phys = invert_3d_phys_clicks(coh, c_mps, cal["L_eff_m"])
    major = track_whales_3d(phys)
    clusters = cluster_whales_no_chaining(phys, major)

    sw_whales = []
    cls_counts: Counter = Counter()
    for w in clusters:
        sp_r = classify_track_species(x_raw[:, 0], p_floor, w["ts"])
        cls_counts[sp_r["cls"]] += 1
        if sp_r["cls"] == "SW":
            w["u_med"] = np.median(w["us"], axis=0)
            w["u_med"] /= np.linalg.norm(w["u_med"]) + 1e-12
            w["cues"] = extract_forage_cues(w["ts"], dur_s)
            w["lm"] = extract_lloyd_mirror_points(phys, w, depth_m, c_mps)
            sw_whales.append(w)

    # Check DOA accuracy on whale A & Lloyd's mirror depth recovery on whale B
    wa_rec = min(sw_whales, key=lambda w: az_diff_deg(w["az_deg"], 120.0))
    wb_rec = min(sw_whales, key=lambda w: az_diff_deg(w["az_deg"], 30.0))
    doa_err_a = ang_dist_deg(wa_rec["u_med"], true_u_a)
    lm_z_med = float(np.median(wb_rec["lm"]["z"])) if len(wb_rec["lm"]["z"]) >= 10 else -1.0
    lm_err_med = float(np.median(wb_rec["lm"]["el_err"])) if len(wb_rec["lm"]["el_err"]) >= 10 else 99.0

    # Check dual shift placebos
    s1_coh, _ = detect_coherent_clicks(x_bp, env, shifts_s=(0.0, 0.0, 0.0, 1.037))
    s1_phys = invert_3d_phys_clicks(s1_coh, c_mps, cal["L_eff_m"])
    mu_coh, _ = detect_coherent_clicks(x_bp, env, shifts_s=(0.0, 1.037, 2.173, 3.419))
    mu_phys = invert_3d_phys_clicks(mu_coh, c_mps, cal["L_eff_m"])

    # Score planted Stage 4 response & pre-cue symmetry
    evs, _ = score_file_events(sw_whales, dur_s, "2099-01-01", "BLE", "SYN", c_mps, depth_m)
    evs_pre, _ = score_file_events(sw_whales, dur_s, "2099-01-01", "BLE", "SYN", c_mps, depth_m, pre_cue_offset=-W_HORIZON_S)
    mean_resid = float(np.mean([e["resid"] for e in evs])) if evs else 0.0
    mean_pre = float(np.mean([e["resid"] for e in evs_pre])) if evs_pre else 0.0

    # Separate #244 pre-existing constant-turn null test (synthetic tracks moving +2.5 deg/min continuously!)
    ts_null = np.arange(5.0, 520.0, 0.65)
    az_null = 30.0 + 2.5 * (ts_null / 60.0)
    wb_null = {
        "ts": ts_null, "us": np.array([_unit_from_az_el(a, 10.0) for a in az_null]),
        "azs": az_null, "els": np.full_like(ts_null, 10.0),
        "u_med": _unit_from_az_el(40.0, 10.0), "cues": [], "lm": None,
    }
    wa_null = {
        "ts": ts_null, "us": np.tile(_unit_from_az_el(120.0, 10.0), (len(ts_null), 1)),
        "azs": np.full_like(ts_null, 120.0), "els": np.full_like(ts_null, 10.0),
        "u_med": _unit_from_az_el(120.0, 10.0),
        "cues": [(t0, "A_ACCEL") for t0 in (80.0, 160.0, 240.0, 320.0, 400.0)],
        "lm": None,
    }
    res_244 = run_cohort_inference([{
        "date": "2099-01-02", "site": "BLE", "deployment": "SYN",
        "dur_s": 539.0, "c_mps": c_mps, "depth_m": depth_m, "whales": [wa_null, wb_null],
    }], k_shifts=199)

    # 7. Boundary safety checks: missing SHA-256 entry and --holdout without --sha256 must raise ValueError
    try:
        resolve_expected_sha(HOLDOUT_MANIFEST[0], {})
        raise AssertionError("Expected ValueError on missing SHA-256 entry")
    except ValueError:
        pass
    assert resolve_expected_sha(HOLDOUT_MANIFEST[0], {HOLDOUT_MANIFEST[0].filename: "deadbeef"}) == "deadbeef"
    try:
        main(["--holdout", "."])
        raise AssertionError("Expected ValueError on --holdout without --sha256")
    except ValueError:
        pass

    # 8. Post-clustering multipath guard: direct track B + time-locked echo A separated into different clusters
    #    (mimicking 2020-05-16 SAV: decoy anchor C at 188 deg pulls B at 195 deg into cluster 1 while echo A at 200 deg forms cluster 2)
    mp_clicks: list[dict] = []
    u_c = _unit_from_az_el(188.0, 30.0)
    u_b = _unit_from_az_el(195.4, 3.8)
    u_a = _unit_from_az_el(199.9, 27.9)
    tr_c, tr_b, tr_a = [], [], []
    for k in range(120):
        tr_c.append(len(mp_clicks))
        mp_clicks.append({"t_s": 10.0 + k * 0.83, "u": u_c, "az_deg": 188.0, "el_deg": 30.0})
    for k in range(90):
        tb = 12.1 + k * 0.91
        tr_b.append(len(mp_clicks))
        mp_clicks.append({"t_s": tb, "u": u_b, "az_deg": 195.4, "el_deg": 3.8})
        if k < 45:
            tr_a.append(len(mp_clicks))
            mp_clicks.append({"t_s": tb + 0.230 + float(rng.uniform(-0.002, 0.002)), "u": u_a, "az_deg": 199.9, "el_deg": 27.9})
    mp_collapsed = cluster_whales_no_chaining(mp_clicks, [tr_c, tr_b, tr_a])

    # 9. Distorted 3-arm geometry guard (60/49/49 cm -> arm_leg_cv_pct ~9.85% must FAIL calibration)
    P_dist = np.array([[0.0, 0.0, 0.60], [0.49, 0.0, 0.0], [0.0, 0.0, 0.0], [0.0, 0.49, 0.0]], dtype=np.float64)
    M_dist = np.array([-(P_dist[j] - P_dist[i]) for i, j in PAIRS], dtype=np.float64)
    dist_clicks = []
    for _ in range(120):
        az_d = float(rng.uniform(0.0, 360.0))
        el_d = float(rng.uniform(5.0, 55.0))
        ud = _unit_from_az_el(az_d, el_d)
        tau_ms = ((ud / c_mps) @ M_dist.T) * 1e3
        dist_clicks.append({
            "min_snr_db": 18.0, "min_env_r": 0.95, "min_wav_r": 0.90, "clos_ms": 0.001,
            "tau_phat": tau_ms,
        })
    cal_dist = calibrate_deployment_geometry(dist_clicks, c_mps, strict=False)

    print(f"  1. 6-DOF calib    : L_eff={cal['L_eff_m']*100:.2f}cm (true 49.00cm), CV={cal['rob_cv_pct']:.2f}%, leg_CV={cal['arm_leg_cv_pct']:.2f}%, angles={cal['angles_deg']}, pass={cal['passed']}")
    print(f"  2. 3D DOA & LM    : whaleA_err={doa_err_a:.2f}deg | whaleB LM n={len(wb_rec['lm']['z'])} z={lm_z_med:.1f}m (true {z_b_true:.0f}m) el_err={lm_err_med:.2f}deg")
    print(f"  3. Species & MP   : clusters={len(clusters)} counts={dict(cls_counts)} (expect SW=2, MINKE=1, HF_DELPH=1)")
    print(f"  4. Audio placebos : real_3d={len(phys)} | +1.037s_1ch={len(s1_phys)} | multi_ch={len(mu_phys)}")
    print(f"  5. Planted cue    : n_events={len(evs)} types={[e['ctype'] for e in evs]} | resid={mean_resid:+.2f} deg/min | pre_cue={mean_pre:+.2f} deg/min")
    print(f"  6. #244 null test : constant +2.5 deg/min turn -> shift-adj delta={res_244['delta_hat_deg_per_min']:+.3f} deg/min (p_shift={res_244['p_shift_2sided']:.3f}, verdict={res_244['verdict']})")
    print("  7. SHA-256 guards : missing checksum entry & --holdout without --sha256 both raise ValueError (pass=True)")
    print(f"  8. Post-clust MP  : 3 tracks (decoy+direct+echo) collapsed to {len(mp_collapsed)} whale (el={mp_collapsed[0]['el_deg']:.1f}deg, layers={mp_collapsed[0]['n_layers']})")
    print(f"  9. Arm-leg CV     : distorted 60/49/49cm -> leg_CV={cal_dist['arm_leg_cv_pct']:.2f}%, pass={cal_dist['passed']} (expect False)")
    print(f" 10. Placebo gate   : placebo_summary=None -> cov_ok={res_244['coverage_gate_passed']}, verdict={res_244['verdict']}")

    assert cal["passed"] and abs(cal["L_eff_m"] - L_true) <= 0.015 and cal["arm_leg_cv_pct"] < 6.0
    assert doa_err_a < 1.0
    assert cls_counts["SW"] == 2 and cls_counts["MINKE"] == 1 and cls_counts["HF_DELPH"] == 1
    assert abs(lm_z_med - z_b_true) <= 25.0 and lm_err_med <= 0.6
    assert len(s1_phys) <= 0.01 * len(phys) and len(mu_phys) == 0
    assert len(evs) >= 2 and mean_resid > 1.0 and abs(mean_pre) < 0.5
    assert abs(res_244["delta_hat_deg_per_min"]) < 0.25 and res_244["p_shift_2sided"] > 0.10
    assert len(mp_collapsed) == 1 and abs(mp_collapsed[0]["el_deg"] - 3.8) < 0.1 and mp_collapsed[0]["n_layers"] == 3
    assert (not cal_dist["passed"]) and cal_dist["arm_leg_cv_pct"] >= 6.0
    assert (not res_244["coverage_gate_passed"]) and res_244["verdict"] == "INCONCLUSIVE (placebo not run)"
    print("=== SELFTEST PASSED ALL 10 PIPELINE, MULTIPATH, CALIB, #244 & SAFETY LOCKS ===", flush=True)
    return 0


# ---------------------------------------------------------------------------
# --power-check: Dev-Calibrated 26-Date Monte Carlo Power & Null/#244 FP Audit
# ---------------------------------------------------------------------------
def run_power_check(n_sims: int = 1000) -> int:
    """
    Approximate dev-calibrated analytical/Monte Carlo power model (sigma_ev=1.98 deg/min,
    rho=0.20, date RE=0.20 deg/min, 20% empty-date dropout, 6-15 events/date without
    n=1-2 sparse-date tails, Gaussian shift-null approximation, 499 sign flips, subset
    of full protocol gates). Evaluates approximate power and steady-drift FP rates;
    does NOT simulate late-onset turns starting 2-10 s before t0 or sparse n=1-2 dates.
    """
    print(f"=== RUNNING APPROXIMATE --power-check (M={n_sims} synthetic N=26 cohorts, dev-calibrated) ===", flush=True)
    rng = np.random.default_rng(2026)

    def simulate_scenario(effect: float, pre_existing_drift: float = 0.0) -> dict:
        n_pass_primary = 0
        n_pass_full = 0
        mean_deltas = []
        for _ in range(n_sims):
            # Draw active dates out of 26 (13 BLE + 13 SAV) with 20% empty-date dropout
            active_ble = [i for i in range(13) if rng.random() > 0.20]
            active_sav = [13 + i for i in range(13) if rng.random() > 0.20]
            active = active_ble + active_sav
            if len(active) < 12 or len(active_ble) < 4 or len(active_sav) < 4:
                continue

            deltas_d = []
            pre_diffs_d = []
            atwd_d = []
            ble_ds, sav_ds = [], []
            lodo_y0, lodo_yp = [], []
            n_ev_tot = 0

            for d_idx in active:
                m = int(rng.integers(6, 16))  # mean 10.5 events/date
                n_ev_tot += m
                d_re = float(rng.normal(0.0, 0.20))  # date-level random effect
                mu_v = pre_existing_drift
                y_pre = rng.normal(mu_v, 1.5, size=m)
                y_post = mu_v + RHO_PAST * (y_pre - mu_v) + (effect + d_re) + rng.normal(0.0, 1.98, size=m)
                # Circular-shift null mean averages across ~6 independent shift windows in a 9-min bout!
                # (Empirical dev sd of shift-null across shifts was 0.19 deg/min.)
                sh_noise_r = float(rng.normal(0.0, 1.98 / math.sqrt(6.0 * m)))
                r_sh_bar = (1.0 - RHO_PAST) * mu_v + sh_noise_r
                r_obs = y_post - RHO_PAST * y_pre
                delta = float(np.mean(r_obs)) - r_sh_bar

                # Pre-cue window [-W, 0] has identical mu_v and zero cue effect
                y_pre_prev = rng.normal(mu_v, 1.5, size=m)
                y_pre_cur = mu_v + RHO_PAST * (y_pre_prev - mu_v) + rng.normal(0.0, 1.98, size=m)
                r_pre_delta = float(np.mean(y_pre_cur - RHO_PAST * y_pre_prev)) - r_sh_bar
                # Zero-shrinkage a_twd = y_post - y_pre (cancels constant steady mu_v even without shift subtraction)
                a_delta = float(np.mean(y_post - y_pre)) - float(rng.normal(0.0, 2.81 / math.sqrt(6.0 * m)))

                deltas_d.append(delta)
                pre_diffs_d.append(delta - r_pre_delta)
                atwd_d.append(a_delta)
                if d_idx < 13:
                    ble_ds.append(delta)
                else:
                    sav_ds.append(delta)
                lodo_yp.append(y_post)
                lodo_y0.append(RHO_PAST * y_pre)

            if n_ev_tot < 100:
                continue
            d_arr = np.asarray(deltas_d)
            pd_arr = np.asarray(pre_diffs_d)
            d_hat = float(np.mean(d_arr))
            mean_deltas.append(d_hat)

            p_date = date_sign_flip_p(d_arr, seed=int(rng.integers(1, 10**6)), n_draws=499)
            p_pre = date_sign_flip_p(pd_arr, seed=int(rng.integers(1, 10**6)), n_draws=499)
            primary_hit = (abs(d_hat) >= 0.35 and p_date <= 0.05)
            if primary_hit:
                n_pass_primary += 1
                sgn = 1.0 if d_hat >= 0 else -1.0
                mse_gains = []
                lodo_ok = True
                for i in range(len(d_arr)):
                    alpha_m = float(np.mean(np.delete(d_arr, i)))
                    if alpha_m * sgn <= 0:
                        lodo_ok = False
                    m0 = float(np.mean((lodo_yp[i] - lodo_y0[i]) ** 2))
                    m1 = float(np.mean((lodo_yp[i] - (lodo_y0[i] + alpha_m)) ** 2))
                    mse_gains.append(m0 - m1)
                lev = float(np.max(d_arr * sgn) / max(abs(float(np.sum(d_arr))), 1e-12))
                full_hit = (
                    p_pre <= 0.05
                    and (float(np.mean(pd_arr)) * sgn) > 0
                    and (float(np.mean(atwd_d)) * sgn) > 0
                    and float(np.mean(mse_gains)) > 0
                    and lodo_ok
                    and lev <= 0.35
                    and (float(np.mean(ble_ds)) * sgn) > 0
                    and (float(np.mean(sav_ds)) * sgn) > 0
                )
                if full_hit:
                    n_pass_full += 1

        return {
            "effect": effect,
            "pre_drift": pre_existing_drift,
            "mean_delta_hat": round(float(np.mean(mean_deltas)), 3),
            "rate_primary": round(n_pass_primary / n_sims, 4),
            "rate_full_verdict": round(n_pass_full / n_sims, 4),
        }

    scenarios = [
        ("H0 (pure null)", 0.0, 0.0),
        ("H0_#244 (steady +2.5 deg/min drift)", 0.0, 2.5),
        ("H1_small (+0.45 deg/min)", 0.45, 0.0),
        ("H1_pri (+0.55 deg/min)", 0.55, 0.0),
        ("H1_full (+0.65 deg/min)", 0.65, 0.0),
        ("H1_avoid (-0.65 deg/min)", -0.65, 0.0),
        ("H1_mod (+0.75 deg/min)", 0.75, 0.0),
    ]
    results = {}
    for label, eff, dr in scenarios:
        res = simulate_scenario(eff, dr)
        results[label] = res
        print(
            f"  {label:40s} | mean_hat={res['mean_delta_hat']:+.3f} | "
            f"primary_rate={res['rate_primary']*100:5.1f}% | full_PASS_rate={res['rate_full_verdict']*100:5.1f}%",
            flush=True,
        )

    assert results["H0 (pure null)"]["rate_primary"] < 0.05
    assert results["H0 (pure null)"]["rate_full_verdict"] < 0.02
    assert results["H0_#244 (steady +2.5 deg/min drift)"]["rate_primary"] < 0.05
    assert results["H0_#244 (steady +2.5 deg/min drift)"]["rate_full_verdict"] < 0.02
    assert results["H1_pri (+0.55 deg/min)"]["rate_primary"] >= 0.80
    assert results["H1_full (+0.65 deg/min)"]["rate_full_verdict"] >= 0.80
    assert results["H1_avoid (-0.65 deg/min)"]["rate_full_verdict"] >= 0.80
    print("=== APPROXIMATE POWER-CHECK PASSED (H0 & steady-#244 FP < 5%; primary>=80% at 0.55, full PASS>=80% at +-0.65 deg/min) ===", flush=True)
    return 0


# ---------------------------------------------------------------------------
# CLI Entrypoint
# ---------------------------------------------------------------------------
def print_summary(out: dict, show_details: bool = False) -> None:
    inf = out["inference"]
    print("\n================ ADEON STAGE 4 LISTENER SUMMARY ================")
    print(f"  Elapsed       : {out['elapsed_s']:.1f} s | Species tracks: {out['species_counts']}")
    if out["placebos"] is not None:
        pl = out["placebos"]
        print(
            f"  Audio Placebos: real_3d={pl['real_3d_clicks']} | "
            f"+1.037s_1ch={pl['s1_3d_clicks']} ({pl['s1_collapse_pct']:.2f}% collapse, sw_tracks={pl['s1_sw_tracks']}, ev={pl['s1_events']}) | "
            f"multi_ch={pl['multi_3d_clicks']} ({pl['multi_collapse_pct']:.2f}% collapse, sw_tracks={pl['multi_sw_tracks']}, ev={pl['multi_events']})"
        )
    print(
        f"  Coverage      : {inf['n_scored_dates']} dates (BLE={inf['n_ble_dates']}, SAV={inf['n_sav_dates']}), "
        f"{inf['n_events']} non-overlapping events | gate={inf.get('coverage_gate_passed')}"
    )
    if inf["n_scored_dates"] > 0:
        print(
            f"  Primary Delta : {inf['delta_hat_deg_per_min']:+.4f} deg/min "
            f"(obs={inf['r_obs_mean']:+.4f}, shift_eq={inf['r_shift_mean_eq_dates']:+.4f}, "
            f"shift_perm={inf['r_shift_mean_perm']:+.4f}, min_sh={inf['min_valid_shifts_per_date']}/{K_SHIFTS}) | "
            f"p_shift={inf['p_shift_2sided']:.4f}, p_date={inf['p_date_flip_2sided']:.4f}"
        )
        print(
            f"  Pre-Cue Sym   : delta_pre={inf['pre_cue_delta']:+.4f} (n={inf['pre_cue_n_events']}, d={inf['pre_cue_n_dates']}) | "
            f"diff={inf['pre_cue_diff']:+.4f} (p={inf['p_pre_diff_2sided']:.4f})"
        )
        print(
            f"  Zero-Shrink   : a_twd={inf['zero_shrink_atwd_delta']:+.4f} (p_shift={inf['p_shift_atwd_2sided']:.4f})"
        )
        print(
            f"  LODO Skill    : MSE {inf['lodo_mse_m0']:.4f} -> {inf['lodo_mse_m1']:.4f} (gain={inf['lodo_mse_gain']:+.4f}), "
            f"MAE gain={inf['lodo_mae_gain']:+.4f} | LODO range={inf['lodo_delta_min_max']} | max_lev={inf['max_single_date_leverage']:.3f}"
        )
        print(
            f"  Sensitivities : +3s_guard={inf['guard_3s_delta']:+.4f} | drop_2019-05-01={inf['drop_2019_05_01_delta']:+.4f}"
        )
        print(f"  Subgroups     : {inf['subgroups']}")
        print(f"  Secondary     : {inf['secondary']}")
        print(f"  Exclusions    : {inf['exclusions']}")
        if show_details:
            print("  Per-Date Breakdown:")
            for row in inf["per_date"]:
                print(
                    f"    {row['date']} {row['site']} {row['deployment']:6s} n={row['n_events']:3d} sh={row['n_valid_shifts']:3d} | "
                    f"r_obs={row['r_obs']:+.4f} r_sh={row['r_shift_bar']:+.4f} delta={row['delta']:+.4f} atwd={row['delta_atwd']:+.4f}"
                )
    print(f"  VERDICT       : {inf['verdict']}")
    print("================================================================", flush=True)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="ADEON 4-ch deep-foraging Stage 4 listener scorer.")
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--selftest", action="store_true", help="Run synthetic 4-ch orthogonal-triad self-test")
    mode.add_argument("--power-check", action="store_true", help="Run dev-calibrated 26-date power & null/#244 audit")
    mode.add_argument("--dev", type=Path, metavar="DIR", help="Score the 3 spent dev dates (7 FLACs) in DIR")
    mode.add_argument("--holdout", type=Path, metavar="DIR", help="Score the 26 frozen holdout dates in DIR")
    ap.add_argument("--sha256", type=Path, default=None, help="Optional SHA-256 checksum file to verify inputs")
    ap.add_argument("--placebo", action="store_true", help="Run dual +1.037 s 1-ch & multi-ch audio shift placebos")
    ap.add_argument("--details", action="store_true", help="Print per-date breakdown")
    ap.add_argument("--json-out", type=Path, default=None, help="Optional path to write full JSON results")
    args = ap.parse_args(argv)

    if args.selftest:
        return run_selftest()
    if args.power_check:
        return run_power_check()

    if args.holdout is not None and args.sha256 is None:
        raise ValueError("--holdout requires --sha256 checksum manifest")

    sha_map = load_sha256_map(args.sha256) if args.sha256 is not None else None
    specs = DEV_MANIFEST if args.dev is not None else HOLDOUT_MANIFEST
    audio_dir = args.dev if args.dev is not None else args.holdout
    out = process_file_set(specs, audio_dir, sha_map=sha_map, run_placebo=args.placebo)
    print_summary(out, show_details=args.details)
    if args.json_out is not None:
        args.json_out.write_text(json.dumps(out, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
