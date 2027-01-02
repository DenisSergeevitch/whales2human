"""Blind 24-minute intake analysis for the NOAA AFSC GOALS 2013 Alaska sonobuoy archive.

Implements every rule prespecified in experiments/alaska-goals-intake/plan.md using
Python standard library only plus the `flac` CLI for lossless PCM extraction.

Usage:
    WHALES_DATA_DIR=/path/to/cache python3 -I -B experiments/alaska-goals-intake/analyze.py
    WHALES_DATA_DIR=/path/to/cache python3 -I -B experiments/alaska-goals-intake/analyze.py --no-write
    python3 -I -B experiments/alaska-goals-intake/analyze.py --self-test
"""
from __future__ import annotations

import argparse
import array
import cmath
import csv
import hashlib
import math
import os
import random
import struct
import subprocess
import sys
import tempfile
import wave
from collections import defaultdict
from pathlib import Path

EPS = 1e-20
SAMPLE_RATE = 48_000
SLICE_SAMPLES = 2_880_000  # 60.000000 s at 48 kHz
EXPECTED_SLICE_BYTES = 10_485_760  # 10.0 MiB HTTP Range prefix
FRAME_W = 128
N_FRAMES = SLICE_SAMPLES // FRAME_W  # 22,500
SW_PROBE_BINS = (8, 13, 17, 24, 30, 36)
HF_PROBE_BINS = (46, 51, 56, 61)
HERE = Path(__file__).resolve().parent
PLAN_PATH = HERE / "plan.md"
MANIFEST_PATH = HERE / "manifest.csv"
SUMMARY_PATH = HERE / "summary.txt"
FROZEN_PLAN_SHA256 = "65d32ec138efa5631f56071b038cb4d270398e8e0a91659e1c87a0f3c5f6622d"
FROZEN_MANIFEST_SHA256 = "cd5ec47ec3c7f22428f6a8c69075d0387a3a901f957cbd6e3498a71da941458d"

_sumprod = getattr(math, "sumprod", None)
if _sumprod is None:
    def _sumprod(p, q):  # type: ignore[misc]
        return math.fsum(a * b for a, b in zip(p, q))


def require(cond: bool, msg: str) -> None:
    if not cond:
        raise RuntimeError(msg)


def median(vals: list[float]) -> float:
    require(len(vals) > 0, "median of empty sequence")
    s = sorted(vals)
    m = len(s)
    mid = m // 2
    if m % 2 == 1:
        return float(s[mid])
    return 0.5 * (s[mid - 1] + s[mid])


