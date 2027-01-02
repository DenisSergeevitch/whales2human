"""Prespecified blind 24-minute intake audit of the EMSO-ERIC / PLOCAN ESTOC archive.

Pure CPython 3.11+ standard library only (zero third-party dependencies).
Supports:
  --self-test           Run synthetic end-to-end verification checks without external audio.
  --no-write            Run the full 24-file analysis and verify byte-for-byte match against summary.txt.
  --data-dir PATH       Override external WAV cache directory (default: $WHALES_DATA_DIR or ~/whales2human-inputs/estoc-canary-intake).
"""
from __future__ import annotations

import argparse
import array
import csv
import hashlib
import math
import os
import random
import re
import struct
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
PLAN_PATH = HERE / "plan.md"
MANIFEST_PATH = HERE / "manifest.csv"
SUMMARY_PATH = HERE / "summary.txt"

PLAN_SHA256 = "7f2fce068e340ff8bd06db55c7c884c225b240a2c51a16def6c827cb6afe6278"

FS = 256000
N_SAMPLES = 15_360_000
PCM_BYTES = 46_080_000
EXPECTED_FETCHED_BYTES = 46_080_512
EXPECTED_DATA_OFFSET = 512
FULL_SCALE_24 = 8_388_608.0
SCALE_I32_SHIFT = 2_147_483_648.0  # 2**31 = 8388608 * 256 (exact power of 2)
CLIP_EXACT_24 = 8_388_607
CLIP_99_24 = 8_304_721
EPS = 1e-30

SW_PROBE_BINS = (6, 12, 18, 24, 30)       # 3, 6, 9, 12, 15 kHz on W=512 (df=500 Hz)
HF_PROBE_BINS = (50, 80, 110, 140)        # 25, 40, 55, 70 kHz on W=512 (df=500 Hz)
CLOCK_PERIODS_FILE = (0.5, 1.0, 2.0, 5.0, 10.0)
CLOCK_PERIODS_TRAIN = (0.5, 1.0, 1.5, 2.0)

_SUMPROD = getattr(
    math,
    "sumprod",
    lambda a, b: math.fsum(x * y for x, y in zip(a, b, strict=True)),
)


def require(cond: bool, msg: str) -> None:
    if not cond:
        raise RuntimeError(msg)


def quantile(sorted_vals: list[float], q: float) -> float:
    m = len(sorted_vals)
    if m == 0:
        raise ValueError("empty sequence")
    if m == 1:
        return float(sorted_vals[0])
    pos = q * (m - 1)
    lo = math.floor(pos)
    hi = math.ceil(pos)
    return sorted_vals[lo] + (pos - lo) * (sorted_vals[hi] - sorted_vals[lo])


def median_val(vals: list[float]) -> float:
    return quantile(sorted(vals), 0.5)


def iqr_val(vals: list[float]) -> float:
    s = sorted(vals)
    return quantile(s, 0.75) - quantile(s, 0.25)


def sample_stdev(vals: list[float]) -> float:
    m = len(vals)
    if m < 2:
        return 0.0
    mu = math.fsum(vals) / m
    var = math.fsum((v - mu) * (v - mu) for v in vals) / (m - 1)
    return math.sqrt(max(var, 0.0))


def mad_sigma(vals: list[float]) -> float:
    med = median_val(vals)
    return 1.4826 * median_val([abs(v - med) for v in vals])


def fft_inplace(a: list[complex], inverse: bool = False) -> list[complex]:
    n = len(a)
    j = 0
    for i in range(1, n):
        bit = n >> 1
        while j & bit:
            j ^= bit
            bit >>= 1
        j ^= bit
        if i < j:
            a[i], a[j] = a[j], a[i]
    sign = 1.0 if inverse else -1.0
    length = 2
    while length <= n:
        ang = sign * 2.0 * math.pi / length
        wlen = complex(math.cos(ang), math.sin(ang))
        half = length >> 1
        for i in range(0, n, length):
            w = 1.0 + 0.0j
            for k in range(i, i + half):
                u = a[k]
                v = a[k + half] * w
                a[k] = u + v
                a[k + half] = u - v
                w *= wlen
        length <<= 1
    if inverse:
        inv_n = 1.0 / n
        for i in range(n):
            a[i] *= inv_n
    return a


def bp_weight(freq_hz: float) -> float:
    if freq_hz <= 1500.0 or freq_hz >= 18000.0:
        return 0.0
    if 2000.0 <= freq_hz <= 16000.0:
        return 1.0
    if freq_hz < 2000.0:
        return 0.5 * (1.0 - math.cos(math.pi * (freq_hz - 1500.0) / 500.0))
    return 0.5 * (1.0 + math.cos(math.pi * (freq_hz - 16000.0) / 2000.0))


def hilbert_bp_env(seg: list[float]) -> list[float]:
    n = len(seg)
    mu = math.fsum(seg) / n
    a = [complex(v - mu, 0.0) for v in seg]
    fft_inplace(a, inverse=False)
    df = FS / n
    a[0] = 0.0j
    half = n // 2
    for m in range(1, half):
        w = bp_weight(m * df)
        a[m] *= 2.0 * w
    for m in range(half, n):
        a[m] = 0.0j
    fft_inplace(a, inverse=True)
    return [abs(z) for z in a]


def zero_phase_bp_real(seg: list[float]) -> list[float]:
    n = len(seg)
    mu = math.fsum(seg) / n
    a = [complex(v - mu, 0.0) for v in seg]
    fft_inplace(a, inverse=False)
    df = FS / n
    a[0] = 0.0j
    half = n // 2
    a[half] = 0.0j
    for m in range(1, half):
        w = bp_weight(m * df)
        a[m] *= w
        a[n - m] *= w
    fft_inplace(a, inverse=True)
    return [z.real for z in a]


def _make_hann(n: int) -> tuple[float, ...]:
    return tuple(0.5 * (1.0 - math.cos(2.0 * math.pi * i / n)) for i in range(n))


HANN_4096 = _make_hann(4096)
HANN_1024 = _make_hann(1024)
HANN_512 = _make_hann(512)
U_4096 = math.fsum(w * w for w in HANN_4096)  # 1536.0
U_1024 = math.fsum(w * w for w in HANN_1024)  # 384.0
U_512 = math.fsum(w * w for w in HANN_512)    # 192.0


def _build_probe_bases(bins: tuple[int, ...]) -> list[tuple[tuple[float, ...], tuple[float, ...]]]:
    out = []
    for k in bins:
        c = tuple(HANN_512[n] * math.cos(2.0 * math.pi * k * n / 512.0) / SCALE_I32_SHIFT for n in range(512))
        s = tuple(HANN_512[n] * math.sin(2.0 * math.pi * k * n / 512.0) / SCALE_I32_SHIFT for n in range(512))
        out.append((c, s))
    return out


SW_BASES = _build_probe_bases(SW_PROBE_BINS)
HF_BASES = _build_probe_bases(HF_PROBE_BINS)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(1 << 20):
            h.update(chunk)
    return h.hexdigest()


