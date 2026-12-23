#!/usr/bin/env python3
"""Independent blind verification scorer for the ADEON Stage 4 3D LISTENER study.

Implemented strictly from the frozen pre-registration plan
(`experiments/adeon-listener-plan.md`) using independent signal-processing,
calibration, tracking, spectral-veto, and permutation-scoring code paths.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import shutil
import struct
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
from scipy import signal

try:
    import soundfile as sf
except ImportError:  # pragma: no cover
    sf = None


# ---------------------------------------------------------------------------
# Frozen deployment metadata & pre-registered cohort manifests
# ---------------------------------------------------------------------------

DEPLOYMENTS: dict[str, dict[str, Any]] = {
    "amar384": {"deployment": "ADEON3", "site": "BLE", "depth_m": 868.0, "c_mps": 1494.2},
    "amar705": {"deployment": "ADEON4", "site": "BLE", "depth_m": 900.0, "c_mps": 1494.2},
    "amar509": {"deployment": "ADEON3", "site": "SAV", "depth_m": 790.0, "c_mps": 1488.1},
    "amar679": {"deployment": "ADEON4", "site": "SAV", "depth_m": 814.0, "c_mps": 1488.1},
}

DEV_DEEP_FILES: tuple[str, ...] = (
    "AMAR384.20190416T170618Z.flac",
    "AMAR384.20190416T174618Z.flac",
    "AMAR384.20190416T180618Z.flac",
    "AMAR384.20191102T180618Z.flac",
    "AMAR384.20191102T184618Z.flac",
    "AMAR509.20190731T160141Z.flac",
    "AMAR509.20190731T164141Z.flac",
)

HOLDOUT_FILES: tuple[str, ...] = (
    # ADEON3 BLE (amar384)
    "AMAR384.20181129T070618Z.flac",
    "AMAR384.20181218T210618Z.flac",
    "AMAR384.20190130T230618Z.flac",
    "AMAR384.20190221T010618Z.flac",
    "AMAR384.20190826T050618Z.flac",
    "AMAR384.20191015T230618Z.flac",
    # ADEON4 BLE (amar705)
    "AMAR705.20191030T095956Z.flac",
    "AMAR705.20191105T175958Z.flac",
    "AMAR705.20200414T085958Z.flac",
    "AMAR705.20200608T215958Z.flac",
    "AMAR705.20200615T175956Z.flac",
    "AMAR705.20200816T165956Z.flac",
    "AMAR705.20201024T085956Z.flac",
    # ADEON3 SAV (amar509)
    "AMAR509.20190417T160141Z.flac",
    "AMAR509.20190430T130141Z.flac",
    "AMAR509.20190501T030141Z.flac",
    "AMAR509.20190607T180141Z.flac",
    "AMAR509.20190616T080141Z.flac",
    # ADEON4 SAV (amar679)
    "AMAR679.20200112T205359Z.flac",
    "AMAR679.20200402T055401Z.flac",
    "AMAR679.20200412T025401Z.flac",
    "AMAR679.20200503T075401Z.flac",
    "AMAR679.20200516T005359Z.flac",
    "AMAR679.20200622T195401Z.flac",
    "AMAR679.20200928T215401Z.flac",
    "AMAR679.20201102T105359Z.flac",
)

SPENT_DEV_DATES: frozenset[str] = frozenset({
    "2019-02-14",
    "2019-03-29",
    "2019-04-16",
    "2019-07-31",
    "2019-11-02",
})

PAIRS: tuple[tuple[int, int], ...] = (
    (0, 1),
    (0, 2),
    (0, 3),
    (1, 2),
    (1, 3),
    (2, 3),
)
PAIR_INDEX: dict[tuple[int, int], int] = {p: i for i, p in enumerate(PAIRS)}
TRIANGLES: tuple[tuple[int, int, int], ...] = (
    (0, 1, 2),
    (0, 1, 3),
    (0, 2, 3),
    (1, 2, 3),
)

# Frozen constants from experiments/adeon-listener-plan.md
EXPECTED_SR = 16000
EXPECTED_CH = 4
RHO_M0 = 0.20
WINDOW_W = 30.0
MIN_SPAN_W = 19.5  # 0.65 * W
MIN_CLICKS_W = 10
MIN_SEP_DEG = 15.0
EDGE_MARGIN_S = 32.0
REFRACTORY_B_S = 30.0
REFRACTORY_CUE_S = 30.0
GUARD_SHIFT_S = 3.0
K_SHIFTS = 999
K_SIGN_FLIPS = 9999
ADJACENT_SENSITIVITY_DROP_DATE = "2019-05-01"

FILENAME_RE = re.compile(r"^(AMAR\d+)\.(\d{4})(\d{2})(\d{2})T(\d{6})Z\.flac$", re.IGNORECASE)


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------


@dataclass
class FileMeta:
    path: Path
    filename: str
    amar: str
    deployment: str
    site: str
    depth_m: float
    c_mps: float
    date_utc: str


@dataclass
class CoherentClick:
    sample_idx: int
    time_s: float
    min_snr_db: float
    min_env_r: float
    min_wav_r: float
    closure_s: float
    tau_phat: np.ndarray  # shape (6,)
    tau_wav: np.ndarray   # shape (6,)


@dataclass
class BearingClick:
    sample_idx: int
    time_s: float
    u: np.ndarray        # unit 3D vector (3,)
    az_deg: float
    el_deg: float
    norm_u: float
    fit_rms_s: float
    min_snr_db: float


@dataclass
class Track:
    track_id: int
    clicks: list[BearingClick]
    az_deg: float
    el_deg: float
    u_med: np.ndarray

    @property
    def times(self) -> np.ndarray:
        return np.array([c.time_s for c in self.clicks], dtype=np.float64)

    @property
    def bearings(self) -> np.ndarray:
        return np.array([c.u for c in self.clicks], dtype=np.float64)


@dataclass
class WhaleCluster:
    cluster_id: int
    anchor_az: float
    members: list[Track]
    direct: Track
    species: str
    species_metrics: dict[str, float]


@dataclass
class Cue:
    caller_id: int
    subtype: str  # "A_ACCEL" or "A_PAUSE"
    t0: float


@dataclass
class ScoredEvent:
    date_utc: str
    filename: str
    site: str
    deployment: str
    caller_id: int
    listener_id: int
    subtype: str
    t0: float
    sep_deg: float
    y_pre: float
    y_post: float
    residual: float
    acc_twd: float
    maneuver_mag: float
    n_pre: int
    n_post: int
    jitter_pre_deg: float
    jitter_post_deg: float
    delta_ici_b: float


# ---------------------------------------------------------------------------
# Metadata & SHA-256 verification
# ---------------------------------------------------------------------------


def parse_file_meta(path: Path) -> FileMeta:
    m = FILENAME_RE.match(path.name)
    if not m:
        raise ValueError(f"Unrecognized ADEON FLAC filename format: {path.name}")
    amar = m.group(1).lower()
    if amar not in DEPLOYMENTS:
        raise ValueError(f"Unsupported AMAR unit '{amar}' in {path.name}")
    info = DEPLOYMENTS[amar]
    date_utc = f"{m.group(2)}-{m.group(3)}-{m.group(4)}"
    return FileMeta(
        path=path,
        filename=path.name,
        amar=amar,
        deployment=info["deployment"],
        site=info["site"],
        depth_m=info["depth_m"],
        c_mps=info["c_mps"],
        date_utc=date_utc,
    )


def compute_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_sha256_manifest(sha_path: Path) -> dict[str, str]:
    if not sha_path.is_file():
        raise FileNotFoundError(f"SHA-256 manifest not found: {sha_path}")
    expected: dict[str, str] = {}
    for lineno, raw in enumerate(sha_path.read_text(encoding="utf-8").splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split(None, 1)
        if len(parts) != 2:
            raise ValueError(f"Malformed SHA-256 line {lineno} in {sha_path}: {raw!r}")
        digest, fname_raw = parts
        digest = digest.lower()
        if not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise ValueError(f"Invalid SHA-256 digest on line {lineno}: {digest!r}")
        relpath = fname_raw.lstrip("*").strip()
        if relpath in expected and expected[relpath] != digest:
            raise ValueError(f"Conflicting SHA-256 entries for {relpath} in {sha_path}")
        expected[relpath] = digest
    if not expected:
        raise ValueError(f"Empty SHA-256 manifest: {sha_path}")
    return expected


def verify_sha256_files(
    files: list[Path],
    sha_path: Path,
    base_dir: Path | None = None,
) -> dict[str, str]:
    expected = parse_sha256_manifest(sha_path)
    by_basename = {Path(k).name: v for k, v in expected.items()}
    file_map = {p.name: p for p in files}
    verified: dict[str, str] = {}
    missing_from_manifest: list[str] = []
    missing_from_disk: list[str] = []
    mismatched: list[str] = []

    for name, path in sorted(file_map.items()):
        if not path.is_file():
            missing_from_disk.append(name)
            continue
        exp_digest = expected.get(name, by_basename.get(name))
        if exp_digest is None:
            missing_from_manifest.append(name)
            continue
        actual = compute_sha256(path)
        if actual != exp_digest:
            mismatched.append(f"{name}: expected {exp_digest}, got {actual}")
        else:
            verified[name] = actual

    # Also verify any auxiliary entries (e.g., metadata CSVs) present in base_dir
    if base_dir is not None:
        for relpath, exp_digest in sorted(expected.items()):
            if relpath in verified or Path(relpath).name in verified:
                continue
            aux_path = base_dir / relpath
            if aux_path.is_file():
                actual = compute_sha256(aux_path)
                if actual != exp_digest:
                    mismatched.append(f"{relpath}: expected {exp_digest}, got {actual}")
                else:
                    verified[relpath] = actual

    errors: list[str] = []
    if missing_from_disk:
        errors.append(f"Missing files on disk ({len(missing_from_disk)}): {', '.join(missing_from_disk)}")
    if missing_from_manifest:
        errors.append(f"Files missing from SHA-256 manifest ({len(missing_from_manifest)}): {', '.join(missing_from_manifest)}")
    if mismatched:
        errors.append(f"SHA-256 mismatches ({len(mismatched)}): {'; '.join(mismatched)}")
    if errors:
        raise RuntimeError("SHA-256 verification FAILED:\n  " + "\n  ".join(errors))
    return verified


# ---------------------------------------------------------------------------
# Independent FLAC decoder (direct `flac -dc` 24-bit WAV pipe)
# ---------------------------------------------------------------------------


def _parse_wav_24bit_pcm(raw: bytes) -> tuple[np.ndarray, int]:
    if len(raw) < 44 or raw[0:4] != b"RIFF" or raw[8:12] != b"WAVE":
        raise ValueError("flac -dc did not emit a valid RIFF/WAVE stream")
    pos = 12
    n_ch = sr = bits = 0
    fmt_code = 0
    pcm_bytes: bytes | None = None
    total = len(raw)
    while pos + 8 <= total:
        chunk_id = raw[pos : pos + 4]
        chunk_size = struct.unpack_from("<I", raw, pos + 4)[0]
        pos += 8
        if chunk_id == b"fmt ":
            fmt_code, n_ch, sr, _, _, bits = struct.unpack_from("<HHIIHH", raw, pos)
        elif chunk_id == b"data":
            # Streaming flac -dc may write 0xFFFFFFFF or exact byte count.
            if chunk_size == 0xFFFFFFFF or pos + chunk_size > total:
                pcm_bytes = raw[pos:]
            else:
                pcm_bytes = raw[pos : pos + chunk_size]
            break
        pos += chunk_size + (chunk_size & 1)

    if pcm_bytes is None or n_ch == 0 or sr == 0:
        raise ValueError("Incomplete WAV stream from flac -dc")
    if fmt_code not in (1, 0xFFFE):
        raise ValueError(f"Unsupported WAV format code {fmt_code} from flac -dc")

    if bits == 24:
        n_samples_total = len(pcm_bytes) // 3
        b = np.frombuffer(pcm_bytes[: n_samples_total * 3], dtype=np.uint8).reshape(-1, 3)
        # Sign-extend 24-bit little-endian integer into int32
        u32 = (
            b[:, 0].astype(np.int32)
            | (b[:, 1].astype(np.int32) << 8)
            | (b[:, 2].astype(np.int32) << 16)
        )
        i32 = np.where(u32 >= 0x800000, u32 - 0x1000000, u32)
        audio = (i32.astype(np.float32) / np.float32(8388608.0)).reshape(-1, n_ch)
        return audio, sr
    if bits == 16:
        i16 = np.frombuffer(pcm_bytes, dtype="<i2").reshape(-1, n_ch)
        return (i16.astype(np.float32) / np.float32(32768.0)), sr
    raise ValueError(f"Unsupported bit depth {bits} from flac -dc")


def decode_flac(path: Path, prefer_flac_cli: bool = True) -> tuple[np.ndarray, int, str]:
    flac_bin = shutil.which("flac") if prefer_flac_cli else None
    if flac_bin:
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
        audio, sr = _parse_wav_24bit_pcm(proc.stdout)
        decoder = "flac-dc-24bit"
    elif sf is not None:
        audio, sr = sf.read(str(path), dtype="float32", always_2d=True)
        decoder = "soundfile-fallback"
    else:
        raise RuntimeError("Neither `flac` CLI nor `soundfile` is available to decode FLAC audio")

    if sr != EXPECTED_SR or audio.ndim != 2 or audio.shape[1] != EXPECTED_CH:
        raise ValueError(
            f"Unexpected audio format in {path.name}: sr={sr}, shape={audio.shape} "
            f"(expected sr={EXPECTED_SR}, ch={EXPECTED_CH})"
        )
    return audio, sr, decoder


# ---------------------------------------------------------------------------
# Signal processing: bandpass, blockwise Hilbert envelope, 6-pair TDOA
# ---------------------------------------------------------------------------


def bandpass_sos_zero_phase(audio: np.ndarray, sr: int, lo_hz: float, hi_hz: float) -> np.ndarray:
    sos = signal.butter(4, [lo_hz, hi_hz], btype="bandpass", fs=sr, output="sos")
    out = np.empty_like(audio, dtype=np.float32)
    if audio.ndim == 1:
        return signal.sosfiltfilt(sos, audio.astype(np.float64)).astype(np.float32)
    for ch in range(audio.shape[1]):
        out[:, ch] = signal.sosfiltfilt(sos, audio[:, ch].astype(np.float64)).astype(np.float32)
    return out


def hilbert_envelope_fast(bp: np.ndarray) -> np.ndarray:
    n = bp.shape[0]
    n_fft = 1 << (n - 1).bit_length()
    # Use scipy.fft next_fast_len for speed & lower RAM than next power of 2
    from scipy import fft as sp_fft

    n_fft = sp_fft.next_fast_len(n)
    env = np.empty_like(bp, dtype=np.float32)
    for ch in range(bp.shape[1]):
        analytic = signal.hilbert(bp[:, ch].astype(np.float32), N=n_fft)[:n]
        env[:, ch] = np.abs(analytic).astype(np.float32)
    return env


def blockwise_noise_floor(env: np.ndarray, sr: int, block_s: float = 2.0) -> tuple[np.ndarray, int]:
    block_len = int(round(block_s * sr))
    n_samples, n_ch = env.shape
    n_blocks = max(1, (n_samples + block_len - 1) // block_len)
    floors = np.empty((n_blocks, n_ch), dtype=np.float64)
    for b in range(n_blocks):
        s0 = b * block_len
        s1 = min(n_samples, s0 + block_len)
        seg = env[s0:s1]
        med = np.median(seg, axis=0)
        mad = np.median(np.abs(seg - med[None, :]), axis=0)
        floors[b] = np.maximum(med + 1.4826 * mad, 1e-12)
    return floors, block_len


def _parabolic_peak_sub(arr: np.ndarray, peak_idx: np.ndarray) -> np.ndarray:
    """Vectorized 3-point parabolic refinement for interior peaks along last axis."""
    n_len = arr.shape[-1]
    batch_idx = np.arange(arr.shape[0])
    # Handle 2D (B, L)
    left_i = np.clip(peak_idx - 1, 0, n_len - 1)
    right_i = np.clip(peak_idx + 1, 0, n_len - 1)
    y_m = arr[batch_idx, left_i]
    y_0 = arr[batch_idx, peak_idx]
    y_p = arr[batch_idx, right_i]
    denom = y_m - 2.0 * y_0 + y_p
    interior = (peak_idx > 0) & (peak_idx < n_len - 1) & (np.abs(denom) > 1e-20)
    delta = np.where(interior, 0.5 * (y_m - y_p) / np.where(interior, denom, 1.0), 0.0)
    return np.clip(delta, -0.5, 0.5)


def extract_coherent_clicks(
    bp: np.ndarray,
    env: np.ndarray,
    sr: int,
    ch1_thresh_db: float = 8.0,
    refractory_ms: float = 12.0,
) -> tuple[list[CoherentClick], int]:
    """Detect Ch1 peaks and compute 6-pair GCC-PHAT, WavR, EnvR, and cyclic closure."""
    floors, block_len = blockwise_noise_floor(env, sr, block_s=2.0)
    n_samples = bp.shape[0]
    block_ids = np.minimum(np.arange(n_samples) // block_len, floors.shape[0] - 1)
    ch1_thresh = floors[block_ids, 0] * (10.0 ** (ch1_thresh_db / 20.0))

    refr_samp = int(round(refractory_ms * 1e-3 * sr))
    peaks, _ = signal.find_peaks(env[:, 0], height=ch1_thresh, distance=refr_samp)
    # Keep peaks with complete ±4 ms (±64 samples) and 512-sample spectral context
    peaks = peaks[(peaks >= 64) & (peaks <= n_samples - 64)]
    n_ch1_peaks = int(len(peaks))
    if n_ch1_peaks == 0:
        return [], 0

    half_w = 64  # ±4.0 ms at 16 kHz -> 128 samples
    n_win = 2 * half_w
    n_lin = 256
    interp_factor = 16
    n_interp = n_lin * interp_factor  # 4096
    fs_interp = sr * interp_factor

    hann = np.hanning(n_win).astype(np.float64)
    freqs = np.fft.rfftfreq(n_lin, d=1.0 / sr)
    band_mask = (freqs >= 2000.0) & (freqs <= 7500.0)

    max_lag_interp = int(math.ceil(0.00085 * fs_interp))  # ±0.85 ms -> 218 samples
    # Order lag slice from -max_lag_interp to +max_lag_interp
    lag_indices = np.concatenate([
        np.arange(n_interp - max_lag_interp, n_interp),
        np.arange(0, max_lag_interp + 1),
    ])
    lag_offsets = np.arange(-max_lag_interp, max_lag_interp + 1, dtype=np.float64)

    clicks: list[CoherentClick] = []
    batch_size = 512

    for b0 in range(0, n_ch1_peaks, batch_size):
        b_peaks = peaks[b0 : b0 + batch_size]
        bsz = len(b_peaks)
        # Gather windows (bsz, 128, 4)
        offsets = np.arange(-half_w, half_w)[None, :]
        idx_mat = b_peaks[:, None] + offsets
        seg_bp = bp[idx_mat].astype(np.float64)    # (bsz, 128, 4)
        seg_env = env[idx_mat].astype(np.float64)  # (bsz, 128, 4)

        # Per-channel SNR inside ±4 ms window relative to 2 s blockwise noise floor
        p_blocks = np.minimum(b_peaks // block_len, floors.shape[0] - 1)
        peak_env = np.max(seg_env, axis=1)  # (bsz, 4)
        ch_snr_db = 20.0 * np.log10(np.maximum(peak_env, 1e-12) / floors[p_blocks])
        min_snr = np.min(ch_snr_db, axis=1)

        keep_snr = min_snr >= 6.0
        if not np.any(keep_snr):
            continue

        b_peaks = b_peaks[keep_snr]
        seg_bp = seg_bp[keep_snr]
        seg_env = seg_env[keep_snr]
        min_snr = min_snr[keep_snr]
        bsz = len(b_peaks)

        # Windowed waveforms for GCC-PHAT & WavR
        w_bp = seg_bp * hann[None, :, None]
        w_bp -= np.mean(w_bp, axis=1, keepdims=True)
        ener_bp = np.sum(w_bp * w_bp, axis=1)  # (bsz, 4)
        X_bp = np.fft.rfft(w_bp, n=n_lin, axis=1)  # (bsz, 129, 4)

        # Zero-mean tapered Hilbert envelopes for EnvR (immune to baseline DC)
        e_dm = (seg_env - np.mean(seg_env, axis=1, keepdims=True)) * hann[None, :, None]
        e_dm -= np.mean(e_dm, axis=1, keepdims=True)
        ener_env = np.sum(e_dm * e_dm, axis=1)  # (bsz, 4)
        X_env = np.fft.rfft(e_dm, n=n_lin, axis=1)  # (bsz, 129, 4)

        tau_phat_all = np.empty((bsz, 6), dtype=np.float64)
        tau_wav_all = np.empty((bsz, 6), dtype=np.float64)
        wav_r_all = np.empty((bsz, 6), dtype=np.float64)
        env_r_all = np.empty((bsz, 6), dtype=np.float64)

        n_rfft_pad = n_interp // 2 + 1
        n_rfft_base = n_lin // 2 + 1

        for p_idx, (ci, cj) in enumerate(PAIRS):
            # Cross-spectrum conj(X_i) * X_j peaks at lag tau_ij = t_j - t_i
            S_bp = np.conj(X_bp[:, :, ci]) * X_bp[:, :, cj]  # (bsz, 129)

            # 1) Regularized band-limited GCC-PHAT (suppresses bins >13 dB below cross-spectral peak)
            mag = np.abs(S_bp)
            reg_mag = 0.05 * np.max(mag[:, band_mask], axis=1, keepdims=True) + 1e-30
            P_phat = np.where(band_mask[None, :], S_bp / (mag + reg_mag), 0.0)
            P_pad = np.zeros((bsz, n_rfft_pad), dtype=np.complex128)
            P_pad[:, :n_rfft_base] = P_phat
            cc_phat = np.fft.irfft(P_pad, n=n_interp, axis=1)[:, lag_indices]
            k_phat = np.argmax(cc_phat, axis=1)
            d_phat = _parabolic_peak_sub(cc_phat, k_phat)
            tau_phat_all[:, p_idx] = (lag_offsets[k_phat] + d_phat) / fs_interp

            # 2) Waveform NCC
            S_pad = np.zeros((bsz, n_rfft_pad), dtype=np.complex128)
            S_pad[:, :n_rfft_base] = S_bp
            S_pad[:, n_rfft_base - 1] *= 0.5  # Nyquist bin scaling
            denom_w = np.sqrt(ener_bp[:, ci] * ener_bp[:, cj]) + 1e-30
            cc_wav = (np.fft.irfft(S_pad, n=n_interp, axis=1)[:, lag_indices] * interp_factor) / denom_w[:, None]
            k_wav = np.argmax(cc_wav, axis=1)
            d_wav = _parabolic_peak_sub(cc_wav, k_wav)
            tau_wav_all[:, p_idx] = (lag_offsets[k_wav] + d_wav) / fs_interp
            wav_r_all[:, p_idx] = cc_wav[np.arange(bsz), k_wav]

            # 3) Hilbert Envelope NCC
            S_env = np.conj(X_env[:, :, ci]) * X_env[:, :, cj]
            E_pad = np.zeros((bsz, n_rfft_pad), dtype=np.complex128)
            E_pad[:, :n_rfft_base] = S_env
            E_pad[:, n_rfft_base - 1] *= 0.5
            denom_e = np.sqrt(ener_env[:, ci] * ener_env[:, cj]) + 1e-30
            cc_env = (np.fft.irfft(E_pad, n=n_interp, axis=1)[:, lag_indices] * interp_factor) / denom_e[:, None]
            env_r_all[:, p_idx] = np.max(cc_env, axis=1)

        # 4-triangle cyclic closure
        clos_tris = np.empty((bsz, 4), dtype=np.float64)
        for t_idx, (i, j, k) in enumerate(TRIANGLES):
            clos_tris[:, t_idx] = np.abs(
                tau_phat_all[:, PAIR_INDEX[(i, j)]]
                + tau_phat_all[:, PAIR_INDEX[(j, k)]]
                - tau_phat_all[:, PAIR_INDEX[(i, k)]]
            )
        clos_max = np.max(clos_tris, axis=1)
        min_env_r = np.min(env_r_all, axis=1)
        min_wav_r = np.min(wav_r_all, axis=1)
        max_phat_wav_diff = np.max(np.abs(tau_phat_all - tau_wav_all), axis=1)
        max_abs_phat = np.max(np.abs(tau_phat_all), axis=1)

        valid = (
            (min_env_r >= 0.70)
            & (min_wav_r >= 0.45)
            & (clos_max <= 30.0e-6)
            & (max_phat_wav_diff <= 80.0e-6)
            & (max_abs_phat <= 0.55e-3)
        )
        for idx in np.flatnonzero(valid):
            s_idx = int(b_peaks[idx])
            clicks.append(
                CoherentClick(
                    sample_idx=s_idx,
                    time_s=s_idx / float(sr),
                    min_snr_db=float(min_snr[idx]),
                    min_env_r=float(min_env_r[idx]),
                    min_wav_r=float(min_wav_r[idx]),
                    closure_s=float(clos_max[idx]),
                    tau_phat=tau_phat_all[idx].copy(),
                    tau_wav=tau_wav_all[idx].copy(),
                )
            )

    return clicks, n_ch1_peaks


# ---------------------------------------------------------------------------
# Per-deployment 6-DOF orthogonal-triad calibration & 6-pair LS inversion
# ---------------------------------------------------------------------------


def _corner_tdoa_matrix(taus: np.ndarray, corner: int) -> np.ndarray:
    """Return (N, 3) matrix of tau(k, corner) = t_corner - t_k for k != corner."""
    others = [c for c in range(4) if c != corner]
    cols = []
    for k in others:
        if k < corner:
            cols.append(taus[:, PAIR_INDEX[(k, corner)]])
        else:
            cols.append(-taus[:, PAIR_INDEX[(corner, k)]])
    return np.column_stack(cols)


def _fit_ellipsoid_irls(Y: np.ndarray, n_iter: int = 5, huber_delta: float = 0.15) -> dict[str, Any]:
    """Fit y^T Q y = 1 (6-DOF symmetric matrix Q) via angular-balanced SVD Huber-IRLS.

    Inverse angular-bin weighting prevents dense low-elevation tracks from swamping
    the vertical baseline axis, while Huber weights suppress outlier directions.
    """
    n = Y.shape[0]
    if n < 12:
        raise RuntimeError(f"Insufficient clicks ({n}) for 6-DOF ellipsoid calibration")
    A = np.column_stack([
        Y[:, 0] ** 2,
        Y[:, 1] ** 2,
        Y[:, 2] ** 2,
        2.0 * Y[:, 0] * Y[:, 1],
        2.0 * Y[:, 0] * Y[:, 2],
        2.0 * Y[:, 1] * Y[:, 2],
    ])
    b = np.ones(n, dtype=np.float64)

    # Equalize directional coverage across the unit sphere (approx 4-deg 3D bins)
    y_norm = np.maximum(np.linalg.norm(Y, axis=1, keepdims=True), 1e-9)
    dir_keys = np.round((Y / y_norm) * 15.0).astype(np.int32)
    _, inv, counts = np.unique(dir_keys, axis=0, return_inverse=True, return_counts=True)
    w_dir = 1.0 / counts[inv].astype(np.float64)

    w_rob = np.ones(n, dtype=np.float64)
    q = np.zeros(6, dtype=np.float64)
    for _ in range(n_iter):
        sw = np.sqrt(w_dir * w_rob)
        q, _, _, _ = np.linalg.lstsq(A * sw[:, None], b * sw, rcond=None)
        res = np.abs(A @ q - 1.0)
        w_rob = np.where(res <= huber_delta, 1.0, huber_delta / np.maximum(res, 1e-12))

    Q = np.array([
        [q[0], q[3], q[4]],
        [q[3], q[1], q[5]],
        [q[4], q[5], q[2]],
    ], dtype=np.float64)

    eigvals = np.linalg.eigvalsh(Q)
    if np.any(eigvals <= 0.0):
        return {"spd": False, "cv": float("inf"), "eigvals": eigvals.tolist()}

    G = np.linalg.inv(Q)
    legs = np.sqrt(np.maximum(np.diag(G), 0.0))
    l_mean = float(np.mean(legs))
    cv = float(np.std(legs) / l_mean) if l_mean > 0 else float("inf")
    angles = []
    for i, j in ((0, 1), (0, 2), (1, 2)):
        cos_a = np.clip(G[i, j] / (legs[i] * legs[j]), -1.0, 1.0)
        angles.append(float(np.degrees(np.arccos(cos_a))))

    return {
        "spd": True,
        "legs_m": [float(x) for x in legs],
        "L_eff_m": l_mean,
        "cv": cv,
        "angles_deg": angles,
        "residual_med": float(np.median(np.abs(A @ q - 1.0))),
    }


def calibrate_deployment(
    deployment_key: str,
    c_mps: float,
    clicks: list[CoherentClick],
) -> dict[str, Any]:
    pool = [
        ck for ck in clicks
        if ck.min_snr_db >= 12.0
        and ck.min_env_r >= 0.78
        and ck.min_wav_r >= 0.50
        and ck.closure_s <= 25.0e-6
    ]
    if len(pool) < 20:
        raise RuntimeError(
            f"Deployment {deployment_key} calibration FAILED: only {len(pool)} high-SNR clicks in pool"
        )
    taus = np.array([ck.tau_phat for ck in pool], dtype=np.float64)

    corner_fits: dict[int, dict[str, Any]] = {}
    for corner in range(4):
        Y = c_mps * _corner_tdoa_matrix(taus, corner)
        corner_fits[corner] = _fit_ellipsoid_irls(Y)

    ch3 = corner_fits[2]
    best_corner = min(range(4), key=lambda c: corner_fits[c]["cv"])

    tau_13 = taus[:, PAIR_INDEX[(0, 2)]]
    p05_13_ms = float(np.percentile(tau_13, 5) * 1e3)
    p95_13_ms = float(np.percentile(tau_13, 95) * 1e3)
    asym_13_ms = p95_13_ms + p05_13_ms

    failures: list[str] = []
    if not ch3.get("spd", False):
        failures.append("Ch3 ellipsoid not SPD")
    if best_corner != 2:
        failures.append(f"Minimum CV corner is Ch{best_corner + 1}, not Ch3 (Ch3 CV={ch3['cv']:.4f})")
    if ch3["cv"] >= 0.06:
        failures.append(f"Ch3 CV={ch3['cv']*100:.2f}% >= 6.0%")
    l_eff = ch3.get("L_eff_m", 0.0)
    if not (0.44 <= l_eff <= 0.56):
        failures.append(f"Ch3 L_eff={l_eff:.4f} m outside [0.44, 0.56] m")
    for ang in ch3.get("angles_deg", []):
        if not (80.0 <= ang <= 100.0):
            failures.append(f"Inter-arm angle {ang:.2f} deg outside [80, 100] deg")
    if p95_13_ms < 0.10:
        failures.append(f"p95(tau_13)={p95_13_ms:.4f} ms < +0.10 ms")
    if asym_13_ms < 0.05:
        failures.append(f"p95+p05(tau_13)={asym_13_ms:.4f} ms < +0.05 ms")

    result = {
        "deployment_key": deployment_key,
        "c_mps": c_mps,
        "n_pool_clicks": len(pool),
        "best_corner": f"Ch{best_corner + 1}",
        "L_eff_m": l_eff,
        "legs_m": ch3.get("legs_m", []),
        "cv_pct": ch3["cv"] * 100.0,
        "angles_deg": ch3.get("angles_deg", []),
        "p05_tau13_ms": p05_13_ms,
        "p95_tau13_ms": p95_13_ms,
        "asym_tau13_ms": asym_13_ms,
        "all_corner_cv_pct": {f"Ch{c+1}": corner_fits[c]["cv"] * 100.0 for c in range(4)},
        "passed": len(failures) == 0,
        "failures": failures,
    }
    if failures:
        raise RuntimeError(
            f"Deployment {deployment_key} 6-DOF calibration ABORTED: " + "; ".join(failures)
        )
    return result


def invert_bearings_6pair(
    clicks: list[CoherentClick],
    l_eff_m: float,
    c_mps: float,
) -> list[BearingClick]:
    """Invert 3D unit bearings via 6-pair least squares on the Ch3-corner orthogonal triad."""
    if not clicks:
        return []
    # Sensor positions: Ch1=(0,0,+L), Ch2=(+L,0,0), Ch3=(0,0,0), Ch4=(0,+L,0)
    pos = np.array([
        [0.0, 0.0, l_eff_m],
        [l_eff_m, 0.0, 0.0],
        [0.0, 0.0, 0.0],
        [0.0, l_eff_m, 0.0],
    ], dtype=np.float64)
    D = np.array([(pos[i] - pos[j]) / c_mps for i, j in PAIRS], dtype=np.float64)  # (6, 3)
    pinv_D = np.linalg.pinv(D)  # (3, 6)

    taus = np.array([ck.tau_phat for ck in clicks], dtype=np.float64)  # (N, 6)
    u_raw = taus @ pinv_D.T  # (N, 3)
    norms = np.linalg.norm(u_raw, axis=1)
    u_unit = u_raw / np.maximum(norms[:, None], 1e-12)
    # Evaluate 6-pair fit RMS against the normalized unit bearing u_unit
    pred = u_unit @ D.T
    fit_rms = np.sqrt(np.mean((pred - taus) ** 2, axis=1))

    valid = (norms >= 0.88) & (norms <= 1.12) & (fit_rms <= 25.0e-6)
    out: list[BearingClick] = []
    for idx in np.flatnonzero(valid):
        ck = clicks[idx]
        u = u_unit[idx]
        az_deg = float(np.degrees(np.arctan2(u[1], u[0])))
        el_deg = float(np.degrees(np.arcsin(np.clip(u[2], -1.0, 1.0))))
        out.append(
            BearingClick(
                sample_idx=ck.sample_idx,
                time_s=ck.time_s,
                u=u,
                az_deg=az_deg,
                el_deg=el_deg,
                norm_u=float(norms[idx]),
                fit_rms_s=float(fit_rms[idx]),
                min_snr_db=ck.min_snr_db,
            )
        )
    return out


# ---------------------------------------------------------------------------
# Causal 3D tracking & non-chaining multipath collapse
# ---------------------------------------------------------------------------


def _az_diff_deg(a: float, b: float) -> float:
    return abs(((a - b + 180.0) % 360.0) - 180.0)


def track_clicks_3d(
    clicks: list[BearingClick],
    max_dt_s: float = 10.0,
    max_ang_deg: float = 6.5,
    min_clicks: int = 20,
) -> list[Track]:
    ordered = sorted(clicks, key=lambda c: c.time_s)
    cos_thresh = math.cos(math.radians(max_ang_deg))
    active: list[list[BearingClick]] = []
    finished: list[list[BearingClick]] = []

    for ck in ordered:
        best_i = -1
        best_dot = cos_thresh
        still_active: list[list[BearingClick]] = []
        for tr in active:
            if ck.time_s - tr[-1].time_s > max_dt_s:
                finished.append(tr)
            else:
                still_active.append(tr)
        active = still_active

        for i, tr in enumerate(active):
            u_state = np.mean([x.u for x in tr[-5:]], axis=0)
            u_nrm = float(np.linalg.norm(u_state))
            if u_nrm > 1e-12:
                u_state /= u_nrm
            dot = float(np.dot(ck.u, u_state))
            if dot >= best_dot:
                best_dot = dot
                best_i = i
        if best_i >= 0:
            active[best_i].append(ck)
        else:
            active.append([ck])

    all_raw = finished + active
    tracks: list[Track] = []
    tid = 0
    for clist in all_raw:
        if len(clist) < min_clicks:
            continue
        U = np.array([c.u for c in clist], dtype=np.float64)
        u_med = np.median(U, axis=0)
        nrm = float(np.linalg.norm(u_med))
        u_med = u_med / nrm if nrm > 1e-12 else U[0]
        az = float(np.degrees(np.arctan2(u_med[1], u_med[0])))
        el = float(np.median([c.el_deg for c in clist]))
        tracks.append(Track(track_id=tid, clicks=clist, az_deg=az, el_deg=el, u_med=u_med))
        tid += 1
    return tracks


def is_time_locked_echo(
    t1: np.ndarray,
    t2: np.ndarray,
    min_lag_s: float = 0.025,
    max_lag_s: float = 1.150,
    bin_width_s: float = 0.025,
    min_pairs: int = 10,
    min_enrichment: float = 5.0,
) -> bool:
    """Check if t2 is time-locked to t1 (in either direction) at lag 25–1150 ms."""
    if len(t1) < min_pairs or len(t2) < min_pairs:
        return False
    n_bins = int(round((max_lag_s - min_lag_s) / bin_width_s))
    edges_a = np.linspace(min_lag_s, max_lag_s, n_bins + 1)
    edges_b = edges_a + 0.5 * bin_width_s

    for src, dst in ((t1, t2), (t2, t1)):
        lo_idx = np.searchsorted(dst, src + min_lag_s, side="left")
        hi_idx = np.searchsorted(dst, src + max_lag_s, side="right")
        lags: list[np.ndarray] = []
        for i in range(len(src)):
            if hi_idx[i] > lo_idx[i]:
                lags.append(dst[lo_idx[i] : hi_idx[i]] - src[i])
        if not lags:
            continue
        all_lags = np.concatenate(lags)
        if len(all_lags) < min_pairs:
            continue
        mean_bin = len(all_lags) / float(n_bins)
        for edges in (edges_a, edges_b):
            hist, _ = np.histogram(all_lags, bins=edges)
            peak = int(np.max(hist))
            if peak >= min_pairs and mean_bin > 0 and (peak / mean_bin) >= min_enrichment:
                return True
    return False


def collapse_multipath(tracks: list[Track]) -> list[tuple[float, list[Track], Track]]:
    """Non-chaining azimuth + echo-lock clustering; return (anchor_az, members, direct)."""
    ordered = sorted(tracks, key=lambda tr: (-len(tr.clicks), tr.clicks[0].time_s, tr.az_deg))
    clusters: list[dict[str, Any]] = []

    for tr in ordered:
        tr_t = tr.times
        best_ci = -1
        best_daz = 999.0
        for ci, cl in enumerate(clusters):
            daz = _az_diff_deg(tr.az_deg, cl["anchor_az"])
            if daz <= 10.0:
                if daz < best_daz:
                    best_daz = daz
                    best_ci = ci
            elif daz <= 16.0:
                if is_time_locked_echo(cl["anchor_t"], tr_t):
                    if daz < best_daz:
                        best_daz = daz
                        best_ci = ci
        if best_ci >= 0:
            clusters[best_ci]["members"].append(tr)
        else:
            clusters.append({
                "anchor_az": tr.az_deg,
                "anchor_t": tr_t,
                "members": [tr],
            })

    out: list[tuple[float, list[Track], Track]] = []
    for cl in clusters:
        members = cl["members"]
        max_n = max(len(m.clicks) for m in members)
        eligible = [m for m in members if len(m.clicks) >= 0.25 * max_n]
        direct = min(eligible, key=lambda m: m.el_deg)
        out.append((cl["anchor_az"], members, direct))

    # Post-clustering multipath guard across final direct-path representatives:
    # if two selected direct tracks lie within 16 deg azimuth and are time-locked
    # echoes (e.g., missed during initial anchor-only clustering), collapse them
    # and retain the lower-elevation direct path.
    merged_any = True
    while merged_any and len(out) > 1:
        merged_any = False
        for i in range(len(out)):
            if merged_any:
                break
            _, mem_i, dir_i = out[i]
            t_i = dir_i.times
            for j in range(i + 1, len(out)):
                _, mem_j, dir_j = out[j]
                if _az_diff_deg(dir_i.az_deg, dir_j.az_deg) <= 16.0 and is_time_locked_echo(t_i, dir_j.times):
                    keep_dir = dir_i if dir_i.el_deg <= dir_j.el_deg else dir_j
                    combined_members = mem_i + mem_j
                    out[i] = (keep_dir.az_deg, combined_members, keep_dir)
                    out.pop(j)
                    merged_any = True
                    break
    return out


# ---------------------------------------------------------------------------
# Deterministic full-band (50 Hz–7.8 kHz) uniform-track species filter
# ---------------------------------------------------------------------------


def compute_quiet_floor_psd(fullband_ch1: np.ndarray, sr: int) -> tuple[np.ndarray, np.ndarray]:
    n = len(fullband_ch1)
    win_len = 512
    hann = np.hanning(win_len).astype(np.float64)
    starts = np.linspace(0, max(0, n - win_len), 400, dtype=int)
    psds = np.empty((len(starts), win_len // 2 + 1), dtype=np.float64)
    for i, s0 in enumerate(starts):
        seg = fullband_ch1[s0 : s0 + win_len].astype(np.float64)
        spec = np.fft.rfft(seg * hann)
        psds[i] = (spec.real ** 2 + spec.imag ** 2)
    p_floor = np.maximum(np.percentile(psds, 20, axis=0), 1e-30)
    freqs = np.fft.rfftfreq(win_len, d=1.0 / sr)
    return freqs, p_floor


def measure_click_fwhm_ms(raw_ch1: np.ndarray, sample_indices: np.ndarray, sr: int) -> float:
    """Median 1.5–7.5 kHz Hilbert-envelope full-width at half-maximum (outer -6 dB span in ±4 ms)."""
    sos = signal.butter(4, [1500.0, 7500.0], btype="bandpass", fs=sr, output="sos")
    n = len(raw_ch1)
    pad = int(round(0.05 * sr))            # ±50 ms context for zero-phase filter
    half_search = int(round(0.004 * sr))   # ±4 ms click packet window
    fwhms: list[float] = []

    for s in sample_indices:
        s = int(s)
        a = max(0, s - pad)
        b = min(n, s + pad)
        if b - a < 64:
            continue
        seg = signal.sosfiltfilt(sos, raw_ch1[a:b].astype(np.float64))
        env = np.abs(signal.hilbert(seg))
        c_rel = s - a
        w0 = max(0, c_rel - half_search)
        w1 = min(len(env), c_rel + half_search + 1)
        sub = env[w0:w1]
        pk = float(np.max(sub))
        if pk <= 0.0:
            continue
        half = 0.5 * pk
        above = np.flatnonzero(sub >= half)
        if len(above) == 0:
            continue
        first_i = int(above[0])
        last_i = int(above[-1])
        # Linear sub-sample interpolation at outermost half-max crossings
        if first_i > 0:
            denom = sub[first_i] - sub[first_i - 1]
            t_left = (first_i - 1) + ((half - sub[first_i - 1]) / denom if denom > 0 else 0.0)
        else:
            t_left = 0.0
        if last_i < len(sub) - 1:
            denom = sub[last_i] - sub[last_i + 1]
            t_right = last_i + ((sub[last_i] - half) / denom if denom > 0 else 0.0)
        else:
            t_right = float(len(sub) - 1)
        fwhms.append((t_right - t_left) * 1000.0 / sr)

    return float(np.median(fwhms)) if fwhms else 0.0


def classify_species(
    track: Track,
    fullband_ch1: np.ndarray,
    raw_ch1: np.ndarray,
    freqs: np.ndarray,
    p_floor: np.ndarray,
    sr: int,
) -> tuple[str, dict[str, float]]:
    n_clicks = len(track.clicks)
    n_spec = min(120, n_clicks)
    spec_sel = np.unique(np.round(np.linspace(0, n_clicks - 1, n_spec)).astype(int))
    n_fwhm = min(25, n_clicks)
    fwhm_sel = np.unique(np.round(np.linspace(0, n_clicks - 1, n_fwhm)).astype(int))

    win_len = 512
    half_w = win_len // 2
    hann = np.hanning(win_len).astype(np.float64)
    n_sig = len(fullband_ch1)

    psds = np.empty((len(spec_sel), win_len // 2 + 1), dtype=np.float64)
    for i, ci in enumerate(spec_sel):
        s = track.clicks[int(ci)].sample_idx
        s0 = max(0, min(n_sig - win_len, s - half_w))
        seg = fullband_ch1[s0 : s0 + win_len].astype(np.float64)
        spec = np.fft.rfft(seg * hann)
        psds[i] = spec.real ** 2 + spec.imag ** 2

    p_p75 = np.percentile(psds, 75, axis=0)
    p_med = np.percentile(psds, 50, axis=0)

    def band_snr(p: np.ndarray, lo: float, hi: float) -> float:
        m = (freqs >= lo) & (freqs <= hi)
        return float(10.0 * np.log10(np.maximum(np.mean(p[m]), 1e-30) / np.maximum(np.mean(p_floor[m]), 1e-30)))

    def band_exc(p: np.ndarray, lo: float, hi: float) -> float:
        m = (freqs >= lo) & (freqs <= hi)
        return float(np.mean(np.maximum(p[m] - p_floor[m], 0.0)))

    snr_p75_200_500 = band_snr(p_p75, 200.0, 500.0)
    snr_p75_500_2000 = band_snr(p_p75, 500.0, 2000.0)
    snr_p75_2000_4500 = band_snr(p_p75, 2000.0, 4500.0)

    snr_med_200_500 = band_snr(p_med, 200.0, 500.0)
    snr_med_500_2000 = band_snr(p_med, 500.0, 2000.0)

    exc_p75_200_500 = band_exc(p_p75, 200.0, 500.0)
    exc_p75_2000_4500 = band_exc(p_p75, 2000.0, 4500.0)
    exc_p75_1000_4500 = band_exc(p_p75, 1000.0, 4500.0)
    exc_p75_6500_7800 = band_exc(p_p75, 6500.0, 7800.0)

    exc_med_1000_4500 = band_exc(p_med, 1000.0, 4500.0)
    exc_med_6500_7800 = band_exc(p_med, 6500.0, 7800.0)

    eps = 1e-30
    exc_ratio_p75_db = float(10.0 * np.log10((exc_p75_1000_4500 + eps) / (exc_p75_6500_7800 + eps)))
    exc_ratio_med_db = float(10.0 * np.log10((exc_med_1000_4500 + eps) / (exc_med_6500_7800 + eps)))

    fwhm_indices = np.array([track.clicks[int(ci)].sample_idx for ci in fwhm_sel], dtype=np.int64)
    fwhm_med_ms = measure_click_fwhm_ms(raw_ch1, fwhm_indices, sr)

    minke_veto = (
        (snr_p75_200_500 > snr_p75_500_2000 + 3.5 and snr_p75_200_500 >= 10.0)
        or (snr_med_200_500 > snr_med_500_2000 + 3.5 and snr_med_200_500 >= 9.0)
        or (exc_p75_200_500 > 10.0 * exc_p75_2000_4500 and snr_p75_200_500 >= 11.0)
    )
    hf_delph_veto = (
        (fwhm_med_ms < 0.55)
        or (exc_ratio_p75_db < 5.0 and exc_ratio_med_db < 5.0)
    )

    if minke_veto:
        label = "veto_minke"
    elif hf_delph_veto:
        label = "veto_hf_delphinid"
    elif max(snr_p75_500_2000, snr_p75_2000_4500) < 8.0:
        label = "veto_low_snr"
    elif exc_ratio_p75_db < 6.0:
        label = "veto_low_exc_ratio"
    else:
        label = "SW"

    metrics = {
        "n_clicks": float(n_clicks),
        "snr_p75_200_500": snr_p75_200_500,
        "snr_p75_500_2000": snr_p75_500_2000,
        "snr_p75_2000_4500": snr_p75_2000_4500,
        "snr_med_200_500": snr_med_200_500,
        "snr_med_500_2000": snr_med_500_2000,
        "exc_ratio_p75_db": exc_ratio_p75_db,
        "exc_ratio_med_db": exc_ratio_med_db,
        "fwhm_med_ms": fwhm_med_ms,
    }
    return label, metrics


# ---------------------------------------------------------------------------
# Cues, tangent-plane Theil-Sen kinematics, and opportunity scoring
# ---------------------------------------------------------------------------


def detect_cues(whale_id: int, times: np.ndarray, dur_s: float) -> list[Cue]:
    cues: list[Cue] = []
    n = len(times)
    if n < 6:
        return cues

    # A_ACCEL: 6 prior ICIs + 3 accelerated ICIs
    if n >= 10:
        icis = np.diff(times)
        last_accel = -1e9
        for i in range(0, len(icis) - 8):
            prior = icis[i : i + 6]
            post = icis[i + 6 : i + 9]
            if float(np.max(prior)) > 2.5:
                continue
            med = float(np.median(prior))
            if not (0.40 <= med <= 1.50):
                continue
            q75, q25 = np.percentile(prior, [75, 25])
            if (q75 - q25) > 0.35 * med:
                continue
            if float(np.mean(post)) <= 0.72 * med and float(np.max(post)) <= 0.85 * med:
                t0 = float(times[i + 9])
                if t0 - last_accel >= REFRACTORY_CUE_S:
                    cues.append(Cue(caller_id=whale_id, subtype="A_ACCEL", t0=t0))
                    last_accel = t0

    # A_PAUSE: >= 6 clicks in [t_last - 10 s, t_last] followed by >= 8 s silence
    last_pause = -1e9
    for i in range(n):
        t_last = float(times[i])
        gap = (float(times[i + 1]) - t_last) if i + 1 < n else (dur_s - t_last)
        if gap < 8.0:
            continue
        lo = int(np.searchsorted(times, t_last - 10.0, side="left"))
        count_in_10s = i - lo + 1
        if count_in_10s >= 6:
            t0 = t_last + 8.0
            if t0 - last_pause >= REFRACTORY_CUE_S:
                cues.append(Cue(caller_id=whale_id, subtype="A_PAUSE", t0=t0))
                last_pause = t0

    return cues


def _tangent_basis(u_ref: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    ux, uy, uz = float(u_ref[0]), float(u_ref[1]), float(u_ref[2])
    r_xy = math.hypot(ux, uy)
    if r_xy > 1e-9:
        e_az = np.array([-uy / r_xy, ux / r_xy, 0.0], dtype=np.float64)
        e_el = np.array([-uz * ux / r_xy, -uz * uy / r_xy, r_xy], dtype=np.float64)
    else:
        e_az = np.array([1.0, 0.0, 0.0], dtype=np.float64)
        e_el = np.array([0.0, 1.0, 0.0], dtype=np.float64)
    return e_az, e_el


def _project_tangent_deg(U: np.ndarray, u_ref: np.ndarray, e_az: np.ndarray, e_el: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Exact spherical log-map projection onto local (e_az, e_el) tangent plane in degrees."""
    dots = np.clip(U @ u_ref, -1.0, 1.0)
    theta = np.arccos(dots)
    v_tan = U - dots[:, None] * u_ref[None, :]
    sin_th = np.linalg.norm(v_tan, axis=1)
    scale = np.where(sin_th > 1e-12, theta / np.where(sin_th > 1e-12, sin_th, 1.0), 1.0)
    p_rad = v_tan * scale[:, None]
    rad2deg = 180.0 / math.pi
    x_deg = (p_rad @ e_az) * rad2deg
    y_deg = (p_rad @ e_el) * rad2deg
    return x_deg, y_deg


