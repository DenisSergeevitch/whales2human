#!/usr/bin/env python3
"""Blind 24-minute intake analyzer for NOAA ONMS American Samoa (onms/audio/as01).

Standard library only (Python 3.11+), plus the `flac` CLI decoder.
Zero `assert` statements: every invariant raises `RuntimeError` even under `-O`.
"""

from __future__ import annotations

import argparse
import array
import cmath
import csv
import hashlib
import itertools
import math
import operator
import os
import pathlib
import re
import statistics
import struct
import subprocess
import sys
import tempfile
import wave

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
PLAN_PATH = SCRIPT_DIR / "plan.md"
MANIFEST_PATH = SCRIPT_DIR / "manifest.csv"
SUMMARY_PATH = SCRIPT_DIR / "summary.txt"

PLAN_SHA256 = "7f13909365402e496f81fd2ba10ee4fe76b10815092c7fef6c3cbbe68d3960b0"
MANIFEST_SHA256 = "037c5929ef9878ad4e824b4fdb05828dad751abf7f1a2d77dde9c284bf263411"

EXPECTED_FILES = 24
EXPECTED_PREFIX_BYTES = 10_485_760
EXPECTED_SR = 48_000
EXPECTED_CHANNELS = 1
EXPECTED_BITS = 16
EXPECTED_SAMPLES = 2_880_000
EXPECTED_BYTE_RANGE = "bytes=0-10485759"
GCS_BASE_URL = "https://storage.googleapis.com/noaa-passive-bioacoustic/"

FACTORY_SENSITIVITY_DB = 176.1
WELCH_M = 4096
WELCH_L = 120
WELCH_STEP = 24_000
WELCH_DF = EXPECTED_SR / WELCH_M
WELCH_WIN_ENERGY = 0.375 * WELCH_M

PLAN_ROW_RE = re.compile(
    r"^\|\s*(\d{2})\s*\|\s*([^|]+?)\s*\|\s*(\d{4}-\d{2}-\d{2})\s*\|\s*(\d{2}:\d{2}:\d{2})\s*"
    r"\|\s*(\d)\s*\|\s*([^|]+?\.flac)\s*\|\s*(onms/audio/as01/[^|]+?\.flac)\s*\|\s*(\d+)\s*"
    r"\|\s*([^|]+?)\s*\|\s*(\d+)\s*\|\s*(bytes=0-10485759)\s*\|\s*([^|]+?)\s*\|$"
)


def _sumprod(a, b) -> float:
    return math.sumprod(a, b) if hasattr(math, "sumprod") else sum(x * y for x, y in zip(a, b))


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha256_file(path: pathlib.Path) -> tuple[int, str]:
    h = hashlib.sha256()
    total = 0
    with path.open("rb") as fh:
        while True:
            chunk = fh.read(1_048_576)
            if not chunk:
                break
            total += len(chunk)
            h.update(chunk)
    return total, h.hexdigest()


def _require_finite(val: float, label: str) -> float:
    if not isinstance(val, (int, float)) or math.isnan(val) or math.isinf(val):
        raise RuntimeError(f"Non-finite value for {label}: {val!r}")
    return float(val)


def _fmt_float(val: float | None, decimals: int) -> str:
    if val is None:
        return "NA"
    v = _require_finite(val, "formatted float")
    if abs(v) < 0.5 * (10.0 ** (-decimals)):
        v = 0.0
    return f"{v:.{decimals}f}"


def parse_plan_table(plan_text: str) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for line in plan_text.splitlines():
        m = PLAN_ROW_RE.match(line)
        if m:
            keys = (
                "idx",
                "deployment",
                "utc_date",
                "utc_start",
                "slot",
                "local_filename",
                "gcs_object",
                "full_bytes",
                "gcs_md5",
                "generation",
                "byte_range",
                "amsam_overlap",
            )
            rows.append(dict(zip(keys, m.groups())))
    if len(rows) != EXPECTED_FILES:
        raise RuntimeError(f"plan.md row count mismatch: expected {EXPECTED_FILES}, got {len(rows)}")
    return rows


def verify_inputs_pre_decode(
    plan_path: pathlib.Path,
    manifest_path: pathlib.Path,
    cache_dir: pathlib.Path,
    expected_plan_sha: str,
    expected_manifest_sha: str,
) -> list[dict[str, str]]:
    if not plan_path.is_file():
        raise RuntimeError(f"Missing plan.md at {plan_path.name}")
    plan_bytes = plan_path.read_bytes()
    plan_sha = _sha256_bytes(plan_bytes)
    if plan_sha != expected_plan_sha:
        raise RuntimeError(f"plan.md SHA-256 mismatch: expected {expected_plan_sha}, got {plan_sha}")
    plan_rows = parse_plan_table(plan_bytes.decode("utf-8"))

    if not manifest_path.is_file():
        raise RuntimeError(f"Missing manifest.csv at {manifest_path.name}")
    manifest_bytes = manifest_path.read_bytes()
    if b"\r" in manifest_bytes:
        raise RuntimeError("manifest.csv contains CR bytes (Unix LF required)")
    manifest_sha = _sha256_bytes(manifest_bytes)
    if manifest_sha != expected_manifest_sha:
        raise RuntimeError(
            f"manifest.csv SHA-256 mismatch: expected {expected_manifest_sha}, got {manifest_sha}"
        )

    reader = csv.DictReader(manifest_bytes.decode("utf-8").splitlines())
    manifest_rows = list(reader)
    if len(manifest_rows) != EXPECTED_FILES:
        raise RuntimeError(
            f"manifest.csv row count mismatch: expected {EXPECTED_FILES}, got {len(manifest_rows)}"
        )

    seen_names: set[str] = set()
    seen_dates: set[str] = set()
    seen_objs: set[str] = set()
    seen_idx: set[str] = set()

    for mrow, prow in zip(manifest_rows, plan_rows):
        fn = mrow.get("local_filename", "")
        dt = mrow.get("utc_date", "")
        obj = mrow.get("gcs_object", "")
        idx = mrow.get("idx", "")
        if fn in seen_names:
            raise RuntimeError(f"Duplicate local_filename in manifest.csv: {fn}")
        if dt in seen_dates:
            raise RuntimeError(f"Duplicate utc_date in manifest.csv: {dt}")
        if obj in seen_objs:
            raise RuntimeError(f"Duplicate gcs_object in manifest.csv: {obj}")
        if idx in seen_idx:
            raise RuntimeError(f"Duplicate idx in manifest.csv: {idx}")
        seen_names.add(fn)
        seen_dates.add(dt)
        seen_objs.add(obj)
        seen_idx.add(idx)

        for field in (
            "idx",
            "deployment",
            "utc_date",
            "utc_start",
            "slot",
            "local_filename",
            "gcs_object",
            "full_bytes",
            "gcs_md5",
            "generation",
            "byte_range",
            "amsam_overlap",
        ):
            if mrow.get(field) != prow.get(field):
                raise RuntimeError(
                    f"plan.md/manifest.csv mismatch on row {prow['idx']} field {field}: "
                    f"plan={prow.get(field)!r} manifest={mrow.get(field)!r}"
                )
        expected_url = GCS_BASE_URL + obj
        if mrow.get("url") != expected_url:
            raise RuntimeError(f"manifest.csv URL mismatch on row {idx}")
        if mrow.get("prefix_bytes") != str(EXPECTED_PREFIX_BYTES):
            raise RuntimeError(
                f"manifest.csv prefix_bytes mismatch on row {idx}: {mrow.get('prefix_bytes')!r}"
            )
        if mrow.get("byte_range") != EXPECTED_BYTE_RANGE:
            raise RuntimeError(f"manifest.csv byte_range mismatch on row {idx}")

    if not cache_dir.is_dir():
        raise RuntimeError("Cache directory does not exist")

    for mrow in manifest_rows:
        fn = mrow["local_filename"]
        fpath = cache_dir / fn
        if not fpath.is_file():
            raise RuntimeError(f"Missing cached FLAC prefix file: {fn}")
        size, digest = _sha256_file(fpath)
        if size != EXPECTED_PREFIX_BYTES:
            raise RuntimeError(
                f"Cached file size mismatch for {fn}: expected {EXPECTED_PREFIX_BYTES}, got {size}"
            )
        if digest != mrow["prefix_sha256"]:
            raise RuntimeError(
                f"Cached file SHA-256 mismatch for {fn}: expected {mrow['prefix_sha256']}, got {digest}"
            )

    return manifest_rows