def parse_wav_header(header_bytes: bytes, fetched_bytes: int, depth_m: int) -> dict:
    if len(header_bytes) < 44:
        return {"header_ok": False, "error": "truncated_header"}
    riff_magic = header_bytes[0:4]
    riff_size = struct.unpack_from("<I", header_bytes, 4)[0]
    wave_magic = header_bytes[8:12]
    fmt_info = None
    data_offset = -1
    header_data_bytes = -1
    aux_chunks: list[str] = []
    aux_texts: list[str] = []

    pos = 12
    limit = len(header_bytes)
    while pos + 8 <= limit:
        cid_raw = header_bytes[pos : pos + 4]
        csize = struct.unpack_from("<I", header_bytes, pos + 4)[0]
        cid = cid_raw.decode("latin1")
        payload_start = pos + 8
        if cid == "fmt " and payload_start + 16 <= limit:
            af, ch, sr, br, ba, bps = struct.unpack_from("<HHIIHH", header_bytes, payload_start)
            fmt_info = {
                "audio_format": af,
                "channels": ch,
                "sample_rate": sr,
                "byte_rate": br,
                "block_align": ba,
                "bits_per_sample": bps,
            }
        elif cid == "data":
            data_offset = payload_start
            header_data_bytes = csize
            break
        else:
            tag = cid.strip() or cid
            aux_chunks.append(f"{tag}:{csize}")
            if payload_start + csize <= limit:
                raw_payload = header_bytes[payload_start : payload_start + csize]
                printable = "".join(chr(b) if 32 <= b < 127 else " " for b in raw_payload)
                compact = " ".join(printable.split())
                if compact:
                    aux_texts.append(f"{tag}={compact[:160]}")
        step = csize + (csize & 1)
        pos = payload_start + step

    expected_header_data = 46_080_000 if depth_m == 90 else 230_400_000
    avail_pcm = fetched_bytes - data_offset if data_offset >= 0 else -1
    header_ok = (
        riff_magic == b"RIFF"
        and wave_magic == b"WAVE"
        and fmt_info is not None
        and fmt_info["audio_format"] == 1
        and fmt_info["channels"] == 1
        and fmt_info["sample_rate"] == FS
        and fmt_info["byte_rate"] == FS * 3
        and fmt_info["block_align"] == 3
        and fmt_info["bits_per_sample"] == 24
        and data_offset == EXPECTED_DATA_OFFSET
        and avail_pcm == PCM_BYTES
        and header_data_bytes == expected_header_data
    )
    return {
        "header_ok": header_ok,
        "riff_size": riff_size,
        "fmt": fmt_info,
        "data_offset": data_offset,
        "header_data_bytes": header_data_bytes,
        "available_pcm_bytes": avail_pcm,
        "aux_chunks": ",".join(aux_chunks) if aux_chunks else "none",
        "aux_text": " ; ".join(aux_texts) if aux_texts else "none",
    }


def unpack_pcm24_to_i32_shifted(pcm: bytes) -> array.array:
    n = len(pcm) // 3
    buf = bytearray(4 * n)
    buf[1::4] = pcm[0::3]
    buf[2::4] = pcm[1::3]
    buf[3::4] = pcm[2::3]
    arr = array.array("i")
    arr.frombytes(buf)
    if sys.byteorder != "little":
        arr.byteswap()
    return arr


def clock_tick_check(times_s: list[float]) -> tuple[bool, float, float]:
    n = len(times_s)
    if n < 10:
        return False, 0.0, 1.0
    c = math.fsum(math.cos(2.0 * math.pi * t) for t in times_s) / n
    s = math.fsum(math.sin(2.0 * math.pi * t) for t in times_s) / n
    r_1hz = math.hypot(c, s)
    p_ray = math.exp(-n * r_1hz * r_1hz)

    dts = [times_s[i + 1] - times_s[i] for i in range(n - 1)]
    dts_filt = [dt for dt in dts if 0.05 <= dt <= 10.5]
    ray_flag = (r_1hz >= 0.80) and (p_ray < 1e-4)
    cv_flag = False
    per_flag = False
    if len(dts_filt) >= 8:
        mu = math.fsum(dts_filt) / len(dts_filt)
        cv = sample_stdev(dts_filt) / max(mu, EPS)
        cv_flag = cv < 0.015
        med_dt = median_val(dts_filt)
        iqr_dt = iqr_val(dts_filt)
        per_flag = any(abs(med_dt - p) <= 0.005 for p in CLOCK_PERIODS_FILE) and (iqr_dt <= 0.005)
    return (ray_flag or cv_flag or per_flag), r_1hz, p_ray


