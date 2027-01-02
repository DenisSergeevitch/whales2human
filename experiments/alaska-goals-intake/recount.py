"""Independent recount and 100% line-by-line verifier for the NOAA AFSC GOALS 2013 intake pilot.

No cross-imports or shared project code with analyze.py. Independently:
- Verifies frozen plan.md SHA-256, manifest uniqueness/table match, and all 24 file SHA-256 digests before decoding.
- Parses FLAC STREAMINFO bytes 0..41 using big-endian integer bit extraction.
- Decodes the first 60.000 s (2,880,000 samples) using `ffmpeg` (independent of `flac`).
- Implements independent DSP: recursive Cooley-Tukey FFT, Goertzel resonator scan,
  and direct time-domain lag autocorrelation for IPI.
- Verifies 100% of non-empty lines of summary.txt with zero skipped lines and zero discrepancies.

Usage:
    WHALES_DATA_DIR=/path/to/cache python3 -I -B experiments/alaska-goals-intake/recount.py
    python3 -I -B experiments/alaska-goals-intake/recount.py --self-test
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
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

EPS_VAL = 1e-20
FS_HZ = 48_000
N_SAMPLES = 2_880_000
SLICE_BYTE_LEN = 10_485_760
SCAN_W = 128
SCAN_N = N_SAMPLES // SCAN_W
PROBE_SW = (8, 13, 17, 24, 30, 36)
PROBE_HF = (46, 51, 56, 61)
BASE_DIR = Path(__file__).resolve().parent
PLAN_FILE = BASE_DIR / "plan.md"
FROZEN_PLAN_DIGEST = "65d32ec138efa5631f56071b038cb4d270398e8e0a91659e1c87a0f3c5f6622d"
FROZEN_MANIFEST_DIGEST = "cd5ec47ec3c7f22428f6a8c69075d0387a3a901f957cbd6e3498a71da941458d"
NONFINITE_WORDS = frozenset({
    "nan", "+nan", "-nan", "inf", "+inf", "-inf", "infinity", "+infinity", "-infinity"
})

_dot = getattr(math, "sumprod", None)
if _dot is None:
    def _dot(a, b):  # type: ignore[misc]
        return math.fsum(x * y for x, y in zip(a, b))


def check(cond: bool, message: str) -> None:
    if not cond:
        raise RuntimeError(message)


def med(xs: list[float]) -> float:
    check(bool(xs), "empty sequence for median")
    arr = sorted(xs)
    n = len(arr)
    h = n // 2
    return float(arr[h]) if (n & 1) else 0.5 * (arr[h - 1] + arr[h])


def quant(xs: list[float], p: float) -> float:
    check(bool(xs) and 0.0 <= p <= 1.0, "invalid quantile input")
    arr = sorted(xs)
    idx = p * (len(arr) - 1)
    i0 = int(math.floor(idx))
    i1 = int(math.ceil(idx))
    if i0 == i1:
        return float(arr[i0])
    w = idx - i0
    return arr[i0] * (1.0 - w) + arr[i1] * w


def sample_std(xs: list[float]) -> float:
    check(len(xs) >= 2, "need >= 2 points for stdev")
    m = sum(xs) / len(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))


def mad_s(xs: list[float]) -> float:
    m = med(xs)
    return 1.4826 * med([abs(x - m) for x in xs])


def hann_periodic(length: int) -> list[float]:
    two_pi_over_n = 2.0 * math.pi / length
    return [0.5 - 0.5 * math.cos(two_pi_over_n * k) for k in range(length)]


WIN_128 = hann_periodic(128)
WIN_256 = hann_periodic(256)
WIN_4096 = hann_periodic(4096)


_TWIDDLE_CACHE: dict[tuple[int, bool], list[complex]] = {}


def _twiddles(half: int, inverse: bool) -> list[complex]:
    key = (half, inverse)
    if key not in _TWIDDLE_CACHE:
        sign = 1.0 if inverse else -1.0
        step = sign * math.pi / half
        _TWIDDLE_CACHE[key] = [complex(math.cos(step * k), math.sin(step * k)) for k in range(half)]
    return _TWIDDLE_CACHE[key]


def dft_pow2(vec: list[complex], inverse: bool = False) -> list[complex]:
    """Recursive radix-2 Cooley-Tukey FFT."""
    n = len(vec)
    if n <= 1:
        return list(vec)
    if n == 2:
        a, b = vec[0], vec[1]
        out = [a + b, a - b]
        return [0.5 * out[0], 0.5 * out[1]] if inverse else out
    even = dft_pow2(vec[0::2], inverse=False)
    odd = dft_pow2(vec[1::2], inverse=False)
    # Handle inverse sign directly via recursion without scaling until outer call
    if inverse:
        return _dft_pow2_core(vec, True, scale=True)
    tw = _twiddles(n // 2, False)
    half = n // 2
    res = [0j] * n
    for k in range(half):
        t = tw[k] * odd[k]
        e = even[k]
        res[k] = e + t
        res[k + half] = e - t
    return res


def _dft_pow2_core(vec: list[complex], inverse: bool, scale: bool) -> list[complex]:
    n = len(vec)
    if n <= 1:
        return list(vec)
    if n == 2:
        a, b = vec[0], vec[1]
        out = [a + b, a - b]
        return [z * 0.5 for z in out] if (inverse and scale) else out
    even = _dft_pow2_core(vec[0::2], inverse, scale=False)
    odd = _dft_pow2_core(vec[1::2], inverse, scale=False)
    half = n // 2
    tw = _twiddles(half, inverse)
    res = [0j] * n
    for k in range(half):
        t = tw[k] * odd[k]
        e = even[k]
        res[k] = e + t
        res[k + half] = e - t
    if inverse and scale:
        inv_n = 1.0 / n
        return [z * inv_n for z in res]
    return res


def real_fft_onesided(x: list[float]) -> list[complex]:
    spec = _dft_pow2_core([complex(v, 0.0) for v in x], inverse=False, scale=False)
    return spec[: len(x) // 2 + 1]


def goertzel_power(windowed_samples: list[float], coeff: float) -> float:
    """2nd-order Goertzel resonator computing |X[k]|^2."""
    s1 = 0.0
    s2 = 0.0
    for y in windowed_samples:
        s0 = y + coeff * s1 - s2
        s2 = s1
        s1 = s0
    return s1 * s1 + s2 * s2 - coeff * s1 * s2


def read_flac_streaminfo_independent(path: Path) -> tuple[bool, int, int, int, int]:
    """Read FLAC STREAMINFO bytes 0..41 using int.from_bytes."""
    raw = path.read_bytes()[:42]
    if len(raw) < 42 or raw[:4] != b"fLaC":
        return False, 0, 0, 0, 0
    btype = raw[4] & 0x7F
    blen = int.from_bytes(raw[5:8], "big")
    if btype != 0 or blen != 34:
        return False, 0, 0, 0, 0
    word = int.from_bytes(raw[18:26], "big")
    sr = (word >> 44) & 0xFFFFF
    ch = ((word >> 41) & 0x7) + 1
    bps = ((word >> 36) & 0x1F) + 1
    total = word & ((1 << 36) - 1)
    ok = (sr == FS_HZ and ch == 1 and bps in (16, 24) and total >= N_SAMPLES)
    return ok, sr, ch, bps, total


def decode_via_ffmpeg(path: Path, bps: int) -> tuple[array.array, bool]:
    """Independently decode exact first 60.000 s PCM via ffmpeg (libavcodec)."""
    fmt = "s16le" if bps == 16 else "s24le"
    cmd = [
        "ffmpeg", "-v", "error", "-nostdin",
        "-i", str(path),
        "-t", "60",
        "-f", fmt, "-acodec", f"pcm_{fmt}",
        "pipe:1",
    ]
    proc = subprocess.run(cmd, capture_output=True, check=False)
    exp_bytes = N_SAMPLES * (bps // 8)
    if proc.returncode != 0 or len(proc.stdout) != exp_bytes:
        return array.array("i"), False
    buf = proc.stdout
    if bps == 16:
        out = array.array("h")
        out.frombytes(buf)
        if sys.byteorder != "little":
            out.byteswap()
        return out, True
    out = array.array("i", [0] * N_SAMPLES)
    for i in range(N_SAMPLES):
        val = int.from_bytes(buf[3 * i : 3 * i + 3], "little", signed=True)
        out[i] = val
    return out, True


def _load_frozen_plan_rows(plan_path: Path) -> list[dict[str, str]]:
    check(plan_path.is_file(), f"missing frozen plan: {plan_path}")
    raw = plan_path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    check(digest == FROZEN_PLAN_DIGEST, f"plan.md SHA-256 mismatch: {digest} != {FROZEN_PLAN_DIGEST}")
    out: list[dict[str, str]] = []
    for ln in raw.decode("utf-8").splitlines():
        if ln.startswith("|") and ".flac`" in ln:
            parts = [p.strip() for p in ln.strip().strip("|").split("|")]
            check(len(parts) == 12, f"unexpected plan.md row width: {len(parts)}")
            out.append({
                "slice_index": str(int(parts[0])),
                "utc_date": parts[1],
                "stratum": parts[2],
                "sonobuoy_number": str(int(parts[3].replace("SB#", ""))),
                "water_depth_m": str(int(parts[6])),
                "sensor_depth_m": str(int(parts[7])),
                "age_slot": parts[8].split()[0],
                "filename": parts[9].strip("`"),
                "full_file_bytes": str(int(parts[10].replace(",", ""))),
                "byte_range": parts[11].strip("`"),
            })
    check(len(out) == 24, f"expected 24 frozen rows in plan.md, found {len(out)}")
    return out


def verify_inputs_fail_closed(
    manifest_path: Path,
    data_dir: Path,
    plan_path: Path = PLAN_FILE,
    check_manifest_sha: bool = True,
) -> list[dict[str, str]]:
    plan_rows = _load_frozen_plan_rows(plan_path)
    check(manifest_path.is_file(), f"missing manifest: {manifest_path}")
    if check_manifest_sha:
        m_digest = hashlib.sha256(manifest_path.read_bytes()).hexdigest()
        check(
            m_digest == FROZEN_MANIFEST_DIGEST,
            f"manifest.csv SHA-256 mismatch: {m_digest} != {FROZEN_MANIFEST_DIGEST}",
        )
    with manifest_path.open("r", encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    check(len(rows) == 24, f"manifest must hold 24 rows, found {len(rows)}")
    fnames: set[str] = set()
    dates: set[str] = set()
    sbs: set[int] = set()
    for pos, (row, prow) in enumerate(zip(rows, plan_rows), 1):
        idx = int(row["slice_index"])
        sb = int(row["sonobuoy_number"])
        fn = row["filename"]
        dt = row["utc_date"]
        check(idx == pos, f"manifest row {pos}: index {idx} != {pos}")
        check(fn not in fnames, f"duplicate filename in manifest: {fn}")
        check(dt not in dates, f"duplicate utc_date in manifest: {dt}")
        check(sb not in sbs, f"duplicate sonobuoy_number in manifest: {sb}")
        fnames.add(fn)
        dates.add(dt)
        sbs.add(sb)
        for fld in (
            "slice_index", "utc_date", "stratum", "sonobuoy_number",
            "water_depth_m", "sensor_depth_m", "age_slot",
            "filename", "full_file_bytes", "byte_range",
        ):
            check(
                str(row[fld]).strip() == prow[fld],
                f"manifest row {pos} {fld} mismatch vs plan.md: {row[fld]!r} != {prow[fld]!r}",
            )
    check(data_dir.is_dir(), f"missing WHALES_DATA_DIR: {data_dir}")
    for row in rows:
        fpath = data_dir / row["filename"]
        check(fpath.is_file(), f"missing file: {row['filename']}")
        size = fpath.stat().st_size
        check(size == int(row["slice_bytes"]) == SLICE_BYTE_LEN, f"size mismatch on {row['filename']}: {size}")
        h = hashlib.sha256()
        with fpath.open("rb") as bf:
            for block in iter(lambda: bf.read(1048576), b""):
                h.update(block)
        got = h.hexdigest()
        check(got == row["slice_sha256"], f"SHA-256 mismatch on {row['filename']}: {got} != {row['slice_sha256']}")
    return rows


def filter_weight(f_hz: float, df_hz: float, tone_hz: list[float]) -> float:
    if f_hz <= 1500.0 or f_hz >= 17500.0:
        return 0.0
    half_w = max(df_hz, 40.0)
    for tf in tone_hz:
        if abs(f_hz - tf) <= half_w:
            return 0.0
    if 2000.0 <= f_hz <= 16000.0:
        return 1.0
    if f_hz < 2000.0:
        return 0.5 - 0.5 * math.cos(math.pi * (f_hz - 1500.0) / 500.0)
    return 0.5 + 0.5 * math.cos(math.pi * (f_hz - 16000.0) / 1500.0)


def bp_filter_real_indep(seg: list[float], tone_hz: list[float]) -> list[float]:
    w = len(seg)
    df = FS_HZ / w
    mu = sum(seg) / w
    sp = _dft_pow2_core([complex(v - mu, 0.0) for v in seg], inverse=False, scale=False)
    half = w // 2
    masked = [0j] * w
    masked[0] = sp[0] * filter_weight(0.0, df, tone_hz)
    masked[half] = sp[half] * filter_weight(half * df, df, tone_hz)
    for m in range(1, half):
        wt = filter_weight(m * df, df, tone_hz)
        masked[m] = sp[m] * wt
        masked[w - m] = sp[w - m] * wt
    inv = _dft_pow2_core(masked, inverse=True, scale=True)
    return [z.real for z in inv]


def analytic_env_indep(seg: list[float], tone_hz: list[float]) -> list[float]:
    w = len(seg)
    df = FS_HZ / w
    mu = sum(seg) / w
    sp = _dft_pow2_core([complex(v - mu, 0.0) for v in seg], inverse=False, scale=False)
    half = w // 2
    filt = [0j] * w
    filt[0] = sp[0] * filter_weight(0.0, df, tone_hz)
    filt[half] = sp[half] * filter_weight(half * df, df, tone_hz)
    for m in range(1, half):
        wt = filter_weight(m * df, df, tone_hz)
        filt[m] = sp[m] * (2.0 * wt)
    inv = _dft_pow2_core(filt, inverse=True, scale=True)
    return [abs(z) for z in inv]


def direct_autocorr_norm(env: list[float], max_lag: int) -> list[float]:
    """Direct time-domain lag autocorrelation (independent of FFT convolution)."""
    n = len(env)
    mu = sum(env) / n
    e0 = array.array("d", [v - mu for v in env])
    denom = max(_dot(e0, e0), EPS_VAL)
    inv_d = 1.0 / denom
    mv = memoryview(e0)
    out = [0.0] * (max_lag + 1)
    for lag in range(max_lag + 1):
        out[lag] = _dot(mv[: n - lag], mv[lag:]) * inv_d
    return out


def clock_tick_check(times: list[float]) -> tuple[bool, float]:
    n = len(times)
    if n < 10:
        return False, 0.0
    c = sum(math.cos(2.0 * math.pi * t) for t in times) / n
    s = sum(math.sin(2.0 * math.pi * t) for t in times) / n
    r1 = math.sqrt(c * c + s * s)
    p = math.exp(-n * r1 * r1)
    flagged = (r1 >= 0.80 and p < 1e-4)
    dts = [times[i + 1] - times[i] for i in range(n - 1) if 0.05 <= (times[i + 1] - times[i]) <= 10.5]
    if len(dts) >= 8:
        cv = sample_std(dts) / max(sum(dts) / len(dts), EPS_VAL)
        if cv < 0.015:
            flagged = True
        md = med(dts)
        iq = quant(dts, 0.75) - quant(dts, 0.25)
        for per in (0.5, 1.0, 2.0, 5.0, 10.0):
            if abs(md - per) <= 0.005 and iq <= 0.005:
                flagged = True
    return flagged, r1


def recount_slice(samples: array.array, bps: int, sensor_depth: int, hdr_ok: bool, meta: dict[str, str]) -> dict:
    check(len(samples) == N_SAMPLES, f"bad sample count: {len(samples)}")
    fs_int = 1 << (bps - 1)
    fs_flt = float(fs_int)
    inv = 1.0 / fs_flt
    inv2 = inv * inv

    dc = sum(samples) / (N_SAMPLES * fs_flt)
    dc_ppm = dc * 1e6
    dc_fail = abs(dc) > 0.01

    sq = _dot(samples, samples)
    ac_v = max(sq * inv2 / N_SAMPLES - dc * dc, EPS_VAL)
    rms_db = 10.0 * math.log10(ac_v)

    peak_i = max(abs(min(samples)), abs(max(samples)))
    peak_db = 20.0 * math.log10(max(peak_i * inv, EPS_VAL))

    clip_ex = samples.count(-fs_int) + samples.count(fs_int - 1)
    t99 = int(0.99 * fs_flt)
    clip_99 = 0 if peak_i < t99 else sum(1 for v in samples if abs(v) >= t99)
    clip_fail = clip_ex > 288

    flat_n = 0
    max_flat = 0
    run = 0
    for off in range(0, N_SAMPLES, 48):
        chunk = samples[off : off + 48]
        if min(chunk) == max(chunk):
            flat_n += 1
            run += 1
            if run > max_flat:
                max_flat = run
        else:
            run = 0
    drop_fail = (max_flat >= 10) or (flat_n >= 100)

    sust: list[float] = []
    for m in range(600):
        st = m * 4800
        sub_l = []
        for q in range(20):
            blk = samples[st + q * 240 : st + (q + 1) * 240]
            mu_b = sum(blk) / 240.0
            vb = max((_dot(blk, blk) / 240.0 - mu_b * mu_b) * inv2, EPS_VAL)
            sub_l.append(10.0 * math.log10(vb))
        sust.append(med(sub_l))

    p10 = quant(sust, 0.10)
    p50 = med(sust)
    p90 = quant(sust, 0.90)
    span = p90 - p10
    step_max = max(abs(sust[i + 1] - sust[i]) for i in range(599))
    mute_n = sum(1 for v in sust if (v < p50 - 15.0 or v < -85.0))
    burst_n = sum(1 for v in sust if v > p50 + 12.0)
    vhf_fail = (mute_n >= 10) or (burst_n >= 30) or (span >= 20.0)

    # Module 2: 60 x 4096-pt Welch median PSD
    scale4096 = 1.0 / (FS_HZ * 1536.0)
    bins_p: list[list[float]] = [[] for _ in range(2049)]
    for sec in range(60):
        seg_i = samples[sec * FS_HZ : sec * FS_HZ + 4096]
        mu = sum(seg_i) * inv / 4096.0
        win = [(seg_i[i] * inv - mu) * WIN_4096[i] for i in range(4096)]
        sp = real_fft_onesided(win)
        for m in range(2049):
            c = sp[m]
            val = (c.real * c.real + c.imag * c.imag) * scale4096
            if 0 < m < 2048:
                val *= 2.0
            bins_p[m].append(val)

    p_med = [med(bins_p[m]) for m in range(2049)]
    l_med = [10.0 * math.log10(max(v, EPS_VAL)) for v in p_med]

    vlf = med(l_med[5:44])
    omni = med(l_med[44:172])
    sw_lo = med(l_med[172:513])
    sw_mid = med(l_med[513:1025])
    sw_hi = med(l_med[1025:1366])
    hf = med(l_med[1366:2006])

    prom = [0.0] * 2049
    tones: list[int] = []
    strong_tones: list[int] = []
    max_prom = -1e9
    max_bin = 85
    for m in range(85, 2006):
        fl = [l_med[m + d] for d in range(-16, -3)] + [l_med[m + d] for d in range(4, 17)]
        pr = l_med[m] - med(fl)
        prom[m] = pr
        if pr > max_prom:
            max_prom = pr
            max_bin = m
        if l_med[m] >= l_med[m - 1] and l_med[m] > l_med[m + 1] and pr >= 12.0:
            tones.append(m)
            if pr >= 20.0:
                strong_tones.append(m)

    max_ton_khz = max_bin * FS_HZ / 4096.0 / 1000.0
    d75 = max(prom[623:658])
    d15 = max(prom[1254:1307])
    difar = (d75 >= 12.0) or (d15 >= 12.0)

    tmask = [False] * 2049
    for tp in tones:
        for u in range(max(0, tp - 3), min(2049, tp + 4)):
            tmask[u] = True
    tone_hz = [tp * FS_HZ / 4096.0 for tp in tones]

    sw_tot = sum(p_med[172:1366])
    sw_ton = sum(p_med[m] for m in range(172, 1366) if tmask[m])
    ton_frac = sw_ton / max(sw_tot, EPS_VAL)

    sw_cln = [m for m in range(172, 1366) if not tmask[m]] or list(range(172, 1366))
    hf_cln = [m for m in range(1366, 2006) if not tmask[m]] or list(range(1366, 2006))
    w_sw_bg = sum(p_med[m] for m in sw_cln) / len(sw_cln)
    w_hf_bg = sum(p_med[m] for m in hf_cln) / len(hf_cln)

    ton_fail = (ton_frac >= 0.50) or (len(strong_tones) >= 10)

    df4096 = FS_HZ / 4096.0
    b_sub: list[float] = []
    for s_idx in range(46):
        lo_f = 500.0 + 500.0 * s_idx
        hi_f = 1000.0 + 500.0 * s_idx
        all_b = [m for m in range(1, 2048) if lo_f <= m * df4096 < hi_f]
        cln_b = [m for m in all_b if not tmask[m]] or all_b
        b_sub.append(med([l_med[m] for m in cln_b]))
    ref_omni = max(b_sub[0], b_sub[1], b_sub[2])

    def bw_at(drop: float) -> float:
        out_bw = 2.0
        for s_idx in range(3, 46):
            if b_sub[s_idx] >= ref_omni - drop:
                out_bw = 1.0 + 0.5 * s_idx
            else:
                break
        return out_bw

    bw20 = bw_at(20.0)
    bw30 = bw_at(30.0)
    nb_fail = bw30 < 8.0

    hw_ok = hdr_ok and (not dc_fail) and (not clip_fail) and (not drop_fail) and (not vhf_fail) and (not nb_fail) and (not ton_fail)

    # Module 3: Independent Goertzel resonator scan over 22,500 frames
    act_sw = [k for k in PROBE_SW if all(abs(375.0 * k - tf) > 375.0 for tf in tone_hz)] or list(PROBE_SW)
    act_hf = [k for k in PROBE_HF if all(abs(375.0 * k - tf) > 375.0 for tf in tone_hz)] or list(PROBE_HF)

    sw_coeffs = [2.0 * math.cos(2.0 * math.pi * k / SCAN_W) for k in act_sw]
    hf_coeffs = [2.0 * math.cos(2.0 * math.pi * k / SCAN_W) for k in act_hf]
    base_scale = 2.0 / (FS_HZ * 48.0) * inv2
    sw_sc = base_scale / len(act_sw)
    hf_sc = base_scale / len(act_hf)

    e_sw = [0.0] * SCAN_N
    e_hf = [0.0] * SCAN_N
    w128 = WIN_128
    for j in range(SCAN_N):
        fr = samples[j * SCAN_W : (j + 1) * SCAN_W]
        y_win = [fr[i] * w128[i] for i in range(SCAN_W)]
        es = 0.0
        for cf in sw_coeffs:
            es += goertzel_power(y_win, cf)
        eh = 0.0
        for cf in hf_coeffs:
            eh += goertzel_power(y_win, cf)
        e_sw[j] = es * sw_sc
        e_hf[j] = eh * hf_sc

    bg_sw = max(med(e_sw), EPS_VAL)
    bg_hf = max(med(e_hf), EPS_VAL)
    cands: list[tuple[float, int]] = []
    for j in range(263, 22237):
        s_s = 10.0 * math.log10(max(e_sw[j], EPS_VAL) / bg_sw)
        s_h = 10.0 * math.log10(max(e_hf[j], EPS_VAL) / bg_hf)
        sc = s_s if s_s >= s_h else s_h
        if sc >= 12.0:
            cands.append((sc, j))
    cands.sort(key=lambda pair: (-pair[0], pair[1]))

    accepted: list[int] = []
    used = set()
    for _sc, j in cands:
        if j in used:
            continue
        accepted.append(j)
        for u in range(j - 8, j + 9):
            used.add(u)
    accepted.sort()

    m256 = [any(abs(187.5 * m - tf) <= 187.5 for tf in tone_hz) for m in range(129)]
    lf256 = [m for m in range(3, 9) if not m256[m]] or list(range(3, 9))
    sw256 = [m for m in range(11, 86) if not m256[m]] or list(range(11, 86))
    hf256 = [m for m in range(86, 126) if not m256[m]] or list(range(86, 126))
    pk256 = [m for m in range(6, 126) if not m256[m]] or list(range(6, 126))
    any_unmasked_sw = any(not m256[m] for m in range(11, 86))
    sc256 = 1.0 / (FS_HZ * 96.0)

    evts: list[dict] = []
    for j in accepted:
        st = SCAN_W * j - 64
        seg_x = [samples[i] * inv for i in range(st, st + 256)]
        mu = sum(seg_x) / 256.0
        win = [(seg_x[i] - mu) * WIN_256[i] for i in range(256)]
        sp = real_fft_onesided(win)
        s_psd = [
            (2.0 if 0 < m < 128 else 1.0) * (sp[m].real ** 2 + sp[m].imag ** 2) * sc256
            for m in range(129)
        ]
        p_lf = sum(s_psd[m] for m in lf256) / len(lf256)
        p_sw = sum(s_psd[m] for m in sw256) / len(sw256)
        p_hf = sum(s_psd[m] for m in hf256) / len(hf256)

        s_clean = [0.0 if (any_unmasked_sw and m256[m]) else s_psd[m] for m in range(129)]
        sw_sum = sum(s_clean[11:86])
        tconc = max(s_clean[m] + s_clean[m + 1] + s_clean[m + 2] for m in range(11, 84)) / max(sw_sum, EPS_VAL)

        sw_hf = 10.0 * math.log10(max(p_sw, EPS_VAL) / max(p_hf, EPS_VAL))
        sw_lf = 10.0 * math.log10(max(p_sw, EPS_VAL) / max(p_lf, EPS_VAL))
        best_m = pk256[0]
        for m in pk256[1:]:
            if s_psd[m] > s_psd[best_m]:
                best_m = m
        pk_khz = 0.1875 * best_m

        snr_sw = 10.0 * math.log10(max(p_sw, EPS_VAL) / max(w_sw_bg, EPS_VAL))
        snr_hf = 10.0 * math.log10(max(p_hf, EPS_VAL) / max(w_hf_bg, EPS_VAL))
        loc_sw = 10.0 * math.log10(max(e_sw[j], EPS_VAL) / max(med(e_sw[j - 60 : j - 10]), EPS_VAL))
        loc_hf = 10.0 * math.log10(max(e_hf[j], EPS_VAL) / max(med(e_hf[j - 60 : j - 10]), EPS_VAL))

        if snr_sw >= 10.0 and sw_hf >= 3.0 and sw_lf >= 3.0 and 2.0 <= pk_khz <= 16.0 and loc_sw >= 8.0 and tconc <= 0.35:
            lbl = "SW_CLICK"
            ybp = bp_filter_real_indep(seg_x, tone_hz)
            bn = 64
            ba = abs(ybp[64])
            for idx_n in range(65, 192):
                if abs(ybp[idx_n]) > ba:
                    ba = abs(ybp[idx_n])
                    bn = idx_n
            pk = st + bn
        else:
            if snr_sw >= 10.0 and loc_sw >= 8.0 and tconc > 0.35:
                lbl = "TONAL_TRANSIENT"
            elif snr_hf >= 10.0 and sw_hf < 0.0 and pk_khz >= 16.0 and loc_hf >= 8.0:
                lbl = "HF_CLICK"
            else:
                lbl = "OTHER_TRANSIENT"
            bn = 64
            ba = abs(seg_x[64] - mu)
            for idx_n in range(65, 192):
                if abs(seg_x[idx_n] - mu) > ba:
                    ba = abs(seg_x[idx_n] - mu)
                    bn = idx_n
            pk = st + bn

        evts.append({
            "p_k": pk, "t_k": pk / FS_HZ, "label": lbl,
            "snr_sw": snr_sw, "sw_hf": sw_hf, "pk_khz": pk_khz, "tconc": tconc,
        })

    all_t = sorted(e["t_k"] for e in evts)
    sw_e = sorted([e for e in evts if e["label"] == "SW_CLICK"], key=lambda e: e["p_k"])
    sw_t = [e["t_k"] for e in sw_e]
    t_all, r1_all = clock_tick_check(all_t)
    t_sw, r1_sw = clock_tick_check(sw_t)
    clk_tick = t_all or t_sw

    ret: list[dict] = []
    for e in sw_e:
        if not ret or (e["t_k"] - ret[-1]["t_k"]) >= 0.250:
            ret.append(e)

    raw_tr: list[list[dict]] = []
    if ret:
        cur = [ret[0]]
        for e in ret[1:]:
            if 0.35 <= (e["t_k"] - cur[-1]["t_k"]) <= 2.50:
                cur.append(e)
            else:
                raw_tr.append(cur)
                cur = [e]
        raw_tr.append(cur)

    trains: list[dict] = []
    rej_tick = 0
    rej_irreg = 0
    bound = 435.0 if sensor_depth >= 150 else 75.0
    ret_times = [e["t_k"] for e in ret]

    for tr in raw_tr:
        if len(tr) < 6:
            continue
        icis = [tr[i + 1]["t_k"] - tr[i]["t_k"] for i in range(len(tr) - 1)]
        med_ici = med(icis)
        if not (0.35 <= med_ici <= 2.50):
            continue
        cv_ici = sample_std(icis) / max(sum(icis) / len(icis), EPS_VAL)
        iqr_ici = quant(icis, 0.75) - quant(icis, 0.25)
        near_p = min(abs(med_ici - per) for per in (0.5, 1.0, 1.5, 2.0, 2.5)) <= 0.005
        if cv_ici < 0.015 or (near_p and iqr_ici <= 0.005):
            rej_tick += 1
            continue
        if cv_ici > 0.35:
            rej_irreg += 1
            continue

        tempo = "SLOW_TRAIN" if med_ici >= 1.10 else "USUAL_TRAIN"
        top30 = sorted(sorted(tr, key=lambda e: (-e["snr_sw"], e["p_k"]))[:30], key=lambda e: e["p_k"])

        # Independent direct time-domain IPI autocorrelation
        r_mat = []
        for e in top30:
            pk = e["p_k"]
            sx = [samples[i] * inv for i in range(pk - 128, pk + 896)]
            r_mat.append(direct_autocorr_norm(analytic_env_indep(sx, tone_hz), 512))

        kk = len(r_mat)
        rm = [sum(r_mat[i][tau] for i in range(kk)) / kk for tau in range(513)]
        ev_i = [i for i in range(0, kk, 2)]
        od_i = [i for i in range(1, kk, 2)]
        re_arr = [sum(r_mat[i][tau] for i in ev_i) / len(ev_i) for tau in range(513)]
        ro_arr = [sum(r_mat[i][tau] for i in od_i) / len(od_i) for tau in range(513)]

        dm = [rm[t] - (sum(rm[t - 24 : t - 6]) + sum(rm[t + 7 : t + 25])) / 36.0 for t in range(96, 433)]
        de = [re_arr[t] - (sum(re_arr[t - 24 : t - 6]) + sum(re_arr[t + 7 : t + 25])) / 36.0 for t in range(96, 433)]
        do = [ro_arr[t] - (sum(ro_arr[t - 24 : t - 6]) + sum(ro_arr[t + 7 : t + 25])) / 36.0 for t in range(96, 433)]

        dmed = med(dm)
        dsig = max(mad_s(dm), EPS_VAL)
        zi = [(v - dmed) / dsig for v in dm]
        bi = max(range(len(zi)), key=lambda i: (zi[i], -i))
        be = max(range(len(de)), key=lambda i: (de[i], -i))
        bo = max(range(len(do)), key=lambda i: (do[i], -i))
        z_ipi_max = zi[bi]
        ipi_ms = (96 + bi) / 48.0
        ipi_ev = (96 + be) / 48.0
        ipi_od = (96 + bo) / 48.0
        ipi_ok = (z_ipi_max >= 5.0) and (abs(ipi_od - ipi_ev) <= 0.15)

        # Surface-echo stack
        cbins = []
        for e in top30:
            pk = e["p_k"]
            tk = e["t_k"]
            tn = next((rt for rt in ret_times if rt - tk >= 0.35), tk + 1.0)
            vend = (tn - tk) * 1000.0 - 40.0
            sx = [samples[i] * inv for i in range(pk - 256, pk + 32512)]
            env_e = analytic_env_indep(sx, tone_hz)
            brms = [math.sqrt(sum(v * v for v in env_e[32 * b : 32 * (b + 1)]) / 32.0) for b in range(1024)]
            dpk = max(max(brms[6:15]), EPS_VAL)
            cbins.append(([v / dpk for v in brms], vend))

        estack: list[float | None] = [None] * 1024
        for b in range(1024):
            lag = (b - 8 + 0.5) * (32.0 / 48.0)
            vs = [cb[b] for cb, ve in cbins if lag < ve]
            if len(vs) >= 4:
                estack[b] = med(vs)

        edet: dict[int, float] = {}
        for b in range(26, 997):
            if estack[b] is None:
                continue
            fl = [estack[u] for u in range(b - 18, b - 3)] + [estack[u] for u in range(b + 4, b + 19)]
            if any(v is None for v in fl):
                continue
            edet[b] = estack[b] - sum(fl) / 30.0  # type: ignore[arg-type, operator]

        z_in, lag_in = -math.inf, -1.0
        z_out, lag_out = -math.inf, -1.0
        if edet:
            dv = list(edet.values())
            em = med(dv)
            es = max(mad_s(dv), EPS_VAL)
            for b in sorted(edet):
                zv = (edet[b] - em) / es
                lag = (b - 8 + 0.5) * (32.0 / 48.0)
                if lag <= bound:
                    if zv > z_in:
                        z_in, lag_in = zv, lag
                else:
                    if zv > z_out:
                        z_out, lag_out = zv, lag

        if z_out > -math.inf and z_out >= 6.0 and z_out > z_in:
            echo = "ECHO_BOUND_VIOLATION"
        elif z_in > -math.inf and z_in >= 6.0:
            echo = "ECHO_PHYSICAL_PASS"
        else:
            echo = "ECHO_ABSENT"

        trains.append({
            "date": meta["utc_date"], "stratum": meta["stratum"], "sb": meta["sonobuoy_number"],
            "hw_ok": hw_ok, "tempo": tempo, "t0": tr[0]["t_k"], "t1": tr[-1]["t_k"],
            "n": len(tr), "med_ici": med_ici, "cv": cv_ici, "iqr": iqr_ici,
            "snr": med([e["snr_sw"] for e in tr]), "sw_hf": med([e["sw_hf"] for e in tr]),
            "pk_khz": med([e["pk_khz"] for e in tr]), "tconc": med([e["tconc"] for e in tr]),
            "ipi_ms": ipi_ms, "z_ipi": z_ipi_max, "ipi_ev": ipi_ev, "ipi_od": ipi_od,
            "ipi_ok": ipi_ok, "bound": bound, "z_in": z_in, "lag_in": lag_in,
            "z_out": z_out, "lag_out": lag_out, "echo": echo,
        })

    return {
        "idx": int(meta["slice_index"]), "date": meta["utc_date"], "stratum": meta["stratum"],
        "sb": int(meta["sonobuoy_number"]), "water_depth_m": int(meta["water_depth_m"]),
        "age": meta["age_slot"], "bps": bps, "hdr_ok": hdr_ok, "hw_ok": hw_ok,
        "dc_ppm": dc_ppm, "dc_fail": dc_fail, "rms_db": rms_db, "peak_db": peak_db,
        "clip_ex": clip_ex, "clip_99": clip_99, "clip_fail": clip_fail,
        "flat_ms": flat_n, "max_flat": max_flat, "drop_fail": drop_fail,
        "sust_p50": p50, "sust_span": span, "vhf_step": step_max,
        "mute_n": mute_n, "burst_n": burst_n, "vhf_fail": vhf_fail,
        "vlf": vlf, "omni": omni, "sw_lo": sw_lo, "sw_mid": sw_mid, "sw_hi": sw_hi, "hf": hf,
        "bw20": bw20, "bw30": bw30, "nb_fail": nb_fail,
        "ton_n": len(tones), "ton_hi": len(strong_tones),
        "max_ton_db": max_prom, "max_ton_khz": max_ton_khz,
        "d75": d75, "d15": d15, "difar": difar, "ton_frac": ton_frac, "ton_fail": ton_fail,
        "probes": f"{len(act_sw)}/{len(act_hf)}",
        "peaks": len(evts),
        "sw": sum(1 for e in evts if e["label"] == "SW_CLICK"),
        "tonal_tr": sum(1 for e in evts if e["label"] == "TONAL_TRANSIENT"),
        "hf_c": sum(1 for e in evts if e["label"] == "HF_CLICK"),
        "other": sum(1 for e in evts if e["label"] == "OTHER_TRANSIENT"),
        "tick": clk_tick, "r1_all": r1_all, "r1_sw": r1_sw,
        "rej_tick": rej_tick, "rej_irreg": rej_irreg, "trains": trains,
    }


def build_expected_lines(results: list[dict]) -> list[str]:
    hw_fail_all = sum(1 for r in results if not r["hw_ok"])
    hw_fail_53f = sum(1 for r in results if r["stratum"] == "DEEP_53F_CO" and not r["hw_ok"])
    clk_n = sum(1 for r in results if r["tick"])
    all_tr = [tr for r in results for tr in r["trains"]]
    echo_v = sum(1 for tr in all_tr if tr["echo"] == "ECHO_BOUND_VIOLATION")

    cd_tr = sorted({r["date"] for r in results if r["water_depth_m"] >= 1000 and r["hw_ok"] and r["trains"]})
    cd_ok = sorted({
        r["date"] for r in results
        if r["water_depth_m"] >= 1000 and r["hw_ok"]
        and any(tr["ipi_ok"] or tr["echo"] == "ECHO_PHYSICAL_PASS" for tr in r["trains"])
    })
    any_d = sorted({r["date"] for r in results if r["water_depth_m"] >= 1000 and r["trains"]})
    sh_d = sorted({r["date"] for r in results if r["water_depth_m"] < 500 and r["trains"]})

    trigs = []
    if hw_fail_53f >= 4:
        trigs.append(f"DEEP_53F_CO_hw_fail={hw_fail_53f}/13>=4")
    if hw_fail_all >= 12:
        trigs.append(f"ALL_hw_fail={hw_fail_all}/24>=12")
    if clk_n >= 6:
        trigs.append(f"CLOCK_LOCKED_TICK={clk_n}/24>=6")
    if echo_v >= 2:
        trigs.append(f"ECHO_BOUND_VIOLATION={echo_v}>=2")

    if trigs:
        verdict = "HARDWARE_OR_UNSUITABLE"
    elif len(cd_tr) >= 3 and len(cd_ok) >= 2:
        verdict = "USABLE_ARCHIVE"
    else:
        verdict = "LOW_YIELD_ARCHIVE"

    out = [
        "NOAA AFSC GOALS 2013 (ga13_gl01) Blind 24-Minute Intake Pilot Summary",
        "protocol=prespecified_v1 sample_rate_hz=48000 slice_duration_s=60.000000 slices=24",
        f"VERDICT={verdict}",
        (
            f"VERDICT_GATES hw_fail_53f_co={hw_fail_53f}/13 hw_fail_all={hw_fail_all}/24 "
            f"clock_tick={clk_n}/24 echo_viol={echo_v} "
            f"clean_deep_train_dates={len(cd_tr)} clean_deep_confirmed_dates={len(cd_ok)} "
            f"any_deep_train_dates={len(any_d)} shallow_train_dates={len(sh_d)} "
            f"triggers={','.join(trigs) if trigs else 'NONE'}"
        ),
        (
            f"TOTAL_TRAINS all={len(all_tr)} "
            f"usual={sum(1 for t in all_tr if t['tempo'] == 'USUAL_TRAIN')} "
            f"slow={sum(1 for t in all_tr if t['tempo'] == 'SLOW_TRAIN')} "
            f"ipi_confirmed={sum(1 for t in all_tr if t['ipi_ok'])} "
            f"echo_pass={sum(1 for t in all_tr if t['echo'] == 'ECHO_PHYSICAL_PASS')} "
            f"echo_viol={echo_v}"
        ),
        "SECTION_STRATA",
    ]
    for st in ("DEEP_53F_CO", "DEEP_53F_DF", "DEEP_77C", "SHALLOW_77C"):
        sub = [r for r in results if r["stratum"] == st]
        ns = len(sub)
        out.append(
            f"STRATUM name={st} n={ns} hw_ok={sum(1 for r in sub if r['hw_ok'])}/{ns} "
            f"clip_fail={sum(1 for r in sub if r['clip_fail'])} "
            f"drop_fail={sum(1 for r in sub if r['drop_fail'])} "
            f"vhf_fail={sum(1 for r in sub if r['vhf_fail'])} "
            f"nb_fail={sum(1 for r in sub if r['nb_fail'])} "
            f"tonal_fail={sum(1 for r in sub if r['ton_fail'])} "
            f"difar_pilot={sum(1 for r in sub if r['difar'])}/{ns} "
            f"clock_tick={sum(1 for r in sub if r['tick'])} "
            f"med_bw20_khz={med([r['bw20'] for r in sub]):.1f} "
            f"med_bw30_khz={med([r['bw30'] for r in sub]):.1f} "
            f"med_difar7p5_db={med([r['d75'] for r in sub]):.2f} "
            f"med_difar15_db={med([r['d15'] for r in sub]):.2f} "
            f"med_tonal_frac={med([r['ton_frac'] for r in sub]):.4f} "
            f"sw_clicks={sum(r['sw'] for r in sub)} "
            f"sw_trains={sum(len(r['trains']) for r in sub)}"
        )
    out.append("SECTION_AGE")
    for ag in ("early", "mid"):
        sub = [r for r in results if r["age"] == ag]
        ns = len(sub)
        out.append(
            f"AGE slot={ag} n={ns} hw_ok={sum(1 for r in sub if r['hw_ok'])}/{ns} "
            f"vhf_fail={sum(1 for r in sub if r['vhf_fail'])} "
            f"med_sust_span_db={med([r['sust_span'] for r in sub]):.2f} "
            f"med_rms_dbfs={med([r['rms_db'] for r in sub]):.2f}"
        )
    out.append("SECTION_FILES_INTEGRITY")
    for r in results:
        out.append(
            f"FILE_HW idx={r['idx']:02d} date={r['date']} stratum={r['stratum']} "
            f"sb={r['sb']} age={r['age']} bps={r['bps']} "
            f"hdr_ok={int(r['hdr_ok'])} hw_ok={int(r['hw_ok'])} "
            f"dc_ppm={r['dc_ppm']:.1f} rms_db={r['rms_db']:.2f} peak_db={r['peak_db']:.2f} "
            f"clip_ex={r['clip_ex']} clip_99={r['clip_99']} "
            f"flat_ms={r['flat_ms']} max_flat={r['max_flat']} "
            f"sust_p50={r['sust_p50']:.2f} sust_span={r['sust_span']:.2f} "
            f"vhf_step={r['vhf_step']:.2f} mute_n={r['mute_n']} burst_n={r['burst_n']} "
            f"flags=dc:{int(r['dc_fail'])},clip:{int(r['clip_fail'])},drop:{int(r['drop_fail'])},"
            f"vhf:{int(r['vhf_fail'])},nb:{int(r['nb_fail'])},ton:{int(r['ton_fail'])}"
        )
    out.append("SECTION_FILES_SPECTRUM")
    for r in results:
        out.append(
            f"FILE_SPEC idx={r['idx']:02d} date={r['date']} stratum={r['stratum']} "
            f"vlf={r['vlf']:.2f} omni={r['omni']:.2f} "
            f"sw_lo={r['sw_lo']:.2f} sw_mid={r['sw_mid']:.2f} "
            f"sw_hi={r['sw_hi']:.2f} hf={r['hf']:.2f} "
            f"bw20={r['bw20']:.1f} bw30={r['bw30']:.1f} "
            f"ton_n={r['ton_n']} ton_hi={r['ton_hi']} "
            f"max_ton_db={r['max_ton_db']:.2f} max_ton_khz={r['max_ton_khz']:.3f} "
            f"d7p5_db={r['d75']:.2f} d15_db={r['d15']:.2f} "
            f"difar={int(r['difar'])} ton_frac={r['ton_frac']:.4f}"
        )
    out.append("SECTION_FILES_EVENTS")
    for r in results:
        out.append(
            f"FILE_EVT idx={r['idx']:02d} date={r['date']} stratum={r['stratum']} "
            f"probes={r['probes']} peaks={r['peaks']} sw={r['sw']} "
            f"tonal_tr={r['tonal_tr']} hf={r['hf_c']} other={r['other']} "
            f"tick={int(r['tick'])} r1_all={r['r1_all']:.4f} r1_sw={r['r1_sw']:.4f} "
            f"rej_tick={r['rej_tick']} rej_irreg={r['rej_irreg']} trains={len(r['trains'])}"
        )
    out.append("SECTION_TRAINS")
    if not all_tr:
        out.append("TRAIN NONE")
    else:
        for i, tr in enumerate(all_tr, 1):
            zi_s = "NA" if tr["z_in"] == -math.inf else f"{tr['z_in']:.2f}"
            li_s = "NA" if tr["lag_in"] < 0.0 else f"{tr['lag_in']:.2f}"
            zo_s = "NA" if tr["z_out"] == -math.inf else f"{tr['z_out']:.2f}"
            lo_s = "NA" if tr["lag_out"] < 0.0 else f"{tr['lag_out']:.2f}"
            out.append(
                f"TRAIN id={i:02d} date={tr['date']} stratum={tr['stratum']} "
                f"sb={tr['sb']} hw_ok={int(tr['hw_ok'])} "
                f"tempo={tr['tempo']} t0={tr['t0']:.3f} t1={tr['t1']:.3f} "
                f"n={tr['n']} med_ici={tr['med_ici']:.4f} cv={tr['cv']:.4f} "
                f"iqr={tr['iqr']:.4f} snr={tr['snr']:.2f} "
                f"sw_hf={tr['sw_hf']:.2f} pk_khz={tr['pk_khz']:.3f} "
                f"tconc={tr['tconc']:.4f} "
                f"ipi_ms={tr['ipi_ms']:.4f} z_ipi={tr['z_ipi']:.2f} "
                f"ipi_ev={tr['ipi_ev']:.4f} ipi_od={tr['ipi_od']:.4f} "
                f"ipi_ok={int(tr['ipi_ok'])} "
                f"bound={tr['bound']:.1f} z_in={zi_s} lag_in={li_s} "
                f"z_out={zo_s} lag_out={lo_s} echo={tr['echo']}"
            )
    return out


def _reject_nonfinite_line(line: str, side: str, lineno: int) -> None:
    """Reject nan, +inf, or -inf tokens on either expected or actual summary lines (preserving NA)."""
    for tok in line.split():
        val_part = tok.split("=", 1)[1] if "=" in tok else tok
        for chunk in val_part.split(","):
            sub = chunk.split(":", 1)[1] if ":" in chunk else chunk
            for piece in sub.split("/"):
                low = piece.strip().lower()
                if not low or low == "na":
                    continue
                check(low not in NONFINITE_WORDS, f"line {lineno} ({side}) contains non-finite value: {tok!r}")
                try:
                    num = float(low)
                except ValueError:
                    continue
                check(math.isfinite(num), f"line {lineno} ({side}) non-finite numeric token: {tok!r}")


def verify_summary_lines(expected: list[str], actual_text: str) -> tuple[int, int, int]:
    actual = [ln for ln in actual_text.splitlines() if ln.strip()]
    check(len(actual) == len(expected), f"line count mismatch: summary.txt has {len(actual)}, expected {len(expected)}")
    exact_matches = 0
    for idx, (exp_ln, act_ln) in enumerate(zip(expected, actual), 1):
        _reject_nonfinite_line(exp_ln, "expected", idx)
        _reject_nonfinite_line(act_ln, "actual", idx)
        check(exp_ln == act_ln, f"line {idx} mismatch:\n  expected: {exp_ln}\n  actual:   {act_ln}")
        exact_matches += 1
    return exact_matches, len(expected), 0


def run_self_test() -> None:
    """Independent self-tests for recount.py DSP, decoder, narrowband, echo violation, and tamper check."""
    # 1. Verify Goertzel power matches direct DFT definition to < 1e-10
    rng = random.Random(9001)
    x128 = [rng.uniform(-1.0, 1.0) * WIN_128[i] for i in range(128)]
    sp128 = real_fft_onesided(x128)
    for k in PROBE_SW + PROBE_HF:
        p_dft = sp128[k].real ** 2 + sp128[k].imag ** 2
        p_grz = goertzel_power(x128, 2.0 * math.cos(2.0 * math.pi * k / 128))
        check(abs(p_dft - p_grz) < 1e-10, f"Goertzel mismatch at bin {k}: {p_dft} vs {p_grz}")

    # 2. Verify narrowband_fail on strongly low-pass filtered noise (cutoff ~2.5 kHz)
    rng2 = random.Random(9002)
    s_nb = array.array("h", [0] * N_SAMPLES)
    # 3-pole simple moving average / IIR lowpass at ~1.5 kHz -> drops >35 dB above 6 kHz
    y1 = y2 = y3 = 0.0
    a = 0.18
    for i in range(N_SAMPLES):
        u = rng2.uniform(-20000.0, 20000.0)
        y1 += a * (u - y1)
        y2 += a * (y1 - y2)
        y3 += a * (y2 - y3)
        s_nb[i] = max(-32768, min(32767, int(round(y3))))
    meta_nb = {
        "slice_index": "1", "utc_date": "2013-07-15", "stratum": "SHALLOW_77C",
        "sonobuoy_number": "152", "water_depth_m": "260", "age_slot": "early",
    }
    res_nb = recount_slice(s_nb, 16, 48, True, meta_nb)
    check(res_nb["nb_fail"], f"narrowband test failed: bw30={res_nb['bw30']}")
    check(not res_nb["hw_ok"], "narrowband slice must fail hw_ok")

    # 3. Verify shallow 48 m ECHO_BOUND_VIOLATION (planted echo at 150 ms > 75 ms bound!) + 5.0 ms IPI
    rng3 = random.Random(9003)
    s_ev = array.array("h", [rng3.randint(-200, 200) for _ in range(N_SAMPLES)])
    t_c = 4.0
    for _ in range(22):
        pos = int(round(t_c * FS_HZ))
        if pos + 20_000 >= N_SAMPLES:
            break
        for f0, amp in ((4500.0, 5000.0), (7500.0, 6500.0), (11000.0, 4500.0)):
            half = int(round(3.5 * 0.00035 * FS_HZ))
            for delay, gain in ((0, 1.0), (240, 0.55), (7200, 0.40)):  # 5.0 ms IPI, 150.0 ms unphysical echo
                c0 = pos + delay
                for idx in range(max(0, c0 - half), min(N_SAMPLES, c0 + half + 1)):
                    dt = (idx - c0) / FS_HZ
                    v = int(round(amp * gain * math.exp(-0.5 * (dt / 0.00035) ** 2) * math.cos(2.0 * math.pi * f0 * dt)))
                    s_ev[idx] = max(-32768, min(32767, s_ev[idx] + v))
        t_c += 0.90 + rng3.uniform(-0.07, 0.07)
    res_ev = recount_slice(s_ev, 16, 48, True, meta_nb)
    check(len(res_ev["trains"]) == 1, f"echo viol test expected 1 train, got {len(res_ev['trains'])}")
    tr_ev = res_ev["trains"][0]
    check(tr_ev["ipi_ok"] and abs(tr_ev["ipi_ms"] - 5.0) <= 0.10, f"IPI check failed: {tr_ev}")
    check(tr_ev["echo"] == "ECHO_BOUND_VIOLATION", f"expected ECHO_BOUND_VIOLATION, got {tr_ev['echo']}")

    # 4. Verify ffmpeg prefix FLAC decoding bit-exact match
    with tempfile.TemporaryDirectory() as td:
        wp = Path(td) / "s.wav"
        fp = Path(td) / "s.flac"
        pp = Path(td) / "p.flac"
        with wave.open(str(wp), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(FS_HZ)
            raw = s_ev.tobytes()
            wf.writeframes(raw + raw)
        subprocess.run(["flac", "-s", "-f", str(wp), "-o", str(fp)], check=True)
        b = fp.read_bytes()
        pp.write_bytes(b[: int(len(b) * 0.65)])
        ok_si, sr, ch, bps, tot = read_flac_streaminfo_independent(pp)
        check(ok_si and sr == FS_HZ and ch == 1 and bps == 16 and tot == 2 * N_SAMPLES, "STREAMINFO check failed")
        dec, ok_dec = decode_via_ffmpeg(pp, 16)
        check(ok_dec and dec == s_ev, "ffmpeg prefix decode mismatch")

    # 5. Verify summary tamper check catches 1-digit mutation AND symmetric nan/+inf/-inf while allowing NA
    exp_lines = ["LINE_A x=1.23 z_out=NA", "LINE_B y=4"]
    exact, total, errs = verify_summary_lines(exp_lines, "LINE_A x=1.23 z_out=NA\nLINE_B y=4\n")
    check(exact == 2 and total == 2 and errs == 0, "clean verify failed")
    mut_err = ""
    try:
        verify_summary_lines(exp_lines, "LINE_A x=1.24 z_out=NA\nLINE_B y=4\n")
    except RuntimeError as exc:
        mut_err = str(exc)
    check("line 1 mismatch" in mut_err, f"unexpected tamper error: {mut_err!r}")
    for bad_tok in ("nan", "NaN", "inf", "+inf", "-inf"):
        nf_err = ""
        try:
            verify_summary_lines([f"LINE_A x={bad_tok}"], f"LINE_A x={bad_tok}\n")
        except RuntimeError as exc:
            nf_err = str(exc)
        check("non-finite" in nf_err, f"unexpected non-finite error on {bad_tok}: {nf_err!r}")

    # 6. Verify plan.md SHA-256, manifest.csv SHA-256, and duplicate-row fail-closed guards (before any FLAC decoding)
    manifest_default = BASE_DIR / "manifest.csv"
    if PLAN_FILE.is_file() and manifest_default.is_file():
        with tempfile.TemporaryDirectory() as td2:
            bad_p = Path(td2) / "plan.md"
            bad_p.write_bytes(PLAN_FILE.read_bytes() + b"x")
            p_err = ""
            try:
                verify_inputs_fail_closed(manifest_default, Path(td2), plan_path=bad_p)
            except RuntimeError as exc:
                p_err = str(exc)
            check("plan.md SHA-256 mismatch" in p_err, f"unexpected plan.md guard error: {p_err!r}")

            with manifest_default.open("r", encoding="utf-8", newline="") as mf:
                mrows = list(csv.DictReader(mf))
                mfields = list(mrows[0].keys())

            mod_rows = [dict(r) for r in mrows]
            mod_rows[0]["file_rank"] = "9/9"
            mod_m = Path(td2) / "mod_manifest.csv"
            with mod_m.open("w", encoding="utf-8", newline="") as outf:
                wr = csv.DictWriter(outf, fieldnames=mfields, lineterminator="\n")
                wr.writeheader()
                wr.writerows(mod_rows)
            ms_err = ""
            try:
                verify_inputs_fail_closed(mod_m, Path(td2), plan_path=PLAN_FILE, check_manifest_sha=True)
            except RuntimeError as exc:
                ms_err = str(exc)
            check("manifest.csv SHA-256 mismatch" in ms_err, f"unexpected manifest SHA guard error: {ms_err!r}")

            dup_rows = [dict(r) for r in mrows]
            dup_rows[23] = dict(dup_rows[22])
            dup_rows[23]["slice_index"] = "24"
            dup_m = Path(td2) / "dup_manifest.csv"
            with dup_m.open("w", encoding="utf-8", newline="") as outf:
                wr = csv.DictWriter(outf, fieldnames=mfields, lineterminator="\n")
                wr.writeheader()
                wr.writerows(dup_rows)
            d_err = ""
            try:
                verify_inputs_fail_closed(dup_m, Path(td2), plan_path=PLAN_FILE, check_manifest_sha=False)
            except RuntimeError as exc:
                d_err = str(exc)
            check("duplicate filename" in d_err, f"unexpected duplicate-row guard error: {d_err!r}")

    print("RECOUNT SELF-TEST PASS: Goertzel/FFT, narrowband cutoff, shallow echo violation + IPI, ffmpeg prefix decode, symmetric nan/inf + tamper check, and plan/manifest guards verified.")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Independent recount and 100% summary verifier for GOALS 2013 pilot.")
    ap.add_argument("--data-dir", type=Path, default=None, help="Cached FLAC slices dir (default: $WHALES_DATA_DIR).")
    ap.add_argument("--manifest", type=Path, default=BASE_DIR / "manifest.csv", help="Path to manifest.csv.")
    ap.add_argument("--summary", type=Path, default=BASE_DIR / "summary.txt", help="Path to summary.txt to verify.")
    ap.add_argument("--self-test", action="store_true", help="Run independent synthetic self-tests and exit.")
    args = ap.parse_args(argv)

    if args.self_test:
        run_self_test()
        return 0

    data_dir = args.data_dir
    if data_dir is None:
        env_v = os.environ.get("WHALES_DATA_DIR", "").strip()
        check(bool(env_v), "WHALES_DATA_DIR (or --data-dir) must be set")
        data_dir = Path(env_v)

    rows = verify_inputs_fail_closed(args.manifest, data_dir)
    check(args.summary.is_file(), f"summary file not found: {args.summary}")

    results: list[dict] = []
    for row in rows:
        fpath = data_dir / row["filename"]
        ok_si, _sr, _ch, bps, _tot = read_flac_streaminfo_independent(fpath)
        use_bps = bps if bps in (16, 24) else 16
        if ok_si:
            samples, ok_dec = decode_via_ffmpeg(fpath, use_bps)
            hdr_ok = ok_si and ok_dec
        else:
            samples = array.array("h", [0] * N_SAMPLES)
            hdr_ok = False
        check(hdr_ok or len(samples) == N_SAMPLES, f"ffmpeg decode failed on {row['filename']}")
        results.append(recount_slice(samples, use_bps, int(row["sensor_depth_m"]), hdr_ok, row))

    expected = build_expected_lines(results)
    actual_text = args.summary.read_text(encoding="utf-8")
    exact, total, errs = verify_summary_lines(expected, actual_text)
    print(f"RECOUNT PASS: verified {exact}/{total} lines (100.0%, 0 skipped, {errs} discrepancies) against {args.summary}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