def theil_sen_slope_2d(
    t_s: np.ndarray,
    x_deg: np.ndarray,
    y_deg: np.ndarray,
) -> tuple[float, float, float]:
    """Exact pairwise median slope (deg/min) in (az, el) plus median residual jitter (deg)."""
    n = len(t_s)
    ii, jj = np.triu_indices(n, k=1)
    dt_min = (t_s[jj] - t_s[ii]) / 60.0
    valid = dt_min > 1e-9
    ii = ii[valid]
    jj = jj[valid]
    dt_min = dt_min[valid]
    vx = float(np.median((x_deg[jj] - x_deg[ii]) / dt_min))
    vy = float(np.median((y_deg[jj] - y_deg[ii]) / dt_min))
    t_min = (t_s - t_s[0]) / 60.0
    ix = float(np.median(x_deg - vx * t_min))
    iy = float(np.median(y_deg - vy * t_min))
    rx = x_deg - (vx * t_min + ix)
    ry = y_deg - (vy * t_min + iy)
    jitter = float(np.median(np.hypot(rx, ry)))
    return vx, vy, jitter


def score_file_cues(
    meta: FileMeta,
    dur_s: float,
    sw_tracks: dict[int, tuple[np.ndarray, np.ndarray, np.ndarray]],  # id -> (times, U, u_med)
    cues: list[Cue],
    is_shifted: bool = False,
    post_offset_s: float = 0.0,
    cue_shift_s: float = 0.0,
) -> tuple[list[ScoredEvent], dict[str, int]]:
    """Score all eligible (A -> B) opportunities chronologically with 30 s per-B refractory."""
    abstentions = {
        "edge": 0,
        "caller_sparse": 0,
        "sparse_pre": 0,
        "sparse_post": 0,
        "sep<15deg": 0,
        "refractory_B": 0,
    }
    if len(sw_tracks) < 2 or not cues:
        return [], abstentions

    eval_cues = sorted(
        [(c.t0 + cue_shift_s, c.caller_id, c.subtype) for c in cues],
        key=lambda x: (x[0], x[1], x[2]),
    )
    whale_ids = sorted(sw_tracks.keys())
    last_scored_b: dict[int, float] = {}
    events: list[ScoredEvent] = []

    max_t0 = dur_s - EDGE_MARGIN_S - post_offset_s

    for t_eval, cid, subtype in eval_cues:
        t_a, u_a_arr, u_a_med = sw_tracks[cid]
        # Caller causal bearing u_A(t_eval)
        a_lo = int(np.searchsorted(t_a, t_eval - 20.0, side="left"))
        a_hi = int(np.searchsorted(t_a, t_eval, side="right"))
        n_a_recent = a_hi - a_lo
        if n_a_recent >= 2:
            take0 = max(a_lo, a_hi - 5)
            u_a = np.mean(u_a_arr[take0:a_hi], axis=0)
            nrm = float(np.linalg.norm(u_a))
            u_a = u_a / nrm if nrm > 1e-12 else u_a_med
        elif is_shifted or cue_shift_s != 0.0:
            u_a = u_a_med
        else:
            u_a = None

        for bid in whale_ids:
            if bid == cid:
                continue
            if t_eval < EDGE_MARGIN_S or t_eval > max_t0:
                abstentions["edge"] += 1
                continue
            if u_a is None:
                abstentions["caller_sparse"] += 1
                continue

            t_b, u_b_arr, _ = sw_tracks[bid]
            pre_lo = int(np.searchsorted(t_b, t_eval - WINDOW_W, side="left"))
            pre_hi = int(np.searchsorted(t_b, t_eval, side="right"))
            n_pre = pre_hi - pre_lo
            if n_pre < MIN_CLICKS_W or (t_b[pre_hi - 1] - t_b[pre_lo]) < MIN_SPAN_W:
                abstentions["sparse_pre"] += 1
                continue

            post_start = t_eval + post_offset_s
            post_end = post_start + WINDOW_W
            post_lo = int(np.searchsorted(t_b, post_start, side="right"))
            post_hi = int(np.searchsorted(t_b, post_end, side="right"))
            n_post = post_hi - post_lo
            if n_post < MIN_CLICKS_W or (t_b[post_hi - 1] - t_b[post_lo]) < MIN_SPAN_W:
                abstentions["sparse_post"] += 1
                continue

            u_ref = np.mean(u_b_arr[max(pre_lo, pre_hi - 5) : pre_hi], axis=0)
            u_ref /= float(np.linalg.norm(u_ref))

            dot_ab = float(np.clip(np.dot(u_a, u_ref), -1.0, 1.0))
            sep_deg = math.degrees(math.acos(dot_ab))
            if sep_deg < MIN_SEP_DEG:
                abstentions["sep<15deg"] += 1
                continue

            if bid in last_scored_b and (t_eval - last_scored_b[bid]) < REFRACTORY_B_S:
                abstentions["refractory_B"] += 1
                continue

            e_az, e_el = _tangent_basis(u_ref)
            x_pre, y_pre_c = _project_tangent_deg(u_b_arr[pre_lo:pre_hi], u_ref, e_az, e_el)
            x_post, y_post_c = _project_tangent_deg(u_b_arr[post_lo:post_hi], u_ref, e_az, e_el)

            v_pre_az, v_pre_el, jit_pre = theil_sen_slope_2d(t_b[pre_lo:pre_hi], x_pre, y_pre_c)
            v_post_az, v_post_el, jit_post = theil_sen_slope_2d(t_b[post_lo:post_hi], x_post, y_post_c)

            v_pre_3d = v_pre_az * e_az + v_pre_el * e_el
            v_post_3d = v_post_az * e_az + v_post_el * e_el

            e_ab = u_a - dot_ab * u_ref
            e_ab /= float(np.linalg.norm(e_ab))

            y_pre = float(np.dot(v_pre_3d, e_ab))
            y_post = float(np.dot(v_post_3d, e_ab))
            resid = y_post - RHO_M0 * y_pre
            acc = y_post - y_pre
            maneuver = float(np.hypot(v_post_az - v_pre_az, v_post_el - v_pre_el))

            ici_pre = float(np.median(np.diff(t_b[pre_lo:pre_hi])))
            ici_post = float(np.median(np.diff(t_b[post_lo:post_hi])))

            last_scored_b[bid] = t_eval
            events.append(
                ScoredEvent(
                    date_utc=meta.date_utc,
                    filename=meta.filename,
                    site=meta.site,
                    deployment=meta.deployment,
                    caller_id=cid,
                    listener_id=bid,
                    subtype=subtype,
                    t0=t_eval,
                    sep_deg=sep_deg,
                    y_pre=y_pre,
                    y_post=y_post,
                    residual=resid,
                    acc_twd=acc,
                    maneuver_mag=maneuver,
                    n_pre=n_pre,
                    n_post=n_post,
                    jitter_pre_deg=jit_pre,
                    jitter_post_deg=jit_post,
                    delta_ici_b=ici_post - ici_pre,
                )
            )

    return events, abstentions