def analyze_pcm(arr: array.array, depth_m: int, header_info: dict) -> dict:
    n = len(arr)
    require(n == N_SAMPLES, f"expected {N_SAMPLES} samples, got {n}")
    mv = memoryview(arr)

    # 1. Hardware waveform metrics
    mn_i32 = min(arr)
    mx_i32 = max(arr)
    sum_i32 = sum(arr)
    dc_fs = sum_i32 / (n * SCALE_I32_SHIFT)
    dc_ppm = dc_fs * 1e6
    dc_fail = abs(dc_fs) > 0.01

    sq_i32 = _SUMPROD(arr, arr)
    mean_sq_fs = sq_i32 / (n * SCALE_I32_SHIFT * SCALE_I32_SHIFT)
    ac_var = max(mean_sq_fs - dc_fs * dc_fs, EPS)
    rms_dbfs = 10.0 * math.log10(ac_var)

    peak_abs_i24 = max(abs(mn_i32), abs(mx_i32)) >> 8
    peak_dbfs = 20.0 * math.log10(max(peak_abs_i24 / FULL_SCALE_24, EPS))

    clip_exact_thr = CLIP_EXACT_24 << 8
    clip_99_thr = CLIP_99_24 << 8
    clip_exact_n = 0
    clip_99_n = 0
    need_clip_scan = (mx_i32 >= clip_99_thr) or (mn_i32 <= -clip_99_thr)

    flatline_1ms_n = 0
    max_flatline_run_ms = 0
    cur_run = 0
    for b in range(0, n, 256):
        blk = mv[b : b + 256]
        bmn = min(blk)
        bmx = max(blk)
        if bmn == bmx:
            flatline_1ms_n += 1
            cur_run += 1
            if cur_run > max_flatline_run_ms:
                max_flatline_run_ms = cur_run
        else:
            cur_run = 0
        if need_clip_scan and (bmx >= clip_99_thr or bmn <= -clip_99_thr):
            for v in blk:
                av = -v if v < 0 else v
                if av >= clip_99_thr:
                    clip_99_n += 1
                    if av >= clip_exact_thr:
                        clip_exact_n += 1

    clip_fail = clip_exact_n > 1536
    dropout_fail = (max_flatline_run_ms >= 10) or (flatline_1ms_n >= 100)
    hw_ok = bool(header_info["header_ok"]) and (not dc_fail) and (not clip_fail) and (not dropout_fail)

    # 2. Noise-floor Welch median PSD across 60 x 4096-sample windows (t = 0..59 s)
    psd_scale_4096 = 1.0 / (FS * U_4096)
    psd_cols: list[list[float]] = [[] for _ in range(2049)]
    for sec in range(60):
        start = sec * FS
        seg_i32 = mv[start : start + 4096]
        mu = sum(seg_i32) / (4096.0 * SCALE_I32_SHIFT)
        inv_s = 1.0 / SCALE_I32_SHIFT
        buf = [complex((seg_i32[i] * inv_s - mu) * HANN_4096[i], 0.0) for i in range(4096)]
        fft_inplace(buf, inverse=False)
        for m in range(1, 2048):
            z = buf[m]
            psd_cols[m].append(2.0 * (z.real * z.real + z.imag * z.imag) * psd_scale_4096)

    p_med = [0.0] * 2049
    l_med = [0.0] * 2049
    for m in range(1, 2048):
        pm = median_val(psd_cols[m])
        p_med[m] = pm
        l_med[m] = 10.0 * math.log10(max(pm, EPS))

    lf_psd = median_val(l_med[1:9])
    mid_psd = median_val(l_med[9:33])
    sw_psd = median_val(l_med[33:257])
    hf_psd = median_val(l_med[320:1281])
    vhf_psd = median_val(l_med[1281:1921])

    # Tonal narrowband electronic lines (bins 16..1920 -> 1.0..120.0 kHz)
    n_tonal_lines = 0
    max_tonal_prom = -999.0
    max_tonal_khz = 0.0
    for m in range(16, 1921):
        if l_med[m] >= l_med[m - 1] and l_med[m] > l_med[m + 1]:
            flank = l_med[m - 8 : m - 1] + l_med[m + 2 : m + 9]
            prom = l_med[m] - median_val(flank)
            if prom > max_tonal_prom:
                max_tonal_prom = prom
                max_tonal_khz = m * 0.0625
            if prom >= 15.0:
                n_tonal_lines += 1
    if max_tonal_prom < -900.0:
        max_tonal_prom = 0.0

    # 3. Continuous 2.0-ms scan across all 30,000 frames (100% coverage)
    n_frames = n // 512  # 30,000
    e_sw = [0.0] * n_frames
    e_hf = [0.0] * n_frames
    sp = _SUMPROD
    psd_scale_512 = 2.0 / (FS * U_512)
    inv_sw_n = psd_scale_512 / len(SW_BASES)
    inv_hf_n = psd_scale_512 / len(HF_BASES)

    for j in range(n_frames):
        seg = mv[j * 512 : (j + 1) * 512]
        acc_sw = 0.0
        for cb, sb in SW_BASES:
            re = sp(seg, cb)
            im = sp(seg, sb)
            acc_sw += re * re + im * im
        e_sw[j] = acc_sw * inv_sw_n

        acc_hf = 0.0
        for cb, sb in HF_BASES:
            re = sp(seg, cb)
            im = sp(seg, sb)
            acc_hf += re * re + im * im
        e_hf[j] = acc_hf * inv_hf_n

    bg_sw = max(median_val(e_sw), EPS)
    bg_hf = max(median_val(e_hf), EPS)
    inv_bg_sw = 1.0 / bg_sw
    inv_bg_hf = 1.0 / bg_hf

    # Peak picking on interior frames j in [150, 29849]
    cand: list[tuple[float, int]] = []
    for j in range(150, 29850):
        s_sw = 10.0 * math.log10(max(e_sw[j], EPS) * inv_bg_sw)
        s_hf = 10.0 * math.log10(max(e_hf[j], EPS) * inv_bg_hf)
        sc = s_sw if s_sw >= s_hf else s_hf
        if sc >= 12.0:
            cand.append((-sc, j))
    cand.sort()

    accepted_frames: list[int] = []
    blocked = bytearray(n_frames)
    for _neg_sc, j in cand:
        if not blocked[j]:
            accepted_frames.append(j)
            lo = j - 10 if j >= 10 else 0
            hi = j + 11 if j + 11 <= n_frames else n_frames
            for u in range(lo, hi):
                blocked[u] = 1
    accepted_frames.sort()

    # Full-band 1,024-sample classification & exact 3.90625 us peak timestamps
    w_sw_bg = max(math.fsum(p_med[33:257]) / 224.0, EPS)
    w_hf_bg = max(math.fsum(p_med[320:1281]) / 961.0, EPS)
    psd_scale_1024 = 1.0 / (FS * U_1024)
    inv_s = 1.0 / SCALE_I32_SHIFT

    peaks_all_t: list[float] = []
    sw_clicks: list[dict] = []
    hf_clicks_n = 0
    other_n = 0

    for j in accepted_frames:
        win_start = 512 * j - 256
        seg_i32 = mv[win_start : win_start + 1024]
        seg_f = [v * inv_s for v in seg_i32]
        mu = math.fsum(seg_f) / 1024.0
        buf = [complex((seg_f[i] - mu) * HANN_1024[i], 0.0) for i in range(1024)]
        fft_inplace(buf, inverse=False)

        s_psd = [0.0] * 513
        for m in range(1, 512):
            z = buf[m]
            s_psd[m] = 2.0 * (z.real * z.real + z.imag * z.imag) * psd_scale_1024
        s_psd[512] = (buf[512].real ** 2 + buf[512].imag ** 2) * psd_scale_1024

        p_lf = math.fsum(s_psd[2:7]) / 5.0
        p_sw = math.fsum(s_psd[8:65]) / 57.0
        p_hf = math.fsum(s_psd[80:321]) / 241.0

        sw_over_hf_db = 10.0 * math.log10(max(p_sw, EPS) / max(p_hf, EPS))
        sw_over_lf_db = 10.0 * math.log10(max(p_sw, EPS) / max(p_lf, EPS))

        best_m = 4
        best_v = s_psd[4]
        for m in range(5, 481):
            if s_psd[m] > best_v:
                best_v = s_psd[m]
                best_m = m
        peak_freq_khz = 0.25 * best_m

        band_snr_sw_db = 10.0 * math.log10(max(p_sw, EPS) / w_sw_bg)
        band_snr_hf_db = 10.0 * math.log10(max(p_hf, EPS) / w_hf_bg)

        local_pre_sw = max(median_val(e_sw[j - 60 : j - 10]), EPS)
        local_pre_hf = max(median_val(e_hf[j - 60 : j - 10]), EPS)
        local_imp_sw_db = 10.0 * math.log10(max(e_sw[j], EPS) / local_pre_sw)
        local_imp_hf_db = 10.0 * math.log10(max(e_hf[j], EPS) / local_pre_hf)

        is_sw = (
            band_snr_sw_db >= 12.0
            and sw_over_hf_db >= 6.0
            and sw_over_lf_db >= 3.0
            and 2.0 <= peak_freq_khz <= 18.0
            and local_imp_sw_db >= 8.0
        )
        is_hf = (
            (not is_sw)
            and band_snr_hf_db >= 12.0
            and sw_over_hf_db < 0.0
            and peak_freq_khz >= 20.0
            and local_imp_hf_db >= 8.0
        )

        if is_sw:
            y_bp = zero_phase_bp_real(seg_f)
            best_n = 256
            best_amp = abs(y_bp[256])
            for idx in range(257, 768):
                av = abs(y_bp[idx])
                if av > best_amp:
                    best_amp = av
                    best_n = idx
            p_k = win_start + best_n
            t_k = p_k / FS
            sw_clicks.append(
                {
                    "p_k": p_k,
                    "t_k": t_k,
                    "band_snr_sw_db": band_snr_sw_db,
                    "sw_over_hf_db": sw_over_hf_db,
                }
            )
            peaks_all_t.append(t_k)
        else:
            best_n = 256
            best_amp = abs(seg_f[256] - mu)
            for idx in range(257, 768):
                av = abs(seg_f[idx] - mu)
                if av > best_amp:
                    best_amp = av
                    best_n = idx
            p_k = win_start + best_n
            t_k = p_k / FS
            peaks_all_t.append(t_k)
            if is_hf:
                hf_clicks_n += 1
            else:
                other_n += 1

    peaks_all_t.sort()
    sw_clicks.sort(key=lambda c: c["p_k"])

    # 4. File-level periodic electronic recorder tick check
    tick_all, r_1hz_all, p_ray_all = clock_tick_check(peaks_all_t)
    tick_sw, r_1hz_sw, p_ray_sw = clock_tick_check([c["t_k"] for c in sw_clicks])
    clock_tick_file = tick_all or tick_sw

    # Candidate SW train builder
    kept_sw: list[dict] = []
    for c in sw_clicks:
        if not kept_sw or (c["t_k"] - kept_sw[-1]["t_k"] >= 0.250):
            kept_sw.append(c)

    raw_runs: list[list[dict]] = []
    if kept_sw:
        cur = [kept_sw[0]]
        for c in kept_sw[1:]:
            dt = c["t_k"] - cur[-1]["t_k"]
            if 0.35 <= dt <= 2.00:
                cur.append(c)
            else:
                if len(cur) >= 6:
                    raw_runs.append(cur)
                cur = [c]
        if len(cur) >= 6:
            raw_runs.append(cur)

    n_trains_clock_rej = 0
    n_trains_irreg_rej = 0
    sw_trains: list[dict] = []
    bound_ms = 130.0 if depth_m == 90 else 210.0

    for run in raw_runs:
        icis = [run[i + 1]["t_k"] - run[i]["t_k"] for i in range(len(run) - 1)]
        med_ici = median_val(icis)
        mean_ici = math.fsum(icis) / len(icis)
        cv_ici = sample_stdev(icis) / max(mean_ici, EPS)
        iqr_ici = iqr_val(icis)

        is_clock = (cv_ici < 0.015) or (
            min(abs(med_ici - p) for p in CLOCK_PERIODS_TRAIN) <= 0.005 and iqr_ici <= 0.005
        )
        if is_clock:
            n_trains_clock_rej += 1
            continue
        if cv_ici > 0.35:
            n_trains_irreg_rej += 1
            continue

        # 5. High-resolution IPI (3.90625 us) & built-in physical surface-echo test
        if len(run) <= 30:
            stack_clicks = list(run)
        else:
            top30 = sorted(run, key=lambda c: (-c["band_snr_sw_db"], c["p_k"]))[:30]
            stack_clicks = sorted(top30, key=lambda c: c["p_k"])

        # IPI autocorrelation on 8,192-sample snippets
        r_all: list[list[float]] = []
        for c in stack_clicks:
            pk = c["p_k"]
            seg = [v * inv_s for v in mv[pk - 1024 : pk + 7168]]
            env = hilbert_bp_env(seg)
            z = [complex(v, 0.0) for v in env] + [0.0j] * 8192
            fft_inplace(z, inverse=False)
            for idx in range(16384):
                zr = z[idx].real
                zi = z[idx].imag
                z[idx] = complex(zr * zr + zi * zi, 0.0)
            fft_inplace(z, inverse=True)
            r0 = max(z[0].real, EPS)
            r_all.append([z[tau].real / r0 for tau in range(256, 2433)])

        n_lags_full = len(r_all[0])  # 2177 lags (tau = 256..2432)
        n_st = len(r_all)
        r_mean = [math.fsum(r[i] for r in r_all) / n_st for i in range(n_lags_full)]
        even_rows = r_all[0::2]
        odd_rows = r_all[1::2]
        r_even = [math.fsum(r[i] for r in even_rows) / len(even_rows) for i in range(n_lags_full)]
        r_odd = [math.fsum(r[i] for r in odd_rows) / len(odd_rows) for i in range(n_lags_full)]

        def detrend_ipi(rcurve: list[float]) -> list[float]:
            ps = [0.0] * (len(rcurve) + 1)
            for idx, val in enumerate(rcurve):
                ps[idx + 1] = ps[idx] + val
            det = []
            for tau in range(384, 2305):
                idx = tau - 256
                left = ps[idx - 32] - ps[idx - 128]
                right = ps[idx + 129] - ps[idx + 33]
                det.append(rcurve[idx] - (left + right) / 192.0)
            return det

        d_mean = detrend_ipi(r_mean)
        d_even = detrend_ipi(r_even)
        d_odd = detrend_ipi(r_odd)

        dm_med = median_val(d_mean)
        dm_mad = max(mad_sigma(d_mean), EPS)
        z_ipi = [(v - dm_med) / dm_mad for v in d_mean]

        best_i = 0
        for idx in range(1, len(z_ipi)):
            if z_ipi[idx] > z_ipi[best_i]:
                best_i = idx
        best_e = 0
        for idx in range(1, len(d_even)):
            if d_even[idx] > d_even[best_e]:
                best_e = idx
        best_o = 0
        for idx in range(1, len(d_odd)):
            if d_odd[idx] > d_odd[best_o]:
                best_o = idx

        ipi_ms = (384 + best_i) / 256.0
        ipi_even_ms = (384 + best_e) / 256.0
        ipi_odd_ms = (384 + best_o) / 256.0
        ipi_diff_ms = abs(ipi_odd_ms - ipi_even_ms)
        z_ipi_max = z_ipi[best_i]
        ipi_confirmed = (z_ipi_max >= 5.0) and (ipi_diff_ms <= 0.15)

        # Surface-echo stack on 65,536-sample snippets ([-4.0, +252.0) ms)
        echo_rows: list[list[float]] = []
        for c in stack_clicks:
            pk = c["p_k"]
            seg = [v * inv_s for v in mv[pk - 1024 : pk + 64512]]
            env = hilbert_bp_env(seg)
            bins = [
                math.sqrt(_SUMPROD(env[b * 64 : (b + 1) * 64], env[b * 64 : (b + 1) * 64]) / 64.0)
                for b in range(1024)
            ]
            pk_val = max(bins[12:33])
            inv_pk = 1.0 / max(pk_val, EPS)
            echo_rows.append([v * inv_pk for v in bins])

        e_stack = [median_val([row[b] for row in echo_rows]) for b in range(1024)]
        ps_e = [0.0] * 1025
        for idx, val in enumerate(e_stack):
            ps_e[idx + 1] = ps_e[idx] + val

        e_det: list[float] = []
        e_lags: list[float] = []
        for b in range(56, 997):
            bg = ((ps_e[b - 4] - ps_e[b - 20]) + (ps_e[b + 21] - ps_e[b + 5])) / 32.0
            e_det.append(e_stack[b] - bg)
            e_lags.append((b - 16) * 0.25 + 0.125)

        me = median_val(e_det)
        made = max(mad_sigma(e_det), EPS)
        z_echo = [(v - me) / made for v in e_det]

        z_in = -1e9
        lag_in = 0.0
        z_out = -1e9
        lag_out = 0.0
        for ze, lg in zip(z_echo, e_lags):
            if lg <= bound_ms:
                if ze > z_in:
                    z_in = ze
                    lag_in = lg
            else:
                if ze > z_out:
                    z_out = ze
                    lag_out = lg

        if z_out >= 6.0 and z_out > z_in:
            echo_status = "ECHO_BOUND_VIOLATION"
        elif z_in >= 6.0:
            echo_status = "ECHO_PHYSICAL_PASS"
        else:
            echo_status = "ECHO_ABSENT"

        sw_trains.append(
            {
                "n_clicks": len(run),
                "start_s": run[0]["t_k"],
                "end_s": run[-1]["t_k"],
                "median_ici_s": med_ici,
                "cv_ici": cv_ici,
                "iqr_ici_s": iqr_ici,
                "med_sw_snr_db": median_val([c["band_snr_sw_db"] for c in run]),
                "med_sw_hf_db": median_val([c["sw_over_hf_db"] for c in run]),
                "n_stack": len(stack_clicks),
                "ipi_ms": ipi_ms,
                "z_ipi": z_ipi_max,
                "ipi_even_ms": ipi_even_ms,
                "ipi_odd_ms": ipi_odd_ms,
                "ipi_diff_ms": ipi_diff_ms,
                "ipi_confirmed": ipi_confirmed,
                "echo_bound_ms": bound_ms,
                "echo_in_ms": lag_in,
                "z_echo_in": z_in,
                "echo_out_ms": lag_out,
                "z_echo_out": z_out,
                "echo_status": echo_status,
            }
        )

    return {
        "header_ok": header_info["header_ok"],
        "hw_ok": hw_ok,
        "aux_chunks": header_info["aux_chunks"],
        "aux_text": header_info["aux_text"],
        "dc_ppm": dc_ppm,
        "rms_dbfs": rms_dbfs,
        "peak_dbfs": peak_dbfs,
        "clip_exact_n": clip_exact_n,
        "clip_99_n": clip_99_n,
        "flatline_1ms_n": flatline_1ms_n,
        "max_flatline_run_ms": max_flatline_run_ms,
        "clock_tick_file": clock_tick_file,
        "r_1hz": r_1hz_all,
        "p_rayleigh": p_ray_all,
        "n_tonal_lines": n_tonal_lines,
        "max_tonal_prom_db": max_tonal_prom,
        "max_tonal_khz": max_tonal_khz,
        "lf_psd": lf_psd,
        "mid_psd": mid_psd,
        "sw_psd": sw_psd,
        "hf_psd": hf_psd,
        "vhf_psd": vhf_psd,
        "n_peaks_all": len(peaks_all_t),
        "n_sw_clicks": len(sw_clicks),
        "n_hf_clicks": hf_clicks_n,
        "n_other": other_n,
        "n_sw_kept_250ms": len(kept_sw),
        "n_trains_clock_rej": n_trains_clock_rej,
        "n_trains_irreg_rej": n_trains_irreg_rej,
        "sw_trains": sw_trains,
    }


