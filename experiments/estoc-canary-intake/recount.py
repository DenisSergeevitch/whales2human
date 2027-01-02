"""Completely independent streaming verification and recount for the ESTOC 24-minute intake pilot.

Zero imports from analyze.py. Independently:
  - verifies frozen plan.md SHA-256 and all 24 WAV SHA-256 checksums + byte sizes,
  - parses RIFF/WAV headers via sequential byte reads (int.from_bytes, no struct),
  - streams 24-bit PCM in 1-second chunks for hardware, Welch PSD, and 2-ms scans,
  - re-seeks raw WAV bytes on disk and decodes 24-bit signed ints directly via int.from_bytes
    for every peak classification window, IPI autocorrelation, and surface-echo stack,
  - uses a Decimation-In-Frequency (DIF) radix-2 FFT (independent of DIT),
  - verifies 100% of every line in summary.txt with 0 skipped lines and 0 discrepancies.

Supports:
  --self-test           Run independent synthetic verification suite (no external audio required).
  --data-dir PATH       Override external WAV cache directory (default: $WHALES_DATA_DIR or ~/whales2human-inputs/estoc-canary-intake).
"""
from __future__ import annotations

import argparse
import array
import ast
import csv
import hashlib
import io
import math
import os
import random
import re
import sys
import tempfile
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
PLAN_FILE = BASE_DIR / "plan.md"
MANIFEST_FILE = BASE_DIR / "manifest.csv"
SUMMARY_FILE = BASE_DIR / "summary.txt"

EXPECTED_PLAN_DIGEST = "7f2fce068e340ff8bd06db55c7c884c225b240a2c51a16def6c827cb6afe6278"

RATE = 256000
TOTAL_SAMPLES = 15_360_000
PCM_LEN = 46_080_000
SLICE_LEN = 46_080_512
HEADER_LEN = 512
DENOM_24 = 8_388_608.0
DENOM_I32 = 2_147_483_648.0
FLOOR_EPS = 1e-30
FLOAT_TOL = 1e-5
INT_TOKEN_RE = re.compile(r"^[+-]?\d+$")


def _dot_fallback(u, v) -> float:
    return math.fsum(a * b for a, b in zip(u, v, strict=True))


DOT = getattr(math, "sumprod", _dot_fallback)