# ---------------------------------------------------------------------------
# Lloyd's mirror 3D depth-rate & exact t_emit diagnostic
# ---------------------------------------------------------------------------


def lloyds_mirror_solve(
    el_d_deg: float,
    dt_s: float,
    depth_m: float,
    c_mps: float,
) -> tuple[float, float, float, float] | None:
    """Flat-surface / bottom-lander Lloyd's mirror inversion for (R_d, z_w, r_h, el_s_pred_deg)."""
    if el_d_deg < 3.0 or dt_s <= 0.0:
        return None
    dR = c_mps * dt_s
    if dR <= 0.0 or dR >= 2.0 * depth_m:
        return None
    sin_el = math.sin(math.radians(el_d_deg))
    cos_el = math.cos(math.radians(el_d_deg))
    denom = 4.0 * depth_m * sin_el + 2.0 * dR
    if denom <= 1e-9:
        return None
    R_d = (4.0 * depth_m * depth_m - dR * dR) / denom
    if R_d <= 0.0:
        return None
    z_w = depth_m - R_d * sin_el
    r_h = R_d * cos_el
    if z_w < 0.0 or z_w > depth_m or r_h <= 0.0:
        return None
    el_s_pred = math.degrees(math.atan2(depth_m + z_w, r_h))
    return R_d, z_w, r_h, el_s_pred


