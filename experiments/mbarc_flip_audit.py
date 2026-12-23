#!/usr/bin/env python3
"""Reproducible exploratory feasibility audit of MBARC_FLIP (doi:10.25921/sgng-j363).

Verifies pinned SHA-256 checksums on raw NOAA/NCEI GCS inputs stored outside git,
then recomputes:
  1. WGS84 3D baselines (plus Wiggins et al. 2013 Table I coordinate sensitivity),
     metadata audit, and planar 4-HARP local linearized Jacobian conditioning.
  2. HARP amplitude transfer function (.tf) high-frequency pre-whitening slopes.
  3. Embedded XWAV `harp` raw-file headers, internal slice continuity checks, and
     flip07-4w backward timestamp discontinuities.
  4. Simultaneous multi-HARP speed-of-sound TDOA checks, all four cyclic closures
     (which verify consistent peak matching only, since constant per-receiver delays
     cancel identically), FLIP08 Nov 13 [0, 10 s] vs [10 s, end] regime split, FLIP07
     Nov 22 cross-band checks (14-30 kHz vs 100-800 Hz), non-closing correlation
     diagnostics, ship PSD/DEMON forensics, and per-station vs single-plane bounce
     self-calibration cross-validation (6- and 7-ping).
  5. 25-60 kHz cross-correlation across 1.4-2.0 km spacing with a 60-shift null.
  6. HARP 75.0 s raw-file-phase recorder bursts on both FLIP07 (1.17B) and FLIP08
     (V2.00Q, including the Nov 24 3s 1.000 s offset mechanism), synthetic
     equalization-pipeline check (3.2/4.0/8.0 kHz), and .tf-calibrated audit of all
     pinned 1n windows.
  7. Optional 7-disk FLIP07-1N LTSA scan (--ltsa-sha256), reporting exact valid
     minutes/hours, skipped truncated directory records, and spectral candidates.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import math
import shutil
import struct
import subprocess
import tempfile
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

import numpy as np
from scipy.ndimage import median_filter, uniform_filter1d
from scipy.optimize import least_squares
from scipy.signal import butter, find_peaks, hilbert, sosfiltfilt, welch

try:
    import soundfile as sf
except ImportError:  # pragma: no cover
    sf = None


NODES = ("1n", "2e", "3s", "4w")
PAIRS = (("1n", "2e"), ("1n", "3s"), ("1n", "4w"), ("2e", "3s"), ("2e", "4w"), ("3s", "4w"))
PAIRS_3 = (("1n", "2e"), ("1n", "3s"), ("2e", "3s"))
SOUND_SPEEDS = (1450.0, 1475.0, 1480.0, 1485.0, 1500.0)
NOMINAL_C = 1485.0

# Published acoustically surveyed FLIP07 HARP positions from Wiggins et al.,
# J. Acoust. Soc. Am. 133(6):3813-3818 (2013), Table I (+/- 5 m RMS).
WIGGINS_2013_TABLE1_FLIP07 = {
    "1n": {"lat": 33.0 + 12.182 / 60.0, "lon": -(118.0 + 47.351 / 60.0), "z_m": -853.0},
    "2e": {"lat": 33.0 + 11.649 / 60.0, "lon": -(118.0 + 46.688 / 60.0), "z_m": -837.0},
    "3s": {"lat": 33.0 + 11.102 / 60.0, "lon": -(118.0 + 47.308 / 60.0), "z_m": -788.0},
    "4w": {"lat": 33.0 + 11.627 / 60.0, "lon": -(118.0 + 47.961 / 60.0), "z_m": -846.0},
}

METADATA_FILES = {
    "flip07": {
        "1n": "metadata/MBARC_LMR_Flip07-1N.json",
        "2e": "metadata/MBARC_LMR_Flip07-2E.json",
        "3s": "metadata/MBARC_LMR_Flip07-3S.json",
        "4w": "metadata/MBARC_LMR_Flip07-4W.json",
    },
    "flip08": {
        "1n": "metadata/MBARC_LMR_Flip08-1N.json",
        "2e": "metadata/MBARC_LMR_Flip08-2E.json",
        "3s": "metadata/MBARC_LMR_Flip08-3S.json",
        "4w": "metadata/MBARC_LMR_Flip08-4W.json",
    },
}

TF_FILES = {
    "flip07": {
        "1n": "calibration/427_080729_B_HARP.tf",
        "2e": "calibration/429_080423_A_HARP.tf",
        "3s": "calibration/426_071008_A_HARP.tf",
        "4w": "calibration/429_080423_A_HARP.tf",
    },
    "flip08": {
        "1n": "calibration/478_081001_B_HARP.tf",
        "2e": "calibration/477_081001_B_HARP.tf",
        "3s": "calibration/480_081002_A_HARP.tf",
        "4w": "calibration/478_081001_B_HARP.tf",
    },
}

# Exact pinned raw GCS slice specs (relative paths under --audit directory).
# Either `prefix` (single bytes=0-END download) or (`hdr`, `frames`, `frames_start`).
AUDIO_SLICES: dict[str, dict[str, Any]] = {
    "f07_quiet_1123_1602_1n": {"prefix": "audio/f07_quiet_1123_1602_1n.part.flac"},
    "f07_diskw_1125_0404_1n": {
        "hdr": "audio/f07_diskw_1125_0404_1n.hdr.bin",
        "frames": "audio/f07_diskw_1125_0404_1n.frames.bin",
        "frames_start": 223758041,
    },
    "f08_ship_1113_1537_1n": {"prefix": "audio/f08_ship_1113_1537_1n.part.flac"},
    "f08_ship_1113_1537_2e": {"prefix": "audio/f08_ship_1113_1537_2e.part.flac"},
    "f08_ship_1113_1537_3s": {
        "hdr": "audio/f08_ship_1113_1537_3s.hdr.bin",
        "frames": "audio/f08_ship_1113_1537_3s.frames.bin",
        "frames_start": 289554603,
    },
    "f08_ship_1113_1537_4w": {"prefix": "audio/f08_ship_1113_1537_4w.part.flac"},
    "f08_bio_1124_1318_1n": {"prefix": "audio/f08_bio_1124_1318_1n.part.flac"},
    "f08_bio_1124_1318_2e": {"prefix": "audio/f08_bio_1124_1318_2e.part.flac"},
    "f08_bio_1124_1318_3s": {
        "hdr": "audio/f08_bio_1124_1318_3s.hdr.bin",
        "frames": "audio/f08_bio_1124_1318_3s.frames.bin",
        "frames_start": 313866825,
    },
    "f08_bio_1124_1318_4w": {"prefix": "audio/f08_bio_1124_1318_4w.part.flac"},
    "f07_ship_1122_1849_1n": {
        "hdr": "audio/f07_ship_1122_1849_1n.hdr.bin",
        "frames": "audio/f07_ship_1122_1849_1n.frames.bin",
        "frames_start": 20804251,
    },
    "f07_ship_1122_1849_2e": {
        "hdr": "audio/f07_ship_1122_1849_2e.hdr.bin",
        "frames": "audio/f07_ship_1122_1849_2e.frames.bin",
        "frames_start": 20755661,
    },
    "f07_ship_1122_1849_3s": {
        "hdr": "audio/f07_ship_1122_1849_3s.hdr.bin",
        "frames": "audio/f07_ship_1122_1849_3s.frames.bin",
        "frames_start": 20569822,
    },
    "f07_ship_1122_1849_4w": {
        "hdr": "audio/f07_ship_1122_1849_4w.hdr.bin",
        "frames": "audio/f07_ship_1122_1849_4w.frames.bin",
        "frames_start": 188006609,
    },
    "f07_echo_1121_2149_1n": {
        "hdr": "audio/f07_echo_1121_2149_1n.hdr.bin",
        "frames": "audio/f07_echo_1121_2149_1n.frames.bin",
        "frames_start": 227221182,
    },
    "f07_echo_1121_2149_2e": {
        "hdr": "audio/f07_echo_1121_2149_2e.hdr.bin",
        "frames": "audio/f07_echo_1121_2149_2e.frames.bin",
        "frames_start": 223571640,
    },
    "f07_echo_1121_2149_3s": {
        "hdr": "audio/f07_echo_1121_2149_3s.hdr.bin",
        "frames": "audio/f07_echo_1121_2149_3s.frames.bin",
        "frames_start": 222729123,
    },
    "f07_echo_1121_2149_4w": {
        "hdr": "audio/f07_echo_1121_2149_4w.hdr.bin",
        "frames": "audio/f07_echo_1121_2149_4w.frames.bin",
        "frames_start": 333209090,
    },
    "f07_bio_1121_1136_1n": {
        "hdr": "audio/f07_bio_1121_1136_1n.hdr.bin",
        "frames": "audio/f07_bio_1121_1136_1n.frames.bin",
        "frames_start": 53121761,
    },
    "f07_bio_1121_1136_2e": {
        "hdr": "audio/f07_bio_1121_1136_2e.hdr.bin",
        "frames": "audio/f07_bio_1121_1136_2e.frames.bin",
        "frames_start": 53080570,
    },
    "f07_bio_1121_1136_3s": {
        "hdr": "audio/f07_bio_1121_1136_3s.hdr.bin",
        "frames": "audio/f07_bio_1121_1136_3s.frames.bin",
        "frames_start": 48221756,
    },
    "f07_bio_1121_1136_4w": {
        "hdr": "audio/f07_bio_1121_1136_4w.hdr.bin",
        "frames": "audio/f07_bio_1121_1136_4w.frames.bin",
        "frames_start": 407890053,
    },
}

EXTRA_HEADERS = (
    ("flip07_4w_first_gcs_file", "headers/FLIP074W_sit4_071116_185129.hdr.bin"),
    ("flip07_4w_dec_clean_file", "headers/FLIP07S4_sit4_071207_014345.hdr.bin"),
)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_sha256_manifest(data_dir: Path, sha256_path: Path) -> dict[str, str]:
    """Verify every file listed in a shasum -a 256 manifest before any file is parsed."""
    if not sha256_path.is_file():
        raise FileNotFoundError(f"SHA-256 manifest not found: {sha256_path}")
    root = data_dir.resolve()
    verified: dict[str, str] = {}
    for lineno, raw in enumerate(sha256_path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split("  ", 1)
        if len(parts) != 2 or len(parts[0]) != 64:
            raise ValueError(f"Malformed manifest line {lineno}: {raw!r}")
        expected, rel = parts[0].lower(), parts[1]
        if rel in verified:
            raise ValueError(f"Duplicate manifest entry: {rel}")
        rel_path = Path(rel)
        if rel_path.is_absolute() or ".." in rel_path.parts:
            raise ValueError(f"Unsafe relative path in manifest: {rel}")
        target = (root / rel_path).resolve()
        if not target.is_relative_to(root):
            raise ValueError(f"Path escapes data directory: {rel}")
        if not target.is_file():
            raise FileNotFoundError(f"Missing required input file: {rel}")
        actual = sha256_file(target)
        if actual != expected:
            raise ValueError(
                f"SHA-256 mismatch for {rel}: expected {expected}, got {actual}"
            )
        verified[rel] = actual
    if not verified:
        raise ValueError(f"Empty SHA-256 manifest: {sha256_path}")
    return verified


def require_verified(data_dir: Path, verified: dict[str, str], rel: str) -> Path:
    if rel not in verified:
        raise ValueError(f"Refusing to read unverified input path: {rel}")
    return data_dir / rel


def parse_flac_header(buf: bytes) -> dict[str, Any]:
    """Parse FLAC STREAMINFO, SEEKTABLE, and embedded XWAV `riff`/`harp` raw-file timestamps."""
    if len(buf) < 42 or buf[:4] != b"fLaC":
        raise ValueError("Invalid FLAC header magic")
    pos = 4
    sr = 0
    channels = 0
    bps = 0
    total_samples = 0
    seekpoints: list[tuple[int, int, int]] = []
    raw_files: list[dict[str, Any]] = []
    harp_meta: dict[str, Any] = {}
    found_last = False

    while pos + 4 <= len(buf):
        hdr = buf[pos]
        is_last = bool(hdr & 0x80)
        btype = hdr & 0x7F
        blen = int.from_bytes(buf[pos + 1 : pos + 4], "big")
        pos += 4
        if pos + blen > len(buf):
            raise ValueError(f"Truncated FLAC metadata block type={btype} len={blen}")
        payload = buf[pos : pos + blen]
        pos += blen

        if btype == 0:
            val = int.from_bytes(payload[10:18], "big")
            sr = (val >> 44) & 0xFFFFF
            channels = ((val >> 41) & 0x7) + 1
            bps = ((val >> 36) & 0x1F) + 1
            total_samples = val & 0xFFFFFFFFF
        elif btype == 3:
            for k in range(0, blen, 18):
                sn, soff, ns = struct.unpack(">QQH", payload[k : k + 18])
                if sn != 0xFFFFFFFFFFFFFFFF:
                    seekpoints.append((sn, soff, ns))
        elif btype == 2 and payload[:4] == b"riff" and payload[4:8] == b"harp":
            fw = payload[13:23].decode("ascii", errors="replace").strip("\x00 ")
            inst = payload[23:27].decode("ascii", errors="replace").strip("\x00 ")
            num_rf = struct.unpack("<H", payload[48:50])[0]
            harp_meta = {"firmware": fw, "instrument_id": inst, "num_raw_files": num_rf}
            rf_off = 68
            for i in range(num_rf):
                if rf_off + 32 > len(payload):
                    raise ValueError(f"Truncated XWAV harp raw-file table at index {i}")
                yr, mo, dy, hr, mn, sc = struct.unpack("<BBBBBB", payload[rf_off : rf_off + 6])
                ticks = struct.unpack("<H", payload[rf_off + 6 : rf_off + 8])[0]
                byte_loc, byte_len, _write_len, rf_sr = struct.unpack(
                    "<IIII", payload[rf_off + 8 : rf_off + 24]
                )
                t0 = datetime(2000 + yr, mo, dy, hr, mn, sc) + timedelta(milliseconds=ticks)
                raw_files.append(
                    {
                        "idx": i,
                        "t0": t0,
                        "byte_loc": byte_loc,
                        "byte_len": byte_len,
                        "sr": rf_sr,
                    }
                )
                rf_off += 32

        if is_last:
            found_last = True
            break

    if not found_last or sr <= 0:
        raise ValueError("Incomplete FLAC header metadata")
    return {
        "audio_start": pos,
        "sr": sr,
        "channels": channels,
        "bps": bps,
        "total_samples": total_samples,
        "seekpoints": seekpoints,
        "harp": harp_meta,
        "raw_files": raw_files,
    }


def summarize_raw_file_cadence(raw_files: list[dict[str, Any]]) -> dict[str, Any]:
    if not raw_files:
        raise ValueError("Missing XWAV raw_files table")
    dts = [
        round((raw_files[i]["t0"] - raw_files[i - 1]["t0"]).total_seconds(), 3)
        for i in range(1, len(raw_files))
    ]
    neg_jumps = [
        {"rf_idx": i, "dt_s": dt, "t0": raw_files[i]["t0"].isoformat()}
        for i, dt in enumerate(dts, 1)
        if dt < 0.0
    ]
    non75 = [
        {"rf_idx": i, "dt_s": dt}
        for i, dt in enumerate(dts, 1)
        if abs(dt - 75.0) > 0.005
    ]
    return {
        "num_raw_files": len(raw_files),
        "rf0_utc": raw_files[0]["t0"].isoformat(),
        "unique_byte_lens": sorted({rf["byte_len"] for rf in raw_files}),
        "min_dt_s": min(dts) if dts else 0.0,
        "max_dt_s": max(dts) if dts else 0.0,
        "n_backward_jumps": len(neg_jumps),
        "backward_jump_indices": [j["rf_idx"] for j in neg_jumps],
        "n_non_75s_steps": len(non75),
        "backward_jumps": neg_jumps,
    }


def find_internal_raw_file_jumps(
    raw_files: list[dict[str, Any]], sr: int, s0: int, s1: int, tol_s: float = 0.0
) -> list[dict[str, Any]]:
    """Detect any non-zero XWAV timestamp discontinuity crossed inside sample range [s0, s1)."""
    jumps: list[dict[str, Any]] = []
    cum = 0
    for i, rf in enumerate(raw_files):
        ns = rf["byte_len"] // 2
        if i > 0 and s0 < cum < s1:
            prev = raw_files[i - 1]
            expected_t0 = prev["t0"] + timedelta(seconds=(prev["byte_len"] // 2) / sr)
            jump_vs_cont = (rf["t0"] - expected_t0).total_seconds()
            dt_start = (rf["t0"] - prev["t0"]).total_seconds()
            if abs(jump_vs_cont) > tol_s:
                jumps.append(
                    {
                        "rf_idx": i,
                        "sample_idx": cum,
                        "time_into_range_s": round((cum - s0) / sr, 5),
                        "prev_t0": prev["t0"].isoformat(),
                        "rf_t0": rf["t0"].isoformat(),
                        "dt_start_s": round(dt_start, 3),
                        "jump_vs_continuous_s": round(jump_vs_cont, 3),
                    }
                )
        cum += ns
    return jumps


def sample_to_utc(sample_idx: int, raw_files: list[dict[str, Any]], sr: int) -> datetime:
    cum = 0
    for rf in raw_files:
        ns = rf["byte_len"] // 2
        if sample_idx < cum + ns or rf is raw_files[-1]:
            return rf["t0"] + timedelta(seconds=(sample_idx - cum) / sr)
        cum += ns
    return raw_files[0]["t0"] + timedelta(seconds=sample_idx / sr)


def active_raw_file_at_sample(
    raw_files: list[dict[str, Any]], sr: int, sample_idx: int
) -> dict[str, Any]:
    """Return the XWAV raw-file header active at sample_idx and offset into that raw file."""
    cum = 0
    for rf in raw_files:
        ns = rf["byte_len"] // 2
        if sample_idx < cum + ns or rf is raw_files[-1]:
            return {
                "rf_idx": rf["idx"],
                "rf_t0_utc": rf["t0"].isoformat(),
                "offset_into_rf_s": round((sample_idx - cum) / sr, 4),
            }
        cum += ns
    rf0 = raw_files[0]
    return {
        "rf_idx": rf0["idx"],
        "rf_t0_utc": rf0["t0"].isoformat(),
        "offset_into_rf_s": round(sample_idx / sr, 4),
    }


def decode_flac_stream_bytes(
    hdr_bytes: bytes, frames_bytes: bytes, expected_samples: int, is_prefix: bool
) -> np.ndarray:
    """Decode raw FLAC header+frames strictly in memory (never modifying input files)."""
    hdr = bytearray(hdr_bytes)
    # Zero STREAMINFO total_samples & MD5 in memory only for clean sliced decoding.
    val = int.from_bytes(hdr[18:26], "big") & ~0xFFFFFFFFF
    hdr[18:26] = val.to_bytes(8, "big")
    hdr[26:42] = b"\x00" * 16
    buf = bytes(hdr) + frames_bytes

    if shutil.which("flac") is not None:
        proc = subprocess.run(
            [
                "flac",
                "-dc",
                "-F",
                "--totally-silent",
                "--force-raw-format",
                "--endian=little",
                "--sign=signed",
                "-",
            ],
            input=buf,
            capture_output=True,
            check=False,
        )
        pcm = np.frombuffer(proc.stdout, dtype="<i2")
    elif shutil.which("ffmpeg") is not None:
        proc = subprocess.run(
            [
                "ffmpeg",
                "-hide_banner",
                "-loglevel",
                "error",
                "-i",
                "pipe:0",
                "-f",
                "s16le",
                "-acodec",
                "pcm_s16le",
                "pipe:1",
            ],
            input=buf,
            capture_output=True,
            check=False,
        )
        pcm = np.frombuffer(proc.stdout, dtype="<i2")
    elif sf is not None and is_prefix:
        hdr_exact = bytearray(hdr)
        hdr_exact[18:26] = (val | expected_samples).to_bytes(8, "big")
        pcm, _ = sf.read(io.BytesIO(bytes(hdr_exact) + frames_bytes), dtype="int16")
    else:
        raise RuntimeError(
            "Decoding mid-file FLAC slices requires `flac` or `ffmpeg` on PATH."
        )

    if len(pcm) != expected_samples:
        raise ValueError(
            f"Decoded sample count mismatch: expected {expected_samples}, got {len(pcm)}"
        )
    return pcm.astype(np.float64) / 32768.0


def load_slice(data_dir: Path, verified: dict[str, str], key: str) -> dict[str, Any]:
    spec = AUDIO_SLICES[key]
    if "prefix" in spec:
        raw = require_verified(data_dir, verified, spec["prefix"]).read_bytes()
        meta = parse_flac_header(raw)
        a0 = meta["audio_start"]
        hdr_bytes = raw[:a0]
        frames_bytes = raw[a0:]
        off0 = 0
        is_prefix = True
    else:
        hdr_bytes = require_verified(data_dir, verified, spec["hdr"]).read_bytes()
        frames_bytes = require_verified(data_dir, verified, spec["frames"]).read_bytes()
        meta = parse_flac_header(hdr_bytes)
        a0 = meta["audio_start"]
        if len(hdr_bytes) != a0:
            raise ValueError(f"Header length mismatch for {key}: {len(hdr_bytes)} != {a0}")
        off0 = int(spec["frames_start"]) - a0
        is_prefix = False

    off1 = off0 + len(frames_bytes)
    sp_by_off = {soff: sn for sn, soff, _ in meta["seekpoints"]}
    if off0 not in sp_by_off or off1 not in sp_by_off:
        raise ValueError(
            f"Slice byte bounds ({off0}..{off1}) for {key} do not align to FLAC SEEKTABLE"
        )
    s0 = sp_by_off[off0]
    s1 = sp_by_off[off1]
    x = decode_flac_stream_bytes(hdr_bytes, frames_bytes, s1 - s0, is_prefix=is_prefix)
    utc0 = sample_to_utc(s0, meta["raw_files"], meta["sr"])
    internal_jumps = find_internal_raw_file_jumps(meta["raw_files"], meta["sr"], s0, s1)
    return {
        "key": key,
        "x": x,
        "sr": meta["sr"],
        "s0": s0,
        "s1": s1,
        "utc0": utc0,
        "dur_s": len(x) / meta["sr"],
        "harp": meta["harp"],
        "raw_files": meta["raw_files"],
        "cadence": summarize_raw_file_cadence(meta["raw_files"]),
        "internal_jumps": internal_jumps,
    }


def load_aligned_stations(
    data_dir: Path,
    verified: dict[str, str],
    prefix: str,
    nodes: tuple[str, ...] = NODES,
    dur_cap_s: float | None = None,
) -> dict[str, Any]:
    """Align selected stations on common UTC and reject any crossed internal XWAV jump."""
    slices = {nd: load_slice(data_dir, verified, f"{prefix}_{nd}") for nd in nodes}
    t0 = max(sl["utc0"] for sl in slices.values())
    sr = slices[nodes[0]]["sr"]
    aligned: dict[str, np.ndarray] = {}
    offsets: dict[str, int] = {}
    for nd in nodes:
        if slices[nd]["sr"] != sr:
            raise ValueError(f"Sample rate mismatch on {prefix}_{nd}")
        off = int(round((t0 - slices[nd]["utc0"]).total_seconds() * sr))
        if off < 0 or off >= len(slices[nd]["x"]):
            raise ValueError(f"No common UTC overlap for {prefix}_{nd}")
        offsets[nd] = off
        aligned[nd] = slices[nd]["x"][off:]
    n = min(len(v) for v in aligned.values())
    if dur_cap_s is not None:
        n = min(n, int(round(dur_cap_s * sr)))
    if n < sr:
        raise ValueError(f"Overlap shorter than 1 s for {prefix}")

    # Enforce strict continuity across the aligned sample span of every included station.
    for nd in nodes:
        a_s0 = slices[nd]["s0"] + offsets[nd]
        a_s1 = a_s0 + n
        crossed = find_internal_raw_file_jumps(slices[nd]["raw_files"], sr, a_s0, a_s1)
        if crossed:
            raise ValueError(
                f"Internal XWAV timestamp discontinuity inside aligned window for {prefix}_{nd}: {crossed}"
            )

    return {
        "nodes": list(nodes),
        "t0": t0,
        "sr": sr,
        "dur_s": n / sr,
        "signals": {nd: aligned[nd][:n] for nd in nodes},
        "offsets": offsets,
        "slices": slices,
    }


def geodetic_to_ecef(lat_deg: float, lon_deg: float, alt_m: float) -> np.ndarray:
    """Exact WGS84 geodetic (lat, lon, ellipsoidal height) -> ECEF meters."""
    a = 6378137.0
    f = 1.0 / 298.257223563
    e2 = f * (2.0 - f)
    lat = math.radians(lat_deg)
    lon = math.radians(lon_deg)
    sin_lat = math.sin(lat)
    cos_lat = math.cos(lat)
    n_rad = a / math.sqrt(1.0 - e2 * sin_lat * sin_lat)
    x = (n_rad + alt_m) * cos_lat * math.cos(lon)
    y = (n_rad + alt_m) * cos_lat * math.sin(lon)
    z = (n_rad * (1.0 - e2) + alt_m) * sin_lat
    return np.array([x, y, z], dtype=np.float64)


def ecef_to_local_enu(
    ecef: np.ndarray, lat0_deg: float, lon0_deg: float, alt0_m: float = 0.0
) -> np.ndarray:
    ref = geodetic_to_ecef(lat0_deg, lon0_deg, alt0_m)
    d = ecef - ref
    lat0 = math.radians(lat0_deg)
    lon0 = math.radians(lon0_deg)
    rot = np.array(
        [
            [-math.sin(lon0), math.cos(lon0), 0.0],
            [-math.sin(lat0) * math.cos(lon0), -math.sin(lat0) * math.sin(lon0), math.cos(lat0)],
            [math.cos(lat0) * math.cos(lon0), math.cos(lat0) * math.sin(lon0), math.sin(lat0)],
        ],
        dtype=np.float64,
    )
    return rot @ d


def jacobian_sensitivity(
    sensor_enu: np.ndarray, src_enu: np.ndarray, c: float = NOMINAL_C
) -> dict[str, float]:
    """Local linearized direct-arrival (0 DoF) and Direct+Surface-MP (4 DoF) 3D sensitivity."""
    r0 = np.linalg.norm(src_enu - sensor_enu, axis=1)
    u = (src_enu - sensor_enu) / r0[:, None]
    j_dir = (u[1:] - u[0]) / c  # (3, 3), 0 DoF
    j_inv = np.linalg.inv(j_dir)
    cond = float(np.linalg.cond(j_dir))

    # Case A: 1 ms independent pairwise TDOA noise, Cov(e) = sigma^2 * I_3
    cov_pair = j_inv @ j_inv.T
    rms_pair_1ms = float(math.sqrt(float(np.trace(cov_pair))) * 1e-3)
    dz_pair_1ms = float(math.sqrt(float(cov_pair[2, 2])) * 1e-3)

    # Case B: 1 ms independent per-station clock noise, Cov(e_i1) = sigma^2 * (I_3 + 1 1^T)
    sigma_e = np.eye(3) + np.ones((3, 3))
    cov_sta = j_inv @ sigma_e @ j_inv.T
    rms_sta_1ms = float(math.sqrt(float(np.trace(cov_sta))) * 1e-3)
    dz_sta_1ms = float(math.sqrt(float(cov_sta[2, 2])) * 1e-3)

    # Direct + 4 clock-free sea-surface reflection delays (7 equations, 3 unknowns = 4 DoF)
    src_img = np.array([src_enu[0], src_enu[1], -src_enu[2]], dtype=np.float64)
    rs = np.linalg.norm(src_img - sensor_enu, axis=1)
    us = (src_img - sensor_enu) / rs[:, None]
    us_grad = us * np.array([1.0, 1.0, -1.0], dtype=np.float64)
    j_mp = (us_grad - u) / c
    j_comb = np.vstack([j_dir, j_mp])
    cov_comb = np.linalg.inv(j_comb.T @ j_comb)
    rms_comb_1ms = float(math.sqrt(float(np.trace(cov_comb))) * 1e-3)

    r_src = float(np.linalg.norm(src_enu))
    return {
        "range_m": round(r_src, 1),
        "cond_J": round(cond, 1),
        "rms_3d_per_1ms_pair_m": round(rms_pair_1ms, 1),
        "dz_per_1ms_pair_m": round(dz_pair_1ms, 1),
        "pct_range_per_1ms_pair": round(100.0 * rms_pair_1ms / r_src, 2),
        "rms_3d_per_1ms_station_m": round(rms_sta_1ms, 1),
        "dz_per_1ms_station_m": round(dz_sta_1ms, 1),
        "direct_plus_surf_mp_3d_per_1ms_m": round(rms_comb_1ms, 1),
    }


def closest_point_on_segment_2d(p_a: np.ndarray, p_b: np.ndarray, q: np.ndarray) -> tuple[np.ndarray, float]:
    v = p_b - p_a
    t = float(np.clip(np.dot(q - p_a, v) / np.dot(v, v), 0.0, 1.0))
    closest = p_a + t * v
    return closest, float(np.linalg.norm(q - closest))


def audit_geometry(data_dir: Path, verified: dict[str, str]) -> tuple[dict[str, Any], dict[str, Any]]:
    """Compute WGS84 geometry, baselines, and Jacobian conditioning at full float64 precision.

    Returns (json_report, exact_internals) so downstream physics calculations never
    consume intermediate rounded values; rounding occurs strictly at serialization.
    """
    out: dict[str, Any] = {}
    exact: dict[str, Any] = {"flip07": {}, "flip08": {}}
    z_eval = {"flip07": -500.0, "flip08": -200.0}
    base_points = {
        "flip07": [
            ("inside_200_300_-500", np.array([200.0, 300.0, -500.0])),
            ("near_exterior_1000_800_-500", np.array([1000.0, 800.0, -500.0])),
            ("outside_2000_1500_-600", np.array([2000.0, 1500.0, -600.0])),
        ],
        "flip08": [
            ("inside_200_300_-150", np.array([200.0, 300.0, -150.0])),
            ("near_exterior_1000_800_-200", np.array([1000.0, 800.0, -200.0])),
            ("outside_2000_1500_-250", np.array([2000.0, 1500.0, -250.0])),
        ],
    }

    ecef_by_arr: dict[str, dict[str, np.ndarray]] = {}
    for arr in ("flip07", "flip08"):
        nodes: dict[str, Any] = {}
        ecef_by_arr[arr] = {}
        enu_exact: dict[str, np.ndarray] = {}
        for nd in NODES:
            raw = json.loads(
                require_verified(data_dir, verified, METADATA_FILES[arr][nd]).read_text(
                    encoding="utf-8"
                )
            )
            dep = raw["DEPLOYMENT"]
            q_block = raw.get("QUALITY_DETAILS") or raw.get("DATA_QUALITY") or {}
            q_det = (q_block.get("quality_details") or [{}])[0]
            scientists = [s.get("name") for s in (raw.get("SCIENTISTS") or []) if s.get("name")]
            dlat, dlon = float(dep["DEPLOY_LAT"]), float(dep["DEPLOY_LON"])
            rlat, rlon = float(dep["RECOVER_LAT"]), float(dep["RECOVER_LON"])
            iz = float(dep["DEPLOY_INSTRUMENT_DEPTH"])
            bz = float(dep["DEPLOY_BOTTOM_DEPTH"])
            ecef_dep = geodetic_to_ecef(dlat, dlon, iz)
            ecef_rec = geodetic_to_ecef(rlat, rlon, iz)
            ecef_by_arr[arr][nd] = ecef_rec
            nodes[nd] = {
                "recover_lat": rlat,
                "recover_lon": rlon,
                "inst_z_m": iz,
                "bot_z_m": bz,
                "deploy_vs_recover_m": round(float(np.linalg.norm(ecef_rec - ecef_dep)), 2),
                "audio_start_json": dep["AUDIO_START"],
                "audio_end_json": dep["AUDIO_END"],
                "quality": q_det.get("quality"),
                "quality_comments": q_det.get("comments"),
                "scientists": scientists,
            }

        lat0 = sum(nodes[nd]["recover_lat"] for nd in NODES) / 4.0
        lon0 = sum(nodes[nd]["recover_lon"] for nd in NODES) / 4.0
        for nd in NODES:
            enu = ecef_to_local_enu(ecef_by_arr[arr][nd], lat0, lon0, 0.0)
            enu_exact[nd] = enu
            nodes[nd]["enu_m"] = [round(float(v), 2) for v in enu]

        pairs: dict[str, Any] = {}
        dist3d_exact: dict[str, float] = {}
        for a, b in PAIRS:
            d3 = float(np.linalg.norm(ecef_by_arr[arr][b] - ecef_by_arr[arr][a]))
            dist3d_exact[f"{a}-{b}"] = d3
            ea, na = float(enu_exact[a][0]), float(enu_exact[a][1])
            eb, nb = float(enu_exact[b][0]), float(enu_exact[b][1])
            dh = math.hypot(eb - ea, nb - na)
            pairs[f"{a}-{b}"] = {
                "horiz_m": round(dh, 2),
                "dist3d_m": round(d3, 2),
                "dz_m": round(nodes[b]["inst_z_m"] - nodes[a]["inst_z_m"], 1),
                "max_tdoa_s": {str(int(c)): round(d3 / c, 4) for c in SOUND_SPEEDS},
            }

        p_mat = np.array([enu_exact[nd] for nd in NODES], dtype=np.float64)
        closest_1n2e, dist_out_1000_800 = closest_point_on_segment_2d(
            p_mat[0, :2], p_mat[1, :2], np.array([1000.0, 800.0])
        )
        hull_edge_pt = np.array([closest_1n2e[0], closest_1n2e[1], z_eval[arr]], dtype=np.float64)
        jac = {
            lbl: jacobian_sensitivity(p_mat, pt, c=NOMINAL_C)
            for lbl, pt in base_points[arr]
        }
        jac["near_exterior_1000_800_dist_outside_1n2e_m"] = round(dist_out_1000_800, 1)
        jac["true_hull_edge_1n2e"] = {
            "point_enu_m": [round(float(v), 1) for v in hull_edge_pt],
            **jacobian_sensitivity(p_mat, hull_edge_pt, c=NOMINAL_C),
        }

        exact[arr] = {
            "enu_mat": p_mat,
            "bot_z_abs": np.array([abs(nodes[nd]["bot_z_m"]) for nd in NODES], dtype=np.float64),
            "dist3d_m": dist3d_exact,
        }
        out[arr] = {
            "origin_latlon": [round(lat0, 7), round(lon0, 7)],
            "vertical_spread_m": round(float(p_mat[:, 2].max() - p_mat[:, 2].min()), 1),
            "nodes": nodes,
            "pairs": pairs,
            "jacobian_c1485": jac,
        }

    # Coordinate sensitivity for FLIP07 using Wiggins et al. (2013) Table I (+/- 5 m RMS)
    w_ecef = {
        nd: geodetic_to_ecef(v["lat"], v["lon"], v["z_m"])
        for nd, v in WIGGINS_2013_TABLE1_FLIP07.items()
    }
    w_shifts = {}
    for nd in NODES:
        d3 = float(np.linalg.norm(w_ecef[nd] - ecef_by_arr["flip07"][nd]))
        dz = abs(WIGGINS_2013_TABLE1_FLIP07[nd]["z_m"] - out["flip07"]["nodes"][nd]["inst_z_m"])
        w_shifts[nd] = {"shift_3d_m": round(d3, 1), "abs_dz_m": round(dz, 1)}
    w_pairs = {}
    w_dist3d_exact: dict[str, float] = {}
    for a, b in PAIRS:
        d3 = float(np.linalg.norm(w_ecef[b] - w_ecef[a]))
        w_dist3d_exact[f"{a}-{b}"] = d3
        w_pairs[f"{a}-{b}"] = {
            "dist3d_m": round(d3, 2),
            "max_tdoa_s": {str(int(c)): round(d3 / c, 4) for c in SOUND_SPEEDS},
        }
    exact["flip07_wiggins_dist3d_m"] = w_dist3d_exact
    out["flip07_wiggins2013_table1_sensitivity"] = {
        "source": "Wiggins et al., J. Acoust. Soc. Am. 133(6):3813-3818 (2013), Table I",
        "shift_vs_ncei_json": w_shifts,
        "pairs": w_pairs,
    }
    return out, exact


def load_tf_table(path: Path) -> tuple[np.ndarray, np.ndarray]:
    freqs, dbs = [], []
    for line in path.read_text(encoding="utf-8").splitlines():
        parts = line.split()
        if len(parts) >= 2:
            try:
                freqs.append(float(parts[0]))
                dbs.append(float(parts[1]))
            except ValueError:
                continue
    if len(freqs) < 5:
        raise ValueError(f"Insufficient transfer-function points in {path.name}")
    f_arr = np.asarray(freqs, dtype=np.float64)
    db_arr = np.asarray(dbs, dtype=np.float64)
    order = np.argsort(f_arr)
    return f_arr[order], db_arr[order]


def audit_transfer_functions(data_dir: Path, verified: dict[str, str]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for arr in ("flip07", "flip08"):
        out[arr] = {}
        for nd in NODES:
            rel = TF_FILES[arr][nd]
            f_arr, db_arr = load_tf_table(require_verified(data_dir, verified, rel))
            raw_vals = {
                hz: float(np.interp(hz, f_arr, db_arr))
                for hz in (50, 2000, 5000, 10000, 40000, 80000)
            }
            vals = {str(hz): round(v, 2) for hz, v in raw_vals.items()}
            out[arr][nd] = {
                "file": Path(rel).name,
                "tf_db": vals,
                "hf_raw_boost_2k_to_40k_db": round(raw_vals[2000] - raw_vals[40000], 2),
            }
    return out


def compute_envelope_series(
    x: np.ndarray, sr: int, f_lo: float, f_hi: float, *, mode: str = "hilbert", dec: int = 200, clip_z: float = 30.0
) -> np.ndarray:
    sos = butter(4, [f_lo, f_hi], btype="bandpass", fs=sr, output="sos")
    y = sosfiltfilt(sos, x.astype(np.float64))
    n_blk = len(y) // dec
    if mode == "hilbert":
        e = np.abs(hilbert(y[: n_blk * dec])).reshape(n_blk, dec).mean(axis=1)
        return e - np.mean(e)
    if mode == "clipped_z":
        e = np.sqrt(np.mean(y[: n_blk * dec].reshape(n_blk, dec) ** 2, axis=1))
        med = float(np.median(e))
        mad = float(np.median(np.abs(e - med))) + 1e-12
        z = np.clip((e - med) / (1.4826 * mad), 0.0, clip_z)
        return z - np.mean(z)
    if mode == "unclipped_rms":
        e = np.sqrt(np.mean(y[: n_blk * dec].reshape(n_blk, dec) ** 2, axis=1))
        return e - np.mean(e)
    raise ValueError(f"Unknown envelope mode: {mode}")


def xcorr_from_envelopes(
    da: np.ndarray,
    db: np.ndarray,
    fs_d: float,
    max_lag_s: float = 2.5,
    *,
    return_exact: bool = False,
) -> Any:
    n = min(len(da), len(db))
    da = da[:n] - np.mean(da[:n])
    db = db[:n] - np.mean(db[:n])
    nfft = 1 << (2 * n - 1).bit_length()
    cc = np.fft.irfft(np.fft.rfft(db, nfft) * np.conj(np.fft.rfft(da, nfft)), nfft)
    norm = math.sqrt(float(np.sum(da * da) * np.sum(db * db))) + 1e-18
    cc = cc / norm
    ml = min(int(round(max_lag_s * fs_d)), n - 1)
    lags = np.arange(-ml, ml + 1) / fs_d
    vals = np.concatenate([cc[-ml:], cc[: ml + 1]])
    pk = int(np.argmax(vals))
    med = float(np.median(vals))
    mad = float(np.median(np.abs(vals - med))) + 1e-12
    z_pk = float((vals[pk] - med) / (1.4826 * mad))

    pks, _ = find_peaks(vals, distance=max(1, int(round(0.15 * fs_d))))
    pks_sorted = sorted(pks, key=lambda k: float(vals[k]), reverse=True)[:2]
    top2 = [{"lag_s": round(float(lags[k]), 4), "r": round(float(vals[k]), 4)} for k in pks_sorted]
    out = {
        "lag_s": round(float(lags[pk]), 4),
        "r": round(float(vals[pk]), 4),
        "z": round(z_pk, 1),
        "top2": top2,
    }
    if return_exact:
        return out, {"lag_s": float(lags[pk]), "r": float(vals[pk]), "z": z_pk}
    return out


def envelope_xcorr(
    xa: np.ndarray,
    xb: np.ndarray,
    sr: int,
    f_lo: float,
    f_hi: float,
    *,
    mode: str = "hilbert",
    dec: int = 200,
    max_lag_s: float = 2.5,
    clip_z: float = 30.0,
) -> dict[str, Any]:
    """Bandpass -> envelope -> 1 kHz downsample -> normalized FFT cross-correlation.

    Positive lag means signal arrives later at B than A (t_B - t_A > 0).
    """
    da = compute_envelope_series(xa, sr, f_lo, f_hi, mode=mode, dec=dec, clip_z=clip_z)
    db = compute_envelope_series(xb, sr, f_lo, f_hi, mode=mode, dec=dec, clip_z=clip_z)
    return xcorr_from_envelopes(da, db, sr / dec, max_lag_s=max_lag_s)


def circular_shift_null_max_r(
    da: np.ndarray,
    db: np.ndarray,
    fs_d: float,
    max_lag_s: float = 2.5,
    n_shifts: int = 60,
    *,
    return_exact: bool = False,
) -> Any:
    """Deterministic circular-shift chance-level distribution of max correlation over +-max_lag_s."""
    n = min(len(da), len(db))
    da = da[:n] - np.mean(da[:n])
    db = db[:n] - np.mean(db[:n])
    nfft = 1 << (2 * n - 1).bit_length()
    fa_conj = np.conj(np.fft.rfft(da, nfft))
    norm = math.sqrt(float(np.sum(da * da) * np.sum(db * db))) + 1e-18
    ml = min(int(round(max_lag_s * fs_d)), n - 1)
    margin = int(round((max_lag_s + 0.5) * fs_d))
    shifts = np.linspace(margin, n - margin, n_shifts, dtype=int)
    null_rs = []
    for sh in shifts:
        dbs = np.roll(db, int(sh))
        cc = np.fft.irfft(np.fft.rfft(dbs, nfft) * fa_conj, nfft) / norm
        vals = np.concatenate([cc[-ml:], cc[: ml + 1]])
        null_rs.append(float(np.max(vals)))
    arr = np.asarray(null_rs, dtype=np.float64)
    med_r = float(np.median(arr))
    p05_r = float(np.percentile(arr, 5))
    p95_r = float(np.percentile(arr, 95))
    max_r = float(np.max(arr))
    out = {
        "n_shifts": n_shifts,
        "median_r": round(med_r, 4),
        "p05_r": round(p05_r, 4),
        "p95_r": round(p95_r, 4),
        "max_r": round(max_r, 4),
    }
    if return_exact:
        return out, {"median_r": med_r, "p05_r": p05_r, "p95_r": p95_r, "max_r": max_r}
    return out


def cyclic_closures_ms(pair_lags: dict[str, float]) -> dict[str, float]:
    """Compute all four 3-station cyclic closures for a 4-station array (ms).

    Any constant per-receiver delay (clock offset or constant single-receiver
    multipath delay) cancels identically in every triangle; cyclic closure
    therefore tests consistent cross-station peak matching only, not clocks.
    """
    c123 = (pair_lags["2e-1n"] + pair_lags["3s-2e"] - pair_lags["3s-1n"]) * 1000.0
    c124 = (pair_lags["2e-1n"] + pair_lags["4w-2e"] - pair_lags["4w-1n"]) * 1000.0
    c134 = (pair_lags["3s-1n"] + pair_lags["4w-3s"] - pair_lags["4w-1n"]) * 1000.0
    c234 = (pair_lags["3s-2e"] + pair_lags["4w-3s"] - pair_lags["4w-2e"]) * 1000.0
    return {
        "1n-2e-3s_ms": round(c123, 2) + 0.0,
        "1n-2e-4w_ms": round(c124, 2) + 0.0,
        "1n-3s-4w_ms": round(c134, 2) + 0.0,
        "2e-3s-4w_ms": round(c234, 2) + 0.0,
    }


def correlate_station_pairs(
    signals: dict[str, np.ndarray],
    sr: int,
    pairs: tuple[tuple[str, str], ...],
    f_lo: float,
    f_hi: float,
    *,
    mode: str = "hilbert",
    max_lag_s: float = 2.5,
    start_s: float = 0.0,
    end_s: float | None = None,
    include_top2: bool = False,
) -> dict[str, Any]:
    """Run envelope cross-correlation across selected station pairs on [start_s, end_s)."""
    i0 = int(round(start_s * sr))
    n_tot = len(next(iter(signals.values())))
    i1 = n_tot if end_s is None else min(n_tot, int(round(end_s * sr)))
    out: dict[str, Any] = {}
    for a, b in pairs:
        xc = envelope_xcorr(
            signals[a][i0:i1],
            signals[b][i0:i1],
            sr,
            f_lo,
            f_hi,
            mode=mode,
            max_lag_s=max_lag_s,
        )
        entry = {"lag_s": xc["lag_s"], "r": xc["r"], "z": xc["z"]}
        if include_top2:
            entry["top2"] = xc["top2"]
        out[f"{b}-{a}"] = entry
    return out


def speed_violations(lag_s: float, dist3d_m: float) -> dict[str, dict[str, float]]:
    out: dict[str, dict[str, float]] = {}
    for c in SOUND_SPEEDS:
        tmax = dist3d_m / c
        out[str(int(c))] = {
            "max_phys_s": round(tmax, 4),
            "excess_ms": round((abs(lag_s) - tmax) * 1000.0, 1),
        }
    return out


def extract_12khz_echo_direct_and_bounce(
    signals: dict[str, np.ndarray], sr: int, n_pings: int = 7
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Algorithmically extract consecutive ~0.999 s-PRI 12 kHz putative direct pings & 1st bounces.

    The 12 kHz ship echosounder turns on cleanly mid-window (1n threshold crossing
    8.14875 s, first detected peak 8.15875 s), anchoring Ping #1 without PRI wraparound.
    Returns (json_summary, exact_means) so downstream calculations avoid intermediate rounding.
    """
    sos = butter(4, [11500.0, 12500.0], btype="bandpass", fs=sr, output="sos")
    win = 50  # 0.25 ms envelope bins
    fs_e = sr / win
    envs: dict[str, np.ndarray] = {}
    first_crossing: dict[str, float] = {}
    first_direct: dict[str, float] = {}
    first_direct_amp: dict[str, float] = {}

    for nd in NODES:
        y = sosfiltfilt(sos, signals[nd].astype(np.float64))
        e = np.sqrt(np.mean(y[: (len(y) // win) * win].reshape(-1, win) ** 2, axis=1))
        med = float(np.median(e)) + 1e-12
        envs[nd] = e / med
        thr = 100.0 if nd == "1n" else 15.0
        cross_idx = np.flatnonzero(envs[nd] >= thr)
        pks, _ = find_peaks(envs[nd], height=thr, distance=int(0.10 * fs_e))
        if len(cross_idx) == 0 or len(pks) == 0:
            raise ValueError(f"No 12 kHz echosounder onset detected on {nd}")
        first_crossing[nd] = float(cross_idx[0]) / fs_e
        first_direct[nd] = float(pks[0]) / fs_e
        first_direct_amp[nd] = float(envs[nd][pks[0]])

    # Track consecutive ~0.999 s pings on 1n from Ping #1 first detected peak.
    e1 = envs["1n"]
    t_1n = [first_direct["1n"]]
    for _ in range(n_pings - 1):
        w0 = int((t_1n[-1] + 0.90) * fs_e)
        w1 = int((t_1n[-1] + 1.10) * fs_e)
        pks, _ = find_peaks(e1[w0:w1], height=100.0, distance=int(0.05 * fs_e))
        if len(pks) == 0:
            raise ValueError(f"Missing consecutive 12 kHz ping on 1n after {t_1n[-1]:.3f}s")
        best = max(pks, key=lambda idx: float(e1[w0 + int(idx)]))
        t_1n.append((w0 + int(best)) / fs_e)

    pris_1n = [round(t_1n[i] - t_1n[i - 1], 5) for i in range(1, len(t_1n))]
    direct_times: dict[str, list[float]] = {"1n": t_1n}
    bounce_delays: dict[str, list[float]] = {}
    ping1_bounce_amp: dict[str, float] = {}

    for nd in ("2e", "3s", "4w"):
        en = envs[nd]
        t0_off = first_direct[nd] - first_direct["1n"]
        t_dirs: list[float] = []
        b_dels: list[float] = []
        for k_ping, t_ref in enumerate(t_1n):
            w0 = int((t_ref + t0_off - 0.05) * fs_e)
            w1 = int((t_ref + t0_off + 0.05) * fs_e)
            cand, _ = find_peaks(en[w0:w1], height=15.0, distance=int(0.02 * fs_e))
            if len(cand) == 0:
                raise ValueError(f"Missing 12 kHz direct arrival on {nd} near {t_ref + t0_off:.3f}s")
            best_d = max(cand, key=lambda idx: float(en[w0 + int(idx)]))
            t_d = (w0 + int(best_d)) / fs_e
            t_dirs.append(t_d)

            b0 = int((t_d + 0.30) * fs_e)
            b1 = int((t_d + 0.65) * fs_e)
            bc, _ = find_peaks(en[b0:b1], height=15.0, distance=int(0.08 * fs_e))
            if len(bc) == 0:
                raise ValueError(f"Missing 12 kHz bounce arrival on {nd} after {t_d:.3f}s")
            best_b = max(bc, key=lambda idx: float(en[b0 + int(idx)]))
            t_b = (b0 + int(best_b)) / fs_e
            b_dels.append(t_b - t_d)
            if k_ping == 0:
                ping1_bounce_amp[nd] = float(en[b0 + int(best_b)])
        direct_times[nd] = t_dirs
        bounce_delays[nd] = b_dels

    t1 = np.asarray(direct_times["1n"], dtype=np.float64)
    obs_dt_exact = {f"{nd}-1n": float(np.mean(np.asarray(direct_times[nd], dtype=np.float64) - t1)) for nd in ("2e", "3s", "4w")}
    obs_bounce_exact = {nd: float(np.mean(np.asarray(bounce_delays[nd], dtype=np.float64))) for nd in ("2e", "3s", "4w")}
    obs_dt = {
        f"{nd}-1n": {
            "mean_s": round(obs_dt_exact[f"{nd}-1n"], 4),
            "std_s": round(float(np.std(np.asarray(direct_times[nd], dtype=np.float64) - t1)), 4),
        }
        for nd in ("2e", "3s", "4w")
    }
    obs_bounce = {
        nd: {
            "mean_s": round(obs_bounce_exact[nd], 4),
            "std_s": round(float(np.std(np.asarray(bounce_delays[nd], dtype=np.float64))), 4),
        }
        for nd in ("2e", "3s", "4w")
    }
    summary = {
        "n_pings": len(t_1n),
        "pri_1n_s": {"min": min(pris_1n), "max": max(pris_1n), "values": pris_1n},
        "ping1_threshold_crossing_s": {nd: round(first_crossing[nd], 5) for nd in NODES},
        "ping1_first_peak_s": {nd: round(first_direct[nd], 5) for nd in NODES},
        "ping1_peak_minus_crossing_ms": {
            nd: round((first_direct[nd] - first_crossing[nd]) * 1000.0, 2) for nd in NODES
        },
        "ping1_4w_bounce_to_direct_amp_ratio": round(
            ping1_bounce_amp["4w"] / first_direct_amp["4w"], 2
        ),
        "direct_tdoas_vs_1n": obs_dt,
        "bounce_delays_s": obs_bounce,
    }
    exact = {
        "n_pings": len(t_1n),
        "ping1_threshold_crossing_s": first_crossing,
        "direct_tdoas_vs_1n": obs_dt_exact,
        "bounce_delays_s": obs_bounce_exact,
    }
    return summary, exact


def solve_bounce_selfcal(
    geom_f07_exact: dict[str, Any],
    echo_exact: dict[str, Any],
    lag_1122_2e_1n: float,
    *,
    single_flat_bottom_m: float | None = None,
) -> dict[str, Any]:
    """Invert surface ship (x, y) at z=-5 m from clock-free 1st bottom-surface bounces.

    Uses full floating-point ENU positions, bottom depths, chord distance, and
    unrounded ping means; rounds only at JSON serialization.
    """
    h_enu = geom_f07_exact["enu_mat"]
    bot_z = geom_f07_exact["bot_z_abs"]
    obs_b = np.array([echo_exact["bounce_delays_s"][nd] for nd in ("2e", "3s", "4w")], dtype=np.float64)
    obs_dt = np.array([echo_exact["direct_tdoas_vs_1n"][f"{nd}-1n"] for nd in ("2e", "3s", "4w")], dtype=np.float64)
    c = NOMINAL_C

    def residuals(xy: np.ndarray) -> np.ndarray:
        x, y = float(xy[0]), float(xy[1])
        z_s = 5.0
        res = []
        for idx_h, ob in zip((1, 2, 3), obs_b):
            rh = math.hypot(x - h_enu[idx_h, 0], y - h_enu[idx_h, 1])
            zh = abs(h_enu[idx_h, 2])
            zb = float(bot_z[idx_h]) if single_flat_bottom_m is None else float(single_flat_bottom_m)
            r_dir = math.hypot(rh, zh - z_s)
            r_b1 = math.hypot(rh, 2.0 * zb - z_s + zh)
            res.append((r_b1 - r_dir) / c - float(ob))
        return np.asarray(res, dtype=np.float64)

    sol = least_squares(residuals, x0=np.array([0.0, 2900.0]))
    xs, ys = float(sol.x[0]), float(sol.x[1])
    r_all = np.linalg.norm(h_enu - np.array([xs, ys, -5.0]), axis=1)
    pred_dt = (r_all[1:] - r_all[0]) / c
    implied_clk = obs_dt - pred_dt
    d_12 = float(geom_f07_exact["dist3d_m"]["1n-2e"])
    corr_1122 = lag_1122_2e_1n - float(implied_clk[0])
    return {
        "bottom_model": (
            "per_station_locally_flat_841_789_851m"
            if single_flat_bottom_m is None
            else f"single_flat_plane_{single_flat_bottom_m:.1f}m"
        ),
        "n_pings": echo_exact["n_pings"],
        "ship_xy_m": [round(xs, 1), round(ys, 1)],
        "bounce_fit_rms_ms": round(float(math.sqrt(float(np.mean(sol.fun ** 2))) * 1000.0), 2),
        "implied_clk_vs_1n_s": {
            "2e-1n": round(float(implied_clk[0]), 4),
            "3s-1n": round(float(implied_clk[1]), 4),
            "4w-1n": round(float(implied_clk[2]), 4),
        },
        "crossval_1122_corrected_2e_1n_s": round(corr_1122, 4),
        "crossval_residual_violation_at_1485_ms": round((abs(corr_1122) - d_12 / c) * 1000.0, 1),
    }


def apply_tf_equalization(
    x: np.ndarray, sr: int, tf_f: np.ndarray, tf_db: np.ndarray, *, inverse: bool = False
) -> np.ndarray:
    """FFT-domain HARP transfer-function equalization (or inverse pre-whitening) in 50 Hz-75 kHz."""
    n = len(x)
    spec = np.fft.rfft(x.astype(np.float64))
    freqs = np.fft.rfftfreq(n, 1.0 / sr)
    tf_val = np.interp(freqs, tf_f, tf_db)
    tf_ref = float(np.interp(5000.0, tf_f, tf_db))
    sign = -1.0 if inverse else 1.0
    gain = np.where(
        (freqs >= 50.0) & (freqs <= 75000.0),
        10.0 ** (sign * (tf_val - tf_ref) / 20.0),
        0.0,
    )
    return np.fft.irfft(spec * gain, n=n)


def detect_sw_clicks_calibrated(
    x: np.ndarray,
    sr: int,
    tf_f: np.ndarray,
    tf_db: np.ndarray,
    *,
    equalize: bool = True,
    s0_samples: int = 0,
    mask_diskwrite_boundary: bool = False,
    pre_t_s: float | None = None,
    count_tmod_span: tuple[float, float] | None = None,
) -> dict[str, Any]:
    """Detect broadband 1.8-10 kHz click candidates after optional .tf equalization.

    Separates rejections explicitly into narrowband (<1.5 kHz -10 dB BW),
    long-duration (>12 ms despite passing SW-band spectral ratio & centroid),
    and high-frequency/spectral rejections (n_hf).
    """
    xc = apply_tf_equalization(x, sr, tf_f, tf_db, inverse=False) if equalize else x.astype(np.float64)
    sos = butter(4, [1800.0, 10000.0], btype="bandpass", fs=sr, output="sos")
    y = sosfiltfilt(sos, xc)
    win = int(round(0.001 * sr))  # 1 ms
    nb = len(y) // win
    env = np.sqrt(np.mean(y[: nb * win].reshape(nb, win) ** 2, axis=1))
    med = float(np.median(env)) + 1e-12
    mad = float(np.median(np.abs(env - med))) + 1e-12
    robust_z = (env - med) / (1.4826 * mad)
    peaks, _ = find_peaks(robust_z, height=6.5, distance=20)

    sw_clicks = []
    sw_z_exact: list[float] = []
    sw_cent_exact: list[float] = []
    sw_rat_exact: list[float] = []
    hf_clicks = 0
    long_dur_clicks = 0
    nar_clicks = 0
    masked_diskwrite = 0
    masked_unmasked_classes = {"n_sw": 0, "n_hf": 0, "n_long_duration": 0, "n_narrowband": 0}
    nar_pre_t = 0
    nar_pre_t_peak_freqs_khz: list[float] = []
    tmod_span_counts = {"n_sw": 0, "n_hf": 0, "n_long_duration": 0, "n_narrowband": 0}
    for pk in peaks:
        t_s = pk * 0.001
        t_rf = (s0_samples / sr + t_s) % 75.0
        in_boundary_mask = mask_diskwrite_boundary and (t_rf <= 0.10 or (3.00 <= t_rf <= 3.75))
        c0 = max(0, (pk - 3) * win)
        c1 = min(len(xc), (pk + 5) * win)
        seg = xc[c0:c1]
        if len(seg) < 512:
            if in_boundary_mask:
                masked_diskwrite += 1
            continue
        spec = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2
        ff = np.fft.rfftfreq(len(seg), 1.0 / sr)
        m = (ff >= 1500.0) & (ff <= 55000.0)
        fm, sm = ff[m], spec[m]
        above10 = fm[sm >= 0.1 * float(sm.max())]
        bw_khz = float(len(above10) * (fm[1] - fm[0]) / 1000.0)
        peak_freq_khz = float(fm[int(np.argmax(sm))]) / 1000.0
        e_sw = float(np.sum(spec[(ff >= 1500.0) & (ff <= 12000.0)]))
        e_hf = float(np.sum(spec[(ff >= 20000.0) & (ff <= 55000.0)]))
        rat_db = 10.0 * math.log10((e_sw + 1e-18) / (e_hf + 1e-18))
        cent_khz = float(np.sum(fm * sm) / (np.sum(sm) + 1e-18)) / 1000.0
        loc = env[max(0, pk - 10) : min(nb, pk + 11)]
        dur_ms = int(np.sum(loc > 0.30 * env[pk]))
        if in_boundary_mask:
            masked_diskwrite += 1
            if bw_khz < 1.5:
                masked_unmasked_classes["n_narrowband"] += 1
            elif rat_db >= 5.0 and 1.5 <= cent_khz <= 12.5:
                if dur_ms <= 12:
                    masked_unmasked_classes["n_sw"] += 1
                else:
                    masked_unmasked_classes["n_long_duration"] += 1
            else:
                masked_unmasked_classes["n_hf"] += 1
            continue
        in_span = count_tmod_span is not None and (count_tmod_span[0] <= t_rf <= count_tmod_span[1])
        if bw_khz < 1.5:
            nar_clicks += 1
            if pre_t_s is not None and t_s < pre_t_s:
                nar_pre_t += 1
                nar_pre_t_peak_freqs_khz.append(peak_freq_khz)
            if in_span:
                tmod_span_counts["n_narrowband"] += 1
        elif rat_db >= 5.0 and 1.5 <= cent_khz <= 12.5:
            if dur_ms <= 12:
                z_exact = float(robust_z[pk])
                sw_z_exact.append(z_exact)
                sw_cent_exact.append(cent_khz)
                sw_rat_exact.append(rat_db)
                sw_clicks.append(
                    {
                        "t_s": round(t_s, 3),
                        "robust_z": round(z_exact, 1),
                        "cent_khz": round(cent_khz, 2),
                        "bw_khz": round(bw_khz, 2),
                        "rat_1_5_12_vs_20_55_db": round(rat_db, 1),
                        "dur_ms": dur_ms,
                    }
                )
                if in_span:
                    tmod_span_counts["n_sw"] += 1
            else:
                long_dur_clicks += 1
                if in_span:
                    tmod_span_counts["n_long_duration"] += 1
        else:
            hf_clicks += 1
            if in_span:
                tmod_span_counts["n_hf"] += 1

    out: dict[str, Any] = {
        "dur_s": round(len(x) / sr, 3),
        "n_sw_candidates": len(sw_clicks),
        "n_hf": hf_clicks,
        "n_long_duration": long_dur_clicks,
        "n_narrowband": nar_clicks,
        "n_masked_diskwrite_boundary": masked_diskwrite,
        "med_robust_z": round(float(np.median(sw_z_exact)), 1) if sw_z_exact else 0.0,
        "med_cent_khz": round(float(np.median(sw_cent_exact)), 2) if sw_cent_exact else 0.0,
        "med_rat_1_5_12_vs_20_55_db": round(float(np.median(sw_rat_exact)), 1) if sw_rat_exact else 0.0,
        "candidate_times_s": [c["t_s"] for c in sw_clicks],
    }
    if mask_diskwrite_boundary and masked_diskwrite > 0:
        out["masked_boundary_unmasked_classes"] = masked_unmasked_classes
    if pre_t_s is not None:
        out["n_narrowband_before_t_s"] = {
            "cutoff_s": round(pre_t_s, 5),
            "count": nar_pre_t,
            "peak_freq_khz_range": (
                [round(min(nar_pre_t_peak_freqs_khz), 3), round(max(nar_pre_t_peak_freqs_khz), 3)]
                if nar_pre_t_peak_freqs_khz
                else None
            ),
        }
    if count_tmod_span is not None:
        out["unmasked_peaks_in_tmod_span"] = {
            "t_mod_75s_span": [count_tmod_span[0], count_tmod_span[1]],
            **tmod_span_counts,
        }
    return out


def detect_diskwrite_bursts(
    x: np.ndarray, sr: int, tf_f: np.ndarray, tf_db: np.ndarray, s0_samples: int
) -> list[dict[str, Any]]:
    """Detect clustered 1.5-3.5 kHz impulses and map their phase modulo 75.0 s raw files."""
    xc = apply_tf_equalization(x, sr, tf_f, tf_db, inverse=False)
    sos = butter(4, [1500.0, 3500.0], btype="bandpass", fs=sr, output="sos")
    y = sosfiltfilt(sos, xc)
    win = int(round(0.001 * sr))
    nb = len(y) // win
    e = np.sqrt(np.mean(y[: nb * win].reshape(nb, win) ** 2, axis=1))
    med = float(np.median(e)) + 1e-12
    mad = float(np.median(np.abs(e - med))) + 1e-12
    z = (e - med) / (1.4826 * mad)
    pks, _ = find_peaks(z, height=8.0, distance=15)

    clusters: list[list[float]] = []
    for pk in pks:
        t = float(pk) * 0.001
        if not clusters or t - clusters[-1][-1] > 0.6:
            clusters.append([t])
        else:
            clusters[-1].append(t)

    out = []
    s0_sec = float(s0_samples) / float(sr)
    for cl in clusters:
        if len(cl) >= 2:
            t_start = float(cl[0])
            t_end = float(cl[-1])
            icis_ms = [round((cl[i] - cl[i - 1]) * 1000.0, 1) for i in range(1, len(cl))]
            t_mod = (s0_sec + t_start) % 75.0
            in_mask = bool(t_mod <= 0.10 or (3.00 <= t_mod <= 3.75))
            out.append(
                {
                    "n_spikes": len(cl),
                    "t_slice_start_s": round(t_start, 3),
                    "t_slice_end_s": round(t_end, 3),
                    "t_mod_75s_start": round(t_mod, 3),
                    "t_mod_75s_end": round((s0_sec + t_end) % 75.0, 3),
                    "med_ici_ms": round(float(np.median(icis_ms)), 1),
                    "inside_boundary_mask": in_mask,
                }
            )
    return out


def summarize_boundary_burst_window(
    x: np.ndarray,
    sr: int,
    s0_samples: int,
    f_lo: float,
    f_hi: float,
    *,
    tf_f: np.ndarray | None = None,
    tf_db: np.ndarray | None = None,
    t_mod_lo: float = 3.00,
    t_mod_hi: float = 3.75,
) -> dict[str, Any]:
    """Summarize recorder-burst peaks falling in t mod 75.0 s in [t_mod_lo, t_mod_hi]."""
    sig = (
        apply_tf_equalization(x, sr, tf_f, tf_db, inverse=False)
        if tf_f is not None and tf_db is not None
        else x.astype(np.float64)
    )
    sos = butter(4, [f_lo, f_hi], btype="bandpass", fs=sr, output="sos")
    y = sosfiltfilt(sos, sig)
    win = int(round(0.001 * sr))
    nb = len(y) // win
    e = np.sqrt(np.mean(y[: nb * win].reshape(nb, win) ** 2, axis=1))
    med = float(np.median(e)) + 1e-12
    mad = float(np.median(np.abs(e - med))) + 1e-12
    z = (e - med) / (1.4826 * mad)
    pks, _ = find_peaks(z, height=8.0, distance=15)
    s0_sec = float(s0_samples) / float(sr)
    hits = [
        (float(pk) * 0.001, (s0_sec + float(pk) * 0.001) % 75.0, float(z[pk]))
        for pk in pks
        if t_mod_lo <= ((s0_sec + float(pk) * 0.001) % 75.0) <= t_mod_hi
    ]
    span_s = max(t_mod_hi - t_mod_lo, 1e-9)
    if not hits:
        return {"n_peaks": 0, "peaks_per_s": 0.0}
    return {
        "n_peaks": len(hits),
        "peaks_per_s": round(len(hits) / span_s, 2),
        "t_slice_start_s": round(hits[0][0], 3),
        "t_slice_end_s": round(hits[-1][0], 3),
        "t_mod_75s_start": round(hits[0][1], 3),
        "t_mod_75s_end": round(hits[-1][1], 3),
        "max_robust_z": round(max(h[2] for h in hits), 1),
    }


def ship_forensics(
    x_ship: np.ndarray,
    x_quiet: np.ndarray,
    sr: int,
    *,
    tf_ship_50hz_db: float,
    tf_quiet_50hz_db: float,
    cross_deployment_quiet_ref: bool = False,
) -> dict[str, Any]:
    """Compare 40-60 Hz ship PSD against quiet ambient reference + DEMON modulation peaks."""
    fq, pq = welch(x_quiet, fs=sr, nperseg=262144)
    fs_, ps = welch(x_ship, fs=sr, nperseg=262144)
    p50_q = 10.0 * math.log10(float(np.mean(pq[(fq >= 40.0) & (fq <= 60.0)])) + 1e-18)
    p50_s = 10.0 * math.log10(float(np.mean(ps[(fs_ >= 40.0) & (fs_ <= 60.0)])) + 1e-18)
    raw_delta = p50_s - p50_q
    tf_adj_delta = raw_delta + (tf_ship_50hz_db - tf_quiet_50hz_db)

    sos = butter(4, [2000.0, 12000.0], btype="bandpass", fs=sr, output="sos")
    y = sosfiltfilt(sos, x_ship.astype(np.float64))
    dec = sr // 100  # 100 Hz DEMON rate
    nb = len(y) // dec
    env = np.sqrt(np.mean(y[: nb * dec].reshape(nb, dec) ** 2, axis=1))
    env = env - np.mean(env)
    fd, pd = welch(env, fs=100.0, nperseg=min(1024, len(env)))
    m_d = (fd >= 1.0) & (fd <= 20.0)
    f_dm, p_dm = fd[m_d], pd[m_d]
    med_d = float(np.median(p_dm)) + 1e-18
    pks_d, _ = find_peaks(p_dm / med_d, height=4.0, distance=3)
    pks_d = sorted(pks_d, key=lambda k: float(p_dm[k]), reverse=True)[:5]
    demon_peaks = [
        {"freq_hz": round(float(f_dm[k]), 2), "ratio_over_med": round(float(p_dm[k] / med_d), 1)}
        for k in pks_d
    ]
    return {
        "cross_deployment_quiet_ref": cross_deployment_quiet_ref,
        "psd_40_60hz_quiet_raw_db": round(p50_q, 1),
        "psd_40_60hz_ship_raw_db": round(p50_s, 1),
        "psd_40_60hz_delta_raw_db": round(raw_delta, 1),
        "psd_40_60hz_delta_tf_50hz_adjusted_db": round(tf_adj_delta, 1),
        "demon_top_peaks_hz": demon_peaks,
    }


def make_synthetic_clicks(
    sr: int, n_samples: int, times_s: tuple[float, ...], freq_hz: float, amp: float
) -> np.ndarray:
    """Create synthetic broadband Gaussian-windowed clicks (2.68 kHz analytic / 2.625-2.750 kHz Hann-windowed -10 dB BW)."""
    sig = np.zeros(n_samples, dtype=np.float64)
    half = int(0.008 * sr)
    t = np.arange(-half, half, dtype=np.float64) / sr
    pulse = amp * np.exp(-0.5 * (t / 0.00018) ** 2) * np.sin(2.0 * math.pi * freq_hz * t)
    for t0 in times_s:
        idx = int(round(t0 * sr))
        sig[idx - half : idx + half] += pulse
    return sig


def scan_ltsa_file(path: Path) -> dict[str, Any]:
    """Scan a Triton v2/v3 100 Hz / 5 s LTSA, reporting skipped truncated records & spectral candidates."""
    buf = path.read_bytes()
    if buf[:4] != b"LTSA":
        raise ValueError(f"Not an LTSA file: {path.name}")
    ver = buf[4]
    if ver not in (2, 3):
        raise ValueError(f"Unsupported LTSA version {ver} in {path.name}")
    dir_start = struct.unpack("<I", buf[8:12])[0]
    nrftot = struct.unpack("<H", buf[32:34])[0]
    off = 64 if (ver == 2 and dir_start == 65) else dir_start
    rec_sz = 64

    times: list[datetime] = []
    cols: list[np.ndarray] = []
    skipped_times: list[datetime] = []
    n_valid = 0
    for i in range(nrftot):
        rec = buf[off + i * rec_sz : off + (i + 1) * rec_sz]
        yr, mo, dy, hr, mn, sc = struct.unpack("<BBBBBB", rec[:6])
        ticks = struct.unpack("<H", rec[6:8])[0]
        byteloc = struct.unpack("<I", rec[8:12])[0]
        nave = struct.unpack("<H", rec[12:14])[0]
        t0 = datetime(2000 + yr, mo, dy, hr, mn, sc) + timedelta(milliseconds=ticks)
        if nave == 0 or byteloc + nave * 1001 > len(buf):
            skipped_times.append(t0)
            continue
        n_valid += 1
        arr = np.frombuffer(buf, dtype=np.int8, count=nave * 1001, offset=byteloc).reshape(nave, 1001)
        for k in range(nave):
            times.append(t0 + timedelta(seconds=k * 5))
        cols.append(arr)

    if not cols:
        raise ValueError(f"No valid LTSA spectral records in {path.name}")
    spec = np.vstack(cols).astype(np.float32)
    n_min = len(times) // 12
    if n_min < 1:
        raise ValueError(f"LTSA shorter than 1 minute in {path.name}")
    s1 = spec[: n_min * 12].reshape(n_min, 12, 1001).mean(axis=1)
    b_sh = np.median(s1[:, 1:6], axis=1)
    b_sw1 = np.percentile(s1[:, 20:60], 25, axis=1)
    b_sw2 = np.percentile(s1[:, 60:120], 25, axis=1)
    b_hf = np.percentile(s1[:, 250:500], 25, axis=1)

    ex_sh = b_sh - median_filter(b_sh, size=361)
    ex_sw1 = b_sw1 - median_filter(b_sw1, size=361)
    ex_sw2 = b_sw2 - median_filter(b_sw2, size=361)
    ex_hf = b_hf - median_filter(b_hf, size=361)

    sw_ex = 0.5 * (ex_sw1 + ex_sw2)
    sw_score = uniform_filter1d(np.where((ex_sh < 2.5) & (ex_hf < 2.0), sw_ex, 0.0), size=5)
    sw_pks, _ = find_peaks(sw_score, height=1.5, distance=45)
    hf_score = uniform_filter1d(ex_hf, size=3)
    hf_pks, _ = find_peaks(hf_score, height=4.0, distance=30)

    return {
        "file": path.name,
        "span_valid_utc": f"{times[0].isoformat()} .. {times[-1].isoformat()}",
        "n_records_total": int(nrftot),
        "n_records_valid": n_valid,
        "n_records_skipped": len(skipped_times),
        "skipped_span_utc": (
            f"{skipped_times[0].isoformat()} .. {skipped_times[-1].isoformat()}"
            if skipped_times
            else None
        ),
        "n_complete_minutes": int(n_min),
        "remainder_s": int((len(times) % 12) * 5),
        "hours": round(n_min / 60.0, 2),
        "n_hf_spectral_candidates_ge4db": int(len(hf_pks)),
        "hf_max_db": round(float(hf_score.max()), 1),
        "n_sw_band_spectral_candidates_ge1_5db": int(len(sw_pks)),
        "sw_score_max_db": round(float(sw_score.max()), 2),
    }


def run_audit(
    data_dir: Path, sha256_path: Path, ltsa_sha256_path: Path | None = None
) -> dict[str, Any]:
    verified = verify_sha256_manifest(data_dir, sha256_path)
    geometry, geom_exact = audit_geometry(data_dir, verified)
    tfs = audit_transfer_functions(data_dir, verified)

    # Extra flip07-4w XWAV headers (first archived file Nov 16 + clean Dec file)
    xwav_headers: dict[str, Any] = {}
    for label, rel in EXTRA_HEADERS:
        meta = parse_flac_header(require_verified(data_dir, verified, rel).read_bytes())
        xwav_headers[label] = {
            "file": Path(rel).name,
            "harp": meta["harp"],
            "cadence": summarize_raw_file_cadence(meta["raw_files"]),
        }

    # 1. FLIP08 2008-11-13T15:37 (broadband ship/transient, all 4 HARPs clean 75.000 s, regime shift)
    w08_ship = load_aligned_stations(data_dir, verified, "f08_ship_1113_1537", nodes=NODES)
    sr08 = w08_ship["sr"]
    f08_ship_2_14 = correlate_station_pairs(
        w08_ship["signals"], sr08, PAIRS, 2000.0, 14000.0, mode="hilbert", include_top2=True
    )
    f08_ship_2_14_clip = correlate_station_pairs(
        w08_ship["signals"], sr08, PAIRS, 2000.0, 14000.0, mode="clipped_z", include_top2=True
    )
    f08_ship_lf_41 = envelope_xcorr(
        w08_ship["signals"]["1n"], w08_ship["signals"]["4w"], sr08, 100.0, 800.0, mode="clipped_z"
    )
    clos_08_hf = cyclic_closures_ms({k: v["lag_s"] for k, v in f08_ship_2_14.items()})
    clos_08_clip = cyclic_closures_ms({k: v["lag_s"] for k, v in f08_ship_2_14_clip.items()})
    clip_alt = {k: v["lag_s"] for k, v in f08_ship_2_14_clip.items()}
    clip_alt["3s-2e"] = f08_ship_2_14_clip["3s-2e"]["top2"][1]["lag_s"]
    clos_08_clip_alt = cyclic_closures_ms(clip_alt)

    # Chosen 10.0 s analysis split: [0, 10 s] early regime vs [10 s, end] sustained late regime
    f08_early_2_14_hilb = correlate_station_pairs(
        w08_ship["signals"], sr08, PAIRS, 2000.0, 14000.0, mode="hilbert", start_s=0.0, end_s=10.0
    )
    f08_early_2_14_clip = correlate_station_pairs(
        w08_ship["signals"], sr08, PAIRS, 2000.0, 14000.0, mode="clipped_z", start_s=0.0, end_s=10.0
    )
    f08_early_14_30_hilb = correlate_station_pairs(
        w08_ship["signals"], sr08, PAIRS, 14000.0, 30000.0, mode="hilbert", start_s=0.0, end_s=10.0
    )
    f08_early_14_30_clip = correlate_station_pairs(
        w08_ship["signals"], sr08, PAIRS, 14000.0, 30000.0, mode="clipped_z", start_s=0.0, end_s=10.0
    )
    f08_early_lf_clip = correlate_station_pairs(
        w08_ship["signals"], sr08, PAIRS, 100.0, 800.0, mode="clipped_z", start_s=0.0, end_s=10.0
    )
    clos_08_early_hilb = cyclic_closures_ms({k: v["lag_s"] for k, v in f08_early_2_14_hilb.items()})
    clos_08_early_clip = cyclic_closures_ms({k: v["lag_s"] for k, v in f08_early_2_14_clip.items()})
    clos_08_early_14_30_hilb = cyclic_closures_ms({k: v["lag_s"] for k, v in f08_early_14_30_hilb.items()})
    clos_08_early_14_30_clip = cyclic_closures_ms({k: v["lag_s"] for k, v in f08_early_14_30_clip.items()})

    f08_late_2_14_hilb = correlate_station_pairs(
        w08_ship["signals"], sr08, PAIRS, 2000.0, 14000.0, mode="hilbert", start_s=10.0, end_s=None
    )
    f08_late_2_14_clip = correlate_station_pairs(
        w08_ship["signals"], sr08, PAIRS, 2000.0, 14000.0, mode="clipped_z", start_s=10.0, end_s=None
    )
    f08_late_2_14_hilb_ml4 = correlate_station_pairs(
        w08_ship["signals"], sr08, PAIRS, 2000.0, 14000.0, mode="hilbert", max_lag_s=4.0, start_s=10.0, end_s=None
    )
    f08_late_14_30_hilb = correlate_station_pairs(
        w08_ship["signals"], sr08, PAIRS, 14000.0, 30000.0, mode="hilbert", start_s=10.0, end_s=None
    )
    f08_late_14_30_clip = correlate_station_pairs(
        w08_ship["signals"], sr08, PAIRS, 14000.0, 30000.0, mode="clipped_z", start_s=10.0, end_s=None
    )
    f08_late_lf_clip = correlate_station_pairs(
        w08_ship["signals"], sr08, PAIRS, 100.0, 800.0, mode="clipped_z", start_s=10.0, end_s=None
    )
    f08_late_t2_hilb = correlate_station_pairs(
        w08_ship["signals"], sr08, PAIRS, 2000.0, 14000.0, mode="hilbert", start_s=10.0, end_s=20.0
    )
    f08_late_t3_hilb = correlate_station_pairs(
        w08_ship["signals"], sr08, PAIRS, 2000.0, 14000.0, mode="hilbert", start_s=20.0, end_s=None
    )
    clos_08_late_hilb = cyclic_closures_ms({k: v["lag_s"] for k, v in f08_late_2_14_hilb.items()})
    clos_08_late_clip = cyclic_closures_ms({k: v["lag_s"] for k, v in f08_late_2_14_clip.items()})
    clos_08_late_14_30_hilb = cyclic_closures_ms({k: v["lag_s"] for k, v in f08_late_14_30_hilb.items()})
    clos_08_late_14_30_clip = cyclic_closures_ms({k: v["lag_s"] for k, v in f08_late_14_30_clip.items()})

    # 5 s transition-localization windows showing 10 s is an analysis split, not a sharp transition instant
    f08_transition_5s: dict[str, Any] = {}
    for w_lbl, t_a, t_b in (("0_5s", 0.0, 5.0), ("5_10s", 5.0, 10.0), ("8_13s", 8.0, 13.0)):
        wh = correlate_station_pairs(
            w08_ship["signals"], sr08, PAIRS, 2000.0, 14000.0, mode="hilbert", start_s=t_a, end_s=t_b
        )
        wc = correlate_station_pairs(
            w08_ship["signals"], sr08, PAIRS, 2000.0, 14000.0, mode="clipped_z", start_s=t_a, end_s=t_b
        )
        f08_transition_5s[w_lbl] = {
            "span_s": [t_a, t_b],
            "hilbert_lags_s": {k: v["lag_s"] for k, v in wh.items()},
            "hilbert_closures_ms": cyclic_closures_ms({k: v["lag_s"] for k, v in wh.items()}),
            "clipped_z_lags_s": {k: v["lag_s"] for k, v in wc.items()},
            "clipped_z_closures_ms": cyclic_closures_ms({k: v["lag_s"] for k, v in wc.items()}),
        }

    d08_14_exact = geom_exact["flip08"]["dist3d_m"]["1n-4w"]
    viol_08_1113_early_41 = speed_violations(f08_early_2_14_hilb["4w-1n"]["lag_s"], d08_14_exact)
    viol_08_1113_late_all = {
        f"{b}-{a}": speed_violations(
            f08_late_2_14_hilb[f"{b}-{a}"]["lag_s"],
            geom_exact["flip08"]["dist3d_m"][f"{a}-{b}"],
        )
        for a, b in PAIRS
    }
    f08_early_max_clos_hilb = max(abs(v) for v in clos_08_early_hilb.values())
    f08_late_max_clos_hilb = max(abs(v) for v in clos_08_late_hilb.values())
    f08_n_late_viol_1475 = sum(1 for v in viol_08_1113_late_all.values() if v["1475"]["excess_ms"] > 0.0)
    f08_early_late_differ = any(
        abs(f08_early_2_14_hilb[k]["lag_s"] - f08_late_2_14_hilb[k]["lag_s"]) > 0.05
        for k in f08_early_2_14_hilb
    )
    if not (
        f08_early_late_differ
        and f08_early_max_clos_hilb <= 1.0
        and f08_late_max_clos_hilb <= 1.0
        and viol_08_1113_early_41["1475"]["excess_ms"] > 0.0
        and f08_n_late_viol_1475 >= 1
    ):
        raise RuntimeError("FLIP08 2008-11-13 two-regime invariant failed")
    f08_status = "two_regime_window_both_close_within_1ms_2_14khz_hilbert_and_exceed_sound_speed"

    # 2. FLIP08 2008-11-24T13:18 (non-closing ambiguous 2-14 kHz peak + 100-800 Hz recorder bursts + 25-60 kHz xcorr)
    w08_bio = load_aligned_stations(data_dir, verified, "f08_bio_1124_1318", nodes=NODES, dur_cap_s=28.0)
    f08_bio_2_14 = {
        f"{b}-{a}": envelope_xcorr(
            w08_bio["signals"][a], w08_bio["signals"][b], w08_bio["sr"], 2000.0, 14000.0, mode="clipped_z"
        )
        for a, b in PAIRS
    }
    clos_08_1124 = cyclic_closures_ms({k: v["lag_s"] for k, v in f08_bio_2_14.items()})
    f08_bio_lf_all = correlate_station_pairs(
        w08_bio["signals"], w08_bio["sr"], PAIRS, 100.0, 800.0, mode="clipped_z"
    )
    clos_08_1124_lf = cyclic_closures_ms({k: v["lag_s"] for k, v in f08_bio_lf_all.items()})
    f08_bio_raw_file_starts = {
        nd: active_raw_file_at_sample(
            w08_bio["slices"][nd]["raw_files"],
            w08_bio["sr"],
            w08_bio["slices"][nd]["s0"] + w08_bio["offsets"][nd],
        )
        for nd in NODES
    }
    # Stability & counter-checks on Nov 24 4w-3s
    s3_24, s4_24, sr_24 = w08_bio["signals"]["3s"], w08_bio["signals"]["4w"], w08_bio["sr"]
    n_third = len(s3_24) // 3
    thirds_43 = [
        envelope_xcorr(
            s3_24[k * n_third : (k + 1) * n_third],
            s4_24[k * n_third : (k + 1) * n_third],
            sr_24,
            2000.0,
            14000.0,
            mode="clipped_z",
        )
        for k in range(3)
    ]
    lf_43_24 = f08_bio_lf_all["4w-3s"]
    da_43 = compute_envelope_series(s3_24, sr_24, 2000.0, 14000.0, mode="clipped_z")
    db_43 = compute_envelope_series(s4_24, sr_24, 2000.0, 14000.0, mode="clipped_z")
    lag_bins_43 = int(round(f08_bio_2_14["4w-3s"]["lag_s"] * 1000.0))
    prod_43 = da_43[:-lag_bins_43] * db_43[lag_bins_43:]
    sec_sums_43 = np.array([prod_43[i * 1000 : (i + 1) * 1000].sum() for i in range(len(prod_43) // 1000)])
    top2_share_43 = float(np.sort(sec_sums_43)[-2:].sum() / (prod_43.sum() + 1e-18))

    # 100-800 Hz 4w-3s burst-masking ablation (early [0,0.1]+[3.0,3.75] and late [25.9,27.1] raw-file-phase bursts)
    da_lf_43 = compute_envelope_series(s3_24, sr_24, 100.0, 800.0, mode="clipped_z")
    db_lf_43 = compute_envelope_series(s4_24, sr_24, 100.0, 800.0, mode="clipped_z")
    s0_3_24 = (w08_bio["slices"]["3s"]["s0"] + w08_bio["offsets"]["3s"]) / sr_24
    s0_4_24 = (w08_bio["slices"]["4w"]["s0"] + w08_bio["offsets"]["4w"]) / sr_24
    tm3_24 = (s0_3_24 + np.arange(len(da_lf_43)) * 0.001) % 75.0
    tm4_24 = (s0_4_24 + np.arange(len(db_lf_43)) * 0.001) % 75.0
    prod_lf_1s = da_lf_43[:-1000] * db_lf_43[1000:]
    tot_lf_dot = float(np.sum(prod_lf_1s)) + 1e-18
    f08_bio_lf_ablation: dict[str, Any] = {}
    for ab_name, wins in (
        ("unmasked", []),
        ("mask_0_0_1_and_3_0_3_75s", [(0.0, 0.10), (3.00, 3.75)]),
        ("mask_0_0_1_3_0_3_75_and_25_9_27_1s", [(0.0, 0.10), (3.00, 3.75), (25.90, 27.10)]),
    ):
        m3 = np.zeros(len(tm3_24), dtype=bool)
        m4 = np.zeros(len(tm4_24), dtype=bool)
        for lo, hi in wins:
            m3 |= (tm3_24 >= lo) & (tm3_24 <= hi)
            m4 |= (tm4_24 >= lo) & (tm4_24 <= hi)
        xc_ab = xcorr_from_envelopes(
            np.where(m3, 0.0, da_lf_43), np.where(m4, 0.0, db_lf_43), 1000.0, max_lag_s=2.5
        )
        share_ab = float(np.sum(prod_lf_1s[m3[:-1000] | m4[1000:]]) / tot_lf_dot) if wins else 0.0
        f08_bio_lf_ablation[ab_name] = {
            "masked_t_mod_75s_windows": [[lo, hi] for lo, hi in wins],
            "lag_1_000s_dot_product_share_pct": round(100.0 * share_ab, 2),
            "lag_s": xc_ab["lag_s"],
            "r": xc_ab["r"],
            "z": xc_ab["z"],
        }
    if not all(abs(v) > 5.0 for v in clos_08_1124.values()):
        raise RuntimeError(f"FLIP08 2008-11-24 closure gate unexpectedly passed: {clos_08_1124}")
    f08_bio_status = "ambiguous_non_closing_peak_fails_all_4_closures"

    # 3. FLIP07 2007-11-22T18:49 (clean 3-station 1n/2e/3s alignment; 4w excluded due to internal rf[11] jump!)
    sl_07_1122_4w = load_slice(data_dir, verified, "f07_ship_1122_1849_4w")
    w07_ship = load_aligned_stations(
        data_dir, verified, "f07_ship_1122_1849", nodes=("1n", "2e", "3s")
    )
    sr07 = w07_ship["sr"]
    # Record where 4w's internal jump would have landed relative to aligned t0
    off_4w_1122 = int(round((w07_ship["t0"] - sl_07_1122_4w["utc0"]).total_seconds() * sl_07_1122_4w["sr"]))
    jumps_4w_aligned = find_internal_raw_file_jumps(
        sl_07_1122_4w["raw_files"],
        sl_07_1122_4w["sr"],
        sl_07_1122_4w["s0"] + off_4w_1122,
        sl_07_1122_4w["s1"],
    )
    f07_ship_2_14 = correlate_station_pairs(
        w07_ship["signals"], sr07, PAIRS_3, 2000.0, 14000.0, mode="clipped_z"
    )
    f07_ship_2_14_hilb = correlate_station_pairs(
        w07_ship["signals"], sr07, PAIRS_3, 2000.0, 14000.0, mode="hilbert"
    )
    f07_ship_14_30_clip = correlate_station_pairs(
        w07_ship["signals"], sr07, PAIRS_3, 14000.0, 30000.0, mode="clipped_z"
    )
    f07_ship_14_30_hilb_12 = envelope_xcorr(
        w07_ship["signals"]["1n"], w07_ship["signals"]["2e"], sr07, 14000.0, 30000.0, mode="hilbert"
    )
    f07_ship_100_800_clip = correlate_station_pairs(
        w07_ship["signals"], sr07, PAIRS_3, 100.0, 800.0, mode="clipped_z"
    )
    f07_ship_100_800_hilb_12 = envelope_xcorr(
        w07_ship["signals"]["1n"], w07_ship["signals"]["2e"], sr07, 100.0, 800.0, mode="hilbert"
    )
    f07_ship_100_800_rms_12 = envelope_xcorr(
        w07_ship["signals"]["1n"], w07_ship["signals"]["2e"], sr07, 100.0, 800.0, mode="unclipped_rms"
    )
    # Check 3-third stability on clean 1n-2e in 2-14 kHz and 14-30 kHz (full {lag_s, r, z}),
    # plus 3rd-third 3-station 2-14 kHz closure and exact [20, 30 s] 14-30 kHz sensitivity.
    n_t07 = len(w07_ship["signals"]["1n"]) // 3
    thirds_07_12_2_14 = []
    thirds_07_12_14_30 = []
    for k in range(3):
        xc_2_14 = envelope_xcorr(
            w07_ship["signals"]["1n"][k * n_t07 : (k + 1) * n_t07],
            w07_ship["signals"]["2e"][k * n_t07 : (k + 1) * n_t07],
            sr07,
            2000.0,
            14000.0,
            mode="clipped_z",
        )
        xc_14_30 = envelope_xcorr(
            w07_ship["signals"]["1n"][k * n_t07 : (k + 1) * n_t07],
            w07_ship["signals"]["2e"][k * n_t07 : (k + 1) * n_t07],
            sr07,
            14000.0,
            30000.0,
            mode="clipped_z",
        )
        thirds_07_12_2_14.append({"lag_s": xc_2_14["lag_s"], "r": xc_2_14["r"], "z": xc_2_14["z"]})
        thirds_07_12_14_30.append({"lag_s": xc_14_30["lag_s"], "r": xc_14_30["r"], "z": xc_14_30["z"]})
    third3_sigs = {nd: w07_ship["signals"][nd][2 * n_t07 : 3 * n_t07] for nd in ("1n", "2e", "3s")}
    f07_t3_2_14 = correlate_station_pairs(third3_sigs, sr07, PAIRS_3, 2000.0, 14000.0, mode="clipped_z")
    clos_07_t3_2_14 = (
        round(
            (f07_t3_2_14["2e-1n"]["lag_s"] + f07_t3_2_14["3s-2e"]["lag_s"] - f07_t3_2_14["3s-1n"]["lag_s"])
            * 1000.0,
            2,
        )
        + 0.0
    )
    i20, i30 = 20 * sr07, 30 * sr07
    f07_exact_20_30_14_30 = {
        m_name: {
            k_f: v_f
            for k_f, v_f in envelope_xcorr(
                w07_ship["signals"]["1n"][i20:i30],
                w07_ship["signals"]["2e"][i20:i30],
                sr07,
                14000.0,
                30000.0,
                mode=m_name,
            ).items()
            if k_f in ("lag_s", "r", "z")
        }
        for m_name in ("clipped_z", "hilbert", "unclipped_rms")
    }

    d07_12_exact = geom_exact["flip07"]["dist3d_m"]["1n-2e"]
    d07_12_wig_exact = geom_exact["flip07_wiggins_dist3d_m"]["1n-2e"]
    viol_07_1122 = speed_violations(f07_ship_2_14["2e-1n"]["lag_s"], d07_12_exact)
    viol_07_1122_wig = speed_violations(f07_ship_2_14["2e-1n"]["lag_s"], d07_12_wig_exact)
    clos_07_1122_123 = (
        round(
            (f07_ship_2_14["2e-1n"]["lag_s"] + f07_ship_2_14["3s-2e"]["lag_s"] - f07_ship_2_14["3s-1n"]["lag_s"])
            * 1000.0,
            2,
        )
        + 0.0
    )
    clos_07_1122_123_hilb = (
        round(
            (
                f07_ship_2_14_hilb["2e-1n"]["lag_s"]
                + f07_ship_2_14_hilb["3s-2e"]["lag_s"]
                - f07_ship_2_14_hilb["3s-1n"]["lag_s"]
            )
            * 1000.0,
            2,
        )
        + 0.0
    )
    clos_07_1122_123_14_30 = (
        round(
            (
                f07_ship_14_30_clip["2e-1n"]["lag_s"]
                + f07_ship_14_30_clip["3s-2e"]["lag_s"]
                - f07_ship_14_30_clip["3s-1n"]["lag_s"]
            )
            * 1000.0,
            2,
        )
        + 0.0
    )
    clos_07_1122_123_100_800 = (
        round(
            (
                f07_ship_100_800_clip["2e-1n"]["lag_s"]
                + f07_ship_100_800_clip["3s-2e"]["lag_s"]
                - f07_ship_100_800_clip["3s-1n"]["lag_s"]
            )
            * 1000.0,
            2,
        )
        + 0.0
    )
    if not (
        abs(clos_07_1122_123) <= 5.0
        and f07_ship_14_30_clip["2e-1n"]["lag_s"] == f07_ship_2_14["2e-1n"]["lag_s"]
        and viol_07_1122["1475"]["excess_ms"] > 0.0
        and len(jumps_4w_aligned) > 0
    ):
        raise RuntimeError("FLIP07 2007-11-22 3-station benchmark invariant failed")
    f07_status = "2_14khz_clipped_z_closed_and_14_30khz_2e_1n_matched_violation_4w_excluded"

    # 4. FLIP07 2007-11-21T21:49 (12 kHz echosounder: all 7 pings + 6-ping sensitivity + bounce cal models)
    w07_echo = load_aligned_stations(data_dir, verified, "f07_echo_1121_2149", nodes=NODES)
    echo_res_7, echo_exact_7 = extract_12khz_echo_direct_and_bounce(w07_echo["signals"], w07_echo["sr"], n_pings=7)
    echo_res_6, echo_exact_6 = extract_12khz_echo_direct_and_bounce(w07_echo["signals"], w07_echo["sr"], n_pings=6)
    d07_14_exact = geom_exact["flip07"]["dist3d_m"]["1n-4w"]
    viol_07_echo_14 = speed_violations(echo_exact_7["direct_tdoas_vs_1n"]["4w-1n"], d07_14_exact)
    obs_nov21_12 = echo_exact_7["direct_tdoas_vs_1n"]["2e-1n"]
    obs_nov22_12 = f07_ship_2_14["2e-1n"]["lag_s"]
    joint_dt_2e_1n_bounds = {
        str(int(c)): {
            "lo_s": round(obs_nov21_12 - d07_12_exact / c, 4),
            "hi_s": round(obs_nov22_12 + d07_12_exact / c, 4),
            "width_ms": round(((obs_nov22_12 + d07_12_exact / c) - (obs_nov21_12 - d07_12_exact / c)) * 1000.0, 1),
        }
        for c in SOUND_SPEEDS
    }
    joint_dt_2e_1n_wiggins = {
        str(int(c)): {
            "lo_s": round(obs_nov21_12 - d07_12_wig_exact / c, 4),
            "hi_s": round(obs_nov22_12 + d07_12_wig_exact / c, 4),
            "width_ms": round(((obs_nov22_12 + d07_12_wig_exact / c) - (obs_nov21_12 - d07_12_wig_exact / c)) * 1000.0, 1),
        }
        for c in SOUND_SPEEDS
    }
    mean_bot_f07 = float(np.mean(geom_exact["flip07"]["bot_z_abs"]))
    bounce_cal = {
        "per_station_bottom_7pings": solve_bounce_selfcal(geom_exact["flip07"], echo_exact_7, obs_nov22_12),
        "per_station_bottom_6pings": solve_bounce_selfcal(geom_exact["flip07"], echo_exact_6, obs_nov22_12),
        "single_flat_bottom_7pings": solve_bounce_selfcal(
            geom_exact["flip07"], echo_exact_7, obs_nov22_12, single_flat_bottom_m=mean_bot_f07
        ),
    }

    # 5. 25-60 kHz cross-correlation across 1.4-2.0 km spacing (FLIP07 + FLIP08) + 60-shift chance null
    w07_bio = load_aligned_stations(data_dir, verified, "f07_bio_1121_1136", nodes=NODES, dur_cap_s=30.0)

    # Record embedded XWAV header cadences for all 5 windows (including excluded 4w on Nov 22)
    for label, win_obj in (
        ("f08_ship_1113_1537", w08_ship),
        ("f08_bio_1124_1318", w08_bio),
        ("f07_echo_1121_2149", w07_echo),
        ("f07_bio_1121_1136", w07_bio),
    ):
        xwav_headers[label] = {
            nd: {
                "firmware": win_obj["slices"][nd]["harp"].get("firmware"),
                "n_backward_jumps": win_obj["slices"][nd]["cadence"]["n_backward_jumps"],
                "backward_jump_indices": win_obj["slices"][nd]["cadence"]["backward_jump_indices"],
                "min_dt_s": win_obj["slices"][nd]["cadence"]["min_dt_s"],
                "max_dt_s": win_obj["slices"][nd]["cadence"]["max_dt_s"],
                "internal_slice_jumps": win_obj["slices"][nd]["internal_jumps"],
            }
            for nd in NODES
        }
    xwav_headers["f07_ship_1122_1849"] = {
        nd: {
            "firmware": (sl_07_1122_4w if nd == "4w" else w07_ship["slices"][nd])["harp"].get("firmware"),
            "n_backward_jumps": (sl_07_1122_4w if nd == "4w" else w07_ship["slices"][nd])["cadence"]["n_backward_jumps"],
            "backward_jump_indices": (sl_07_1122_4w if nd == "4w" else w07_ship["slices"][nd])["cadence"]["backward_jump_indices"],
            "min_dt_s": (sl_07_1122_4w if nd == "4w" else w07_ship["slices"][nd])["cadence"]["min_dt_s"],
            "max_dt_s": (sl_07_1122_4w if nd == "4w" else w07_ship["slices"][nd])["cadence"]["max_dt_s"],
            "internal_slice_jumps": (sl_07_1122_4w if nd == "4w" else w07_ship["slices"][nd])["internal_jumps"],
        }
        for nd in NODES
    }

    hf_xcorr_2km: dict[str, Any] = {}
    for label, win_obj in (("flip07_20071121_1136", w07_bio), ("flip08_20081124_1318", w08_bio)):
        sr = win_obj["sr"]
        sos_hf = butter(4, [25000.0, 60000.0], btype="bandpass", fs=sr, output="sos")
        click_counts = {}
        spacing_sens_1n = {}
        envs_hf = {}
        for nd in NODES:
            y = sosfiltfilt(sos_hf, win_obj["signals"][nd].astype(np.float64))
            e = np.sqrt(np.mean(y[: (len(y) // 200) * 200].reshape(-1, 200) ** 2, axis=1))
            z = (e - np.median(e)) / (1.4826 * np.median(np.abs(e - np.median(e))) + 1e-12)
            pks, _ = find_peaks(z, height=12.0, distance=20)
            click_counts[nd] = int(len(pks))
            if nd == "1n":
                for dist_ms in (10, 20, 40):
                    p_d, _ = find_peaks(z, height=12.0, distance=dist_ms)
                    spacing_sens_1n[f"{dist_ms}ms"] = int(len(p_d))
            zc = np.clip(z, 0.0, 30.0)
            envs_hf[nd] = zc - np.mean(zc)

        pair_xc = {}
        pair_null = {}
        pairs_above_p95 = []
        r_exact_vals: list[float] = []
        for a, b in PAIRS:
            k = f"{b}-{a}"
            xc, xc_exact = xcorr_from_envelopes(
                envs_hf[a], envs_hf[b], sr / 200.0, max_lag_s=2.5, return_exact=True
            )
            pair_xc[k] = {"lag_s": xc["lag_s"], "r": xc["r"]}
            r_exact_vals.append(xc_exact["r"])
            null_d, null_exact = circular_shift_null_max_r(
                envs_hf[a], envs_hf[b], sr / 200.0, max_lag_s=2.5, n_shifts=60, return_exact=True
            )
            pair_null[k] = null_d
            if xc_exact["r"] > null_exact["p95_r"]:
                pairs_above_p95.append(k)
        hf_xcorr_2km[label] = {
            "dur_s": round(win_obj["dur_s"], 2),
            "clicks_25_60khz_z12_dist20ms": click_counts,
            "clicks_1n_distance_sensitivity": spacing_sens_1n,
            "pair_xcorr": pair_xc,
            "circular_shift_null_60": pair_null,
            "n_pairs_above_p95": len(pairs_above_p95),
            "pairs_above_p95": pairs_above_p95,
            "max_pair_r": round(max(r_exact_vals), 4),
            "min_pair_r": round(min(r_exact_vals), 4),
            "cyclic_closures": cyclic_closures_ms({k: v["lag_s"] for k, v in pair_xc.items()}),
        }

    # 6. Disk-write 75.0 s bursts, ship forensics, synthetic pipeline check & pinned 1n SW audit
    sl_quiet = load_slice(data_dir, verified, "f07_quiet_1123_1602_1n")
    sl_diskw = load_slice(data_dir, verified, "f07_diskw_1125_0404_1n")
    tf07_f, tf07_db = load_tf_table(require_verified(data_dir, verified, TF_FILES["flip07"]["1n"]))
    tf08_f, tf08_db = load_tf_table(require_verified(data_dir, verified, TF_FILES["flip08"]["1n"]))

    f08_bio_diskwrite: dict[str, Any] = {}
    for nd in NODES:
        a_s0 = w08_bio["slices"][nd]["s0"] + w08_bio["offsets"][nd]
        tf_nd_f, tf_nd_db = load_tf_table(require_verified(data_dir, verified, TF_FILES["flip08"][nd]))
        f08_bio_diskwrite[nd] = {
            **f08_bio_raw_file_starts[nd],
            "firmware": w08_bio["slices"][nd]["harp"].get("firmware"),
            "band_1_5_3_5khz_tf_eq_3_0_3_75s": summarize_boundary_burst_window(
                w08_bio["signals"][nd],
                w08_bio["sr"],
                a_s0,
                1500.0,
                3500.0,
                tf_f=tf_nd_f,
                tf_db=tf_nd_db,
            ),
            "band_100_800hz_raw_3_0_3_75s": summarize_boundary_burst_window(
                w08_bio["signals"][nd],
                w08_bio["sr"],
                a_s0,
                100.0,
                800.0,
            ),
            "band_100_800hz_raw_25_9_26_2s": summarize_boundary_burst_window(
                w08_bio["signals"][nd],
                w08_bio["sr"],
                a_s0,
                100.0,
                800.0,
                t_mod_lo=25.90,
                t_mod_hi=26.20,
            ),
            "band_100_800hz_raw_26_85_27_15s": summarize_boundary_burst_window(
                w08_bio["signals"][nd],
                w08_bio["sr"],
                a_s0,
                100.0,
                800.0,
                t_mod_lo=26.85,
                t_mod_hi=27.15,
            ),
            "band_100_800hz_raw_control_5_0_25_0s": summarize_boundary_burst_window(
                w08_bio["signals"][nd],
                w08_bio["sr"],
                a_s0,
                100.0,
                800.0,
                t_mod_lo=5.00,
                t_mod_hi=25.00,
            ),
        }

    f08_ship_late_burst_check: dict[str, Any] = {}
    for nd in NODES:
        a_s0_ship = w08_ship["slices"][nd]["s0"] + w08_ship["offsets"][nd]
        f08_ship_late_burst_check[nd] = {
            **active_raw_file_at_sample(w08_ship["slices"][nd]["raw_files"], w08_ship["sr"], a_s0_ship),
            "band_100_800hz_raw_25_8_27_3s": summarize_boundary_burst_window(
                w08_ship["signals"][nd],
                w08_ship["sr"],
                a_s0_ship,
                100.0,
                800.0,
                t_mod_lo=25.80,
                t_mod_hi=27.30,
            ),
        }

    diskwrite_audit = {
        "flip07_20071123_1602_rf0": detect_diskwrite_bursts(
            sl_quiet["x"], sl_quiet["sr"], tf07_f, tf07_db, sl_quiet["s0"]
        ),
        "flip07_20071125_0404_rf_boundary": detect_diskwrite_bursts(
            sl_diskw["x"], sl_diskw["sr"], tf07_f, tf07_db, sl_diskw["s0"]
        ),
        "flip08_20081124_1318_all4_v2_00q": f08_bio_diskwrite,
        "flip08_20081113_1537_all4_25_8_27_3s_check": f08_ship_late_burst_check,
    }

    tf07_50 = float(np.interp(50.0, tf07_f, tf07_db))
    tf08_50 = float(np.interp(50.0, tf08_f, tf08_db))
    ship_audit = {
        "flip07_20071122_1849_vs_f07_quiet": ship_forensics(
            w07_ship["signals"]["1n"],
            sl_quiet["x"],
            sl_quiet["sr"],
            tf_ship_50hz_db=tf07_50,
            tf_quiet_50hz_db=tf07_50,
            cross_deployment_quiet_ref=False,
        ),
        "flip08_20081113_1537_vs_f07_quiet": ship_forensics(
            w08_ship["signals"]["1n"],
            sl_quiet["x"],
            sl_quiet["sr"],
            tf_ship_50hz_db=tf08_50,
            tf_quiet_50hz_db=tf07_50,
            cross_deployment_quiet_ref=True,
        ),
    }

    # Synthetic equalization-pipeline sanity check in real quiet FLIP07 background (t = 10..15 s).
    # Technical pipeline check only, not biological recall calibration.
    sr_q = sl_quiet["sr"]
    bg = sl_quiet["x"][10 * sr_q : 15 * sr_q].copy()
    pipeline_cases = {}
    for lbl, freq_hz, amp in (
        ("plan_3_2khz_amp0_020", 3200.0, 0.020),
        ("plan_3_2khz_amp0_010_low_amp", 3200.0, 0.010),
        ("4_0khz_amp0_020", 4000.0, 0.020),
        ("4_0khz_amp0_010_low_amp", 4000.0, 0.010),
        ("8_0khz_amp0_040_high_amp", 8000.0, 0.040),
    ):
        synth_eq = make_synthetic_clicks(sr_q, len(bg), (1.0, 1.6, 2.2, 2.8), freq_hz, amp)
        synth_raw = bg + apply_tf_equalization(synth_eq, sr_q, tf07_f, tf07_db, inverse=True)
        pipeline_cases[lbl] = {
            "freq_hz": freq_hz,
            "amp": amp,
            "planted_clicks": 4,
            "with_tf_equalization": detect_sw_clicks_calibrated(synth_raw, sr_q, tf07_f, tf07_db, equalize=True),
            "without_tf_equalization": detect_sw_clicks_calibrated(synth_raw, sr_q, tf07_f, tf07_db, equalize=False),
        }

    # Calibrated click audit across all 7 pinned 1n windows (total duration tracked explicitly)
    pinned_sw_windows = {
        "f07_quiet_1123_1602_1n": detect_sw_clicks_calibrated(
            sl_quiet["x"], sl_quiet["sr"], tf07_f, tf07_db, equalize=True, s0_samples=sl_quiet["s0"], mask_diskwrite_boundary=True
        ),
        "f07_diskw_1125_0404_1n": detect_sw_clicks_calibrated(
            sl_diskw["x"], sl_diskw["sr"], tf07_f, tf07_db, equalize=True, s0_samples=sl_diskw["s0"], mask_diskwrite_boundary=True
        ),
        "f07_bio_1121_1136_1n": detect_sw_clicks_calibrated(
            w07_bio["signals"]["1n"], w07_bio["sr"], tf07_f, tf07_db, equalize=True,
            s0_samples=w07_bio["slices"]["1n"]["s0"] + w07_bio["offsets"]["1n"], mask_diskwrite_boundary=True
        ),
        "f07_echo_1121_2149_1n": detect_sw_clicks_calibrated(
            w07_echo["signals"]["1n"], w07_echo["sr"], tf07_f, tf07_db, equalize=True,
            s0_samples=w07_echo["slices"]["1n"]["s0"] + w07_echo["offsets"]["1n"], mask_diskwrite_boundary=True,
            pre_t_s=echo_exact_7["ping1_threshold_crossing_s"]["1n"],
        ),
        "f07_ship_1122_1849_1n": detect_sw_clicks_calibrated(
            w07_ship["signals"]["1n"], w07_ship["sr"], tf07_f, tf07_db, equalize=True,
            s0_samples=w07_ship["slices"]["1n"]["s0"] + w07_ship["offsets"]["1n"], mask_diskwrite_boundary=True
        ),
        "f08_bio_1124_1318_1n": detect_sw_clicks_calibrated(
            w08_bio["signals"]["1n"], w08_bio["sr"], tf08_f, tf08_db, equalize=True,
            s0_samples=w08_bio["slices"]["1n"]["s0"] + w08_bio["offsets"]["1n"], mask_diskwrite_boundary=True,
            count_tmod_span=(25.90, 27.10),
        ),
        "f08_ship_1113_1537_1n": detect_sw_clicks_calibrated(
            w08_ship["signals"]["1n"], w08_ship["sr"], tf08_f, tf08_db, equalize=True,
            s0_samples=w08_ship["slices"]["1n"]["s0"] + w08_ship["offsets"]["1n"], mask_diskwrite_boundary=True
        ),
    }
    total_pinned_1n_s = round(
        sum(
            [
                sl_quiet["dur_s"],
                sl_diskw["dur_s"],
                w07_bio["dur_s"],
                w07_echo["dur_s"],
                w07_ship["dur_s"],
                w08_bio["dur_s"],
                w08_ship["dur_s"],
            ]
        ),
        2,
    )

    n_full_match_early = sum(
        1
        for k in f08_ship_2_14
        if abs(f08_ship_2_14[k]["lag_s"] - f08_early_2_14_hilb[k]["lag_s"]) <= 0.002
    )
    max_clos_5_10 = max(abs(v) for v in f08_transition_5s["5_10s"]["hilbert_closures_ms"].values())
    max_clos_8_13 = max(abs(v) for v in f08_transition_5s["8_13s"]["hilbert_closures_ms"].values())
    dt_3s_vs_4w_s = (
        datetime.fromisoformat(f08_bio_raw_file_starts["4w"]["rf_t0_utc"])
        - datetime.fromisoformat(f08_bio_raw_file_starts["3s"]["rf_t0_utc"])
    ).total_seconds()
    max_non3s_lf_s = max(
        abs(f08_bio_lf_all[k]["lag_s"]) for k in ("2e-1n", "4w-1n", "4w-2e")
    )

    result: dict[str, Any] = {
        "verified_core_files": len(verified),
        "geometry": geometry,
        "transfer_functions": tfs,
        "xwav_headers": xwav_headers,
        "clock_benchmarks": {
            "closure_interpretation_note": (
                "Cyclic triangle closure cancels any constant per-receiver delay "
                "(clock offset or constant single-receiver multipath delay) identically; "
                "it verifies peak matching compatible with a common arrival-time vector only, not clocks."
            ),
            "flip08_20081113_1537_ship": {
                "status": f08_status,
                "regime_shift_note": (
                    f"Full-window 2-14 kHz Hilbert misses ({clos_08_hf['1n-2e-3s_ms']:+.1f} / "
                    f"{clos_08_hf['2e-3s-4w_ms']:+.1f} ms) come from mixing {n_full_match_early} pairs from [0, 10 s] with "
                    f"3s-2e ({f08_late_2_14_hilb['3s-2e']['lag_s']:+.3f} s) from [10 s, end]. "
                    f"10.0 s is an analysis split point (5-10 s max closure {max_clos_5_10:.1f} ms; "
                    f"8-13 s max closure {max_clos_8_13:.1f} ms). "
                    f"Max 2-14 kHz Hilbert closures: early {f08_early_max_clos_hilb:.1f} ms, late {f08_late_max_clos_hilb:.1f} ms; "
                    f"late 14-30 kHz closes <= {max(abs(v) for v in clos_08_late_14_30_hilb.values()):.1f} ms, "
                    f"while early 14-30 kHz closes <= {max(abs(v) for v in clos_08_early_14_30_hilb.values()):.1f} ms in Hilbert "
                    f"but fails in clipped-z (max {max(abs(v) for v in clos_08_early_14_30_clip.values()):.1f} ms)."
                ),
                "overlap_utc0": w08_ship["t0"].isoformat(),
                "dur_s": round(w08_ship["dur_s"], 2),
                "full_window": {
                    "band_2_14khz_hilbert": f08_ship_2_14,
                    "band_2_14khz_clipped_z": f08_ship_2_14_clip,
                    "band_100_800hz_4w_1n_clipped_z": {
                        "lag_s": f08_ship_lf_41["lag_s"],
                        "r": f08_ship_lf_41["r"],
                        "z": f08_ship_lf_41["z"],
                    },
                    "cyclic_closures_all4_2_14khz_hilbert": clos_08_hf,
                    "cyclic_closures_all4_2_14khz_clipped_z": clos_08_clip,
                    "cyclic_closures_all4_2_14khz_clipped_z_with_3s2e_peak2": clos_08_clip_alt,
                },
                "transition_5s_windows": f08_transition_5s,
                "segment_0_10s": {
                    "span_s": [0.0, 10.0],
                    "band_2_14khz_hilbert": f08_early_2_14_hilb,
                    "band_2_14khz_clipped_z": f08_early_2_14_clip,
                    "band_14_30khz_hilbert": f08_early_14_30_hilb,
                    "band_14_30khz_clipped_z": f08_early_14_30_clip,
                    "band_100_800hz_clipped_z": f08_early_lf_clip,
                    "cyclic_closures_all4_2_14khz_hilbert": clos_08_early_hilb,
                    "cyclic_closures_all4_2_14khz_clipped_z": clos_08_early_clip,
                    "cyclic_closures_all4_14_30khz_hilbert": clos_08_early_14_30_hilb,
                    "cyclic_closures_all4_14_30khz_clipped_z": clos_08_early_14_30_clip,
                    "violation_4w_1n": viol_08_1113_early_41,
                },
                "segment_10s_end": {
                    "span_s": [10.0, round(w08_ship["dur_s"], 2)],
                    "band_2_14khz_hilbert": f08_late_2_14_hilb,
                    "band_2_14khz_clipped_z": f08_late_2_14_clip,
                    "max_lag_4s_sensitivity_2_14khz_hilbert_lags_s": {
                        k: v["lag_s"] for k, v in f08_late_2_14_hilb_ml4.items()
                    },
                    "band_14_30khz_hilbert": f08_late_14_30_hilb,
                    "band_14_30khz_clipped_z": f08_late_14_30_clip,
                    "band_100_800hz_clipped_z": f08_late_lf_clip,
                    "cyclic_closures_all4_2_14khz_hilbert": clos_08_late_hilb,
                    "cyclic_closures_all4_2_14khz_clipped_z": clos_08_late_clip,
                    "cyclic_closures_all4_14_30khz_hilbert": clos_08_late_14_30_hilb,
                    "cyclic_closures_all4_14_30khz_clipped_z": clos_08_late_14_30_clip,
                    "subwindow_10_20s_lags_2_14khz_hilbert": {
                        k: v["lag_s"] for k, v in f08_late_t2_hilb.items()
                    },
                    "subwindow_20s_end_lags_2_14khz_hilbert": {
                        k: v["lag_s"] for k, v in f08_late_t3_hilb.items()
                    },
                    "violations_all_pairs": viol_08_1113_late_all,
                },
            },
            "flip08_20081124_1318_broadband_ambiguous": {
                "status": f08_bio_status,
                "overlap_utc0": w08_bio["t0"].isoformat(),
                "dur_s": round(w08_bio["dur_s"], 2),
                "raw_file_starts_at_overlap_t0": f08_bio_raw_file_starts,
                "band_2_14khz_clipped_z": f08_bio_2_14,
                "cyclic_closures_all4_2_14khz": clos_08_1124,
                "band_100_800hz_clipped_z": f08_bio_lf_all,
                "cyclic_closures_all4_100_800hz": clos_08_1124_lf,
                "lf_4w_3s_masking_ablation": f08_bio_lf_ablation,
                "lf_1_000s_mechanism_note": (
                    f"FLIP08 (V2.00Q) shows synchronous raw-file-phase recorder bursts near 3.2-3.5 s "
                    f"and again near 26.0 s and 27.0 s after raw-file start; 3s starts rf[{f08_bio_raw_file_starts['3s']['rf_idx']}] "
                    f"at {f08_bio_raw_file_starts['3s']['rf_t0_utc']} ({dt_3s_vs_4w_s:.3f} s earlier than 1n/2e/4w rf[0] at "
                    f"{f08_bio_raw_file_starts['4w']['rf_t0_utc']}), matching max |lag|={max_non3s_lf_s:.3f} s among 1n/2e/4w and "
                    f"3s-1n {f08_bio_lf_all['3s-1n']['lag_s']:+.3f}, 3s-2e {f08_bio_lf_all['3s-2e']['lag_s']:+.3f}, "
                    f"4w-3s {f08_bio_lf_all['4w-3s']['lag_s']:+.3f} s; masking early+26-27 s burst windows "
                    f"accounts for {f08_bio_lf_ablation['mask_0_0_1_3_0_3_75_and_25_9_27_1s']['lag_1_000s_dot_product_share_pct']:.2f}% "
                    f"of the +1.000 s dot product."
                ),
                "counterchecks_4w_3s": {
                    "thirds_2_14khz_lags_s": [t["lag_s"] for t in thirds_43],
                    "band_100_800hz_lag_s": lf_43_24["lag_s"],
                    "band_100_800hz_r": lf_43_24["r"],
                    "band_100_800hz_z": lf_43_24["z"],
                    "top2_1s_bins_dot_product_share": round(top2_share_43, 3),
                },
            },
            "flip07_20071122_1849_ship_3station": {
                "status": f07_status,
                "aligned_nodes": w07_ship["nodes"],
                "excluded_4w_internal_jumps_after_t0": jumps_4w_aligned,
                "overlap_utc0": w07_ship["t0"].isoformat(),
                "dur_s": round(w07_ship["dur_s"], 2),
                "band_2_14khz_clipped_z": f07_ship_2_14,
                "band_2_14khz_hilbert": f07_ship_2_14_hilb,
                "band_14_30khz_clipped_z": f07_ship_14_30_clip,
                "band_14_30khz_2e_1n_hilbert": {
                    "lag_s": f07_ship_14_30_hilb_12["lag_s"],
                    "r": f07_ship_14_30_hilb_12["r"],
                    "z": f07_ship_14_30_hilb_12["z"],
                },
                "band_100_800hz_clipped_z": f07_ship_100_800_clip,
                "band_100_800hz_2e_1n_hilbert": {
                    "lag_s": f07_ship_100_800_hilb_12["lag_s"],
                    "r": f07_ship_100_800_hilb_12["r"],
                    "z": f07_ship_100_800_hilb_12["z"],
                },
                "band_100_800hz_2e_1n_unclipped_rms": {
                    "lag_s": f07_ship_100_800_rms_12["lag_s"],
                    "r": f07_ship_100_800_rms_12["r"],
                    "z": f07_ship_100_800_rms_12["z"],
                },
                "pair_2e_1n_thirds_2_14khz_clipped_z": thirds_07_12_2_14,
                "pair_2e_1n_thirds_14_30khz_clipped_z": thirds_07_12_14_30,
                "third3_2_14khz_clipped_z": {
                    "pairs": f07_t3_2_14,
                    "closure_1n_2e_3s_ms": clos_07_t3_2_14,
                },
                "exact_20_30s_2e_1n_14_30khz": f07_exact_20_30_14_30,
                "closure_1n_2e_3s_2_14khz_clipped_z_ms": clos_07_1122_123,
                "closure_1n_2e_3s_2_14khz_hilbert_ms": clos_07_1122_123_hilb,
                "closure_1n_2e_3s_14_30khz_clipped_z_ms": clos_07_1122_123_14_30,
                "closure_1n_2e_3s_100_800hz_clipped_z_ms": clos_07_1122_123_100_800,
                "violation_2e_1n_ncei_json": viol_07_1122,
                "violation_2e_1n_wiggins2013_table1": viol_07_1122_wig,
            },
            "flip07_20071121_2149_12khz_echo": {
                "overlap_utc0": w07_echo["t0"].isoformat(),
                "dur_s": round(w07_echo["dur_s"], 2),
                "echo_extraction_7pings": echo_res_7,
                "echo_extraction_6pings": echo_res_6,
                "violation_4w_1n_note_4w_header_jumps": viol_07_echo_14,
                "joint_conditional_dt_2e_1n_ncei_json": joint_dt_2e_1n_bounds,
                "joint_conditional_dt_2e_1n_wiggins2013_table1": joint_dt_2e_1n_wiggins,
                "bounce_selfcal_models": bounce_cal,
            },
        },
        "hf_xcorr_2km": hf_xcorr_2km,
        "diskwrite_75s_audit": diskwrite_audit,
        "ship_cavitation_forensics": ship_audit,
        "synthetic_equalization_pipeline_check": {
            "not_biological_recall_calibration": True,
            "cases": pipeline_cases,
        },
        "pinned_windows_1n_click_audit": {
            "total_pinned_1n_dur_s": total_pinned_1n_s,
            "total_sw_candidates_in_ship_windows": (
                pinned_sw_windows["f07_ship_1122_1849_1n"]["n_sw_candidates"]
                + pinned_sw_windows["f08_ship_1113_1537_1n"]["n_sw_candidates"]
            ),
            "total_sw_candidates_in_nonship_windows": sum(
                v["n_sw_candidates"]
                for k, v in pinned_sw_windows.items()
                if k not in ("f07_ship_1122_1849_1n", "f08_ship_1113_1537_1n")
            ),
            "windows": pinned_sw_windows,
        },
    }

    if ltsa_sha256_path is not None:
        ltsa_verified = verify_sha256_manifest(data_dir, ltsa_sha256_path)
        disks = []
        for rel in sorted(ltsa_verified):
            disks.append(scan_ltsa_file(require_verified(data_dir, ltsa_verified, rel)))
        tot_min = sum(d["n_complete_minutes"] for d in disks)
        tot_skipped = sum(d["n_records_skipped"] for d in disks)
        first_ltsa_t = datetime.fromisoformat(disks[0]["span_valid_utc"].split(" .. ")[0])
        first_4w_t = datetime.fromisoformat(xwav_headers["flip07_4w_first_gcs_file"]["cadence"]["rf0_utc"])
        result["flip07_1n_ltsa_spectral_scan"] = {
            "verified_ltsa_files": len(ltsa_verified),
            "single_station_1n_not_full_4harp_overlap": True,
            "total_complete_minutes": tot_min,
            "total_remainder_s": sum(d["remainder_s"] for d in disks),
            "total_valid_hours": round(tot_min / 60.0, 2),
            "total_valid_days": round(tot_min / 1440.0, 2),
            "hours_after_flip07_4w_first_file": round((first_ltsa_t - first_4w_t).total_seconds() / 3600.0, 2),
            "total_records_skipped_truncated": tot_skipped,
            "total_hf_spectral_candidates_ge4db": sum(d["n_hf_spectral_candidates_ge4db"] for d in disks),
            "total_sw_band_spectral_candidates_ge1_5db": sum(d["n_sw_band_spectral_candidates_ge1_5db"] for d in disks),
            "disks": disks,
        }

    return result


def run_selftest() -> None:
    """Offline synthetic verification of physics, continuity, signal, and SHA-256 tamper checks."""
    rng = np.random.default_rng(20261222)

    # 1. Synthetic speed-of-sound violation + all-4-triangle cyclic closure test
    sr = 20000
    dur_s = 12.0
    n = int(sr * dur_s)
    raw_src = rng.standard_normal(n)
    t_arr = np.arange(n) / sr
    mod = 1.0 + 0.8 * np.sin(2.0 * math.pi * 1.3 * t_arr) + 0.6 * np.cos(2.0 * math.pi * 2.9 * t_arr)
    src = raw_src * mod
    shifts_s = {"1n": 0.0, "2e": 0.200, "3s": 0.500, "4w": 1.200}
    sigs = {nd: np.roll(src, int(round(sh * sr))) + 0.05 * rng.standard_normal(n) for nd, sh in shifts_s.items()}
    lags = {}
    for a, b in PAIRS:
        xc = envelope_xcorr(sigs[a], sigs[b], sr, 2000.0, 6000.0, mode="hilbert", dec=20, max_lag_s=2.0)
        lags[f"{b}-{a}"] = xc["lag_s"]
    assert abs(lags["4w-1n"] - 1.200) <= 0.002, f"Expected +1.200 s, got {lags['4w-1n']}"
    clos = cyclic_closures_ms(lags)
    assert len(clos) == 4 and all(abs(v) <= 2.0 for v in clos.values()), f"4-triangle closure failed: {clos}"
    # Verify explicitly through envelope_xcorr across multiple constant per-receiver delay vectors
    # that constant delays shift pairwise lags while canceling identically in all 4 cyclic closures.
    for const_delays in (
        {"1n": 0.0, "2e": 0.370, "3s": -0.210, "4w": 0.450},
        {"1n": 0.150, "2e": -0.300, "3s": 0.620, "4w": -0.400},
    ):
        exact_shifted = {
            f"{b}-{a}": (shifts_s[b] + const_delays[b]) - (shifts_s[a] + const_delays[a])
            for a, b in PAIRS
        }
        assert all(v == 0.0 for v in cyclic_closures_ms(exact_shifted).values()), (
            f"Algebraic cancellation failed: {cyclic_closures_ms(exact_shifted)}"
        )
        delayed_sigs = {
            nd: np.roll(sigs[nd], int(round(const_delays[nd] * sr))) for nd in NODES
        }
        xc_lags = {
            f"{b}-{a}": envelope_xcorr(
                delayed_sigs[a], delayed_sigs[b], sr, 2000.0, 6000.0, mode="hilbert", dec=20, max_lag_s=2.5
            )["lag_s"]
            for a, b in PAIRS
        }
        for k_p, exp_lag in exact_shifted.items():
            assert abs(xc_lags[k_p] - exp_lag) <= 0.002, (
                f"Expected shifted xcorr lag {exp_lag:.3f} s for {k_p}, got {xc_lags[k_p]:.3f} s"
            )
        xc_clos = cyclic_closures_ms(xc_lags)
        assert all(v == 0.0 for v in xc_clos.values()), (
            f"Shifted signal xcorr closures failed exact 0.0 ms check: {xc_clos}"
        )
    viol = speed_violations(lags["4w-1n"], 1428.5)
    assert viol["1475"]["excess_ms"] > 220.0, f"Expected speed violation, got {viol}"
    assert speed_violations(lags["2e-1n"], 1428.5)["1475"]["excess_ms"] < 0.0

    # 2. Planar vs 3D tetrahedral Jacobian conditioning test
    planar = np.array([[0.0, 1000.0, -840.0], [1000.0, 0.0, -820.0], [0.0, -1000.0, -770.0], [-1000.0, 0.0, -830.0]])
    tetra = np.array([[0.0, 1000.0, -800.0], [1000.0, 0.0, -800.0], [-1000.0, -1000.0, -800.0], [0.0, 0.0, -100.0]])
    src_pt = np.array([200.0, 300.0, -500.0])
    j_pl = jacobian_sensitivity(planar, src_pt)
    j_te = jacobian_sensitivity(tetra, src_pt)
    assert j_pl["cond_J"] > 100.0 and j_pl["rms_3d_per_1ms_pair_m"] > 80.0
    assert j_te["cond_J"] < 10.0 and j_te["rms_3d_per_1ms_pair_m"] < 5.0
    assert j_pl["rms_3d_per_1ms_station_m"] > j_pl["rms_3d_per_1ms_pair_m"]

    # 3. Synthetic .tf pre-whitening slope & inverse-equalization check (3.2 kHz)
    tf_f = np.array([50.0, 2000.0, 5000.0, 10000.0, 40000.0, 80000.0])
    tf_db = np.array([80.0, 66.5, 56.3, 49.8, 43.5, 39.7])
    assert abs((np.interp(2000.0, tf_f, tf_db) - np.interp(40000.0, tf_f, tf_db)) - 23.0) < 1e-9
    sr_hi = 200000
    n_hi = 4 * sr_hi
    noise_raw = 0.005 * rng.standard_normal(n_hi)
    clicks_eq = make_synthetic_clicks(sr_hi, n_hi, (0.8, 1.4, 2.0, 2.6), 3200.0, amp=0.025)
    mix_raw = noise_raw + apply_tf_equalization(clicks_eq, sr_hi, tf_f, tf_db, inverse=True)
    det_cal = detect_sw_clicks_calibrated(mix_raw, sr_hi, tf_f, tf_db, equalize=True)
    det_uncal = detect_sw_clicks_calibrated(mix_raw, sr_hi, tf_f, tf_db, equalize=False)
    assert det_cal["n_sw_candidates"] == 4, f"Pipeline check failed: {det_cal}"
    assert det_uncal["n_sw_candidates"] == 0, f"Expected pre-whitening miss without TF eq: {det_uncal}"

    # 4. Raw-file non-monotonicity (-6.920 s) AND internal-slice jump guard test
    t_base = datetime(2007, 11, 21, 21, 28, 54, 560000)
    rfs = [
        {"idx": 0, "t0": t_base, "byte_len": 30000000, "sr": 200000},
        {"idx": 1, "t0": t_base + timedelta(seconds=75), "byte_len": 30000000, "sr": 200000},
        {"idx": 2, "t0": t_base + timedelta(seconds=150), "byte_len": 30000000, "sr": 200000},
        {"idx": 3, "t0": t_base + timedelta(seconds=150 - 6.92), "byte_len": 30000000, "sr": 200000},
    ]
    cad = summarize_raw_file_cadence(rfs)
    assert cad["n_backward_jumps"] == 1 and cad["backward_jump_indices"] == [3]
    # Slice crossing rf[2]->rf[3] at sample 45_000_000 must flag -81.920 s jump vs continuous!
    crossed = find_internal_raw_file_jumps(rfs, 200000, 44_000_000, 46_000_000)
    assert len(crossed) == 1 and abs(crossed[0]["jump_vs_continuous_s"] - (-81.92)) < 1e-3
    # Slice crossing clean rf[0]->rf[1] at sample 15_000_000 must flag 0 jumps!
    assert find_internal_raw_file_jumps(rfs, 200000, 14_000_000, 16_000_000) == []
    # Tight tol_s=0.0 must catch even a 1 ms non-zero discontinuity.
    rfs_1ms = [
        {"idx": 0, "t0": t_base, "byte_len": 30000000, "sr": 200000},
        {"idx": 1, "t0": t_base + timedelta(seconds=75, milliseconds=1), "byte_len": 30000000, "sr": 200000},
    ]
    assert len(find_internal_raw_file_jumps(rfs_1ms, 200000, 14_000_000, 16_000_000)) == 1

    # 5. SHA-256 tamper & missing-file loud-failure test
    with tempfile.TemporaryDirectory() as td:
        d = Path(td)
        f = d / "sample.bin"
        f.write_bytes(b"immutable-ocean-audio-test")
        good_sha = sha256_file(f)
        man = d / "test.sha256"
        man.write_text(f"{good_sha}  sample.bin\n", encoding="utf-8")
        assert verify_sha256_manifest(d, man) == {"sample.bin": good_sha}

        f.write_bytes(b"immutable-ocean-audio-tesT")
        try:
            verify_sha256_manifest(d, man)
        except ValueError as exc:
            assert "SHA-256 mismatch" in str(exc)
        else:
            raise AssertionError("Tampered file did not fail SHA-256 verification")

        f.unlink()
        try:
            verify_sha256_manifest(d, man)
        except FileNotFoundError:
            pass
        else:
            raise AssertionError("Missing file did not fail verification")

    print("SELFTEST OK: speed-of-sound lag violation, 4-triangle closure invariance, planar vs 3D Jacobian, .tf pipeline, internal XWAV jump guard, SHA-256 tamper")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Reproducible exploratory feasibility audit of MBARC_FLIP (doi:10.25921/sgng-j363)."
    )
    parser.add_argument("--selftest", action="store_true", help="Run offline synthetic self-tests.")
    parser.add_argument("--audit", type=Path, help="Path to external SMBARC input directory.")
    parser.add_argument(
        "--sha256",
        type=Path,
        default=Path(__file__).resolve().with_name("mbarc-flip-audit.sha256"),
        help="Path to core SHA-256 manifest.",
    )
    parser.add_argument(
        "--ltsa-sha256",
        type=Path,
        default=None,
        help="Optional path to 7-disk FLIP07-1N LTSA SHA-256 manifest.",
    )
    args = parser.parse_args()

    if not args.selftest and args.audit is None:
        parser.error("Specify --selftest and/or --audit DIR")
    if args.selftest:
        run_selftest()
    if args.audit is not None:
        report = run_audit(args.audit, args.sha256, args.ltsa_sha256)
        print(json.dumps(report, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