def resolve_wav_path(data_dir: Path, local_filename: str) -> Path:
    direct = data_dir / local_filename
    if direct.is_file():
        return direct
    nested = data_dir / "estoc-canary-intake" / local_filename
    if nested.is_file():
        return nested
    raise SystemExit(f"Missing cached WAV file: {local_filename} (checked {data_dir})")


def compute_verdict(file_results: list[dict]) -> dict:
    hw_fail = sum(1 for r in file_results if not r["hw_ok"])
    tick_files = sum(1 for r in file_results if r["clock_tick_file"])
    sw_train_dates = len({r["folder_date"] for r in file_results if r["sw_trains"]})
    sw_train_total = sum(len(r["sw_trains"]) for r in file_results)
    ipi_dates = len({r["folder_date"] for r in file_results if any(t["ipi_confirmed"] for t in r["sw_trains"])})
    echo_pass_dates = len(
        {r["folder_date"] for r in file_results if any(t["echo_status"] == "ECHO_PHYSICAL_PASS" for t in r["sw_trains"])}
    )
    confirmed_dates = len(
        {
            r["folder_date"]
            for r in file_results
            if any(t["ipi_confirmed"] or t["echo_status"] == "ECHO_PHYSICAL_PASS" for t in r["sw_trains"])
        }
    )
    echo_viol_trains = sum(
        1 for r in file_results for t in r["sw_trains"] if t["echo_status"] == "ECHO_BOUND_VIOLATION"
    )
    hf_click_dates = len({r["folder_date"] for r in file_results if r["n_hf_clicks"] > 0})
    hf_click_total = sum(r["n_hf_clicks"] for r in file_results)

    if hw_fail >= 3 or tick_files >= 6 or echo_viol_trains >= 2:
        verdict = "HARDWARE_OR_UNSUITABLE"
    elif sw_train_dates >= 3 and confirmed_dates >= 2:
        verdict = "USABLE_ARCHIVE"
    else:
        verdict = "LOW_YIELD_ARCHIVE"

    return {
        "hw_integrity_fail_files": hw_fail,
        "clock_tick_files": tick_files,
        "sw_train_dates": sw_train_dates,
        "sw_train_total": sw_train_total,
        "confirmed_dates_ipi_or_echo": confirmed_dates,
        "ipi_confirmed_dates": ipi_dates,
        "echo_pass_dates": echo_pass_dates,
        "echo_violation_trains": echo_viol_trains,
        "hf_click_dates": hf_click_dates,
        "hf_click_total": hf_click_total,
        "verdict": verdict,
    }