def extract_lloyd_points_for_cluster(
    cluster: WhaleCluster,
    depth_m: float,
    c_mps: float,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Match direct track clicks to higher-elevation echo members passing <= 1 deg closure.

    Returns (times_s, depths_m, ranges_m, unit_bearings).
    """
    echo_members = [m for m in cluster.members if m.track_id != cluster.direct.track_id and m.el_deg > cluster.direct.el_deg + 1.0]
    if not echo_members:
        empty = np.empty(0, dtype=np.float64)
        return empty, empty, empty, np.empty((0, 3), dtype=np.float64)

    echo_clicks = sorted(
        [ck for m in echo_members for ck in m.clicks],
        key=lambda ck: ck.time_s,
    )
    e_times = np.array([ck.time_s for ck in echo_clicks], dtype=np.float64)
    e_els = np.array([ck.el_deg for ck in echo_clicks], dtype=np.float64)

    t_out: list[float] = []
    z_out: list[float] = []
    r_out: list[float] = []
    u_out: list[np.ndarray] = []
    for ck in cluster.direct.clicks:
        if ck.el_deg < 3.0:
            continue
        lo = int(np.searchsorted(e_times, ck.time_s + 0.025, side="left"))
        hi = int(np.searchsorted(e_times, ck.time_s + 1.150, side="right"))
        best_err = 1.000001
        best_sol: tuple[float, float] | None = None
        for j in range(lo, hi):
            dt = float(e_times[j] - ck.time_s)
            sol = lloyds_mirror_solve(ck.el_deg, dt, depth_m, c_mps)
            if sol is None:
                continue
            R_d, z_w, _, el_s_pred = sol
            err = abs(float(e_els[j]) - el_s_pred)
            if err <= 1.0 and err < best_err:
                best_err = err
                best_sol = (z_w, R_d)
        if best_sol is not None:
            t_out.append(ck.time_s)
            z_out.append(best_sol[0])
            r_out.append(best_sol[1])
            u_out.append(ck.u)

    u_arr = np.array(u_out, dtype=np.float64) if u_out else np.empty((0, 3), dtype=np.float64)
    return np.array(t_out, dtype=np.float64), np.array(z_out, dtype=np.float64), np.array(r_out, dtype=np.float64), u_arr


def theil_sen_1d(t_s: np.ndarray, val: np.ndarray) -> float:
    n = len(t_s)
    ii, jj = np.triu_indices(n, k=1)
    dt_min = (t_s[jj] - t_s[ii]) / 60.0
    valid = dt_min > 1e-9
    return float(np.median((val[jj[valid]] - val[ii[valid]]) / dt_min[valid]))


# ---------------------------------------------------------------------------
# Statistical inference, controls, and verdict engine
# ---------------------------------------------------------------------------


def whole_date_sign_flip_p(deltas: np.ndarray, seed: int, k_flips: int = K_SIGN_FLIPS) -> float:
    n = len(deltas)
    if n == 0:
        return 1.0
    obs = abs(float(np.mean(deltas)))
    rng = np.random.default_rng(seed)
    signs = rng.choice(np.array([-1.0, 1.0]), size=(k_flips, n))
    null_means = np.abs(np.mean(signs * deltas[None, :], axis=1))
    return float((1 + int(np.sum(null_means >= obs - 1e-12))) / float(k_flips + 1))


def _sign(x: float) -> int:
    if x > 0:
        return 1
    if x < 0:
        return -1
    return 0


def run_cohort_inference(
    file_bundles: list[dict[str, Any]],
    subtype_filter: str | None = None,
    post_offset_s: float = 0.0,
    drop_dates: set[str] | None = None,
    k_shifts: int = K_SHIFTS,
) -> dict[str, Any]:
    """Run observed scoring, K=999 circular shifts, sign flips, pre-cue symmetry, LODO, stability."""
    bundles = [
        b for b in sorted(file_bundles, key=lambda x: x["meta"].filename)
        if drop_dates is None or b["meta"].date_utc not in drop_dates
    ]

    def _filter_cues(cues: list[Cue]) -> list[Cue]:
        if subtype_filter is None:
            return cues
        return [c for c in cues if c.subtype == subtype_filter]

    obs_events: list[ScoredEvent] = []
    pre_events: list[ScoredEvent] = []
    total_abstentions = {
        "edge": 0,
        "caller_sparse": 0,
        "sparse_pre": 0,
        "sparse_post": 0,
        "sep<15deg": 0,
        "refractory_B": 0,
    }

    for b in bundles:
        cues_use = _filter_cues(b["cues"])
        ev, abst = score_file_cues(
            b["meta"], b["dur_s"], b["sw_tracks"], cues_use,
            is_shifted=False, post_offset_s=post_offset_s, cue_shift_s=0.0,
        )
        obs_events.extend(ev)
        for k, v in abst.items():
            total_abstentions[k] += v

        if post_offset_s == 0.0:
            ev_pre, _ = score_file_cues(
                b["meta"], b["dur_s"], b["sw_tracks"], cues_use,
                is_shifted=False, post_offset_s=0.0, cue_shift_s=-WINDOW_W,
            )
            pre_events.extend(ev_pre)

    # Group observed events by date
    by_date: dict[str, list[ScoredEvent]] = {}
    for ev in obs_events:
        by_date.setdefault(ev.date_utc, []).append(ev)
    dates_obs = sorted(by_date.keys())
    n_dates = len(dates_obs)

    by_date_pre: dict[str, list[ScoredEvent]] = {}
    for ev in pre_events:
        by_date_pre.setdefault(ev.date_utc, []).append(ev)

    if n_dates == 0:
        return {
            "n_dates": 0,
            "n_events": 0,
            "n_dates_BLE": 0,
            "n_dates_SAV": 0,
            "abstentions": total_abstentions,
            "Delta_hat": None,
            "p_shift": 1.0,
            "p_date": 1.0,
            "per_date": [],
        }

    # Pre-index bundles with >= 2 SW whales and >= 1 cue
    active_bundles = [
        b for b in bundles
        if len(b["sw_tracks"]) >= 2 and len(_filter_cues(b["cues"])) > 0
    ]

    all_dates_track = sorted(set(dates_obs) | set(by_date_pre.keys()))
    all_date_to_idx = {d: i for i, d in enumerate(all_dates_track)}
    n_all_dates = len(all_dates_track)
    obs_pos_in_all = np.array([all_date_to_idx[d] for d in dates_obs], dtype=int)

    R_shift_all = np.full((n_all_dates, k_shifts), np.nan, dtype=np.float64)
    A_shift_all = np.full((n_all_dates, k_shifts), np.nan, dtype=np.float64)
    ICI_shift_all = np.full((n_all_dates, k_shifts), np.nan, dtype=np.float64)
    MAN_shift_all = np.full((n_all_dates, k_shifts), np.nan, dtype=np.float64)

    rng_shift = np.random.default_rng(42)
    for k in range(k_shifts):
        # Collect per-date residuals on draw k
        d_res: dict[int, list[float]] = {}
        d_acc: dict[int, list[float]] = {}
        d_ici: dict[int, list[float]] = {}
        d_man: dict[int, list[float]] = {}
        for b in active_bundles:
            dur = b["dur_s"]
            shift = float(rng_shift.uniform(45.0, max(45.1, dur - 45.0)))
            cues_use = _filter_cues(b["cues"])
            shifted_cues = [
                Cue(caller_id=c.caller_id, subtype=c.subtype, t0=(c.t0 + shift) % dur)
                for c in cues_use
            ]
            s_ev, _ = score_file_cues(
                b["meta"], dur, b["sw_tracks"], shifted_cues,
                is_shifted=True, post_offset_s=post_offset_s, cue_shift_s=0.0,
            )
            d_idx = all_date_to_idx.get(b["meta"].date_utc)
            if d_idx is None:
                continue
            for ev in s_ev:
                d_res.setdefault(d_idx, []).append(ev.residual)
                d_acc.setdefault(d_idx, []).append(ev.acc_twd)
                d_ici.setdefault(d_idx, []).append(ev.delta_ici_b)
                d_man.setdefault(d_idx, []).append(ev.maneuver_mag)
        for d_idx, vals in d_res.items():
            R_shift_all[d_idx, k] = float(np.mean(vals))
            A_shift_all[d_idx, k] = float(np.mean(d_acc[d_idx]))
            ICI_shift_all[d_idx, k] = float(np.mean(d_ici[d_idx]))
            MAN_shift_all[d_idx, k] = float(np.mean(d_man[d_idx]))

    R_shift = R_shift_all[obs_pos_in_all]
    A_shift = A_shift_all[obs_pos_in_all]
    ICI_shift = ICI_shift_all[obs_pos_in_all]
    MAN_shift = MAN_shift_all[obs_pos_in_all]
    date_to_idx = {d: i for i, d in enumerate(dates_obs)}

    R_obs = np.array([float(np.mean([e.residual for e in by_date[d]])) for d in dates_obs], dtype=np.float64)
    A_obs = np.array([float(np.mean([e.acc_twd for e in by_date[d]])) for d in dates_obs], dtype=np.float64)
    ICI_obs = np.array([float(np.mean([e.delta_ici_b for e in by_date[d]])) for d in dates_obs], dtype=np.float64)
    MAN_obs = np.array([float(np.mean([e.maneuver_mag for e in by_date[d]])) for d in dates_obs], dtype=np.float64)

    def _nanmean_safe(arr: np.ndarray, axis: int) -> np.ndarray:
        valid = np.sum(~np.isnan(arr), axis=axis)
        s = np.nansum(arr, axis=axis)
        return np.where(valid > 0, s / np.maximum(valid, 1), 0.0)

    mu_shift_r = _nanmean_safe(R_shift, axis=1)
    mu_shift_a = _nanmean_safe(A_shift, axis=1)
    mu_shift_ici = _nanmean_safe(ICI_shift, axis=1)
    mu_shift_man = _nanmean_safe(MAN_shift, axis=1)

    deltas_r = R_obs - mu_shift_r
    deltas_a = A_obs - mu_shift_a
    delta_hat = float(np.mean(deltas_r))
    delta_acc = float(np.mean(deltas_a))
    delta_ici = float(np.mean(ICI_obs - mu_shift_ici))
    delta_man = float(np.mean(MAN_obs - mu_shift_man))

    # T_k equal-date means across non-NaN dates on each draw
    valid_draws_r = np.any(~np.isnan(R_shift), axis=0)
    T_k = _nanmean_safe(R_shift[:, valid_draws_r], axis=0)
    T_obs = float(np.mean(R_obs))
    T_mean_perm = float(np.mean(T_k)) if len(T_k) > 0 else 0.0
    T_mean_eq_dates = float(np.mean(mu_shift_r))
    p_shift = float((1 + int(np.sum(np.abs(T_k - T_mean_perm) >= abs(T_obs - T_mean_perm) - 1e-12))) / float(len(T_k) + 1))

    A_k = _nanmean_safe(A_shift[:, valid_draws_r], axis=0)
    A_obs_mean = float(np.mean(A_obs))
    A_mean = float(np.mean(A_k)) if len(A_k) > 0 else 0.0
    p_shift_acc = float((1 + int(np.sum(np.abs(A_k - A_mean) >= abs(A_obs_mean - A_mean) - 1e-12))) / float(len(A_k) + 1))

    p_date = whole_date_sign_flip_p(deltas_r, seed=43)
    p_date_acc = whole_date_sign_flip_p(deltas_a, seed=45)

    # Pre-cue symmetry control (report paired dates directly matching Delta_diff alongside all pre-cue dates)
    pre_info: dict[str, Any] = {
        "n_dates_pre": 0,
        "n_dates_paired": 0,
        "n_events_pre": len(pre_events),
        "Delta_pre": None,
        "Delta_pre_all_dates": None,
        "Delta_diff": None,
        "p_pre_diff": 1.0,
    }
    mu_shift_all_r = _nanmean_safe(R_shift_all, axis=1)
    if post_offset_s == 0.0 and by_date_pre:
        pre_deltas_all: list[float] = []
        pre_deltas_paired: list[float] = []
        paired_diffs: list[float] = []
        for d in sorted(by_date_pre.keys()):
            r_pre_d = float(np.mean([e.residual for e in by_date_pre[d]]))
            shift_d = float(mu_shift_all_r[all_date_to_idx[d]])
            delta_pre_d = r_pre_d - shift_d
            pre_deltas_all.append(delta_pre_d)
            if d in date_to_idx:
                pre_deltas_paired.append(delta_pre_d)
                paired_diffs.append(float(R_obs[date_to_idx[d]]) - r_pre_d)
        pre_info["n_dates_pre"] = len(pre_deltas_all)
        pre_info["n_dates_paired"] = len(paired_diffs)
        pre_info["Delta_pre_all_dates"] = float(np.mean(pre_deltas_all))
        pre_info["Delta_pre"] = float(np.mean(pre_deltas_paired)) if pre_deltas_paired else float(np.mean(pre_deltas_all))
        if paired_diffs:
            pd_arr = np.array(paired_diffs, dtype=np.float64)
            pre_info["Delta_diff"] = float(np.mean(pd_arr))
            pre_info["p_pre_diff"] = whole_date_sign_flip_p(pd_arr, seed=44)

    # LODO forecast skill & stability / leverage
    lodo_alphas: list[float] = []
    mse0_dates: list[float] = []
    mse1_dates: list[float] = []
    mae0_dates: list[float] = []
    mae1_dates: list[float] = []
    if n_dates >= 2:
        for i, d in enumerate(dates_obs):
            alpha_m = float(np.mean(np.delete(deltas_r, i)))
            lodo_alphas.append(alpha_m)
            errs0 = np.array([e.residual for e in by_date[d]], dtype=np.float64)
            errs1 = errs0 - alpha_m
            mse0_dates.append(float(np.mean(errs0 ** 2)))
            mse1_dates.append(float(np.mean(errs1 ** 2)))
            mae0_dates.append(float(np.mean(np.abs(errs0))))
            mae1_dates.append(float(np.mean(np.abs(errs1))))
        lodo_min = float(min(lodo_alphas))
        lodo_max = float(max(lodo_alphas))
        lodo_same_sign = all(_sign(a) == _sign(delta_hat) and _sign(delta_hat) != 0 for a in lodo_alphas)
        mse_m0: float | None = float(np.mean(mse0_dates))
        mse_m1: float | None = float(np.mean(mse1_dates))
        mae_m0: float | None = float(np.mean(mae0_dates))
        mae_m1: float | None = float(np.mean(mae1_dates))
        mse_saving: float | None = mse_m0 - mse_m1
        mae_saving: float | None = mae_m0 - mae_m1
    else:
        lodo_min = lodo_max = delta_hat
        lodo_same_sign = False
        mse_m0 = mse_m1 = mae_m0 = mae_m1 = None
        mse_saving = mae_saving = None

    sum_abs = abs(float(np.sum(deltas_r)))
    if sum_abs > 1e-12:
        contribs = deltas_r * _sign(delta_hat) / sum_abs
        max_leverage: float | None = float(np.max(contribs))
        max_leverage_date = dates_obs[int(np.argmax(contribs))]
    else:
        max_leverage = None
        max_leverage_date = None

    # Site, deployment, and direct primary-event subtype partition breakdowns
    site_map = {d: by_date[d][0].site for d in dates_obs}
    dep_map = {d: by_date[d][0].deployment for d in dates_obs}

    def _subset_summary(pred) -> dict[str, Any]:
        idxs = [i for i, d in enumerate(dates_obs) if pred(d)]
        if not idxs:
            return {"n_dates": 0, "n_events": 0, "Delta_hat": None, "p_date": 1.0}
        sub_d = deltas_r[idxs]
        n_ev = sum(len(by_date[dates_obs[i]]) for i in idxs)
        return {
            "n_dates": len(idxs),
            "n_events": n_ev,
            "Delta_hat": float(np.mean(sub_d)),
            "p_date": whole_date_sign_flip_p(sub_d, seed=46),
        }

    def _subtype_partition_summary(st_name: str) -> dict[str, Any]:
        d_vals: list[float] = []
        n_ev = 0
        for i, d in enumerate(dates_obs):
            st_evs = [e.residual for e in by_date[d] if e.subtype == st_name]
            if st_evs:
                n_ev += len(st_evs)
                d_vals.append(float(np.mean(st_evs)) - float(mu_shift_r[i]))
        if not d_vals:
            return {"n_dates": 0, "n_events": 0, "Delta_hat": None, "p_date": 1.0}
        arr = np.array(d_vals, dtype=np.float64)
        return {
            "n_dates": len(d_vals),
            "n_events": n_ev,
            "Delta_hat": float(np.mean(arr)),
            "p_date": whole_date_sign_flip_p(arr, seed=47),
        }

    ble_sub = _subset_summary(lambda d: site_map[d] == "BLE")
    sav_sub = _subset_summary(lambda d: site_map[d] == "SAV")
    adeon3_sub = _subset_summary(lambda d: dep_map[d] == "ADEON3")
    adeon4_sub = _subset_summary(lambda d: dep_map[d] == "ADEON4")
    accel_part = _subtype_partition_summary("A_ACCEL")
    pause_part = _subtype_partition_summary("A_PAUSE")

    per_date_rows = []
    valid_shift_counts = [int(np.sum(~np.isnan(R_shift[i]))) for i in range(n_dates)]
    for i, d in enumerate(dates_obs):
        evs = by_date[d]
        r_pre_val = float(np.mean([e.residual for e in by_date_pre[d]])) if d in by_date_pre else None
        per_date_rows.append({
            "date_utc": d,
            "site": site_map[d],
            "deployment": dep_map[d],
            "n_events": len(evs),
            "n_accel": sum(1 for e in evs if e.subtype == "A_ACCEL"),
            "n_pause": sum(1 for e in evs if e.subtype == "A_PAUSE"),
            "R_obs": float(R_obs[i]),
            "mu_shift": float(mu_shift_r[i]),
            "Delta_d": float(deltas_r[i]),
            "A_obs": float(A_obs[i]),
            "Delta_acc_d": float(deltas_a[i]),
            "R_pre": r_pre_val,
            "n_shift_valid_draws": valid_shift_counts[i],
        })

    # Secondary diagnostics summary (click counts, jitter, maneuver, ICI)
    mean_n_pre = float(np.mean([e.n_pre for e in obs_events]))
    mean_n_post = float(np.mean([e.n_post for e in obs_events]))
    mean_jit_pre = float(np.mean([e.jitter_pre_deg for e in obs_events]))
    mean_jit_post = float(np.mean([e.jitter_post_deg for e in obs_events]))

    return {
        "n_dates": n_dates,
        "n_events": len(obs_events),
        "n_dates_BLE": ble_sub["n_dates"],
        "n_dates_SAV": sav_sub["n_dates"],
        "abstentions": total_abstentions,
        "T_obs": T_obs,
        "T_shift_mean": T_mean_perm,
        "T_shift_mean_perm": T_mean_perm,
        "T_shift_mean_eq_dates": T_mean_eq_dates,
        "min_valid_shifts_per_date": min(valid_shift_counts) if valid_shift_counts else 0,
        "Delta_hat": delta_hat,
        "p_shift": p_shift,
        "p_date": p_date,
        "zero_shrinkage": {
            "Delta_acc": delta_acc,
            "p_shift_acc": p_shift_acc,
            "p_date_acc": p_date_acc,
        },
        "pre_cue_symmetry": pre_info,
        "lodo": {
            "range": [lodo_min, lodo_max],
            "all_same_sign": lodo_same_sign,
            "MSE_M0": mse_m0,
            "MSE_M1": mse_m1,
            "MSE_saving": mse_saving,
            "MAE_M0": mae_m0,
            "MAE_M1": mae_m1,
            "MAE_saving": mae_saving,
        },
        "stability": {
            "max_single_date_leverage": max_leverage,
            "max_leverage_date": max_leverage_date,
        },
        "subgroups": {
            "BLE": ble_sub,
            "SAV": sav_sub,
            "ADEON3": adeon3_sub,
            "ADEON4": adeon4_sub,
            "A_ACCEL_primary_partition": accel_part,
            "A_PAUSE_primary_partition": pause_part,
        },
        "secondary": {
            "maneuver_mag_obs_mean": float(np.mean(MAN_obs)),
            "maneuver_mag_shift_adj": delta_man,
            "delta_ici_b_obs_mean": float(np.mean(ICI_obs)),
            "delta_ici_b_shift_adj": delta_ici,
            "mean_n_pre": mean_n_pre,
            "mean_n_post": mean_n_post,
            "mean_jitter_pre_deg": mean_jit_pre,
            "mean_jitter_post_deg": mean_jit_post,
        },
        "per_date": per_date_rows,
        "events": obs_events,
    }


def evaluate_lloyds_subset(file_bundles: list[dict[str, Any]], obs_events: list[ScoredEvent]) -> dict[str, Any]:
    """Compute Lloyd's mirror 3D depth-rate subset & non-vacuous t_emit / propagation diagnostics."""
    bundle_by_file = {b["meta"].filename: b for b in file_bundles}
    dz_diffs: list[float] = []
    dates_covered: set[str] = set()
    t_emit_pairs: list[dict[str, Any]] = []

    for ev in obs_events:
        b = bundle_by_file[ev.filename]
        lloyd_map = b.get("lloyd_points", {})
        if ev.listener_id not in lloyd_map:
            continue
        t_l, z_l, r_l, u_l = lloyd_map[ev.listener_id]
        if len(t_l) < 12:
            continue
        pre_m = (t_l >= ev.t0 - WINDOW_W) & (t_l <= ev.t0)
        post_m = (t_l > ev.t0) & (t_l <= ev.t0 + WINDOW_W)
        if int(np.sum(pre_m)) < 6 or int(np.sum(post_m)) < 6:
            continue
        dz_pre = theil_sen_1d(t_l[pre_m], z_l[pre_m])
        dz_post = theil_sen_1d(t_l[post_m], z_l[post_m])
        dz_diffs.append(dz_post - dz_pre)
        dates_covered.add(ev.date_utc)

        # Strictly past-only caller range & 3D position in [t0 - W, t0]
        if ev.caller_id in lloyd_map:
            t_a, _, r_a, u_a = lloyd_map[ev.caller_id]
            a_m = (t_a >= ev.t0 - WINDOW_W) & (t_a <= ev.t0)
            if int(np.sum(a_m)) >= 1:
                c_mps = b["meta"].c_mps
                r_a_est = float(np.median(r_a[a_m]))
                r_b_est = float(np.median(r_l[pre_m]))
                u_a_est = np.median(u_a[a_m], axis=0)
                u_a_est /= max(float(np.linalg.norm(u_a_est)), 1e-12)
                u_b_est = np.median(u_l[pre_m], axis=0)
                u_b_est /= max(float(np.linalg.norm(u_b_est)), 1e-12)
                d_ab = float(np.linalg.norm(r_a_est * u_a_est - r_b_est * u_b_est))
                t_prop_s = (d_ab + r_b_est - r_a_est) / c_mps

                # First post-cue click on B's direct track (entering Theil-Sen)
                t_b_dir = b["sw_tracks"][ev.listener_id][0]
                post_idx = int(np.searchsorted(t_b_dir, ev.t0, side="right"))
                t_b_first_post = float(t_b_dir[post_idx]) if post_idx < len(t_b_dir) else float(t_l[post_m][0])

                t_emit_a = ev.t0 - r_a_est / c_mps
                t_emit_b_first = t_b_first_post - r_b_est / c_mps
                t_emit_diff_s = t_emit_b_first - t_emit_a
                first_post_after_tprop = (t_b_first_post >= ev.t0 + t_prop_s)
                t_emit_pairs.append({
                    "r_a_m": r_a_est,
                    "r_b_m": r_b_est,
                    "d_ab_m": d_ab,
                    "t_prop_s": t_prop_s,
                    "t_emit_diff_s": t_emit_diff_s,
                    "first_post_after_tprop": first_post_after_tprop,
                })

    t_emit_diffs = [x["t_emit_diff_s"] for x in t_emit_pairs]
    t_props = [x["t_prop_s"] for x in t_emit_pairs]

    return {
        "n_depth_events": len(dz_diffs),
        "n_events": len(dz_diffs),
        "n_dates": len(dates_covered),
        "mean_delta_dz_m_per_min": float(np.mean(dz_diffs)) if dz_diffs else None,
        "median_delta_dz_m_per_min": float(np.median(dz_diffs)) if dz_diffs else None,
        "n_t_emit_solved": len(t_emit_pairs),
        "n_t_emit_negative": sum(1 for d in t_emit_diffs if d < 0.0),
        "min_t_emit_diff_s": float(min(t_emit_diffs)) if t_emit_diffs else None,
        "med_t_emit_diff_s": float(np.median(t_emit_diffs)) if t_emit_diffs else None,
        "min_t_prop_s": float(min(t_props)) if t_props else None,
        "med_t_prop_s": float(np.median(t_props)) if t_props else None,
        "n_t_prop_gt_3s": sum(1 for tp in t_props if tp > 3.0),
        "n_first_post_after_tprop": sum(1 for x in t_emit_pairs if x["first_post_after_tprop"]),
        "median_r_a_m": float(np.median([x["r_a_m"] for x in t_emit_pairs])) if t_emit_pairs else None,
        "median_r_b_m": float(np.median([x["r_b_m"] for x in t_emit_pairs])) if t_emit_pairs else None,
        "median_d_ab_m": float(np.median([x["d_ab_m"] for x in t_emit_pairs])) if t_emit_pairs else None,
    }


def decide_verdict(
    primary: dict[str, Any],
    accel_only: dict[str, Any],
    calibrations: dict[str, dict[str, Any]],
    placebo_summary: dict[str, Any] | None,
) -> dict[str, Any]:
    """Apply unambiguous pre-registered verdict rules from experiments/adeon-listener-plan.md."""
    scored_deps = {row["deployment"] for row in primary.get("per_date", [])}
    cal_ok = all(
        c["passed"]
        for c in calibrations.values()
        if not scored_deps or DEPLOYMENTS[c["deployment_key"]]["deployment"] in scored_deps
    ) and len(calibrations) > 0

    if placebo_summary is None:
        placebo_ok = False
    else:
        placebo_ok = True
        for mode in ("single_ch4", "multi_stagger"):
            pm = placebo_summary.get(mode, {})
            if not (
                pm.get("click_collapse_frac", 0.0) >= 0.99
                and pm.get("surviving_sw_tracks", 1) == 0
                and pm.get("surviving_events", 1) == 0
            ):
                placebo_ok = False

    coverage_checks = {
        "dates_ge_12": primary["n_dates"] >= 12,
        "ble_ge_4": primary["n_dates_BLE"] >= 4,
        "sav_ge_4": primary["n_dates_SAV"] >= 4,
        "events_ge_100": primary["n_events"] >= 100,
        "calibration_ok": cal_ok,
        "placebo_ok": placebo_ok,
    }
    coverage_passed = all(coverage_checks.values())

    if not coverage_passed:
        other_ok = all(v for k, v in coverage_checks.items() if k != "placebo_ok")
        v_label = "INCONCLUSIVE (placebo not run)" if (placebo_summary is None and other_ok) else "INCONCLUSIVE (coverage gap)"
        return {
            "verdict": v_label,
            "coverage_passed": False,
            "coverage_checks": coverage_checks,
            "gates": {},
        }

    dh = float(primary["Delta_hat"])
    sgn = _sign(dh)
    pre = primary["pre_cue_symmetry"]
    zs = primary["zero_shrinkage"]
    lodo = primary["lodo"]
    stab = primary["stability"]
    sub = primary["subgroups"]

    d_pre = pre.get("Delta_pre")
    d_diff = pre.get("Delta_diff")
    pre_mag_ok = (d_pre is not None) and (abs(dh) > abs(float(d_pre)))
    pre_full_ok = (
        pre_mag_ok
        and pre.get("p_pre_diff", 1.0) <= 0.05
        and d_diff is not None
        and _sign(float(d_diff)) == sgn
    )

    ble_d = sub["BLE"].get("Delta_hat")
    sav_d = sub["SAV"].get("Delta_hat")
    acc_sub_d = accel_only.get("Delta_hat")
    max_lev = stab["max_single_date_leverage"]

    gates = {
        "G1_effect_size_ge_0.35": abs(dh) >= 0.35,
        "G2_p_shift_and_p_date_le_0.05": (primary["p_shift"] <= 0.05 and primary["p_date"] <= 0.05),
        "G3_pre_cue_symmetry": pre_full_ok,
        "G4_zero_shrinkage_acc": (_sign(zs["Delta_acc"]) == sgn and zs["p_shift_acc"] <= 0.05),
        "G5_lodo_mse_gain_gt_0": (lodo["MSE_saving"] is not None and lodo["MSE_saving"] > 0.0),
        "G6_stability_and_leverage": (lodo["all_same_sign"] and max_lev is not None and max_lev <= 0.35),
        "G7_site_and_accel_consistency": (
            ble_d is not None and _sign(float(ble_d)) == sgn
            and sav_d is not None and _sign(float(sav_d)) == sgn
            and acc_sub_d is not None and _sign(float(acc_sub_d)) == sgn
        ),
    }

    if all(gates.values()):
        verdict = "PASS"
    elif (
        primary["p_shift"] > 0.05
        or primary["p_date"] > 0.05
        or abs(dh) < 0.35
        or not pre_mag_ok
    ):
        verdict = "FAIL"
    else:
        verdict = "INCONCLUSIVE"

    return {
        "verdict": verdict,
        "coverage_passed": True,
        "coverage_checks": coverage_checks,
        "gates": gates,
    }


# ---------------------------------------------------------------------------
# End-to-end audio processing pipeline
# ---------------------------------------------------------------------------


def process_audio_stage1(audio: np.ndarray, sr: int) -> dict[str, Any]:
    """Decode-independent Stage 1: 2–7.5 kHz bandpass, Hilbert envelope, coherent clicks."""
    bp = bandpass_sos_zero_phase(audio, sr, 2000.0, 7500.0)
    env = hilbert_envelope_fast(bp)
    clicks, n_ch1_peaks = extract_coherent_clicks(bp, env, sr)
    return {
        "dur_s": audio.shape[0] / float(sr),
        "n_ch1_peaks": n_ch1_peaks,
        "clicks": clicks,
    }


def process_audio_stage2(
    meta: FileMeta,
    audio: np.ndarray,
    sr: int,
    stage1: dict[str, Any],
    l_eff_m: float,
) -> dict[str, Any]:
    """Stage 2: 6-pair LS inversion, 3D tracking, multipath collapse, species filter, cues."""
    bearing_clicks = invert_bearings_6pair(stage1["clicks"], l_eff_m, meta.c_mps)
    tracks = track_clicks_3d(bearing_clicks)
    raw_clusters = collapse_multipath(tracks)

    # Full-band 50 Hz–7.8 kHz Ch1 for deterministic uniform-track species filter
    raw_ch1 = audio[:, 0]
    fullband_ch1 = bandpass_sos_zero_phase(raw_ch1, sr, 50.0, 7800.0)
    freqs, p_floor = compute_quiet_floor_psd(fullband_ch1, sr)

    clusters: list[WhaleCluster] = []
    sw_tracks: dict[int, tuple[np.ndarray, np.ndarray, np.ndarray]] = {}
    lloyd_points: dict[int, tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]] = {}
    all_cues: list[Cue] = []
    veto_counts: dict[str, int] = {}

    for cid, (anchor_az, members, direct) in enumerate(raw_clusters):
        label, metrics = classify_species(direct, fullband_ch1, raw_ch1, freqs, p_floor, sr)
        wc = WhaleCluster(
            cluster_id=cid,
            anchor_az=anchor_az,
            members=members,
            direct=direct,
            species=label,
            species_metrics=metrics,
        )
        clusters.append(wc)
        veto_counts[label] = veto_counts.get(label, 0) + 1
        if label == "SW":
            t_arr = direct.times
            u_arr = direct.bearings
            sw_tracks[cid] = (t_arr, u_arr, direct.u_med)
            lloyd_points[cid] = extract_lloyd_points_for_cluster(wc, meta.depth_m, meta.c_mps)
            all_cues.extend(detect_cues(cid, t_arr, stage1["dur_s"]))

    return {
        "meta": meta,
        "dur_s": stage1["dur_s"],
        "n_ch1_peaks": stage1["n_ch1_peaks"],
        "n_coherent_clicks": len(stage1["clicks"]),
        "n_3d_clicks": len(bearing_clicks),
        "n_raw_tracks": len(tracks),
        "n_clusters": len(clusters),
        "n_sw_tracks": len(sw_tracks),
        "species_counts": veto_counts,
        "clusters": clusters,
        "sw_tracks": sw_tracks,
        "lloyd_points": lloyd_points,
        "cues": all_cues,
    }