def parse_flac_streaminfo(path: pathlib.Path) -> dict[str, int | bool]:
    with path.open("rb") as fh:
        head = fh.read(42)
    if len(head) < 42 or head[:4] != b"fLaC":
        raise RuntimeError(f"Invalid FLAC magic header in {path.name}")
    block_header = head[4]
    block_type = block_header & 0x7F
    block_len = int.from_bytes(head[5:8], "big")
    if block_type != 0 or block_len != 34:
        raise RuntimeError(
            f"Invalid STREAMINFO block in {path.name}: type={block_type}, len={block_len}"
        )
    si = head[8:42]
    min_bs = int.from_bytes(si[0:2], "big")
    max_bs = int.from_bytes(si[2:4], "big")
    packed = int.from_bytes(si[10:18], "big")
    sample_rate = (packed >> 44) & 0xFFFFF
    channels = ((packed >> 41) & 0x7) + 1
    bits_per_sample = ((packed >> 36) & 0x1F) + 1
    total_samples = packed & 0xFFFFFFFFF
    header_ok = (
        sample_rate == EXPECTED_SR
        and channels == EXPECTED_CHANNELS
        and bits_per_sample == EXPECTED_BITS
        and total_samples >= EXPECTED_SAMPLES
    )
    return {
        "header_ok": header_ok,
        "min_block_size": min_bs,
        "max_block_size": max_bs,
        "sample_rate": sample_rate,
        "channels": channels,
        "bits_per_sample": bits_per_sample,
        "total_samples": total_samples,
    }


def decode_flac_prefix_samples(path: pathlib.Path, n_samples: int = EXPECTED_SAMPLES) -> array.array:
    cmd = [
        "flac",
        "-d",
        "-s",
        "-c",
        "--force-raw-format",
        "--endian=little",
        "--sign=signed",
        f"--until={n_samples}",
        str(path),
    ]
    proc = subprocess.run(cmd, capture_output=True, check=False)
    if proc.returncode != 0:
        err = proc.stderr.decode("utf-8", errors="replace").strip()
        raise RuntimeError(f"flac decoder failed for {path.name} (rc={proc.returncode}): {err}")
    expected_bytes = n_samples * 2
    if len(proc.stdout) != expected_bytes:
        raise RuntimeError(
            f"Decoded sample count mismatch for {path.name}: "
            f"expected {expected_bytes} bytes, got {len(proc.stdout)}"
        )
    samples = array.array("h")
    samples.frombytes(proc.stdout)
    if sys.byteorder != "little":
        samples.byteswap()
    return samples


def _make_hann(n: int) -> list[float]:
    two_pi_n = 2.0 * math.pi / n
    return [0.5 * (1.0 - math.cos(two_pi_n * i)) for i in range(n)]


HANN_4096 = _make_hann(WELCH_M)
HANN_256 = _make_hann(256)


def fft_dit_radix2(buf: list[complex]) -> list[complex]:
    n = len(buf)
    j = 0
    for i in range(1, n):
        bit = n >> 1
        while j & bit:
            j ^= bit
            bit >>= 1
        j ^= bit
        if i < j:
            buf[i], buf[j] = buf[j], buf[i]
    length = 2
    while length <= n:
        ang = -2.0 * math.pi / length
        wlen = complex(math.cos(ang), math.sin(ang))
        half = length >> 1
        for i in range(0, n, length):
            w = 1.0 + 0.0j
            for k in range(i, i + half):
                u = buf[k]
                v = buf[k + half] * w
                buf[k] = u + v
                buf[k + half] = u - v
                w *= wlen
        length <<= 1
    return buf


def _butter_hp2_coeffs(fc: float, fs: float) -> tuple[float, float, float, float, float]:
    k = math.tan(math.pi * fc / fs)
    k2 = k * k
    rt2 = math.sqrt(2.0)
    norm = 1.0 / (1.0 + rt2 * k + k2)
    return (norm, -2.0 * norm, norm, 2.0 * (k2 - 1.0) * norm, (1.0 - rt2 * k + k2) * norm)


def _butter_lp2_coeffs(fc: float, fs: float) -> tuple[float, float, float, float, float]:
    k = math.tan(math.pi * fc / fs)
    k2 = k * k
    rt2 = math.sqrt(2.0)
    norm = 1.0 / (1.0 + rt2 * k + k2)
    b0 = k2 * norm
    return (b0, 2.0 * b0, b0, 2.0 * (k2 - 1.0) * norm, (1.0 - rt2 * k + k2) * norm)


HP_COEFFS = _butter_hp2_coeffs(3750.0, float(EXPECTED_SR))
LP_COEFFS = _butter_lp2_coeffs(12000.0, float(EXPECTED_SR))


def scan_flatlines(samples: array.array, min_run: int = 48) -> tuple[int, int, int]:
    diffs = bytes(map(operator.ne, samples, itertools.islice(samples, 1, None)))
    needle = b"\x00" * (min_run - 1)
    runs = 0
    total_samples = 0
    max_run = 0
    idx = 0
    dlen = len(diffs)
    while True:
        pos = diffs.find(needle, idx)
        if pos == -1:
            break
        end = pos + (min_run - 1)
        while end < dlen and diffs[end] == 0:
            end += 1
        rlen = (end - pos) + 1
        runs += 1
        total_samples += rlen
        if rlen > max_run:
            max_run = rlen
        idx = end
    return runs, total_samples, max_run


