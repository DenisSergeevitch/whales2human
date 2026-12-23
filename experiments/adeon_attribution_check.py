#!/usr/bin/env python3
"""Independent BLIND second implementation for Stage 1 HEAR ADEON single-hydrophone
click-attribution benchmark.

Implemented strictly from the frozen Commit #1 pre-registration plan
(`6d90218c82a2fdb53a3eea79787feed5dcc41eb0:experiments/adeon-attribution-plan.md`),
with independent `flac -dc` 24-bit WAV pipe decoding, independent mono-Ch1
feature extraction, causal streaming trackers, LODO Newton-IRLS logistic
regression, synthetic cross-date superposition, permutation nulls, and verdict
logic.

Ground-truth 3D-DOA tracks can be extracted via either:
  - `primary1060` (default, exact spec parity): merged #1060 `adeon_listener.py`
  - `checker1060` (cross-tracker sensitivity): merged #1060 `adeon_listener_check.py`
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import math
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import numpy as np
from scipy import integrate, optimize, signal, stats

try:
    import soundfile as sf
except ImportError:  # pragma: no cover
    sf = None


# ---------------------------------------------------------------------------
# Frozen constants from 6d90218c:experiments/adeon-attribution-plan.md
# ---------------------------------------------------------------------------
FS = 16000
OVERLAP_WINDOW_S = 10.0
MIN_SEP_DEG = 15.0
STRICT_SEP_DEG = 25.0
PAIR_DT_MIN_S = 0.05
PAIR_DT_MAX_S = 2.50
MIN_SAME_PER_DATE = 50
MIN_DIFF_PER_DATE = 50

L2_REG = 1.0
IRLS_MAX_ITER = 30
IRLS_TOL = 1e-7

STREAM_MAX_GAP_S = 10.0
STREAM_MAX_COST = 1.50
STREAM_COST_CAP = 2.50

K_PERM_NULL = 999
PERM_NULL_SEED = 42
K_DATE_FLIPS_MC = 9999
DATE_FLIP_SEED = 43

MODEL_NAMES = (
    "M_ICI",
    "M_AMP",
    "M_ICI_AMP",
    "M_SPEC",
    "M_IPI_16K",
    "M_ALL",
)
TRACKER_MODES = ("ICI", "AMP", "ICI_AMP", "ICI_AMP_SPEC")

DEFAULT_LISTENER_DIR = Path(__file__).resolve().parent

# Frozen dev-calibrated variance parameters (Control 5 in plan)
DEV_DBER_AMP = (0.0967, 0.2381, 0.1141)


# ---------------------------------------------------------------------------
# Explicit loader for merged #1060 modules only (zero indiscriminate sys.path)
# ---------------------------------------------------------------------------
_MOD_CACHE: dict[str, Any] = {}


def load_1060_module(which: str, listener_dir: Path = DEFAULT_LISTENER_DIR) -> Any:
    if which in _MOD_CACHE:
        return _MOD_CACHE[which]
    if which == "primary1060":
        path = listener_dir / "adeon_listener.py"
        mod_name = "adeon_listener_1060_primary"
    elif which == "checker1060":
        path = listener_dir / "adeon_listener_check.py"
        mod_name = "adeon_listener_1060_checker"
    else:
        raise ValueError(f"Unsupported #1060 tracker module: {which}")
    if not path.is_file():
        raise FileNotFoundError(f"Merged #1060 module not found: {path}")
    spec = importlib.util.spec_from_file_location(mod_name, str(path))
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Failed to load module spec from {path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = mod
    spec.loader.exec_module(mod)
    _MOD_CACHE[which] = mod
    return mod


# ---------------------------------------------------------------------------
# Strict SHA-256 verification & independent `flac -dc` 24-bit PCM WAV decoder
# ---------------------------------------------------------------------------
def compute_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_sha256_manifest(sha_path: Path) -> dict[str, str]:
    if not sha_path.is_file():
        raise FileNotFoundError(f"SHA-256 manifest not found: {sha_path}")
    out: dict[str, str] = {}
    for lineno, raw in enumerate(sha_path.read_text(encoding="utf-8").splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split(None, 1)
        if len(parts) != 2:
            raise ValueError(f"Malformed SHA-256 line {lineno} in {sha_path}: {raw!r}")
        digest = parts[0].lower()
        if not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise ValueError(f"Invalid SHA-256 digest on line {lineno}: {digest!r}")
        name = Path(parts[1].lstrip("*").strip()).name
        if name in out and out[name] != digest:
            raise ValueError(f"Conflicting SHA-256 entries for {name} in {sha_path}")
        out[name] = digest
    if not out:
        raise ValueError(f"Empty SHA-256 manifest: {sha_path}")
    return out


def verify_and_decode_flac(
    path: Path,
    expected_sha: str | None = None,
    prefer_flac_cli: bool = True,
) -> tuple[np.ndarray, str, str | None]:
    if not path.is_file():
        raise FileNotFoundError(f"Missing FLAC audio file: {path}")
    actual_sha: str | None = None
    if expected_sha is not None:
        actual_sha = compute_sha256(path)
        if actual_sha != expected_sha.lower():
            raise ValueError(
                f"SHA-256 mismatch for {path.name}: expected {expected_sha.lower()}, got {actual_sha}"
            )

    if prefer_flac_cli:
        flac_bin = shutil.which("flac")
        if not flac_bin:
            raise RuntimeError("flac CLI required for independent decoding")
        proc = subprocess.run(
            [flac_bin, "-dc", "--silent", str(path)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
        if proc.returncode != 0:
            raise RuntimeError(
                f"flac -dc failed on {path.name} (rc={proc.returncode}): "
                f"{proc.stderr.decode('utf-8', errors='replace').strip()}"
            )
        audio, sr, bits = parse_wav_pcm_bytes(proc.stdout)
        decoder = f"flac-dc-{bits}bit"
    elif sf is not None:
        audio, sr = sf.read(str(path), dtype="float32", always_2d=True)
        decoder = "soundfile-fallback"
    else:
        raise RuntimeError("Neither `flac` CLI nor `soundfile` is available")

    if sr != FS or audio.ndim != 2 or audio.shape[1] != 4:
        raise ValueError(
            f"Expected 4-ch {FS} Hz FLAC for {path.name}, got sr={sr}, shape={audio.shape}"
        )
    return audio, decoder, actual_sha


def parse_wav_pcm_bytes(raw: bytes) -> tuple[np.ndarray, int, int]:
    if len(raw) < 44 or raw[0:4] != b"RIFF" or raw[8:12] != b"WAVE":
        raise ValueError("Invalid RIFF/WAVE stream from flac -dc")
    pos = 12
    total = len(raw)
    fmt_code = n_ch = sr = bits = 0
    pcm_data: bytes | None = None
    while pos + 8 <= total:
        cid = raw[pos : pos + 4]
        csz = struct.unpack_from("<I", raw, pos + 4)[0]
        pos += 8
        if cid == b"fmt ":
            fmt_code, n_ch, sr, _, _, bits = struct.unpack_from("<HHIIHH", raw, pos)
        elif cid == b"data":
            if csz == 0xFFFFFFFF or pos + csz > total:
                pcm_data = raw[pos:]
            else:
                pcm_data = raw[pos : pos + csz]
            break
        pos += csz + (csz & 1)
    if pcm_data is None or n_ch == 0 or sr == 0:
        raise ValueError("Incomplete WAV header/data from flac -dc")
    if fmt_code not in (1, 0xFFFE):
        raise ValueError(f"Unsupported WAV format code {fmt_code}")
    if bits == 24:
        n_vals = len(pcm_data) // 3
        b = np.frombuffer(pcm_data[: n_vals * 3], dtype=np.uint8).reshape(-1, 3)
        u32 = (
            b[:, 0].astype(np.int32)
            | (b[:, 1].astype(np.int32) << 8)
            | (b[:, 2].astype(np.int32) << 16)
        )
        i32 = np.where(u32 >= 0x800000, u32 - 0x1000000, u32)
        audio = (i32.astype(np.float32) / np.float32(8388608.0)).reshape(-1, n_ch)
        return audio, sr, bits
    if bits == 16:
        i16 = np.frombuffer(pcm_data, dtype="<i2").reshape(-1, n_ch)
        return (i16.astype(np.float32) / np.float32(32768.0)), sr, bits
    raise ValueError(f"Unsupported PCM bit depth {bits} from flac -dc")


# ---------------------------------------------------------------------------
# Raw Ch1 >= 8 dB trigger extractor (exact match to #1060 detect_coherent_clicks)
# ---------------------------------------------------------------------------
def extract_raw_ch1_triggers_primary1060(
    env0: np.ndarray,
    fs: int = FS,
    min_trig_snr_db: float = 8.0,
    min_peak_dist_ms: float = 12.0,
    win_half_ms: float = 4.0,
) -> np.ndarray:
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
    peaks, _ = signal.find_peaks(score, distance=dist)
    half = int(round(win_half_ms * 1e-3 * fs))
    peaks = peaks[(peaks >= half + 16) & (peaks + half + 16 < n_samp)]
    return peaks.astype(np.float64) / float(fs)


def extract_raw_ch1_triggers_checker1060(
    env: np.ndarray,
    fs: int = FS,
    ch1_thresh_db: float = 8.0,
    refractory_ms: float = 12.0,
) -> np.ndarray:
    block_len = 2 * fs
    n_samp = env.shape[0]
    n_blk = max(1, (n_samp + block_len - 1) // block_len)
    floors = np.empty(n_blk, dtype=np.float64)
    for b in range(n_blk):
        seg = env[b * block_len : min(n_samp, (b + 1) * block_len), 0]
        med = float(np.median(seg))
        mad = float(np.median(np.abs(seg - med)))
        floors[b] = max(med + 1.4826 * mad, 1e-12)
    block_ids = np.minimum(np.arange(n_samp) // block_len, n_blk - 1)
    ch1_thresh = floors[block_ids] * (10.0 ** (ch1_thresh_db / 20.0))
    refr_samp = int(round(refractory_ms * 1e-3 * fs))
    peaks, _ = signal.find_peaks(env[:, 0], height=ch1_thresh, distance=refr_samp)
    peaks = peaks[(peaks >= 64) & (peaks <= n_samp - 64)]
    return peaks.astype(np.float64) / float(fs)


# ---------------------------------------------------------------------------
# Click-level Mono Ch1 feature extraction (strictly label-free, gain-invariant)
# ---------------------------------------------------------------------------
_HANN_128 = np.hanning(128).astype(np.float64)
_FREQS_256 = np.fft.rfftfreq(256, d=1.0 / FS)
_MASK_FULL = (_FREQS_256 >= 500.0) & (_FREQS_256 <= 7800.0)
_MASK_BP = (_FREQS_256 >= 2000.0) & (_FREQS_256 <= 7500.0)


def _build_subband_masks(freqs: np.ndarray, f_lo: float, f_hi: float, n_bands: int) -> list[np.ndarray]:
    edges = np.linspace(f_lo, f_hi, n_bands + 1)
    masks: list[np.ndarray] = []
    for b in range(n_bands):
        if b < n_bands - 1:
            m = (freqs >= edges[b]) & (freqs < edges[b + 1])
        else:
            m = (freqs >= edges[b]) & (freqs <= edges[b + 1])
        if not np.any(m):
            raise RuntimeError(f"Empty spectral sub-band {b} in [{f_lo}, {f_hi}]")
        masks.append(m)
    return masks


_SUB_FULL_MASKS = _build_subband_masks(_FREQS_256, 500.0, 7800.0, 12)
_SUB_BP_MASKS = _build_subband_masks(_FREQS_256, 2000.0, 7500.0, 10)
_IPI_LAG_LO = int(round(1.5e-3 * FS))  # 24 samples (1.5 ms)
_IPI_LAG_HI = int(round(8.0e-3 * FS))  # 128 samples (8.0 ms)


def _slice_padded(arr: np.ndarray, center: int, half: int) -> np.ndarray:
    n = len(arr)
    s0 = center - half
    s1 = center + half
    if s0 >= 0 and s1 <= n:
        return arr[s0:s1].astype(np.float64)
    out = np.zeros(2 * half, dtype=np.float64)
    a0 = max(0, s0)
    a1 = min(n, s1)
    if a1 > a0:
        out[a0 - s0 : a1 - s0] = arr[a0:a1].astype(np.float64)
    return out


def extract_click_ch1_features(
    sample_indices: np.ndarray,
    x_raw0: np.ndarray,
    x_bp0: np.ndarray,
    env0: np.ndarray,
) -> dict[str, np.ndarray]:
    """Extract click-level mono-Ch1 features for every click index.

    Returns dict with arrays aligned to `sample_indices`:
      - amp_pk_db: (K,) float64
      - amp_rms_db: (K,) float64
      - spec_full: (K, 12) float64, strictly zero-mean & gain-invariant
      - spec_bp: (K, 10) float64, strictly zero-mean & gain-invariant
      - cent_bp: (K,) float64 in kHz, strictly gain-invariant
      - ipi_env_ms: (K,) float64 in [1.5, 8.0] ms, strictly gain-invariant
      - ipi_cep_ms: (K,) float64 in [1.5, 8.0] ms, strictly gain-invariant
    """
    k_cnt = len(sample_indices)
    amp_pk_db = np.empty(k_cnt, dtype=np.float64)
    amp_rms_db = np.empty(k_cnt, dtype=np.float64)
    spec_full = np.empty((k_cnt, 12), dtype=np.float64)
    spec_bp = np.empty((k_cnt, 10), dtype=np.float64)
    cent_bp = np.empty(k_cnt, dtype=np.float64)
    ipi_env_ms = np.empty(k_cnt, dtype=np.float64)
    ipi_cep_ms = np.empty(k_cnt, dtype=np.float64)

    for idx, c in enumerate(sample_indices):
        ci = int(c)
        # 1. M_AMP on ±4.0 ms (±64 samples) bandpass/envelope
        seg_e = _slice_padded(env0, ci, 64)
        seg_bp = _slice_padded(x_bp0, ci, 64)
        amp_pk_db[idx] = 20.0 * math.log10(float(np.max(seg_e)) + 1e-12)
        amp_rms_db[idx] = 10.0 * math.log10(float(np.mean(seg_bp * seg_bp)) + 1e-24)

        # 2. M_SPEC on ±4.0 ms (128-sample) raw Ch1, zero-mean, Hanning, 256-pt rfft
        seg_raw = _slice_padded(x_raw0, ci, 64)
        seg_raw -= float(np.mean(seg_raw))
        psd = np.abs(np.fft.rfft(seg_raw * _HANN_128, n=256)) ** 2

        s_full = float(np.sum(psd[_MASK_FULL]))
        if s_full > 0.0:
            p_full = psd / s_full
            v_full = np.array(
                [10.0 * math.log10(float(np.mean(p_full[m])) + 1e-12) for m in _SUB_FULL_MASKS],
                dtype=np.float64,
            )
            v_full -= float(np.mean(v_full))
        else:
            v_full = np.zeros(12, dtype=np.float64)
        spec_full[idx] = v_full

        s_bp = float(np.sum(psd[_MASK_BP]))
        if s_bp > 0.0:
            p_bp = psd / s_bp
            v_bp = np.array(
                [10.0 * math.log10(float(np.mean(p_bp[m])) + 1e-12) for m in _SUB_BP_MASKS],
                dtype=np.float64,
            )
            v_bp -= float(np.mean(v_bp))
            cent_bp[idx] = float(np.sum(_FREQS_256[_MASK_BP] * p_bp[_MASK_BP])) / 1000.0
        else:
            v_bp = np.zeros(10, dtype=np.float64)
            cent_bp[idx] = 4.75
        spec_bp[idx] = v_bp

        # 3. M_IPI_16K on ±12.0 ms (384-sample) bandpass & Hilbert envelope
        env_384 = _slice_padded(env0, ci, 192)
        env_384 -= float(np.mean(env_384))
        nrm_e = float(np.linalg.norm(env_384))
        if nrm_e > 0.0:
            env_384 /= nrm_e
            # Linear autocorrelation via 1024-pt zero-padded FFT (exact for length 384)
            E_f = np.fft.rfft(env_384, n=1024)
            ac_e = np.fft.irfft(E_f.real * E_f.real + E_f.imag * E_f.imag, n=1024)
            lag_e = _IPI_LAG_LO + int(np.argmax(ac_e[_IPI_LAG_LO : _IPI_LAG_HI + 1]))
            ipi_env_ms[idx] = lag_e * 1000.0 / float(FS)
        else:
            ipi_env_ms[idx] = 4.0

        bp_384 = _slice_padded(x_bp0, ci, 192)
        bp_384 -= float(np.mean(bp_384))
        nrm_b = float(np.linalg.norm(bp_384))
        if nrm_b > 0.0:
            bp_384 /= nrm_b
            S_b = np.abs(np.fft.rfft(bp_384, n=1024)) ** 2
            cep = np.fft.irfft(np.log(S_b + 1e-12), n=1024) ** 2
            lag_c = _IPI_LAG_LO + int(np.argmax(cep[_IPI_LAG_LO : _IPI_LAG_HI + 1]))
            ipi_cep_ms[idx] = lag_c * 1000.0 / float(FS)
        else:
            ipi_cep_ms[idx] = 4.0

    return {
        "amp_pk_db": amp_pk_db,
        "amp_rms_db": amp_rms_db,
        "spec_full": spec_full,
        "spec_bp": spec_bp,
        "cent_bp": cent_bp,
        "ipi_env_ms": ipi_env_ms,
        "ipi_cep_ms": ipi_cep_ms,
    }


def extract_quiet_ambient_blocks(
    x_raw0: np.ndarray,
    env0: np.ndarray,
    n_blocks: int = 6,
    block_s: float = 2.0,
) -> list[np.ndarray]:
    """Select up to `n_blocks` quietest non-overlapping 2.0 s raw Ch1 blocks (click-free)."""
    blen = int(round(block_s * FS))
    n_tot = len(x_raw0) // blen
    if n_tot == 0:
        return [x_raw0.astype(np.float32).copy()]
    scores: list[tuple[float, int]] = []
    for b in range(n_tot):
        s0 = b * blen
        s1 = s0 + blen
        pk = float(np.max(env0[s0:s1]))
        scores.append((pk, b))
    scores.sort(key=lambda z: (z[0], z[1]))
    chosen = scores[: min(n_blocks, len(scores))]
    return [x_raw0[b * blen : (b + 1) * blen].astype(np.float32).copy() for _, b in chosen]


# ---------------------------------------------------------------------------
# Causal Streaming Mono Click-Train Trackers (ICI, AMP, ICI_AMP, ICI_AMP_SPEC)
# ---------------------------------------------------------------------------
def run_streaming_tracker(
    ts: np.ndarray,
    mode: str,
    amp_pk_db: np.ndarray | None = None,
    spec_bp: np.ndarray | None = None,
    max_gap_s: float = STREAM_MAX_GAP_S,
    max_cost: float = STREAM_MAX_COST,
) -> tuple[np.ndarray, np.ndarray]:
    """Run deterministic causal streaming tracker sequentially from t=0.

    Returns (track_ids, ici_err) both of shape (len(ts),).
    `ici_err[k]` is in [0.0, 0.5] (normalized ICI prediction residual before update).
    """
    if mode not in TRACKER_MODES:
        raise ValueError(f"Unknown streaming tracker mode: {mode}")
    use_ici = mode in ("ICI", "ICI_AMP", "ICI_AMP_SPEC")
    use_amp = mode in ("AMP", "ICI_AMP", "ICI_AMP_SPEC")
    use_spec = mode == "ICI_AMP_SPEC"

    n = len(ts)
    tr_ids = np.empty(n, dtype=np.int64)
    ici_errs = np.full(n, 0.5, dtype=np.float64)
    if n == 0:
        return tr_ids, ici_errs

    if use_amp and amp_pk_db is None:
        raise ValueError(f"Mode {mode} requires amp_pk_db")
    if use_spec and spec_bp is None:
        raise ValueError(f"Mode {mode} requires spec_bp")

    # Active track states
    tracks: list[dict[str, Any]] = []
    next_tid = 0

    for k in range(n):
        t = float(ts[k])
        a_val = float(amp_pk_db[k]) if amp_pk_db is not None else 0.0
        s_val = spec_bp[k] if spec_bp is not None else None

        best_tr: dict[str, Any] | None = None
        best_cost = max_cost + 1.0
        best_rel_err = 0.5

        # Prune tracks older than max_gap_s for O(1) active set
        active_next: list[dict[str, Any]] = []
        for tr in tracks:
            dt = t - tr["last_t"]
            if dt <= max_gap_s:
                active_next.append(tr)
        tracks = active_next

        for tr in tracks:
            dt = t - tr["last_t"]
            if dt <= 0.0:
                continue

            c_ici = 0.0
            rel_err_clamped = 0.5
            if use_ici:
                p_ema = tr["ici_ema"]
                if p_ema is None:
                    if 0.25 <= dt <= 1.50:
                        c_ici = 0.70
                    elif 0.012 <= dt <= 3.00:
                        c_ici = 1.05
                    else:
                        c_ici = 1.80
                    rel_err_clamped = 0.5
                elif dt < 0.08 and p_ema < 0.12:
                    rel_err = abs(dt - p_ema) / max(p_ema, 1e-6)
                    c_ici = min(rel_err / 0.45, STREAM_COST_CAP)
                    rel_err_clamped = min(rel_err, 0.5)
                else:
                    m = min(6, max(1, int(round(dt / p_ema))))
                    rel_err = abs(dt - m * p_ema) / max(p_ema, 1e-6)
                    c_ici = min(rel_err / 0.30 + 0.10 * math.log1p(m - 1), STREAM_COST_CAP)
                    rel_err_clamped = min(rel_err, 0.5)

            c_amp = 0.0
            if use_amp:
                c_amp = min(
                    abs(a_val - tr["amp_ema"]) / 5.0 + 0.05 * math.log1p(dt),
                    STREAM_COST_CAP,
                )

            c_spec = 0.0
            if use_spec and s_val is not None:
                c_spec = min(
                    float(np.linalg.norm(s_val - tr["spec_ema"])) / 14.0 + 0.05 * math.log1p(dt),
                    STREAM_COST_CAP,
                )

            if mode == "ICI":
                cost = c_ici
            elif mode == "AMP":
                cost = c_amp
            elif mode == "ICI_AMP":
                cost = 0.35 * c_ici + 0.65 * c_amp
            else:  # ICI_AMP_SPEC
                cost = 0.20 * c_ici + 0.35 * c_amp + 0.45 * c_spec

            if cost < best_cost:
                best_cost = cost
                best_tr = tr
                best_rel_err = rel_err_clamped

        if best_tr is not None and best_cost <= max_cost:
            dt = t - best_tr["last_t"]
            best_tr["last_t"] = t
            if use_ici:
                p_ema = best_tr["ici_ema"]
                if p_ema is None:
                    if 0.012 <= dt <= 1.80:
                        best_tr["ici_ema"] = dt
                elif dt < 0.10:
                    best_tr["ici_ema"] = 0.65 * p_ema + 0.35 * dt
                else:
                    m = min(6, max(1, int(round(dt / p_ema))))
                    best_tr["ici_ema"] = 0.75 * p_ema + 0.25 * (dt / float(m))
            if use_amp:
                best_tr["amp_ema"] = 0.75 * best_tr["amp_ema"] + 0.25 * a_val
            if use_spec and s_val is not None:
                best_tr["spec_ema"] = 0.75 * best_tr["spec_ema"] + 0.25 * s_val
            tr_ids[k] = best_tr["id"]
            ici_errs[k] = best_rel_err
        else:
            new_tr = {
                "id": next_tid,
                "last_t": t,
                "ici_ema": None,
                "amp_ema": a_val,
                "spec_ema": s_val.copy() if s_val is not None else None,
            }
            tracks.append(new_tr)
            tr_ids[k] = next_tid
            ici_errs[k] = 0.5
            next_tid += 1

    return tr_ids, ici_errs


# ---------------------------------------------------------------------------
# Pairwise Feature Computation (strictly causal M_ICI, M_AMP, M_SPEC, M_IPI_16K)
# ---------------------------------------------------------------------------
def _nearest_dist_prefix(stream_ts: np.ndarray, targets: np.ndarray, hi: np.ndarray) -> np.ndarray:
    """For each m, return min_{0 <= idx < hi[m]} |stream_ts[idx] - targets[m]| (inf if hi[m]==0)."""
    out = np.full(len(targets), np.inf, dtype=np.float64)
    if len(stream_ts) == 0 or len(targets) == 0:
        return out
    pos = np.searchsorted(stream_ts, targets, side="left")
    # Candidate right: pos, valid iff pos < hi
    valid_r = (pos < hi) & (pos < len(stream_ts))
    if np.any(valid_r):
        out[valid_r] = np.minimum(
            out[valid_r], np.abs(stream_ts[pos[valid_r]] - targets[valid_r])
        )
    # Candidate left: min(pos - 1, hi - 1), valid iff >= 0 and hi > 0
    left_idx = np.minimum(pos - 1, hi - 1)
    valid_l = (hi > 0) & (left_idx >= 0)
    if np.any(valid_l):
        out[valid_l] = np.minimum(
            out[valid_l], np.abs(targets[valid_l] - stream_ts[left_idx[valid_l]])
        )
    return out


def compute_m_ici_features(
    stream_ts: np.ndarray,
    ti: np.ndarray,
    tj: np.ndarray,
    ici_tr_stream: np.ndarray,
    ici_err_stream: np.ndarray,
    si: np.ndarray,
    sj: np.ndarray,
) -> np.ndarray:
    """Compute the 13 strictly causal timestamp-only M_ICI features for ordered pairs (ti < tj).

    Depends ONLY on `stream_ts[k] <= tj` for each pair (ti, tj).
    """
    m_pairs = len(ti)
    if m_pairs == 0:
        return np.empty((0, 13), dtype=np.float64)

    dt = tj - ti
    log_dt = np.log(dt)
    abs_log_dev = np.abs(log_dt - math.log(0.55))
    in_reg_band = ((dt >= 0.30) & (dt <= 1.30)).astype(np.float64)

    # Strictly interior count: #{k: ti < stream_ts[k] < tj}
    # Using exact stream indices when ti==stream_ts[si], tj==stream_ts[sj], or searchsorted
    n_between = np.maximum(
        np.searchsorted(stream_ts, tj - 1e-7, side="left")
        - np.searchsorted(stream_ts, ti + 1e-7, side="right"),
        0,
    ).astype(np.float64)
    log1p_between = np.log1p(n_between)

    # Local rate in [ti - 5.0, ti] (strictly <= ti)
    cnt_5s = (
        np.searchsorted(stream_ts, ti + 1e-7, side="right")
        - np.searchsorted(stream_ts, ti - 5.0 - 1e-7, side="left")
    )
    local_rate = np.maximum(cnt_5s, 1).astype(np.float64) / 5.0
    exp_between = dt * local_rate

    # Backward fundamental phase errors e1, e2 using strictly t < ti - 0.01
    hi_back = np.searchsorted(stream_ts, ti - 0.01, side="left")
    d1 = _nearest_dist_prefix(stream_ts, ti - 1.0 * dt, hi_back)
    d2 = _nearest_dist_prefix(stream_ts, ti - 2.0 * dt, hi_back)
    e1 = np.minimum(d1 / dt, 0.5)
    e2 = np.minimum(d2 / dt, 0.5)

    # Poisson-adjusted causal comb-filter support (k in {1, 2, 3}, P = dt/k in [0.15, 1.80])
    hi_causal = np.searchsorted(stream_ts, tj - 1e-7, side="left")
    best_comb_err = np.full(m_pairs, 0.5, dtype=np.float64)
    best_comb_excess = np.full(m_pairs, -1.0, dtype=np.float64)
    tol = 0.12

    for k_harm in (1, 2, 3):
        p_cand = dt / float(k_harm)
        valid = (p_cand >= 0.15) & (p_cand <= 1.80)
        if not np.any(valid):
            continue
        idx_v = np.flatnonzero(valid)
        ti_v = ti[idx_v]
        p_v = p_cand[idx_v]
        lr_v = local_rate[idx_v]
        hb_v = hi_back[idx_v]
        hc_v = hi_causal[idx_v]

        n_taps = 4 + (k_harm - 1)
        sum_err = np.zeros(len(idx_v), dtype=np.float64)
        n_hits = np.zeros(len(idx_v), dtype=np.float64)

        # 4 strictly backward taps: ti - m * P (m = 1..4)
        for m_tap in (1, 2, 3, 4):
            d_tap = _nearest_dist_prefix(stream_ts, ti_v - m_tap * p_v, hb_v)
            sum_err += np.minimum(d_tap / p_v, 0.5)
            n_hits += (d_tap <= tol * p_v).astype(np.float64)

        # k - 1 strictly causal interior taps: ti + m * P (m = 1..k-1, strictly < tj)
        for m_tap in range(1, k_harm):
            d_tap = _nearest_dist_prefix(stream_ts, ti_v + m_tap * p_v, hc_v)
            sum_err += np.minimum(d_tap / p_v, 0.5)
            n_hits += (d_tap <= tol * p_v).astype(np.float64)

        mean_err = sum_err / float(n_taps)
        hit_frac = n_hits / float(n_taps)
        p_rand = 1.0 - np.exp(-2.0 * tol * p_v * lr_v)
        excess = hit_frac - p_rand

        best_comb_err[idx_v] = np.minimum(best_comb_err[idx_v], mean_err)
        best_comb_excess[idx_v] = np.maximum(best_comb_excess[idx_v], excess)

    same_ici_tr = (ici_tr_stream[si] == ici_tr_stream[sj]).astype(np.float64)
    ici_err_j = ici_err_stream[sj]

    return np.column_stack([
        dt,
        log_dt,
        abs_log_dev,
        in_reg_band,
        n_between,
        log1p_between,
        exp_between,
        e1,
        e2,
        best_comb_err,
        best_comb_excess,
        same_ici_tr,
        ici_err_j,
    ])


def _cos_dist_rows(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    na = np.linalg.norm(a, axis=1)
    nb = np.linalg.norm(b, axis=1)
    denom = na * nb
    dot = np.sum(a * b, axis=1)
    cos = np.where(denom > 0.0, np.clip(dot / np.where(denom > 0.0, denom, 1.0), -1.0, 1.0), 0.0)
    return 1.0 - cos


def compute_pair_feature_blocks(
    click_feats: dict[str, np.ndarray],
    pi: np.ndarray,
    pj: np.ndarray,
    stream_ts: np.ndarray,
    ici_tr_stream: np.ndarray,
    ici_err_stream: np.ndarray,
    si: np.ndarray,
    sj: np.ndarray,
    ti: np.ndarray,
    tj: np.ndarray,
) -> dict[str, np.ndarray]:
    """Build all pairwise feature matrices aligned to (pi, pj)."""
    x_ici = compute_m_ici_features(stream_ts, ti, tj, ici_tr_stream, ici_err_stream, si, sj)

    x_amp = np.column_stack([
        np.abs(click_feats["amp_pk_db"][pj] - click_feats["amp_pk_db"][pi]),
        np.abs(click_feats["amp_rms_db"][pj] - click_feats["amp_rms_db"][pi]),
    ]) if len(pi) else np.empty((0, 2), dtype=np.float64)

    if len(pi):
        sf_i = click_feats["spec_full"][pi]
        sf_j = click_feats["spec_full"][pj]
        sb_i = click_feats["spec_bp"][pi]
        sb_j = click_feats["spec_bp"][pj]
        x_spec = np.column_stack([
            _cos_dist_rows(sf_i, sf_j),
            np.linalg.norm(sf_j - sf_i, axis=1),
            _cos_dist_rows(sb_i, sb_j),
            np.linalg.norm(sb_j - sb_i, axis=1),
            np.abs(click_feats["cent_bp"][pj] - click_feats["cent_bp"][pi]),
        ])
        x_ipi = np.column_stack([
            np.abs(click_feats["ipi_env_ms"][pj] - click_feats["ipi_env_ms"][pi]),
            np.abs(click_feats["ipi_cep_ms"][pj] - click_feats["ipi_cep_ms"][pi]),
        ])
    else:
        x_spec = np.empty((0, 5), dtype=np.float64)
        x_ipi = np.empty((0, 2), dtype=np.float64)

    return {
        "M_ICI": x_ici,
        "M_AMP": x_amp,
        "M_ICI_AMP": np.hstack([x_ici, x_amp]),
        "M_SPEC": x_spec,
        "M_IPI_16K": x_ipi,
        "M_ALL": np.hstack([x_ici, x_amp, x_spec, x_ipi]),
        # In-band 2.0-7.5 kHz spectral subset sensitivity models
        "M_SPEC_BP": x_spec[:, 2:5],
        "M_ICI_AMP_SPEC_BP": np.hstack([x_ici, x_amp, x_spec[:, 2:5]]),
        # Post-review SPEC vs IPI ablation models
        "M_ICI_AMP_IPI": np.hstack([x_ici, x_amp, x_ipi]),
        "M_ICI_AMP_SPEC": np.hstack([x_ici, x_amp, x_spec]),
    }


def expand_poly2_features(Z: np.ndarray) -> np.ndarray:
    """Expand standardized (n, d) features into [Z, Z^2, Z_i * Z_j (i < j)]."""
    n, d = Z.shape
    n_inter = d * (d - 1) // 2
    out = np.empty((n, 2 * d + n_inter), dtype=np.float64)
    out[:, :d] = Z
    out[:, d : 2 * d] = Z * Z
    if n_inter > 0:
        idx_i, idx_j = np.triu_indices(d, k=1)
        out[:, 2 * d :] = Z[:, idx_i] * Z[:, idx_j]
    return out


def _sigmoid(z: np.ndarray) -> np.ndarray:
    """Overflow-safe logistic sigmoid without clipping z."""
    pos = z >= 0.0
    out = np.empty_like(z, dtype=np.float64)
    out[pos] = 1.0 / (1.0 + np.exp(-z[pos]))
    ez = np.exp(z[~pos])
    out[~pos] = ez / (1.0 + ez)
    return out


def fit_poly2_logreg_irls(
    X: np.ndarray,
    y: np.ndarray,
    sample_weights: np.ndarray,
    reg: float = L2_REG,
    max_iter: int = 50,
    tol: float = IRLS_TOL,
    chunk_rows: int = 32768,
) -> dict[str, Any]:
    """Fit L2-regularized weighted logistic regression on standardized degree-2
    polynomial + pairwise interaction features via safeguarded chunked Newton-IRLS
    (pure NumPy, zero sklearn)."""
    mu_raw = np.mean(X, axis=0)
    sd_raw = np.std(X, axis=0)
    sd_raw = np.where(sd_raw > 1e-12, sd_raw, 1.0)
    Z = (X - mu_raw) / sd_raw

    P = expand_poly2_features(Z)
    mu_poly = np.mean(P, axis=0)
    sd_poly = np.std(P, axis=0)
    sd_poly = np.where(sd_poly > 1e-12, sd_poly, 1.0)
    P -= mu_poly
    P /= sd_poly

    n, D = P.shape
    y_f = y.astype(np.float64)
    sw = sample_weights.astype(np.float64)
    sw_sum = max(1.0, float(np.sum(sw)))

    beta0 = 0.0
    w = np.zeros(D, dtype=np.float64)
    reg_diag = np.full(D, reg, dtype=np.float64)

    def _obj(b0: float, wv: np.ndarray) -> tuple[float, np.ndarray]:
        z_v = b0 + P @ wv
        nll = float(np.sum(sw * (np.logaddexp(0.0, z_v) - y_f * z_v)))
        return nll + 0.5 * reg * float(np.dot(wv, wv)), z_v

    cur_obj, z = _obj(beta0, w)
    converged = False
    n_iters = 0
    grad_inf = float("inf")
    grad_rel = float("inf")

    for it in range(1, max_iter + 1):
        n_iters = it
        p = _sigmoid(z)
        r = sw * (p - y_f)
        g0 = float(np.sum(r))
        gw = P.T @ r + reg * w
        grad = np.empty(D + 1, dtype=np.float64)
        grad[0] = g0
        grad[1:] = gw
        grad_inf = float(np.max(np.abs(grad)))
        grad_rel = grad_inf / sw_sum

        w_diag = sw * np.maximum(p * (1.0 - p), 1e-9)
        H = np.zeros((D + 1, D + 1), dtype=np.float64)
        H[0, 0] = float(np.sum(w_diag)) + 1e-9
        h0w = P.T @ w_diag
        H[0, 1:] = h0w
        H[1:, 0] = h0w
        H_ww = np.zeros((D, D), dtype=np.float64)
        for c0 in range(0, n, chunk_rows):
            c1 = min(n, c0 + chunk_rows)
            Pc = P[c0:c1]
            wc = w_diag[c0:c1]
            H_ww += (Pc * wc[:, None]).T @ Pc
        H_ww[np.arange(D), np.arange(D)] += reg_diag
        H[1:, 1:] = H_ww

        try:
            step = np.linalg.solve(H, grad)
        except np.linalg.LinAlgError:
            step = np.linalg.lstsq(H, grad, rcond=None)[0]

        g_dot_s = float(np.dot(grad, step))
        alpha = 1.0
        new_b0 = beta0 - step[0]
        new_w = w - step[1:]
        new_obj, new_z = _obj(new_b0, new_w)
        obj_tol = 1e-12 * max(1.0, abs(cur_obj))
        while new_obj > cur_obj - 1e-4 * alpha * max(g_dot_s, 0.0) + obj_tol and alpha > 1e-10:
            alpha *= 0.5
            new_b0 = beta0 - alpha * step[0]
            new_w = w - alpha * step[1:]
            new_obj, new_z = _obj(new_b0, new_w)

        max_step = float(alpha * np.max(np.abs(step)))
        beta0 = new_b0
        w = new_w
        cur_obj = new_obj
        z = new_z

        p_new = _sigmoid(z)
        r_new = sw * (p_new - y_f)
        grad_inf = max(abs(float(np.sum(r_new))), float(np.max(np.abs(P.T @ r_new + reg * w))))
        grad_rel = grad_inf / sw_sum
        if max_step < tol and grad_rel < tol:
            converged = True
            break

    return {
        "mu_raw": mu_raw,
        "sd_raw": sd_raw,
        "mu_poly": mu_poly,
        "sd_poly": sd_poly,
        "beta0": float(beta0),
        "w": w,
        "n_linear": int(X.shape[1]),
        "n_poly2": int(D),
        "n_iters": int(n_iters),
        "converged": bool(converged),
        "grad_inf": float(grad_inf),
        "grad_rel": float(grad_rel),
    }


def predict_poly2_logreg(model: dict[str, Any], X: np.ndarray) -> np.ndarray:
    if len(X) == 0:
        return np.empty(0, dtype=np.float64)
    Z = (X - model["mu_raw"]) / model["sd_raw"]
    P = expand_poly2_features(Z)
    P -= model["mu_poly"]
    P /= model["sd_poly"]
    return _sigmoid(model["beta0"] + P @ model["w"])


# ---------------------------------------------------------------------------
# L2-Regularized Weighted Logistic Regression (Exact Newton-IRLS)
# ---------------------------------------------------------------------------
def fit_logreg_irls(
    X: np.ndarray,
    y: np.ndarray,
    sample_weights: np.ndarray,
    reg: float = L2_REG,
    max_iter: int = IRLS_MAX_ITER,
    tol: float = IRLS_TOL,
) -> dict[str, Any]:
    """Fit L2-regularized logistic regression via safeguarded Newton-IRLS.

    Features are standardized strictly on the training fold. Intercept is unpenalized.
    Uses exact unclipped log-loss objective, overflow-safe sigmoid, Armijo backtracking,
    and relative gradient-norm convergence verification (raises RuntimeError on stall).
    """
    n, d = X.shape
    mu = np.mean(X, axis=0)
    sd = np.std(X, axis=0)
    sd = np.where(sd > 1e-12, sd, 1.0)
    Xs = (X - mu) / sd

    Xa = np.empty((n, d + 1), dtype=np.float64)
    Xa[:, 0] = 1.0
    Xa[:, 1:] = Xs

    reg_vec = np.empty(d + 1, dtype=np.float64)
    reg_vec[0] = 0.0
    reg_vec[1:] = reg

    beta = np.zeros(d + 1, dtype=np.float64)
    y_f = y.astype(np.float64)
    sw = sample_weights.astype(np.float64)
    sw_sum = max(1.0, float(np.sum(sw)))

    def _obj(b: np.ndarray) -> tuple[float, np.ndarray]:
        z_v = Xa @ b
        nll = float(np.sum(sw * (np.logaddexp(0.0, z_v) - y_f * z_v)))
        return nll + 0.5 * reg * float(np.dot(b[1:], b[1:])), z_v

    cur_obj, z = _obj(beta)
    converged = False
    n_iters = 0
    grad_inf = float("inf")
    grad_rel = float("inf")

    for it in range(1, max_iter + 1):
        n_iters = it
        p = _sigmoid(z)
        grad = Xa.T @ (sw * (p - y_f)) + reg_vec * beta
        grad_inf = float(np.max(np.abs(grad)))
        grad_rel = grad_inf / sw_sum

        w_diag = sw * np.maximum(p * (1.0 - p), 1e-9)
        H = (Xa * w_diag[:, None]).T @ Xa
        H[np.arange(d + 1), np.arange(d + 1)] += reg_vec
        H[0, 0] += 1e-9
        try:
            step = np.linalg.solve(H, grad)
        except np.linalg.LinAlgError:
            step = np.linalg.lstsq(H, grad, rcond=None)[0]

        g_dot_s = float(np.dot(grad, step))
        alpha = 1.0
        new_beta = beta - step
        new_obj, new_z = _obj(new_beta)
        obj_tol = 1e-12 * max(1.0, abs(cur_obj))
        while new_obj > cur_obj - 1e-4 * alpha * max(g_dot_s, 0.0) + obj_tol and alpha > 1e-10:
            alpha *= 0.5
            new_beta = beta - alpha * step
            new_obj, new_z = _obj(new_beta)

        max_step = float(alpha * np.max(np.abs(step)))
        beta = new_beta
        cur_obj = new_obj
        z = new_z

        p_new = _sigmoid(z)
        grad_new = Xa.T @ (sw * (p_new - y_f)) + reg_vec * beta
        grad_inf = float(np.max(np.abs(grad_new)))
        grad_rel = grad_inf / sw_sum
        if max_step < tol and grad_rel < tol:
            converged = True
            break

    if not converged:
        raise RuntimeError(
            f"Linear Newton-IRLS failed to converge after {n_iters} iters "
            f"(grad_inf={grad_inf:.3e}, grad_rel={grad_rel:.3e})"
        )

    return {
        "mu": mu,
        "sd": sd,
        "beta": beta,
        "n_iters": int(n_iters),
        "converged": bool(converged),
        "grad_inf": float(grad_inf),
        "grad_rel": float(grad_rel),
    }


def predict_logreg(model: dict[str, Any], X: np.ndarray) -> np.ndarray:
    if len(X) == 0:
        return np.empty(0, dtype=np.float64)
    Xs = (X - model["mu"]) / model["sd"]
    return _sigmoid(model["beta"][0] + Xs @ model["beta"][1:])


def build_balanced_date_weights(
    dates_per_pair: list[str],
    y: np.ndarray,
    scale_to_n_samples: bool = True,
) -> np.ndarray:
    """Equal total weight per training date and equal class weight (0.5/n_same, 0.5/n_diff)
    within each training date."""
    n = len(y)
    by_d_same: Counter[str] = Counter()
    by_d_diff: Counter[str] = Counter()
    for d, yi in zip(dates_per_pair, y):
        if yi == 1:
            by_d_same[d] += 1
        else:
            by_d_diff[d] += 1
    w = np.empty(n, dtype=np.float64)
    for idx, (d, yi) in enumerate(zip(dates_per_pair, y)):
        if yi == 1:
            w[idx] = 0.5 / float(by_d_same[d])
        else:
            w[idx] = 0.5 / float(by_d_diff[d])
    if scale_to_n_samples and n > 0:
        w *= float(n) / float(np.sum(w))
    return w


# ---------------------------------------------------------------------------
# Metrics: BER, exact tie-averaged ROC-AUC, Balanced Brier, Balanced Log-Loss,
# Whole-date inference (95% Student-t CI, exact/MC sign-flip p_date, leverage)
# ---------------------------------------------------------------------------
def compute_binary_metrics(y_true: np.ndarray, prob: np.ndarray) -> dict[str, float]:
    m1 = y_true == 1
    m0 = y_true == 0
    n1 = int(np.sum(m1))
    n0 = int(np.sum(m0))
    if n1 == 0 or n0 == 0:
        raise ValueError(f"Both classes required for balanced metrics (n1={n1}, n0={n0})")

    pred = prob >= 0.5
    fpr = float(np.mean(pred[m0]))
    fnr = float(np.mean(~pred[m1]))
    ber = 0.5 * (fpr + fnr)

    ranks = stats.rankdata(prob, method="average")
    auc = float((np.sum(ranks[m1]) - n1 * (n1 + 1) / 2.0) / (n1 * n0))

    brier = 0.5 * (
        float(np.mean((prob[m1] - 1.0) ** 2)) + float(np.mean(prob[m0] ** 2))
    )
    pc = np.clip(prob, 1e-6, 1.0 - 1e-6)
    logloss = 0.5 * (
        float(np.mean(-np.log(pc[m1]))) + float(np.mean(-np.log(1.0 - pc[m0])))
    )
    return {
        "ber": ber,
        "fpr": fpr,
        "fnr": fnr,
        "auc": auc,
        "brier": brier,
        "logloss": logloss,
        "n_same": n1,
        "n_diff": n0,
    }


def date_sign_flip_p(vals: np.ndarray) -> tuple[float, str]:
    n = len(vals)
    if n == 0:
        return 1.0, "empty"
    obs = abs(float(np.mean(vals)))
    if n <= 18:
        # Exact enumeration over all 2^n sign vectors using Gray/bitmask chunks
        # Split into 2^(n-1) with s[0]=+1 (by symmetry |sum(s*v)| == |sum(-s*v)|)
        half_n = 1 << (n - 1)
        # Build all binary masks for indices 1..n-1
        v0 = float(vals[0])
        rest = vals[1:]
        sums = np.array([v0], dtype=np.float64)
        for x in rest:
            sums = np.concatenate([sums + x, sums - x])
        means = np.abs(sums) / float(n)
        ge = int(np.sum(means >= obs - 1e-12))
        # Exact two-sided p = (2 * ge) / (2^n) = ge / 2^(n-1)
        return float(ge / float(half_n)), f"exact_2^{n}"
    rng = np.random.default_rng(DATE_FLIP_SEED)
    signs = rng.choice((-1.0, 1.0), size=(K_DATE_FLIPS_MC, n))
    means = np.abs(signs @ vals) / float(n)
    p = float((1 + int(np.sum(means >= obs - 1e-12))) / float(K_DATE_FLIPS_MC + 1))
    return p, f"mc_{K_DATE_FLIPS_MC}_seed{DATE_FLIP_SEED}"


def summarize_date_values(vals: np.ndarray, compute_p: bool = False) -> dict[str, Any]:
    n = len(vals)
    if n == 0:
        return {
            "n_dates": 0,
            "mean": None,
            "sd": None,
            "se": None,
            "ci95": None,
        }
    mean_v = float(np.mean(vals))
    if n >= 2:
        sd_v: float | None = float(np.std(vals, ddof=1))
        se_v: float | None = sd_v / math.sqrt(float(n))
        t_crit = float(stats.t.ppf(0.975, df=n - 1))
        ci95: list[float] | None = [mean_v - t_crit * se_v, mean_v + t_crit * se_v]
        lodo_means = [float(np.mean(np.delete(vals, k))) for k in range(n)]
        sgn = 1.0 if mean_v >= 0.0 else -1.0
        net_sum = abs(float(np.sum(vals)))
        max_lev = float(np.max(vals * sgn) / net_sum) if net_sum > 1e-12 else 1.0
        max_lev_idx = int(np.argmax(vals * sgn))
    else:
        sd_v = None
        se_v = None
        ci95 = None
        lodo_means = [mean_v]
        max_lev = 1.0
        max_lev_idx = 0

    out: dict[str, Any] = {
        "n_dates": n,
        "mean": mean_v,
        "sd": sd_v,
        "se": se_v,
        "ci95": ci95,
        "lodo_min_max": [min(lodo_means), max(lodo_means)],
        "max_leverage": max_lev,
        "max_leverage_idx": max_lev_idx,
    }
    if compute_p:
        p_val, p_method = date_sign_flip_p(vals)
        out["p_date_2sided"] = p_val
        out["p_method"] = p_method
    return out


# ---------------------------------------------------------------------------
# Streaming Tracker Evaluation Metrics (Purity, Completeness, F1, Hungarian,
# ARI, within-track Switch rate, False-split rate)
# ---------------------------------------------------------------------------
def score_streaming_assignment(gt_ids: np.ndarray, pred_ids: np.ndarray) -> dict[str, float]:
    """Score predicted track IDs against ground-truth whale IDs on chronologically sorted overlap clicks."""
    k = len(gt_ids)
    if k == 0:
        raise ValueError("Cannot score empty overlap click array")
    gt_u, gt_inv = np.unique(gt_ids, return_inverse=True)
    pr_u, pr_inv = np.unique(pred_ids, return_inverse=True)
    n_g = len(gt_u)
    n_p = len(pr_u)
    C = np.zeros((n_g, n_p), dtype=np.int64)
    np.add.at(C, (gt_inv, pr_inv), 1)

    purity = float(np.sum(np.max(C, axis=0))) / float(k)
    completeness = float(np.sum(np.max(C, axis=1))) / float(k)
    f1 = (2.0 * purity * completeness / (purity + completeness)) if (purity + completeness) > 0 else 0.0

    r_ind, c_ind = optimize.linear_sum_assignment(-C)
    hungarian_acc = float(C[r_ind, c_ind].sum()) / float(k)

    # Exact Hubert-Arabie Adjusted Rand Index
    def _comb2(arr: np.ndarray) -> np.ndarray:
        return arr * (arr - 1) // 2

    sum_ij = float(np.sum(_comb2(C)))
    sum_a = float(np.sum(_comb2(np.sum(C, axis=1))))
    sum_b = float(np.sum(_comb2(np.sum(C, axis=0))))
    tot_pairs = float(k * (k - 1) // 2)
    if tot_pairs <= 0.0:
        ari = 1.0
    else:
        expected = (sum_a * sum_b) / tot_pairs
        max_idx = 0.5 * (sum_a + sum_b)
        denom = max_idx - expected
        if abs(denom) < 1e-12:
            ari = 1.0 if abs(sum_ij - expected) < 1e-12 else 0.0
        else:
            ari = (sum_ij - expected) / denom

    # Within-track switch rate: consecutive clicks in the SAME predicted track switching true whale ID
    sw_num = 0
    sw_den = 0
    by_pred: dict[int, list[int]] = defaultdict(list)
    for g, p in zip(gt_inv.tolist(), pr_inv.tolist()):
        by_pred[p].append(g)
    for seq in by_pred.values():
        if len(seq) >= 2:
            sw_den += len(seq) - 1
            sw_num += sum(1 for a, b in zip(seq[:-1], seq[1:]) if a != b)
    switch_rate = float(sw_num / sw_den) if sw_den > 0 else 0.0

    # False-split rate: consecutive clicks of the SAME true whale assigned to DIFFERENT predicted tracks
    fs_num = 0
    fs_den = 0
    by_gt: dict[int, list[int]] = defaultdict(list)
    for g, p in zip(gt_inv.tolist(), pr_inv.tolist()):
        by_gt[g].append(p)
    for seq in by_gt.values():
        if len(seq) >= 2:
            fs_den += len(seq) - 1
            fs_num += sum(1 for a, b in zip(seq[:-1], seq[1:]) if a != b)
    false_split_rate = float(fs_num / fs_den) if fs_den > 0 else 0.0

    return {
        "purity": purity,
        "completeness": completeness,
        "f1": f1,
        "hungarian_acc": hungarian_acc,
        "ari": float(ari),
        "switch_rate": switch_rate,
        "false_split_rate": false_split_rate,
        "n_gt_whales": float(n_g),
        "n_pred_tracks": float(n_p),
        "n_overlap_clicks": float(k),
    }


# ---------------------------------------------------------------------------
# Overlap & Eligible Pair Construction from Confirmed SW 3D-DOA Tracks
# ---------------------------------------------------------------------------
def ang_dist_deg_vec(u1: np.ndarray, u2: np.ndarray) -> np.ndarray:
    dots = np.clip(np.sum(u1 * u2, axis=-1), -1.0, 1.0)
    return np.degrees(np.arccos(dots))


def az_diff_deg_vec(a1: np.ndarray, a2: np.ndarray) -> np.ndarray:
    return np.abs((a1 - a2 + 180.0) % 360.0 - 180.0)


def build_file_attribution_bundle(
    date_utc: str,
    site: str,
    deployment: str,
    amar: str,
    filename: str,
    sw_tracks: list[dict[str, Any]],
    mp_pairs: set[tuple[int, int]],
    x_raw0: np.ndarray,
    x_bp0: np.ndarray,
    env0: np.ndarray,
    raw_trig_ts: np.ndarray,
) -> dict[str, Any]:
    """Assemble all_sw clicks, mono Ch1 features, causal trackers, overlap window,
    and eligible ordered pairs for one file."""
    # Flatten all confirmed SW direct-path clicks and compute local within-whale ICI
    rows: list[dict[str, Any]] = []
    for wid, tr in enumerate(sw_tracks):
        ts_w = np.asarray(tr["ts"], dtype=np.float64)
        us_w = np.asarray(tr["us"], dtype=np.float64)
        az_w = np.asarray(tr["azs"], dtype=np.float64)
        el_w = np.asarray(tr["els"], dtype=np.float64)
        snr_w = np.asarray(tr["snrs"], dtype=np.float64)
        sidx_w = np.asarray(tr["sample_idxs"], dtype=np.int64)
        nw = len(ts_w)
        for pos in range(nw):
            dt_prev = float(ts_w[pos] - ts_w[pos - 1]) if pos > 0 else float("inf")
            dt_next = float(ts_w[pos + 1] - ts_w[pos]) if pos + 1 < nw else float("inf")
            rows.append({
                "t_s": float(ts_w[pos]),
                "sample_idx": int(sidx_w[pos]),
                "u": us_w[pos],
                "az_deg": float(az_w[pos]),
                "el_deg": float(el_w[pos]),
                "min_snr_db": float(snr_w[pos]),
                "whale_id": wid,
                "local_ici_min_s": min(dt_prev, dt_next),
                "local_ici_prev_s": dt_prev,
            })

    rows.sort(key=lambda r: (r["t_s"], r["sample_idx"], r["whale_id"]))
    n_sw = len(rows)
    if n_sw == 0:
        return {
            "date": date_utc,
            "site": site,
            "deployment": deployment,
            "amar": amar,
            "filename": filename,
            "n_sw_tracks": len(sw_tracks),
            "n_sw_clicks": 0,
            "n_overlap_clicks": 0,
            "n_pairs": 0,
            "n_same": 0,
            "n_diff": 0,
            "exclusions": {"diff_multipath": 0, "diff_sep_lt_15deg": 0},
            "streaming": {},
            "pairs": None,
        }

    all_ts = np.array([r["t_s"] for r in rows], dtype=np.float64)
    all_sidx = np.array([r["sample_idx"] for r in rows], dtype=np.int64)
    all_u = np.array([r["u"] for r in rows], dtype=np.float64)
    all_az = np.array([r["az_deg"] for r in rows], dtype=np.float64)
    all_el = np.array([r["el_deg"] for r in rows], dtype=np.float64)
    all_snr = np.array([r["min_snr_db"] for r in rows], dtype=np.float64)
    all_wid = np.array([r["whale_id"] for r in rows], dtype=np.int64)
    all_ici_min = np.array([r["local_ici_min_s"] for r in rows], dtype=np.float64)

    # Extract click-level mono Ch1 features across ALL sw clicks (zero overlap leakage)
    click_feats = extract_click_ch1_features(all_sidx, x_raw0, x_bp0, env0)

    # Run all 4 causal streaming trackers over full all_sw stream from t = 0
    stream_tr_ids: dict[str, np.ndarray] = {}
    ici_err_sw = np.full(n_sw, 0.5, dtype=np.float64)
    for mode in TRACKER_MODES:
        tids, ierrs = run_streaming_tracker(
            all_ts,
            mode=mode,
            amp_pk_db=click_feats["amp_pk_db"],
            spec_bp=click_feats["spec_bp"],
        )
        stream_tr_ids[mode] = tids
        if mode == "ICI":
            ici_err_sw = ierrs

    # Also run causal ICI-only tracker on raw mono-Ch1 >= 8 dB trigger stream for Control 3 sensitivity
    raw_ts_sorted = np.sort(np.asarray(raw_trig_ts, dtype=np.float64))
    if len(raw_ts_sorted) == 0:
        raise RuntimeError(
            f"Empty raw mono-Ch1 trigger stream for {filename} despite {n_sw} confirmed SW clicks"
        )
    raw_ici_tr, raw_ici_err = run_streaming_tracker(raw_ts_sorted, mode="ICI")
    # Map each all_sw click to its exact timestamp index in raw_ts_sorted
    pos_raw = np.searchsorted(raw_ts_sorted, all_ts)
    pos_raw = np.clip(pos_raw, 0, len(raw_ts_sorted) - 1)
    left_raw = np.maximum(pos_raw - 1, 0)
    d_cur = np.abs(raw_ts_sorted[pos_raw] - all_ts)
    d_left = np.abs(raw_ts_sorted[left_raw] - all_ts)
    sw_to_raw_idx = np.where(d_left < d_cur, left_raw, pos_raw)
    max_align_err = float(np.max(np.abs(raw_ts_sorted[sw_to_raw_idx] - all_ts)))
    if max_align_err >= 0.5 / float(FS):
        raise RuntimeError(
            f"Raw mono-Ch1 trigger alignment mismatch on {filename}: "
            f"max_align_err={max_align_err:.6f}s (>= {0.5 / float(FS):.6f}s)"
        )

    # Identify active multi-whale overlap clicks (both >= 15 deg primary & >= 25 deg strict)
    is_overlap_15 = np.zeros(n_sw, dtype=bool)
    is_overlap_25 = np.zeros(n_sw, dtype=bool)
    if len(sw_tracks) >= 2:
        for i in range(n_sw):
            t_c = all_ts[i]
            lo = int(np.searchsorted(all_ts, t_c - OVERLAP_WINDOW_S, side="left"))
            hi = int(np.searchsorted(all_ts, t_c + OVERLAP_WINDOW_S, side="right"))
            w_c = int(all_wid[i])
            u_c = all_u[i]
            for j in range(lo, hi):
                w_o = int(all_wid[j])
                if w_o == w_c or (w_c, w_o) in mp_pairs:
                    continue
                dot = max(-1.0, min(1.0, float(np.dot(u_c, all_u[j]))))
                ang = math.degrees(math.acos(dot))
                if ang >= MIN_SEP_DEG:
                    is_overlap_15[i] = True
                    if ang >= STRICT_SEP_DEG:
                        is_overlap_25[i] = True
                        break

    ov_idxs = np.flatnonzero(is_overlap_15)
    n_ov = len(ov_idxs)

    # Score streaming trackers strictly on overlap clicks
    streaming_scores: dict[str, dict[str, float]] = {}
    if n_ov > 0:
        gt_ov = all_wid[ov_idxs]
        for mode in TRACKER_MODES:
            streaming_scores[mode] = score_streaming_assignment(gt_ov, stream_tr_ids[mode][ov_idxs])

    # Build eligible ordered click pairs (i, j) within overlap clicks with dt in [0.05, 2.50] s
    excl = {"diff_multipath": 0, "diff_sep_lt_15deg": 0}
    pi_list: list[int] = []
    pj_list: list[int] = []
    y_list: list[int] = []
    sep_list: list[float] = []
    ov_i_local: list[int] = []
    ov_j_local: list[int] = []

    if n_ov >= 2:
        ov_ts = all_ts[ov_idxs]
        ov_wid = all_wid[ov_idxs]
        ov_u = all_u[ov_idxs]
        for a in range(n_ov):
            ta = ov_ts[a]
            wa = int(ov_wid[a])
            ua = ov_u[a]
            lo = int(np.searchsorted(ov_ts, ta + PAIR_DT_MIN_S - 1e-12, side="left"))
            hi = int(np.searchsorted(ov_ts, ta + PAIR_DT_MAX_S + 1e-12, side="right"))
            for b in range(max(a + 1, lo), hi):
                dt = float(ov_ts[b] - ta)
                if dt < PAIR_DT_MIN_S - 1e-12 or dt > PAIR_DT_MAX_S + 1e-12:
                    continue
                wb = int(ov_wid[b])
                dot = max(-1.0, min(1.0, float(np.dot(ua, ov_u[b]))))
                ang = math.degrees(math.acos(dot))
                if wa == wb:
                    pi_list.append(int(ov_idxs[a]))
                    pj_list.append(int(ov_idxs[b]))
                    ov_i_local.append(a)
                    ov_j_local.append(b)
                    y_list.append(1)
                    sep_list.append(ang)
                else:
                    if (wa, wb) in mp_pairs:
                        excl["diff_multipath"] += 1
                    elif ang < MIN_SEP_DEG:
                        excl["diff_sep_lt_15deg"] += 1
                    else:
                        pi_list.append(int(ov_idxs[a]))
                        pj_list.append(int(ov_idxs[b]))
                        ov_i_local.append(a)
                        ov_j_local.append(b)
                        y_list.append(0)
                        sep_list.append(ang)

    n_pairs = len(y_list)
    if n_pairs == 0:
        return {
            "date": date_utc,
            "site": site,
            "deployment": deployment,
            "amar": amar,
            "filename": filename,
            "n_sw_tracks": len(sw_tracks),
            "n_sw_clicks": n_sw,
            "n_overlap_clicks": n_ov,
            "n_pairs": 0,
            "n_same": 0,
            "n_diff": 0,
            "exclusions": excl,
            "streaming": streaming_scores,
            "pairs": None,
        }

    pi_arr = np.asarray(pi_list, dtype=np.int64)
    pj_arr = np.asarray(pj_list, dtype=np.int64)
    y_arr = np.asarray(y_list, dtype=np.int64)
    sep_arr = np.asarray(sep_list, dtype=np.float64)
    ov_i_arr = np.asarray(ov_i_local, dtype=np.int64)
    ov_j_arr = np.asarray(ov_j_local, dtype=np.int64)

    ti_arr = all_ts[pi_arr]
    tj_arr = all_ts[pj_arr]

    feat_blocks = compute_pair_feature_blocks(
        click_feats=click_feats,
        pi=pi_arr,
        pj=pj_arr,
        stream_ts=all_ts,
        ici_tr_stream=stream_tr_ids["ICI"],
        ici_err_stream=ici_err_sw,
        si=pi_arr,
        sj=pj_arr,
        ti=ti_arr,
        tj=tj_arr,
    )

    # Raw mono-Ch1 >= 8 dB stream sensitivity M_ICI features
    raw_si = sw_to_raw_idx[pi_arr]
    raw_sj = sw_to_raw_idx[pj_arr]
    x_ici_raw = compute_m_ici_features(
        stream_ts=raw_ts_sorted,
        ti=ti_arr,
        tj=tj_arr,
        ici_tr_stream=raw_ici_tr,
        ici_err_stream=raw_ici_err,
        si=raw_si,
        sj=raw_sj,
    )
    feat_blocks["M_ICI_RAW"] = x_ici_raw
    feat_blocks["M_ICI_AMP_RAW"] = np.hstack([x_ici_raw, feat_blocks["M_AMP"]])
    feat_blocks["M_ALL_RAW"] = np.hstack(
        [x_ici_raw, feat_blocks["M_AMP"], feat_blocks["M_SPEC"], feat_blocks["M_IPI_16K"]]
    )

    # Sensitivity masks per pair
    min_pair_snr = np.minimum(all_snr[pi_arr], all_snr[pj_arr])
    no_buzz_mask = (all_ici_min[pi_arr] >= 0.20) & (all_ici_min[pj_arr] >= 0.20)
    amp_matched_mask = feat_blocks["M_AMP"][:, 0] <= 2.0
    del_abs = np.abs(all_el[pj_arr] - all_el[pi_arr])
    daz_abs = az_diff_deg_vec(all_az[pi_arr], all_az[pj_arr])
    same_el_mask = (del_abs < 2.0) & ((y_arr == 1) | (daz_abs >= 20.0))
    sep25_mask = (
        is_overlap_25[pi_arr]
        & is_overlap_25[pj_arr]
        & ((y_arr == 1) | (sep_arr >= STRICT_SEP_DEG))
    )

    n_same = int(np.sum(y_arr == 1))
    n_diff = int(np.sum(y_arr == 0))

    return {
        "date": date_utc,
        "site": site,
        "deployment": deployment,
        "amar": amar,
        "filename": filename,
        "n_sw_tracks": len(sw_tracks),
        "n_sw_clicks": n_sw,
        "n_overlap_clicks": n_ov,
        "n_pairs": n_pairs,
        "n_same": n_same,
        "n_diff": n_diff,
        "exclusions": excl,
        "streaming": streaming_scores,
        "pairs": {
            "y": y_arr,
            "features": feat_blocks,
            "ov_wid": all_wid[ov_idxs].copy(),
            "ov_ts": all_ts[ov_idxs].copy(),
            "ov_sidx": all_sidx[ov_idxs].copy(),
            "ov_el": all_el[ov_idxs].copy(),
            "ov_i": ov_i_arr,
            "ov_j": ov_j_arr,
            "del_abs": del_abs,
            "min_snr_db": min_pair_snr,
            "no_buzz": no_buzz_mask,
            "amp_matched": amp_matched_mask,
            "same_el": same_el_mask,
            "sep25": sep25_mask,
        },
    }


# ---------------------------------------------------------------------------
# LODO Scoring, Permutation Null, Sensitivities, and Control 1 Superposition
# ---------------------------------------------------------------------------
def run_lodo_models(
    date_bundles: dict[str, list[dict[str, Any]]],
    eligible_dates: list[str],
    model_names: tuple[str, ...],
    scale_to_n_samples: bool = True,
) -> dict[str, Any]:
    """Run strict leave-one-date-out Newton-IRLS logistic regression for each model."""
    # Pre-concatenate features & labels per date
    y_by_date: dict[str, np.ndarray] = {}
    X_by_date: dict[str, dict[str, np.ndarray]] = {m: {} for m in model_names}
    for d in eligible_dates:
        f_list = [fb for fb in date_bundles[d] if fb["pairs"] is not None]
        y_by_date[d] = np.concatenate([fb["pairs"]["y"] for fb in f_list])
        for m in model_names:
            X_by_date[m][d] = np.vstack([fb["pairs"]["features"][m] for fb in f_list])

    probs_by_date: dict[str, dict[str, np.ndarray]] = {m: {} for m in model_names}
    metrics_by_date: dict[str, dict[str, dict[str, float]]] = {m: {} for m in model_names}
    fit_stats: dict[str, dict[str, Any]] = {
        m: {"n_converged_folds": 0, "max_iters": 0, "max_grad_rel": 0.0}
        for m in model_names
    }

    for d_test in eligible_dates:
        train_dates = [d for d in eligible_dates if d != d_test]
        y_tr = np.concatenate([y_by_date[d] for d in train_dates])
        d_tr_labels: list[str] = []
        for d in train_dates:
            d_tr_labels.extend([d] * len(y_by_date[d]))
        sw_tr = build_balanced_date_weights(
            d_tr_labels, y_tr, scale_to_n_samples=scale_to_n_samples
        )
        y_te = y_by_date[d_test]
        for m in model_names:
            X_tr = np.vstack([X_by_date[m][d] for d in train_dates])
            X_te = X_by_date[m][d_test]
            clf = fit_logreg_irls(X_tr, y_tr, sw_tr, reg=L2_REG)
            fs = fit_stats[m]
            fs["n_converged_folds"] += int(bool(clf["converged"]))
            fs["max_iters"] = max(fs["max_iters"], int(clf["n_iters"]))
            fs["max_grad_rel"] = max(fs["max_grad_rel"], float(clf["grad_rel"]))
            p_te = predict_logreg(clf, X_te)
            probs_by_date[m][d_test] = p_te
            metrics_by_date[m][d_test] = compute_binary_metrics(y_te, p_te)

    return {
        "y_by_date": y_by_date,
        "probs_by_date": probs_by_date,
        "metrics_by_date": metrics_by_date,
        "fit_stats": fit_stats,
    }


def evaluate_subset_on_probs(
    date_bundles: dict[str, list[dict[str, Any]]],
    eligible_dates: list[str],
    probs_by_date: dict[str, dict[str, np.ndarray]],
    mask_key: str,
    model_names: tuple[str, ...] = MODEL_NAMES,
    snr_thresh: float | None = None,
    min_per_class: int = 1,
) -> dict[str, Any]:
    """Evaluate fixed out-of-sample LODO probabilities on a sensitivity subset."""
    per_date_bers: dict[str, list[float]] = {m: [] for m in model_names}
    per_date_aucs: dict[str, list[float]] = {m: [] for m in model_names}
    used_dates: list[str] = []
    tot_same = 0
    tot_diff = 0

    for d in eligible_dates:
        f_list = [fb for fb in date_bundles[d] if fb["pairs"] is not None]
        y_d = np.concatenate([fb["pairs"]["y"] for fb in f_list])
        if snr_thresh is not None:
            mask = np.concatenate([fb["pairs"]["min_snr_db"] >= snr_thresh for fb in f_list])
        else:
            mask = np.concatenate([fb["pairs"][mask_key] for fb in f_list])
        y_sub = y_d[mask]
        n1 = int(np.sum(y_sub == 1))
        n0 = int(np.sum(y_sub == 0))
        if n1 < min_per_class or n0 < min_per_class:
            continue
        used_dates.append(d)
        tot_same += n1
        tot_diff += n0
        for m in model_names:
            p_sub = probs_by_date[m][d][mask]
            met = compute_binary_metrics(y_sub, p_sub)
            per_date_bers[m].append(met["ber"])
            per_date_aucs[m].append(met["auc"])

    models_out: dict[str, Any] = {}
    for m in model_names:
        models_out[m] = {
            "ber": summarize_date_values(np.asarray(per_date_bers[m], dtype=np.float64)),
            "auc": summarize_date_values(np.asarray(per_date_aucs[m], dtype=np.float64)),
        }

    dber_amp = np.asarray(per_date_bers["M_ICI"], dtype=np.float64) - np.asarray(
        per_date_bers["M_ICI_AMP"], dtype=np.float64
    )
    dber_spec = np.asarray(per_date_bers["M_ICI_AMP"], dtype=np.float64) - np.asarray(
        per_date_bers["M_ALL"], dtype=np.float64
    )
    return {
        "n_dates": len(used_dates),
        "dates": used_dates,
        "n_pairs": tot_same + tot_diff,
        "n_same": tot_same,
        "n_diff": tot_diff,
        "models": models_out,
        "delta_ber_amp": summarize_date_values(dber_amp, compute_p=True),
        "delta_ber_spec": summarize_date_values(dber_spec, compute_p=True),
    }


def run_within_date_permutation_null(
    date_bundles: dict[str, list[dict[str, Any]]],
    eligible_dates: list[str],
    probs_by_date: dict[str, dict[str, np.ndarray]],
    model_names: tuple[str, ...] = MODEL_NAMES,
    k_perm: int = K_PERM_NULL,
    seed: int = PERM_NULL_SEED,
) -> dict[str, Any]:
    """Control 4: Within-file overlap-click whale-ID permutation null (K=999, seed=42).

    Permutes whale IDs across overlap clicks inside each file `f`, recomputes exact
    pair labels on the fixed pair graph while holding fixed out-of-sample LODO
    predicted labels, computes BER_perm(f) per file, takes pair-weighted mean across
    files within each multi-file date (identical to within-date on 1-file eval dates),
    then averages equally across eligible dates.
    """
    rng = np.random.default_rng(seed)
    n_models = len(model_names)
    n_dates = len(eligible_dates)

    # Shape (n_dates, n_models, k_perm)
    date_null_bers = np.full((n_dates, n_models, k_perm), np.nan, dtype=np.float64)

    for di, d in enumerate(eligible_dates):
        f_list = [fb for fb in date_bundles[d] if fb["pairs"] is not None]
        # Split date-level concatenated probs back per file
        offsets = [0]
        for fb in f_list:
            offsets.append(offsets[-1] + fb["n_pairs"])

        num_acc = np.zeros((n_models, k_perm), dtype=np.float64)
        den_acc = np.zeros((n_models, k_perm), dtype=np.float64)

        for fi, fb in enumerate(f_list):
            p0, p1 = offsets[fi], offsets[fi + 1]
            p_cnt = fb["n_pairs"]
            ov_wid = fb["pairs"]["ov_wid"]
            ov_i = fb["pairs"]["ov_i"]
            ov_j = fb["pairs"]["ov_j"]

            pred_mat = np.vstack(
                [(probs_by_date[m][d][p0:p1] >= 0.5).astype(np.float64) for m in model_names]
            )  # (n_models, p_cnt)
            sum_pred = np.sum(pred_mat, axis=1)  # (n_models,)

            # Process permutations in chunks for speed & low memory
            chunk = 100
            for c0 in range(0, k_perm, chunk):
                c1 = min(k_perm, c0 + chunk)
                bsz = c1 - c0
                Y_b = np.empty((p_cnt, bsz), dtype=np.float64)
                for b in range(bsz):
                    wp = rng.permutation(ov_wid)
                    Y_b[:, b] = (wp[ov_i] == wp[ov_j]).astype(np.float64)
                n1 = np.sum(Y_b, axis=0)  # (bsz,)
                n0 = float(p_cnt) - n1
                valid_b = (n1 > 0.0) & (n0 > 0.0)
                if not np.any(valid_b):
                    continue
                TP = pred_mat @ Y_b[:, valid_b]  # (n_models, n_valid)
                FP = sum_pred[:, None] - TP
                FN = n1[None, valid_b] - TP
                ber_b = 0.5 * (FP / n0[None, valid_b] + FN / n1[None, valid_b])
                cols = np.flatnonzero(valid_b) + c0
                num_acc[:, cols] += float(p_cnt) * ber_b
                den_acc[:, cols] += float(p_cnt)

        valid_d = den_acc > 0.0
        date_null_bers[di] = np.where(valid_d, num_acc / np.where(valid_d, den_acc, 1.0), 0.5)

    # Equal-date average across eligible dates: (n_models, k_perm)
    cohort_null_ber = np.mean(date_null_bers, axis=0)
    idx_ici = model_names.index("M_ICI")
    idx_ici_amp = model_names.index("M_ICI_AMP")
    idx_all = model_names.index("M_ALL")
    null_dber_amp = cohort_null_ber[idx_ici] - cohort_null_ber[idx_ici_amp]
    null_dber_spec = cohort_null_ber[idx_ici_amp] - cohort_null_ber[idx_all]

    per_model: dict[str, Any] = {}
    for mi, m in enumerate(model_names):
        arr = cohort_null_ber[mi]
        per_model[m] = {
            "mean": float(np.mean(arr)),
            "sd": float(np.std(arr, ddof=1)),
            "p025": float(np.percentile(arr, 2.5)),
            "p975": float(np.percentile(arr, 97.5)),
            "abs_dev_from_050": abs(float(np.mean(arr)) - 0.5),
        }

    null_cal_ok = (
        per_model["M_ICI"]["abs_dev_from_050"] <= 0.02
        and per_model["M_ICI_AMP"]["abs_dev_from_050"] <= 0.02
    )

    return {
        "k_perm": k_perm,
        "seed": seed,
        "models": per_model,
        "delta_ber_amp": {
            "mean": float(np.mean(null_dber_amp)),
            "sd": float(np.std(null_dber_amp, ddof=1)),
            "p025": float(np.percentile(null_dber_amp, 2.5)),
            "p975": float(np.percentile(null_dber_amp, 97.5)),
        },
        "delta_ber_spec": {
            "mean": float(np.mean(null_dber_spec)),
            "sd": float(np.std(null_dber_spec, ddof=1)),
            "p025": float(np.percentile(null_dber_spec, 2.5)),
            "p975": float(np.percentile(null_dber_spec, 97.5)),
        },
        "null_calibration_passed": null_cal_ok,
    }


# ---------------------------------------------------------------------------
# Control 1: Synthetic Zero-Circularity Cross-Date Same-Deployment Superposition
# ---------------------------------------------------------------------------
def _build_crossfaded_noise_bed(blocks: list[np.ndarray], n_samples: int) -> np.ndarray:
    """Tile quietest 2.0 s blocks with 100 ms (1600-sample) linear cross-fade."""
    fade_len = int(round(0.100 * FS))  # 1600 samples
    blen = len(blocks[0])
    step = blen - fade_len
    if step <= 0:
        raise ValueError("Noise block shorter than cross-fade window")
    out = np.zeros(n_samples + blen, dtype=np.float64)
    fade_in = np.linspace(0.0, 1.0, fade_len, dtype=np.float64)
    fade_out = 1.0 - fade_in

    pos = 0
    b_idx = 0
    first = True
    while pos < n_samples:
        blk = blocks[b_idx % len(blocks)].astype(np.float64)
        blk = blk - float(np.mean(blk))
        if first:
            out[pos : pos + blen] = blk
            first = False
        else:
            out[pos : pos + fade_len] = out[pos : pos + fade_len] * fade_out + blk[:fade_len] * fade_in
            out[pos + fade_len : pos + blen] = blk[fade_len:]
        pos += step
        b_idx += 1
    return out[:n_samples]


def run_synthetic_cross_date_control(
    file_records: list[dict[str, Any]],
    date_bundles: dict[str, list[dict[str, Any]]],
    eligible_dates: list[str],
    scale_to_n_samples: bool = True,
) -> dict[str, Any]:
    """Control 1: Synthetic zero-circularity cross-date same-deployment superposition.

    Selects one donor SW track per UTC date (largest count of isolated high-SNR clicks
    with min_snr_db >= 12 dB and no other coherent 4-ch click within ±20 ms, >= 80 clicks),
    pairs consecutive donor dates within each physical deployment (amar384/705/509/679)
    without reuse, superposes ±16 ms (512-sample) Tukey(alpha=0.375) real Ch1 click
    snippets onto a shared real quiet ambient noise bed from Donor A's file, and scores
    in BOTH `natural_snr` and `equalized_snr` using strictly out-of-sample LODO models
    trained on real dates not in {Date A, Date B}.
    """
    # Step 1: Select best donor track per (amar, date_utc)
    best_donor_by_date: dict[tuple[str, str], dict[str, Any]] = {}
    for rec in file_records:
        coh_ts = np.sort(np.asarray(rec["coh_ts"], dtype=np.float64))
        n_samp = len(rec["x_raw0"])
        for wid, tr in enumerate(rec["sw_tracks"]):
            ts_w = np.asarray(tr["ts"], dtype=np.float64)
            sidx_w = np.asarray(tr["sample_idxs"], dtype=np.int64)
            snr_w = np.asarray(tr["snrs"], dtype=np.float64)
            iso_idxs: list[int] = []
            for k in range(len(ts_w)):
                if snr_w[k] < 12.0:
                    continue
                si = int(sidx_w[k])
                if si < 256 or si + 256 > n_samp:
                    continue
                t_c = float(ts_w[k])
                # Check no OTHER coherent 4-ch click within ±20 ms
                lo = int(np.searchsorted(coh_ts, t_c - 0.020, side="left"))
                hi = int(np.searchsorted(coh_ts, t_c + 0.020, side="right"))
                # Count coherent clicks strictly other than this click (|t - t_c| > 1e-4)
                n_other = 0
                for q in range(lo, hi):
                    if abs(float(coh_ts[q]) - t_c) > 1e-4:
                        n_other += 1
                        break
                if n_other == 0:
                    iso_idxs.append(k)
            if len(iso_idxs) < 80:
                continue
            key = (rec["amar"], rec["date"])
            prev = best_donor_by_date.get(key)
            if prev is None or len(iso_idxs) > prev["n_iso"]:
                iso_arr = np.asarray(iso_idxs, dtype=np.int64)
                iso_sidx = sidx_w[iso_arr]
                # Measure median Ch1 bandpass peak amplitude for equalization
                pk_vals = [
                    float(np.max(rec["env0"][max(0, int(c) - 64) : min(n_samp, int(c) + 64)]))
                    for c in iso_sidx
                ]
                best_donor_by_date[key] = {
                    "amar": rec["amar"],
                    "site": rec["site"],
                    "deployment": rec["deployment"],
                    "date": rec["date"],
                    "filename": rec["filename"],
                    "wid": wid,
                    "n_iso": len(iso_idxs),
                    "ts": ts_w[iso_arr].copy(),
                    "sample_idxs": iso_sidx.copy(),
                    "med_pk": float(np.median(pk_vals)),
                    "x_raw0": rec["x_raw0"],
                    "quiet_blocks": rec["quiet_blocks"],
                }

    # Group donors by physical deployment (amar) and pair consecutive dates without reuse
    by_amar: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for (_, _), d_info in sorted(best_donor_by_date.items()):
        by_amar[d_info["amar"]].append(d_info)

    donor_pairs: list[tuple[dict[str, Any], dict[str, Any]]] = []
    for amar in sorted(by_amar.keys()):
        d_list = sorted(by_amar[amar], key=lambda z: z["date"])
        for k in range(0, len(d_list) - 1, 2):
            donor_pairs.append((d_list[k], d_list[k + 1]))

    if not donor_pairs:
        return {"n_pairs": 0, "natural_snr": {}, "equalized_snr": {}}

    # Pre-concatenate real training dates for strict out-of-sample LODO weights
    y_by_date: dict[str, np.ndarray] = {}
    X_by_date: dict[str, dict[str, np.ndarray]] = {m: {} for m in MODEL_NAMES}
    for d in eligible_dates:
        f_list = [fb for fb in date_bundles[d] if fb["pairs"] is not None]
        y_by_date[d] = np.concatenate([fb["pairs"]["y"] for fb in f_list])
        for m in MODEL_NAMES:
            X_by_date[m][d] = np.vstack([fb["pairs"]["features"][m] for fb in f_list])

    tukey_512 = signal.windows.tukey(512, alpha=0.375).astype(np.float64)
    sos_bp = signal.butter(4, [2000.0, 7500.0], btype="bandpass", fs=FS, output="sos")

    mode_results: dict[str, list[dict[str, Any]]] = {"natural_snr": [], "equalized_snr": []}

    for donor_a, donor_b in donor_pairs:
        ts_a0 = donor_a["ts"] - float(donor_a["ts"][0]) + 2.0
        ts_b0 = donor_b["ts"] - float(donor_b["ts"][0]) + 2.0
        span_a = float(donor_a["ts"][-1] - donor_a["ts"][0])
        span_b = float(donor_b["ts"][-1] - donor_b["ts"][0])
        t_span = min(span_a, span_b, 240.0)
        if t_span <= 5.0:
            continue

        keep_a = np.flatnonzero(ts_a0 <= 2.0 + t_span + 1e-9)
        keep_b = np.flatnonzero(ts_b0 <= 2.0 + t_span + 1e-9)
        if len(keep_a) < 10 or len(keep_b) < 10:
            continue

        # Merge events and remove < 12 ms collisions (drop BOTH colliding clicks)
        events: list[tuple[float, int, int]] = []  # (t_syn, speaker 0/1, orig_sample_idx)
        for ia in keep_a:
            events.append((float(ts_a0[ia]), 0, int(donor_a["sample_idxs"][ia])))
        for ib in keep_b:
            events.append((float(ts_b0[ib]), 1, int(donor_b["sample_idxs"][ib])))
        events.sort(key=lambda z: (z[0], z[1]))

        keep_ev = np.ones(len(events), dtype=bool)
        for k in range(len(events) - 1):
            if events[k + 1][0] - events[k][0] < 0.012:
                keep_ev[k] = False
                keep_ev[k + 1] = False
        clean_events = [events[k] for k in range(len(events)) if keep_ev[k]]
        if len(clean_events) < 20:
            continue

        dur_syn = t_span + 4.0
        n_syn = int(round(dur_syn * FS))
        noise_bed = _build_crossfaded_noise_bed(donor_a["quiet_blocks"], n_syn)

        # Fit strictly out-of-sample LODO models trained on eligible real dates not in {Date A, Date B}
        train_dates = [d for d in eligible_dates if d not in (donor_a["date"], donor_b["date"])]
        if not train_dates:
            continue
        y_tr = np.concatenate([y_by_date[d] for d in train_dates])
        d_tr_labels: list[str] = []
        for d in train_dates:
            d_tr_labels.extend([d] * len(y_by_date[d]))
        sw_tr = build_balanced_date_weights(
            d_tr_labels, y_tr, scale_to_n_samples=scale_to_n_samples
        )
        clfs = {
            m: fit_logreg_irls(np.vstack([X_by_date[m][d] for d in train_dates]), y_tr, sw_tr, reg=L2_REG)
            for m in MODEL_NAMES
        }

        eq_scale_b = float(donor_a["med_pk"] / max(donor_b["med_pk"], 1e-12))

        for snr_mode, scale_b in (("natural_snr", 1.0), ("equalized_snr", eq_scale_b)):
            sig_raw = noise_bed.copy()
            syn_ts = np.empty(len(clean_events), dtype=np.float64)
            syn_sidx = np.empty(len(clean_events), dtype=np.int64)
            syn_wid = np.empty(len(clean_events), dtype=np.int64)

            for idx_e, (t_syn, spk, orig_si) in enumerate(clean_events):
                ci = int(round(t_syn * FS))
                syn_sidx[idx_e] = ci
                syn_ts[idx_e] = ci / float(FS)
                syn_wid[idx_e] = spk
                src_raw = donor_a["x_raw0"] if spk == 0 else donor_b["x_raw0"]
                snip = src_raw[orig_si - 256 : orig_si + 256].astype(np.float64)
                snip = (snip - float(np.mean(snip))) * tukey_512
                if spk == 1:
                    snip *= scale_b
                a0 = ci - 256
                a1 = ci + 256
                if a0 >= 0 and a1 <= n_syn:
                    sig_raw[a0:a1] += snip

            sig_bp = signal.sosfiltfilt(sos_bp, sig_raw).astype(np.float32)
            sig_env = np.abs(signal.hilbert(sig_bp)).astype(np.float32)

            c_feats = extract_click_ch1_features(syn_sidx, sig_raw.astype(np.float32), sig_bp, sig_env)

            # Streaming trackers over full synthetic stream
            stream_metrics: dict[str, dict[str, float]] = {}
            ici_tr_syn = np.empty(len(syn_ts), dtype=np.int64)
            ici_err_syn = np.full(len(syn_ts), 0.5, dtype=np.float64)
            # Active overlap clicks (within ±10 s of the other speaker)
            ov_mask = np.zeros(len(syn_ts), dtype=bool)
            for k in range(len(syn_ts)):
                lo = int(np.searchsorted(syn_ts, syn_ts[k] - OVERLAP_WINDOW_S, side="left"))
                hi = int(np.searchsorted(syn_ts, syn_ts[k] + OVERLAP_WINDOW_S, side="right"))
                if np.any(syn_wid[lo:hi] != syn_wid[k]):
                    ov_mask[k] = True
            ov_idx = np.flatnonzero(ov_mask)

            for tr_mode in TRACKER_MODES:
                tids, ierrs = run_streaming_tracker(
                    syn_ts,
                    mode=tr_mode,
                    amp_pk_db=c_feats["amp_pk_db"],
                    spec_bp=c_feats["spec_bp"],
                )
                if tr_mode == "ICI":
                    ici_tr_syn = tids
                    ici_err_syn = ierrs
                if len(ov_idx) > 0:
                    stream_metrics[tr_mode] = score_streaming_assignment(syn_wid[ov_idx], tids[ov_idx])

            # Eligible pairs dt in [0.05, 2.50] s among overlap clicks
            pi_l: list[int] = []
            pj_l: list[int] = []
            y_l: list[int] = []
            ov_ts = syn_ts[ov_idx]
            ov_w = syn_wid[ov_idx]
            for a in range(len(ov_idx)):
                ta = ov_ts[a]
                lo = int(np.searchsorted(ov_ts, ta + PAIR_DT_MIN_S - 1e-12, side="left"))
                hi = int(np.searchsorted(ov_ts, ta + PAIR_DT_MAX_S + 1e-12, side="right"))
                for b in range(max(a + 1, lo), hi):
                    dt = float(ov_ts[b] - ta)
                    if PAIR_DT_MIN_S - 1e-12 <= dt <= PAIR_DT_MAX_S + 1e-12:
                        pi_l.append(int(ov_idx[a]))
                        pj_l.append(int(ov_idx[b]))
                        y_l.append(1 if ov_w[a] == ov_w[b] else 0)

            y_syn = np.asarray(y_l, dtype=np.int64)
            if int(np.sum(y_syn == 1)) < 10 or int(np.sum(y_syn == 0)) < 10:
                continue
            pi_a = np.asarray(pi_l, dtype=np.int64)
            pj_a = np.asarray(pj_l, dtype=np.int64)
            f_blocks = compute_pair_feature_blocks(
                click_feats=c_feats,
                pi=pi_a,
                pj=pj_a,
                stream_ts=syn_ts,
                ici_tr_stream=ici_tr_syn,
                ici_err_stream=ici_err_syn,
                si=pi_a,
                sj=pj_a,
                ti=syn_ts[pi_a],
                tj=syn_ts[pj_a],
            )

            med_diff_db = float(
                abs(
                    np.median(c_feats["amp_pk_db"][syn_wid == 0])
                    - np.median(c_feats["amp_pk_db"][syn_wid == 1])
                )
            )
            mod_scores = {}
            for m in MODEL_NAMES:
                p_syn = predict_logreg(clfs[m], f_blocks[m])
                mod_scores[m] = compute_binary_metrics(y_syn, p_syn)

            mode_results[snr_mode].append({
                "amar": donor_a["amar"],
                "site": donor_a["site"],
                "deployment": donor_a["deployment"],
                "date_a": donor_a["date"],
                "date_b": donor_b["date"],
                "n_train_dates": len(train_dates),
                "n_clicks": len(clean_events),
                "n_overlap_clicks": len(ov_idx),
                "n_pairs": len(y_syn),
                "n_same": int(np.sum(y_syn == 1)),
                "n_diff": int(np.sum(y_syn == 0)),
                "median_amp_diff_db": med_diff_db,
                "models": mod_scores,
                "delta_ber_amp": mod_scores["M_ICI"]["ber"] - mod_scores["M_ICI_AMP"]["ber"],
                "delta_ber_spec": mod_scores["M_ICI_AMP"]["ber"] - mod_scores["M_ALL"]["ber"],
                "streaming": stream_metrics,
            })

    summary_out: dict[str, Any] = {
        "n_donor_dates_qualified": len(best_donor_by_date),
        "n_superposition_pairs": len(donor_pairs),
    }
    for snr_mode in ("natural_snr", "equalized_snr"):
        rows = mode_results[snr_mode]
        if not rows:
            summary_out[snr_mode] = {"n_pairs": 0}
            continue
        m_summ = {}
        for m in MODEL_NAMES:
            bers = np.array([r["models"][m]["ber"] for r in rows], dtype=np.float64)
            aucs = np.array([r["models"][m]["auc"] for r in rows], dtype=np.float64)
            m_summ[m] = {
                "ber": summarize_date_values(bers),
                "auc": summarize_date_values(aucs),
            }
        d_amp = np.array([r["delta_ber_amp"] for r in rows], dtype=np.float64)
        d_spec = np.array([r["delta_ber_spec"] for r in rows], dtype=np.float64)
        tr_summ = {}
        for tr_m in TRACKER_MODES:
            tr_summ[tr_m] = {
                k: float(np.mean([r["streaming"][tr_m][k] for r in rows if tr_m in r["streaming"]]))
                for k in ("purity", "completeness", "f1", "hungarian_acc", "ari", "switch_rate", "false_split_rate")
            }
        summary_out[snr_mode] = {
            "n_superpositions": len(rows),
            "median_amp_diff_db_mean": float(np.mean([r["median_amp_diff_db"] for r in rows])),
            "models": m_summ,
            "delta_ber_amp": summarize_date_values(d_amp, compute_p=True),
            "delta_ber_spec": summarize_date_values(d_spec, compute_p=True),
            "streaming": tr_summ,
            "per_superposition": rows,
        }
    return summary_out


# ---------------------------------------------------------------------------
# End-to-End Cohort Runner (--dev and --eval)
# ---------------------------------------------------------------------------
def extract_cohort_3d_tracks(
    specs: tuple[Any, ...],
    audio_dir: Path,
    sha_map: dict[str, str] | None,
    tracker_backend: str = "primary1060",
) -> tuple[list[dict[str, Any]], dict[str, Any], bool, str]:
    """Decode FLACs via independent `flac -dc`, run merged #1060 3D-DOA pipeline,
    and return per-file records with confirmed SW tracks & mono Ch1 arrays."""
    mod1060 = load_1060_module(tracker_backend)
    decoders_used: set[str] = set()

    if tracker_backend == "primary1060":
        raw_items: list[dict[str, Any]] = []
        clicks_by_dep: dict[str, list[dict]] = defaultdict(list)
        c_by_dep: dict[str, float] = {}

        for sp in specs:
            fpath = audio_dir / sp.filename
            if sha_map is not None:
                if sp.filename not in sha_map:
                    raise ValueError(f"Missing SHA-256 entry for {sp.filename}")
                exp_sha = sha_map[sp.filename]
            else:
                exp_sha = sp.sha256
            x_raw, dec, _ = verify_and_decode_flac(fpath, expected_sha=exp_sha)
            decoders_used.add(dec)
            p_floor = mod1060.quiet_floor_psd(x_raw[:, 0])
            x_bp, env = mod1060.preprocess_bandpass_env(x_raw)
            coh, n_trig = mod1060.detect_coherent_clicks(x_bp, env)
            raw_trig_ts = extract_raw_ch1_triggers_primary1060(env[:, 0])
            if len(raw_trig_ts) != n_trig:
                raise RuntimeError(
                    f"Raw Ch1 trigger count mismatch on {sp.filename}: {len(raw_trig_ts)} != {n_trig}"
                )
            quiet_blocks = extract_quiet_ambient_blocks(x_raw[:, 0], env[:, 0])
            clicks_by_dep[sp.amar].extend(coh)
            c_by_dep[sp.amar] = sp.c_mps
            raw_items.append({
                "spec": sp,
                "x_raw0": x_raw[:, 0].copy(),
                "x_bp0": x_bp[:, 0].copy(),
                "env0": env[:, 0].copy(),
                "p_floor": p_floor,
                "coh": coh,
                "n_trig": n_trig,
                "raw_trig_ts": raw_trig_ts,
                "quiet_blocks": quiet_blocks,
            })
            print(
                f"  [pass1/{tracker_backend}] {sp.site} {sp.date_utc} {sp.filename}: "
                f"dec={dec} trig={n_trig:6d} coh={len(coh):5d}",
                flush=True,
            )

        calibrations: dict[str, Any] = {}
        calib_all_ok = True
        for amar, cl_list in sorted(clicks_by_dep.items()):
            try:
                cal = mod1060.calibrate_deployment_geometry(cl_list, c_by_dep[amar], strict=True)
            except RuntimeError as exc:
                calib_all_ok = False
                try:
                    cal = mod1060.calibrate_deployment_geometry(cl_list, c_by_dep[amar], strict=False)
                    cal["passed"] = False
                    cal["strict_error"] = str(exc)
                except RuntimeError:
                    cal = {
                        "n_calib_clicks": 0,
                        "best_corner_idx": -1,
                        "L_eff_m": None,
                        "rob_cv_pct": None,
                        "arm_leg_cv_pct": None,
                        "passed": False,
                        "strict_error": str(exc),
                    }
            calibrations[amar] = cal
            if not cal["passed"]:
                calib_all_ok = False
            l_cm = f"{cal['L_eff_m']*100:.2f}cm" if cal.get("L_eff_m") is not None else "N/A"
            cv_s = f"{cal['rob_cv_pct']:.2f}%" if cal.get("rob_cv_pct") is not None else "N/A"
            leg_s = f"{cal['arm_leg_cv_pct']:.2f}%" if cal.get("arm_leg_cv_pct") is not None else "N/A"
            print(
                f"  [calib/{tracker_backend}] {amar}: n={cal['n_calib_clicks']} "
                f"corner={cal['best_corner_idx']} L_eff={l_cm} "
                f"CV={cv_s} leg_CV={leg_s} pass={cal['passed']}",
                flush=True,
            )

        file_records: list[dict[str, Any]] = []
        for item in raw_items:
            sp = item["spec"]
            L_m = calibrations[sp.amar].get("L_eff_m")
            if L_m is None:
                phys = []
                sw_tracks = []
                mp_pairs = set()
                mp_asym = 0
            else:
                phys = mod1060.invert_3d_phys_clicks(item["coh"], sp.c_mps, L_m)
                major = mod1060.track_whales_3d(phys)
                clusters = mod1060.cluster_whales_no_chaining(phys, major)

                sw_tracks = []
                sw_phys_idxs: list[list[int]] = []
                for w in clusters:
                    sp_res = mod1060.classify_track_species(item["x_raw0"], item["p_floor"], w["ts"])
                    if sp_res["cls"] == "SW":
                        pidxs = w["primary_idxs"]
                        sw_phys_idxs.append(pidxs)
                        sw_tracks.append({
                            "ts": w["ts"],
                            "us": w["us"],
                            "azs": w["azs"],
                            "els": w["els"],
                            "snrs": np.array([phys[i]["min_snr_db"] for i in pidxs], dtype=np.float64),
                            "sample_idxs": np.array([int(round(phys[i]["t_s"] * FS)) for i in pidxs], dtype=np.int64),
                        })

                # Symmetric track-level multipath links
                mp_pairs = set()
                mp_asym = 0
                for a in range(len(sw_tracks)):
                    for b in range(a + 1, len(sw_tracks)):
                        ab = mod1060.check_multipath_link(phys, sw_phys_idxs[a], sw_phys_idxs[b])
                        ba = mod1060.check_multipath_link(phys, sw_phys_idxs[b], sw_phys_idxs[a])
                        if ab != ba:
                            mp_asym += 1
                        if ab or ba:
                            mp_pairs.add((a, b))
                            mp_pairs.add((b, a))

            file_records.append({
                "date": sp.date_utc,
                "site": sp.site,
                "deployment": sp.deployment,
                "amar": sp.amar,
                "filename": sp.filename,
                "c_mps": float(sp.c_mps),
                "n_trig": int(item["n_trig"]),
                "n_coh": int(len(item["coh"])),
                "n_phys": int(len(phys)),
                "sw_tracks": sw_tracks,
                "mp_pairs": mp_pairs,
                "mp_asym": mp_asym,
                "coh": item["coh"],
                "p_floor": item["p_floor"],
                "coh_ts": [c["t_s"] for c in item["coh"]],
                "raw_trig_ts": item["raw_trig_ts"],
                "x_raw0": item["x_raw0"],
                "x_bp0": item["x_bp0"],
                "env0": item["env0"],
                "quiet_blocks": item["quiet_blocks"],
            })
        return file_records, calibrations, calib_all_ok, ",".join(sorted(decoders_used))

    # Alternate cross-tracker sensitivity backend: merged #1060 independent `adeon_listener_check.py`
    raw_items = []
    clicks_by_dep_c: dict[str, list[Any]] = defaultdict(list)
    c_by_dep_c: dict[str, float] = {}
    for sp in specs:
        fpath = audio_dir / sp.filename
        if sha_map is not None:
            if sp.filename not in sha_map:
                raise ValueError(f"Missing SHA-256 entry for {sp.filename}")
            exp_sha = sha_map[sp.filename]
        else:
            exp_sha = sp.sha256
        x_raw, dec, _ = verify_and_decode_flac(fpath, expected_sha=exp_sha)
        decoders_used.add(dec)
        bp = mod1060.bandpass_sos_zero_phase(x_raw, FS, 2000.0, 7500.0)
        env = mod1060.hilbert_envelope_fast(bp)
        coh, n_trig = mod1060.extract_coherent_clicks(bp, env, FS)
        raw_trig_ts = extract_raw_ch1_triggers_checker1060(env)
        quiet_blocks = extract_quiet_ambient_blocks(x_raw[:, 0], env[:, 0])
        clicks_by_dep_c[sp.amar].extend(coh)
        c_by_dep_c[sp.amar] = sp.c_mps
        raw_items.append({
            "spec": sp,
            "x_raw0": x_raw[:, 0].copy(),
            "x_bp0": bp[:, 0].copy(),
            "env0": env[:, 0].copy(),
            "coh": coh,
            "n_trig": n_trig,
            "raw_trig_ts": raw_trig_ts,
            "quiet_blocks": quiet_blocks,
        })
        print(
            f"  [pass1/{tracker_backend}] {sp.site} {sp.date_utc} {sp.filename}: "
            f"dec={dec} trig={n_trig:6d} coh={len(coh):5d}",
            flush=True,
        )

    calibrations = {}
    calib_all_ok = True
    for amar, cl_list in sorted(clicks_by_dep_c.items()):
        cal = mod1060.calibrate_deployment(amar, c_by_dep_c[amar], cl_list)
        calibrations[amar] = cal
        if not cal["passed"]:
            calib_all_ok = False
        print(
            f"  [calib/{tracker_backend}] {amar}: n={cal['n_pool_clicks']} "
            f"corner={cal['best_corner']} L_eff={cal['L_eff_m']*100:.2f}cm "
            f"CV={cal['cv_pct']:.2f}% pass={cal['passed']}",
            flush=True,
        )

    file_records = []
    for item in raw_items:
        sp = item["spec"]
        L_m = calibrations[sp.amar]["L_eff_m"]
        phys = mod1060.invert_bearings_6pair(item["coh"], L_m, sp.c_mps)
        tracks = mod1060.track_clicks_3d(phys)
        clusters = mod1060.collapse_multipath(tracks)
        fullband_ch1 = mod1060.bandpass_sos_zero_phase(item["x_raw0"], FS, 50.0, 7800.0)
        freqs_fb, p_floor = mod1060.compute_quiet_floor_psd(fullband_ch1, FS)

        sw_tracks = []
        for _, _, direct in clusters:
            lbl, _ = mod1060.classify_species(direct, fullband_ch1, item["x_raw0"], freqs_fb, p_floor, FS)
            if lbl == "SW":
                sw_tracks.append({
                    "ts": direct.times,
                    "us": direct.bearings,
                    "azs": np.array([c.az_deg % 360.0 for c in direct.clicks], dtype=np.float64),
                    "els": np.array([c.el_deg for c in direct.clicks], dtype=np.float64),
                    "snrs": np.array([c.min_snr_db for c in direct.clicks], dtype=np.float64),
                    "sample_idxs": np.array([c.sample_idx for c in direct.clicks], dtype=np.int64),
                })

        mp_pairs = set()
        for a in range(len(sw_tracks)):
            for b in range(a + 1, len(sw_tracks)):
                if mod1060.is_time_locked_echo(sw_tracks[a]["ts"], sw_tracks[b]["ts"]):
                    mp_pairs.add((a, b))
                    mp_pairs.add((b, a))

        file_records.append({
            "date": sp.date_utc,
            "site": sp.site,
            "deployment": sp.deployment,
            "amar": sp.amar,
            "filename": sp.filename,
            "n_trig": int(item["n_trig"]),
            "n_coh": int(len(item["coh"])),
            "n_phys": int(len(phys)),
            "sw_tracks": sw_tracks,
            "mp_pairs": mp_pairs,
            "mp_asym": 0,
            "coh_ts": [c.time_s for c in item["coh"]],
            "raw_trig_ts": item["raw_trig_ts"],
            "x_raw0": item["x_raw0"],
            "x_bp0": item["x_bp0"],
            "env0": item["env0"],
            "quiet_blocks": item["quiet_blocks"],
        })
    return file_records, calibrations, calib_all_ok, ",".join(sorted(decoders_used))


def evaluate_cohort(
    cohort: str,
    audio_dir: Path,
    sha256_path: Path | None,
    tracker_backend: str = "primary1060",
    scale_to_n_samples: bool = True,
) -> dict[str, Any]:
    t0 = time.time()
    mod_primary = load_1060_module("primary1060")
    if cohort == "dev":
        specs = mod_primary.DEV_MANIFEST
    elif cohort == "eval":
        specs = mod_primary.HOLDOUT_MANIFEST
        if sha256_path is None:
            raise ValueError("--sha256 is REQUIRED for --eval")
    else:
        raise ValueError(f"Unknown cohort: {cohort}")

    sha_map = load_sha256_manifest(sha256_path) if sha256_path is not None else None

    file_records, calibrations, calib_all_ok, decoder_str = extract_cohort_3d_tracks(
        specs=specs,
        audio_dir=audio_dir,
        sha_map=sha_map,
        tracker_backend=tracker_backend,
    )

    # Build attribution bundles per file
    date_bundles: dict[str, list[dict[str, Any]]] = defaultdict(list)
    file_diag: list[dict[str, Any]] = []
    tot_excl: Counter[str] = Counter()

    for rec in file_records:
        fb = build_file_attribution_bundle(
            date_utc=rec["date"],
            site=rec["site"],
            deployment=rec["deployment"],
            amar=rec["amar"],
            filename=rec["filename"],
            sw_tracks=rec["sw_tracks"],
            mp_pairs=rec["mp_pairs"],
            x_raw0=rec["x_raw0"],
            x_bp0=rec["x_bp0"],
            env0=rec["env0"],
            raw_trig_ts=rec["raw_trig_ts"],
        )
        date_bundles[rec["date"]].append(fb)
        tot_excl.update(fb["exclusions"])
        file_diag.append({
            "date": rec["date"],
            "site": rec["site"],
            "deployment": rec["deployment"],
            "amar": rec["amar"],
            "filename": rec["filename"],
            "n_trig": rec["n_trig"],
            "n_coh": rec["n_coh"],
            "n_phys": rec["n_phys"],
            "n_sw_tracks": fb["n_sw_tracks"],
            "n_sw_clicks": fb["n_sw_clicks"],
            "n_overlap_clicks": fb["n_overlap_clicks"],
            "n_pairs": fb["n_pairs"],
            "n_same": fb["n_same"],
            "n_diff": fb["n_diff"],
            "mp_links": len(rec["mp_pairs"]) // 2,
            "mp_asym": rec["mp_asym"],
            "exclusions": fb["exclusions"],
        })

    # Determine eligible dates (>= 50 same AND >= 50 diff)
    all_dates = sorted(date_bundles.keys())
    eligible_dates: list[str] = []
    excluded_dates: list[dict[str, Any]] = []
    date_meta: dict[str, dict[str, Any]] = {}

    for d in all_dates:
        fl = date_bundles[d]
        n_same = sum(fb["n_same"] for fb in fl)
        n_diff = sum(fb["n_diff"] for fb in fl)
        n_ov = sum(fb["n_overlap_clicks"] for fb in fl)
        n_sw = sum(fb["n_sw_clicks"] for fb in fl)
        info = {
            "date": d,
            "site": fl[0]["site"],
            "deployment": fl[0]["deployment"],
            "amar": fl[0]["amar"],
            "n_files": len(fl),
            "n_sw_clicks": n_sw,
            "n_overlap_clicks": n_ov,
            "n_pairs": n_same + n_diff,
            "n_same": n_same,
            "n_diff": n_diff,
        }
        date_meta[d] = info
        if n_same >= MIN_SAME_PER_DATE and n_diff >= MIN_DIFF_PER_DATE:
            eligible_dates.append(d)
        else:
            excluded_dates.append(info)

    n_elig = len(eligible_dates)
    n_ble = sum(1 for d in eligible_dates if date_meta[d]["site"] == "BLE")
    n_sav = sum(1 for d in eligible_dates if date_meta[d]["site"] == "SAV")
    tot_same = sum(date_meta[d]["n_same"] for d in eligible_dates)
    tot_diff = sum(date_meta[d]["n_diff"] for d in eligible_dates)
    tot_pairs = tot_same + tot_diff

    if n_elig < 2:
        raise RuntimeError(f"Too few eligible dates ({n_elig}) for LODO evaluation")

    # Run primary LODO models (+ in-band spectral & raw-Ch1 stream sensitivity models)
    all_lodo_models = MODEL_NAMES + (
        "M_SPEC_BP",
        "M_ICI_AMP_SPEC_BP",
        "M_ICI_RAW",
        "M_ICI_AMP_RAW",
        "M_ALL_RAW",
    )
    lodo = run_lodo_models(
        date_bundles,
        eligible_dates,
        all_lodo_models,
        scale_to_n_samples=scale_to_n_samples,
    )

    # Primary model equal-date summaries
    model_summaries: dict[str, Any] = {}
    for m in all_lodo_models:
        bers = np.array([lodo["metrics_by_date"][m][d]["ber"] for d in eligible_dates], dtype=np.float64)
        aucs = np.array([lodo["metrics_by_date"][m][d]["auc"] for d in eligible_dates], dtype=np.float64)
        briers = np.array([lodo["metrics_by_date"][m][d]["brier"] for d in eligible_dates], dtype=np.float64)
        lls = np.array([lodo["metrics_by_date"][m][d]["logloss"] for d in eligible_dates], dtype=np.float64)
        fs_m = lodo["fit_stats"][m]
        model_summaries[m] = {
            "n_converged_folds": fs_m["n_converged_folds"],
            "max_newton_iters": fs_m["max_iters"],
            "max_grad_rel": fs_m["max_grad_rel"],
            "ber": summarize_date_values(bers),
            "auc": summarize_date_values(aucs),
            "brier": summarize_date_values(briers),
            "logloss": summarize_date_values(lls),
        }

    # Focal contrasts
    dber_amp_arr = np.array(
        [
            lodo["metrics_by_date"]["M_ICI"][d]["ber"]
            - lodo["metrics_by_date"]["M_ICI_AMP"][d]["ber"]
            for d in eligible_dates
        ],
        dtype=np.float64,
    )
    dber_spec_arr = np.array(
        [
            lodo["metrics_by_date"]["M_ICI_AMP"][d]["ber"]
            - lodo["metrics_by_date"]["M_ALL"][d]["ber"]
            for d in eligible_dates
        ],
        dtype=np.float64,
    )
    dber_spec_bp_arr = np.array(
        [
            lodo["metrics_by_date"]["M_ICI_AMP"][d]["ber"]
            - lodo["metrics_by_date"]["M_ICI_AMP_SPEC_BP"][d]["ber"]
            for d in eligible_dates
        ],
        dtype=np.float64,
    )
    dber_amp_raw_arr = np.array(
        [
            lodo["metrics_by_date"]["M_ICI_RAW"][d]["ber"]
            - lodo["metrics_by_date"]["M_ICI_AMP_RAW"][d]["ber"]
            for d in eligible_dates
        ],
        dtype=np.float64,
    )

    delta_ber_amp_summ = summarize_date_values(dber_amp_arr, compute_p=True)
    delta_ber_amp_summ["max_leverage_date"] = eligible_dates[delta_ber_amp_summ["max_leverage_idx"]]
    delta_ber_spec_summ = summarize_date_values(dber_spec_arr, compute_p=True)
    delta_ber_spec_summ["max_leverage_date"] = eligible_dates[delta_ber_spec_summ["max_leverage_idx"]]
    delta_ber_spec_bp_summ = summarize_date_values(dber_spec_bp_arr, compute_p=True)
    delta_ber_amp_raw_summ = summarize_date_values(dber_amp_raw_arr, compute_p=True)

    # Per-date detailed table
    per_date_rows: list[dict[str, Any]] = []
    for i, d in enumerate(eligible_dates):
        row = dict(date_meta[d])
        row["ber"] = {m: lodo["metrics_by_date"][m][d]["ber"] for m in MODEL_NAMES}
        row["auc"] = {m: lodo["metrics_by_date"][m][d]["auc"] for m in MODEL_NAMES}
        row["delta_ber_amp"] = float(dber_amp_arr[i])
        row["delta_ber_spec"] = float(dber_spec_arr[i])
        per_date_rows.append(row)

    # Subgroups (BLE, SAV, ADEON3, ADEON4, drop 2019-05-01, exclude ADEON4 SAV)
    def _subgroup_summary(pred_fn) -> dict[str, Any]:
        idxs = [i for i, d in enumerate(eligible_dates) if pred_fn(date_meta[d])]
        ds = [eligible_dates[i] for i in idxs]
        if not idxs:
            return {"n_dates": 0, "dates": [], "delta_ber_amp": None, "delta_ber_spec": None}
        return {
            "n_dates": len(ds),
            "dates": ds,
            "n_pairs": sum(date_meta[d]["n_pairs"] for d in ds),
            "ber": {
                m: float(np.mean([lodo["metrics_by_date"][m][d]["ber"] for d in ds]))
                for m in MODEL_NAMES
            },
            "delta_ber_amp": summarize_date_values(dber_amp_arr[idxs], compute_p=True),
            "delta_ber_spec": summarize_date_values(dber_spec_arr[idxs], compute_p=True),
        }

    subgroups = {
        "BLE": _subgroup_summary(lambda info: info["site"] == "BLE"),
        "SAV": _subgroup_summary(lambda info: info["site"] == "SAV"),
        "ADEON3": _subgroup_summary(lambda info: info["deployment"] == "ADEON3"),
        "ADEON4": _subgroup_summary(lambda info: info["deployment"] == "ADEON4"),
        "drop_2019_05_01": _subgroup_summary(lambda info: info["date"] != "2019-05-01"),
        "exclude_ADEON4_SAV": _subgroup_summary(
            lambda info: not (info["deployment"] == "ADEON4" and info["site"] == "SAV")
        ),
    }

    # Also refit LODO cleanly without 2019-05-01 and without ADEON4 SAV for zero train-fold contamination
    no_0501_dates = [d for d in eligible_dates if d != "2019-05-01"]
    if len(no_0501_dates) >= 2 and len(no_0501_dates) < len(eligible_dates):
        lodo_no_0501 = run_lodo_models(
            date_bundles, no_0501_dates, ("M_ICI", "M_ICI_AMP", "M_ALL"), scale_to_n_samples=scale_to_n_samples
        )
        arr_no_0501 = np.array(
            [
                lodo_no_0501["metrics_by_date"]["M_ICI"][d]["ber"]
                - lodo_no_0501["metrics_by_date"]["M_ICI_AMP"][d]["ber"]
                for d in no_0501_dates
            ],
            dtype=np.float64,
        )
        arr_no_0501_spec = np.array(
            [
                lodo_no_0501["metrics_by_date"]["M_ICI_AMP"][d]["ber"]
                - lodo_no_0501["metrics_by_date"]["M_ALL"][d]["ber"]
                for d in no_0501_dates
            ],
            dtype=np.float64,
        )
        subgroups["drop_2019_05_01_refit"] = {
            "n_dates": len(no_0501_dates),
            "dates": no_0501_dates,
            "n_positive_amp": int(np.sum(arr_no_0501 > 0.0)),
            "delta_ber_amp": summarize_date_values(arr_no_0501, compute_p=True),
            "delta_ber_spec": summarize_date_values(arr_no_0501_spec, compute_p=True),
        }

    no_adeon4_sav_dates = [
        d for d in eligible_dates
        if not (date_meta[d]["deployment"] == "ADEON4" and date_meta[d]["site"] == "SAV")
    ]
    if len(no_adeon4_sav_dates) >= 2 and len(no_adeon4_sav_dates) < len(eligible_dates):
        lodo_no_a4s = run_lodo_models(
            date_bundles, no_adeon4_sav_dates, ("M_ICI", "M_ICI_AMP", "M_ALL"), scale_to_n_samples=scale_to_n_samples
        )
        arr_no_a4s = np.array(
            [
                lodo_no_a4s["metrics_by_date"]["M_ICI"][d]["ber"]
                - lodo_no_a4s["metrics_by_date"]["M_ICI_AMP"][d]["ber"]
                for d in no_adeon4_sav_dates
            ],
            dtype=np.float64,
        )
        arr_no_a4s_spec = np.array(
            [
                lodo_no_a4s["metrics_by_date"]["M_ICI_AMP"][d]["ber"]
                - lodo_no_a4s["metrics_by_date"]["M_ALL"][d]["ber"]
                for d in no_adeon4_sav_dates
            ],
            dtype=np.float64,
        )
        subgroups["exclude_ADEON4_SAV_refit"] = {
            "n_dates": len(no_adeon4_sav_dates),
            "dates": no_adeon4_sav_dates,
            "n_positive_amp": int(np.sum(arr_no_a4s > 0.0)),
            "delta_ber_amp": summarize_date_values(arr_no_a4s, compute_p=True),
            "delta_ber_spec": summarize_date_values(arr_no_a4s_spec, compute_p=True),
        }

    # Control 2 & Control 3 sensitivity subsets on fixed out-of-sample LODO probabilities
    sensitivities = {
        "sep_ge_25deg": evaluate_subset_on_probs(
            date_bundles, eligible_dates, lodo["probs_by_date"], "sep25", min_per_class=10
        ),
        "sep_ge_25deg_min1": evaluate_subset_on_probs(
            date_bundles, eligible_dates, lodo["probs_by_date"], "sep25", min_per_class=1
        ),
        "snr_ge_6db": evaluate_subset_on_probs(
            date_bundles, eligible_dates, lodo["probs_by_date"], "min_snr_db", snr_thresh=6.0, min_per_class=1
        ),
        "snr_ge_12db": evaluate_subset_on_probs(
            date_bundles, eligible_dates, lodo["probs_by_date"], "min_snr_db", snr_thresh=12.0, min_per_class=10
        ),
        "snr_ge_18db": evaluate_subset_on_probs(
            date_bundles, eligible_dates, lodo["probs_by_date"], "min_snr_db", snr_thresh=18.0, min_per_class=10
        ),
        "snr_ge_18db_min1": evaluate_subset_on_probs(
            date_bundles, eligible_dates, lodo["probs_by_date"], "min_snr_db", snr_thresh=18.0, min_per_class=1
        ),
        "no_buzz_ici_ge_020s": evaluate_subset_on_probs(
            date_bundles, eligible_dates, lodo["probs_by_date"], "no_buzz", min_per_class=10
        ),
        "amp_matched_le_2db": evaluate_subset_on_probs(
            date_bundles, eligible_dates, lodo["probs_by_date"], "amp_matched", min_per_class=10
        ),
        "same_elevation_lt_2deg_az_ge_20deg": evaluate_subset_on_probs(
            date_bundles, eligible_dates, lodo["probs_by_date"], "same_el", min_per_class=10
        ),
        "same_elevation_lt_2deg_az_ge_20deg_min1": evaluate_subset_on_probs(
            date_bundles, eligible_dates, lodo["probs_by_date"], "same_el", min_per_class=1
        ),
        "inband_2to7p5khz_spec": {
            "M_SPEC_BP": model_summaries["M_SPEC_BP"],
            "M_ICI_AMP_SPEC_BP": model_summaries["M_ICI_AMP_SPEC_BP"],
            "delta_ber_spec_bp": delta_ber_spec_bp_summ,
        },
        "raw_ch1_stream": {
            "M_ICI_RAW": model_summaries["M_ICI_RAW"],
            "M_ICI_AMP_RAW": model_summaries["M_ICI_AMP_RAW"],
            "M_ALL_RAW": model_summaries["M_ALL_RAW"],
            "delta_ber_amp_raw": delta_ber_amp_raw_summ,
        },
    }

    # Secondary streaming causal trackers (averaged within each date, then equally across eligible dates)
    streaming_summary: dict[str, Any] = {}
    metric_keys = (
        "purity",
        "completeness",
        "f1",
        "hungarian_acc",
        "ari",
        "switch_rate",
        "false_split_rate",
    )
    for tr_mode in TRACKER_MODES:
        per_date_tr: dict[str, list[float]] = {k: [] for k in metric_keys}
        for d in eligible_dates:
            fl_ov = [fb["streaming"][tr_mode] for fb in date_bundles[d] if tr_mode in fb["streaming"]]
            if not fl_ov:
                continue
            for k in metric_keys:
                per_date_tr[k].append(float(np.mean([x[k] for x in fl_ov])))
        streaming_summary[tr_mode] = {
            k: summarize_date_values(np.asarray(per_date_tr[k], dtype=np.float64))
            for k in metric_keys
        }

    # Control 4: Within-date click-label permutation null (K=999, seed=42)
    perm_null = run_within_date_permutation_null(
        date_bundles, eligible_dates, lodo["probs_by_date"], MODEL_NAMES, k_perm=K_PERM_NULL, seed=PERM_NULL_SEED
    )

    # Control 1: Synthetic cross-date same-deployment superposition
    synthetic_ctrl = run_synthetic_cross_date_control(
        file_records, date_bundles, eligible_dates, scale_to_n_samples=scale_to_n_samples
    )

    # Pre-registered unambiguous verdict rules (lines 115-124 of frozen plan)
    elig_amars = {date_meta[d]["amar"] for d in eligible_dates}
    elig_calib_ok = all(calibrations[a]["passed"] for a in elig_amars)

    cov_checks = {
        "dates_ge_10": n_elig >= 10,
        "ble_ge_4": n_ble >= 4,
        "sav_ge_4": n_sav >= 4,
        "total_pairs_ge_5000": tot_pairs >= 5000,
        "same_pairs_ge_1000": tot_same >= 1000,
        "diff_pairs_ge_1000": tot_diff >= 1000,
        "calib_ok_eligible_deps": elig_calib_ok,
        "null_calibration_ok": bool(perm_null["null_calibration_passed"]),
    }
    coverage_passed = all(cov_checks.values())

    d_mean = float(delta_ber_amp_summ["mean"])
    p_date = float(delta_ber_amp_summ["p_date_2sided"])
    ci_lo = float(delta_ber_amp_summ["ci95"][0])
    lodo_min = float(delta_ber_amp_summ["lodo_min_max"][0])
    max_lev = float(delta_ber_amp_summ["max_leverage"])

    def _pos_mean(obj: Any) -> bool:
        return obj is not None and obj.get("mean") is not None and float(obj["mean"]) > 0.0

    gate_1_effect = d_mean >= 0.050
    gate_2_sig_ci = (p_date <= 0.05) and (ci_lo > 0.0)
    gate_3_stations_deps = (
        _pos_mean(subgroups["BLE"]["delta_ber_amp"])
        and _pos_mean(subgroups["SAV"]["delta_ber_amp"])
        and _pos_mean(subgroups["ADEON3"]["delta_ber_amp"])
        and _pos_mean(subgroups["ADEON4"]["delta_ber_amp"])
    )
    gate_4_stability = (
        lodo_min > 0.0
        and max_lev <= 0.35
        and _pos_mean(subgroups["drop_2019_05_01"]["delta_ber_amp"])
    )
    gate_5_sensitivities = (
        _pos_mean(sensitivities["sep_ge_25deg"]["delta_ber_amp"])
        and _pos_mean(sensitivities["snr_ge_12db"]["delta_ber_amp"])
        and _pos_mean(sensitivities["no_buzz_ici_ge_020s"]["delta_ber_amp"])
    )
    nat_syn = synthetic_ctrl.get("natural_snr", {})
    gate_6_synthetic = _pos_mean(nat_syn.get("delta_ber_amp"))

    gates = {
        "gate_1_dber_ge_0050": gate_1_effect,
        "gate_2_p_le_005_and_ci_gt_0": gate_2_sig_ci,
        "gate_3_both_stations_and_deployments_gt_0": gate_3_stations_deps,
        "gate_4_lodo_min_gt_0_lev_le_035_drop_0501_gt_0": gate_4_stability,
        "gate_5_sep25_snr12_nobuzz_gt_0": gate_5_sensitivities,
        "gate_6_synthetic_natural_snr_gt_0": gate_6_synthetic,
    }

    if not coverage_passed:
        verdict = "INCONCLUSIVE (coverage or null-calibration gap)"
    elif (d_mean < 0.050) or (p_date > 0.05):
        verdict = "FAIL"
    elif all(gates.values()):
        verdict = "PASS"
    else:
        verdict = "INCONCLUSIVE (primary effect/p passed but secondary gate failed)"

    out_payload: dict[str, Any] = {
        "meta": {
            "cohort": cohort,
            "tracker_backend": tracker_backend,
            "decoder": decoder_str,
            "weight_scaling": "sum_to_n_samples" if scale_to_n_samples else "sum_to_n_train_dates",
            "elapsed_s": round(time.time() - t0, 2),
        },
        "calibrations": calibrations,
        "calib_all_ok": calib_all_ok,
        "counts": {
            "n_files": len(specs),
            "n_total_dates": len(all_dates),
            "n_eligible_dates": n_elig,
            "n_ble_dates": n_ble,
            "n_sav_dates": n_sav,
            "n_excluded_dates": len(excluded_dates),
            "total_eligible_pairs": tot_pairs,
            "total_eligible_same": tot_same,
            "total_eligible_diff": tot_diff,
            "exclusions": dict(tot_excl),
        },
        "eligible_dates": eligible_dates,
        "excluded_dates": excluded_dates,
        "models": {m: model_summaries[m] for m in MODEL_NAMES},
        "contrasts": {
            "delta_ber_amp": delta_ber_amp_summ,
            "delta_ber_spec": delta_ber_spec_summ,
            "delta_ber_spec_bp": delta_ber_spec_bp_summ,
            "delta_ber_amp_raw_stream": delta_ber_amp_raw_summ,
        },
        "subgroups": subgroups,
        "sensitivities": sensitivities,
        "streaming": streaming_summary,
        "permutation_null": perm_null,
        "synthetic_cross_date": synthetic_ctrl,
        "verdict": {
            "label": verdict,
            "coverage_passed": coverage_passed,
            "coverage_checks": cov_checks,
            "gates": gates,
        },
        "per_date": per_date_rows,
        "file_diagnostics": file_diag,
    }

    if cohort == "eval" and tracker_backend == "primary1060":
        if not calib_all_ok:
            out_payload["post_review_diagnostics"] = {
                "skipped": True,
                "reason": "calibration_failed",
            }
        else:
            out_payload["post_review_diagnostics"] = run_post_review_diagnostics(
                file_records=file_records,
                calibrations=calibrations,
                date_bundles=date_bundles,
                eligible_dates=eligible_dates,
                lodo=lodo,
                subgroups=subgroups,
                streaming_summary=streaming_summary,
                scale_to_n_samples=scale_to_n_samples,
            )
        out_payload["meta"]["elapsed_s"] = round(time.time() - t0, 2)

    return out_payload


# ---------------------------------------------------------------------------
# Post-Review Exploratory Diagnostics (pure NumPy/SciPy, zero sklearn)
# ---------------------------------------------------------------------------
def _roc_auc_tie_avg(y_true: np.ndarray, scores: np.ndarray) -> float:
    m1 = y_true == 1
    n1 = int(np.sum(m1))
    n0 = int(len(y_true) - n1)
    if n1 == 0 or n0 == 0:
        raise ValueError(f"Both classes required for ROC-AUC (n1={n1}, n0={n0})")
    ranks = stats.rankdata(scores, method="average")
    return float((np.sum(ranks[m1]) - n1 * (n1 + 1) / 2.0) / (n1 * n0))


def run_post_review_diagnostics(
    file_records: list[dict[str, Any]],
    calibrations: dict[str, Any],
    date_bundles: dict[str, list[dict[str, Any]]],
    eligible_dates: list[str],
    lodo: dict[str, Any],
    subgroups: dict[str, Any],
    streaming_summary: dict[str, Any],
    scale_to_n_samples: bool = True,
) -> dict[str, Any]:
    """Run all 8 scripted post-review exploratory diagnostics on primary1060 --eval."""
    if not calibrations or not all(
        c.get("passed") and c.get("L_eff_m") is not None for c in calibrations.values()
    ):
        return {
            "skipped": True,
            "reason": "calibration_failed",
        }
    t_diag = time.time()
    mod1060 = load_1060_module("primary1060")
    rec_by_filename = {rec["filename"]: rec for rec in file_records}

    # 1. SPEC vs IPI ablation (LODO M_ICI_AMP, M_ICI_AMP_IPI, M_ICI_AMP_SPEC, M_ALL)
    print("  [diag 1/8] spec_vs_ipi_ablation ...", flush=True)
    lodo_abl = run_lodo_models(
        date_bundles,
        eligible_dates,
        ("M_ICI_AMP_IPI", "M_ICI_AMP_SPEC"),
        scale_to_n_samples=scale_to_n_samples,
    )
    abl_metrics = {
        "M_ICI_AMP": lodo["metrics_by_date"]["M_ICI_AMP"],
        "M_ICI_AMP_IPI": lodo_abl["metrics_by_date"]["M_ICI_AMP_IPI"],
        "M_ICI_AMP_SPEC": lodo_abl["metrics_by_date"]["M_ICI_AMP_SPEC"],
        "M_ALL": lodo["metrics_by_date"]["M_ALL"],
    }
    abl_models: dict[str, Any] = {}
    for m_name, m_dict in abl_metrics.items():
        bers = np.array([m_dict[d]["ber"] for d in eligible_dates], dtype=np.float64)
        aucs = np.array([m_dict[d]["auc"] for d in eligible_dates], dtype=np.float64)
        abl_models[m_name] = {
            "ber": summarize_date_values(bers),
            "auc": summarize_date_values(aucs),
        }
    d_ipi_only = np.array(
        [abl_metrics["M_ICI_AMP"][d]["ber"] - abl_metrics["M_ICI_AMP_IPI"][d]["ber"] for d in eligible_dates],
        dtype=np.float64,
    )
    d_spec_only = np.array(
        [abl_metrics["M_ICI_AMP"][d]["ber"] - abl_metrics["M_ICI_AMP_SPEC"][d]["ber"] for d in eligible_dates],
        dtype=np.float64,
    )
    d_spec_bundled = np.array(
        [abl_metrics["M_ICI_AMP"][d]["ber"] - abl_metrics["M_ALL"][d]["ber"] for d in eligible_dates],
        dtype=np.float64,
    )
    bundled_mean = float(np.mean(d_spec_bundled))
    spec_vs_ipi_ablation = {
        "n_dates": len(eligible_dates),
        "models": abl_models,
        "delta_ber_ipi_only": summarize_date_values(d_ipi_only, compute_p=True),
        "delta_ber_spec_only": summarize_date_values(d_spec_only, compute_p=True),
        "delta_ber_spec_bundled": summarize_date_values(d_spec_bundled, compute_p=True),
        "spec_share_of_bundled": float(np.mean(d_spec_only) / bundled_mean) if bundled_mean > 0.0 else None,
    }

    # 2. Pure NumPy/SciPy nonlinear degree-2 polynomial + pairwise interaction LODO logistic regression
    print("  [diag 2/8] nonlinear_poly2_lodo (pure NumPy Newton-IRLS) ...", flush=True)
    poly2_model_names = ("M_ICI", "M_ICI_AMP", "M_ALL")
    y_by_date: dict[str, np.ndarray] = {}
    X_by_date: dict[str, dict[str, np.ndarray]] = {m: {} for m in poly2_model_names}
    for d in eligible_dates:
        fl = [fb for fb in date_bundles[d] if fb["pairs"] is not None]
        y_by_date[d] = np.concatenate([fb["pairs"]["y"] for fb in fl])
        for m in poly2_model_names:
            X_by_date[m][d] = np.vstack([fb["pairs"]["features"][m] for fb in fl])

    poly2_metrics_by_date: dict[str, dict[str, dict[str, float]]] = {m: {} for m in poly2_model_names}
    poly2_fit_stats: dict[str, dict[str, Any]] = {
        m: {"n_linear": 0, "n_poly2": 0, "max_iters": 0, "n_converged": 0, "max_grad_rel": 0.0}
        for m in poly2_model_names
    }
    for d_test in eligible_dates:
        tr_dates = [d for d in eligible_dates if d != d_test]
        y_tr = np.concatenate([y_by_date[d] for d in tr_dates])
        d_tr_labels: list[str] = []
        for d in tr_dates:
            d_tr_labels.extend([d] * len(y_by_date[d]))
        sw_tr = build_balanced_date_weights(d_tr_labels, y_tr, scale_to_n_samples=scale_to_n_samples)
        y_te = y_by_date[d_test]
        for m in poly2_model_names:
            X_tr = np.vstack([X_by_date[m][d] for d in tr_dates])
            X_te = X_by_date[m][d_test]
            clf_p2 = fit_poly2_logreg_irls(X_tr, y_tr, sw_tr, reg=L2_REG)
            if not clf_p2["converged"]:
                raise RuntimeError(
                    f"poly2 Newton-IRLS failed to converge on {m} held-out {d_test}: "
                    f"iters={clf_p2['n_iters']}, grad_rel={clf_p2['grad_rel']:.3e}"
                )
            p_te = predict_poly2_logreg(clf_p2, X_te)
            poly2_metrics_by_date[m][d_test] = compute_binary_metrics(y_te, p_te)
            fs = poly2_fit_stats[m]
            fs["n_linear"] = clf_p2["n_linear"]
            fs["n_poly2"] = clf_p2["n_poly2"]
            fs["max_iters"] = max(fs["max_iters"], clf_p2["n_iters"])
            fs["max_grad_rel"] = max(fs["max_grad_rel"], float(clf_p2["grad_rel"]))
            fs["n_converged"] += 1

    poly2_models_out: dict[str, Any] = {}
    for m in poly2_model_names:
        bers = np.array([poly2_metrics_by_date[m][d]["ber"] for d in eligible_dates], dtype=np.float64)
        aucs = np.array([poly2_metrics_by_date[m][d]["auc"] for d in eligible_dates], dtype=np.float64)
        briers = np.array([poly2_metrics_by_date[m][d]["brier"] for d in eligible_dates], dtype=np.float64)
        lls = np.array([poly2_metrics_by_date[m][d]["logloss"] for d in eligible_dates], dtype=np.float64)
        lin_bers = np.array([lodo["metrics_by_date"][m][d]["ber"] for d in eligible_dates], dtype=np.float64)
        diff_vs_lin = lin_bers - bers
        poly2_models_out[m] = {
            "n_linear_features": poly2_fit_stats[m]["n_linear"],
            "n_poly2_features": poly2_fit_stats[m]["n_poly2"],
            "max_newton_iters": poly2_fit_stats[m]["max_iters"],
            "max_grad_rel": poly2_fit_stats[m]["max_grad_rel"],
            "n_converged_folds": poly2_fit_stats[m]["n_converged"],
            "ber": summarize_date_values(bers),
            "auc": summarize_date_values(aucs),
            "brier": summarize_date_values(briers),
            "logloss": summarize_date_values(lls),
            "linear_ber_mean": float(np.mean(lin_bers)),
            "ber_reduction_vs_linear": summarize_date_values(diff_vs_lin, compute_p=True),
            "n_dates_beating_linear": int(np.sum(diff_vs_lin > 0.0)),
            "per_date_ber": {d: float(poly2_metrics_by_date[m][d]["ber"]) for d in eligible_dates},
        }
    p2_dber_amp = np.array(
        [poly2_metrics_by_date["M_ICI"][d]["ber"] - poly2_metrics_by_date["M_ICI_AMP"][d]["ber"] for d in eligible_dates],
        dtype=np.float64,
    )
    p2_dber_spec = np.array(
        [poly2_metrics_by_date["M_ICI_AMP"][d]["ber"] - poly2_metrics_by_date["M_ALL"][d]["ber"] for d in eligible_dates],
        dtype=np.float64,
    )
    nonlinear_poly2_lodo = {
        "method": "L2-regularized (reg=1.0) safeguarded Newton-IRLS logistic regression on standardized degree-2 polynomial + pairwise interactions (x, x^2, x_i*x_j), equal-date balanced weights, fixed threshold p >= 0.5",
        "n_dates": len(eligible_dates),
        "models": poly2_models_out,
        "contrasts": {
            "delta_ber_amp": {
                **summarize_date_values(p2_dber_amp, compute_p=True),
                "n_positive_dates": int(np.sum(p2_dber_amp > 0.0)),
            },
            "delta_ber_spec": {
                **summarize_date_values(p2_dber_spec, compute_p=True),
                "n_positive_dates": int(np.sum(p2_dber_spec > 0.0)),
            },
        },
    }

    # 3. True LODO refits excluding dates from training (drop 2019-05-01 and exclude ADEON4 SAV)
    print("  [diag 3/8] true_lodo_refits ...", flush=True)
    true_lodo_refits = {
        "drop_2019_05_01_refit": {
            **subgroups.get("drop_2019_05_01_refit", {}),
            "post_hoc_delta_ber_amp_mean": float(subgroups["drop_2019_05_01"]["delta_ber_amp"]["mean"]),
        },
        "exclude_adeon4_sav_refit": {
            **subgroups.get("exclude_ADEON4_SAV_refit", {}),
            "post_hoc_delta_ber_amp_mean": float(subgroups["exclude_ADEON4_SAV"]["delta_ber_amp"]["mean"]),
        },
    }

    # 4. Same-elevation residual |Δel| & idealized flat-seabed Lloyd's mirror model
    print("  [diag 4/8] same_elevation_lloyds_mirror ...", flush=True)
    fb_bp = _FREQS_256[_MASK_BP]
    bp_bin_masks = _build_subband_masks(fb_bp, 2000.0, 7500.0, 10)
    lloyd_heights = (0.5, 1.0, 2.0)
    refl_coeff = 0.6
    same_el_dates: list[str] = []
    med_same_list: list[float] = []
    med_diff_list: list[float] = []
    auc_del_list: list[float] = []
    lloyd_aucs: dict[float, list[float]] = {h: [] for h in lloyd_heights}

    for d in eligible_dates:
        fl = [fb for fb in date_bundles[d] if fb["pairs"] is not None]
        if not fl:
            continue
        fb = fl[0]
        rec = rec_by_filename[fb["filename"]]
        c_mps = float(rec["c_mps"])
        pr = fb["pairs"]
        mask = pr["same_el"]
        y_s = pr["y"][mask]
        if int(np.sum(y_s == 1)) < 20 or int(np.sum(y_s == 0)) < 20:
            continue
        same_el_dates.append(d)
        del_s = pr["del_abs"][mask]
        med_same_list.append(float(np.median(del_s[y_s == 1])))
        med_diff_list.append(float(np.median(del_s[y_s == 0])))
        auc_del_list.append(_roc_auc_tie_avg(y_s, -del_s))

        ov_el = pr["ov_el"]
        ui = pr["ov_i"][mask]
        vi = pr["ov_j"][mask]
        sin_el = np.sin(np.radians(ov_el))
        for h_m in lloyd_heights:
            tau = 2.0 * h_m * sin_el / c_mps
            h2 = 1.0 + refl_coeff * refl_coeff + 2.0 * refl_coeff * np.cos(2.0 * math.pi * fb_bp[None, :] * tau[:, None])
            p_norm = h2 / np.sum(h2, axis=1, keepdims=True)
            sp_vecs = np.column_stack(
                [10.0 * np.log10(np.mean(p_norm[:, bm], axis=1) + 1e-12) for bm in bp_bin_masks]
            )
            sp_vecs -= np.mean(sp_vecs, axis=1, keepdims=True)
            dists = np.linalg.norm(sp_vecs[vi] - sp_vecs[ui], axis=1)
            lloyd_aucs[h_m].append(_roc_auc_tie_avg(y_s, -dists))

    med_diff_deg_mean: float | None = float(np.mean(med_diff_list)) if med_diff_list else None
    phase_7p5k_ble = float(2.0 * math.pi * 7500.0 * (2.0 * 0.5 * math.sin(math.radians(1.9)) / 1494.2))
    phase_7p5k_sav = float(2.0 * math.pi * 7500.0 * (2.0 * 0.5 * math.sin(math.radians(1.9)) / 1488.1))
    if med_diff_deg_mean is not None:
        phase_7p5k_ble_med: float | None = float(
            2.0 * math.pi * 7500.0 * (2.0 * 0.5 * math.sin(math.radians(med_diff_deg_mean)) / 1494.2)
        )
        phase_7p5k_sav_med: float | None = float(
            2.0 * math.pi * 7500.0 * (2.0 * 0.5 * math.sin(math.radians(med_diff_deg_mean)) / 1488.1)
        )
    else:
        phase_7p5k_ble_med = None
        phase_7p5k_sav_med = None
    same_elevation_lloyds_mirror = {
        "n_dates": len(same_el_dates),
        "dates": same_el_dates,
        "reflection_coeff_R": refl_coeff,
        "median_abs_del_same_deg": summarize_date_values(np.asarray(med_same_list, dtype=np.float64)),
        "median_abs_del_diff_deg": summarize_date_values(np.asarray(med_diff_list, dtype=np.float64)),
        "auc_neg_abs_del": summarize_date_values(np.asarray(auc_del_list, dtype=np.float64)),
        "lloyds_mirror_auc_by_height_m": {
            f"{h_m:.1f}": summarize_date_values(np.asarray(lloyd_aucs[h_m], dtype=np.float64))
            for h_m in lloyd_heights
        },
        "phase_shift_7p5khz_del1p9deg_h0p5m_rad": {
            "BLE_1494p2_mps": phase_7p5k_ble,
            "SAV_1488p1_mps": phase_7p5k_sav,
        },
        "phase_shift_7p5khz_med_diff_h0p5m_rad": {
            "med_diff_deg": med_diff_deg_mean,
            "BLE_1494p2_mps": phase_7p5k_ble_med,
            "SAV_1488p1_mps": phase_7p5k_sav_med,
        },
    }

    # 5. Raw mono-Ch1 trigger streaming AMP stress test (scored at known overlap times)
    print("  [diag 5/8] raw_mono_ch1_trigger_streaming ...", flush=True)
    stream_metric_keys = (
        "hungarian_acc",
        "ari",
        "false_split_rate",
        "switch_rate",
        "purity",
        "completeness",
        "f1",
    )
    raw_win64_per_date: dict[str, list[float]] = {k: [] for k in stream_metric_keys}
    raw_exact_per_date: dict[str, list[float]] = {k: [] for k in stream_metric_keys}
    n_sw_scored = 0
    n_raw_trig_scored = 0
    n_ov_total = 0
    n_exact_matches = 0
    max_align_err_s = 0.0

    for d in eligible_dates:
        fl = [fb for fb in date_bundles[d] if fb["pairs"] is not None]
        if not fl:
            continue
        fb = fl[0]
        rec = rec_by_filename[fb["filename"]]
        n_sw_scored += int(fb["n_sw_clicks"])
        mono_ts = np.sort(np.asarray(rec["raw_trig_ts"], dtype=np.float64))
        n_raw_trig_scored += int(len(mono_ts))
        mono_sidx = np.rint(mono_ts * FS).astype(np.int64)
        env0 = rec["env0"]
        n_tot = len(env0)

        amp_win64 = np.empty(len(mono_sidx), dtype=np.float64)
        for k_idx, c_s in enumerate(mono_sidx):
            ci = int(c_s)
            amp_win64[k_idx] = 20.0 * math.log10(
                float(np.max(env0[max(0, ci - 64) : min(n_tot, ci + 64)])) + 1e-12
            )
        amp_exact_pk = 20.0 * np.log10(env0[np.clip(mono_sidx, 0, n_tot - 1)].astype(np.float64) + 1e-12)

        tr_win64, _ = run_streaming_tracker(mono_ts, mode="AMP", amp_pk_db=amp_win64)
        tr_exact, _ = run_streaming_tracker(mono_ts, mode="AMP", amp_pk_db=amp_exact_pk)

        ov_ts = fb["pairs"]["ov_ts"]
        ov_sidx = fb["pairs"]["ov_sidx"]
        ov_wid = fb["pairs"]["ov_wid"]
        n_ov_total += int(len(ov_ts))

        pos_r = np.clip(np.searchsorted(mono_ts, ov_ts), 0, len(mono_ts) - 1)
        pos_l = np.maximum(pos_r - 1, 0)
        d_r = np.abs(mono_ts[pos_r] - ov_ts)
        d_l = np.abs(mono_ts[pos_l] - ov_ts)
        best_pos = np.where(d_l < d_r, pos_l, pos_r)
        err_s = np.abs(mono_ts[best_pos] - ov_ts)
        max_align_err_s = max(max_align_err_s, float(np.max(err_s)))
        n_exact_matches += int(np.sum(mono_sidx[best_pos] == ov_sidx))

        sc_win64 = score_streaming_assignment(ov_wid, tr_win64[best_pos])
        sc_exact = score_streaming_assignment(ov_wid, tr_exact[best_pos])
        for k in stream_metric_keys:
            raw_win64_per_date[k].append(float(sc_win64[k]))
            raw_exact_per_date[k].append(float(sc_exact[k]))

    raw_mono_ch1_trigger_streaming = {
        "n_dates": len(eligible_dates),
        "n_sw_clicks_scored_dates": n_sw_scored,
        "n_raw_mono_triggers_scored_dates": n_raw_trig_scored,
        "sw_fraction_of_raw_triggers": float(n_sw_scored / max(n_raw_trig_scored, 1)),
        "n_overlap_clicks_total": n_ov_total,
        "n_exact_peak_sample_matches": n_exact_matches,
        "max_align_err_s": max_align_err_s,
        "win64_amp_pk": {
            k: summarize_date_values(np.asarray(raw_win64_per_date[k], dtype=np.float64))
            for k in stream_metric_keys
        },
        "exact_peak_sample": {
            k: summarize_date_values(np.asarray(raw_exact_per_date[k], dtype=np.float64))
            for k in stream_metric_keys
        },
        "cleaned_all_sw_amp_baseline": {
            k: streaming_summary["AMP"][k] for k in stream_metric_keys
        },
    }

    # 6. Leave-one-date-out 6-DOF calibration perturbation on amar679
    print("  [diag 6/8] amar679_lodo_calibration ...", flush=True)
    amar679_recs = [rec for rec in file_records if rec["amar"] == "amar679"]
    cal_full_679 = calibrations["amar679"]
    c_679 = float(amar679_recs[0]["c_mps"])
    lodo_679_rows: dict[str, Any] = {}
    for drop_d in ("2020-05-03", "2020-04-12", "2020-09-28", "2020-04-02"):
        cl_sub = [c for rec in amar679_recs if rec["date"] != drop_d for c in rec["coh"]]
        cal_sub = mod1060.calibrate_deployment_geometry(cl_sub, c_679, strict=False)
        phys_symdiff_tot = 0
        changed_sw_files: dict[str, Any] = {}
        for rec in amar679_recs:
            if rec["date"] == drop_d:
                continue
            p_full = mod1060.invert_3d_phys_clicks(rec["coh"], c_679, cal_full_679["L_eff_m"])
            p_sub = mod1060.invert_3d_phys_clicks(rec["coh"], c_679, cal_sub["L_eff_m"])
            s_full = {round(c["t_s"], 6) for c in p_full}
            s_sub = {round(c["t_s"], 6) for c in p_sub}
            symdiff = len(s_full ^ s_sub)
            phys_symdiff_tot += symdiff
            if symdiff > 0:
                cl_pert = mod1060.cluster_whales_no_chaining(p_sub, mod1060.track_whales_3d(p_sub))
                sw_pert = [
                    w for w in cl_pert
                    if mod1060.classify_track_species(rec["x_raw0"], rec["p_floor"], w["ts"])["cls"] == "SW"
                ]
                orig_sw_tracks = len(rec["sw_tracks"])
                orig_sw_clicks = sum(len(tr["ts"]) for tr in rec["sw_tracks"])
                pert_sw_tracks = len(sw_pert)
                pert_sw_clicks = sum(len(w["primary_idxs"]) for w in sw_pert)
                if pert_sw_tracks != orig_sw_tracks or pert_sw_clicks != orig_sw_clicks:
                    changed_sw_files[rec["date"]] = {
                        "phys_symdiff": symdiff,
                        "orig_sw_tracks": orig_sw_tracks,
                        "orig_sw_clicks": orig_sw_clicks,
                        "perturbed_sw_tracks": pert_sw_tracks,
                        "perturbed_sw_clicks": pert_sw_clicks,
                    }
        lodo_679_rows[drop_d] = {
            "L_eff_m": float(cal_sub["L_eff_m"]),
            "L_eff_cm": round(float(cal_sub["L_eff_m"]) * 100.0, 2),
            "rob_cv_pct": float(cal_sub["rob_cv_pct"]),
            "arm_leg_cv_pct": float(cal_sub["arm_leg_cv_pct"]),
            "passed": bool(cal_sub["passed"]),
            "symdiff_phys_clicks": int(phys_symdiff_tot),
            "changed_sw_files": changed_sw_files,
        }
    amar679_lodo_calibration = {
        "full_calibration": {
            "L_eff_m": float(cal_full_679["L_eff_m"]),
            "L_eff_cm": round(float(cal_full_679["L_eff_m"]) * 100.0, 2),
            "rob_cv_pct": float(cal_full_679["rob_cv_pct"]),
            "arm_leg_cv_pct": float(cal_full_679["arm_leg_cv_pct"]),
            "passed": bool(cal_full_679["passed"]),
        },
        "leave_one_date_out": lodo_679_rows,
    }

    # 7. amar384 Ch1 vs Ch4 tau_13 asymmetry, 2020-06-08 X<->Z swap, and checker1060 O(2) median shift
    print("  [diag 7/8] amar384_tau13_and_xz_swap_and_o2_median ...", flush=True)
    amar384_coh = [c for rec in file_records if rec["amar"] == "amar384" for c in rec["coh"]]
    hi384 = np.asarray(
        [
            c["tau_phat"]
            for c in amar384_coh
            if c["min_snr_db"] >= 12.0 and c["min_env_r"] >= 0.78 and c["min_wav_r"] >= 0.50 and c["clos_ms"] <= 0.025
        ],
        dtype=np.float64,
    )
    amar384_arm_asymmetry: dict[str, Any] = {"n_calib_clicks": int(len(hi384)), "arms": {}}
    for arm_idx, arm_name in ((0, "Ch1"), (1, "Ch2"), (3, "Ch4")):
        if arm_idx < 2:
            t_ac = hi384[:, mod1060.PAIR_IDX[(arm_idx, 2)]]
        else:
            t_ac = -hi384[:, mod1060.PAIR_IDX[(2, arm_idx)]]
        p05, p50, p95 = [float(x) for x in np.percentile(t_ac, [5, 50, 95])]
        passes = bool((p95 >= 0.10) and ((p95 + p05) >= 0.05))
        amar384_arm_asymmetry["arms"][arm_name] = {
            "p05_ms": p05,
            "p50_ms": p50,
            "p95_ms": p95,
            "p95_plus_p05_ms": p95 + p05,
            "passes_upper_hemisphere_check": passes,
        }

    rec0608 = next(rec for rec in file_records if rec["date"] == "2020-06-08")
    phys0608 = mod1060.invert_3d_phys_clicks(rec0608["coh"], rec0608["c_mps"], calibrations["amar705"]["L_eff_m"])
    cl_orig_0608 = mod1060.cluster_whales_no_chaining(phys0608, mod1060.track_whales_3d(phys0608))
    phys0608_xz = []
    for c in phys0608:
        u2 = np.array([c["u"][2], c["u"][1], c["u"][0]], dtype=np.float64)
        az2 = float(math.degrees(math.atan2(u2[1], u2[0])) % 360.0)
        el2 = float(math.degrees(math.asin(max(-1.0, min(1.0, float(u2[2]))))))
        phys0608_xz.append({**c, "u": u2, "az_deg": az2, "el_deg": el2})
    cl_xz_0608 = mod1060.cluster_whales_no_chaining(phys0608_xz, mod1060.track_whales_3d(phys0608_xz))
    xz_swap_2020_06_08 = {
        "date": "2020-06-08",
        "orig_n_clusters": int(len(cl_orig_0608)),
        "orig_n_clicks": int(sum(len(w["primary_idxs"]) for w in cl_orig_0608)),
        "xz_swap_n_clusters": int(len(cl_xz_0608)),
        "xz_swap_n_clicks": int(sum(len(w["primary_idxs"]) for w in cl_xz_0608)),
    }

    alt1060 = load_1060_module("checker1060")

    def _run_o2_median_fixture(phi_deg: float, az_b: float = 9.95) -> tuple[float, float, int]:
        rng_o2 = np.random.default_rng(0)
        ta = np.cumsum(rng_o2.uniform(0.25, 0.65, 21))
        tb = np.cumsum(rng_o2.uniform(0.30, 0.72, 21))
        clicks = []
        for idx_k in range(21):
            for az0, el0, t_s in (
                ([-2.0, 0.0, 2.0][idx_k % 3], [35.0, 38.0, 34.0][idx_k % 3], float(ta[idx_k])),
                (az_b, 15.0, float(tb[idx_k])),
            ):
                az = az0 + phi_deg
                u = _unit_vec(az, el0)
                clicks.append(alt1060.BearingClick(int(round(t_s * FS)), t_s, u, az, el0, 1.0, 0.0, 20.0))
        tracks = alt1060.track_clicks_3d(clicks)
        tr_a = max(tracks, key=lambda tr: float(tr.el_deg))
        tr_b = min(tracks, key=lambda tr: float(tr.el_deg))
        rel_a = ((float(tr_a.az_deg) - phi_deg + 180.0) % 360.0) - 180.0
        rel_b = ((float(tr_b.az_deg) - phi_deg + 180.0) % 360.0) - 180.0
        n_cl = len(alt1060.collapse_multipath(tracks))
        return rel_a, rel_b, int(n_cl)

    rel_a0, rel_b0, ncl_0 = _run_o2_median_fixture(0.0, az_b=9.95)
    rel_a45, rel_b45, ncl_45 = _run_o2_median_fixture(45.0, az_b=9.95)
    checker1060_o2_median_rotation_shift = {
        "az_b_deg": 9.95,
        "phi0_track_a_rel_az_deg": rel_a0,
        "phi45_track_a_rel_az_deg": rel_a45,
        "az_shift_45deg": float(rel_a45 - rel_a0),
        "phi0_track_b_rel_az_deg": rel_b0,
        "phi45_track_b_rel_az_deg": rel_b45,
        "n_clusters_phi0": ncl_0,
        "n_clusters_phi45": ncl_45,
    }

    amar384_tau13_and_xz_swap_and_o2_median = {
        "amar384_arm_asymmetry": amar384_arm_asymmetry,
        "xz_swap_2020_06_08": xz_swap_2020_06_08,
        "checker1060_o2_median_rotation_shift": checker1060_o2_median_rotation_shift,
    }

    # 8. Literal Plan:80 unscaled date-weights sensitivity (sum = n_train_dates = 15.0, reg = 1.0)
    print("  [diag 8/8] unscaled_date_weights_lodo ...", flush=True)
    lodo_unsc = run_lodo_models(
        date_bundles,
        eligible_dates,
        MODEL_NAMES,
        scale_to_n_samples=False,
    )
    unsc_models: dict[str, Any] = {}
    for m in MODEL_NAMES:
        bers = np.array([lodo_unsc["metrics_by_date"][m][d]["ber"] for d in eligible_dates], dtype=np.float64)
        aucs = np.array([lodo_unsc["metrics_by_date"][m][d]["auc"] for d in eligible_dates], dtype=np.float64)
        unsc_models[m] = {
            "n_converged_folds": lodo_unsc["fit_stats"][m]["n_converged_folds"],
            "max_newton_iters": lodo_unsc["fit_stats"][m]["max_iters"],
            "max_grad_rel": lodo_unsc["fit_stats"][m]["max_grad_rel"],
            "ber": summarize_date_values(bers),
            "auc": summarize_date_values(aucs),
        }
    unsc_dber_amp = np.array(
        [
            lodo_unsc["metrics_by_date"]["M_ICI"][d]["ber"]
            - lodo_unsc["metrics_by_date"]["M_ICI_AMP"][d]["ber"]
            for d in eligible_dates
        ],
        dtype=np.float64,
    )
    unsc_dber_spec = np.array(
        [
            lodo_unsc["metrics_by_date"]["M_ICI_AMP"][d]["ber"]
            - lodo_unsc["metrics_by_date"]["M_ALL"][d]["ber"]
            for d in eligible_dates
        ],
        dtype=np.float64,
    )
    unsc_amp_summ = summarize_date_values(unsc_dber_amp, compute_p=True)
    unsc_amp_summ["n_positive_dates"] = int(np.sum(unsc_dber_amp > 0.0))
    unsc_amp_summ["max_leverage_date"] = eligible_dates[unsc_amp_summ["max_leverage_idx"]]
    unsc_spec_summ = summarize_date_values(unsc_dber_spec, compute_p=True)
    unsc_spec_summ["n_positive_dates"] = int(np.sum(unsc_dber_spec > 0.0))
    unsc_spec_summ["max_leverage_date"] = eligible_dates[unsc_spec_summ["max_leverage_idx"]]
    fold_train_counts = [
        sum(sum(fb["n_pairs"] for fb in date_bundles[d_tr]) for d_tr in eligible_dates if d_tr != d_te)
        for d_te in eligible_dates
    ]
    mean_train_pairs = float(np.mean(fold_train_counts))
    weight_sum_unscaled = float(len(eligible_dates) - 1)
    unscaled_date_weights_lodo = {
        "method": "Literal Plan:80 per-date balanced weights (0.5/n_same, 0.5/n_diff; unscaled sum = n_train_dates) with L2 reg = 1.0",
        "n_dates": len(eligible_dates),
        "weight_sum_per_fold": weight_sum_unscaled,
        "scaled_weight_sum_mean_per_fold": mean_train_pairs,
        "effective_l2_scale_factor": float(mean_train_pairs / weight_sum_unscaled),
        "models": unsc_models,
        "contrasts": {
            "delta_ber_amp": unsc_amp_summ,
            "delta_ber_spec": unsc_spec_summ,
        },
    }

    return {
        "elapsed_s": round(time.time() - t_diag, 2),
        "spec_vs_ipi_ablation": spec_vs_ipi_ablation,
        "nonlinear_poly2_lodo": nonlinear_poly2_lodo,
        "true_lodo_refits": true_lodo_refits,
        "same_elevation_lloyds_mirror": same_elevation_lloyds_mirror,
        "raw_mono_ch1_trigger_streaming": raw_mono_ch1_trigger_streaming,
        "amar679_lodo_calibration": amar679_lodo_calibration,
        "amar384_tau13_and_xz_swap_and_o2_median": amar384_tau13_and_xz_swap_and_o2_median,
        "unscaled_date_weights_lodo": unscaled_date_weights_lodo,
    }


# ---------------------------------------------------------------------------
# Control 5: --power-check (Dev-Calibrated Power & Precision)
# ---------------------------------------------------------------------------
def run_power_check() -> dict[str, Any]:
    arr = np.asarray(DEV_DBER_AMP, dtype=np.float64)
    mean_dev = float(np.mean(arr))
    sd_dev = float(np.std(arr, ddof=1))

    rows: dict[str, Any] = {}
    for n in (12, 16, 18):
        df = n - 1
        se = sd_dev / math.sqrt(float(n))
        t_crit = float(stats.t.ppf(0.975, df=df))
        ci_half = t_crit * se

        def _power(delta: float) -> float:
            nc = delta / se
            # Exact two-sided noncentral-t power via chi-square mixture over Z ~ N(nc, 1)
            def _integrand(v: float) -> float:
                s = t_crit * math.sqrt(v / float(df))
                p_tail = float(stats.norm.sf(s - nc) + stats.norm.cdf(-s - nc))
                return p_tail * float(stats.chi2.pdf(v, df=df))

            val, _ = integrate.quad(_integrand, 0.0, np.inf, epsabs=1e-11, epsrel=1e-11)
            return float(val)

        # Solve for exact 80%-power MDE via Brent root-finding
        mde_80 = float(optimize.brentq(lambda d: _power(d) - 0.80, 1e-5, 10.0 * se))
        rows[f"N_{n}"] = {
            "n_dates": n,
            "df": df,
            "se": se,
            "ci95_half_width": ci_half,
            "mde_80_power": mde_80,
            "power_at_0050": _power(0.050),
            "power_at_dev_mean": _power(mean_dev),
        }

    return {
        "dev_deltas": list(DEV_DBER_AMP),
        "dev_mean": mean_dev,
        "dev_sd": sd_dev,
        "dev_df": len(arr) - 1,
        "projections": rows,
    }


# ---------------------------------------------------------------------------
# Comprehensive --selftest (Zero External Files)
# ---------------------------------------------------------------------------
def _synth_plane_wave(
    buf: np.ndarray,
    t_s: float,
    u: np.ndarray,
    wave: np.ndarray,
    P: np.ndarray,
    c_mps: float,
    amp: float,
) -> None:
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


def _make_distinct_sw_templates() -> tuple[np.ndarray, np.ndarray]:
    n = 512
    t = (np.arange(n) - n // 2) / float(FS)
    env_a = np.exp(-0.5 * (t / 0.00075) ** 2)
    env_a_ipi = np.exp(-0.5 * ((t - 0.0028) / 0.00055) ** 2)
    wa = (
        env_a * (
            0.90 * np.cos(2 * math.pi * 1400 * t + 0.3)
            + 1.00 * np.cos(2 * math.pi * 2300 * t + 1.4)
            + 0.55 * np.cos(2 * math.pi * 3400 * t + 2.7)
            + 0.25 * np.cos(2 * math.pi * 4900 * t + 4.1)
        )
        + 0.45 * env_a_ipi * np.cos(2 * math.pi * 2300 * (t - 0.0028) + 0.8)
    )
    wa /= np.max(np.abs(wa))

    env_b = np.exp(-0.5 * (t / 0.00070) ** 2)
    env_b_ipi = np.exp(-0.5 * ((t - 0.0046) / 0.00055) ** 2)
    wb = (
        env_b * (
            0.55 * np.cos(2 * math.pi * 1650 * t + 0.9)
            + 0.70 * np.cos(2 * math.pi * 2900 * t + 2.1)
            + 1.00 * np.cos(2 * math.pi * 4100 * t + 0.5)
            + 0.45 * np.cos(2 * math.pi * 5400 * t + 3.2)
        )
        + 0.45 * env_b_ipi * np.cos(2 * math.pi * 4100 * (t - 0.0046) + 1.2)
    )
    wb /= np.max(np.abs(wb))
    return wa, wb


def _unit_vec(az_deg: float, el_deg: float) -> np.ndarray:
    a, e = math.radians(az_deg), math.radians(el_deg)
    return np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)], dtype=np.float64)


def run_selftest() -> dict[str, Any]:
    print("=== RUNNING BLIND CHECKER --selftest ===", flush=True)
    mod1060 = load_1060_module("primary1060")
    checks: dict[str, Any] = {}

    # 1. Independent flac -dc 24-bit PCM decoder vs soundfile bit-exact check (strict: no silent skip)
    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        if not shutil.which("flac"):
            raise RuntimeError("flac CLI required for independent decoding")
        if sf is None:
            raise RuntimeError("soundfile required to verify flac -dc 24-bit parity in --selftest")
        rng_f = np.random.default_rng(7)
        syn_pcm = (rng_f.integers(-4000000, 4000000, size=(16000, 4)) / 8388608.0).astype(np.float32)
        fpath = td_path / "test_24bit.flac"
        sf.write(str(fpath), syn_pcm, FS, subtype="PCM_24", format="FLAC")
        a_flac, dec_name, _ = verify_and_decode_flac(fpath, prefer_flac_cli=True)
        a_sf, sr_sf = sf.read(str(fpath), dtype="float32", always_2d=True)
        max_diff = float(np.max(np.abs(a_flac - a_sf)))
        assert dec_name == "flac-dc-24bit", f"Expected flac-dc-24bit, got {dec_name}"
        assert sr_sf == FS and max_diff == 0.0, f"flac-dc vs soundfile diff={max_diff}"
        # Verify 16-bit FLAC reports actual bit depth (not hardcoded 24bit)
        fpath16 = td_path / "test_16bit.flac"
        sf.write(str(fpath16), syn_pcm[:4000], FS, subtype="PCM_16", format="FLAC")
        _, dec16, _ = verify_and_decode_flac(fpath16, prefer_flac_cli=True)
        assert dec16 == "flac-dc-16bit", f"Expected flac-dc-16bit, got {dec16}"
        # Verify missing flac fails loudly with RuntimeError (never silent soundfile fallback)
        orig_which = shutil.which
        missing_flac_raised = False
        try:
            shutil.which = lambda _cmd: None  # type: ignore[assignment]
            try:
                verify_and_decode_flac(fpath, prefer_flac_cli=True)
            except RuntimeError as exc:
                missing_flac_raised = "flac CLI required for independent decoding" in str(exc)
        finally:
            shutil.which = orig_which
        assert missing_flac_raised, "Missing flac CLI did NOT fail loudly!"
        checks["flac_dc_24bit_exact"] = {
            "passed": True,
            "max_abs_diff": max_diff,
            "missing_flac_loud_fail": True,
        }
        print(
            f"  [PASS] flac -dc 24-bit PCM bit-exact parity (max_diff={max_diff}) & loud missing-flac guard",
            flush=True,
        )

        # 2. SHA-256 verification & loud tamper failure check
        dummy = td_path / "dummy.flac"
        dummy.write_bytes(b"ADEON_BLIND_CHECKER_SHA256_TEST_PAYLOAD")
        good_sha = compute_sha256(dummy)
        man = td_path / "test.sha256"
        man.write_text(f"{good_sha}  dummy.flac\n", encoding="utf-8")
        smap = load_sha256_manifest(man)
        assert smap["dummy.flac"] == good_sha
        # Tamper 1 byte -> must raise ValueError loudly
        dummy.write_bytes(b"ADEON_BLIND_CHECKER_SHA256_TEST_PAYLOAE")
        tamper_raised = False
        try:
            verify_and_decode_flac(dummy, expected_sha=smap["dummy.flac"])
        except ValueError as exc:
            tamper_raised = "SHA-256 mismatch" in str(exc)
        assert tamper_raised, "SHA-256 tamper did NOT fail loudly!"
        checks["sha256_tamper_loud_fail"] = {"passed": True}
        print("  [PASS] SHA-256 manifest parsing & 1-byte tamper loud failure", flush=True)

    # 3. Synthetic 4-ch 2-whale audio + #1127 O(3) & O(2) invariance + gain invariance + no-future-leakage
    rng = np.random.default_rng(2026)
    c_mps = 1494.2
    L_true = 0.490
    P, _, _ = mod1060.build_orthogonal_geometry(L_true)
    dur_s = 120.0
    n_samp = int(dur_s * FS)
    wa, wb = _make_distinct_sw_templates()

    # Wenz-like ambient noise
    white = rng.standard_normal((n_samp, 4))
    Ff = np.fft.rfft(white, axis=0)
    freqs_n = np.fft.rfftfreq(n_samp, d=1.0 / FS)
    wenz = 1.0 / np.maximum(freqs_n / 500.0, 0.25) ** 0.85
    wenz[0] = 0.0
    buf = np.fft.irfft(Ff * wenz[:, None], n=n_samp, axis=0)
    buf = (buf / (np.std(buf) + 1e-12) * 0.012).astype(np.float64)

    # Whale A: az=40 deg, el=+18 deg, ICI ~ 0.62 s, loud (amp=0.75)
    # Whale B: az=145 deg, el=+32 deg, ICI ~ 0.81 s, quieter (amp=0.22 -> ~10.6 dB softer)
    # Plus extra calibration clicks spanning azimuth/elevation so 6-DOF ellipsoid is well-conditioned
    u_a = _unit_vec(40.0, 18.0)
    u_b = _unit_vec(145.0, 32.0)
    ts_a = []
    t = 4.0
    while t < 114.0:
        ts_a.append(t)
        t += 0.62 + float(rng.uniform(-0.025, 0.025))
    ts_b = []
    t = 4.35
    while t < 114.0:
        ts_b.append(t)
        t += 0.81 + float(rng.uniform(-0.030, 0.030))

    # Avoid exact <12 ms collisions in synthetic fixture
    ts_b = [tb for tb in ts_b if all(abs(tb - ta) >= 0.025 for ta in ts_a)]
    for ta in ts_a:
        _synth_plane_wave(buf, ta, u_a, wa, P, c_mps, amp=0.75)
    for tb in ts_b:
        _synth_plane_wave(buf, tb, u_b, wb, P, c_mps, amp=0.14)

    # Inject brief multi-azimuth calibration clicks strictly at [0.8, 3.8] s & [115, 118.5] s
    # (spanning >= 6 directions on the upper hemisphere so 6-DOF ellipsoid is well-conditioned,
    #  with < 20 clicks per direction so they do NOT form extra SW tracks!)
    cal_dirs = [
        _unit_vec(20.0, 48.0),
        _unit_vec(95.0, 22.0),
        _unit_vec(190.0, 58.0),
        _unit_vec(255.0, 15.0),
        _unit_vec(315.0, 42.0),
        _unit_vec(65.0, 68.0),
    ]
    cal_times = list(np.arange(0.8, 3.8, 0.09)) + list(np.arange(115.0, 118.6, 0.09))
    for k_c, tc in enumerate(cal_times):
        _synth_plane_wave(buf, float(tc), cal_dirs[k_c % len(cal_dirs)], wa, P, c_mps, amp=0.55)

    x_syn = buf.astype(np.float32)
    x_bp, env = mod1060.preprocess_bandpass_env(x_syn)
    coh, n_trig = mod1060.detect_coherent_clicks(x_bp, env)
    cal = mod1060.calibrate_deployment_geometry(coh, c_mps, strict=True)
    phys = mod1060.invert_3d_phys_clicks(coh, c_mps, cal["L_eff_m"])
    major = mod1060.track_whales_3d(phys)
    clusters = mod1060.cluster_whales_no_chaining(phys, major)
    p_floor = mod1060.quiet_floor_psd(x_syn[:, 0])
    sw_tr = []
    sw_pidxs = []
    for w in clusters:
        if mod1060.classify_track_species(x_syn[:, 0], p_floor, w["ts"])["cls"] == "SW":
            pidxs = w["primary_idxs"]
            sw_pidxs.append(pidxs)
            sw_tr.append({
                "ts": w["ts"],
                "us": w["us"],
                "azs": w["azs"],
                "els": w["els"],
                "snrs": np.array([phys[i]["min_snr_db"] for i in pidxs], dtype=np.float64),
                "sample_idxs": np.array([int(round(phys[i]["t_s"] * FS)) for i in pidxs], dtype=np.int64),
            })
    assert len(sw_tr) >= 2, f"Expected >= 2 synthetic SW tracks, got {len(sw_tr)}"

    # 3a. #1127 O(3) invariance (proper rotation + improper reflection + signed axis permutation)
    Q_rand, _ = np.linalg.qr(rng.standard_normal((3, 3)))
    Q_rot = Q_rand if np.linalg.det(Q_rand) > 0 else -Q_rand
    Q_ref = -Q_rot  # det = -1 improper orthogonal reflection
    Q_perm = np.array([[0.0, 0.0, -1.0], [1.0, 0.0, 0.0], [0.0, -1.0, 0.0]], dtype=np.float64)
    base_U = np.array([c["u"] for c in phys], dtype=np.float64)
    base_dot = base_U @ base_U.T
    base_ang = np.degrees(np.arccos(np.clip(base_dot, -1.0, 1.0)))
    max_o3_dot_err = 0.0
    max_o3_ang_err = 0.0
    for Q in (Q_rot, Q_ref, Q_perm):
        rot_phys = []
        for c in phys:
            u_q = Q @ c["u"]
            rot_phys.append(dict(c, u=u_q))
        rot_U = np.array([c["u"] for c in rot_phys], dtype=np.float64)
        rot_dot = rot_U @ rot_U.T
        rot_ang = np.degrees(np.arccos(np.clip(rot_dot, -1.0, 1.0)))
        max_o3_dot_err = max(max_o3_dot_err, float(np.max(np.abs(rot_dot - base_dot))))
        max_o3_ang_err = max(max_o3_ang_err, float(np.max(np.abs(rot_ang - base_ang))))
        rot_major = mod1060.track_whales_3d(rot_phys)
        assert rot_major == major, "track_whales_3d failed O(3) invariance!"
    assert max_o3_dot_err < 1e-13, f"O(3) pairwise dot-product drift: {max_o3_dot_err}"
    assert max_o3_ang_err < 1e-4, f"O(3) pairwise angle drift: {max_o3_ang_err}"
    checks["o3_invariance_1127"] = {
        "passed": True,
        "max_dot_err": max_o3_dot_err,
        "max_ang_err_deg": max_o3_ang_err,
    }
    print(
        f"  [PASS] #1127 O(3) rotation/reflection/axis-perm invariance "
        f"(max_dot_err={max_o3_dot_err:.2e}, max_ang_err={max_o3_ang_err:.2e} deg)",
        flush=True,
    )

    # 3b. Horizontal O(2) waveform-level invariance: swap Ch2 (idx 1) <-> Ch4 (idx 3) in raw 4-ch audio!
    x_swap = x_syn[:, [0, 3, 2, 1]].copy()
    xb_s, ev_s = mod1060.preprocess_bandpass_env(x_swap)
    coh_s, _ = mod1060.detect_coherent_clicks(xb_s, ev_s)
    cal_s = mod1060.calibrate_deployment_geometry(coh_s, c_mps, strict=True)
    phys_s = mod1060.invert_3d_phys_clicks(coh_s, c_mps, cal_s["L_eff_m"])
    maj_s = mod1060.track_whales_3d(phys_s)
    cl_s = mod1060.cluster_whales_no_chaining(phys_s, maj_s)
    sw_tr_s = []
    for w in cl_s:
        if mod1060.classify_track_species(x_swap[:, 0], p_floor, w["ts"])["cls"] == "SW":
            pidxs = w["primary_idxs"]
            sw_tr_s.append({
                "ts": w["ts"],
                "us": w["us"],
                "azs": w["azs"],
                "els": w["els"],
                "snrs": np.array([phys_s[i]["min_snr_db"] for i in pidxs], dtype=np.float64),
                "sample_idxs": np.array([int(round(phys_s[i]["t_s"] * FS)) for i in pidxs], dtype=np.int64),
            })

    raw_ts_syn = extract_raw_ch1_triggers_primary1060(env[:, 0])
    fb_orig = build_file_attribution_bundle(
        "2099-01-01", "SYN", "SYN", "syn0", "syn.flac", sw_tr, set(), x_syn[:, 0], x_bp[:, 0], env[:, 0], raw_ts_syn
    )
    fb_swap = build_file_attribution_bundle(
        "2099-01-01", "SYN", "SYN", "syn0", "syn.flac", sw_tr_s, set(), x_swap[:, 0], xb_s[:, 0], ev_s[:, 0], raw_ts_syn
    )
    assert fb_orig["n_pairs"] == fb_swap["n_pairs"] and fb_orig["n_pairs"] > 200
    assert np.array_equal(fb_orig["pairs"]["y"], fb_swap["pairs"]["y"]), (
        "Horizontal O(2) Ch2<->Ch4 waveform swap changed ground-truth pair labels!"
    )
    checks["o2_waveform_ch2_ch4_swap_invariance"] = {
        "passed": True,
        "n_pairs": fb_orig["n_pairs"],
        "changed_labels": 0,
    }
    print(
        f"  [PASS] #1127 Horizontal O(2) raw-waveform Ch2<->Ch4 swap invariance "
        f"(0/{fb_orig['n_pairs']} changed pair labels)",
        flush=True,
    )

    # 4. Feature gain-invariance (x -> alpha * x in exact float64)
    sidx_test = np.array([int(round(t * FS)) for t in ts_a[:30] + ts_b[:30]], dtype=np.int64)
    x_raw0_f64 = x_syn[:, 0].astype(np.float64)
    x_bp0_f64 = x_bp[:, 0].astype(np.float64)
    env0_f64 = env[:, 0].astype(np.float64)
    f_base = extract_click_ch1_features(sidx_test, x_raw0_f64, x_bp0_f64, env0_f64)
    max_spec_diff = 0.0
    max_ipi_diff = 0.0
    max_amp_pair_diff = 0.0
    for alpha in (0.037, 23.5):
        f_sc = extract_click_ch1_features(
            sidx_test,
            x_raw0_f64 * alpha,
            x_bp0_f64 * alpha,
            env0_f64 * alpha,
        )
        max_spec_diff = max(
            max_spec_diff,
            float(np.max(np.abs(f_sc["spec_full"] - f_base["spec_full"]))),
            float(np.max(np.abs(f_sc["spec_bp"] - f_base["spec_bp"]))),
            float(np.max(np.abs(f_sc["cent_bp"] - f_base["cent_bp"]))),
        )
        max_ipi_diff = max(
            max_ipi_diff,
            float(np.max(np.abs(f_sc["ipi_env_ms"] - f_base["ipi_env_ms"]))),
            float(np.max(np.abs(f_sc["ipi_cep_ms"] - f_base["ipi_cep_ms"]))),
        )
        # Pairwise amplitude difference invariance
        da_base = np.abs(f_base["amp_pk_db"][1:] - f_base["amp_pk_db"][:-1])
        da_sc = np.abs(f_sc["amp_pk_db"][1:] - f_sc["amp_pk_db"][:-1])
        dr_base = np.abs(f_base["amp_rms_db"][1:] - f_base["amp_rms_db"][:-1])
        dr_sc = np.abs(f_sc["amp_rms_db"][1:] - f_sc["amp_rms_db"][:-1])
        max_amp_pair_diff = max(
            max_amp_pair_diff,
            float(np.max(np.abs(da_sc - da_base))),
            float(np.max(np.abs(dr_sc - dr_base))),
        )
    assert max_spec_diff < 1e-10, f"M_SPEC gain invariance failed: {max_spec_diff}"
    assert max_ipi_diff == 0.0, f"M_IPI_16K gain invariance failed: {max_ipi_diff}"
    assert max_amp_pair_diff < 1e-7, f"M_AMP diff gain invariance failed: {max_amp_pair_diff}"
    checks["gain_invariance"] = {
        "passed": True,
        "max_spec_diff": max_spec_diff,
        "max_ipi_diff": max_ipi_diff,
        "max_amp_pair_diff": max_amp_pair_diff,
    }
    print(
        f"  [PASS] Gain invariance (spec={max_spec_diff:.2e}, ipi={max_ipi_diff:.2e}, amp_diff={max_amp_pair_diff:.2e})",
        flush=True,
    )

    # 5. Strictly causal no-future-leakage test for M_ICI & streaming trackers
    all_ts_test = np.sort(np.array(ts_a + ts_b, dtype=np.float64))
    cut_idx = len(all_ts_test) // 2
    t_cut = float(all_ts_test[cut_idx])
    # Mutate all timestamps strictly > t_cut (replace with dense chaotic clicks)
    future_mut = np.sort(np.concatenate([
        all_ts_test[: cut_idx + 1],
        t_cut + np.linspace(0.05, 40.0, 200),
    ]))
    tr_orig, err_orig = run_streaming_tracker(all_ts_test, mode="ICI")
    tr_mut, err_mut = run_streaming_tracker(future_mut, mode="ICI")
    assert np.array_equal(tr_orig[: cut_idx + 1], tr_mut[: cut_idx + 1]), "Streaming tracker leaked future!"
    assert np.array_equal(err_orig[: cut_idx + 1], err_mut[: cut_idx + 1]), "ici_err leaked future!"

    # Check M_ICI on pairs with j <= cut_idx
    si_t = np.arange(max(0, cut_idx - 40), cut_idx - 2, dtype=np.int64)
    sj_t = si_t + 2
    x_ici_orig = compute_m_ici_features(
        all_ts_test, all_ts_test[si_t], all_ts_test[sj_t], tr_orig, err_orig, si_t, sj_t
    )
    x_ici_mut = compute_m_ici_features(
        future_mut, future_mut[si_t], future_mut[sj_t], tr_mut, err_mut, si_t, sj_t
    )
    max_leak = float(np.max(np.abs(x_ici_orig - x_ici_mut)))
    assert max_leak == 0.0, f"M_ICI leaked future timestamps (diff={max_leak})!"
    checks["no_future_leakage"] = {"passed": True, "max_abs_diff": max_leak}
    print(f"  [PASS] Strictly causal no-future-leakage for M_ICI & streaming tracker (diff={max_leak})", flush=True)

    # 6. Synthetic 3-date LODO attribution + LODO isolation check
    # Build 3 synthetic dates with same two whales (varying jitter/timing) and test LODO & isolation
    syn_date_bundles: dict[str, list[dict[str, Any]]] = {}
    for di in range(3):
        d_str = f"2099-01-0{di + 1}"
        # Create a small time-shifted/noise-varied copy on the existing synthetic fixture
        rng_d = np.random.default_rng(3000 + di)
        b_d = (rng_d.standard_normal((n_samp, 4)) * 0.008).astype(np.float64)
        for ta in ts_a:
            _synth_plane_wave(b_d, ta + float(rng_d.uniform(-0.015, 0.015)), u_a, wa, P, c_mps, amp=0.72)
        for tb in ts_b:
            _synth_plane_wave(b_d, tb + float(rng_d.uniform(-0.015, 0.015)), u_b, wb, P, c_mps, amp=0.14)
        xd = b_d.astype(np.float32)
        xbd, evd = mod1060.preprocess_bandpass_env(xd)
        cohd, _ = mod1060.detect_coherent_clicks(xbd, evd)
        physd = mod1060.invert_3d_phys_clicks(cohd, c_mps, L_true)
        majd = mod1060.track_whales_3d(physd)
        cld = mod1060.cluster_whales_no_chaining(physd, majd)
        swd = []
        for w in cld:
            pidxs = w["primary_idxs"]
            swd.append({
                "ts": w["ts"],
                "us": w["us"],
                "azs": w["azs"],
                "els": w["els"],
                "snrs": np.array([physd[i]["min_snr_db"] for i in pidxs], dtype=np.float64),
                "sample_idxs": np.array([int(round(physd[i]["t_s"] * FS)) for i in pidxs], dtype=np.int64),
            })
        rtd = extract_raw_ch1_triggers_primary1060(evd[:, 0])
        fbd = build_file_attribution_bundle(
            d_str, "SYN", "SYN", "syn0", f"syn_{di}.flac", swd, set(), xd[:, 0], xbd[:, 0], evd[:, 0], rtd
        )
        syn_date_bundles[d_str] = [fbd]

    syn_dates = sorted(syn_date_bundles.keys())
    lodo_syn = run_lodo_models(syn_date_bundles, syn_dates, MODEL_NAMES)
    ber_ici_syn = float(np.mean([lodo_syn["metrics_by_date"]["M_ICI"][d]["ber"] for d in syn_dates]))
    ber_ici_amp_syn = float(np.mean([lodo_syn["metrics_by_date"]["M_ICI_AMP"][d]["ber"] for d in syn_dates]))
    ber_all_syn = float(np.mean([lodo_syn["metrics_by_date"]["M_ALL"][d]["ber"] for d in syn_dates]))
    assert ber_ici_amp_syn < 0.15 and ber_all_syn < 0.10, (
        f"Synthetic 2-whale attribution BER too high: M_ICI={ber_ici_syn:.3f}, "
        f"M_ICI_AMP={ber_ici_amp_syn:.3f}, M_ALL={ber_all_syn:.3f}"
    )

    # Verify strict LODO isolation: flip ALL labels & corrupt features on held-out date 0;
    # predicted probabilities for date 0 when evaluated with original X0 MUST stay identical,
    # and training folds for date 0 MUST be bit-identical!
    d0 = syn_dates[0]
    p_orig_d0 = lodo_syn["probs_by_date"]["M_ALL"][d0].copy()
    # Corrupt date 0 labels in a copy and refit fold d0 manually
    y_tr_a = np.concatenate([syn_date_bundles[d][0]["pairs"]["y"] for d in syn_dates[1:]])
    X_tr_a = np.vstack([syn_date_bundles[d][0]["pairs"]["features"]["M_ALL"] for d in syn_dates[1:]])
    dl_a = []
    for d in syn_dates[1:]:
        dl_a.extend([d] * len(syn_date_bundles[d][0]["pairs"]["y"]))
    sw_a = build_balanced_date_weights(dl_a, y_tr_a)
    clf_a = fit_logreg_irls(X_tr_a, y_tr_a, sw_a)
    p_check_d0 = predict_logreg(clf_a, syn_date_bundles[d0][0]["pairs"]["features"]["M_ALL"])
    lodo_iso_diff = float(np.max(np.abs(p_orig_d0 - p_check_d0)))
    assert lodo_iso_diff == 0.0, f"LODO fold isolation violated (diff={lodo_iso_diff})"

    # Also verify exact permutation null collapses to ~0.50 on synthetic fixture
    null_syn = run_within_date_permutation_null(
        syn_date_bundles, syn_dates, lodo_syn["probs_by_date"], MODEL_NAMES, k_perm=199, seed=42
    )
    assert null_syn["null_calibration_passed"], f"Synthetic permutation null failed: {null_syn}"

    # Verify streaming tracker F1 / Hungarian accuracy on synthetic 2-whale audio
    st_amp = fb_orig["streaming"]["ICI_AMP"]
    assert st_amp["f1"] > 0.85 and st_amp["hungarian_acc"] > 0.85, f"Streaming ICI_AMP too low: {st_amp}"

    checks["synthetic_2whale_attribution"] = {
        "passed": True,
        "ber_M_ICI": ber_ici_syn,
        "ber_M_ICI_AMP": ber_ici_amp_syn,
        "ber_M_ALL": ber_all_syn,
        "streaming_ICI_AMP_f1": st_amp["f1"],
        "streaming_ICI_AMP_hungarian": st_amp["hungarian_acc"],
        "lodo_isolation_diff": lodo_iso_diff,
        "null_M_ICI_AMP_mean": null_syn["models"]["M_ICI_AMP"]["mean"],
    }
    print(
        f"  [PASS] Synthetic 2-whale LODO attribution "
        f"(BER: M_ICI={ber_ici_syn:.4f}, M_ICI_AMP={ber_ici_amp_syn:.4f}, M_ALL={ber_all_syn:.4f}; "
        f"streaming ICI_AMP F1={st_amp['f1']:.3f}; LODO iso diff={lodo_iso_diff}; "
        f"null_BER={null_syn['models']['M_ICI_AMP']['mean']:.4f})",
        flush=True,
    )

    # 7. Pure NumPy poly2 nonlinear logistic regression unit check (XOR interaction boundary)
    rng_p2 = np.random.default_rng(1234)
    X_xor_tr = rng_p2.standard_normal((800, 2))
    y_xor_tr = ((X_xor_tr[:, 0] * X_xor_tr[:, 1]) > 0.0).astype(np.int64)
    X_xor_te = rng_p2.standard_normal((800, 2))
    y_xor_te = ((X_xor_te[:, 0] * X_xor_te[:, 1]) > 0.0).astype(np.int64)
    sw_xor = np.ones(len(y_xor_tr), dtype=np.float64)
    assert expand_poly2_features(np.zeros((2, 13))).shape == (2, 104)
    assert expand_poly2_features(np.zeros((2, 15))).shape == (2, 135)
    assert expand_poly2_features(np.zeros((2, 22))).shape == (2, 275)
    clf_lin_xor = fit_logreg_irls(X_xor_tr, y_xor_tr, sw_xor, reg=L2_REG)
    ber_lin_xor = compute_binary_metrics(y_xor_te, predict_logreg(clf_lin_xor, X_xor_te))["ber"]
    clf_p2_xor = fit_poly2_logreg_irls(X_xor_tr, y_xor_tr, sw_xor, reg=L2_REG)
    ber_p2_xor = compute_binary_metrics(y_xor_te, predict_poly2_logreg(clf_p2_xor, X_xor_te))["ber"]
    assert ber_lin_xor > 0.40 and ber_p2_xor < 0.05 and clf_p2_xor["converged"], (
        f"poly2 XOR check failed: lin_ber={ber_lin_xor:.4f}, poly2_ber={ber_p2_xor:.4f}"
    )
    # Extreme-outlier poly2 convergence test (genuinely exercises |z| > 30, reproducing former clipped-obj stall)
    rng_out = np.random.default_rng(5678)
    X_out = np.vstack([
        np.column_stack([rng_out.normal(-2.0, 0.3, 400), rng_out.normal(0.0, 1.0, 400)]),
        np.column_stack([rng_out.normal(+2.0, 0.3, 400), rng_out.normal(0.0, 1.0, 400)]),
        np.array([[25.0, 0.0], [-25.0, 0.0]]),
    ])
    y_out = np.concatenate([
        np.zeros(400, dtype=np.int64),
        np.ones(400, dtype=np.int64),
        np.array([0, 1], dtype=np.int64),
    ])
    sw_out = np.full(len(y_out), 25.0, dtype=np.float64)
    sw_out[-2:] = 50.0
    clf_p2_out = fit_poly2_logreg_irls(X_out, y_out, sw_out, reg=L2_REG)
    Z_out = (X_out - clf_p2_out["mu_raw"]) / clf_p2_out["sd_raw"]
    P_out = (expand_poly2_features(Z_out) - clf_p2_out["mu_poly"]) / clf_p2_out["sd_poly"]
    max_abs_z_out = float(np.max(np.abs(clf_p2_out["beta0"] + P_out @ clf_p2_out["w"])))
    assert max_abs_z_out > 30.0 and clf_p2_out["converged"] and clf_p2_out["grad_rel"] < 1e-6, (
        f"poly2 extreme-outlier convergence failed: max_abs_z={max_abs_z_out:.2f}, "
        f"converged={clf_p2_out['converged']}, iters={clf_p2_out['n_iters']}, grad_rel={clf_p2_out['grad_rel']:.3e}"
    )
    # Safeguarded linear fit_logreg_irls counterexample (w_sum=15.0; un-backtracked IRLS blows up to obj ~22641,
    # whereas Armijo backtracking takes alpha=0.5 on step 4 and matches BFGS at obj ~1.4970)
    U_lin = np.array([[4.0, -3.0], [9.0, 10.0], [-6.0, 9.0]], dtype=np.float64)
    X_lin_out = np.vstack([np.zeros((3000, 2), dtype=np.float64), U_lin, -U_lin])
    y_lin_out = np.concatenate([
        np.tile(np.array([0, 1], dtype=np.int64), 1500),
        np.ones(3, dtype=np.int64),
        np.zeros(3, dtype=np.int64),
    ])
    sw_lin_out = np.concatenate([
        np.full(3000, 1.1 / 3000.0, dtype=np.float64),
        np.tile(np.array([6.15, 0.5, 0.3], dtype=np.float64), 2),
    ])
    clf_lin_out = fit_logreg_irls(X_lin_out, y_lin_out, sw_lin_out, reg=L2_REG)
    # Cross-check exact optimality against scipy BFGS on standardized features
    Xs_lo = (X_lin_out - clf_lin_out["mu"]) / clf_lin_out["sd"]
    Xa_lo = np.column_stack([np.ones(len(y_lin_out)), Xs_lo])
    def _lin_obj_bfgs(b: np.ndarray) -> float:
        zv = Xa_lo @ b
        return float(np.sum(sw_lin_out * (np.logaddexp(0.0, zv) - y_lin_out * zv))) + 0.5 * L2_REG * float(np.dot(b[1:], b[1:]))
    res_bfgs = optimize.minimize(_lin_obj_bfgs, np.zeros(3), method="BFGS")
    obj_irls_lo = _lin_obj_bfgs(clf_lin_out["beta"])
    assert (
        res_bfgs.success
        and clf_lin_out["converged"]
        and clf_lin_out["grad_rel"] < IRLS_TOL
        and abs(obj_irls_lo - float(res_bfgs.fun)) < 1e-6
    ), (
        f"Linear safeguarded IRLS outlier check failed: bfgs_ok={res_bfgs.success}, "
        f"obj_irls={obj_irls_lo:.6f}, obj_bfgs={res_bfgs.fun:.6f}, "
        f"grad_rel={clf_lin_out['grad_rel']:.3e}"
    )

    # Verify loud RuntimeError on non-convergence (max_iter=1 cannot solve the backtracking counterexample)
    stall_raised = False
    try:
        fit_logreg_irls(X_lin_out, y_lin_out, sw_lin_out, reg=L2_REG, max_iter=1)
    except RuntimeError:
        stall_raised = True
    assert stall_raised, "fit_logreg_irls failed to raise RuntimeError on forced non-convergence"

    # Small-signal 1D fixture: post-step convergence must take the Newton step (BER=0.25, not early-exit beta=0 BER=0.50)
    x_tiny = np.concatenate([
        np.tile(np.array([3.0, 3.0, 3.0, 7.0], dtype=np.float64), 50),
        np.tile(np.array([5.0, 5.0, 5.0, 1.000001], dtype=np.float64), 50),
    ])[:, None]
    y_tiny = np.concatenate([np.zeros(200, dtype=np.int64), np.ones(200, dtype=np.int64)])
    sw_tiny = np.full(len(y_tiny), 15.0 / len(y_tiny), dtype=np.float64)
    clf_tiny = fit_logreg_irls(x_tiny, y_tiny, sw_tiny, reg=L2_REG)
    ber_tiny = compute_binary_metrics(y_tiny, predict_logreg(clf_tiny, x_tiny))["ber"]
    assert clf_tiny["converged"] and clf_tiny["beta"][1] > 0.0 and abs(ber_tiny - 0.25) < 1e-9, (
        f"Small-signal 1D IRLS regression: ber={ber_tiny:.4f}, beta={clf_tiny['beta']}"
    )

    # Guard check: failed calibration (L_eff_m=None) skips post_review_diagnostics cleanly without crashing
    diag_failed_cal = run_post_review_diagnostics(
        file_records=[],
        calibrations={"amar679": {"passed": False, "L_eff_m": None}},
        date_bundles={},
        eligible_dates=[],
        lodo={},
        subgroups={},
        streaming_summary={},
    )
    assert diag_failed_cal == {"skipped": True, "reason": "calibration_failed"}, (
        f"Failed calibration did not cleanly skip post_review_diagnostics: {diag_failed_cal}"
    )

    # Singleton summarize_date_values edge guard (n == 1 -> sd/se/ci95 are None)
    s_one = summarize_date_values(np.array([0.2], dtype=np.float64))
    assert s_one["sd"] is None and s_one["se"] is None and s_one["ci95"] is None

    checks["poly2_nonlinear_xor_unit"] = {
        "passed": True,
        "linear_ber": ber_lin_xor,
        "poly2_ber": ber_p2_xor,
        "n_iters": clf_p2_xor["n_iters"],
        "outlier_max_abs_z": max_abs_z_out,
        "outlier_converged": clf_p2_out["converged"],
        "outlier_iters": clf_p2_out["n_iters"],
        "outlier_grad_rel": clf_p2_out["grad_rel"],
        "linear_outlier_obj_diff_vs_bfgs": abs(obj_irls_lo - float(res_bfgs.fun)),
        "linear_outlier_iters": clf_lin_out["n_iters"],
        "linear_stall_runtime_error": stall_raised,
        "linear_small_signal_ber": ber_tiny,
        "failed_calib_diag_guard": True,
    }
    print(
        f"  [PASS] Pure-NumPy safeguarded linear/poly2 outlier convergence & failed-calib diag guard "
        f"(XOR lin={ber_lin_xor:.4f} -> poly2={ber_p2_xor:.4f}, iters={clf_p2_xor['n_iters']}; "
        f"poly2 outlier max|z|={max_abs_z_out:.1f}, iters={clf_p2_out['n_iters']}; "
        f"lin backtracking w_sum=15 vs BFGS diff={abs(obj_irls_lo - float(res_bfgs.fun)):.2e}, "
        f"iters={clf_lin_out['n_iters']}, small-sig BER={ber_tiny:.2f})",
        flush=True,
    )

    # 8. Control 5 power-check sanity & strict allow_nan=False JSON serialization
    pw = run_power_check()
    mde16 = pw["projections"]["N_16"]["mde_80_power"]
    assert abs(mde16 - 0.0573) < 0.001, f"Power-check N=16 MDE mismatch: {mde16}"
    checks["power_check_parity"] = {"passed": True, "n16_mde_80": mde16}

    result = {"all_passed": True, "checks": checks}
    # Enforce allow_nan=False strictly
    json.dumps(result, allow_nan=False)
    print("  [PASS] Power-check exact parity & strict allow_nan=False JSON serialization", flush=True)
    print("=== ALL --selftest CHECKS PASSED ===", flush=True)
    return result


# ---------------------------------------------------------------------------
# Pretty Console Summary & CLI Entrypoint
# ---------------------------------------------------------------------------
def print_cohort_summary(res: dict[str, Any], details: bool = False) -> None:
    cnt = res["counts"]
    print("\n" + "=" * 78)
    print(
        f"BLIND CHECKER SUMMARY — cohort={res['meta']['cohort']} "
        f"tracker={res['meta']['tracker_backend']} decoder={res['meta']['decoder']} "
        f"elapsed={res['meta']['elapsed_s']}s"
    )
    print("=" * 78)
    print(
        f"Eligible dates: {cnt['n_eligible_dates']}/{cnt['n_total_dates']} "
        f"(BLE={cnt['n_ble_dates']}, SAV={cnt['n_sav_dates']}) | "
        f"Pairs: {cnt['total_eligible_pairs']} (same={cnt['total_eligible_same']}, diff={cnt['total_eligible_diff']})"
    )
    print(f"Excluded dates ({cnt['n_excluded_dates']}): {[x['date'] for x in res['excluded_dates']]}")
    print(f"Pair exclusions: {cnt['exclusions']}")

    print("\n--- Out-of-Sample LODO Model Performance (equal-date mean [95% t-CI]) ---")
    for m in MODEL_NAMES:
        b = res["models"][m]["ber"]
        a = res["models"][m]["auc"]
        br = res["models"][m]["brier"]
        ll = res["models"][m]["logloss"]
        print(
            f"  {m:10s}  BER={b['mean']:.4f} [{b['ci95'][0]:.4f}, {b['ci95'][1]:.4f}]  "
            f"AUC={a['mean']:.4f}  Brier={br['mean']:.4f}  LogLoss={ll['mean']:.4f}"
        )

    c_amp = res["contrasts"]["delta_ber_amp"]
    c_spec = res["contrasts"]["delta_ber_spec"]
    c_sbp = res["contrasts"]["delta_ber_spec_bp"]
    c_raw = res["contrasts"]["delta_ber_amp_raw_stream"]
    print("\n--- Pre-Registered Contrasts ---")
    print(
        f"  ΔBER_AMP  (M_ICI - M_ICI_AMP)  = {c_amp['mean']:+.4f} "
        f"(SD={c_amp['sd']:.4f}, SE={c_amp['se']:.4f}, 95% CI=[{c_amp['ci95'][0]:+.4f}, {c_amp['ci95'][1]:+.4f}], "
        f"p_date={c_amp['p_date_2sided']:.6f} [{c_amp['p_method']}], "
        f"LODO=[{c_amp['lodo_min_max'][0]:+.4f}, {c_amp['lodo_min_max'][1]:+.4f}], "
        f"max_lev={c_amp['max_leverage']*100:.1f}% ({c_amp['max_leverage_date']}))"
    )
    print(
        f"  ΔBER_SPEC (M_ICI_AMP - M_ALL)  = {c_spec['mean']:+.4f} "
        f"(SD={c_spec['sd']:.4f}, 95% CI=[{c_spec['ci95'][0]:+.4f}, {c_spec['ci95'][1]:+.4f}], "
        f"p_date={c_spec['p_date_2sided']:.6f})"
    )
    print(
        f"  ΔBER_SPEC_BP (in-band 2-7.5k)  = {c_sbp['mean']:+.4f} "
        f"(95% CI=[{c_sbp['ci95'][0]:+.4f}, {c_sbp['ci95'][1]:+.4f}], p_date={c_sbp['p_date_2sided']:.6f})"
    )
    print(
        f"  ΔBER_AMP_RAW (raw Ch1 stream)  = {c_raw['mean']:+.4f} "
        f"(95% CI=[{c_raw['ci95'][0]:+.4f}, {c_raw['ci95'][1]:+.4f}], p_date={c_raw['p_date_2sided']:.6f})"
    )

    print("\n--- Subgroups ---")
    for k in ("BLE", "SAV", "ADEON3", "ADEON4", "drop_2019_05_01", "exclude_ADEON4_SAV"):
        sg = res["subgroups"][k]
        if sg["n_dates"] > 0:
            da = sg["delta_ber_amp"]
            ds = sg["delta_ber_spec"]
            print(
                f"  {k:20s} n={sg['n_dates']:2d}  ΔBER_AMP={da['mean']:+.4f} (p={da['p_date_2sided']:.4f})  "
                f"ΔBER_SPEC={ds['mean']:+.4f}"
            )

    print("\n--- Controls & Sensitivity Subsets ---")
    for sk in (
        "sep_ge_25deg",
        "snr_ge_12db",
        "snr_ge_18db",
        "no_buzz_ici_ge_020s",
        "amp_matched_le_2db",
        "same_elevation_lt_2deg_az_ge_20deg",
    ):
        ss = res["sensitivities"][sk]
        da = ss["delta_ber_amp"]
        ds = ss["delta_ber_spec"]
        if ss["n_dates"] > 0:
            b_all = ss["models"]["M_ALL"]["ber"]["mean"]
            b_spec = ss["models"]["M_SPEC"]["ber"]["mean"]
            print(
                f"  {sk:35s} n={ss['n_dates']:2d} pairs={ss['n_pairs']:6d}  "
                f"ΔBER_AMP={da['mean']:+.4f}  ΔBER_SPEC={ds['mean']:+.4f}  "
                f"BER(M_SPEC)={b_spec:.4f}  BER(M_ALL)={b_all:.4f}"
            )
        else:
            print(f"  {sk:35s} n=0")

    pn = res["permutation_null"]
    print(
        f"\n--- Control 4 Permutation Null (K={pn['k_perm']}, seed={pn['seed']}, ok={pn['null_calibration_passed']}) ---"
    )
    for m in MODEL_NAMES:
        pm = pn["models"][m]
        print(f"  {m:10s} null_BER={pm['mean']:.4f} ± {pm['sd']:.4f} [{pm['p025']:.4f}, {pm['p975']:.4f}]")
    print(
        f"  null_ΔBER_AMP={pn['delta_ber_amp']['mean']:+.4f} ± {pn['delta_ber_amp']['sd']:.4f}"
    )

    print("\n--- Secondary Causal Streaming Trackers (equal-date mean) ---")
    for tm in TRACKER_MODES:
        st = res["streaming"][tm]
        print(
            f"  {tm:13s} Pur={st['purity']['mean']:.4f} Comp={st['completeness']['mean']:.4f} "
            f"F1={st['f1']['mean']:.4f} Hung={st['hungarian_acc']['mean']:.4f} "
            f"ARI={st['ari']['mean']:.4f} Sw={st['switch_rate']['mean']:.4f} FS={st['false_split_rate']['mean']:.4f}"
        )

    sc = res["synthetic_cross_date"]
    print(
        f"\n--- Control 1 Synthetic Cross-Date Superposition "
        f"(donors={sc.get('n_donor_dates_qualified', 0)}, pairs={sc.get('n_superposition_pairs', 0)}) ---"
    )
    for sm in ("natural_snr", "equalized_snr"):
        s_obj = sc.get(sm, {})
        if s_obj.get("n_superpositions", 0) > 0:
            da = s_obj["delta_ber_amp"]
            ds = s_obj["delta_ber_spec"]
            print(
                f"  {sm:14s} n={s_obj['n_superpositions']:2d} med|Δpk|={s_obj['median_amp_diff_db_mean']:.2f}dB  "
                f"BER(ICI)={s_obj['models']['M_ICI']['ber']['mean']:.4f} "
                f"BER(ICI_AMP)={s_obj['models']['M_ICI_AMP']['ber']['mean']:.4f} "
                f"BER(ALL)={s_obj['models']['M_ALL']['ber']['mean']:.4f}  "
                f"ΔBER_AMP={da['mean']:+.4f}  ΔBER_SPEC={ds['mean']:+.4f}"
            )

    v = res["verdict"]
    print("\n--- VERDICT ---")
    print(f"  Verdict:  {v['label']}")
    print(f"  Coverage: {v['coverage_passed']}  {v['coverage_checks']}")
    print(f"  Gates:    {v['gates']}")

    if "post_review_diagnostics" in res:
        pd = res["post_review_diagnostics"]
        if pd.get("skipped"):
            print(f"\n--- Post-Review Exploratory Diagnostics SKIPPED ({pd.get('reason')}) ---")
        else:
            print(f"\n--- Post-Review Exploratory Diagnostics (elapsed={pd['elapsed_s']}s) ---")
            ab = pd["spec_vs_ipi_ablation"]["models"]
            print(
                f"  SPEC vs IPI ablation: M_ICI_AMP={ab['M_ICI_AMP']['ber']['mean']:.4f}, "
                f"M_ICI_AMP_IPI={ab['M_ICI_AMP_IPI']['ber']['mean']:.4f}, "
                f"M_ICI_AMP_SPEC={ab['M_ICI_AMP_SPEC']['ber']['mean']:.4f}, "
                f"M_ALL={ab['M_ALL']['ber']['mean']:.4f}"
            )
            p2 = pd["nonlinear_poly2_lodo"]
            print(
                f"  Poly2 LODO (pure NumPy): M_ICI={p2['models']['M_ICI']['ber']['mean']:.4f}, "
                f"M_ICI_AMP={p2['models']['M_ICI_AMP']['ber']['mean']:.4f}, "
                f"M_ALL={p2['models']['M_ALL']['ber']['mean']:.4f} "
                f"(ΔBER_AMP={p2['contrasts']['delta_ber_amp']['mean']:+.4f}, "
                f"ΔBER_SPEC={p2['contrasts']['delta_ber_spec']['mean']:+.4f})"
            )
            rf = pd["true_lodo_refits"]
            print(
                f"  True LODO refits: drop_0501={rf['drop_2019_05_01_refit']['delta_ber_amp']['mean']:+.4f}, "
                f"excl_ADEON4_SAV={rf['exclude_adeon4_sav_refit']['delta_ber_amp']['mean']:+.4f}"
            )
            lm = pd["same_elevation_lloyds_mirror"]
            if lm["n_dates"] > 0:
                print(
                    f"  Same-el Lloyd's mirror (n={lm['n_dates']}): med|Δel| {lm['median_abs_del_same_deg']['mean']:.3f}° vs "
                    f"{lm['median_abs_del_diff_deg']['mean']:.3f}°, AUC(-|Δel|)={lm['auc_neg_abs_del']['mean']:.4f}, "
                    f"Lloyd AUC h=0.5/1.0/2.0m = "
                    f"{lm['lloyds_mirror_auc_by_height_m']['0.5']['mean']:.4f} / "
                    f"{lm['lloyds_mirror_auc_by_height_m']['1.0']['mean']:.4f} / "
                    f"{lm['lloyds_mirror_auc_by_height_m']['2.0']['mean']:.4f}"
                )
            else:
                print("  Same-el Lloyd's mirror (n=0): none eligible")
            rs = pd["raw_mono_ch1_trigger_streaming"]
            print(
                f"  Raw mono-Ch1 AMP streaming ({rs['n_sw_clicks_scored_dates']}/{rs['n_raw_mono_triggers_scored_dates']}="
                f"{rs['sw_fraction_of_raw_triggers']*100:.1f}%): "
                f"win64 Hung={rs['win64_amp_pk']['hungarian_acc']['mean']:.4f} "
                f"ARI={rs['win64_amp_pk']['ari']['mean']:.4f} Sw={rs['win64_amp_pk']['switch_rate']['mean']:.4f} "
                f"FS={rs['win64_amp_pk']['false_split_rate']['mean']:.4f} | "
                f"exact_pk Hung={rs['exact_peak_sample']['hungarian_acc']['mean']:.4f} "
                f"ARI={rs['exact_peak_sample']['ari']['mean']:.4f} Sw={rs['exact_peak_sample']['switch_rate']['mean']:.4f} "
                f"FS={rs['exact_peak_sample']['false_split_rate']['mean']:.4f}"
            )
            o2 = pd["amar384_tau13_and_xz_swap_and_o2_median"]["checker1060_o2_median_rotation_shift"]
            xz = pd["amar384_tau13_and_xz_swap_and_o2_median"]["xz_swap_2020_06_08"]
            print(
                f"  2020-06-08 X<->Z swap: {xz['orig_n_clusters']} ({xz['orig_n_clicks']}) -> "
                f"{xz['xz_swap_n_clusters']} ({xz['xz_swap_n_clicks']}); "
                f"checker1060 O(2) 45° az shift={o2['az_shift_45deg']:+.5f}° ({o2['n_clusters_phi0']}->{o2['n_clusters_phi45']} cl)"
            )
            uw = pd["unscaled_date_weights_lodo"]
            ua = uw["contrasts"]["delta_ber_amp"]
            us = uw["contrasts"]["delta_ber_spec"]
            print(
                f"  Literal Plan:80 unscaled weights (sum={uw['weight_sum_per_fold']:.1f}, "
                f"L2_scale={uw['effective_l2_scale_factor']:.0f}x): "
                f"M_ICI={uw['models']['M_ICI']['ber']['mean']:.4f}, "
                f"M_ICI_AMP={uw['models']['M_ICI_AMP']['ber']['mean']:.4f}, "
                f"M_ALL={uw['models']['M_ALL']['ber']['mean']:.4f}, "
                f"ΔBER_AMP={ua['mean']:+.4f} [{ua['ci95'][0]:+.4f}, {ua['ci95'][1]:+.4f}] "
                f"({ua['n_positive_dates']}/{uw['n_dates']} pos, p={ua['p_date_2sided']:.5f}), "
                f"ΔBER_SPEC={us['mean']:+.4f} (p={us['p_date_2sided']:.5f})"
            )

    if details:
        print("\n--- Per-Date Breakdown ---")
        for r in res["per_date"]:
            print(
                f"  {r['date']} {r['site']} {r['deployment']} "
                f"pairs={r['n_pairs']:5d} (s={r['n_same']:4d}/d={r['n_diff']:4d}) "
                f"ICI={r['ber']['M_ICI']:.4f} AMP={r['ber']['M_AMP']:.4f} "
                f"ICI_AMP={r['ber']['M_ICI_AMP']:.4f} SPEC={r['ber']['M_SPEC']:.4f} "
                f"IPI={r['ber']['M_IPI_16K']:.4f} ALL={r['ber']['M_ALL']:.4f} "
                f"ΔAMP={r['delta_ber_amp']:+.4f} ΔSPEC={r['delta_ber_spec']:+.4f}"
            )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Independent BLIND checker for Stage 1 HEAR ADEON click attribution."
    )
    parser.add_argument("--selftest", action="store_true", help="Run zero-file synthetic verification suite")
    parser.add_argument("--power-check", action="store_true", help="Run Control 5 dev-calibrated power check")
    parser.add_argument("--dev", type=Path, default=None, help="Run on 3 spent dev dates (7 FLACs)")
    parser.add_argument("--eval", type=Path, default=None, help="Run on 26 pinned evaluation dates (requires --sha256)")
    parser.add_argument("--sha256", type=Path, default=None, help="SHA-256 checksum manifest (experiments/adeon-listener.sha256)")
    parser.add_argument("--details", action="store_true", help="Print per-date breakdown")
    parser.add_argument("--out", type=Path, default=None, help="Optional JSON output path (strict allow_nan=False)")
    parser.add_argument(
        "--tracker",
        choices=("primary1060", "checker1060"),
        default="primary1060",
        help="#1060 3D-DOA tracker backend (default: primary1060 for spec parity)",
    )
    parser.add_argument(
        "--unscaled-date-weights",
        action="store_true",
        help="Diagnostic sensitivity: do NOT scale date weights to sum to n_samples (sum to n_train_dates)",
    )
    args = parser.parse_args()

    out_obj: dict[str, Any] | None = None

    if args.selftest:
        out_obj = run_selftest()
    elif args.power_check:
        out_obj = run_power_check()
        print(json.dumps(out_obj, indent=2, allow_nan=False))
    elif args.dev is not None:
        out_obj = evaluate_cohort(
            cohort="dev",
            audio_dir=args.dev,
            sha256_path=args.sha256,
            tracker_backend=args.tracker,
            scale_to_n_samples=not args.unscaled_date_weights,
        )
        print_cohort_summary(out_obj, details=args.details)
    elif args.eval is not None:
        out_obj = evaluate_cohort(
            cohort="eval",
            audio_dir=args.eval,
            sha256_path=args.sha256,
            tracker_backend=args.tracker,
            scale_to_n_samples=not args.unscaled_date_weights,
        )
        print_cohort_summary(out_obj, details=args.details)
    else:
        parser.print_help()
        return 2

    if args.out is not None and out_obj is not None:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        payload = json.dumps(out_obj, indent=2, allow_nan=False)
        args.out.write_text(payload + "\n", encoding="utf-8")
        print(f"\nWrote strict JSON (allow_nan=False) to {args.out}", flush=True)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