def apply_shift_placebo(audio: np.ndarray, sr: int, mode: str) -> np.ndarray:
    shifted = audio.copy()
    if mode == "single_ch4":
        shifted[:, 3] = np.roll(shifted[:, 3], int(round(1.037 * sr)))
    elif mode == "multi_stagger":
        shifted[:, 1] = np.roll(shifted[:, 1], int(round(1.037 * sr)))
        shifted[:, 2] = np.roll(shifted[:, 2], int(round(2.173 * sr)))
        shifted[:, 3] = np.roll(shifted[:, 3], int(round(3.419 * sr)))
    else:
        raise ValueError(f"Unknown placebo mode: {mode}")
    return shifted


def run_dataset(
    audio_dir: Path,
    cohort: str,
    sha256_path: Path | None,
    run_placebo: bool,
    k_shifts: int = K_SHIFTS,
) -> dict[str, Any]:
    if not audio_dir.is_dir():
        raise FileNotFoundError(f"Audio directory not found: {audio_dir}")

    if cohort == "holdout":
        expected_names = HOLDOUT_FILES
        files = [audio_dir / name for name in expected_names]
        missing = [p.name for p in files if not p.is_file()]
        if missing:
            raise FileNotFoundError(
                f"Missing {len(missing)} pre-registered holdout FLAC(s) in {audio_dir}: {', '.join(missing)}"
            )
        if sha256_path is None:
            raise ValueError("--sha256 is required for --holdout runs")
        verified_hashes = verify_sha256_files(files, sha256_path, base_dir=audio_dir)
    elif cohort == "dev":
        files = [audio_dir / name for name in DEV_DEEP_FILES]
        missing = [p.name for p in files if not p.is_file()]
        if missing:
            raise FileNotFoundError(
                f"Missing {len(missing)} expected spent dev FLAC(s) in {audio_dir}: {', '.join(missing)}"
            )
        verified_hashes = verify_sha256_files(files, sha256_path, base_dir=audio_dir) if sha256_path else {}
    else:
        raise ValueError(f"Unknown cohort: {cohort}")

    metas = [parse_file_meta(p) for p in files]
    if cohort == "holdout":
        leaked = [m.filename for m in metas if m.date_utc in SPENT_DEV_DATES]
        if leaked:
            raise RuntimeError(f"Spent dev date leaked into holdout cohort: {leaked}")

    # Pass 1: Decode and extract coherent clicks per file (keep compact stage1, free raw audio between passes)
    stage1_by_file: dict[str, dict[str, Any]] = {}
    clicks_by_amar: dict[str, list[CoherentClick]] = {}
    decoders_used: set[str] = set()

    for m in metas:
        audio, sr, decoder = decode_flac(m.path)
        decoders_used.add(decoder)
        st1 = process_audio_stage1(audio, sr)
        stage1_by_file[m.filename] = st1
        clicks_by_amar.setdefault(m.amar, []).extend(st1["clicks"])

    # Per-deployment 6-DOF calibration
    calibrations: dict[str, dict[str, Any]] = {}
    for amar in sorted(clicks_by_amar.keys()):
        calibrations[amar] = calibrate_deployment(amar, DEPLOYMENTS[amar]["c_mps"], clicks_by_amar[amar])

    # Pass 2: Bearing inversion, tracking, multipath collapse, species filter, cues (+ optional dual placebos)
    bundles: list[dict[str, Any]] = []
    placebo_acc: dict[str, dict[str, int]] = {
        "single_ch4": {"n_3d_clicks": 0, "surviving_sw_tracks": 0, "surviving_events": 0},
        "multi_stagger": {"n_3d_clicks": 0, "surviving_sw_tracks": 0, "surviving_events": 0},
    }

    for m in metas:
        audio, sr, _ = decode_flac(m.path)
        l_eff = calibrations[m.amar]["L_eff_m"]
        b = process_audio_stage2(m, audio, sr, stage1_by_file[m.filename], l_eff)
        bundles.append(b)

        if run_placebo:
            for pmode in ("single_ch4", "multi_stagger"):
                p_audio = apply_shift_placebo(audio, sr, pmode)
                p_st1 = process_audio_stage1(p_audio, sr)
                p_b = process_audio_stage2(m, p_audio, sr, p_st1, l_eff)
                p_evs, _ = score_file_cues(m, p_b["dur_s"], p_b["sw_tracks"], p_b["cues"])
                placebo_acc[pmode]["n_3d_clicks"] += p_b["n_3d_clicks"]
                placebo_acc[pmode]["surviving_sw_tracks"] += p_b["n_sw_tracks"]
                placebo_acc[pmode]["surviving_events"] += len(p_evs)

    total_real_3d = sum(b["n_3d_clicks"] for b in bundles)
    placebo_summary: dict[str, Any] | None = None
    if run_placebo:
        placebo_summary = {}
        for pmode in ("single_ch4", "multi_stagger"):
            p_3d = placebo_acc[pmode]["n_3d_clicks"]
            collapse = 1.0 - (p_3d / float(total_real_3d)) if total_real_3d > 0 else 0.0
            placebo_summary[pmode] = {
                "real_3d_clicks": total_real_3d,
                "placebo_3d_clicks": p_3d,
                "click_collapse_frac": collapse,
                "surviving_sw_tracks": placebo_acc[pmode]["surviving_sw_tracks"],
                "surviving_events": placebo_acc[pmode]["surviving_events"],
            }

    # Primary & mandatory controls
    primary = run_cohort_inference(bundles, subtype_filter=None, post_offset_s=0.0, k_shifts=k_shifts)
    accel_only = run_cohort_inference(bundles, subtype_filter="A_ACCEL", post_offset_s=0.0, k_shifts=k_shifts)
    pause_only = run_cohort_inference(bundles, subtype_filter="A_PAUSE", post_offset_s=0.0, k_shifts=k_shifts)
    guard_band = run_cohort_inference(bundles, subtype_filter=None, post_offset_s=GUARD_SHIFT_S, k_shifts=k_shifts)

    has_adj = any(b["meta"].date_utc == ADJACENT_SENSITIVITY_DROP_DATE for b in bundles)
    adj_sensitivity = (
        run_cohort_inference(bundles, drop_dates={ADJACENT_SENSITIVITY_DROP_DATE}, k_shifts=k_shifts)
        if has_adj else None
    )

    lloyds_diag = evaluate_lloyds_subset(bundles, primary.get("events", []))
    verdict_info = decide_verdict(primary, accel_only, calibrations, placebo_summary)

    # Strip non-JSON event dataclasses into serializable summaries
    def _clean_inf(d: dict[str, Any] | None) -> dict[str, Any] | None:
        if d is None:
            return None
        out = {k: v for k, v in d.items() if k != "events"}
        return out

    species_totals: dict[str, int] = {}
    file_summaries: list[dict[str, Any]] = []
    for b in bundles:
        for k, v in b["species_counts"].items():
            species_totals[k] = species_totals.get(k, 0) + v
        file_summaries.append({
            "filename": b["meta"].filename,
            "date_utc": b["meta"].date_utc,
            "deployment": b["meta"].deployment,
            "site": b["meta"].site,
            "amar": b["meta"].amar,
            "dur_s": round(b["dur_s"], 3),
            "n_ch1_peaks": b["n_ch1_peaks"],
            "n_coherent_clicks": b["n_coherent_clicks"],
            "n_3d_clicks": b["n_3d_clicks"],
            "n_raw_tracks": b["n_raw_tracks"],
            "n_clusters": b["n_clusters"],
            "n_sw_tracks": b["n_sw_tracks"],
            "species_counts": b["species_counts"],
            "n_cues_total": len(b["cues"]),
            "n_cues_accel": sum(1 for c in b["cues"] if c.subtype == "A_ACCEL"),
            "n_cues_pause": sum(1 for c in b["cues"] if c.subtype == "A_PAUSE"),
            "tracks": [
                {
                    "cluster_id": cl.cluster_id,
                    "species": cl.species,
                    "n_members": len(cl.members),
                    "n_direct_clicks": len(cl.direct.clicks),
                    "az_deg": round(cl.direct.az_deg, 2),
                    "el_deg": round(cl.direct.el_deg, 2),
                    "metrics": {mk: round(mv, 3) for mk, mv in cl.species_metrics.items()},
                }
                for cl in b["clusters"]
            ],
        })

    return {
        "checker": "adeon_listener_check.py",
        "cohort": cohort,
        "decoders_used": sorted(decoders_used),
        "n_files": len(bundles),
        "sha256_verified_count": len(verified_hashes),
        "totals": {
            "n_ch1_peaks": sum(b["n_ch1_peaks"] for b in bundles),
            "n_coherent_clicks": sum(b["n_coherent_clicks"] for b in bundles),
            "n_3d_clicks": total_real_3d,
            "n_raw_tracks": sum(b["n_raw_tracks"] for b in bundles),
            "n_clusters": sum(b["n_clusters"] for b in bundles),
            "n_sw_tracks": sum(b["n_sw_tracks"] for b in bundles),
            "species_counts": species_totals,
            "n_cues_total": sum(len(b["cues"]) for b in bundles),
            "n_cues_accel": sum(sum(1 for c in b["cues"] if c.subtype == "A_ACCEL") for b in bundles),
            "n_cues_pause": sum(sum(1 for c in b["cues"] if c.subtype == "A_PAUSE") for b in bundles),
        },
        "calibrations": calibrations,
        "placebos": placebo_summary,
        "primary": _clean_inf(primary),
        "controls": {
            "A_ACCEL_separate_refractory": _clean_inf(accel_only),
            "A_PAUSE_separate_refractory": _clean_inf(pause_only),
            "guard_band_plus_3s": _clean_inf(guard_band),
            "drop_2019_05_01": _clean_inf(adj_sensitivity),
        },
        "lloyds_mirror": lloyds_diag,
        "verdict": verdict_info,
        "files": file_summaries,
    }