def fmt_p(p: float) -> str:
    return f"{max(p, 1e-30):.4e}"


def render_summary(manifest_rows: list[dict], file_results: list[dict], vdict: dict) -> str:
    lines: list[str] = []
    lines.append("# ESTOC Canary Islands 24-minute blind intake pilot summary")
    lines.append(f"plan_sha256={PLAN_SHA256}")
    lines.append(f"manifest_rows={len(manifest_rows)}")
    lines.append(f"unique_dates={len({r['folder_date'] for r in manifest_rows})}")
    lines.append(f"total_fetched_bytes={sum(int(r['fetched_bytes']) for r in manifest_rows)}")
    lines.append(f"total_duration_s={len(manifest_rows) * 60.0:.6f}")

    lines.append("[FILE_INTEGRITY]")
    lines.append(
        "sample_id|deployment|depth_m|folder_date|utc_start|header_ok|hw_ok|aux_chunks|"
        "dc_ppm|rms_dbfs|peak_dbfs|clip_exact_n|clip_99_n|flatline_1ms_n|max_flatline_run_ms|"
        "clock_tick_file|r_1hz|p_rayleigh|n_tonal_lines|max_tonal_prom_db|max_tonal_khz"
    )
    for r in file_results:
        lines.append(
            f"{r['sample_id']}|{r['deployment']}|{r['depth_m']}|{r['folder_date']}|{r['utc_start']}|"
            f"{int(r['header_ok'])}|{int(r['hw_ok'])}|{r['aux_chunks']}|"
            f"{r['dc_ppm']:.3f}|{r['rms_dbfs']:.3f}|{r['peak_dbfs']:.3f}|"
            f"{r['clip_exact_n']}|{r['clip_99_n']}|{r['flatline_1ms_n']}|{r['max_flatline_run_ms']}|"
            f"{int(r['clock_tick_file'])}|{r['r_1hz']:.4f}|{fmt_p(r['p_rayleigh'])}|"
            f"{r['n_tonal_lines']}|{r['max_tonal_prom_db']:.3f}|{r['max_tonal_khz']:.4f}"
        )

    lines.append("[HEADER_AUX_TEXT]")
    lines.append("sample_id|deployment|folder_date|aux_text")
    for r in file_results:
        lines.append(f"{r['sample_id']}|{r['deployment']}|{r['folder_date']}|{r['aux_text']}")

    lines.append("[NOISE_FLOOR_PSD_DBFS_PER_HZ]")
    lines.append(
        "sample_id|deployment|depth_m|folder_date|lf_62_500hz|mid_500_2khz|sw_2_16khz|hf_20_80khz|vhf_80_120khz"
    )
    for r in file_results:
        lines.append(
            f"{r['sample_id']}|{r['deployment']}|{r['depth_m']}|{r['folder_date']}|"
            f"{r['lf_psd']:.3f}|{r['mid_psd']:.3f}|{r['sw_psd']:.3f}|{r['hf_psd']:.3f}|{r['vhf_psd']:.3f}"
        )

    lines.append("[TRANSIENTS_AND_TRAINS]")
    lines.append(
        "sample_id|deployment|depth_m|folder_date|n_peaks_all|n_sw_clicks|n_hf_clicks|n_other|"
        "n_sw_kept_250ms|n_trains_clock_rej|n_trains_irreg_rej|n_sw_trains|"
        "n_ipi_confirmed|n_echo_pass|n_echo_violation|n_echo_absent"
    )
    for r in file_results:
        tr = r["sw_trains"]
        n_ipi = sum(1 for t in tr if t["ipi_confirmed"])
        n_ep = sum(1 for t in tr if t["echo_status"] == "ECHO_PHYSICAL_PASS")
        n_ev = sum(1 for t in tr if t["echo_status"] == "ECHO_BOUND_VIOLATION")
        n_ea = sum(1 for t in tr if t["echo_status"] == "ECHO_ABSENT")
        lines.append(
            f"{r['sample_id']}|{r['deployment']}|{r['depth_m']}|{r['folder_date']}|"
            f"{r['n_peaks_all']}|{r['n_sw_clicks']}|{r['n_hf_clicks']}|{r['n_other']}|"
            f"{r['n_sw_kept_250ms']}|{r['n_trains_clock_rej']}|{r['n_trains_irreg_rej']}|{len(tr)}|"
            f"{n_ipi}|{n_ep}|{n_ev}|{n_ea}"
        )

    lines.append("[SW_TRAIN_DETAILS]")
    lines.append(
        "sample_id|train_idx|deployment|depth_m|folder_date|n_clicks|start_s|end_s|median_ici_s|"
        "cv_ici|iqr_ici_s|med_sw_snr_db|med_sw_hf_db|n_stack|ipi_ms|z_ipi|ipi_even_ms|ipi_odd_ms|"
        "ipi_diff_ms|ipi_confirmed|echo_bound_ms|echo_in_ms|z_echo_in|echo_out_ms|z_echo_out|echo_status"
    )
    train_rows = 0
    for r in file_results:
        for tidx, t in enumerate(r["sw_trains"], 1):
            train_rows += 1
            lines.append(
                f"{r['sample_id']}|{tidx}|{r['deployment']}|{r['depth_m']}|{r['folder_date']}|"
                f"{t['n_clicks']}|{t['start_s']:.4f}|{t['end_s']:.4f}|{t['median_ici_s']:.4f}|"
                f"{t['cv_ici']:.4f}|{t['iqr_ici_s']:.4f}|{t['med_sw_snr_db']:.3f}|{t['med_sw_hf_db']:.3f}|"
                f"{t['n_stack']}|{t['ipi_ms']:.4f}|{t['z_ipi']:.3f}|{t['ipi_even_ms']:.4f}|{t['ipi_odd_ms']:.4f}|"
                f"{t['ipi_diff_ms']:.4f}|{int(t['ipi_confirmed'])}|{t['echo_bound_ms']:.1f}|"
                f"{t['echo_in_ms']:.3f}|{t['z_echo_in']:.3f}|{t['echo_out_ms']:.3f}|{t['z_echo_out']:.3f}|"
                f"{t['echo_status']}"
            )
    if train_rows == 0:
        lines.append("NONE")

    lines.append("[DEPLOYMENT_SUMMARY]")
    lines.append(
        "deployment|depth_m|n_files|hw_ok_n|clock_tick_files_n|med_rms_dbfs|med_sw_psd_dbfs_hz|"
        "med_hf_psd_dbfs_hz|total_sw_clicks|total_hf_clicks|dates_with_sw_train|total_sw_trains|"
        "dates_ipi_confirmed|dates_echo_pass|dates_echo_violation"
    )
    for dep, depth in (("ESTOC_Feb2024_2025", 90), ("ESTOC_Abr2025_2026", 150)):
        sub = [r for r in file_results if r["deployment"] == dep]
        lines.append(
            f"{dep}|{depth}|{len(sub)}|{sum(int(r['hw_ok']) for r in sub)}|"
            f"{sum(int(r['clock_tick_file']) for r in sub)}|"
            f"{median_val([r['rms_dbfs'] for r in sub]):.3f}|"
            f"{median_val([r['sw_psd'] for r in sub]):.3f}|"
            f"{median_val([r['hf_psd'] for r in sub]):.3f}|"
            f"{sum(r['n_sw_clicks'] for r in sub)}|{sum(r['n_hf_clicks'] for r in sub)}|"
            f"{len({r['folder_date'] for r in sub if r['sw_trains']})}|"
            f"{sum(len(r['sw_trains']) for r in sub)}|"
            f"{len({r['folder_date'] for r in sub if any(t['ipi_confirmed'] for t in r['sw_trains'])})}|"
            f"{len({r['folder_date'] for r in sub if any(t['echo_status'] == 'ECHO_PHYSICAL_PASS' for t in r['sw_trains'])})}|"
            f"{len({r['folder_date'] for r in sub if any(t['echo_status'] == 'ECHO_BOUND_VIOLATION' for t in r['sw_trains'])})}"
        )

    lines.append("[VERDICT]")
    for key in (
        "hw_integrity_fail_files",
        "clock_tick_files",
        "sw_train_dates",
        "sw_train_total",
        "confirmed_dates_ipi_or_echo",
        "ipi_confirmed_dates",
        "echo_pass_dates",
        "echo_violation_trains",
        "hf_click_dates",
        "hf_click_total",
        "verdict",
    ):
        lines.append(f"{key}={vdict[key]}")

    return "\n".join(lines) + "\n"