def compute_welch_metrics(samples: array.array) -> dict[str, float | int | bool]:
    inv = 1.0 / 32768.0
    psd = [0.0] * (WELCH_M // 2 + 1)
    scale_base = 1.0 / (WELCH_WIN_ENERGY * EXPECTED_SR * WELCH_L)

    for m in range(WELCH_L):
        start = m * WELCH_STEP
        seg = samples[start : start + WELCH_M]
        mean_u = (sum(seg) * inv) / WELCH_M
        buf = [complex((seg[i] * inv - mean_u) * HANN_4096[i], 0.0) for i in range(WELCH_M)]
        fft_dit_radix2(buf)
        c0 = buf[0]
        psd[0] += (c0.real * c0.real + c0.imag * c0.imag) * scale_base
        half = WELCH_M // 2
        for k in range(1, half):
            ck = buf[k]
            psd[k] += 2.0 * (ck.real * ck.real + ck.imag * ck.imag) * scale_base
        ch = buf[half]
        psd[half] += (ch.real * ch.real + ch.imag * ch.imag) * scale_base

    def band_rms_dbfs(k0: int, k1: int) -> float:
        energy = sum(psd[k0 : k1 + 1]) * WELCH_DF
        return 10.0 * math.log10(max(energy, 1e-24))

    def band_mean_psd_db(k0: int, k1: int) -> float:
        mean_p = sum(psd[k0 : k1 + 1]) / (k1 - k0 + 1)
        return 10.0 * math.log10(max(mean_p, 1e-24))

    sub20_dbfs = band_rms_dbfs(1, 1)
    low_dbfs = band_rms_dbfs(5, 170)
    notch_dbfs = band_rms_dbfs(210, 319)
    whale_dbfs = band_rms_dbfs(320, 1023)
    high_dbfs = band_rms_dbfs(1024, 2048)

    notch_psd_db = band_mean_psd_db(210, 319)
    flank_lo_psd_db = band_mean_psd_db(154, 209)
    flank_hi_psd_db = band_mean_psd_db(320, 375)
    notch_dip_db = notch_psd_db - 0.5 * (flank_lo_psd_db + flank_hi_psd_db)

    s_db = [10.0 * math.log10(max(p, 1e-24)) for p in psd]
    max_prom = -1e9
    candidates: list[tuple[float, int]] = []
    for k in range(17, 2006):
        flanks = s_db[k - 16 : k - 4] + s_db[k + 5 : k + 17]
        bg = statistics.median(flanks)
        prom = s_db[k] - bg
        if prom > max_prom:
            max_prom = prom
        if s_db[k] >= s_db[k - 1] and s_db[k] > s_db[k + 1] and prom >= 12.0:
            candidates.append((prom, k))

    candidates.sort(key=lambda item: (-item[0], item[1]))
    accepted_bins: list[int] = []
    for _, k in candidates:
        if all(abs(k - q) >= 5 for q in accepted_bins):
            accepted_bins.append(k)

    nb_count = len(accepted_bins)
    return {
        "band_sub20_dbfs": sub20_dbfs,
        "band_low_dbfs": low_dbfs,
        "band_notch_dbfs": notch_dbfs,
        "band_whale_dbfs": whale_dbfs,
        "band_high_dbfs": high_dbfs,
        "notch_dip_db": notch_dip_db,
        "nb_line_count": nb_count,
        "nb_max_prom_db": max_prom,
        "nb_flag": nb_count >= 5,
    }


def bandpass_and_detect_peaks(
    samples: array.array,
) -> tuple[array.array, float, list[tuple[int, float, float]]]:
    n = len(samples)
    y = array.array("d", [0.0] * n)
    hb0, hb1, hb2, ha1, ha2 = HP_COEFFS
    lb0, lb1, lb2, la1, la2 = LP_COEFFS
    hz1 = hz2 = lz1 = lz2 = 0.0
    inv = 1.0 / 32768.0

    n_blocks = n // 48
    rms_1ms = [0.0] * n_blocks
    max_1ms = [0.0] * n_blocks

    sum2_eff = 0.0
    sum4_eff = 0.0

    blk_idx = 0
    blk_rem = 48
    blk_sum2 = 0.0
    blk_max = 0.0

    for i, s in enumerate(samples):
        x = s * inv
        h = hb0 * x + hz1
        hz1 = hb1 * x - ha1 * h + hz2
        hz2 = hb2 * x - ha2 * h
        o = lb0 * h + lz1
        lz1 = lb1 * h - la1 * o + lz2
        lz2 = lb2 * h - la2 * o
        y[i] = o

        ao = o if o >= 0.0 else -o
        o2 = o * o
        if i >= 480:
            sum2_eff += o2
            sum4_eff += o2 * o2
        blk_sum2 += o2
        if ao > blk_max:
            blk_max = ao
        blk_rem -= 1
        if blk_rem == 0:
            rms_1ms[blk_idx] = math.sqrt(blk_sum2 / 48.0)
            max_1ms[blk_idx] = blk_max
            blk_idx += 1
            blk_rem = 48
            blk_sum2 = 0.0
            blk_max = 0.0

    n_eff = n - 480
    m2 = sum2_eff / n_eff
    m4 = sum4_eff / n_eff
    kurt = (m4 / (m2 * m2) - 3.0) if m2 > 0.0 else 0.0

    n_secs = n // EXPECTED_SR
    med_sec = [0.0] * n_secs
    for sec in range(n_secs):
        b0 = sec * 1000 + (10 if sec == 0 else 0)
        b1 = (sec + 1) * 1000
        med_sec[sec] = statistics.median(rms_1ms[b0:b1])

    max_search_n = min(n - 2892, 2_877_000)
    candidates: list[tuple[float, int, float]] = []
    for b in range(10, (max_search_n // 48) + 1):
        sec = b // 1000
        e_s = med_sec[sec]
        if e_s <= 0.0:
            continue
        thresh = 10.0 * e_s
        if max_1ms[b] < thresh:
            continue
        i0 = max(480, b * 48)
        i1 = min(max_search_n, (b + 1) * 48)
        for idx in range(i0, i1):
            a_cur = abs(y[idx])
            if a_cur >= thresh and a_cur >= abs(y[idx - 1]) and a_cur > abs(y[idx + 1]):
                candidates.append((a_cur, idx, a_cur / e_s))

    # Amplitude-priority NMS using 1200-sample spatial buckets
    candidates.sort(key=lambda item: (-item[0], item[1]))
    buckets: dict[int, list[int]] = {}
    accepted: list[tuple[int, float, float]] = []
    for amp, idx, snr in candidates:
        bk = idx // 1200
        conflict = False
        for nb in (bk - 1, bk, bk + 1):
            for existing in buckets.get(nb, ()):
                if abs(idx - existing) < 1200:
                    conflict = True
                    break
            if conflict:
                break
        if not conflict:
            buckets.setdefault(bk, []).append(idx)
            accepted.append((idx, amp, snr))

    accepted.sort(key=lambda item: item[0])
    return y, kurt, accepted


def detect_hardware_ticks(
    peaks: list[tuple[int, float, float]],
) -> tuple[bool, int, float | None, float | None, set[int]]:
    if len(peaks) < 10:
        return False, 0, None, None, set()

    top = sorted(peaks, key=lambda item: (-item[1], item[0]))[:120]
    top.sort(key=lambda item: item[0])
    times = [item[0] / float(EXPECTED_SR) for item in top]
    p_indices = [item[0] for item in top]
    nt = len(times)

    hist = [0] * 2502
    for i in range(nt):
        ti = times[i]
        for j in range(i + 1, nt):
            dt = times[j] - ti
            if dt >= 5.0:
                break
            if dt >= 0.050:
                hist[int(dt / 0.002)] += 1

    scored = []
    for b in range(25, 2500):
        s3 = hist[b - 1] + hist[b] + hist[b + 1]
        if s3 > 0:
            scored.append((s3, b))
    if not scored:
        return False, 0, None, None, set()

    scored.sort(key=lambda item: (-item[0], item[1]))
    cand_bins: list[int] = []
    for _, b in scored:
        if all(abs(b - q) >= 5 for q in cand_bins):
            cand_bins.append(b)
            if len(cand_bins) == 5:
                break

    best_key: tuple[int, float, float, int] | None = None
    best_result: tuple[int, float, float, list[int]] | None = None

    for b in cand_bins:
        t_cand = (b + 0.5) * 0.002
        tol = max(0.002, 0.005 * t_cand)
        for s in range(nt):
            chain_pos = [s]
            cur_idx = s
            while True:
                cur_t = times[cur_idx]
                best_k = -1
                best_err = tol + 1.0
                for k in range(cur_idx + 1, nt):
                    dt = times[k] - cur_t
                    if dt > t_cand + tol:
                        break
                    err = abs(dt - t_cand)
                    if err <= tol and err < best_err:
                        best_err = err
                        best_k = k
                if best_k == -1:
                    break
                chain_pos.append(best_k)
                cur_idx = best_k
            m = len(chain_pos)
            if m < 2:
                continue
            dts = [times[chain_pos[r + 1]] - times[chain_pos[r]] for r in range(m - 1)]
            mean_dt = sum(dts) / len(dts)
            var_dt = sum((d - mean_dt) ** 2 for d in dts) / len(dts)
            cv = math.sqrt(var_dt) / mean_dt
            key = (-m, cv, t_cand, s)
            if best_key is None or key < best_key:
                best_key = key
                best_result = (m, mean_dt, cv, [p_indices[idx] for idx in chain_pos])

    if best_result is None:
        return False, 0, None, None, set()

    m, period_s, cv, chain_p = best_result
    is_tick = (m >= 10) and (cv < 0.01)
    tick_set = set(chain_p) if is_tick else set()
    return is_tick, m, period_s, cv, tick_set


def classify_impulses(
    samples: array.array,
    dc_mu: float,
    peaks: list[tuple[int, float, float]],
    tick_peaks: set[int],
) -> dict[str, object]:
    inv = 1.0 / 32768.0
    n_glitch = 0
    n_low_knock = 0
    n_high_shrimp = 0
    whale_clicks: list[tuple[int, float, float]] = []
    slow_candidates: list[tuple[int, float, float]] = []

    for p, amp, snr in peaks:
        if p in tick_peaks:
            continue
        # Raw glitch check
        p_raw = p - 12
        max_raw = -1.0
        for j in range(p - 12, p + 13):
            av = abs(samples[j] * inv - dc_mu)
            if av > max_raw:
                max_raw = av
                p_raw = j
        if max_raw <= 0.0:
            n_glitch += 1
            continue
        raw_thresh = 0.25 * max_raw
        n_above = 0
        for j in range(p_raw - 4, p_raw + 5):
            if abs(samples[j] * inv - dc_mu) >= raw_thresh:
                n_above += 1
        if n_above < 2:
            n_glitch += 1
            continue

        # 256-sample impulse spectrum
        seg = samples[p - 64 : p + 192]
        mean_seg = (sum(seg) * inv) / 256.0
        buf = [complex((seg[i] * inv - mean_seg) * HANN_256[i], 0.0) for i in range(256)]
        fft_dit_radix2(buf)

        e_low = sum(buf[k].real ** 2 + buf[k].imag ** 2 for k in range(3, 11))
        e_mid = sum(buf[k].real ** 2 + buf[k].imag ** 2 for k in range(20, 65))
        e_high = sum(buf[k].real ** 2 + buf[k].imag ** 2 for k in range(65, 121))

        r_ml = 10.0 * math.log10((e_mid + 1e-24) / (e_low + 1e-24))
        r_mh = 10.0 * math.log10((e_mid + 1e-24) / (e_high + 1e-24))

        if r_ml >= 0.0 and r_mh >= 3.0:
            slow_candidates.append((p, amp, snr))

        if r_ml < 3.0:
            n_low_knock += 1
        elif r_mh < 3.0:
            n_high_shrimp += 1
        else:
            whale_clicks.append((p, amp, snr))

    return {
        "n_glitch": n_glitch,
        "n_low_knock": n_low_knock,
        "n_high_shrimp": n_high_shrimp,
        "whale_clicks": whale_clicks,
        "slow_candidates": slow_candidates,
    }


def extract_qualifying_trains(
    clicks: list[tuple[int, float, float]],
    ici_min: float,
    ici_max: float,
    min_clicks: int,
    tiers: tuple[float, ...],
) -> dict[str, object] | None:
    best_key: tuple[int, float, float, int] | None = None
    best_train: dict[str, object] | None = None

    for tier in tiers:
        tclicks = [c for c in clicks if c[2] >= tier]
        if len(tclicks) < min_clicks:
            continue

        runs: list[list[tuple[int, float, float]]] = []
        cur_run: list[tuple[int, float, float]] = []
        prev_dt: float | None = None

        for k in range(len(tclicks) - 1):
            dt = (tclicks[k + 1][0] - tclicks[k][0]) / float(EXPECTED_SR)
            if ici_min <= dt <= ici_max:
                if not cur_run:
                    cur_run = [tclicks[k], tclicks[k + 1]]
                    prev_dt = dt
                else:
                    ratio = max(dt, prev_dt) / min(dt, prev_dt)
                    if ratio <= 1.60:
                        cur_run.append(tclicks[k + 1])
                        prev_dt = dt
                    else:
                        if len(cur_run) >= min_clicks:
                            runs.append(cur_run)
                        cur_run = [tclicks[k], tclicks[k + 1]]
                        prev_dt = dt
            else:
                if len(cur_run) >= min_clicks:
                    runs.append(cur_run)
                cur_run = []
                prev_dt = None
        if len(cur_run) >= min_clicks:
            runs.append(cur_run)

        for run in runs:
            m = len(run)
            dts = [(run[r + 1][0] - run[r][0]) / float(EXPECTED_SR) for r in range(m - 1)]
            med_ici = statistics.median(dts)
            if not (ici_min <= med_ici <= ici_max):
                continue
            mean_ici = sum(dts) / len(dts)
            var_ici = sum((d - mean_ici) ** 2 for d in dts) / len(dts)
            cv = math.sqrt(var_ici) / mean_ici
            if not (0.015 <= cv <= 0.25):
                continue
            in_band = sum(1 for d in dts if 0.75 * med_ici <= d <= 1.25 * med_ici) / len(dts)
            if in_band < 0.75:
                continue
            amps = sorted(c[1] for c in run)
            p10 = amps[int(0.10 * (m - 1))]
            p90 = amps[int(0.90 * (m - 1))]
            amp_ratio = p90 / p10
            if amp_ratio > 5.0:
                continue
            key = (-m, cv, -tier, run[0][0])
            if best_key is None or key < best_key:
                best_key = key
                best_train = {
                    "tier": tier,
                    "n_clicks": m,
                    "median_ici_s": med_ici,
                    "ici_cv": cv,
                    "in_band_frac": in_band,
                    "amp_ratio": amp_ratio,
                    "clicks": run,
                }

    return best_train


def compute_envelope_ipi_echo(
    y: array.array,
    clicks: list[tuple[int, float, float]],
) -> dict[str, float | bool | None]:
    e_bar = [0.0] * 2861
    n_clicks = len(clicks)
    inv_12 = 1.0 / 12.0

    for p, _, _ in clicks:
        base = p - 48
        sq = [y[i] * y[i] for i in range(base, base + 2939)]
        e_env = [0.0] * 2928
        acc = sum(sq[:12])
        e_env[0] = acc * inv_12
        for k in range(1, 2928):
            acc += sq[k + 11] - sq[k - 1]
            e_env[k] = acc * inv_12

        k_peak = 36
        peak_val = e_env[36]
        for k in range(37, 61):
            if e_env[k] > peak_val:
                peak_val = e_env[k]
                k_peak = k

        inv_peak = 1.0 / peak_val
        for tau in range(2861):
            e_bar[tau] += e_env[k_peak + tau] * inv_peak

    inv_n = 1.0 / n_clicks
    for tau in range(2861):
        e_bar[tau] *= inv_n

    def scan_window(t0: int, t1: int) -> tuple[float, float, float]:
        best_tau = t0
        best_val = e_bar[t0]
        for tau in range(t0 + 1, t1 + 1):
            if e_bar[tau] > best_val:
                best_val = e_bar[tau]
                best_tau = tau
        med = max(statistics.median(e_bar[t0 : t1 + 1]), 1e-24)
        return best_tau / 48.0, best_val, best_val / med

    ipi_ms, ipi_ratio, ipi_prom = scan_window(96, 432)
    echo_a_ms, echo_a_ratio, echo_a_prom = scan_window(433, 1421)
    echo_f_ms, echo_f_ratio, echo_f_prom = scan_window(1440, 2856)
    ipi_ok = (2.1 <= ipi_ms <= 8.9) and (ipi_ratio >= 0.08) and (ipi_prom >= 2.5)

    return {
        "ipi_peak_ms": ipi_ms,
        "ipi_peak_ratio": ipi_ratio,
        "ipi_prominence": ipi_prom,
        "ipi_consistent": ipi_ok,
        "echo_allowed_ms": echo_a_ms,
        "echo_allowed_ratio": echo_a_ratio,
        "echo_allowed_prom": echo_a_prom,
        "echo_forbid_ms": echo_f_ms,
        "echo_forbid_ratio": echo_f_ratio,
        "echo_forbid_prom": echo_f_prom,
    }


def analyze_waveform(
    samples: array.array,
    header_info: dict[str, int | bool],
    meta: dict[str, str],
) -> dict[str, object]:
    n = len(samples)
    if n != EXPECTED_SAMPLES:
        raise RuntimeError(f"Expected {EXPECTED_SAMPLES} samples, got {n}")

    inv = 1.0 / 32768.0
    s_int = sum(samples)
    dc_mu = (s_int * inv) / n
    dc_flag = abs(dc_mu) > 0.01

    # Centered RMS via exact sumprod identity: sum((u - mu)^2) = sum(u^2) - n * mu^2
    s2_int = _sumprod(samples, samples)
    mean_u2 = (s2_int * (inv * inv)) / n
    var_u = max(0.0, mean_u2 - dc_mu * dc_mu)
    rms = math.sqrt(var_u)
    rms_dbfs = 20.0 * math.log10(max(rms, 1e-12))

    mn = min(samples)
    mx = max(samples)
    peak_abs = max(-mn, mx) * inv
    peak_dbfs = 20.0 * math.log10(max(peak_abs, 1e-12))

    if mn <= -32767 or mx >= 32767:
        clip_count = samples.count(-32768) + samples.count(-32767) + samples.count(32767)
    else:
        clip_count = 0
    clip_pct = 100.0 * clip_count / n
    clip_flag = clip_pct > 0.1

    flat_runs, flat_samples, max_flat = scan_flatlines(samples, min_run=48)
    flat_flag = flat_runs > 0

    welch = compute_welch_metrics(samples)
    y, kurt, peaks = bandpass_and_detect_peaks(samples)
    tick_flag, tick_n, tick_per, tick_cv, tick_set = detect_hardware_ticks(peaks)
    imp = classify_impulses(samples, dc_mu, peaks, tick_set)

    whale_clicks: list[tuple[int, float, float]] = imp["whale_clicks"]
    slow_candidates: list[tuple[int, float, float]] = imp["slow_candidates"]

    best_reg = extract_qualifying_trains(
        whale_clicks, ici_min=0.35, ici_max=2.50, min_clicks=8, tiers=(10.0, 15.0, 20.0)
    )
    best_slow = extract_qualifying_trains(
        slow_candidates, ici_min=2.50, ici_max=8.00, min_clicks=5, tiers=(10.0, 15.0, 20.0)
    )

    if best_reg is not None:
        env_source = "train"
        env = compute_envelope_ipi_echo(y, best_reg["clicks"])
    elif len(whale_clicks) >= 8:
        env_source = "top_whale_clicks"
        top_w = sorted(whale_clicks, key=lambda c: (-c[1], c[0]))[:30]
        env = compute_envelope_ipi_echo(y, top_w)
    else:
        env_source = "none"
        env = {
            "ipi_peak_ms": None,
            "ipi_peak_ratio": None,
            "ipi_prominence": None,
            "ipi_consistent": False,
            "echo_allowed_ms": None,
            "echo_allowed_ratio": None,
            "echo_allowed_prom": None,
            "echo_forbid_ms": None,
            "echo_forbid_ratio": None,
            "echo_forbid_prom": None,
        }

    impulses_per_min = len(peaks)
    band_whale_dbfs = float(welch["band_whale_dbfs"])
    band_high_dbfs = float(welch["band_high_dbfs"])
    reef_masked = (impulses_per_min >= 120) or (
        band_whale_dbfs >= -65.0 and kurt >= 5.0 and band_high_dbfs >= band_whale_dbfs - 6.0
    )

    integrity_fault = bool(clip_flag or flat_flag or dc_flag or tick_flag or welch["nb_flag"])
    full_dur_s = int(header_info["total_samples"]) / float(EXPECTED_SR)

    return {
        "idx": meta["idx"],
        "deployment": meta["deployment"],
        "utc_date": meta["utc_date"],
        "utc_start": meta["utc_start"],
        "slot": int(meta["slot"]),
        "local_filename": meta["local_filename"],
        "header_ok": bool(header_info["header_ok"]),
        "total_samples": int(header_info["total_samples"]),
        "full_dur_s": full_dur_s,
        "dc_mu": dc_mu,
        "dc_flag": dc_flag,
        "rms_dbfs": rms_dbfs,
        "peak_dbfs": peak_dbfs,
        "clip_count": clip_count,
        "clip_pct": clip_pct,
        "clip_flag": clip_flag,
        "flatline_runs": flat_runs,
        "flatline_samples": flat_samples,
        "max_flatline_samples": max_flat,
        "flatline_flag": flat_flag,
        "band_sub20_dbfs": float(welch["band_sub20_dbfs"]),
        "band_low_dbfs": float(welch["band_low_dbfs"]),
        "band_notch_dbfs": float(welch["band_notch_dbfs"]),
        "band_whale_dbfs": band_whale_dbfs,
        "band_high_dbfs": band_high_dbfs,
        "notch_dip_db": float(welch["notch_dip_db"]),
        "nb_line_count": int(welch["nb_line_count"]),
        "nb_max_prom_db": float(welch["nb_max_prom_db"]),
        "nb_flag": bool(welch["nb_flag"]),
        "whale_band_kurtosis": kurt,
        "impulses_per_min": impulses_per_min,
        "tick_flag": tick_flag,
        "tick_chain_n": tick_n,
        "tick_period_s": tick_per,
        "tick_cv": tick_cv,
        "n_glitch": int(imp["n_glitch"]),
        "n_low_knock": int(imp["n_low_knock"]),
        "n_high_shrimp": int(imp["n_high_shrimp"]),
        "n_whale_spectral": len(whale_clicks),
        "whale_train_found": best_reg is not None,
        "train_tier": best_reg["tier"] if best_reg is not None else None,
        "train_clicks": best_reg["n_clicks"] if best_reg is not None else 0,
        "train_median_ici_s": best_reg["median_ici_s"] if best_reg is not None else None,
        "train_ici_cv": best_reg["ici_cv"] if best_reg is not None else None,
        "train_in_band_frac": best_reg["in_band_frac"] if best_reg is not None else None,
        "train_amp_ratio": best_reg["amp_ratio"] if best_reg is not None else None,
        "slow_train_found": best_slow is not None,
        "slow_train_clicks": best_slow["n_clicks"] if best_slow is not None else 0,
        "envelope_source": env_source,
        "ipi_peak_ms": env["ipi_peak_ms"],
        "ipi_peak_ratio": env["ipi_peak_ratio"],
        "ipi_prominence": env["ipi_prominence"],
        "ipi_consistent": bool(env["ipi_consistent"]),
        "echo_allowed_ms": env["echo_allowed_ms"],
        "echo_allowed_ratio": env["echo_allowed_ratio"],
        "echo_allowed_prom": env["echo_allowed_prom"],
        "echo_forbid_ms": env["echo_forbid_ms"],
        "echo_forbid_ratio": env["echo_forbid_ratio"],
        "echo_forbid_prom": env["echo_forbid_prom"],
        "reef_shrimp_masked": reef_masked,
        "integrity_fault": integrity_fault,
    }


def evaluate_verdict(results: list[dict[str, object]]) -> dict[str, object]:
    n_slices = len(results)
    n_header_fail = sum(1 for r in results if not r["header_ok"])
    n_clip_flag = sum(1 for r in results if r["clip_flag"])
    n_flat_flag = sum(1 for r in results if r["flatline_flag"])
    n_dc_flag = sum(1 for r in results if r["dc_flag"])
    n_tick_flag = sum(1 for r in results if r["tick_flag"])
    n_nb_flag = sum(1 for r in results if r["nb_flag"])
    n_integrity_fault = sum(1 for r in results if r["integrity_fault"])
    n_reef_masked = sum(1 for r in results if r["reef_shrimp_masked"])
    n_whale_train_dates = len({r["utc_date"] for r in results if r["whale_train_found"]})
    n_whale_ipi_dates = len(
        {r["utc_date"] for r in results if r["whale_train_found"] and r["ipi_consistent"]}
    )
    n_slow_train_dates = len({r["utc_date"] for r in results if r["slow_train_found"]})

    if n_header_fail >= 1 or n_integrity_fault >= 6 or (n_whale_train_dates == 0 and n_reef_masked >= 12):
        verdict = "HARDWARE_OR_UNSUITABLE"
    elif n_whale_train_dates >= 3 and n_whale_ipi_dates >= 1:
        verdict = "USABLE_ARCHIVE"
    else:
        verdict = "LOW_YIELD_ARCHIVE"

    return {
        "n_slices": n_slices,
        "n_header_fail": n_header_fail,
        "n_clip_flag": n_clip_flag,
        "n_flatline_flag": n_flat_flag,
        "n_dc_flag": n_dc_flag,
        "n_tick_flag": n_tick_flag,
        "n_nb_flag": n_nb_flag,
        "n_integrity_fault_slices": n_integrity_fault,
        "n_reef_masked_slices": n_reef_masked,
        "n_whale_train_dates": n_whale_train_dates,
        "n_whale_ipi_dates": n_whale_ipi_dates,
        "n_slow_train_dates": n_slow_train_dates,
        "verdict": verdict,
    }


def render_summary(results: list[dict[str, object]], agg: dict[str, object]) -> str:
    lines: list[str] = []
    lines.append("PILOT=samoa-onms-intake")
    lines.append("ARCHIVE=noaa-passive-bioacoustic/onms/audio/as01")
    lines.append(f"PLAN_SHA256={PLAN_SHA256}")
    lines.append(f"MANIFEST_SHA256={MANIFEST_SHA256}")
    lines.append(f"SLICES_ANALYZED={agg['n_slices']}")
    lines.append(f"UNIQUE_UTC_DATES={len({r['utc_date'] for r in results})}")
    lines.append(f"DECODED_SAMPLES_PER_SLICE={EXPECTED_SAMPLES}")
    lines.append(f"VERDICT={agg['verdict']}")
    lines.append(f"N_HEADER_FAIL={agg['n_header_fail']}")
    lines.append(f"N_INTEGRITY_FAULT_SLICES={agg['n_integrity_fault_slices']}")
    lines.append(f"N_CLIP_FLAG={agg['n_clip_flag']}")
    lines.append(f"N_FLATLINE_FLAG={agg['n_flatline_flag']}")
    lines.append(f"N_DC_FLAG={agg['n_dc_flag']}")
    lines.append(f"N_TICK_FLAG={agg['n_tick_flag']}")
    lines.append(f"N_NB_FLAG={agg['n_nb_flag']}")
    lines.append(f"N_REEF_MASKED_SLICES={agg['n_reef_masked_slices']}")
    lines.append(f"N_WHALE_TRAIN_DATES={agg['n_whale_train_dates']}")
    lines.append(f"N_WHALE_IPI_DATES={agg['n_whale_ipi_dates']}")
    lines.append(f"N_SLOW_TRAIN_DATES={agg['n_slow_train_dates']}")

    def med(key: str, subset: list[dict[str, object]] | None = None) -> float:
        arr = [float(r[key]) for r in (subset if subset is not None else results)]
        return statistics.median(arr)

    lines.append(f"MEDIAN_FULL_DUR_S={_fmt_float(med('full_dur_s'), 3)}")
    lines.append(f"MEDIAN_RMS_DBFS={_fmt_float(med('rms_dbfs'), 2)}")
    lines.append(f"MEDIAN_BAND_SUB20_DBFS={_fmt_float(med('band_sub20_dbfs'), 2)}")
    lines.append(f"MEDIAN_BAND_LOW_DBFS={_fmt_float(med('band_low_dbfs'), 2)}")
    lines.append(f"MEDIAN_BAND_NOTCH_DBFS={_fmt_float(med('band_notch_dbfs'), 2)}")
    lines.append(f"MEDIAN_BAND_WHALE_DBFS={_fmt_float(med('band_whale_dbfs'), 2)}")
    lines.append(f"MEDIAN_BAND_WHALE_SPL_DB={_fmt_float(med('band_whale_dbfs') + FACTORY_SENSITIVITY_DB, 2)}")
    lines.append(f"MEDIAN_BAND_HIGH_DBFS={_fmt_float(med('band_high_dbfs'), 2)}")
    lines.append(f"MEDIAN_NOTCH_DIP_DB={_fmt_float(med('notch_dip_db'), 2)}")
    lines.append(f"MEDIAN_WHALE_KURTOSIS={_fmt_float(med('whale_band_kurtosis'), 2)}")
    lines.append(f"MEDIAN_IMPULSES_PER_MIN={_fmt_float(med('impulses_per_min'), 1)}")
    lines.append(f"TOTAL_IMPULSES={sum(int(r['impulses_per_min']) for r in results)}")
    lines.append(f"TOTAL_GLITCH={sum(int(r['n_glitch']) for r in results)}")
    lines.append(f"TOTAL_LOW_KNOCK={sum(int(r['n_low_knock']) for r in results)}")
    lines.append(f"TOTAL_HIGH_SHRIMP={sum(int(r['n_high_shrimp']) for r in results)}")
    lines.append(f"TOTAL_WHALE_SPECTRAL={sum(int(r['n_whale_spectral']) for r in results)}")

    for dep in ("onms_as01_20230317", "onms_as01_20240224"):
        sub = [r for r in results if r["deployment"] == dep]
        lines.append(
            f"DEPLOYMENT|{dep}|n={len(sub)}|"
            f"med_whale_dbfs={_fmt_float(med('band_whale_dbfs', sub), 2)}|"
            f"med_high_dbfs={_fmt_float(med('band_high_dbfs', sub), 2)}|"
            f"med_notch_dip_db={_fmt_float(med('notch_dip_db', sub), 2)}|"
            f"med_kurt={_fmt_float(med('whale_band_kurtosis', sub), 2)}|"
            f"med_imp={_fmt_float(med('impulses_per_min', sub), 1)}|"
            f"reef_masked={sum(1 for r in sub if r['reef_shrimp_masked'])}|"
            f"whale_trains={sum(1 for r in sub if r['whale_train_found'])}"
        )

    for sl in range(4):
        sub = [r for r in results if r["slot"] == sl]
        lines.append(
            f"DIURNAL_SLOT|{sl}|n={len(sub)}|"
            f"med_whale_dbfs={_fmt_float(med('band_whale_dbfs', sub), 2)}|"
            f"med_high_dbfs={_fmt_float(med('band_high_dbfs', sub), 2)}|"
            f"med_kurt={_fmt_float(med('whale_band_kurtosis', sub), 2)}|"
            f"med_imp={_fmt_float(med('impulses_per_min', sub), 1)}|"
            f"reef_masked={sum(1 for r in sub if r['reef_shrimp_masked'])}"
        )

    lines.append(
        "SLICE_HEADER|idx|deployment|utc_date|utc_start|slot|local_filename|header_ok|"
        "full_dur_s|dc_mu|rms_dbfs|peak_dbfs|clip_count|clip_pct|flat_runs|flat_samples|flat_max|"
        "sub20_dbfs|low_dbfs|notch_dbfs|whale_dbfs|high_dbfs|notch_dip_db|nb_lines|"
        "nb_max_prom_db|kurt|imp_min|tick_flag|tick_n|tick_per_s|tick_cv|glitch|"
        "low_knock|high_shrimp|whale_spec|train_found|train_clicks|train_med_ici_s|"
        "train_cv|slow_found|env_src|ipi_ms|ipi_ratio|ipi_prom|ipi_ok|echo_a_ms|"
        "echo_a_ratio|echo_a_prom|echo_f_ms|echo_f_ratio|echo_f_prom|reef_masked|fault"
    )
    for r in results:
        row_parts = [
            "SLICE",
            str(r["idx"]),
            str(r["deployment"]),
            str(r["utc_date"]),
            str(r["utc_start"]),
            str(r["slot"]),
            str(r["local_filename"]),
            "1" if r["header_ok"] else "0",
            _fmt_float(r["full_dur_s"], 3),
            _fmt_float(r["dc_mu"], 6),
            _fmt_float(r["rms_dbfs"], 2),
            _fmt_float(r["peak_dbfs"], 2),
            str(r["clip_count"]),
            _fmt_float(r["clip_pct"], 4),
            str(r["flatline_runs"]),
            str(r["flatline_samples"]),
            str(r["max_flatline_samples"]),
            _fmt_float(r["band_sub20_dbfs"], 2),
            _fmt_float(r["band_low_dbfs"], 2),
            _fmt_float(r["band_notch_dbfs"], 2),
            _fmt_float(r["band_whale_dbfs"], 2),
            _fmt_float(r["band_high_dbfs"], 2),
            _fmt_float(r["notch_dip_db"], 2),
            str(r["nb_line_count"]),
            _fmt_float(r["nb_max_prom_db"], 2),
            _fmt_float(r["whale_band_kurtosis"], 2),
            str(r["impulses_per_min"]),
            "1" if r["tick_flag"] else "0",
            str(r["tick_chain_n"]),
            _fmt_float(r["tick_period_s"], 4),
            _fmt_float(r["tick_cv"], 6),
            str(r["n_glitch"]),
            str(r["n_low_knock"]),
            str(r["n_high_shrimp"]),
            str(r["n_whale_spectral"]),
            "1" if r["whale_train_found"] else "0",
            str(r["train_clicks"]),
            _fmt_float(r["train_median_ici_s"], 4),
            _fmt_float(r["train_ici_cv"], 4),
            "1" if r["slow_train_found"] else "0",
            str(r["envelope_source"]),
            _fmt_float(r["ipi_peak_ms"], 3),
            _fmt_float(r["ipi_peak_ratio"], 4),
            _fmt_float(r["ipi_prominence"], 2),
            "1" if r["ipi_consistent"] else "0",
            _fmt_float(r["echo_allowed_ms"], 3),
            _fmt_float(r["echo_allowed_ratio"], 4),
            _fmt_float(r["echo_allowed_prom"], 2),
            _fmt_float(r["echo_forbid_ms"], 3),
            _fmt_float(r["echo_forbid_ratio"], 4),
            _fmt_float(r["echo_forbid_prom"], 2),
            "1" if r["reef_shrimp_masked"] else "0",
            "1" if r["integrity_fault"] else "0",
        ]
        lines.append("|".join(row_parts))

    return "\n".join(lines) + "\n"


def _expect_runtime_error(fn, expected_substr: str, label: str) -> None:
    try:
        fn()
    except RuntimeError as exc:
        if expected_substr not in str(exc):
            raise RuntimeError(
                f"Self-test {label}: expected RuntimeError containing {expected_substr!r}, got {str(exc)!r}"
            )
        return
    raise RuntimeError(f"Self-test {label}: expected RuntimeError containing {expected_substr!r}, but succeeded")


def _synth_click_pulse(center: int, n_total: int, amp: float, freq_hz: float, decay_ms: float) -> list[tuple[int, float]]:
    out = []
    half = int(0.002 * EXPECTED_SR)
    tau_s = decay_ms * 1e-3
    for dt in range(-half, half + 1):
        idx = center + dt
        if 0 <= idx < n_total:
            t = dt / float(EXPECTED_SR)
            env = math.exp(-0.5 * (t / tau_s) ** 2)
            out.append((idx, amp * env * math.cos(2.0 * math.pi * freq_hz * t)))
    return out


def run_self_test() -> None:
    # 1. _sumprod test
    sp = _sumprod([1, 2, 3], [4, 5, 6])
    if abs(sp - 32.0) > 1e-12:
        raise RuntimeError(f"Self-test _sumprod failed: {sp}")

    # 2. Non-finite guard test
    _expect_runtime_error(lambda: _fmt_float(float("nan"), 2), "Non-finite", "nan format")
    _expect_runtime_error(lambda: _fmt_float(float("inf"), 2), "Non-finite", "inf format")

    # 3. Flatline test (47 vs 48 identical samples)
    arr_flat = array.array("h", [i % 5 for i in range(500)])
    for i in range(100, 147):
        arr_flat[i] = 777
    r0, _, _ = scan_flatlines(arr_flat, 48)
    if r0 != 0:
        raise RuntimeError(f"Self-test flatline 47 failed: {r0}")
    arr_flat[147] = 777
    r1, ts1, mx1 = scan_flatlines(arr_flat, 48)
    if (r1, ts1, mx1) != (1, 48, 48):
        raise RuntimeError(f"Self-test flatline 48 failed: {(r1, ts1, mx1)}")

    # 4. Tick detector n=9 (must NOT flag) vs n=10 (MUST flag)
    peaks_9 = [(int((1.0 + i * 0.5) * EXPECTED_SR), 0.5, 25.0) for i in range(9)]
    tf9, _, _, _, _ = detect_hardware_ticks(peaks_9)
    if tf9:
        raise RuntimeError("Self-test tick n=9 falsely flagged")
    peaks_10 = [(int((1.0 + i * 0.5) * EXPECTED_SR), 0.5, 25.0) for i in range(10)]
    tf10, tn10, tp10, tcv10, tset10 = detect_hardware_ticks(peaks_10)
    if not tf10 or tn10 != 10 or abs(tp10 - 0.5) > 0.002 or tcv10 >= 0.01 or len(tset10) != 10:
        raise RuntimeError(f"Self-test tick n=10 failed: {(tf10, tn10, tp10, tcv10)}")

    # 5. Synthetic full 60s waveform: sperm whale click train (ICI ~0.85s with realistic jitter CV ~0.04, IPI 4.5 ms)
    base_noise = [0.0] * EXPECTED_SAMPLES
    # deterministic LCG small background noise
    seed = 1234567
    for i in range(EXPECTED_SAMPLES):
        seed = (1103515245 * seed + 12345) & 0x7FFFFFFF
        base_noise[i] = ((seed / 2147483647.0) - 0.5) * 40.0

    # Inject 16 regular sperm-whale clicks at 6.5 kHz with 4.5 ms secondary IPI pulse
    t_cur = 2.0
    for k in range(16):
        c_idx = int(t_cur * EXPECTED_SR)
        for idx, val in _synth_click_pulse(c_idx, EXPECTED_SAMPLES, 9000.0, 6500.0, 0.25):
            base_noise[idx] += val
        ipi_idx = c_idx + int(0.0045 * EXPECTED_SR)
        for idx, val in _synth_click_pulse(ipi_idx, EXPECTED_SAMPLES, 4500.0, 6500.0, 0.25):
            base_noise[idx] += val
        # Biological jitter around 0.85 s (CV ~ 0.05)
        jitter = 0.05 * math.sin(1.3 * k)
        t_cur += 0.85 + jitter

    # Also inject a low-frequency 1 kHz knock and a 18 kHz dolphin click to test spectral rejection
    for idx, val in _synth_click_pulse(int(35.0 * EXPECTED_SR), EXPECTED_SAMPLES, 12000.0, 1000.0, 0.4):
        base_noise[idx] += val
    for idx, val in _synth_click_pulse(int(38.0 * EXPECTED_SR), EXPECTED_SAMPLES, 12000.0, 18000.0, 0.25):
        base_noise[idx] += val

    synth_arr = array.array("h", (max(-32767, min(32767, int(round(v)))) for v in base_noise))
    meta_dummy = {
        "idx": "01",
        "deployment": "onms_as01_20230317",
        "utc_date": "2023-03-19",
        "utc_start": "01:34:45",
        "slot": "0",
        "local_filename": "synth.flac",
    }
    hdr_dummy = {"header_ok": True, "total_samples": EXPECTED_SAMPLES}
    res_w = analyze_waveform(synth_arr, hdr_dummy, meta_dummy)
    if not res_w["whale_train_found"] or int(res_w["train_clicks"]) < 12:
        raise RuntimeError(f"Self-test synthetic whale train missed: {res_w['train_clicks']}")
    if not res_w["ipi_consistent"] or abs(float(res_w["ipi_peak_ms"]) - 4.5) > 0.5:
        raise RuntimeError(f"Self-test synthetic IPI missed: {res_w['ipi_peak_ms']}, {res_w['ipi_consistent']}")
    if res_w["tick_flag"]:
        raise RuntimeError("Self-test synthetic whale train falsely flagged as hardware tick")

    # 6. Synthetic truncated FLAC header + flac CLI decode test + failure-mode pre-decode checks
    with tempfile.TemporaryDirectory() as td:
        td_p = pathlib.Path(td)
        wav_p = td_p / "tiny.wav"
        flac_p = td_p / "tiny.flac"
        trunc_p = td_p / "trunc.flac"
        n_test = EXPECTED_SR * 4
        n_dec = EXPECTED_SR * 2
        tone = [int(5000 * math.sin(2.0 * math.pi * 1000.0 * i / EXPECTED_SR)) for i in range(n_test)]
        with wave.open(str(wav_p), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(EXPECTED_SR)
            wf.writeframes(struct.pack(f"<{n_test}h", *tone))
        subprocess.run(["flac", "-s", "-o", str(flac_p), str(wav_p)], check=True)
        fb = flac_p.read_bytes()
        trunc_p.write_bytes(fb[: int(len(fb) * 0.75)])
        dec = decode_flac_prefix_samples(trunc_p, n_samples=n_dec)
        if list(dec) != tone[:n_dec]:
            raise RuntimeError("Self-test truncated FLAC decode mismatch")

        bad_flac = td_p / "bad.flac"
        bad_flac.write_bytes(b"NOTFLAC" + b"\x00" * 64)
        _expect_runtime_error(lambda: parse_flac_streaminfo(bad_flac), "Invalid FLAC magic", "bad FLAC magic")

        # Pre-decode gate failure tests
        fake_plan = td_p / "plan.md"
        fake_plan.write_bytes(PLAN_PATH.read_bytes())
        fake_manifest = td_p / "manifest.csv"
        fake_manifest.write_bytes(b"idx,local_filename\r\n01,a.flac\r\n")
        _expect_runtime_error(
            lambda: verify_inputs_pre_decode(fake_plan, fake_manifest, td_p, "0" * 64, "0" * 64),
            "plan.md SHA-256 mismatch",
            "bad plan sha",
        )
        _expect_runtime_error(
            lambda: verify_inputs_pre_decode(fake_plan, fake_manifest, td_p, PLAN_SHA256, "0" * 64),
            "manifest.csv contains CR",
            "crlf manifest",
        )
        fake_manifest_lf = td_p / "manifest_lf.csv"
        fake_manifest_lf.write_bytes(b"idx,local_filename\n01,a.flac\n")
        _expect_runtime_error(
            lambda: verify_inputs_pre_decode(fake_plan, fake_manifest_lf, td_p, PLAN_SHA256, "0" * 64),
            "manifest.csv SHA-256 mismatch",
            "bad manifest sha",
        )
        # Test duplicate date & plan/manifest mismatch & missing/wrong-size cached file
        real_m_lines = MANIFEST_PATH.read_text(encoding="utf-8").splitlines()
        dup_lines = list(real_m_lines)
        dup_row2 = dup_lines[2].split(",")
        dup_row2[2] = dup_lines[1].split(",")[2]  # duplicate utc_date
        dup_lines[2] = ",".join(dup_row2)
        dup_bytes = ("\n".join(dup_lines) + "\n").encode("utf-8")
        dup_m = td_p / "dup_date.csv"
        dup_m.write_bytes(dup_bytes)
        _expect_runtime_error(
            lambda: verify_inputs_pre_decode(fake_plan, dup_m, td_p, PLAN_SHA256, _sha256_bytes(dup_bytes)),
            "Duplicate utc_date",
            "duplicate date",
        )
        bad_name_lines = list(real_m_lines)
        bn_row1 = bad_name_lines[1].split(",")
        bn_row1[5] = "wrong_name.flac"
        bad_name_lines[1] = ",".join(bn_row1)
        bn_bytes = ("\n".join(bad_name_lines) + "\n").encode("utf-8")
        bn_m = td_p / "bad_name.csv"
        bn_m.write_bytes(bn_bytes)
        _expect_runtime_error(
            lambda: verify_inputs_pre_decode(fake_plan, bn_m, td_p, PLAN_SHA256, _sha256_bytes(bn_bytes)),
            "plan.md/manifest.csv mismatch",
            "plan manifest binding",
        )
        real_m_copy = td_p / "real_manifest.csv"
        real_m_copy.write_bytes(MANIFEST_PATH.read_bytes())
        _expect_runtime_error(
            lambda: verify_inputs_pre_decode(fake_plan, real_m_copy, td_p, PLAN_SHA256, MANIFEST_SHA256),
            "Missing cached FLAC prefix file",
            "missing cached file",
        )
        first_fn = real_m_lines[1].split(",")[5]
        (td_p / first_fn).write_bytes(b"short")
        _expect_runtime_error(
            lambda: verify_inputs_pre_decode(fake_plan, real_m_copy, td_p, PLAN_SHA256, MANIFEST_SHA256),
            "Cached file size mismatch",
            "wrong cached size",
        )
        (td_p / first_fn).write_bytes(b"\x00" * EXPECTED_PREFIX_BYTES)
        _expect_runtime_error(
            lambda: verify_inputs_pre_decode(fake_plan, real_m_copy, td_p, PLAN_SHA256, MANIFEST_SHA256),
            "Cached file SHA-256 mismatch",
            "wrong cached sha",
        )

    # 7. Verdict decision tree tests
    base_row = {
        "utc_date": "2023-03-19",
        "header_ok": True,
        "clip_flag": False,
        "flatline_flag": False,
        "dc_flag": False,
        "tick_flag": False,
        "nb_flag": False,
        "integrity_fault": False,
        "reef_shrimp_masked": False,
        "whale_train_found": False,
        "ipi_consistent": False,
        "slow_train_found": False,
    }
    rows_masked = [dict(base_row, utc_date=f"2023-04-{i+1:02d}", reef_shrimp_masked=(i < 12)) for i in range(24)]
    if evaluate_verdict(rows_masked)["verdict"] != "HARDWARE_OR_UNSUITABLE":
        raise RuntimeError("Self-test verdict HARDWARE_OR_UNSUITABLE (reef masked) failed")
    rows_low = [dict(base_row, utc_date=f"2023-04-{i+1:02d}", whale_train_found=(i < 2), ipi_consistent=(i == 0)) for i in range(24)]
    if evaluate_verdict(rows_low)["verdict"] != "LOW_YIELD_ARCHIVE":
        raise RuntimeError("Self-test verdict LOW_YIELD_ARCHIVE failed")
    rows_ok = [dict(base_row, utc_date=f"2023-04-{i+1:02d}", whale_train_found=(i < 3), ipi_consistent=(i == 0)) for i in range(24)]
    if evaluate_verdict(rows_ok)["verdict"] != "USABLE_ARCHIVE":
        raise RuntimeError("Self-test verdict USABLE_ARCHIVE failed")

    print("SELF-TEST PASS (analyze.py): all unit, synthetic acoustic, FLAC decode, pre-decode gate, and verdict checks passed.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Blind 24-minute intake analyzer for NOAA ONMS AS01.")
    parser.add_argument("--cache-dir", type=pathlib.Path, default=None, help="External FLAC prefix cache directory.")
    parser.add_argument("--no-write", action="store_true", help="Run full analysis without writing summary.txt.")
    parser.add_argument("--self-test", action="store_true", help="Run offline synthetic and invariant self-tests.")
    args = parser.parse_args()

    if args.self_test:
        run_self_test()
        return 0

    cache_dir = args.cache_dir
    if cache_dir is None:
        env_dir = os.environ.get("SAMOA_ONMS_CACHE_DIR", "")
        if not env_dir:
            raise RuntimeError("Provide --cache-dir or set SAMOA_ONMS_CACHE_DIR")
        cache_dir = pathlib.Path(env_dir)

    manifest_rows = verify_inputs_pre_decode(
        PLAN_PATH, MANIFEST_PATH, cache_dir, PLAN_SHA256, MANIFEST_SHA256
    )

    results: list[dict[str, object]] = []
    for row in manifest_rows:
        fpath = cache_dir / row["local_filename"]
        hdr = parse_flac_streaminfo(fpath)
        samples = decode_flac_prefix_samples(fpath, EXPECTED_SAMPLES)
        results.append(analyze_waveform(samples, hdr, row))

    agg = evaluate_verdict(results)
    text = render_summary(results, agg)
    if args.no_write:
        sys.stdout.write(text)
    else:
        SUMMARY_PATH.write_bytes(text.encode("utf-8"))
        print(f"Wrote {SUMMARY_PATH.name} ({len(text.encode('utf-8'))} bytes), VERDICT={agg['verdict']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