# ---------------------------------------------------------------------------
# Comprehensive synthetic self-test (`--selftest`)
# ---------------------------------------------------------------------------


def _fractional_delay(sig: np.ndarray, delay_samples: float) -> np.ndarray:
    n = len(sig)
    spec = np.fft.rfft(sig)
    freqs = np.fft.rfftfreq(n)
    shifted = spec * np.exp(-2j * math.pi * freqs * delay_samples)
    return np.fft.irfft(shifted, n=n)


def _synth_sw_click(sr: int, dur_ms: float = 12.0, f0_hz: float = 2800.0) -> np.ndarray:
    n = int(round(dur_ms * 1e-3 * sr))
    t = (np.arange(n) - n / 2.0) / sr
    # Multi-pulse sperm-whale-like click (~1.3 ms envelope FWHM, peak ~2.8 kHz)
    p0 = np.exp(-0.5 * (t / 0.00055) ** 2) * np.sin(2.0 * math.pi * f0_hz * t)
    p1 = 0.55 * np.exp(-0.5 * ((t - 0.0022) / 0.00055) ** 2) * np.sin(2.0 * math.pi * (f0_hz * 0.9) * (t - 0.0022))
    sig = p0 + p1
    return sig / (np.max(np.abs(sig)) + 1e-12)