def _synth_add_pulse(arr: array.array, center: int, freq_hz: float, sigma_ms: float, amp_fs: float) -> None:
    sigma = sigma_ms * 1e-3 * FS
    lo = max(0, int(center - 5 * sigma))
    hi = min(len(arr), int(center + 5 * sigma) + 1)
    scale = amp_fs * SCALE_I32_SHIFT
    for i in range(lo, hi):
        dt = i - center
        v = int(round(scale * math.exp(-0.5 * (dt / sigma) ** 2) * math.cos(2.0 * math.pi * freq_hz * dt / FS)))
        val = arr[i] + v
        if val > (CLIP_EXACT_24 << 8):
            val = CLIP_EXACT_24 << 8
        elif val < -(8_388_608 << 8):
            val = -(8_388_608 << 8)
        arr[i] = val


def _make_synth_noise(seed: int, std_fs: float = 0.001) -> array.array:
    # Fast deterministic broadband pseudo-noise by tiling an 8,192-sample white noise block with per-block sign/shift
    rng = random.Random(seed)
    base = [int(round(rng.gauss(0.0, std_fs) * FULL_SCALE_24)) << 8 for _ in range(16384)]
    arr = array.array("i", [0]) * N_SAMPLES
    pos = 0
    step = 16384
    while pos < N_SAMPLES:
        end = min(pos + step, N_SAMPLES)
        shift = rng.randrange(step)
        ln = end - pos
        if shift + ln <= step:
            arr[pos:end] = array.array("i", base[shift : shift + ln])
        else:
            part = step - shift
            arr[pos : pos + part] = array.array("i", base[shift:step])
            arr[pos + part : end] = array.array("i", base[0 : ln - part])
        pos = end
    return arr


def parse_plan_table(plan_text: str) -> list[dict]:
    pat = re.compile(
        r"^\|\s*(\d+)\s*\|\s*`([^`]+)`\s*\|\s*(\d+)\s*\|\s*(\d{2})\s*\|\s*(\d{4}-\d{2}-\d{2})\s*\|"
        r"\s*(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z)\s*\|\s*`([^`]+)`\s*\|"
        r"\s*(\d+)\s*\((\d+)/(\d+)\)\s*\|\s*([\d,]+)\s*\|\s*`([^`]+)`\s*\|$"
    )
    rows: list[dict] = []
    for line in plan_text.splitlines():
        m = pat.match(line.strip())
        if not m:
            continue
        rows.append(
            {
                "sample_id": int(m.group(1)),
                "deployment": m.group(2),
                "depth_m": int(m.group(3)),
                "calendar_month": m.group(4),
                "folder_date": m.group(5),
                "utc_start": m.group(6),
                "filename": m.group(7),
                "day_wav_total": int(m.group(8)),
                "day_wav_nominal": int(m.group(9)),
                "day_wav_offgrid": int(m.group(10)),
                "remote_bytes": int(m.group(11).replace(",", "")),
                "byte_range": m.group(12),
            }
        )
    return rows