def quantile(vals: list[float], q: float) -> float:
    require(len(vals) > 0 and 0.0 <= q <= 1.0, "invalid quantile arguments")
    s = sorted(vals)
    pos = q * (len(s) - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return float(s[lo])
    return s[lo] + (pos - lo) * (s[hi] - s[lo])


def iqr(vals: list[float]) -> float:
    return quantile(vals, 0.75) - quantile(vals, 0.25)


def stdev_sample(vals: list[float]) -> float:
    require(len(vals) >= 2, "stdev requires at least 2 values")
    mu = sum(vals) / len(vals)
    return math.sqrt(sum((v - mu) * (v - mu) for v in vals) / (len(vals) - 1))


def mad_sigma(vals: list[float]) -> float:
    med = median(vals)
    return 1.4826 * median([abs(v - med) for v in vals])


def _bit_reversal_table(n: int) -> list[int]:
    bits = n.bit_length() - 1
    out = [0] * n
    for i in range(n):
        rev = 0
        x = i
        for _ in range(bits):
            rev = (rev << 1) | (x & 1)
            x >>= 1
        out[i] = rev
    return out


_FFT_CACHE: dict[tuple[int, bool], tuple[list[int], list[list[complex]]]] = {}


def _fft_plan(n: int, inverse: bool) -> tuple[list[int], list[list[complex]]]:
    key = (n, inverse)
    if key in _FFT_CACHE:
        return _FFT_CACHE[key]
    require(n > 0 and (n & (n - 1)) == 0, f"FFT size must be power of two, got {n}")
    bitrev = _bit_reversal_table(n)
    sign = 1.0 if inverse else -1.0
    stages: list[list[complex]] = []
    size = 2
    while size <= n:
        half = size // 2
        angle = sign * 2.0 * math.pi / size
        twiddles = [cmath.rect(1.0, angle * k) for k in range(half)]
        stages.append(twiddles)
        size <<= 1
    _FFT_CACHE[key] = (bitrev, stages)
    return bitrev, stages


def fft(buf: list[complex], inverse: bool = False) -> list[complex]:
    n = len(buf)
    bitrev, stages = _fft_plan(n, inverse)
    a = [buf[bitrev[i]] for i in range(n)]
    size = 2
    for twiddles in stages:
        half = size // 2
        for start in range(0, n, size):
            for k in range(half):
                u = a[start + k]
                v = a[start + k + half] * twiddles[k]
                a[start + k] = u + v
                a[start + k + half] = u - v
        size <<= 1
    if inverse:
        inv_n = 1.0 / n
        return [z * inv_n for z in a]
    return a


def rfft_real(x: list[float]) -> list[complex]:
    """Exact DFT of real power-of-two array using half-size complex packing."""
    n = len(x)
    require(n >= 4 and (n & (n - 1)) == 0, f"rfft_real requires power of 2 >= 4, got {n}")
    m = n // 2
    packed = [complex(x[2 * k], x[2 * k + 1]) for k in range(m)]
    z = fft(packed, inverse=False)
    out = [0j] * (m + 1)
    out[0] = complex(z[0].real + z[0].imag, 0.0)
    out[m] = complex(z[0].real - z[0].imag, 0.0)
    angle = -2.0 * math.pi / n
    for k in range(1, m):
        zk = z[k]
        zmk = z[m - k].conjugate()
        even = 0.5 * (zk + zmk)
        odd = -0.5j * (zk - zmk)
        w = cmath.rect(1.0, angle * k)
        out[k] = even + w * odd
    return out


def periodic_hann(n: int) -> list[float]:
    return [0.5 * (1.0 - math.cos(2.0 * math.pi * i / n)) for i in range(n)]


HANN_128 = periodic_hann(128)
HANN_256 = periodic_hann(256)
HANN_4096 = periodic_hann(4096)


def parse_flac_streaminfo(path: Path) -> dict[str, int | bool]:
    """Parse bytes 0..41 of a FLAC file and check STREAMINFO."""
    with path.open("rb") as f:
        hdr = f.read(42)
    if len(hdr) < 42 or hdr[0:4] != b"fLaC":
        return {"valid": False, "sample_rate": 0, "channels": 0, "bps": 0, "total_samples": 0}
    block_type = hdr[4] & 0x7F
    block_len = (hdr[5] << 16) | (hdr[6] << 8) | hdr[7]
    if block_type != 0 or block_len != 34:
        return {"valid": False, "sample_rate": 0, "channels": 0, "bps": 0, "total_samples": 0}
    packed = struct.unpack(">Q", hdr[18:26])[0]
    sr = (packed >> 44) & 0xFFFFF
    ch = ((packed >> 41) & 0x7) + 1
    bps = ((packed >> 36) & 0x1F) + 1
    total_samples = packed & 0xFFFFFFFFF
    valid = (sr == SAMPLE_RATE and ch == 1 and bps in (16, 24) and total_samples >= SLICE_SAMPLES)
    return {
        "valid": valid,
        "sample_rate": sr,
        "channels": ch,
        "bps": bps,
        "total_samples": total_samples,
    }


def decode_flac_first_minute(path: Path, bps: int) -> tuple[array.array, bool]:
    """Decode exactly SLICE_SAMPLES signed integer samples via `flac` CLI."""
    cmd = [
        "flac", "-d", "-s", "-c",
        f"--until={SLICE_SAMPLES}",
        "--force-raw-format", "--endian=little", "--sign=signed",
        str(path),
    ]
    res = subprocess.run(cmd, capture_output=True, check=False)
    sampwidth = bps // 8
    expected_len = SLICE_SAMPLES * sampwidth
    if res.returncode != 0 or len(res.stdout) != expected_len:
        return array.array("i"), False
    raw = res.stdout
    if bps == 16:
        samples = array.array("h")
        samples.frombytes(raw)
        if sys.byteorder != "little":
            samples.byteswap()
        return samples, True
    if bps == 24:
        samples = array.array("i", [0] * SLICE_SAMPLES)
        mv = memoryview(raw)
        for i in range(SLICE_SAMPLES):
            b0 = mv[3 * i]
            b1 = mv[3 * i + 1]
            b2 = mv[3 * i + 2]
            v = b0 | (b1 << 8) | (b2 << 16)
            if v & 0x800000:
                v -= 0x1000000
            samples[i] = v
        return samples, True
    return array.array("i"), False


def _parse_frozen_plan_table(plan_path: Path) -> list[dict[str, str]]:
    require(plan_path.is_file(), f"frozen plan not found: {plan_path}")
    plan_bytes = plan_path.read_bytes()
    plan_digest = hashlib.sha256(plan_bytes).hexdigest()
    require(
        plan_digest == FROZEN_PLAN_SHA256,
        f"plan.md SHA-256 mismatch: {plan_digest} != {FROZEN_PLAN_SHA256}",
    )
    rows: list[dict[str, str]] = []
    for ln in plan_bytes.decode("utf-8").splitlines():
        if ln.startswith("|") and ".flac`" in ln:
            cells = [c.strip() for c in ln.strip().strip("|").split("|")]
            require(len(cells) == 12, f"unexpected plan.md table row column count: {len(cells)}")
            age_toks = cells[8].split()
            rows.append({
                "slice_index": str(int(cells[0])),
                "utc_date": cells[1],
                "stratum": cells[2],
                "sonobuoy_number": str(int(cells[3].removeprefix("SB#"))),
                "water_depth_m": str(int(cells[6])),
                "sensor_depth_m": str(int(cells[7])),
                "age_slot": age_toks[0],
                "filename": cells[9].strip("`"),
                "full_file_bytes": str(int(cells[10].replace(",", ""))),
                "byte_range": cells[11].strip("`"),
            })
    require(len(rows) == 24, f"expected 24 frozen rows in plan.md, parsed {len(rows)}")
    return rows


def verify_manifest_and_hashes(
    manifest_path: Path,
    data_dir: Path,
    plan_path: Path = PLAN_PATH,
    check_manifest_sha: bool = True,
) -> list[dict[str, str]]:
    plan_rows = _parse_frozen_plan_table(plan_path)
    require(manifest_path.is_file(), f"manifest not found: {manifest_path}")
    if check_manifest_sha:
        m_digest = hashlib.sha256(manifest_path.read_bytes()).hexdigest()
        require(
            m_digest == FROZEN_MANIFEST_SHA256,
            f"manifest.csv SHA-256 mismatch: {m_digest} != {FROZEN_MANIFEST_SHA256}",
        )
    with manifest_path.open("r", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    require(len(rows) == 24, f"expected 24 manifest rows, got {len(rows)}")
    seen_files: set[str] = set()
    seen_dates: set[str] = set()
    seen_sbs: set[int] = set()
    for pos, (row, prow) in enumerate(zip(rows, plan_rows), 1):
        idx = int(row["slice_index"])
        sb = int(row["sonobuoy_number"])
        fn = row["filename"]
        dt = row["utc_date"]
        require(idx == pos, f"manifest row {pos}: slice_index {idx} != {pos}")
        require(fn not in seen_files, f"duplicate filename in manifest.csv: {fn}")
        require(dt not in seen_dates, f"duplicate utc_date in manifest.csv: {dt}")
        require(sb not in seen_sbs, f"duplicate sonobuoy_number in manifest.csv: {sb}")
        seen_files.add(fn)
        seen_dates.add(dt)
        seen_sbs.add(sb)
        for key in (
            "slice_index",
            "utc_date",
            "stratum",
            "sonobuoy_number",
            "water_depth_m",
            "sensor_depth_m",
            "age_slot",
            "filename",
            "full_file_bytes",
            "byte_range",
        ):
            require(
                str(row[key]).strip() == prow[key],
                f"manifest row {pos} field {key} mismatch vs plan.md: {row[key]!r} != {prow[key]!r}",
            )
    require(data_dir.is_dir(), f"WHALES_DATA_DIR is not a directory: {data_dir}")
    for row in rows:
        fn = row["filename"]
        p = data_dir / fn
        require(p.is_file(), f"missing audio slice: {fn}")
        exp_bytes = int(row["slice_bytes"])
        act_bytes = p.stat().st_size
        require(act_bytes == exp_bytes, f"{fn}: byte size {act_bytes} != expected {exp_bytes}")
        require(act_bytes == EXPECTED_SLICE_BYTES, f"{fn}: byte size {act_bytes} != {EXPECTED_SLICE_BYTES}")
        h = hashlib.sha256()
        with p.open("rb") as fh:
            while chunk := fh.read(1 << 20):
                h.update(chunk)
        digest = h.hexdigest()
        require(digest == row["slice_sha256"], f"{fn}: SHA-256 mismatch {digest} != {row['slice_sha256']}")
    return rows


def bp_weight(f_hz: float, df_hz: float, tonal_freqs_hz: list[float]) -> float:
    if f_hz <= 1500.0 or f_hz >= 17500.0:
        return 0.0
    hw = max(df_hz, 40.0)
    for fp in tonal_freqs_hz:
        if abs(f_hz - fp) <= hw:
            return 0.0
    if 2000.0 <= f_hz <= 16000.0:
        return 1.0
    if f_hz < 2000.0:
        return 0.5 * (1.0 - math.cos(math.pi * (f_hz - 1500.0) / 500.0))
    return 0.5 * (1.0 + math.cos(math.pi * (f_hz - 16000.0) / 1500.0))


def bandpass_real(seg: list[float], tonal_freqs_hz: list[float]) -> list[float]:
    w = len(seg)
    df = SAMPLE_RATE / w
    mu = sum(seg) / w
    x0 = [v - mu for v in seg]
    spec = rfft_real(x0)
    full = [0j] * w
    full[0] = spec[0] * bp_weight(0.0, df, tonal_freqs_hz)
    half = w // 2
    full[half] = spec[half] * bp_weight(half * df, df, tonal_freqs_hz)
    for m in range(1, half):
        wt = bp_weight(m * df, df, tonal_freqs_hz)
        c = spec[m] * wt
        full[m] = c
        full[w - m] = c.conjugate()
    inv = fft(full, inverse=True)
    return [z.real for z in inv]


def hilbert_bp_env(seg: list[float], tonal_freqs_hz: list[float]) -> list[float]:
    w = len(seg)
    df = SAMPLE_RATE / w
    mu = sum(seg) / w
    x0 = [v - mu for v in seg]
    spec = rfft_real(x0)
    full = [0j] * w
    half = w // 2
    full[0] = spec[0] * bp_weight(0.0, df, tonal_freqs_hz)
    full[half] = spec[half] * bp_weight(half * df, df, tonal_freqs_hz)
    for m in range(1, half):
        wt = bp_weight(m * df, df, tonal_freqs_hz)
        full[m] = spec[m] * (2.0 * wt)
    inv = fft(full, inverse=True)
    return [abs(z) for z in inv]


def autocorr_fft_norm(env: list[float], max_lag: int) -> list[float]:
    n = len(env)
    mu = sum(env) / n
    e0 = [v - mu for v in env]
    denom = max(_sumprod(e0, e0), EPS)
    m = 2 * n
    pad = [complex(v, 0.0) for v in e0] + [0j] * n
    spec = fft(pad, inverse=False)
    pwr = [complex(z.real * z.real + z.imag * z.imag, 0.0) for z in spec]
    ac = fft(pwr, inverse=True)
    inv_denom = 1.0 / denom
    return [ac[tau].real * inv_denom for tau in range(max_lag + 1)]


def check_clock_tick(times: list[float]) -> tuple[bool, float, float]:
    n = len(times)
    if n < 10:
        return False, 0.0, 1.0
    csum = sum(math.cos(2.0 * math.pi * t) for t in times) / n
    ssum = sum(math.sin(2.0 * math.pi * t) for t in times) / n
    r_1hz = math.hypot(csum, ssum)
    p_ray = math.exp(-n * r_1hz * r_1hz)
    flag = (r_1hz >= 0.80 and p_ray < 1e-4)
    dts = [times[i + 1] - times[i] for i in range(n - 1) if 0.05 <= (times[i + 1] - times[i]) <= 10.5]
    if len(dts) >= 8:
        mu = sum(dts) / len(dts)
        cv = stdev_sample(dts) / max(mu, EPS)
        if cv < 0.015:
            flag = True
        med_dt = median(dts)
        iqr_dt = iqr(dts)
        for period in (0.5, 1.0, 2.0, 5.0, 10.0):
            if abs(med_dt - period) <= 0.005 and iqr_dt <= 0.005:
                flag = True
    return flag, r_1hz, p_ray


def analyze_waveform(
    samples: array.array,
    bps: int,
    sensor_depth_m: int,
    header_ok: bool,
    meta: dict[str, str],
) -> dict:
    """Run Modules 1-5 on an exact 60.000 s (2,880,000-sample) integer waveform."""
    n = len(samples)
    require(n == SLICE_SAMPLES, f"expected {SLICE_SAMPLES} samples, got {n}")
    int_fs = 1 << (bps - 1)
    full_scale = float(int_fs)
    inv_fs = 1.0 / full_scale
    inv_fs2 = inv_fs * inv_fs

    # Module 1: DC, RMS, peak, clipping, flatlines, click-immune VHF sustained RMS
    s_sum = sum(samples)
    dc_fs = s_sum / (n * full_scale)
    dc_ppm = dc_fs * 1e6
    dc_fail = abs(dc_fs) > 0.01

    sum_sq = _sumprod(samples, samples)
    ac_var = max(sum_sq * inv_fs2 / n - dc_fs * dc_fs, EPS)
    rms_dbfs = 10.0 * math.log10(ac_var)

    s_min = min(samples)
    s_max = max(samples)
    peak_int = max(abs(s_min), abs(s_max))
    peak_abs = peak_int * inv_fs
    peak_dbfs = 20.0 * math.log10(max(peak_abs, EPS))

    clip_exact_n = samples.count(-int_fs) + samples.count(int_fs - 1)
    thresh_99 = int(0.99 * full_scale)
    if peak_int < thresh_99:
        clip_99_n = 0
    else:
        clip_99_n = sum(1 for v in samples if abs(v) >= thresh_99)
    clip_fail = clip_exact_n > 288

    flatline_1ms_n = 0
    max_flatline_run_ms = 0
    cur_run = 0
    for i in range(0, n, 48):
        blk = samples[i : i + 48]
        if min(blk) == max(blk):
            flatline_1ms_n += 1
            cur_run += 1
            if cur_run > max_flatline_run_ms:
                max_flatline_run_ms = cur_run
        else:
            cur_run = 0
    dropout_fail = (max_flatline_run_ms >= 10) or (flatline_1ms_n >= 100)

    # 600 x 100ms windows, each 20 x 5ms (240 samples)
    l_sust: list[float] = []
    for m in range(600):
        base = m * 4800
        sub_db: list[float] = []
        for q in range(20):
            blk = samples[base + q * 240 : base + (q + 1) * 240]
            mu_s = sum(blk) / 240.0
            var_s = max((_sumprod(blk, blk) / 240.0 - mu_s * mu_s) * inv_fs2, EPS)
            sub_db.append(10.0 * math.log10(var_s))
        l_sust.append(median(sub_db))

    sust_p10_db = quantile(l_sust, 0.10)
    sust_p50_db = median(l_sust)
    sust_p90_db = quantile(l_sust, 0.90)
    sust_span_db = sust_p90_db - sust_p10_db
    vhf_step_max_db = max(abs(l_sust[m + 1] - l_sust[m]) for m in range(599))
    vhf_mute_drop_n = sum(1 for v in l_sust if (v < sust_p50_db - 15.0 or v < -85.0))
    vhf_static_burst_n = sum(1 for v in l_sust if v > sust_p50_db + 12.0)
    vhf_dropout_fail = (
        vhf_mute_drop_n >= 10 or vhf_static_burst_n >= 30 or sust_span_db >= 20.0
    )

    # Module 2: 60 x 4096-pt Welch median PSD, tonal scan, DIFAR pilots, effective BW
    psd_scale_4096 = 1.0 / (SAMPLE_RATE * 1536.0)
    per_bin_p: list[list[float]] = [[] for _ in range(2049)]
    for k in range(60):
        st = k * SAMPLE_RATE
        seg_i = samples[st : st + 4096]
        mu = sum(seg_i) * inv_fs / 4096.0
        win = [(seg_i[i] * inv_fs - mu) * HANN_4096[i] for i in range(4096)]
        spec = rfft_real(win)
        for m in range(2049):
            c = spec[m]
            pwr = (c.real * c.real + c.imag * c.imag) * psd_scale_4096
            if 0 < m < 2048:
                pwr *= 2.0
            per_bin_p[m].append(pwr)

    p_med = [median(per_bin_p[m]) for m in range(2049)]
    l_med = [10.0 * math.log10(max(p, EPS)) for p in p_med]

    band_vlf = median(l_med[5:44])
    band_omni = median(l_med[44:172])
    band_sw_low = median(l_med[172:513])
    band_sw_mid = median(l_med[513:1025])
    band_sw_high = median(l_med[1025:1366])
    band_hf = median(l_med[1366:2006])

    prom = [0.0] * 2049
    tonal_peaks: list[int] = []
    strong_tonal_peaks: list[int] = []
    max_tonal_prom_db = -1e9
    max_tonal_bin = 85
    for m in range(85, 2006):
        flank = l_med[m - 16 : m - 3] + l_med[m + 4 : m + 17]
        pr = l_med[m] - median(flank)
        prom[m] = pr
        if pr > max_tonal_prom_db:
            max_tonal_prom_db = pr
            max_tonal_bin = m
        if l_med[m] >= l_med[m - 1] and l_med[m] > l_med[m + 1] and pr >= 12.0:
            tonal_peaks.append(m)
            if pr >= 20.0:
                strong_tonal_peaks.append(m)

    max_tonal_khz = max_tonal_bin * SAMPLE_RATE / 4096.0 / 1000.0
    difar_7p5_prom_db = max(prom[623:658])
    difar_15p0_prom_db = max(prom[1254:1307])
    difar_pilot_detected = (difar_7p5_prom_db >= 12.0) or (difar_15p0_prom_db >= 12.0)

    tonal_mask_4096 = [False] * 2049
    for mp in tonal_peaks:
        for u in range(max(0, mp - 3), min(2049, mp + 4)):
            tonal_mask_4096[u] = True
    tonal_freqs_hz = [mp * SAMPLE_RATE / 4096.0 for mp in tonal_peaks]

    sw_tot_p = sum(p_med[172:1366])
    sw_tonal_p = sum(p_med[m] for m in range(172, 1366) if tonal_mask_4096[m])
    tonal_power_frac_sw = sw_tonal_p / max(sw_tot_p, EPS)

    sw_clean_bins = [m for m in range(172, 1366) if not tonal_mask_4096[m]] or list(range(172, 1366))
    hf_clean_bins = [m for m in range(1366, 2006) if not tonal_mask_4096[m]] or list(range(1366, 2006))
    w_sw_bg_clean = sum(p_med[m] for m in sw_clean_bins) / len(sw_clean_bins)
    w_hf_bg_clean = sum(p_med[m] for m in hf_clean_bins) / len(hf_clean_bins)

    tonal_fail = (tonal_power_frac_sw >= 0.50) or (len(strong_tonal_peaks) >= 10)

    # Effective passband width via 46 contiguous 500 Hz sub-bands [0.5..23.5) kHz
    b_sub: list[float] = []
    df_4096 = SAMPLE_RATE / 4096.0
    for s_idx in range(46):
        lo_hz = 500.0 + 500.0 * s_idx
        hi_hz = 1000.0 + 500.0 * s_idx
        all_b = [m for m in range(1, 2048) if lo_hz <= m * df_4096 < hi_hz]
        clean_b = [m for m in all_b if not tonal_mask_4096[m]] or all_b
        b_sub.append(median([l_med[m] for m in clean_b]))
    ref_omni_db = max(b_sub[0], b_sub[1], b_sub[2])

    def calc_bw(drop_db: float) -> float:
        bw = 2.0
        for s_idx in range(3, 46):
            if b_sub[s_idx] >= ref_omni_db - drop_db:
                bw = 1.0 + 0.5 * s_idx
            else:
                break
        return bw

    bw_20db_khz = calc_bw(20.0)
    bw_30db_khz = calc_bw(30.0)
    narrowband_fail = bw_30db_khz < 8.0

    hw_integrity_ok = (
        header_ok
        and (not dc_fail)
        and (not clip_fail)
        and (not dropout_fail)
        and (not vhf_dropout_fail)
        and (not narrowband_fail)
        and (not tonal_fail)
    )

    # Module 3: Full-minute continuous 128-sample (2.667 ms) transient scan
    active_sw_probes = [
        k for k in SW_PROBE_BINS if all(abs(375.0 * k - fp) > 375.0 for fp in tonal_freqs_hz)
    ] or list(SW_PROBE_BINS)
    active_hf_probes = [
        k for k in HF_PROBE_BINS if all(abs(375.0 * k - fp) > 375.0 for fp in tonal_freqs_hz)
    ] or list(HF_PROBE_BINS)

    sw_cs = [
        (
            array.array("d", [HANN_128[i] * math.cos(2.0 * math.pi * k * i / FRAME_W) for i in range(FRAME_W)]),
            array.array("d", [HANN_128[i] * math.sin(2.0 * math.pi * k * i / FRAME_W) for i in range(FRAME_W)]),
        )
        for k in active_sw_probes
    ]
    hf_cs = [
        (
            array.array("d", [HANN_128[i] * math.cos(2.0 * math.pi * k * i / FRAME_W) for i in range(FRAME_W)]),
            array.array("d", [HANN_128[i] * math.sin(2.0 * math.pi * k * i / FRAME_W) for i in range(FRAME_W)]),
        )
        for k in active_hf_probes
    ]

    probe_scale = 2.0 / (SAMPLE_RATE * 48.0) * inv_fs2
    sw_scale = probe_scale / len(active_sw_probes)
    hf_scale = probe_scale / len(active_hf_probes)
    sumprod = _sumprod

    e_sw = [0.0] * N_FRAMES
    e_hf = [0.0] * N_FRAMES
    for j in range(N_FRAMES):
        fr = samples[j * FRAME_W : (j + 1) * FRAME_W]
        es = 0.0
        for cc, ss in sw_cs:
            re = sumprod(fr, cc)
            im = sumprod(fr, ss)
            es += re * re + im * im
        eh = 0.0
        for cc, ss in hf_cs:
            re = sumprod(fr, cc)
            im = sumprod(fr, ss)
            eh += re * re + im * im
        e_sw[j] = es * sw_scale
        e_hf[j] = eh * hf_scale

    bg_sw = max(median(e_sw), EPS)
    bg_hf = max(median(e_hf), EPS)
    candidates: list[tuple[float, int]] = []
    for j in range(263, 22237):
        snr_s = 10.0 * math.log10(max(e_sw[j], EPS) / bg_sw)
        snr_h = 10.0 * math.log10(max(e_hf[j], EPS) / bg_hf)
        sc = snr_s if snr_s >= snr_h else snr_h
        if sc >= 12.0:
            candidates.append((sc, j))

    candidates.sort(key=lambda item: (-item[0], item[1]))
    accepted_frames: list[int] = []
    blocked = bytearray(N_FRAMES)
    for _sc, j in candidates:
        if blocked[j]:
            continue
        accepted_frames.append(j)
        lo = max(0, j - 8)
        hi = min(N_FRAMES, j + 9)
        for u in range(lo, hi):
            blocked[u] = 1
    accepted_frames.sort()

    # 256-sample full-band classification for each accepted frame
    mask_256 = [
        any(abs(187.5 * m - fp) <= 187.5 for fp in tonal_freqs_hz) for m in range(129)
    ]
    lf_bins_256 = [m for m in range(3, 9) if not mask_256[m]] or list(range(3, 9))
    sw_bins_256 = [m for m in range(11, 86) if not mask_256[m]] or list(range(11, 86))
    hf_bins_256 = [m for m in range(86, 126) if not mask_256[m]] or list(range(86, 126))
    peak_bins_256 = [m for m in range(6, 126) if not mask_256[m]] or list(range(6, 126))
    sw_has_unmasked = any(not mask_256[m] for m in range(11, 86))

    psd_scale_256 = 1.0 / (SAMPLE_RATE * 96.0)
    events: list[dict] = []
    for j in accepted_frames:
        st = FRAME_W * j - 64
        seg_i = samples[st : st + 256]
        seg_x = [v * inv_fs for v in seg_i]
        mu = sum(seg_x) / 256.0
        win = [(seg_x[i] - mu) * HANN_256[i] for i in range(256)]
        spec = rfft_real(win)
        s_psd = [0.0] * 129
        for m in range(129):
            c = spec[m]
            pwr = (c.real * c.real + c.imag * c.imag) * psd_scale_256
            if 0 < m < 128:
                pwr *= 2.0
            s_psd[m] = pwr

        p_lf = sum(s_psd[m] for m in lf_bins_256) / len(lf_bins_256)
        p_sw = sum(s_psd[m] for m in sw_bins_256) / len(sw_bins_256)
        p_hf = sum(s_psd[m] for m in hf_bins_256) / len(hf_bins_256)

        s_sw_clean = [
            0.0 if (sw_has_unmasked and mask_256[m]) else s_psd[m] for m in range(129)
        ]
        sw_sum = sum(s_sw_clean[m] for m in range(11, 86))
        max_3bin = max(
            s_sw_clean[m] + s_sw_clean[m + 1] + s_sw_clean[m + 2] for m in range(11, 84)
        )
        tonal_conc_3bin = max_3bin / max(sw_sum, EPS)

        sw_over_hf_db = 10.0 * math.log10(max(p_sw, EPS) / max(p_hf, EPS))
        sw_over_lf_db = 10.0 * math.log10(max(p_sw, EPS) / max(p_lf, EPS))

        best_m = peak_bins_256[0]
        best_val = s_psd[best_m]
        for m in peak_bins_256[1:]:
            if s_psd[m] > best_val:
                best_val = s_psd[m]
                best_m = m
        peak_freq_khz = 0.1875 * best_m

        band_snr_sw_db = 10.0 * math.log10(max(p_sw, EPS) / max(w_sw_bg_clean, EPS))
        band_snr_hf_db = 10.0 * math.log10(max(p_hf, EPS) / max(w_hf_bg_clean, EPS))
        local_imp_sw_db = 10.0 * math.log10(max(e_sw[j], EPS) / max(median(e_sw[j - 60 : j - 10]), EPS))
        local_imp_hf_db = 10.0 * math.log10(max(e_hf[j], EPS) / max(median(e_hf[j - 60 : j - 10]), EPS))

        if (
            band_snr_sw_db >= 10.0
            and sw_over_hf_db >= 3.0
            and sw_over_lf_db >= 3.0
            and 2.0 <= peak_freq_khz <= 16.0
            and local_imp_sw_db >= 8.0
            and tonal_conc_3bin <= 0.35
        ):
            label = "SW_CLICK"
            y_bp = bandpass_real(seg_x, tonal_freqs_hz)
            best_n = 64
            best_amp = abs(y_bp[64])
            for idx_n in range(65, 192):
                a = abs(y_bp[idx_n])
                if a > best_amp:
                    best_amp = a
                    best_n = idx_n
            p_k = st + best_n
        else:
            if band_snr_sw_db >= 10.0 and local_imp_sw_db >= 8.0 and tonal_conc_3bin > 0.35:
                label = "TONAL_TRANSIENT"
            elif (
                band_snr_hf_db >= 10.0
                and sw_over_hf_db < 0.0
                and peak_freq_khz >= 16.0
                and local_imp_hf_db >= 8.0
            ):
                label = "HF_CLICK"
            else:
                label = "OTHER_TRANSIENT"
            best_n = 64
            best_amp = abs(seg_x[64] - mu)
            for idx_n in range(65, 192):
                a = abs(seg_x[idx_n] - mu)
                if a > best_amp:
                    best_amp = a
                    best_n = idx_n
            p_k = st + best_n

        events.append({
            "j": j,
            "p_k": p_k,
            "t_k": p_k / SAMPLE_RATE,
            "label": label,
            "band_snr_sw_db": band_snr_sw_db,
            "sw_over_hf_db": sw_over_hf_db,
            "sw_over_lf_db": sw_over_lf_db,
            "peak_freq_khz": peak_freq_khz,
            "tonal_conc_3bin": tonal_conc_3bin,
        })

    # Module 4: Clock-locked tick screen and candidate SW trains
    all_times = sorted(ev["t_k"] for ev in events)
    sw_events = sorted([ev for ev in events if ev["label"] == "SW_CLICK"], key=lambda e: e["p_k"])
    sw_times = [ev["t_k"] for ev in sw_events]
    tick_all, r1_all, p_all = check_clock_tick(all_times)
    tick_sw, r1_sw, p_sw_ray = check_clock_tick(sw_times)
    clock_locked_tick = tick_all or tick_sw

    retained_sw: list[dict] = []
    for ev in sw_events:
        if not retained_sw or (ev["t_k"] - retained_sw[-1]["t_k"]) >= 0.250:
            retained_sw.append(ev)

    # Partition retained_sw into maximal trains with adjacent ICI in [0.35, 2.50] s
    raw_trains: list[list[dict]] = []
    if retained_sw:
        cur = [retained_sw[0]]
        for ev in retained_sw[1:]:
            dt = ev["t_k"] - cur[-1]["t_k"]
            if 0.35 <= dt <= 2.50:
                cur.append(ev)
            else:
                raw_trains.append(cur)
                cur = [ev]
        raw_trains.append(cur)

    trains_out: list[dict] = []
    n_train_clock_tick = 0
    n_train_irregular = 0
    bound_ms = 435.0 if sensor_depth_m >= 150 else 75.0

    for tr in raw_trains:
        if len(tr) < 6:
            continue
        icis = [tr[i + 1]["t_k"] - tr[i]["t_k"] for i in range(len(tr) - 1)]
        med_ici = median(icis)
        if not (0.35 <= med_ici <= 2.50):
            continue
        mean_ici = sum(icis) / len(icis)
        cv_ici = stdev_sample(icis) / max(mean_ici, EPS)
        iqr_ici = iqr(icis)
        near_int = min(abs(med_ici - p) for p in (0.5, 1.0, 1.5, 2.0, 2.5)) <= 0.005
        if cv_ici < 0.015 or (near_int and iqr_ici <= 0.005):
            n_train_clock_tick += 1
            continue
        if cv_ici > 0.35:
            n_train_irregular += 1
            continue

        tempo_class = "SLOW_TRAIN" if med_ici >= 1.10 else "USUAL_TRAIN"

        # Module 5: IPI (2.0-9.0 ms) and surface-echo depth-bound test
        ranked = sorted(tr, key=lambda e: (-e["band_snr_sw_db"], e["p_k"]))[:30]
        sel_clicks = sorted(ranked, key=lambda e: e["p_k"])

        # 5.1 Multipulse IPI (1,024-pt Hilbert envelope autocorrelation)
        r_list: list[list[float]] = []
        for ev in sel_clicks:
            pk = ev["p_k"]
            seg_x = [samples[i] * inv_fs for i in range(pk - 128, pk + 896)]
            env = hilbert_bp_env(seg_x, tonal_freqs_hz)
            r_list.append(autocorr_fft_norm(env, 512))

        k_sel = len(r_list)
        r_mean = [sum(r_list[k][tau] for k in range(k_sel)) / k_sel for tau in range(513)]
        even_idx = [k for k in range(0, k_sel, 2)]
        odd_idx = [k for k in range(1, k_sel, 2)]
        r_even = [sum(r_list[k][tau] for k in even_idx) / len(even_idx) for tau in range(513)]
        r_odd = [sum(r_list[k][tau] for k in odd_idx) / len(odd_idx) for tau in range(513)]

        def detrend_ipi(r_arr: list[float]) -> list[float]:
            out = []
            for tau in range(96, 433):
                flank_sum = sum(r_arr[tau - 24 : tau - 6]) + sum(r_arr[tau + 7 : tau + 25])
                out.append(r_arr[tau] - flank_sum / 36.0)
            return out

        d_mean = detrend_ipi(r_mean)
        d_even = detrend_ipi(r_even)
        d_odd = detrend_ipi(r_odd)
        d_med = median(d_mean)
        d_sig = max(mad_sigma(d_mean), EPS)
        z_ipi = [(v - d_med) / d_sig for v in d_mean]

        best_i = 0
        for i in range(1, len(z_ipi)):
            if z_ipi[i] > z_ipi[best_i]:
                best_i = i
        z_ipi_max = z_ipi[best_i]
        ipi_ms = (96 + best_i) / 48.0

        best_e = 0
        for i in range(1, len(d_even)):
            if d_even[i] > d_even[best_e]:
                best_e = i
        ipi_even_ms = (96 + best_e) / 48.0

        best_o = 0
        for i in range(1, len(d_odd)):
            if d_odd[i] > d_odd[best_o]:
                best_o = i
        ipi_odd_ms = (96 + best_o) / 48.0

        ipi_confirmed = (z_ipi_max >= 5.0) and (abs(ipi_odd_ms - ipi_even_ms) <= 0.15)

        # 5.2 Physical surface-echo depth-bound test (32,768-pt envelope, 1,024 bins of 32 samples)
        retained_times = [ev["t_k"] for ev in retained_sw]
        click_bins: list[tuple[list[float], float]] = []
        for ev in sel_clicks:
            pk = ev["p_k"]
            tk = ev["t_k"]
            t_next = tk + 1.0
            for rt in retained_times:
                if rt - tk >= 0.35:
                    t_next = rt
                    break
            valid_end_ms = (t_next - tk) * 1000.0 - 40.0
            seg_x = [samples[i] * inv_fs for i in range(pk - 256, pk + 32512)]
            env_e = hilbert_bp_env(seg_x, tonal_freqs_hz)
            bins_rms = [0.0] * 1024
            for b in range(1024):
                sub = env_e[32 * b : 32 * (b + 1)]
                bins_rms[b] = math.sqrt(_sumprod(sub, sub) / 32.0)
            direct_pk = max(max(bins_rms[6:15]), EPS)
            inv_dp = 1.0 / direct_pk
            click_bins.append(([v * inv_dp for v in bins_rms], valid_end_ms))

        e_stack: list[float | None] = [None] * 1024
        for b in range(1024):
            lag_ms = (b - 8 + 0.5) * (32.0 / 48.0)
            vals = [cb[b] for cb, vend in click_bins if lag_ms < vend]
            if len(vals) >= 4:
                e_stack[b] = median(vals)

        valid_b: list[int] = []
        e_det_map: dict[int, float] = {}
        for b in range(26, 997):
            if e_stack[b] is None:
                continue
            flanks: list[float] = []
            ok_flank = True
            for u in range(b - 18, b - 3):
                if e_stack[u] is None:
                    ok_flank = False
                    break
                flanks.append(e_stack[u])  # type: ignore[arg-type]
            if not ok_flank:
                continue
            for u in range(b + 4, b + 19):
                if e_stack[u] is None:
                    ok_flank = False
                    break
                flanks.append(e_stack[u])  # type: ignore[arg-type]
            if not ok_flank:
                continue
            e_det_map[b] = e_stack[b] - sum(flanks) / 30.0  # type: ignore[operator]
            valid_b.append(b)

        z_in = -math.inf
        lag_in_ms = -1.0
        z_out = -math.inf
        lag_out_ms = -1.0
        if valid_b:
            det_vals = [e_det_map[b] for b in valid_b]
            ed_med = median(det_vals)
            ed_sig = max(mad_sigma(det_vals), EPS)
            for b in valid_b:
                z_val = (e_det_map[b] - ed_med) / ed_sig
                lag_ms = (b - 8 + 0.5) * (32.0 / 48.0)
                if lag_ms <= bound_ms:
                    if z_val > z_in:
                        z_in = z_val
                        lag_in_ms = lag_ms
                else:
                    if z_val > z_out:
                        z_out = z_val
                        lag_out_ms = lag_ms

        if (z_out > -math.inf) and z_out >= 6.0 and z_out > z_in:
            echo_status = "ECHO_BOUND_VIOLATION"
        elif (z_in > -math.inf) and z_in >= 6.0:
            echo_status = "ECHO_PHYSICAL_PASS"
        else:
            echo_status = "ECHO_ABSENT"

        trains_out.append({
            "utc_date": meta["utc_date"],
            "stratum": meta["stratum"],
            "sonobuoy_number": meta["sonobuoy_number"],
            "filename": meta["filename"],
            "hw_integrity_ok": hw_integrity_ok,
            "t_start_s": tr[0]["t_k"],
            "t_end_s": tr[-1]["t_k"],
            "n_clicks": len(tr),
            "tempo_class": tempo_class,
            "median_ici_s": med_ici,
            "cv_ici": cv_ici,
            "iqr_ici_s": iqr_ici,
            "med_snr_sw_db": median([e["band_snr_sw_db"] for e in tr]),
            "med_sw_hf_db": median([e["sw_over_hf_db"] for e in tr]),
            "med_peak_khz": median([e["peak_freq_khz"] for e in tr]),
            "med_tonal_conc": median([e["tonal_conc_3bin"] for e in tr]),
            "ipi_ms": ipi_ms,
            "z_ipi_max": z_ipi_max,
            "ipi_even_ms": ipi_even_ms,
            "ipi_odd_ms": ipi_odd_ms,
            "ipi_confirmed": ipi_confirmed,
            "bound_ms": bound_ms,
            "z_in": z_in,
            "lag_in_ms": lag_in_ms,
            "z_out": z_out,
            "lag_out_ms": lag_out_ms,
            "echo_status": echo_status,
        })

    n_sw = sum(1 for e in events if e["label"] == "SW_CLICK")
    n_tonal_tr = sum(1 for e in events if e["label"] == "TONAL_TRANSIENT")
    n_hf = sum(1 for e in events if e["label"] == "HF_CLICK")
    n_other = sum(1 for e in events if e["label"] == "OTHER_TRANSIENT")

    return {
        "slice_index": int(meta["slice_index"]),
        "utc_date": meta["utc_date"],
        "stratum": meta["stratum"],
        "sonobuoy_number": int(meta["sonobuoy_number"]),
        "sonobuoy_model": meta["sonobuoy_model"],
        "sonobuoy_setting": meta["sonobuoy_setting"],
        "water_depth_m": int(meta["water_depth_m"]),
        "sensor_depth_m": sensor_depth_m,
        "age_slot": meta["age_slot"],
        "filename": meta["filename"],
        "bps": bps,
        "header_ok": header_ok,
        "dc_ppm": dc_ppm,
        "dc_fail": dc_fail,
        "rms_dbfs": rms_dbfs,
        "peak_dbfs": peak_dbfs,
        "clip_exact_n": clip_exact_n,
        "clip_99_n": clip_99_n,
        "clip_fail": clip_fail,
        "flatline_1ms_n": flatline_1ms_n,
        "max_flatline_run_ms": max_flatline_run_ms,
        "dropout_fail": dropout_fail,
        "sust_p10_db": sust_p10_db,
        "sust_p50_db": sust_p50_db,
        "sust_p90_db": sust_p90_db,
        "sust_span_db": sust_span_db,
        "vhf_step_max_db": vhf_step_max_db,
        "vhf_mute_drop_n": vhf_mute_drop_n,
        "vhf_static_burst_n": vhf_static_burst_n,
        "vhf_dropout_fail": vhf_dropout_fail,
        "band_vlf": band_vlf,
        "band_omni": band_omni,
        "band_sw_low": band_sw_low,
        "band_sw_mid": band_sw_mid,
        "band_sw_high": band_sw_high,
        "band_hf": band_hf,
        "bw_20db_khz": bw_20db_khz,
        "bw_30db_khz": bw_30db_khz,
        "narrowband_fail": narrowband_fail,
        "n_tonal_lines": len(tonal_peaks),
        "n_strong_tonal_lines": len(strong_tonal_peaks),
        "max_tonal_prom_db": max_tonal_prom_db,
        "max_tonal_khz": max_tonal_khz,
        "difar_7p5_prom_db": difar_7p5_prom_db,
        "difar_15p0_prom_db": difar_15p0_prom_db,
        "difar_pilot_detected": difar_pilot_detected,
        "tonal_power_frac_sw": tonal_power_frac_sw,
        "tonal_fail": tonal_fail,
        "hw_integrity_ok": hw_integrity_ok,
        "n_active_sw_probes": len(active_sw_probes),
        "n_active_hf_probes": len(active_hf_probes),
        "n_accepted_peaks": len(events),
        "n_sw_clicks": n_sw,
        "n_tonal_transients": n_tonal_tr,
        "n_hf_clicks": n_hf,
        "n_other_transients": n_other,
        "clock_locked_tick": clock_locked_tick,
        "r1_all": r1_all,
        "r1_sw": r1_sw,
        "n_train_clock_tick": n_train_clock_tick,
        "n_train_irregular": n_train_irregular,
        "trains": trains_out,
    }


def evaluate_verdict(file_results: list[dict]) -> dict:
    n_total = len(file_results)
    n_hw_fail_all = sum(1 for r in file_results if not r["hw_integrity_ok"])
    deep_53f_co = [r for r in file_results if r["stratum"] == "DEEP_53F_CO"]
    n_hw_fail_53f_co = sum(1 for r in deep_53f_co if not r["hw_integrity_ok"])
    n_clock_tick = sum(1 for r in file_results if r["clock_locked_tick"])
    all_trains = [tr for r in file_results for tr in r["trains"]]
    n_echo_viol = sum(1 for tr in all_trains if tr["echo_status"] == "ECHO_BOUND_VIOLATION")

    clean_deep_train_dates = sorted({
        r["utc_date"]
        for r in file_results
        if r["water_depth_m"] >= 1000 and r["hw_integrity_ok"] and len(r["trains"]) > 0
    })
    clean_deep_confirmed_dates = sorted({
        r["utc_date"]
        for r in file_results
        if r["water_depth_m"] >= 1000
        and r["hw_integrity_ok"]
        and any(tr["ipi_confirmed"] or tr["echo_status"] == "ECHO_PHYSICAL_PASS" for tr in r["trains"])
    })
    any_deep_train_dates = sorted({
        r["utc_date"]
        for r in file_results
        if r["water_depth_m"] >= 1000 and len(r["trains"]) > 0
    })
    shallow_train_dates = sorted({
        r["utc_date"]
        for r in file_results
        if r["water_depth_m"] < 500 and len(r["trains"]) > 0
    })

    hw_triggers: list[str] = []
    if n_hw_fail_53f_co >= 4:
        hw_triggers.append(f"DEEP_53F_CO_hw_fail={n_hw_fail_53f_co}/13>=4")
    if n_hw_fail_all >= 12:
        hw_triggers.append(f"ALL_hw_fail={n_hw_fail_all}/{n_total}>=12")
    if n_clock_tick >= 6:
        hw_triggers.append(f"CLOCK_LOCKED_TICK={n_clock_tick}/{n_total}>=6")
    if n_echo_viol >= 2:
        hw_triggers.append(f"ECHO_BOUND_VIOLATION={n_echo_viol}>=2")

    if hw_triggers:
        verdict = "HARDWARE_OR_UNSUITABLE"
    elif len(clean_deep_train_dates) >= 3 and len(clean_deep_confirmed_dates) >= 2:
        verdict = "USABLE_ARCHIVE"
    else:
        verdict = "LOW_YIELD_ARCHIVE"

    return {
        "verdict": verdict,
        "hw_triggers": hw_triggers,
        "n_total": n_total,
        "n_hw_fail_all": n_hw_fail_all,
        "n_hw_fail_53f_co": n_hw_fail_53f_co,
        "n_clock_tick": n_clock_tick,
        "n_echo_viol": n_echo_viol,
        "n_trains_all": len(all_trains),
        "n_usual_trains": sum(1 for tr in all_trains if tr["tempo_class"] == "USUAL_TRAIN"),
        "n_slow_trains": sum(1 for tr in all_trains if tr["tempo_class"] == "SLOW_TRAIN"),
        "n_ipi_confirmed": sum(1 for tr in all_trains if tr["ipi_confirmed"]),
        "n_echo_pass": sum(1 for tr in all_trains if tr["echo_status"] == "ECHO_PHYSICAL_PASS"),
        "clean_deep_train_dates": clean_deep_train_dates,
        "clean_deep_confirmed_dates": clean_deep_confirmed_dates,
        "any_deep_train_dates": any_deep_train_dates,
        "shallow_train_dates": shallow_train_dates,
    }


def fmt_z(z: float) -> str:
    if z == -math.inf:
        return "NA"
    return f"{z:.2f}"


def fmt_lag(lag: float) -> str:
    if lag < 0.0:
        return "NA"
    return f"{lag:.2f}"


def format_summary(file_results: list[dict], verdict_info: dict) -> str:
    lines: list[str] = []
    lines.append("NOAA AFSC GOALS 2013 (ga13_gl01) Blind 24-Minute Intake Pilot Summary")
    lines.append("protocol=prespecified_v1 sample_rate_hz=48000 slice_duration_s=60.000000 slices=24")
    lines.append(f"VERDICT={verdict_info['verdict']}")
    triggers_str = ",".join(verdict_info["hw_triggers"]) if verdict_info["hw_triggers"] else "NONE"
    lines.append(
        f"VERDICT_GATES hw_fail_53f_co={verdict_info['n_hw_fail_53f_co']}/13 "
        f"hw_fail_all={verdict_info['n_hw_fail_all']}/24 "
        f"clock_tick={verdict_info['n_clock_tick']}/24 "
        f"echo_viol={verdict_info['n_echo_viol']} "
        f"clean_deep_train_dates={len(verdict_info['clean_deep_train_dates'])} "
        f"clean_deep_confirmed_dates={len(verdict_info['clean_deep_confirmed_dates'])} "
        f"any_deep_train_dates={len(verdict_info['any_deep_train_dates'])} "
        f"shallow_train_dates={len(verdict_info['shallow_train_dates'])} "
        f"triggers={triggers_str}"
    )
    lines.append(
        f"TOTAL_TRAINS all={verdict_info['n_trains_all']} "
        f"usual={verdict_info['n_usual_trains']} "
        f"slow={verdict_info['n_slow_trains']} "
        f"ipi_confirmed={verdict_info['n_ipi_confirmed']} "
        f"echo_pass={verdict_info['n_echo_pass']} "
        f"echo_viol={verdict_info['n_echo_viol']}"
    )

    lines.append("SECTION_STRATA")
    for strat in ("DEEP_53F_CO", "DEEP_53F_DF", "DEEP_77C", "SHALLOW_77C"):
        sub = [r for r in file_results if r["stratum"] == strat]
        n_s = len(sub)
        n_ok = sum(1 for r in sub if r["hw_integrity_ok"])
        n_clip = sum(1 for r in sub if r["clip_fail"])
        n_drop = sum(1 for r in sub if r["dropout_fail"])
        n_vhf = sum(1 for r in sub if r["vhf_dropout_fail"])
        n_nb = sum(1 for r in sub if r["narrowband_fail"])
        n_ton = sum(1 for r in sub if r["tonal_fail"])
        n_difar = sum(1 for r in sub if r["difar_pilot_detected"])
        n_tick = sum(1 for r in sub if r["clock_locked_tick"])
        med_bw20 = median([r["bw_20db_khz"] for r in sub])
        med_bw30 = median([r["bw_30db_khz"] for r in sub])
        med_d75 = median([r["difar_7p5_prom_db"] for r in sub])
        med_d15 = median([r["difar_15p0_prom_db"] for r in sub])
        med_tfrac = median([r["tonal_power_frac_sw"] for r in sub])
        tot_sw = sum(r["n_sw_clicks"] for r in sub)
        tot_tr = sum(len(r["trains"]) for r in sub)
        lines.append(
            f"STRATUM name={strat} n={n_s} hw_ok={n_ok}/{n_s} "
            f"clip_fail={n_clip} drop_fail={n_drop} vhf_fail={n_vhf} nb_fail={n_nb} tonal_fail={n_ton} "
            f"difar_pilot={n_difar}/{n_s} clock_tick={n_tick} "
            f"med_bw20_khz={med_bw20:.1f} med_bw30_khz={med_bw30:.1f} "
            f"med_difar7p5_db={med_d75:.2f} med_difar15_db={med_d15:.2f} "
            f"med_tonal_frac={med_tfrac:.4f} sw_clicks={tot_sw} sw_trains={tot_tr}"
        )

    lines.append("SECTION_AGE")
    for age in ("early", "mid"):
        sub = [r for r in file_results if r["age_slot"] == age]
        n_s = len(sub)
        n_ok = sum(1 for r in sub if r["hw_integrity_ok"])
        n_vhf = sum(1 for r in sub if r["vhf_dropout_fail"])
        med_span = median([r["sust_span_db"] for r in sub])
        med_rms = median([r["rms_dbfs"] for r in sub])
        lines.append(
            f"AGE slot={age} n={n_s} hw_ok={n_ok}/{n_s} vhf_fail={n_vhf} "
            f"med_sust_span_db={med_span:.2f} med_rms_dbfs={med_rms:.2f}"
        )

    lines.append("SECTION_FILES_INTEGRITY")
    for r in file_results:
        lines.append(
            f"FILE_HW idx={r['slice_index']:02d} date={r['utc_date']} stratum={r['stratum']} "
            f"sb={r['sonobuoy_number']} age={r['age_slot']} bps={r['bps']} "
            f"hdr_ok={int(r['header_ok'])} hw_ok={int(r['hw_integrity_ok'])} "
            f"dc_ppm={r['dc_ppm']:.1f} rms_db={r['rms_dbfs']:.2f} peak_db={r['peak_dbfs']:.2f} "
            f"clip_ex={r['clip_exact_n']} clip_99={r['clip_99_n']} "
            f"flat_ms={r['flatline_1ms_n']} max_flat={r['max_flatline_run_ms']} "
            f"sust_p50={r['sust_p50_db']:.2f} sust_span={r['sust_span_db']:.2f} "
            f"vhf_step={r['vhf_step_max_db']:.2f} mute_n={r['vhf_mute_drop_n']} burst_n={r['vhf_static_burst_n']} "
            f"flags=dc:{int(r['dc_fail'])},clip:{int(r['clip_fail'])},drop:{int(r['dropout_fail'])},"
            f"vhf:{int(r['vhf_dropout_fail'])},nb:{int(r['narrowband_fail'])},ton:{int(r['tonal_fail'])}"
        )

    lines.append("SECTION_FILES_SPECTRUM")
    for r in file_results:
        lines.append(
            f"FILE_SPEC idx={r['slice_index']:02d} date={r['utc_date']} stratum={r['stratum']} "
            f"vlf={r['band_vlf']:.2f} omni={r['band_omni']:.2f} "
            f"sw_lo={r['band_sw_low']:.2f} sw_mid={r['band_sw_mid']:.2f} "
            f"sw_hi={r['band_sw_high']:.2f} hf={r['band_hf']:.2f} "
            f"bw20={r['bw_20db_khz']:.1f} bw30={r['bw_30db_khz']:.1f} "
            f"ton_n={r['n_tonal_lines']} ton_hi={r['n_strong_tonal_lines']} "
            f"max_ton_db={r['max_tonal_prom_db']:.2f} max_ton_khz={r['max_tonal_khz']:.3f} "
            f"d7p5_db={r['difar_7p5_prom_db']:.2f} d15_db={r['difar_15p0_prom_db']:.2f} "
            f"difar={int(r['difar_pilot_detected'])} ton_frac={r['tonal_power_frac_sw']:.4f}"
        )

    lines.append("SECTION_FILES_EVENTS")
    for r in file_results:
        lines.append(
            f"FILE_EVT idx={r['slice_index']:02d} date={r['utc_date']} stratum={r['stratum']} "
            f"probes={r['n_active_sw_probes']}/{r['n_active_hf_probes']} "
            f"peaks={r['n_accepted_peaks']} sw={r['n_sw_clicks']} "
            f"tonal_tr={r['n_tonal_transients']} hf={r['n_hf_clicks']} other={r['n_other_transients']} "
            f"tick={int(r['clock_locked_tick'])} r1_all={r['r1_all']:.4f} r1_sw={r['r1_sw']:.4f} "
            f"rej_tick={r['n_train_clock_tick']} rej_irreg={r['n_train_irregular']} "
            f"trains={len(r['trains'])}"
        )

    lines.append("SECTION_TRAINS")
    all_trains = [tr for r in file_results for tr in r["trains"]]
    if not all_trains:
        lines.append("TRAIN NONE")
    else:
        for t_idx, tr in enumerate(all_trains, 1):
            lines.append(
                f"TRAIN id={t_idx:02d} date={tr['utc_date']} stratum={tr['stratum']} "
                f"sb={tr['sonobuoy_number']} hw_ok={int(tr['hw_integrity_ok'])} "
                f"tempo={tr['tempo_class']} t0={tr['t_start_s']:.3f} t1={tr['t_end_s']:.3f} "
                f"n={tr['n_clicks']} med_ici={tr['median_ici_s']:.4f} cv={tr['cv_ici']:.4f} "
                f"iqr={tr['iqr_ici_s']:.4f} snr={tr['med_snr_sw_db']:.2f} "
                f"sw_hf={tr['med_sw_hf_db']:.2f} pk_khz={tr['med_peak_khz']:.3f} "
                f"tconc={tr['med_tonal_conc']:.4f} "
                f"ipi_ms={tr['ipi_ms']:.4f} z_ipi={tr['z_ipi_max']:.2f} "
                f"ipi_ev={tr['ipi_even_ms']:.4f} ipi_od={tr['ipi_odd_ms']:.4f} "
                f"ipi_ok={int(tr['ipi_confirmed'])} "
                f"bound={tr['bound_ms']:.1f} z_in={fmt_z(tr['z_in'])} lag_in={fmt_lag(tr['lag_in_ms'])} "
                f"z_out={fmt_z(tr['z_out'])} lag_out={fmt_lag(tr['lag_out_ms'])} "
                f"echo={tr['echo_status']}"
            )
    return "\n".join(lines) + "\n"


def _make_base_noise(rng: random.Random, amp: int = 350) -> array.array:
    return array.array("h", [rng.randint(-amp, amp) for _ in range(SLICE_SAMPLES)])


def _add_click(samples: array.array, pos: int, amp: float, f0_hz: float, sigma_s: float) -> None:
    half = int(round(3.5 * sigma_s * SAMPLE_RATE))
    start = max(0, pos - half)
    end = min(SLICE_SAMPLES, pos + half + 1)
    for idx in range(start, end):
        dt = (idx - pos) / SAMPLE_RATE
        env = math.exp(-0.5 * (dt / sigma_s) * (dt / sigma_s))
        v = int(round(amp * env * math.cos(2.0 * math.pi * f0_hz * dt)))
        nv = samples[idx] + v
        if nv > 32767:
            nv = 32767
        elif nv < -32768:
            nv = -32768
        samples[idx] = nv


def run_self_test() -> None:
    """Comprehensive synthetic unit tests covering every module without assert."""
    dummy_meta = {
        "slice_index": "1",
        "utc_date": "2013-06-25",
        "stratum": "DEEP_53F_CO",
        "sonobuoy_number": "1",
        "sonobuoy_model": "53F",
        "sonobuoy_setting": "co-of",
        "water_depth_m": "3500",
        "sensor_depth_m": "304",
        "age_slot": "early",
        "filename": "SYNTH.flac",
    }

    # Test 1: Planted broadband sperm whale train with 6.25 ms IPI + 180 ms surface echo + slow ICI (~1.35 s)
    rng = random.Random(20270102)
    s_sw = _make_base_noise(rng, 250)
    t_cur = 3.2
    for k in range(25):
        pos = int(round(t_cur * SAMPLE_RATE))
        if pos + 20_000 >= SLICE_SAMPLES:
            break
        # Broadband click: superposition of 4.2, 6.8, 9.5, 12.1 kHz
        for f0, w_amp in ((4200.0, 5500.0), (6800.0, 7000.0), (9500.0, 5500.0), (12100.0, 3500.0)):
            _add_click(s_sw, pos, w_amp, f0, 0.00035)
            _add_click(s_sw, pos + 300, 0.55 * w_amp, f0, 0.00035)  # 300 / 48000 = 6.250 ms IPI
            _add_click(s_sw, pos + 8640, 0.35 * w_amp, f0, 0.00035)  # 8640 / 48000 = 180.0 ms echo (< 435 ms)
        t_cur += 1.35 + rng.uniform(-0.12, 0.12)
    res_sw = analyze_waveform(s_sw, 16, 304, True, dummy_meta)
    require(res_sw["hw_integrity_ok"], f"Test 1 failed hw_integrity_ok: {res_sw}")
    require(len(res_sw["trains"]) == 1, f"Test 1 expected 1 train, got {len(res_sw['trains'])}")
    tr1 = res_sw["trains"][0]
    require(tr1["tempo_class"] == "SLOW_TRAIN", f"Test 1 expected SLOW_TRAIN, got {tr1['tempo_class']}")
    require(tr1["ipi_confirmed"], f"Test 1 expected IPI_CONFIRMED: z={tr1['z_ipi_max']}, ipi={tr1['ipi_ms']}")
    require(abs(tr1["ipi_ms"] - 6.25) <= 0.10, f"Test 1 IPI off: {tr1['ipi_ms']}")
    require(tr1["echo_status"] == "ECHO_PHYSICAL_PASS", f"Test 1 expected ECHO_PHYSICAL_PASS: {tr1}")
    require(abs(tr1["lag_in_ms"] - 180.0) <= 3.0, f"Test 1 echo lag off: {tr1['lag_in_ms']}")

    # Test 2: DIFAR 7.5 kHz + 15.0 kHz strong pilot tones + tonal_fail
    rng2 = random.Random(20270103)
    s_difar = _make_base_noise(rng2, 200)
    for i in range(SLICE_SAMPLES):
        t = i / SAMPLE_RATE
        v = int(round(6000.0 * math.sin(2.0 * math.pi * 7500.0 * t) + 5000.0 * math.sin(2.0 * math.pi * 15000.0 * t)))
        s_difar[i] = max(-32768, min(32767, s_difar[i] + v))
    res_difar = analyze_waveform(s_difar, 16, 304, True, dummy_meta)
    require(res_difar["difar_pilot_detected"], f"Test 2 failed difar_pilot_detected: {res_difar['difar_7p5_prom_db']}")
    require(res_difar["tonal_fail"], f"Test 2 expected tonal_fail, got frac={res_difar['tonal_power_frac_sw']}")
    require(not res_difar["hw_integrity_ok"], "Test 2 expected hw_integrity_ok=False")

    # Test 3: Narrowband tonal transients (5 kHz pure ping) rejected as TONAL_TRANSIENT, NOT SW_CLICK
    rng3 = random.Random(20270104)
    s_tonal = _make_base_noise(rng3, 200)
    for k in range(20):
        pos = int(round((4.0 + k * 1.1) * SAMPLE_RATE))
        _add_click(s_tonal, pos, 14000.0, 5000.0, 0.0020)
    res_tonal = analyze_waveform(s_tonal, 16, 304, True, dummy_meta)
    require(res_tonal["n_tonal_transients"] >= 15, f"Test 3 expected >=15 TONAL_TRANSIENT, got {res_tonal['n_tonal_transients']}")
    require(res_tonal["n_sw_clicks"] == 0, f"Test 3 expected 0 SW_CLICK, got {res_tonal['n_sw_clicks']}")

    # Test 4: VHF carrier mute dropout + flatline + clipping detection
    rng4 = random.Random(20270105)
    s_bad = _make_base_noise(rng4, 600)
    for i in range(100_000, 102_000):  # 41.7 ms flatline zeros -> dropout_fail
        s_bad[i] = 0
    for i in range(200_000, 320_000):  # 2.5 s carrier mute -> vhf_dropout_fail
        s_bad[i] = 0
    for i in range(500_000, 500_400):  # 400 clipped samples -> clip_fail
        s_bad[i] = 32767
    res_bad = analyze_waveform(s_bad, 16, 304, True, dummy_meta)
    require(res_bad["dropout_fail"], "Test 4 expected dropout_fail")
    require(res_bad["vhf_dropout_fail"], "Test 4 expected vhf_dropout_fail")
    require(res_bad["clip_fail"], "Test 4 expected clip_fail")

    # Test 5: Clock-locked 1.000 s electronic broadband ticks rejected as CLOCK_LOCKED_TICK
    rng5 = random.Random(20270106)
    s_tick = _make_base_noise(rng5, 200)
    for k in range(25):
        pos = int((5.25 + k * 1.0) * SAMPLE_RATE) - 32
        for f0, w_amp in ((4200.0, 5000.0), (7100.0, 6000.0), (10500.0, 4500.0)):
            _add_click(s_tick, pos, w_amp, f0, 0.0003)
    res_tick = analyze_waveform(s_tick, 16, 304, True, dummy_meta)
    require(res_tick["clock_locked_tick"], "Test 5 expected clock_locked_tick=True")
    require(len(res_tick["trains"]) == 0, f"Test 5 expected 0 SW_TRAIN, got {len(res_tick['trains'])}")
    require(res_tick["n_train_clock_tick"] >= 1, "Test 5 expected TRAIN_CLOCK_TICK rejection")

    # Test 6: Next-click guard prevents fast 0.50 s ICI at 304 m depth from falsely triggering ECHO_BOUND_VIOLATION
    rng6 = random.Random(20270107)
    s_fast = _make_base_noise(rng6, 250)
    t_cur = 3.0
    for k in range(40):
        pos = int(round(t_cur * SAMPLE_RATE))
        if pos + 25_000 >= SLICE_SAMPLES:
            break
        for f0, w_amp in ((4200.0, 5500.0), (6800.0, 7000.0), (9500.0, 5500.0), (12100.0, 3500.0)):
            _add_click(s_fast, pos, w_amp, f0, 0.00035)
        t_cur += 0.50 + rng6.uniform(-0.02, 0.02)
    res_fast = analyze_waveform(s_fast, 16, 304, True, dummy_meta)
    require(len(res_fast["trains"]) == 1, f"Test 6 expected 1 USUAL_TRAIN, got {len(res_fast['trains'])}")
    require(res_fast["trains"][0]["echo_status"] != "ECHO_BOUND_VIOLATION", f"Test 6 false echo viol: {res_fast['trains'][0]}")

    # Test 7: FLAC encode -> STREAMINFO parse -> truncated prefix decode exact bit match
    with tempfile.TemporaryDirectory() as td:
        wp = Path(td) / "t.wav"
        fp = Path(td) / "t.flac"
        pp = Path(td) / "p.flac"
        with wave.open(str(wp), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(SAMPLE_RATE)
            raw_1m = s_sw.tobytes()
            wf.writeframes(raw_1m + raw_1m)  # 120 s
        subprocess.run(["flac", "-s", "-f", str(wp), "-o", str(fp)], check=True)
        full_b = fp.read_bytes()
        pp.write_bytes(full_b[: int(len(full_b) * 0.65)])
        si = parse_flac_streaminfo(pp)
        require(bool(si["valid"]) and si["bps"] == 16, f"Test 7 STREAMINFO failed: {si}")
        dec, ok = decode_flac_first_minute(pp, 16)
        require(ok and len(dec) == SLICE_SAMPLES and dec == s_sw, "Test 7 prefix FLAC decode mismatch")

        # Test 8: Fail-closed plan.md SHA-256, manifest.csv SHA-256, and duplicate-row guards (before any FLAC decoding)
        if PLAN_PATH.is_file() and MANIFEST_PATH.is_file():
            bad_plan = Path(td) / "bad_plan.md"
            bad_plan.write_bytes(PLAN_PATH.read_bytes() + b"\n")
            plan_err = ""
            try:
                verify_manifest_and_hashes(MANIFEST_PATH, Path(td), plan_path=bad_plan)
            except RuntimeError as exc:
                plan_err = str(exc)
            require("plan.md SHA-256 mismatch" in plan_err, f"Test 8 unexpected plan error: {plan_err!r}")

            with MANIFEST_PATH.open("r", encoding="utf-8", newline="") as mf:
                m_rows = list(csv.DictReader(mf))
                m_fields = list(m_rows[0].keys())

            # Mutated metadata column (e.g. file_rank) caught by manifest.csv SHA-256 before any FLAC check
            mod_rows = [dict(r) for r in m_rows]
            mod_rows[0]["file_rank"] = "9/9"
            mod_man = Path(td) / "mod_manifest.csv"
            with mod_man.open("w", encoding="utf-8", newline="") as bm:
                w = csv.DictWriter(bm, fieldnames=m_fields, lineterminator="\n")
                w.writeheader()
                w.writerows(mod_rows)
            msha_err = ""
            try:
                verify_manifest_and_hashes(mod_man, Path(td), plan_path=PLAN_PATH, check_manifest_sha=True)
            except RuntimeError as exc:
                msha_err = str(exc)
            require("manifest.csv SHA-256 mismatch" in msha_err, f"Test 8 unexpected manifest SHA error: {msha_err!r}")

            # Duplicate row 23->24 caught structurally even with check_manifest_sha=False
            dup_rows = [dict(r) for r in m_rows]
            dup_rows[23] = dict(dup_rows[22])
            dup_rows[23]["slice_index"] = "24"
            bad_man = Path(td) / "dup_manifest.csv"
            with bad_man.open("w", encoding="utf-8", newline="") as bm:
                w = csv.DictWriter(bm, fieldnames=m_fields, lineterminator="\n")
                w.writeheader()
                w.writerows(dup_rows)
            dup_err = ""
            try:
                verify_manifest_and_hashes(bad_man, Path(td), plan_path=PLAN_PATH, check_manifest_sha=False)
            except RuntimeError as exc:
                dup_err = str(exc)
            require("duplicate filename" in dup_err, f"Test 8 unexpected duplicate-row error: {dup_err!r}")

    print("SELF-TEST PASS: all 8 synthetic modules (SW/IPI/echo, DIFAR tones, narrowband rejection, VHF/clip/flatline, clock-tick, next-click guard, FLAC prefix decode, plan/manifest fail-closed guards) verified.")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Analyze NOAA AFSC GOALS 2013 blind 24-minute intake pilot.")
    ap.add_argument("--data-dir", type=Path, default=None, help="Directory holding the 24 cached FLAC slices (default: $WHALES_DATA_DIR).")
    ap.add_argument("--manifest", type=Path, default=MANIFEST_PATH, help="Path to manifest.csv.")
    ap.add_argument("--output", type=Path, default=SUMMARY_PATH, help="Path to summary.txt.")
    ap.add_argument("--no-write", action="store_true", help="Do not write summary.txt; print summary to stdout and verify zero diff if output exists.")
    ap.add_argument("--self-test", action="store_true", help="Run synthetic unit tests and exit.")
    args = ap.parse_args(argv)

    if args.self_test:
        run_self_test()
        return 0

    data_dir = args.data_dir
    if data_dir is None:
        env_dir = os.environ.get("WHALES_DATA_DIR", "").strip()
        require(bool(env_dir), "WHALES_DATA_DIR environment variable (or --data-dir) must be set")
        data_dir = Path(env_dir)

    rows = verify_manifest_and_hashes(args.manifest, data_dir)

    results: list[dict] = []
    for row in rows:
        fpath = data_dir / row["filename"]
        si = parse_flac_streaminfo(fpath)
        bps = int(si["bps"]) if si["bps"] in (16, 24) else 16
        header_ok = bool(si["valid"])
        if header_ok:
            samples, dec_ok = decode_flac_first_minute(fpath, bps)
            header_ok = header_ok and dec_ok
        else:
            samples = array.array("h", [0] * SLICE_SAMPLES)
        require(header_ok or len(samples) == SLICE_SAMPLES, f"decode failure on {row['filename']}")
        res = analyze_waveform(samples, bps, int(row["sensor_depth_m"]), header_ok, row)
        results.append(res)

    verdict_info = evaluate_verdict(results)
    summary_text = format_summary(results, verdict_info)

    if args.no_write:
        sys.stdout.write(summary_text)
        if args.output.is_file():
            existing = args.output.read_text(encoding="utf-8")
            require(existing == summary_text, f"--no-write diff detected against {args.output}")
        return 0

    args.output.write_text(summary_text, encoding="utf-8")
    sys.stdout.write(f"Wrote {args.output} ({len(summary_text.splitlines())} lines), VERDICT={verdict_info['verdict']}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