def _synth_minke_pulse(sr: int, dur_ms: float = 24.0) -> np.ndarray:
    n = int(round(dur_ms * 1e-3 * sr))
    t = (np.arange(n) - n / 2.0) / sr
    # Strong 200-500 Hz pulse plus clear HF transient so 2-7.5 kHz detector tracks it
    lo = 1.0 * np.exp(-0.5 * (t / 0.004) ** 2) * np.sin(2.0 * math.pi * 320.0 * t)
    hi = 0.25 * np.exp(-0.5 * (t / 0.0008) ** 2) * np.sin(2.0 * math.pi * 2600.0 * t)
    sig = lo + hi
    return sig / (np.max(np.abs(sig)) + 1e-12)


def _synth_delphinid_click(sr: int, dur_ms: float = 12.0) -> np.ndarray:
    n = int(round(dur_ms * 1e-3 * sr))
    t = (np.arange(n) - n / 2.0) / sr
    # Ultra-short ~0.15 ms high-frequency click peaking near 7 kHz
    sig = np.exp(-0.5 * (t / 0.00010) ** 2) * np.cos(2.0 * math.pi * 7100.0 * t)
    return sig / (np.max(np.abs(sig)) + 1e-12)


def run_selftest() -> None:
    print("[selftest] 1. Bit-exact 24-bit FLAC decoding & SHA-256 tamper check ...")
    rng = np.random.default_rng(12345)
    sr = EXPECTED_SR
    if sf is not None and shutil.which("flac"):
        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            f_path = td_path / "AMAR384.20200101T000000Z.flac"
            # Quantize to exact 24-bit PCM levels so FLAC encoding is lossless
            ints = rng.integers(-4000000, 4000000, size=(sr * 2, 4), dtype=np.int32)
            ref = (ints.astype(np.float32) / np.float32(8388608.0))
            sf.write(str(f_path), ref, sr, subtype="PCM_24", format="FLAC")

            dec_cli, sr_cli, mode_cli = decode_flac(f_path, prefer_flac_cli=True)
            dec_sf, sr_sf = sf.read(str(f_path), dtype="float32", always_2d=True)
            assert sr_cli == sr_sf == sr
            max_diff = float(np.max(np.abs(dec_cli - dec_sf)))
            assert max_diff == 0.0, f"flac-dc vs soundfile mismatch: {max_diff}"
            assert float(np.max(np.abs(dec_cli - ref))) == 0.0

            # SHA-256 valid + tamper + missing checks
            digest = compute_sha256(f_path)
            sha_file = td_path / "test.sha256"
            sha_file.write_text(f"{digest}  {f_path.name}\n", encoding="utf-8")
            ver = verify_sha256_files([f_path], sha_file)
            assert ver[f_path.name] == digest

            sha_bad = td_path / "bad.sha256"
            sha_bad.write_text(f"{'0'*64}  {f_path.name}\n", encoding="utf-8")
            try:
                verify_sha256_files([f_path], sha_bad)
                raise AssertionError("Expected SHA-256 mismatch to fail loudly")
            except RuntimeError:
                pass

            try:
                verify_sha256_files([td_path / "missing.flac"], sha_file)
                raise AssertionError("Expected missing file to fail loudly")
            except RuntimeError:
                pass
            print(f"  PASS (decoder={mode_cli}, max_abs_diff={max_diff:.1f}, SHA-256 tamper/missing failed loudly)")
    else:
        print("  SKIP flac-vs-soundfile parity (requires both flac CLI and soundfile)")

    print("[selftest] 2. Synthetic 4-ch TDOA, 6-DOF ellipsoid calibration, multipath & species filter ...")
    l_true = 0.495
    c_true = 1494.2
    pos = np.array([
        [0.0, 0.0, l_true],   # Ch1 (+Z)
        [l_true, 0.0, 0.0],   # Ch2 (+X)
        [0.0, 0.0, 0.0],      # Ch3 (corner)
        [0.0, l_true, 0.0],   # Ch4 (+Y)
    ], dtype=np.float64)

    dur_s = 36.0
    n_tot = int(dur_s * sr)
    audio = rng.normal(0.0, 0.008, size=(n_tot, 4)).astype(np.float64)
    sw_proto = _synth_sw_click(sr, f0_hz=2700.0)
    sw_proto2 = _synth_sw_click(sr, f0_hz=3000.0)
    minke_proto = _synth_minke_pulse(sr)
    delph_proto = _synth_delphinid_click(sr)

    def _inject(t_s: float, u_vec: np.ndarray, proto: np.ndarray, amp: float) -> None:
        center = int(round(t_s * sr))
        half = len(proto) // 2
        if center - half < 16 or center + half >= n_tot - 16:
            return
        # Arrival time offset relative to Ch3: t_k = - (p_k . u) / c
        # Delay relative to Ch1: dt_k = t_k - t_0 = (p_0 - p_k) . u / c
        for ch in range(4):
            dt_s = float(np.dot(pos[0] - pos[ch], u_vec)) / c_true
            delayed = _fractional_delay(proto, dt_s * sr)
            audio[center - half : center - half + len(proto), ch] += amp * delayed

    def _u_from_az_el(az_deg: float, el_deg: float) -> np.ndarray:
        az, el = math.radians(az_deg), math.radians(el_deg)
        return np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)])

    # Inject:
    # - 18 calibration bearings spanning azimuths & elevations (-5 to +65 deg)
    # - Track SW_A (30 clicks, az=25, el=15) + multipath echo SW_A_echo (30 clicks, az=38 (+13 deg!), el=40, lag=220 ms)
    # - Track SW_B (30 clicks, az=110, el=22)
    # - Track Minke (25 clicks, az=-130, el=12)
    # - Track Delphinid (25 clicks, az=-40, el=30)
    cal_bearings = [
        (az, el)
        for az in (-150, -90, -30, 30, 90, 150)
        for el in (-5, 18, 52)
    ]
    t_cur = 1.0
    for az, el in cal_bearings:
        _inject(t_cur, _u_from_az_el(az, el), sw_proto, 0.35)
        t_cur += 0.14

    u_a = _u_from_az_el(25.0, 15.0)
    u_a_echo = _u_from_az_el(38.0, 40.0)
    u_b = _u_from_az_el(110.0, 22.0)
    u_minke = _u_from_az_el(-130.0, 12.0)
    u_delph = _u_from_az_el(-40.0, 30.0)

    for i in range(30):
        t_a = 4.5 + i * 0.95
        _inject(t_a, u_a, sw_proto, 0.32)
        _inject(t_a + 0.220, u_a_echo, sw_proto, 0.22)
        _inject(4.9 + i * 0.95, u_b, sw_proto2, 0.30)
    for i in range(25):
        _inject(5.1 + i * 1.10, u_minke, minke_proto, 0.50)
        _inject(5.3 + i * 1.10, u_delph, delph_proto, 0.35)

    audio32 = audio.astype(np.float32)
    st1 = process_audio_stage1(audio32, sr)
    cal = calibrate_deployment("amar384", c_true, st1["clicks"])
    assert cal["best_corner"] == "Ch3", f"Wrong corner: {cal}"
    assert abs(cal["L_eff_m"] - l_true) < 0.008, f"L_eff error too large: {cal['L_eff_m']} vs {l_true}"
    assert cal["cv_pct"] < 2.0, f"CV too high: {cal['cv_pct']}"
    assert all(87.0 <= a <= 93.0 for a in cal["angles_deg"]), f"Bad angles: {cal['angles_deg']}"

    meta_syn = FileMeta(Path("AMAR384.20200101T000000Z.flac"), "AMAR384.20200101T000000Z.flac", "amar384", "ADEON3", "BLE", 868.0, c_true, "2020-01-01")
    st2 = process_audio_stage2(meta_syn, audio32, sr, st1, cal["L_eff_m"])
    assert st2["n_sw_tracks"] == 2, f"Expected 2 confirmed SW tracks, got {st2['n_sw_tracks']} ({st2['species_counts']})"
    assert st2["species_counts"].get("veto_minke", 0) == 1, f"Expected 1 minke veto: {st2['species_counts']}"
    assert st2["species_counts"].get("veto_hf_delphinid", 0) == 1, f"Expected 1 delphinid veto: {st2['species_counts']}"

    # Check that SW_A_echo (az=38, 13 deg from SW_A) merged with SW_A and SW_A (el=15) beat SW_A_echo (el=40)
    sw_clusters = [c for c in st2["clusters"] if c.species == "SW"]
    a_cluster = min(sw_clusters, key=lambda c: _az_diff_deg(c.direct.az_deg, 25.0))
    assert len(a_cluster.members) == 2, f"Expected echo merged into SW_A cluster, got {len(a_cluster.members)}"
    assert abs(a_cluster.direct.el_deg - 15.0) < 1.5, f"Direct track elevation wrong: {a_cluster.direct.el_deg}"

    # Check dual shift placebos collapse >= 99% of 3D clicks & 0 SW tracks
    for pmode in ("single_ch4", "multi_stagger"):
        p_audio = apply_shift_placebo(audio32, sr, pmode)
        p_st1 = process_audio_stage1(p_audio, sr)
        p_st2 = process_audio_stage2(meta_syn, p_audio, sr, p_st1, cal["L_eff_m"])
        collapse = 1.0 - p_st2["n_3d_clicks"] / float(st2["n_3d_clicks"])
        assert collapse >= 0.99, f"Placebo {pmode} collapse only {collapse:.4f}"
        assert p_st2["n_sw_tracks"] == 0, f"Placebo {pmode} left {p_st2['n_sw_tracks']} SW tracks"
    print(f"  PASS (L_eff={cal['L_eff_m']:.4f} m, CV={cal['cv_pct']:.2f}%, angles={[round(a,1) for a in cal['angles_deg']]}, SW=2, vetoes=minke+delph, echo merged, placebos >=99% collapse)")

    print("[selftest] 3. Lloyd's mirror 3D inversion exactness ...")
    sol = lloyds_mirror_solve(el_d_deg=math.degrees(math.atan2(400.0, 1000.0)), dt_s=485.017 / 1490.0, depth_m=800.0, c_mps=1490.0)
    assert sol is not None
    assert abs(sol[0] - 1077.033) < 0.01 and abs(sol[1] - 400.0) < 0.01 and abs(sol[2] - 1000.0) < 0.01
    print(f"  PASS (R_d={sol[0]:.3f} m, z_w={sol[1]:.3f} m, r_h={sol[2]:.3f} m, el_s={sol[3]:.3f} deg)")

    print("[selftest] 4. Stage 4 scorer: NULL vs SIGNAL vs PRE-EXISTING-TREND ...")

    def _make_synthetic_cohort(mode: str) -> list[dict[str, Any]]:
        srng = np.random.default_rng(777)
        bundles_syn: list[dict[str, Any]] = []
        dur = 540.0
        for di in range(14):
            site = "BLE" if di < 7 else "SAV"
            amar = "amar384" if di < 7 else "amar509"
            dep = "ADEON3"
            date_s = f"2020-01-{di + 1:02d}"
            fn = f"{amar.upper()}.202001{di + 1:02d}T000000Z.flac"
            meta = FileMeta(Path(fn), fn, amar, dep, site, 868.0, 1494.2, date_s)

            # Build caller A times with 4 A_ACCEL and 4 A_PAUSE cues spaced cleanly
            t_a_list: list[float] = []
            t = 10.0
            cue_targets = [90.0, 175.0, 260.0, 345.0, 430.0]
            cue_idx = 0
            while t < dur - 10.0:
                if cue_idx < len(cue_targets) and t >= cue_targets[cue_idx]:
                    if cue_idx % 2 == 0:
                        # A_ACCEL: 6 steady 1.0s ICIs then 3 fast 0.55s ICIs
                        for _ in range(6):
                            t_a_list.append(t)
                            t += 1.0
                        for _ in range(3):
                            t_a_list.append(t)
                            t += 0.55
                        t_a_list.append(t)
                        t += 1.0
                    else:
                        # A_PAUSE: 7 clicks in 7s then 11s silence
                        for _ in range(7):
                            t_a_list.append(t)
                            t += 1.0
                        t += 11.0
                    cue_idx += 1
                else:
                    t_a_list.append(t)
                    t += 1.0
            t_a = np.array(t_a_list, dtype=np.float64)
            u_a = np.tile(_u_from_az_el(0.0, 20.0), (len(t_a), 1))
            cues_a = detect_cues(0, t_a, dur)

            # Build listener B at az=50, el=20 (sep ~47 deg). Moving toward A means az decreasing!
            t_b = np.arange(5.0, dur - 5.0, 1.0, dtype=np.float64)
            az_b = np.full(len(t_b), 50.0, dtype=np.float64)
            el_b = np.full(len(t_b), 20.0, dtype=np.float64)
            # Add zero-mean background jitter + gentle drift
            az_b += srng.normal(0.0, 0.08, size=len(t_b))
            el_b += srng.normal(0.0, 0.08, size=len(t_b))

            for cue in cues_a:
                if mode == "signal":
                    # Bend toward A (-az direction) strictly AFTER t0 at 1.6 deg/min
                    m_post = (t_b > cue.t0) & (t_b <= cue.t0 + 35.0)
                    az_b[m_post] -= (1.6 / 60.0) * (t_b[m_post] - cue.t0)
                    az_b[t_b > cue.t0 + 35.0] -= (1.6 / 60.0) * 35.0
                elif mode == "pretrend":
                    # Already bending toward A starting 40 s BEFORE t0 and continuing through +30 s
                    m_win = (t_b > cue.t0 - 40.0) & (t_b <= cue.t0 + 35.0)
                    az_b[m_win] -= (1.6 / 60.0) * (t_b[m_win] - (cue.t0 - 40.0))
                    az_b[t_b > cue.t0 + 35.0] -= (1.6 / 60.0) * 75.0

            u_b = np.array([_u_from_az_el(a, e) for a, e in zip(az_b, el_b)], dtype=np.float64)
            sw_tracks = {
                0: (t_a, u_a, _u_from_az_el(0.0, 20.0)),
                1: (t_b, u_b, _u_from_az_el(50.0, 20.0)),
            }
            bundles_syn.append({
                "meta": meta,
                "dur_s": dur,
                "sw_tracks": sw_tracks,
                "cues": cues_a,
            })
        return bundles_syn

    cal_mock = {
        "amar384": {"deployment_key": "amar384", "passed": True},
        "amar509": {"deployment_key": "amar509", "passed": True},
    }
    placebo_mock = {
        "single_ch4": {"click_collapse_frac": 0.999, "surviving_sw_tracks": 0, "surviving_events": 0},
        "multi_stagger": {"click_collapse_frac": 1.0, "surviving_sw_tracks": 0, "surviving_events": 0},
    }

    # Note: 14 dates * 5 cues = 70 events (<100), so let's duplicate to 2 listeners or 22 dates?
    # Better: check with 20 dates? Wait: 14 dates with 8 cues -> 112 events! Let's check exact counts:
    # Let's add a second listener C at az=-50 deg so 14 dates * 5 cues * 2 listeners = 140 events!
    def _add_second_listener(bundles_in: list[dict[str, Any]], mode: str) -> list[dict[str, Any]]:
        srng = np.random.default_rng(888)
        for b in bundles_in:
            dur = b["dur_s"]
            t_c = np.arange(5.5, dur - 5.0, 1.0, dtype=np.float64)
            az_c = np.full(len(t_c), -50.0, dtype=np.float64) + srng.normal(0.0, 0.08, size=len(t_c))
            el_c = np.full(len(t_c), 20.0, dtype=np.float64) + srng.normal(0.0, 0.08, size=len(t_c))
            for cue in b["cues"]:
                if mode == "signal":
                    # Moving toward A (az=0) from az=-50 means +az direction!
                    m_post = (t_c > cue.t0) & (t_c <= cue.t0 + 35.0)
                    az_c[m_post] += (1.6 / 60.0) * (t_c[m_post] - cue.t0)
                    az_c[t_c > cue.t0 + 35.0] += (1.6 / 60.0) * 35.0
                elif mode == "pretrend":
                    m_win = (t_c > cue.t0 - 40.0) & (t_c <= cue.t0 + 35.0)
                    az_c[m_win] += (1.6 / 60.0) * (t_c[m_win] - (cue.t0 - 40.0))
                    az_c[t_c > cue.t0 + 35.0] += (1.6 / 60.0) * 75.0
            u_c = np.array([_u_from_az_el(a, e) for a, e in zip(az_c, el_c)], dtype=np.float64)
            b["sw_tracks"][2] = (t_c, u_c, _u_from_az_el(-50.0, 20.0))
        return bundles_in

    for mode, expected_verdict in (("null", "FAIL"), ("signal", "PASS"), ("pretrend", "FAIL")):
        bs = _add_second_listener(_make_synthetic_cohort(mode), mode)
        prim = run_cohort_inference(bs, k_shifts=199)
        acc = run_cohort_inference(bs, subtype_filter="A_ACCEL", k_shifts=199)
        verd = decide_verdict(prim, acc, cal_mock, placebo_mock)
        assert verd["verdict"] == expected_verdict, (
            f"Mode {mode}: expected {expected_verdict}, got {verd['verdict']} "
            f"(Delta={prim['Delta_hat']}, p_shift={prim['p_shift']}, p_date={prim['p_date']}, "
            f"pre={prim['pre_cue_symmetry']}, gates={verd['gates']})"
        )
        print(
            f"  PASS mode={mode:8s}: n_ev={prim['n_events']}, Delta={prim['Delta_hat']:+.3f} deg/min, "
            f"Delta_pre={prim['pre_cue_symmetry']['Delta_pre']:+.3f}, "
            f"p_shift={prim['p_shift']:.4f}, p_date={prim['p_date']:.4f}, verdict={verd['verdict']}"
        )

    print("[selftest] 5. Post-review guards: u_unit RMS, post-cluster echo, placebo-required, single-date print ...")
    # 5a) Normalized u_unit fit_rms rejects distorted ||u_raw|| = 1.11 even with zero cyclic closure
    pos_t = np.array([
        [0.0, 0.0, l_true],
        [l_true, 0.0, 0.0],
        [0.0, 0.0, 0.0],
        [0.0, l_true, 0.0],
    ], dtype=np.float64)
    D_t = np.array([(pos_t[i] - pos_t[j]) / c_true for i, j in PAIRS], dtype=np.float64)
    u_dir = _u_from_az_el(-45.0, 0.0)
    tau_good = D_t @ u_dir
    tau_distorted = D_t @ (1.11 * u_dir)  # zero closure, ||u_raw||=1.11 in [0.88,1.12], u_unit RMS ~29.7 us > 25 us
    ck_good = CoherentClick(100, 1.0, 20.0, 0.95, 0.95, 0.0, tau_good, tau_good)
    ck_bad = CoherentClick(200, 2.0, 20.0, 0.95, 0.95, 0.0, tau_distorted, tau_distorted)
    inv_res = invert_bearings_6pair([ck_good, ck_bad], l_true, c_true)
    assert len(inv_res) == 1 and inv_res[0].sample_idx == 100, (
        f"Expected distorted ||u_raw||=1.11 click rejected by u_unit RMS, got {len(inv_res)} kept"
    )

    # 5b) Post-clustering multipath guard collapses final direct-path echo missed by anchor-only clustering
    def _mk_track(tid: int, times_arr: np.ndarray, az_deg: float, el_deg: float) -> Track:
        uv = _u_from_az_el(az_deg, el_deg)
        cks = [BearingClick(int(t * sr), float(t), uv.copy(), az_deg, el_deg, 1.0, 0.0, 20.0) for t in times_arr]
        return Track(track_id=tid, clicks=cks, az_deg=az_deg, el_deg=el_deg, u_med=uv)

    t_decoy = np.arange(10.0, 210.0, 1.0)    # 200 clicks at az=10, el=18 (becomes cluster 0 anchor)
    t_direct = np.arange(10.2, 110.2, 1.0)   # 100 clicks at az=19 (+9 deg <=10 -> joins cluster 0, wins lowest el=4)
    t_echo = t_direct + 0.230                # 100 clicks at az=24 (+14 deg from decoy & NOT echo of decoy -> cluster 1; +5 deg from direct & time-locked!)
    cl_post = collapse_multipath([
        _mk_track(0, t_decoy, 10.0, 18.0),
        _mk_track(1, t_direct, 19.0, 4.0),
        _mk_track(2, t_echo, 24.0, 28.0),
    ])
    assert len(cl_post) == 1 and abs(cl_post[0][2].el_deg - 4.0) < 1e-6, (
        f"Expected post-clustering multipath guard to collapse decoy+direct+echo into 1 cluster (el=4.0), got {len(cl_post)}"
    )

    # 5c) Formal verdict requires --placebo (placebo_summary=None -> INCONCLUSIVE (placebo not run))
    bs_sig = _add_second_listener(_make_synthetic_cohort("signal"), "signal")
    prim_sig = run_cohort_inference(bs_sig, k_shifts=19)
    acc_sig = run_cohort_inference(bs_sig, subtype_filter="A_ACCEL", k_shifts=19)
    verd_no_plac = decide_verdict(prim_sig, acc_sig, cal_mock, None)
    assert verd_no_plac["verdict"] == "INCONCLUSIVE (placebo not run)" and not verd_no_plac["coverage_checks"]["placebo_ok"], (
        f"Expected INCONCLUSIVE (placebo not run), got {verd_no_plac}"
    )

    # 5d) --dev with missing dev files fails loudly (never fallback-globs holdout FLACs)
    with tempfile.TemporaryDirectory() as td_dev:
        (Path(td_dev) / HOLDOUT_FILES[0]).write_bytes(b"dummy")
        try:
            run_dataset(Path(td_dev), cohort="dev", sha256_path=None, run_placebo=False)
            raise AssertionError("Expected --dev to fail loudly instead of globbing holdout FLAC")
        except FileNotFoundError:
            pass

    # 5e) Single-scored-date inference + _print_human_summary + strict JSON (allow_nan=False) never crashes
    prim_one = run_cohort_inference(bs_sig[:1], k_shifts=19)
    acc_one = run_cohort_inference(bs_sig[:1], subtype_filter="A_ACCEL", k_shifts=19)
    pau_one = run_cohort_inference(bs_sig[:1], subtype_filter="A_PAUSE", k_shifts=19)
    grd_one = run_cohort_inference(bs_sig[:1], post_offset_s=GUARD_SHIFT_S, k_shifts=19)
    verd_one = decide_verdict(prim_one, acc_one, cal_mock, placebo_mock)
    mock_res_one = {
        "cohort": "selftest-1date",
        "decoders_used": ["synthetic"],
        "n_files": 1,
        "sha256_verified_count": 0,
        "totals": {
            "n_ch1_peaks": 0, "n_coherent_clicks": 0, "n_3d_clicks": 0,
            "n_raw_tracks": 0, "n_clusters": 0, "n_sw_tracks": 3, "species_counts": {"SW": 3},
        },
        "calibrations": {},
        "placebos": None,
        "primary": {k: v for k, v in prim_one.items() if k != "events"},
        "controls": {
            "A_ACCEL_separate_refractory": {k: v for k, v in acc_one.items() if k != "events"},
            "A_PAUSE_separate_refractory": {k: v for k, v in pau_one.items() if k != "events"},
            "guard_band_plus_3s": {k: v for k, v in grd_one.items() if k != "events"},
        },
        "lloyds_mirror": {},
        "verdict": verd_one,
    }
    json.dumps(mock_res_one, allow_nan=False)
    import io
    from contextlib import redirect_stdout
    buf = io.StringIO()
    with redirect_stdout(buf):
        _print_human_summary(mock_res_one)
    assert "MSE_saving = N/A" in buf.getvalue()
    print("  PASS (u_unit RMS rejected 1.11*u, post-cluster echo 3->1, placebo_ok=False, --dev strict, 1-date print/JSON safe)")

    print("[selftest] ALL CHECKS PASSED.")


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------