def validate_manifest_against_plan(plan_text: str, manifest_rows: list[dict]) -> None:
    plan_rows = parse_plan_table(plan_text)
    if len(plan_rows) != 24:
        raise SystemExit(f"Expected 24 frozen sample rows in plan.md, found {len(plan_rows)}")
    if len(manifest_rows) != 24:
        raise SystemExit(f"Expected 24 manifest rows, got {len(manifest_rows)}")

    seen_ids: set[int] = set()
    seen_dates: set[str] = set()
    seen_local: set[str] = set()
    seen_sha: set[str] = set()

    for prow, mrow in zip(plan_rows, manifest_rows, strict=True):
        sid = int(mrow["sample_id"])
        if sid != prow["sample_id"]:
            raise SystemExit(f"manifest/plan sample_id mismatch: {sid} != {prow['sample_id']}")
        for key in ("deployment", "calendar_month", "folder_date", "utc_start", "filename", "byte_range"):
            if mrow[key] != prow[key]:
                raise SystemExit(f"manifest/plan mismatch on sample {sid} field {key}: {mrow[key]} != {prow[key]}")
        for int_key in ("depth_m", "day_wav_total", "day_wav_nominal", "day_wav_offgrid", "remote_bytes"):
            if int(mrow[int_key]) != prow[int_key]:
                raise SystemExit(f"manifest/plan mismatch on sample {sid} field {int_key}: {mrow[int_key]} != {prow[int_key]}")
        if not prow["filename"].endswith(".wav") or prow["byte_range"] != "0-46080511":
            raise SystemExit(f"Unexpected filename/byte_range in plan.md at sample {sid}")
        expected_local = (
            prow["filename"]
            if prow["deployment"] == "ESTOC_Feb2024_2025"
            else f"{prow['filename'][:-4]}.bytes{prow['byte_range']}.wav"
        )
        if mrow["local_filename"] != expected_local:
            raise SystemExit(
                f"manifest local_filename mismatch at sample {sid}: {mrow['local_filename']} != {expected_local}"
            )
        if sid in seen_ids or mrow["folder_date"] in seen_dates or mrow["local_filename"] in seen_local or mrow["sha256"] in seen_sha:
            raise SystemExit(f"Duplicate sample/date/file/sha256 detected at sample_id={sid}")
        seen_ids.add(sid)
        seen_dates.add(mrow["folder_date"])
        seen_local.add(mrow["local_filename"])
        seen_sha.add(mrow["sha256"])

    if len(seen_ids) != 24 or seen_ids != set(range(1, 25)) or len(seen_dates) != 24:
        raise SystemExit("Failed 24-sample / 24-date uniqueness check in pre-pass")


def verify_all_inputs_prepass(plan_text: str, manifest_rows: list[dict], data_dir: Path) -> list[tuple[dict, Path]]:
    validate_manifest_against_plan(plan_text, manifest_rows)
    verified: list[tuple[dict, Path]] = []
    for mrow in manifest_rows:
        wav_path = resolve_wav_path(data_dir, mrow["local_filename"])
        fsize = wav_path.stat().st_size
        expected_size = int(mrow["fetched_bytes"])
        if fsize != expected_size or fsize != EXPECTED_FETCHED_BYTES:
            raise SystemExit(f"Byte size mismatch for {mrow['local_filename']}: {fsize} != {expected_size}")
        actual_sha = sha256_file(wav_path)
        if actual_sha != mrow["sha256"]:
            raise SystemExit(f"SHA-256 mismatch for {mrow['local_filename']}: {actual_sha} != {mrow['sha256']}")
        verified.append((mrow, wav_path))
    return verified


def run_self_test() -> None:
    # 1. Verify RIFF/WAV 512-byte header parser and 24-bit unpacking round-trip
    test_vals = [-8_388_608, -123456, -1, 0, 1, 123456, 8_388_607]
    raw24 = b"".join(int(v).to_bytes(3, "little", signed=True) for v in test_vals)
    unpacked = unpack_pcm24_to_i32_shifted(raw24)
    require([v >> 8 for v in unpacked] == test_vals, "24-bit signed unpack mismatch")

    # 1b. Verify strict n >= 10 boundary on CLOCK_LOCKED_TICK (plan.md section 4.1)
    nine_ticks = [5.001 + float(k) for k in range(9)]
    ten_ticks = [5.001 + float(k) for k in range(10)]
    flag9, r9, p9 = clock_tick_check(nine_ticks)
    flag10, r10, p10 = clock_tick_check(ten_ticks)
    require((not flag9) and r9 == 0.0 and p9 == 1.0, f"n=9 must not trigger CLOCK_LOCKED_TICK: {(flag9, r9, p9)}")
    require(flag10 and r10 >= 0.99 and p10 < 1e-4, f"n=10 equal 1s ticks must trigger CLOCK_LOCKED_TICK: {(flag10, r10, p10)}")

    # 1c. Negative pre-pass tests: swapped (local_filename, sha256) and tampered day_wav_total must be rejected
    plan_txt = PLAN_PATH.read_text(encoding="utf-8")
    with MANIFEST_PATH.open("r", encoding="utf-8", newline="") as mf:
        mrows = list(csv.DictReader(mf))
    validate_manifest_against_plan(plan_txt, mrows)

    swapped = [dict(r) for r in mrows]
    swapped[0]["local_filename"], swapped[1]["local_filename"] = swapped[1]["local_filename"], swapped[0]["local_filename"]
    swapped[0]["sha256"], swapped[1]["sha256"] = swapped[1]["sha256"], swapped[0]["sha256"]
    swapped_rejected = False
    try:
        validate_manifest_against_plan(plan_txt, swapped)
    except SystemExit:
        swapped_rejected = True
    require(swapped_rejected, "pre-pass failed to reject swapped (local_filename, sha256)")

    bad_total = [dict(r) for r in mrows]
    bad_total[0]["day_wav_total"] = "119"
    total_rejected = False
    try:
        validate_manifest_against_plan(plan_txt, bad_total)
    except SystemExit:
        total_rejected = True
    require(total_rejected, "pre-pass failed to reject tampered day_wav_total")

    with tempfile.TemporaryDirectory() as td:
        hdr = bytearray()
        hdr += b"RIFF" + struct.pack("<I", 46_080_504) + b"WAVE"
        hdr += b"fmt " + struct.pack("<IHHIIHH", 16, 1, 1, FS, FS * 3, 3, 24)
        junk_len = 512 - len(hdr) - 8 - 8
        hdr += b"JUNK" + struct.pack("<I", junk_len) + (b"\x00" * junk_len)
        hdr += b"data" + struct.pack("<I", PCM_BYTES)
        require(len(hdr) == 512, f"synthetic header length {len(hdr)} != 512")
        hinfo = parse_wav_header(bytes(hdr), EXPECTED_FETCHED_BYTES, 90)
        require(hinfo["header_ok"] and hinfo["data_offset"] == 512, f"header parse failed: {hinfo}")

    # 2. Synthetic Case A: Clean sperm whale train (8 kHz, IPI 4.20 ms, physical 90 m echo at 105 ms)
    arr_sw = _make_synth_noise(101, std_fs=0.001)
    rng = random.Random(202)
    t = 5.001
    for _ in range(12):
        pk = int(round(t * FS))
        epk = pk + int(round(105.0 * 256))
        for offset_ms, amp in ((0.0, 0.12), (4.20, 0.07), (8.40, 0.03)):
            off = int(round(offset_ms * 256))
            _synth_add_pulse(arr_sw, pk + off, 8000.0, 0.12, amp)
            _synth_add_pulse(arr_sw, epk + off, 8000.0, 0.12, -0.35 * amp)
        t += 0.72 * (1.0 + rng.uniform(-0.08, 0.08))
    res_sw = analyze_pcm(arr_sw, 90, {"header_ok": True, "aux_chunks": "JUNK:460", "aux_text": "none"})
    require(res_sw["hw_ok"] and not res_sw["clock_tick_file"], "Case A hardware/clock failed")
    require(len(res_sw["sw_trains"]) == 1, f"expected 1 SW train, got {res_sw['sw_trains']}")
    tr = res_sw["sw_trains"][0]
    require(tr["ipi_confirmed"] and abs(tr["ipi_ms"] - 4.20) <= 0.05, f"IPI fail: {tr}")
    require(tr["echo_status"] == "ECHO_PHYSICAL_PASS" and abs(tr["echo_in_ms"] - 105.0) <= 1.0, f"Echo fail: {tr}")

    # 3. Synthetic Case B: Forbidden-zone echo violation at 90 m (165 ms > 130 ms)
    arr_viol = _make_synth_noise(102, std_fs=0.001)
    rng = random.Random(203)
    t = 5.0
    for _ in range(10):
        pk = int(round(t * FS))
        _synth_add_pulse(arr_viol, pk, 8000.0, 0.12, 0.12)
        _synth_add_pulse(arr_viol, pk + int(round(165.0 * 256)), 8000.0, 0.12, -0.04)
        t += 0.80 * (1.0 + rng.uniform(-0.08, 0.08))
    res_viol = analyze_pcm(arr_viol, 90, {"header_ok": True, "aux_chunks": "none", "aux_text": "none"})
    require(len(res_viol["sw_trains"]) == 1, f"Case B train count: {len(res_viol['sw_trains'])}")
    require(not res_viol["sw_trains"][0]["ipi_confirmed"], "single-pulse train falsely confirmed IPI")
    require(res_viol["sw_trains"][0]["echo_status"] == "ECHO_BOUND_VIOLATION", f"missed echo violation: {res_viol['sw_trains'][0]}")

    # 4. Synthetic Case C: HF odontocete click train (40 kHz broadband) must NOT register as SW
    arr_hf = _make_synth_noise(103, std_fs=0.001)
    rng = random.Random(204)
    t = 5.001
    for _ in range(12):
        pk = int(round(t * FS))
        _synth_add_pulse(arr_hf, pk, 40000.0, 0.03, 0.15)
        t += 0.55 * (1.0 + rng.uniform(-0.08, 0.08))
    res_hf = analyze_pcm(arr_hf, 90, {"header_ok": True, "aux_chunks": "none", "aux_text": "none"})
    require(
        res_hf["n_hf_clicks"] >= 8 and res_hf["n_sw_clicks"] == 0 and len(res_hf["sw_trains"]) == 0,
        f"HF separation failed: hf={res_hf['n_hf_clicks']} sw={res_hf['n_sw_clicks']}",
    )

    # 5. Synthetic Case D: Exact 1.000 s clock-locked electronic ticks must be rejected
    arr_clk = _make_synth_noise(104, std_fs=0.001)
    for k in range(5, 20):
        _synth_add_pulse(arr_clk, k * FS + 256, 8000.0, 0.10, 0.12)
    res_clk = analyze_pcm(arr_clk, 90, {"header_ok": True, "aux_chunks": "none", "aux_text": "none"})
    require(
        res_clk["clock_tick_file"] and len(res_clk["sw_trains"]) == 0 and res_clk["n_trains_clock_rej"] >= 1,
        f"clock tick screen failed: {res_clk['clock_tick_file']} rej={res_clk['n_trains_clock_rej']}",
    )

    print("SELF-TEST PASS: header/24-bit unpack, n=9 vs n=10 clock gate, SW IPI+echo pass, echo bound violation, HF separation, clock-tick rejection all verified.")