def must(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def linear_quantile(seq: list[float], q: float) -> float:
    ordered = sorted(seq)
    k = len(ordered)
    if k == 0:
        raise ValueError("empty sequence")
    idx_f = q * (k - 1)
    i0 = int(math.floor(idx_f))
    i1 = int(math.ceil(idx_f))
    frac = idx_f - i0
    return ordered[i0] * (1.0 - frac) + ordered[i1] * frac


def med(seq: list[float]) -> float:
    return linear_quantile(seq, 0.5)


def iqr(seq: list[float]) -> float:
    ordered = sorted(seq)
    k = len(ordered)
    def at(q: float) -> float:
        p = q * (k - 1)
        lo = int(math.floor(p))
        hi = int(math.ceil(p))
        return ordered[lo] + (p - lo) * (ordered[hi] - ordered[lo])
    return at(0.75) - at(0.25)


def sd_sample(seq: list[float]) -> float:
    k = len(seq)
    if k < 2:
        return 0.0
    m = sum(seq) / k
    return math.sqrt(max(sum((v - m) ** 2 for v in seq) / (k - 1), 0.0))


def mad_scaled(seq: list[float]) -> float:
    m = med(seq)
    return 1.4826 * med([abs(v - m) for v in seq])


def dif_fft(vec: list[complex], inverse: bool = False) -> list[complex]:
    """Independent Decimation-In-Frequency (Gentleman-Sande) radix-2 FFT."""
    n = len(vec)
    a = list(vec)
    sign = 1.0 if inverse else -1.0
    step = n
    while step >= 2:
        half = step >> 1
        theta = sign * 2.0 * math.pi / step
        w_step = complex(math.cos(theta), math.sin(theta))
        for start in range(0, n, step):
            w = 1.0 + 0.0j
            for k in range(half):
                u = a[start + k]
                v = a[start + k + half]
                a[start + k] = u + v
                a[start + k + half] = (u - v) * w
                w *= w_step
        step = half

    # Bit-reversal permutation at the end (DIF order)
    j = 0
    for i in range(1, n):
        bit = n >> 1
        while j & bit:
            j ^= bit
            bit >>= 1
        j ^= bit
        if i < j:
            a[i], a[j] = a[j], a[i]

    if inverse:
        scale = 1.0 / n
        return [z * scale for z in a]
    return a


def taper_2_16k(freq: float) -> float:
    if freq <= 1500.0 or freq >= 18000.0:
        return 0.0
    if freq >= 2000.0 and freq <= 16000.0:
        return 1.0
    if freq < 2000.0:
        return 0.5 - 0.5 * math.cos(math.pi * (freq - 1500.0) / 500.0)
    return 0.5 + 0.5 * math.cos(math.pi * (freq - 16000.0) / 2000.0)


def analytic_envelope_2_16k(samples_f: list[float]) -> list[float]:
    n = len(samples_f)
    mean_v = math.fsum(samples_f) / n
    spec = dif_fft([complex(v - mean_v, 0.0) for v in samples_f], inverse=False)
    df = RATE / n
    half = n // 2
    out_spec = [0.0j] * n
    for m in range(1, half):
        w = taper_2_16k(m * df)
        if w != 0.0:
            out_spec[m] = spec[m] * (2.0 * w)
    analytic = dif_fft(out_spec, inverse=True)
    return [abs(z) for z in analytic]


def real_bp_2_16k(samples_f: list[float]) -> list[float]:
    n = len(samples_f)
    mean_v = math.fsum(samples_f) / n
    spec = dif_fft([complex(v - mean_v, 0.0) for v in samples_f], inverse=False)
    df = RATE / n
    half = n // 2
    out_spec = [0.0j] * n
    for m in range(1, half):
        w = taper_2_16k(m * df)
        if w != 0.0:
            out_spec[m] = spec[m] * w
            out_spec[n - m] = spec[n - m] * w
    time_sig = dif_fft(out_spec, inverse=True)
    return [z.real for z in time_sig]


def periodic_hann(length: int) -> tuple[float, ...]:
    return tuple(0.5 - 0.5 * math.cos(2.0 * math.pi * i / length) for i in range(length))


W4096 = periodic_hann(4096)
W1024 = periodic_hann(1024)
W512 = periodic_hann(512)
NORM_4096 = math.fsum(w * w for w in W4096)
NORM_1024 = math.fsum(w * w for w in W1024)
NORM_512 = math.fsum(w * w for w in W512)


def _probe_pairs(bin_ids: tuple[int, ...]) -> list[tuple[tuple[float, ...], tuple[float, ...]]]:
    pairs = []
    for k in bin_ids:
        ang_step = 2.0 * math.pi * k / 512.0
        cos_v = tuple(W512[n] * math.cos(ang_step * n) / DENOM_I32 for n in range(512))
        sin_v = tuple(W512[n] * math.sin(ang_step * n) / DENOM_I32 for n in range(512))
        pairs.append((cos_v, sin_v))
    return pairs


PROBES_SW = _probe_pairs((6, 12, 18, 24, 30))
PROBES_HF = _probe_pairs((50, 80, 110, 140))


def digest_sha256(path: Path) -> str:
    with path.open("rb") as fh:
        return hashlib.file_digest(fh, "sha256").hexdigest()


def inspect_riff_header(stream: io.BufferedIOBase, total_bytes: int, depth_m: int) -> dict:
    stream.seek(0)
    top = stream.read(12)
    if len(top) < 12:
        return {"header_ok": False, "data_offset": -1, "aux_chunks": "none", "aux_text": "none"}
    riff_ok = top[0:4] == b"RIFF" and top[8:12] == b"WAVE"
    fmt_ok = False
    data_offset = -1
    header_data_bytes = -1
    aux_chunks: list[str] = []
    aux_texts: list[str] = []

    while stream.tell() + 8 <= min(total_bytes, 4096):
        hdr = stream.read(8)
        if len(hdr) < 8:
            break
        cid = hdr[0:4].decode("latin1")
        csize = int.from_bytes(hdr[4:8], "little")
        here = stream.tell()
        if cid == "fmt ":
            payload = stream.read(csize)
            if len(payload) >= 16:
                af = int.from_bytes(payload[0:2], "little")
                ch = int.from_bytes(payload[2:4], "little")
                sr = int.from_bytes(payload[4:8], "little")
                br = int.from_bytes(payload[8:12], "little")
                ba = int.from_bytes(payload[12:14], "little")
                bps = int.from_bytes(payload[14:16], "little")
                fmt_ok = (af == 1 and ch == 1 and sr == RATE and br == RATE * 3 and ba == 3 and bps == 24)
            if csize & 1:
                stream.read(1)
        elif cid == "data":
            data_offset = here
            header_data_bytes = csize
            break
        else:
            tag = cid.strip() or cid
            aux_chunks.append(f"{tag}:{csize}")
            payload = stream.read(csize)
            if csize & 1:
                stream.read(1)
            txt = " ".join("".join(chr(b) if 32 <= b < 127 else " " for b in payload).split())
            if txt:
                aux_texts.append(f"{tag}={txt[:160]}")

    exp_data = 46_080_000 if depth_m == 90 else 230_400_000
    avail = total_bytes - data_offset if data_offset >= 0 else -1
    ok = riff_ok and fmt_ok and data_offset == HEADER_LEN and avail == PCM_LEN and header_data_bytes == exp_data
    return {
        "header_ok": ok,
        "data_offset": data_offset,
        "header_data_bytes": header_data_bytes,
        "available_pcm_bytes": avail,
        "aux_chunks": ",".join(aux_chunks) if aux_chunks else "none",
        "aux_text": " ; ".join(aux_texts) if aux_texts else "none",
    }


def decode_chunk_i32_shifted(raw: bytes) -> array.array:
    n = len(raw) // 3
    out = bytearray(4 * n)
    out[1::4] = raw[0::3]
    out[2::4] = raw[1::3]
    out[3::4] = raw[2::3]
    a = array.array("i")
    a.frombytes(out)
    if sys.byteorder != "little":
        a.byteswap()
    return a


def read_window_direct_float(stream: io.BufferedIOBase, data_offset: int, start_sample: int, count: int) -> list[float]:
    """Direct int.from_bytes 24-bit signed PCM read on disk (independent of array shift)."""
    stream.seek(data_offset + 3 * start_sample)
    raw = stream.read(3 * count)
    must(len(raw) == 3 * count, f"short read at sample {start_sample}: {len(raw)} != {3 * count}")
    inv = 1.0 / DENOM_24
    fb = int.from_bytes
    return [fb(raw[i : i + 3], "little", signed=True) * inv for i in range(0, len(raw), 3)]


def check_ticks(ts: list[float]) -> tuple[bool, float, float]:
    n = len(ts)
    if n < 10:
        return False, 0.0, 1.0
    cx = math.fsum(math.cos(2.0 * math.pi * t) for t in ts) / n
    sy = math.fsum(math.sin(2.0 * math.pi * t) for t in ts) / n
    r_val = math.sqrt(cx * cx + sy * sy)
    p_val = math.exp(-n * r_val * r_val)
    gaps = [ts[i + 1] - ts[i] for i in range(n - 1) if 0.05 <= (ts[i + 1] - ts[i]) <= 10.5]
    flag_ray = (r_val >= 0.80) and (p_val < 1e-4)
    flag_cv = False
    flag_per = False
    if len(gaps) >= 8:
        mean_g = math.fsum(gaps) / len(gaps)
        flag_cv = (sd_sample(gaps) / max(mean_g, FLOOR_EPS)) < 0.015
        mg = med(gaps)
        ig = iqr(gaps)
        flag_per = any(abs(mg - per) <= 0.005 for per in (0.5, 1.0, 2.0, 5.0, 10.0)) and (ig <= 0.005)
    return (flag_ray or flag_cv or flag_per), r_val, p_val


def recount_stream(stream: io.BufferedIOBase, total_bytes: int, depth_m: int) -> dict:
    hinfo = inspect_riff_header(stream, total_bytes, depth_m)
    data_offset = hinfo["data_offset"] if hinfo["header_ok"] else HEADER_LEN

    # Streaming 1-second pass (60 seconds x 256,000 samples = 15,360,000 samples)
    total_sum = 0
    total_sq = 0.0
    g_min = 2_147_483_647
    g_max = -2_147_483_648
    clip_exact_thr = 8_388_607 << 8
    clip_99_thr = 8_304_721 << 8
    clip_exact_n = 0
    clip_99_n = 0
    flat_n = 0
    flat_max_run = 0
    flat_cur = 0

    psd_bins: list[list[float]] = [[] for _ in range(2049)]
    psd_scale_4096 = 1.0 / (RATE * NORM_4096)

    e_sw: list[float] = []
    e_hf: list[float] = []
    sp = DOT
    scale_sw = (2.0 / (RATE * NORM_512)) / 5.0
    scale_hf = (2.0 / (RATE * NORM_512)) / 4.0

    stream.seek(data_offset)
    for sec in range(60):
        raw_sec = stream.read(RATE * 3)
        must(len(raw_sec) == RATE * 3, f"short second {sec}")
        chunk = decode_chunk_i32_shifted(raw_sec)
        mv = memoryview(chunk)

        cmin = min(chunk)
        cmax = max(chunk)
        if cmin < g_min:
            g_min = cmin
        if cmax > g_max:
            g_max = cmax
        total_sum += sum(chunk)
        total_sq += DOT(chunk, chunk)

        # 1-ms flatline & clipping across 1,000 blocks in this second
        has_hi = (cmax >= clip_99_thr) or (cmin <= -clip_99_thr)
        for b in range(0, RATE, 256):
            blk = mv[b : b + 256]
            bmn = min(blk)
            bmx = max(blk)
            if bmn == bmx:
                flat_n += 1
                flat_cur += 1
                if flat_cur > flat_max_run:
                    flat_max_run = flat_cur
            else:
                flat_cur = 0
            if has_hi and (bmx >= clip_99_thr or bmn <= -clip_99_thr):
                for v in blk:
                    av = abs(v)
                    if av >= clip_99_thr:
                        clip_99_n += 1
                        if av >= clip_exact_thr:
                            clip_exact_n += 1

        # First 4,096 samples of this second for Welch PSD (DIF FFT)
        wseg = [chunk[i] / DENOM_I32 for i in range(4096)]
        wmu = math.fsum(wseg) / 4096.0
        spec = dif_fft([complex((wseg[i] - wmu) * W4096[i], 0.0) for i in range(4096)], inverse=False)
        for m in range(1, 2048):
            z = spec[m]
            psd_bins[m].append(2.0 * (z.real * z.real + z.imag * z.imag) * psd_scale_4096)

        # 500 x 2-ms frames in this second
        for f_idx in range(500):
            fseg = mv[f_idx * 512 : (f_idx + 1) * 512]
            s_acc = 0.0
            for cvec, svec in PROBES_SW:
                rv = sp(fseg, cvec)
                iv = sp(fseg, svec)
                s_acc += rv * rv + iv * iv
            e_sw.append(s_acc * scale_sw)

            h_acc = 0.0
            for cvec, svec in PROBES_HF:
                rv = sp(fseg, cvec)
                iv = sp(fseg, svec)
                h_acc += rv * rv + iv * iv
            e_hf.append(h_acc * scale_hf)

    # Hardware summary
    dc_fs = total_sum / (TOTAL_SAMPLES * DENOM_I32)
    dc_ppm = dc_fs * 1e6
    mean_sq = total_sq / (TOTAL_SAMPLES * DENOM_I32 * DENOM_I32)
    ac_var = max(mean_sq - dc_fs * dc_fs, FLOOR_EPS)
    rms_dbfs = 10.0 * math.log10(ac_var)
    peak_i24 = max(abs(g_min), abs(g_max)) >> 8
    peak_dbfs = 20.0 * math.log10(max(peak_i24 / DENOM_24, FLOOR_EPS))

    hw_ok = (
        hinfo["header_ok"]
        and abs(dc_fs) <= 0.01
        and clip_exact_n <= 1536
        and flat_max_run < 10
        and flat_n < 100
    )

    # Welch PSD bands & tonal lines
    p_med = [0.0] * 2049
    l_med = [0.0] * 2049
    for m in range(1, 2048):
        pm = med(psd_bins[m])
        p_med[m] = pm
        l_med[m] = 10.0 * math.log10(max(pm, FLOOR_EPS))

    lf_psd = med(l_med[1:9])
    mid_psd = med(l_med[9:33])
    sw_psd = med(l_med[33:257])
    hf_psd = med(l_med[320:1281])
    vhf_psd = med(l_med[1281:1921])

    n_tonal = 0
    best_prom = -999.0
    best_khz = 0.0
    for m in range(16, 1921):
        if l_med[m] >= l_med[m - 1] and l_med[m] > l_med[m + 1]:
            flank = [l_med[m + d] for d in (-8, -7, -6, -5, -4, -3, -2, 2, 3, 4, 5, 6, 7, 8)]
            pr = l_med[m] - med(flank)
            if pr > best_prom:
                best_prom = pr
                best_khz = m * 0.0625
            if pr >= 15.0:
                n_tonal += 1
    if best_prom < -900.0:
        best_prom = 0.0

    # Peak picking on 30,000 frames
    bg_sw = max(med(e_sw), FLOOR_EPS)
    bg_hf = max(med(e_hf), FLOOR_EPS)
    cands: list[tuple[float, int]] = []
    for j in range(150, 29850):
        sn_sw = 10.0 * math.log10(max(e_sw[j], FLOOR_EPS) / bg_sw)
        sn_hf = 10.0 * math.log10(max(e_hf[j], FLOOR_EPS) / bg_hf)
        sc = max(sn_sw, sn_hf)
        if sc >= 12.0:
            cands.append((-sc, j))
    cands.sort()

    picked: list[int] = []
    suppressed = set()
    for _, j in cands:
        if j not in suppressed:
            picked.append(j)
            for u in range(j - 10, j + 11):
                suppressed.add(u)
    picked.sort()

    # Classify each accepted peak by re-seeking directly into raw 24-bit WAV bytes
    w_sw_bg = max(math.fsum(p_med[33:257]) / 224.0, FLOOR_EPS)
    w_hf_bg = max(math.fsum(p_med[320:1281]) / 961.0, FLOOR_EPS)
    scale_1024 = 1.0 / (RATE * NORM_1024)

    all_t: list[float] = []
    sw_events: list[dict] = []
    hf_count = 0
    other_count = 0

    for j in picked:
        wstart = 512 * j - 256
        seg = read_window_direct_float(stream, data_offset, wstart, 1024)
        mu = math.fsum(seg) / 1024.0
        sp1024 = dif_fft([complex((seg[i] - mu) * W1024[i], 0.0) for i in range(1024)], inverse=False)
        s_vec = [0.0] * 513
        for m in range(1, 512):
            z = sp1024[m]
            s_vec[m] = 2.0 * (z.real * z.real + z.imag * z.imag) * scale_1024
        s_vec[512] = (sp1024[512].real ** 2 + sp1024[512].imag ** 2) * scale_1024

        p_lf = math.fsum(s_vec[2:7]) / 5.0
        p_sw = math.fsum(s_vec[8:65]) / 57.0
        p_hf = math.fsum(s_vec[80:321]) / 241.0

        sw_hf = 10.0 * math.log10(max(p_sw, FLOOR_EPS) / max(p_hf, FLOOR_EPS))
        sw_lf = 10.0 * math.log10(max(p_sw, FLOOR_EPS) / max(p_lf, FLOOR_EPS))
        pk_bin = max(range(4, 481), key=lambda m: (s_vec[m], -m))
        pk_khz = 0.25 * pk_bin

        snr_sw_b = 10.0 * math.log10(max(p_sw, FLOOR_EPS) / w_sw_bg)
        snr_hf_b = 10.0 * math.log10(max(p_hf, FLOOR_EPS) / w_hf_bg)
        imp_sw = 10.0 * math.log10(max(e_sw[j], FLOOR_EPS) / max(med(e_sw[j - 60 : j - 10]), FLOOR_EPS))
        imp_hf = 10.0 * math.log10(max(e_hf[j], FLOOR_EPS) / max(med(e_hf[j - 60 : j - 10]), FLOOR_EPS))

        is_sw = snr_sw_b >= 12.0 and sw_hf >= 6.0 and sw_lf >= 3.0 and (2.0 <= pk_khz <= 18.0) and imp_sw >= 8.0
        is_hf = (not is_sw) and snr_hf_b >= 12.0 and sw_hf < 0.0 and pk_khz >= 20.0 and imp_hf >= 8.0

        if is_sw:
            y = real_bp_2_16k(seg)
            rel_idx = max(range(256, 768), key=lambda idx: (abs(y[idx]), -idx))
            pk_sample = wstart + rel_idx
            tk = pk_sample / RATE
            sw_events.append({"p_k": pk_sample, "t_k": tk, "snr": snr_sw_b, "sw_hf": sw_hf})
            all_t.append(tk)
        else:
            rel_idx = max(range(256, 768), key=lambda idx: (abs(seg[idx] - mu), -idx))
            pk_sample = wstart + rel_idx
            all_t.append(pk_sample / RATE)
            if is_hf:
                hf_count += 1
            else:
                other_count += 1

    all_t.sort()
    sw_events.sort(key=lambda e: e["p_k"])

    tick_all, r_1hz, p_ray = check_ticks(all_t)
    tick_sw, _, _ = check_ticks([e["t_k"] for e in sw_events])
    tick_file = tick_all or tick_sw

    # Collapse 250-ms echo shadows & form maximal consecutive [0.35, 2.00] s runs
    kept: list[dict] = []
    for ev in sw_events:
        if not kept or (ev["t_k"] - kept[-1]["t_k"]) >= 0.250:
            kept.append(ev)

    runs: list[list[dict]] = []
    if kept:
        buf = [kept[0]]
        for ev in kept[1:]:
            if 0.35 <= (ev["t_k"] - buf[-1]["t_k"]) <= 2.00:
                buf.append(ev)
            else:
                if len(buf) >= 6:
                    runs.append(buf)
                buf = [ev]
        if len(buf) >= 6:
            runs.append(buf)

    rej_clock = 0
    rej_irreg = 0
    trains: list[dict] = []
    bound_ms = 130.0 if depth_m == 90 else 210.0

    for run in runs:
        icis = [run[i + 1]["t_k"] - run[i]["t_k"] for i in range(len(run) - 1)]
        m_ici = med(icis)
        cv = sd_sample(icis) / max(math.fsum(icis) / len(icis), FLOOR_EPS)
        q_ici = iqr(icis)

        if cv < 0.015 or (min(abs(m_ici - p) for p in (0.5, 1.0, 1.5, 2.0)) <= 0.005 and q_ici <= 0.005):
            rej_clock += 1
            continue
        if cv > 0.35:
            rej_irreg += 1
            continue

        chosen = list(run) if len(run) <= 30 else sorted(
            sorted(run, key=lambda e: (-e["snr"], e["p_k"]))[:30],
            key=lambda e: e["p_k"],
        )

        # IPI via direct disk seek + DIF-FFT
        r_rows: list[list[float]] = []
        for ev in chosen:
            seg = read_window_direct_float(stream, data_offset, ev["p_k"] - 1024, 8192)
            env = analytic_envelope_2_16k(seg)
            spec_ac = dif_fft([complex(v, 0.0) for v in env] + [0.0j] * 8192, inverse=False)
            pwr = [complex(z.real * z.real + z.imag * z.imag, 0.0) for z in spec_ac]
            ac = dif_fft(pwr, inverse=True)
            r0 = max(ac[0].real, FLOOR_EPS)
            r_rows.append([ac[tau].real / r0 for tau in range(256, 2433)])

        n_l = len(r_rows[0])
        r_all_m = [math.fsum(row[i] for row in r_rows) / len(r_rows) for i in range(n_l)]
        ev_r = r_rows[0::2]
        od_r = r_rows[1::2]
        r_ev_m = [math.fsum(row[i] for row in ev_r) / len(ev_r) for i in range(n_l)]
        r_od_m = [math.fsum(row[i] for row in od_r) / len(od_r) for i in range(n_l)]

        def flank_detrend(curve: list[float]) -> list[float]:
            out = []
            for tau in range(384, 2305):
                idx = tau - 256
                bg = (math.fsum(curve[idx - 128 : idx - 32]) + math.fsum(curve[idx + 33 : idx + 129])) / 192.0
                out.append(curve[idx] - bg)
            return out

        dm = flank_detrend(r_all_m)
        de = flank_detrend(r_ev_m)
        do = flank_detrend(r_od_m)

        dm_med = med(dm)
        dm_mad = max(mad_scaled(dm), FLOOR_EPS)
        z_vec = [(v - dm_med) / dm_mad for v in dm]

        bi = max(range(len(z_vec)), key=lambda idx: (z_vec[idx], -idx))
        be = max(range(len(de)), key=lambda idx: (de[idx], -idx))
        bo = max(range(len(do)), key=lambda idx: (do[idx], -idx))
        ipi_ms = (384 + bi) / 256.0
        ipi_e = (384 + be) / 256.0
        ipi_o = (384 + bo) / 256.0
        ipi_diff = abs(ipi_o - ipi_e)
        ipi_ok = (z_vec[bi] >= 5.0) and (ipi_diff <= 0.15)

        # Surface-echo via direct disk seek + DIF-FFT
        e_rows: list[list[float]] = []
        for ev in chosen:
            seg = read_window_direct_float(stream, data_offset, ev["p_k"] - 1024, 65536)
            env = analytic_envelope_2_16k(seg)
            bvals = [math.sqrt(math.fsum(v * v for v in env[b * 64 : (b + 1) * 64]) / 64.0) for b in range(1024)]
            norm_pk = max(max(bvals[12:33]), FLOOR_EPS)
            e_rows.append([v / norm_pk for v in bvals])

        e_stack = [med([row[b] for row in e_rows]) for b in range(1024)]
        e_det = []
        lags = []
        for b in range(56, 997):
            bg = (math.fsum(e_stack[b - 20 : b - 4]) + math.fsum(e_stack[b + 5 : b + 21])) / 32.0
            e_det.append(e_stack[b] - bg)
            lags.append((b - 16) * 0.25 + 0.125)
        e_m = med(e_det)
        e_s = max(mad_scaled(e_det), FLOOR_EPS)
        z_e = [(v - e_m) / e_s for v in e_det]

        in_pairs = [(z, lg) for z, lg in zip(z_e, lags) if lg <= bound_ms]
        out_pairs = [(z, lg) for z, lg in zip(z_e, lags) if lg > bound_ms]
        z_in, lag_in = max(in_pairs, key=lambda p: (p[0], -p[1]))
        z_out, lag_out = max(out_pairs, key=lambda p: (p[0], -p[1]))

        if z_out >= 6.0 and z_out > z_in:
            e_status = "ECHO_BOUND_VIOLATION"
        elif z_in >= 6.0:
            e_status = "ECHO_PHYSICAL_PASS"
        else:
            e_status = "ECHO_ABSENT"

        trains.append(
            {
                "n_clicks": len(run),
                "start_s": run[0]["t_k"],
                "end_s": run[-1]["t_k"],
                "median_ici_s": m_ici,
                "cv_ici": cv,
                "iqr_ici_s": q_ici,
                "med_sw_snr_db": med([e["snr"] for e in run]),
                "med_sw_hf_db": med([e["sw_hf"] for e in run]),
                "n_stack": len(chosen),
                "ipi_ms": ipi_ms,
                "z_ipi": z_vec[bi],
                "ipi_even_ms": ipi_e,
                "ipi_odd_ms": ipi_o,
                "ipi_diff_ms": ipi_diff,
                "ipi_confirmed": ipi_ok,
                "echo_bound_ms": bound_ms,
                "echo_in_ms": lag_in,
                "z_echo_in": z_in,
                "echo_out_ms": lag_out,
                "z_echo_out": z_out,
                "echo_status": e_status,
            }
        )

    return {
        "header_ok": hinfo["header_ok"],
        "hw_ok": hw_ok,
        "aux_chunks": hinfo["aux_chunks"],
        "aux_text": hinfo["aux_text"],
        "dc_ppm": dc_ppm,
        "rms_dbfs": rms_dbfs,
        "peak_dbfs": peak_dbfs,
        "clip_exact_n": clip_exact_n,
        "clip_99_n": clip_99_n,
        "flatline_1ms_n": flat_n,
        "max_flatline_run_ms": flat_max_run,
        "clock_tick_file": tick_file,
        "r_1hz": r_1hz,
        "p_rayleigh": p_ray,
        "n_tonal_lines": n_tonal,
        "max_tonal_prom_db": best_prom,
        "max_tonal_khz": best_khz,
        "lf_psd": lf_psd,
        "mid_psd": mid_psd,
        "sw_psd": sw_psd,
        "hf_psd": hf_psd,
        "vhf_psd": vhf_psd,
        "n_peaks_all": len(all_t),
        "n_sw_clicks": len(sw_events),
        "n_hf_clicks": hf_count,
        "n_other": other_count,
        "n_sw_kept_250ms": len(kept),
        "n_trains_clock_rej": rej_clock,
        "n_trains_irreg_rej": rej_irreg,
        "sw_trains": trains,
    }


def build_expected_lines(manifest_rows: list[dict], results: list[dict]) -> list[str]:
    hw_fail = sum(not r["hw_ok"] for r in results)
    tick_files = sum(r["clock_tick_file"] for r in results)
    sw_dates = len({r["folder_date"] for r in results if r["sw_trains"]})
    sw_total = sum(len(r["sw_trains"]) for r in results)
    ipi_dates = len({r["folder_date"] for r in results if any(t["ipi_confirmed"] for t in r["sw_trains"])})
    ep_dates = len({r["folder_date"] for r in results if any(t["echo_status"] == "ECHO_PHYSICAL_PASS" for t in r["sw_trains"])})
    conf_dates = len({r["folder_date"] for r in results if any(t["ipi_confirmed"] or t["echo_status"] == "ECHO_PHYSICAL_PASS" for t in r["sw_trains"])})
    ev_trains = sum(1 for r in results for t in r["sw_trains"] if t["echo_status"] == "ECHO_BOUND_VIOLATION")
    hf_dates = len({r["folder_date"] for r in results if r["n_hf_clicks"] > 0})
    hf_total = sum(r["n_hf_clicks"] for r in results)

    if hw_fail >= 3 or tick_files >= 6 or ev_trains >= 2:
        verdict = "HARDWARE_OR_UNSUITABLE"
    elif sw_dates >= 3 and conf_dates >= 2:
        verdict = "USABLE_ARCHIVE"
    else:
        verdict = "LOW_YIELD_ARCHIVE"

    out = [
        "# ESTOC Canary Islands 24-minute blind intake pilot summary",
        f"plan_sha256={EXPECTED_PLAN_DIGEST}",
        f"manifest_rows={len(manifest_rows)}",
        f"unique_dates={len({r['folder_date'] for r in manifest_rows})}",
        f"total_fetched_bytes={sum(int(r['fetched_bytes']) for r in manifest_rows)}",
        f"total_duration_s={len(manifest_rows) * 60.0:.6f}",
        "[FILE_INTEGRITY]",
        "sample_id|deployment|depth_m|folder_date|utc_start|header_ok|hw_ok|aux_chunks|"
        "dc_ppm|rms_dbfs|peak_dbfs|clip_exact_n|clip_99_n|flatline_1ms_n|max_flatline_run_ms|"
        "clock_tick_file|r_1hz|p_rayleigh|n_tonal_lines|max_tonal_prom_db|max_tonal_khz",
    ]
    for r in results:
        out.append(
            f"{r['sample_id']}|{r['deployment']}|{r['depth_m']}|{r['folder_date']}|{r['utc_start']}|"
            f"{int(r['header_ok'])}|{int(r['hw_ok'])}|{r['aux_chunks']}|"
            f"{r['dc_ppm']:.3f}|{r['rms_dbfs']:.3f}|{r['peak_dbfs']:.3f}|"
            f"{r['clip_exact_n']}|{r['clip_99_n']}|{r['flatline_1ms_n']}|{r['max_flatline_run_ms']}|"
            f"{int(r['clock_tick_file'])}|{r['r_1hz']:.4f}|{max(r['p_rayleigh'], 1e-30):.4e}|"
            f"{r['n_tonal_lines']}|{r['max_tonal_prom_db']:.3f}|{r['max_tonal_khz']:.4f}"
        )

    out.extend(["[HEADER_AUX_TEXT]", "sample_id|deployment|folder_date|aux_text"])
    for r in results:
        out.append(f"{r['sample_id']}|{r['deployment']}|{r['folder_date']}|{r['aux_text']}")

    out.extend([
        "[NOISE_FLOOR_PSD_DBFS_PER_HZ]",
        "sample_id|deployment|depth_m|folder_date|lf_62_500hz|mid_500_2khz|sw_2_16khz|hf_20_80khz|vhf_80_120khz",
    ])
    for r in results:
        out.append(
            f"{r['sample_id']}|{r['deployment']}|{r['depth_m']}|{r['folder_date']}|"
            f"{r['lf_psd']:.3f}|{r['mid_psd']:.3f}|{r['sw_psd']:.3f}|{r['hf_psd']:.3f}|{r['vhf_psd']:.3f}"
        )

    out.extend([
        "[TRANSIENTS_AND_TRAINS]",
        "sample_id|deployment|depth_m|folder_date|n_peaks_all|n_sw_clicks|n_hf_clicks|n_other|"
        "n_sw_kept_250ms|n_trains_clock_rej|n_trains_irreg_rej|n_sw_trains|"
        "n_ipi_confirmed|n_echo_pass|n_echo_violation|n_echo_absent",
    ])
    for r in results:
        tr = r["sw_trains"]
        out.append(
            f"{r['sample_id']}|{r['deployment']}|{r['depth_m']}|{r['folder_date']}|"
            f"{r['n_peaks_all']}|{r['n_sw_clicks']}|{r['n_hf_clicks']}|{r['n_other']}|"
            f"{r['n_sw_kept_250ms']}|{r['n_trains_clock_rej']}|{r['n_trains_irreg_rej']}|{len(tr)}|"
            f"{sum(t['ipi_confirmed'] for t in tr)}|"
            f"{sum(t['echo_status'] == 'ECHO_PHYSICAL_PASS' for t in tr)}|"
            f"{sum(t['echo_status'] == 'ECHO_BOUND_VIOLATION' for t in tr)}|"
            f"{sum(t['echo_status'] == 'ECHO_ABSENT' for t in tr)}"
        )

    out.extend([
        "[SW_TRAIN_DETAILS]",
        "sample_id|train_idx|deployment|depth_m|folder_date|n_clicks|start_s|end_s|median_ici_s|"
        "cv_ici|iqr_ici_s|med_sw_snr_db|med_sw_hf_db|n_stack|ipi_ms|z_ipi|ipi_even_ms|ipi_odd_ms|"
        "ipi_diff_ms|ipi_confirmed|echo_bound_ms|echo_in_ms|z_echo_in|echo_out_ms|z_echo_out|echo_status",
    ])
    tr_n = 0
    for r in results:
        for tidx, t in enumerate(r["sw_trains"], 1):
            tr_n += 1
            out.append(
                f"{r['sample_id']}|{tidx}|{r['deployment']}|{r['depth_m']}|{r['folder_date']}|"
                f"{t['n_clicks']}|{t['start_s']:.4f}|{t['end_s']:.4f}|{t['median_ici_s']:.4f}|"
                f"{t['cv_ici']:.4f}|{t['iqr_ici_s']:.4f}|{t['med_sw_snr_db']:.3f}|{t['med_sw_hf_db']:.3f}|"
                f"{t['n_stack']}|{t['ipi_ms']:.4f}|{t['z_ipi']:.3f}|{t['ipi_even_ms']:.4f}|{t['ipi_odd_ms']:.4f}|"
                f"{t['ipi_diff_ms']:.4f}|{int(t['ipi_confirmed'])}|{t['echo_bound_ms']:.1f}|"
                f"{t['echo_in_ms']:.3f}|{t['z_echo_in']:.3f}|{t['echo_out_ms']:.3f}|{t['z_echo_out']:.3f}|"
                f"{t['echo_status']}"
            )
    if tr_n == 0:
        out.append("NONE")

    out.extend([
        "[DEPLOYMENT_SUMMARY]",
        "deployment|depth_m|n_files|hw_ok_n|clock_tick_files_n|med_rms_dbfs|med_sw_psd_dbfs_hz|"
        "med_hf_psd_dbfs_hz|total_sw_clicks|total_hf_clicks|dates_with_sw_train|total_sw_trains|"
        "dates_ipi_confirmed|dates_echo_pass|dates_echo_violation",
    ])
    for dep, depth in (("ESTOC_Feb2024_2025", 90), ("ESTOC_Abr2025_2026", 150)):
        sub = [r for r in results if r["deployment"] == dep]
        out.append(
            f"{dep}|{depth}|{len(sub)}|{sum(int(r['hw_ok']) for r in sub)}|"
            f"{sum(int(r['clock_tick_file']) for r in sub)}|"
            f"{med([r['rms_dbfs'] for r in sub]):.3f}|"
            f"{med([r['sw_psd'] for r in sub]):.3f}|"
            f"{med([r['hf_psd'] for r in sub]):.3f}|"
            f"{sum(r['n_sw_clicks'] for r in sub)}|{sum(r['n_hf_clicks'] for r in sub)}|"
            f"{len({r['folder_date'] for r in sub if r['sw_trains']})}|"
            f"{sum(len(r['sw_trains']) for r in sub)}|"
            f"{len({r['folder_date'] for r in sub if any(t['ipi_confirmed'] for t in r['sw_trains'])})}|"
            f"{len({r['folder_date'] for r in sub if any(t['echo_status'] == 'ECHO_PHYSICAL_PASS' for t in r['sw_trains'])})}|"
            f"{len({r['folder_date'] for r in sub if any(t['echo_status'] == 'ECHO_BOUND_VIOLATION' for t in r['sw_trains'])})}"
        )

    out.extend([
        "[VERDICT]",
        f"hw_integrity_fail_files={hw_fail}",
        f"clock_tick_files={tick_files}",
        f"sw_train_dates={sw_dates}",
        f"sw_train_total={sw_total}",
        f"confirmed_dates_ipi_or_echo={conf_dates}",
        f"ipi_confirmed_dates={ipi_dates}",
        f"echo_pass_dates={ep_dates}",
        f"echo_violation_trains={ev_trains}",
        f"hf_click_dates={hf_dates}",
        f"hf_click_total={hf_total}",
        f"verdict={verdict}",
    ])
    return out


def _compare_scalar_tokens(a: str, b: str) -> tuple[bool, float]:
    """Compare two tokens strictly: reject NaN/inf, enforce exact equality on integers."""
    if a == b:
        try:
            fv = float(a)
            if not math.isfinite(fv):
                return False, float("inf")
        except ValueError:
            pass
        return True, 0.0
    # Integer tokens must match strictly as exact integers (never tolerate float/NaN substitution)
    if INT_TOKEN_RE.match(a) or INT_TOKEN_RE.match(b):
        return False, float("inf")
    try:
        fa, fb = float(a), float(b)
    except ValueError:
        return False, float("inf")
    if not (math.isfinite(fa) and math.isfinite(fb)):
        return False, float("inf")
    diff = abs(fa - fb)
    if diff > FLOAT_TOL and diff > FLOAT_TOL * max(abs(fa), abs(fb)):
        return False, diff
    return True, diff


def compare_line(line_no: int, committed: str, recomputed: str) -> tuple[bool, float]:
    """Compare every token of a summary line; return (matched, max_abs_float_diff)."""
    if "|" in committed or "|" in recomputed:
        c_toks = committed.split("|")
        r_toks = recomputed.split("|")
        if len(c_toks) != len(r_toks):
            return False, float("inf")
        max_d = 0.0
        for a, b in zip(c_toks, r_toks):
            ok, diff = _compare_scalar_tokens(a, b)
            if not ok:
                return False, diff
            if diff > max_d:
                max_d = diff
        return True, max_d
    if "=" in committed or "=" in recomputed:
        if "=" not in committed or "=" not in recomputed:
            return False, float("inf")
        ck, cv = committed.split("=", 1)
        rk, rv = recomputed.split("=", 1)
        if ck != rk:
            return False, float("inf")
        return _compare_scalar_tokens(cv, rv)
    return (committed == recomputed), (0.0 if committed == recomputed else float("inf"))


def extract_plan_rows(plan_text: str) -> list[tuple[int, str, int, str, str, str, str, int, int, int, int, str]]:
    """Independently parse all 24 frozen sample table entries (including daily WAV counts) from plan.md."""
    entries: list[tuple[int, str, int, str, str, str, str, int, int, int, int, str]] = []
    for raw_ln in plan_text.splitlines():
        s = raw_ln.strip()
        if not (s.startswith("|") and s.endswith("|")):
            continue
        cols = [c.strip() for c in s.strip("|").split("|")]
        if len(cols) != 10 or not cols[0].isdigit():
            continue
        sid = int(cols[0])
        dep = cols[1].strip("`")
        depth = int(cols[2])
        month = cols[3]
        fdate = cols[4]
        ustart = cols[5]
        fname = cols[6].strip("`")
        dm = re.fullmatch(r"(\d+)\s*\((\d+)/(\d+)\)", cols[7])
        if not dm:
            raise SystemExit(f"Could not parse day WAV counts in plan.md row {sid}: {cols[7]!r}")
        d_tot, d_nom, d_off = int(dm.group(1)), int(dm.group(2)), int(dm.group(3))
        rbytes = int(cols[8].replace(",", ""))
        brange = cols[9].strip("`")
        entries.append((sid, dep, depth, month, fdate, ustart, fname, d_tot, d_nom, d_off, rbytes, brange))
    return entries


def check_manifest_matches_plan(plan_text: str, manifest_rows: list[dict]) -> None:
    """Verify exact 1-to-1 binding between plan.md and manifest.csv (including local_filename and daily WAV counts)."""
    plan_entries = extract_plan_rows(plan_text)
    if len(plan_entries) != 24:
        raise SystemExit(f"Expected 24 frozen rows in plan.md, parsed {len(plan_entries)}")
    if len(manifest_rows) != 24:
        raise SystemExit(f"Expected 24 manifest rows, got {len(manifest_rows)}")

    seen_sids: set[int] = set()
    seen_dates: set[str] = set()
    seen_files: set[str] = set()
    seen_digests: set[str] = set()

    for p_ent, row in zip(plan_entries, manifest_rows, strict=True):
        m_ent = (
            int(row["sample_id"]),
            row["deployment"],
            int(row["depth_m"]),
            row["calendar_month"],
            row["folder_date"],
            row["utc_start"],
            row["filename"],
            int(row["day_wav_total"]),
            int(row["day_wav_nominal"]),
            int(row["day_wav_offgrid"]),
            int(row["remote_bytes"]),
            row["byte_range"],
        )
        if m_ent != p_ent:
            raise SystemExit(f"Manifest vs plan.md mismatch at sample {p_ent[0]}: {m_ent} != {p_ent}")
        sid, dep, _, _, _, _, fname, _, _, _, _, brange = p_ent
        if not fname.endswith(".wav") or brange != "0-46080511":
            raise SystemExit(f"Unexpected filename/byte_range in plan.md at sample {sid}")
        expected_local = fname if dep == "ESTOC_Feb2024_2025" else f"{fname[:-4]}.bytes{brange}.wav"
        if row["local_filename"] != expected_local:
            raise SystemExit(
                f"Manifest local_filename mismatch at sample {sid}: {row['local_filename']} != {expected_local}"
            )
        if sid in seen_sids or row["folder_date"] in seen_dates or row["local_filename"] in seen_files or row["sha256"] in seen_digests:
            raise SystemExit(f"Duplicate key in manifest.csv at sample {sid}")
        seen_sids.add(sid)
        seen_dates.add(row["folder_date"])
        seen_files.add(row["local_filename"])
        seen_digests.add(row["sha256"])

    if seen_sids != set(range(1, 25)) or len(seen_dates) != 24:
        raise SystemExit("Pre-pass uniqueness failure across 24 samples / 24 dates")


def prepass_verify_manifest_and_disk(plan_text: str, manifest_rows: list[dict], data_dir: Path) -> list[tuple[dict, Path, int]]:
    """Verify all 24 plan rows, manifest uniqueness, file sizes, and SHA-256 digests BEFORE opening WAV #1."""
    check_manifest_matches_plan(plan_text, manifest_rows)
    checked: list[tuple[dict, Path, int]] = []
    for row in manifest_rows:
        wav_path = find_wav(data_dir, row["local_filename"])
        sz = wav_path.stat().st_size
        if sz != int(row["fetched_bytes"]) or sz != SLICE_LEN:
            raise SystemExit(f"Size mismatch for {row['local_filename']}: {sz}")
        sha = digest_sha256(wav_path)
        if sha != row["sha256"]:
            raise SystemExit(f"SHA-256 mismatch for {row['local_filename']}: {sha} != {row['sha256']}")
        checked.append((row, wav_path, sz))
    return checked


def _write_synth_wav(path: Path, samples_24: array.array, depth_m: int = 90) -> None:
    hdr = bytearray()
    hdr += b"RIFF" + (SLICE_LEN - 8).to_bytes(4, "little") + b"WAVE"
    hdr += b"fmt " + (16).to_bytes(4, "little")
    hdr += (1).to_bytes(2, "little") + (1).to_bytes(2, "little")
    hdr += RATE.to_bytes(4, "little") + (RATE * 3).to_bytes(4, "little")
    hdr += (3).to_bytes(2, "little") + (24).to_bytes(2, "little")
    junk = HEADER_LEN - len(hdr) - 8 - 8
    hdr += b"JUNK" + junk.to_bytes(4, "little") + bytes(junk)
    hdr += b"data" + (PCM_LEN if depth_m == 90 else 230_400_000).to_bytes(4, "little")
    must(len(hdr) == HEADER_LEN, f"synth header size {len(hdr)} != {HEADER_LEN}")
    # Pack signed 24-bit LE from i32 shifted by 8
    raw4 = samples_24.tobytes()
    out3 = bytearray(3 * len(samples_24))
    out3[0::3] = raw4[1::4]
    out3[1::3] = raw4[2::4]
    out3[2::3] = raw4[3::4]
    with path.open("wb") as fh:
        fh.write(hdr)
        fh.write(out3)


def run_self_test() -> None:
    # 1. Verify zero imports from analyze.py via AST inspection
    tree = ast.parse(Path(__file__).read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            must(all(alias.name != "analyze" for alias in node.names), "forbidden import of analyze")
        elif isinstance(node, ast.ImportFrom):
            must(node.module != "analyze", "forbidden from-import of analyze")
    must("analyze" not in sys.modules, "analyze module loaded in sys.modules")

    # 1b. Verify strict n >= 10 boundary on CLOCK_LOCKED_TICK and NaN/inf/int guards in compare_line
    flag9, r9, p9 = check_ticks([2.001 + float(k) for k in range(9)])
    flag10, r10, p10 = check_ticks([2.001 + float(k) for k in range(10)])
    must((not flag9) and r9 == 0.0 and p9 == 1.0, f"n=9 falsely triggered CLOCK_LOCKED_TICK: {(flag9, r9, p9)}")
    must(flag10 and r10 >= 0.99 and p10 < 1e-4, f"n=10 failed to trigger CLOCK_LOCKED_TICK: {(flag10, r10, p10)}")

    for bad_a, bad_b in (
        ("a|0", "a|nan"),
        ("a|0", "a|inf"),
        ("a|-62.690", "a|nan"),
        ("a|-62.690", "a|-inf"),
        ("a|nan", "a|nan"),
        ("a|0", "a|0.0"),
        ("a|0", "a|1e-9"),
        ("k=0", "k=nan"),
        ("k=inf", "k=inf"),
    ):
        ok, _ = compare_line(1, bad_a, bad_b)
        must(not ok, f"compare_line failed to reject {(bad_a, bad_b)}")
    ok_f, d_f = compare_line(1, "a|-62.690", "a|-62.690001")
    must(ok_f and d_f <= FLOAT_TOL, "compare_line rejected valid 1e-6 float match")

    # 1c. Negative pre-pass tests: swapped (local_filename, sha256) and mutated day_wav_total must be rejected
    plan_txt = PLAN_FILE.read_text(encoding="utf-8")
    with MANIFEST_FILE.open("r", encoding="utf-8", newline="") as mf:
        mrows = list(csv.DictReader(mf))
    check_manifest_matches_plan(plan_txt, mrows)

    swapped = [dict(r) for r in mrows]
    swapped[0]["local_filename"], swapped[1]["local_filename"] = swapped[1]["local_filename"], swapped[0]["local_filename"]
    swapped[0]["sha256"], swapped[1]["sha256"] = swapped[1]["sha256"], swapped[0]["sha256"]
    got_swap_err = False
    try:
        check_manifest_matches_plan(plan_txt, swapped)
    except SystemExit:
        got_swap_err = True
    must(got_swap_err, "pre-pass failed to reject swapped (local_filename, sha256)")

    bad_day = [dict(r) for r in mrows]
    bad_day[12]["day_wav_total"] = "50"
    got_day_err = False
    try:
        check_manifest_matches_plan(plan_txt, bad_day)
    except SystemExit:
        got_day_err = True
    must(got_day_err, "pre-pass failed to reject tampered day_wav_total")

    # 2. Verify DIF FFT against direct O(N^2) DFT on length 64
    rng = random.Random(777)
    x64 = [complex(rng.gauss(0.0, 1.0), 0.0) for _ in range(64)]
    f_dif = dif_fft(x64, inverse=False)
    for k in range(64):
        ref = sum(x64[n] * complex(math.cos(-2.0 * math.pi * k * n / 64.0), math.sin(-2.0 * math.pi * k * n / 64.0)) for n in range(64))
        must(abs(f_dif[k] - ref) < 1e-10, "DIF FFT mismatch vs direct DFT")
    inv_dif = dif_fft(f_dif, inverse=True)
    must(max(abs(a - b) for a, b in zip(x64, inv_dif)) < 1e-12, "DIF IFFT round-trip error")

    # 3. End-to-end on-disk synthetic WAV streaming recount (150 m deployment: IPI 2.85 ms, echo 175 ms <= 210 ms PASS, plus dropout/clip detector)
    base_noise = [int(round(rng.gauss(0.0, 0.001) * DENOM_24)) << 8 for _ in range(16384)]
    arr = array.array("i", [0]) * TOTAL_SAMPLES
    pos = 0
    while pos < TOTAL_SAMPLES:
        end = min(pos + 16384, TOTAL_SAMPLES)
        sh = rng.randrange(16384)
        ln = end - pos
        if sh + ln <= 16384:
            arr[pos:end] = array.array("i", base_noise[sh : sh + ln])
        else:
            p1 = 16384 - sh
            arr[pos : pos + p1] = array.array("i", base_noise[sh:16384])
            arr[pos + p1 : end] = array.array("i", base_noise[0 : ln - p1])
        pos = end

    def inject(center: int, freq_hz: float, sigma_ms: float, amp: float) -> None:
        sig = sigma_ms * 1e-3 * RATE
        for i in range(max(0, int(center - 5 * sig)), min(TOTAL_SAMPLES, int(center + 5 * sig) + 1)):
            dt = i - center
            dv = int(round(amp * DENOM_I32 * math.exp(-0.5 * (dt / sig) ** 2) * math.cos(2.0 * math.pi * freq_hz * dt / RATE)))
            val = arr[i] + dv
            arr[i] = max(-(8_388_608 << 8), min(8_388_607 << 8, val))

    t = 4.001
    for _ in range(10):
        pk = int(round(t * RATE))
        epk = pk + int(round(175.0 * 256))
        for off_ms, a in ((0.0, 0.14), (2.85, 0.08), (5.70, 0.035)):
            off = int(round(off_ms * 256))
            inject(pk + off, 7500.0, 0.11, a)
            inject(epk + off, 7500.0, 0.11, -0.35 * a)
        t += 0.90 * (1.0 + rng.uniform(-0.07, 0.07))

    with tempfile.TemporaryDirectory() as td:
        wav_file = Path(td) / "synth_150m.wav"
        _write_synth_wav(wav_file, arr, depth_m=150)
        with wav_file.open("rb") as fh:
            res = recount_stream(fh, wav_file.stat().st_size, 150)
        must(res["header_ok"] and res["hw_ok"] and not res["clock_tick_file"], "synth_150m hardware gate failed")
        must(len(res["sw_trains"]) == 1, f"expected 1 train, got {res['sw_trains']}")
        tr = res["sw_trains"][0]
        must(tr["ipi_confirmed"] and abs(tr["ipi_ms"] - 2.85) <= 0.05, f"IPI mismatch: {tr}")
        must(tr["echo_status"] == "ECHO_PHYSICAL_PASS" and abs(tr["echo_in_ms"] - 175.0) <= 1.0, f"Echo mismatch: {tr}")

        # Also test hardware failure detection: 15-ms zero flatline dropout
        for i in range(1000 * 256, 1015 * 256):
            arr[i] = 0
        wav_drop = Path(td) / "synth_drop.wav"
        _write_synth_wav(wav_drop, arr, depth_m=150)
        with wav_drop.open("rb") as fh:
            res_drop = recount_stream(fh, wav_drop.stat().st_size, 150)
        must((not res_drop["hw_ok"]) and res_drop["max_flatline_run_ms"] >= 15, "15-ms dropout gate failed")

    print("RECOUNT SELF-TEST PASS: zero analyze imports, n=9 vs n=10 clock gate, NaN/inf/int compare guards, DIF FFT exact vs DFT, 150m IPI+echo streaming pass, dropout gate verified.")


def find_wav(data_dir: Path, name: str) -> Path:
    for p in (data_dir / name, data_dir / "estoc-canary-intake" / name):
        if p.is_file():
            return p
    raise SystemExit(f"Missing cached WAV file: {name} (checked {data_dir})")


def main() -> int:
    ap = argparse.ArgumentParser(description="Independent streaming recount and 100% summary.txt verification.")
    ap.add_argument("--self-test", action="store_true", help="Run independent synthetic self-tests and exit.")
    ap.add_argument("--data-dir", type=Path, default=None, help="Directory holding the 24 cached WAV slices.")
    args = ap.parse_args()

    if args.self_test:
        run_self_test()
        return 0

    if not PLAN_FILE.is_file():
        raise SystemExit("Missing plan.md")
    plan_sha = digest_sha256(PLAN_FILE)
    if plan_sha != EXPECTED_PLAN_DIGEST:
        raise SystemExit(f"plan.md SHA-256 mismatch: {plan_sha} != {EXPECTED_PLAN_DIGEST}")
    plan_text = PLAN_FILE.read_text(encoding="utf-8")

    if not MANIFEST_FILE.is_file() or not SUMMARY_FILE.is_file():
        raise SystemExit("Missing manifest.csv or summary.txt")

    with MANIFEST_FILE.open("r", encoding="utf-8", newline="") as fh:
        manifest_rows = list(csv.DictReader(fh))

    if args.data_dir is not None:
        data_dir = args.data_dir.expanduser().resolve()
    else:
        env = os.environ.get("WHALES_DATA_DIR")
        data_dir = Path(env).expanduser().resolve() if env else (Path.home() / "whales2human-inputs" / "estoc-canary-intake")

    # Mandatory pre-pass: verify plan.md rows, manifest uniqueness, all 24 sizes and SHA-256 digests BEFORE opening WAV #1
    checked_inputs = prepass_verify_manifest_and_disk(plan_text, manifest_rows, data_dir)

    results: list[dict] = []
    for row, wav_path, sz in checked_inputs:
        depth_m = int(row["depth_m"])
        with wav_path.open("rb") as fh:
            res = recount_stream(fh, sz, depth_m)
        res["sample_id"] = int(row["sample_id"])
        res["deployment"] = row["deployment"]
        res["depth_m"] = depth_m
        res["folder_date"] = row["folder_date"]
        res["utc_start"] = row["utc_start"]
        results.append(res)
        print(f"[recount {res['sample_id']:02d}/24] {res['folder_date']} ({depth_m}m) OK", flush=True)

    recomputed_lines = build_expected_lines(manifest_rows, results)
    committed_lines = SUMMARY_FILE.read_text(encoding="utf-8").splitlines()

    if len(committed_lines) != len(recomputed_lines):
        raise SystemExit(f"RECOUNT FAIL: line count mismatch ({len(committed_lines)} committed vs {len(recomputed_lines)} recomputed)")

    exact_matches = 0
    max_float_diff = 0.0
    mismatches: list[str] = []
    for lineno, (c_ln, r_ln) in enumerate(zip(committed_lines, recomputed_lines), 1):
        ok, d = compare_line(lineno, c_ln, r_ln)
        if c_ln == r_ln:
            exact_matches += 1
        if not ok:
            mismatches.append(f"line {lineno}:\n  committed:  {c_ln}\n  recomputed: {r_ln}")
        elif d > max_float_diff:
            max_float_diff = d

    if mismatches:
        for msg in mismatches[:10]:
            print("RECOUNT MISMATCH:", msg, file=sys.stderr)
        raise SystemExit(f"RECOUNT FAIL: {len(mismatches)} mismatched lines out of {len(committed_lines)}")

    print(
        f"RECOUNT PASS: verified {len(committed_lines)}/{len(committed_lines)} lines (100.0%, 0 skipped, 0 mismatches; "
        f"exact_string_matches={exact_matches}/{len(committed_lines)}, max_float_diff={max_float_diff:.6f})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