def _fmt_opt(val: Any, spec: str = "+.4f", scale: float = 1.0, suffix: str = "") -> str:
    if val is None or (isinstance(val, float) and not math.isfinite(val)):
        return "N/A"
    return f"{float(val) * scale:{spec}}{suffix}"


def _print_human_summary(res: dict[str, Any]) -> None:
    prim = res["primary"]
    verd = res["verdict"]
    print(f"=== ADEON Stage 4 Blind Independent Checker ({res['cohort']}) ===")
    print(f"Files: {res['n_files']} | Decoders: {', '.join(res['decoders_used'])} | SHA-256 verified: {res['sha256_verified_count']}")
    tot = res["totals"]
    print(
        f"Clicks: Ch1={tot['n_ch1_peaks']} -> 4ch={tot['n_coherent_clicks']} -> 3D={tot['n_3d_clicks']} | "
        f"Tracks: raw={tot['n_raw_tracks']} -> clusters={tot['n_clusters']} -> SW={tot['n_sw_tracks']} | "
        f"Species: {tot['species_counts']}"
    )
    print("Calibrations:")
    for amar, cal in res["calibrations"].items():
        print(
            f"  {amar} ({DEPLOYMENTS[amar]['deployment']} {DEPLOYMENTS[amar]['site']}): "
            f"pool={cal['n_pool_clicks']}, corner={cal['best_corner']}, "
            f"L_eff={cal['L_eff_m']:.4f} m, CV={cal['cv_pct']:.2f}%, "
            f"angles={[round(a, 1) for a in cal['angles_deg']]}, "
            f"tau13 p95={cal['p95_tau13_ms']:+.3f} ms, asym={cal['asym_tau13_ms']:+.3f} ms -> PASS"
        )
    if res["placebos"]:
        print("Placebos:")
        for mode, pm in res["placebos"].items():
            print(
                f"  {mode:13s}: 3D={pm['placebo_3d_clicks']}/{pm['real_3d_clicks']} "
                f"(collapse={pm['click_collapse_frac']*100:.3f}%), SW={pm['surviving_sw_tracks']}, ev={pm['surviving_events']}"
            )
    if prim["n_dates"] > 0:
        pre = prim["pre_cue_symmetry"]
        zs = prim["zero_shrinkage"]
        lodo = prim["lodo"]
        stab = prim["stability"]
        print(
            f"Primary: dates={prim['n_dates']} (BLE={prim['n_dates_BLE']}, SAV={prim['n_dates_SAV']}), "
            f"events={prim['n_events']}, abstentions={prim['abstentions']}"
        )
        print(
            f"  Delta_hat = {_fmt_opt(prim['Delta_hat'])} deg/min "
            f"(obs {_fmt_opt(prim['T_obs'])}, shift_eq {_fmt_opt(prim['T_shift_mean_eq_dates'])}, "
            f"shift_perm {_fmt_opt(prim['T_shift_mean_perm'])}, min_sh={prim['min_valid_shifts_per_date']}) | "
            f"p_shift = {prim['p_shift']:.4f} | p_date = {prim['p_date']:.4f}"
        )
        print(
            f"  Pre-cue   = {_fmt_opt(pre['Delta_pre'])} deg/min (paired {pre['n_dates_paired']} d; "
            f"all {pre['n_dates_pre']} d: {_fmt_opt(pre['Delta_pre_all_dates'])}) | "
            f"Delta_diff = {_fmt_opt(pre['Delta_diff'])} | p_pre_diff = {pre['p_pre_diff']:.4f}"
        )
        print(
            f"  Zero-shr  = {_fmt_opt(zs['Delta_acc'])} deg/min | p_shift_acc = {zs['p_shift_acc']:.4f}"
        )
        print(
            f"  LODO      = [{_fmt_opt(lodo['range'][0])}, {_fmt_opt(lodo['range'][1])}] | "
            f"MSE_saving = {_fmt_opt(lodo['MSE_saving'])} | MAE_saving = {_fmt_opt(lodo['MAE_saving'])} | "
            f"max_lev = {_fmt_opt(stab['max_single_date_leverage'], '.1f', 100.0, '%')} ({stab['max_leverage_date']})"
        )
        sub = prim["subgroups"]
        acc_p = sub["A_ACCEL_primary_partition"]
        pau_p = sub["A_PAUSE_primary_partition"]
        acc_c = res["controls"]["A_ACCEL_separate_refractory"]
        pau_c = res["controls"]["A_PAUSE_separate_refractory"]
        grd_c = res["controls"]["guard_band_plus_3s"]
        print(
            f"  Subgroups : BLE={_fmt_opt(sub['BLE']['Delta_hat'])} (n={sub['BLE']['n_dates']}d/{sub['BLE']['n_events']}ev), "
            f"SAV={_fmt_opt(sub['SAV']['Delta_hat'])} (n={sub['SAV']['n_dates']}d/{sub['SAV']['n_events']}ev), "
            f"guard+3s={_fmt_opt(grd_c['Delta_hat'])}"
        )
        print(
            f"  Subtypes  : primary partition A_ACCEL={_fmt_opt(acc_p['Delta_hat'])} ({acc_p['n_events']}ev) / "
            f"A_PAUSE={_fmt_opt(pau_p['Delta_hat'])} ({pau_p['n_events']}ev) | "
            f"sep-refr A_ACCEL={_fmt_opt(acc_c['Delta_hat'])} ({acc_c['n_events']}ev) / "
            f"A_PAUSE={_fmt_opt(pau_c['Delta_hat'])} ({pau_c['n_events']}ev)"
        )
    lm = res.get("lloyds_mirror", {})
    if lm.get("n_depth_events"):
        print(
            f"  Lloyd LM  : depth_ev={lm['n_depth_events']} ({lm['n_dates']}d, mean_dz={_fmt_opt(lm['mean_delta_dz_m_per_min'], '+.2f')} m/min) | "
            f"t_emit_solved={lm['n_t_emit_solved']}, neg={lm['n_t_emit_negative']}, "
            f"min_diff={_fmt_opt(lm['min_t_emit_diff_s'], '+.3f')}s, med_diff={_fmt_opt(lm['med_t_emit_diff_s'], '+.3f')}s, "
            f"post>=t_prop={lm['n_first_post_after_tprop']}/{lm['n_t_emit_solved']} "
            f"(med_t_prop={_fmt_opt(lm['med_t_prop_s'], '+.3f')}s, >3s={lm['n_t_prop_gt_3s']})"
        )
    print(f"VERDICT: {verd['verdict']}")
    if verd["gates"]:
        for gk, gv in verd["gates"].items():
            print(f"  {gk}: {'PASS' if gv else 'FAIL'}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Blind independent verification scorer for ADEON Stage 4 3D LISTENER study."
    )
    parser.add_argument("--selftest", action="store_true", help="Run synthetic unit & end-to-end verification tests.")
    parser.add_argument("--dev", type=Path, help="Directory containing deep-site spent dev FLACs.")
    parser.add_argument("--holdout", type=Path, help="Directory containing the 26 pre-registered holdout FLACs.")
    parser.add_argument("--sha256", type=Path, help="Path to pinned SHA-256 manifest.")
    parser.add_argument("--placebo", action="store_true", help="Run both dual shift audio placebos.")
    parser.add_argument("--json-out", type=Path, help="Write full JSON output to this path.")
    args = parser.parse_args(argv)

    if args.selftest:
        run_selftest()
        if not args.dev and not args.holdout:
            return 0

    if args.dev and args.holdout:
        parser.error("Specify only one of --dev or --holdout per invocation")
    if not args.dev and not args.holdout:
        parser.error("Specify --selftest, --dev <dir>, or --holdout <dir>")

    cohort = "holdout" if args.holdout else "dev"
    target_dir = args.holdout if args.holdout else args.dev
    res = run_dataset(target_dir, cohort=cohort, sha256_path=args.sha256, run_placebo=args.placebo)
    _print_human_summary(res)

    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(res, indent=2, sort_keys=False, allow_nan=False) + "\n", encoding="utf-8")
        print(f"Wrote JSON results to {args.json_out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