def main() -> int:
    ap = argparse.ArgumentParser(description="Blind 24-minute ESTOC Canary Islands acoustic intake audit.")
    ap.add_argument("--self-test", action="store_true", help="Run synthetic verification tests and exit.")
    ap.add_argument("--no-write", action="store_true", help="Do not write summary.txt; verify exact match with committed summary.txt.")
    ap.add_argument(
        "--data-dir",
        type=Path,
        default=None,
        help="Directory holding the 24 cached WAV slices (defaults to $WHALES_DATA_DIR or ~/whales2human-inputs/estoc-canary-intake).",
    )
    args = ap.parse_args()

    if args.self_test:
        run_self_test()
        return 0

    if not PLAN_PATH.is_file():
        raise SystemExit("Missing plan.md")
    actual_plan_sha = sha256_file(PLAN_PATH)
    if actual_plan_sha != PLAN_SHA256:
        raise SystemExit(f"plan.md SHA-256 mismatch: {actual_plan_sha} != {PLAN_SHA256}")
    plan_text = PLAN_PATH.read_text(encoding="utf-8")

    if not MANIFEST_PATH.is_file():
        raise SystemExit("Missing manifest.csv")
    with MANIFEST_PATH.open("r", encoding="utf-8", newline="") as f:
        manifest_rows = list(csv.DictReader(f))

    if args.data_dir is not None:
        data_dir = args.data_dir.expanduser().resolve()
    else:
        env_dir = os.environ.get("WHALES_DATA_DIR")
        data_dir = Path(env_dir).expanduser().resolve() if env_dir else (Path.home() / "whales2human-inputs" / "estoc-canary-intake")

    # Mandatory pre-pass: verify plan.md table alignment, uniqueness, byte sizes, and all 24 SHA-256 digests BEFORE parsing WAV #1
    verified_inputs = verify_all_inputs_prepass(plan_text, manifest_rows, data_dir)

    file_results: list[dict] = []
    for row, wav_path in verified_inputs:
        fsize = wav_path.stat().st_size
        raw = wav_path.read_bytes()
        depth_m = int(row["depth_m"])
        hinfo = parse_wav_header(raw[:1024], fsize, depth_m)
        pcm_slice = raw[hinfo["data_offset"] : hinfo["data_offset"] + PCM_BYTES] if hinfo["header_ok"] else raw[EXPECTED_DATA_OFFSET : EXPECTED_DATA_OFFSET + PCM_BYTES]
        arr = unpack_pcm24_to_i32_shifted(pcm_slice)
        del raw, pcm_slice

        res = analyze_pcm(arr, depth_m, hinfo)
        del arr
        res["sample_id"] = int(row["sample_id"])
        res["deployment"] = row["deployment"]
        res["depth_m"] = depth_m
        res["folder_date"] = row["folder_date"]
        res["utc_start"] = row["utc_start"]
        file_results.append(res)
        print(
            f"[{res['sample_id']:02d}/24] {res['folder_date']} ({depth_m}m) hw_ok={int(res['hw_ok'])} "
            f"rms={res['rms_dbfs']:.2f}dBFS sw={res['n_sw_clicks']} hf={res['n_hf_clicks']} "
            f"trains={len(res['sw_trains'])} tick={int(res['clock_tick_file'])}",
            flush=True,
        )

    vdict = compute_verdict(file_results)
    summary_text = render_summary(manifest_rows, file_results, vdict)

    if args.no_write:
        if not SUMMARY_PATH.is_file():
            raise SystemExit("Missing summary.txt for --no-write comparison")
        committed = SUMMARY_PATH.read_text(encoding="utf-8")
        if committed != summary_text:
            c_lines = committed.splitlines()
            s_lines = summary_text.splitlines()
            for idx, (a, b) in enumerate(zip(c_lines, s_lines), 1):
                if a != b:
                    raise SystemExit(f"--no-write diff at line {idx}:\n  committed: {a}\n  computed:  {b}")
            raise SystemExit(f"--no-write line count diff: {len(c_lines)} vs {len(s_lines)}")
        print(f"NO-WRITE CHECK PASS: exact byte-for-byte match with summary.txt ({len(summary_text.splitlines())} lines), verdict={vdict['verdict']}")
        return 0

    SUMMARY_PATH.write_text(summary_text, encoding="utf-8")
    print(f"WROTE summary.txt ({len(summary_text.splitlines())} lines), verdict={vdict['verdict']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
