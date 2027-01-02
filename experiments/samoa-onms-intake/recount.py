#!/usr/bin/env python3
"""Independent verification recount for NOAA ONMS American Samoa (onms/audio/as01).

Zero shared project imports (Python 3.11+ standard library only) plus the `ffmpeg`
CLI decoder, combined 4th-order DF2T bandpass filtering, decimation-in-frequency
(Gentleman-Sande) radix-2 FFT, linear flatline scanning, bisect-based non-maximum
suppression, and 100% line-by-line verification of summary.txt with symmetric
NaN/inf rejection on both sides, implementing the frozen plan.md rules.
Zero `assert` statements: every check raises `RuntimeError` even under `-O`.
"""

from __future__ import annotations

import argparse
import array
import bisect
import csv
import hashlib
import math
import os
import pathlib
import re
import statistics
import struct
import subprocess
import sys
import tempfile
import wave

HERE = pathlib.Path(__file__).resolve().parent
DEFAULT_PLAN = HERE / "plan.md"
DEFAULT_MANIFEST = HERE / "manifest.csv"
DEFAULT_SUMMARY = HERE / "summary.txt"

PINNED_PLAN_SHA256 = "7f13909365402e496f81fd2ba10ee4fe76b10815092c7fef6c3cbbe68d3960b0"
PINNED_MANIFEST_SHA256 = "037c5929ef9878ad4e824b4fdb05828dad751abf7f1a2d77dde9c284bf263411"

N_FILES = 24
PREFIX_SIZE = 10_485_760
SR = 48_000
N_SAMPLES = 2_880_000
SENS_DB = 176.1
URL_PREFIX = "https://storage.googleapis.com/noaa-passive-bioacoustic/"
RANGE_SPEC = "bytes=0-10485759"

NON_FINITE_TOKENS = frozenset(
    {"nan", "+nan", "-nan", "inf", "+inf", "-inf", "infinity", "+infinity", "-infinity"}
)


def _sumprod(a, b) -> float:
    return math.sumprod(a, b) if hasattr(math, "sumprod") else sum(x * y for x, y in zip(a, b))


def _digest_bytes(blob: bytes) -> str:
    return hashlib.sha256(blob).hexdigest()


def _digest_path(path: pathlib.Path) -> tuple[int, str]:
    hasher = hashlib.sha256()
    nbytes = 0
    with path.open("rb") as f:
        while True:
            buf = f.read(524_288)
            if not buf:
                break
            nbytes += len(buf)
            hasher.update(buf)
    return nbytes, hasher.hexdigest()


def _extract_plan_rows(text: str) -> list[dict[str, str]]:
    pat = re.compile(
        r"^\|\s*(\d{2})\s*\|\s*([^|]+?)\s*\|\s*(\d{4}-\d{2}-\d{2})\s*\|\s*(\d{2}:\d{2}:\d{2})\s*"
        r"\|\s*(\d)\s*\|\s*([^|]+?\.flac)\s*\|\s*(onms/audio/as01/[^|]+?\.flac)\s*\|\s*(\d+)\s*"
        r"\|\s*([^|]+?)\s*\|\s*(\d+)\s*\|\s*(bytes=0-10485759)\s*\|\s*([^|]+?)\s*\|$"
    )
    cols = (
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
    out = []
    for line in text.splitlines():
        match = pat.match(line)
        if match:
            out.append(dict(zip(cols, match.groups())))
    if len(out) != N_FILES:
        raise RuntimeError(f"Expected {N_FILES} rows in plan.md, parsed {len(out)}")
    return out


def gate_all_inputs(
    plan_path: pathlib.Path,
    manifest_path: pathlib.Path,
    cache_dir: pathlib.Path,
    exp_plan_sha: str,
    exp_manifest_sha: str,
) -> list[dict[str, str]]:
    if not plan_path.is_file():
        raise RuntimeError("plan.md file not found")
    p_raw = plan_path.read_bytes()
    p_sha = _digest_bytes(p_raw)
    if p_sha != exp_plan_sha:
        raise RuntimeError(f"plan.md SHA-256 mismatch: expected {exp_plan_sha}, got {p_sha}")
    plan_rows = _extract_plan_rows(p_raw.decode("utf-8"))

    if not manifest_path.is_file():
        raise RuntimeError("manifest.csv file not found")
    m_raw = manifest_path.read_bytes()
    if b"\r" in m_raw:
        raise RuntimeError("manifest.csv must use Unix LF only (CR detected)")
    m_sha = _digest_bytes(m_raw)
    if m_sha != exp_manifest_sha:
        raise RuntimeError(f"manifest.csv SHA-256 mismatch: expected {exp_manifest_sha}, got {m_sha}")

    m_rows = list(csv.DictReader(m_raw.decode("utf-8").splitlines()))
    if len(m_rows) != N_FILES:
        raise RuntimeError(f"manifest.csv must have {N_FILES} rows, found {len(m_rows)}")

    names: set[str] = set()
    dates: set[str] = set()
    objs: set[str] = set()
    for prow, mrow in zip(plan_rows, m_rows):
        fn = mrow.get("local_filename", "")
        dt = mrow.get("utc_date", "")
        ob = mrow.get("gcs_object", "")
        if fn in names:
            raise RuntimeError(f"Duplicate local_filename: {fn}")
        if dt in dates:
            raise RuntimeError(f"Duplicate utc_date: {dt}")
        if ob in objs:
            raise RuntimeError(f"Duplicate gcs_object: {ob}")
        names.add(fn)
        dates.add(dt)
        objs.add(ob)

        for key in prow:
            if mrow.get(key) != prow[key]:
                raise RuntimeError(
                    f"Binding mismatch between plan.md and manifest.csv on {prow['idx']} ({key})"
                )
        if mrow.get("url") != URL_PREFIX + ob:
            raise RuntimeError(f"Unexpected URL in manifest.csv row {prow['idx']}")
        if mrow.get("byte_range") != RANGE_SPEC:
            raise RuntimeError(f"Unexpected byte_range in manifest.csv row {prow['idx']}")
        if mrow.get("prefix_bytes") != str(PREFIX_SIZE):
            raise RuntimeError(f"Unexpected prefix_bytes in manifest.csv row {prow['idx']}")

    if not cache_dir.is_dir():
        raise RuntimeError("Cache directory not found")

    for mrow in m_rows:
        fn = mrow["local_filename"]
        fp = cache_dir / fn
        if not fp.is_file():
            raise RuntimeError(f"Cached FLAC prefix missing: {fn}")
        sz, sha = _digest_path(fp)
        if sz != PREFIX_SIZE:
            raise RuntimeError(f"Cached file size mismatch for {fn}: {sz} != {PREFIX_SIZE}")
        if sha != mrow["prefix_sha256"]:
            raise RuntimeError(f"Cached file SHA-256 mismatch for {fn}: {sha}")

    return m_rows


def read_streaminfo_struct(path: pathlib.Path) -> tuple[bool, int]:
    with path.open("rb") as f:
        hdr = f.read(42)
    if len(hdr) != 42 or hdr[:4] != b"fLaC":
        raise RuntimeError(f"Bad FLAC magic in {path.name}")
    b0, b1, b2, b3 = struct.unpack(">BBBB", hdr[4:8])
    btype = b0 & 0x7F
    blen = (b1 << 16) | (b2 << 8) | b3
    if btype != 0 or blen != 34:
        raise RuntimeError(f"Bad STREAMINFO header in {path.name}: type={btype} len={blen}")
    # Bytes 18..25 of file (offset 10..17 inside STREAMINFO) hold 64-bit packed fields
    (packed,) = struct.unpack(">Q", hdr[18:26])
    sr = (packed >> 44) & 0xFFFFF
    ch = ((packed >> 41) & 0x07) + 1
    bps = ((packed >> 36) & 0x1F) + 1
    tot = packed & 0xFFFFFFFFF
    ok = (sr == SR) and (ch == 1) and (bps == 16) and (tot >= N_SAMPLES)
    return ok, tot


def decode_via_ffmpeg(path: pathlib.Path, n_samples: int = N_SAMPLES) -> array.array:
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-i",
        str(path),
        "-af",
        f"atrim=start_sample=0:end_sample={n_samples}",
        "-f",
        "s16le",
        "-acodec",
        "pcm_s16le",
        "pipe:1",
    ]
    res = subprocess.run(cmd, capture_output=True, check=False)
    if res.returncode != 0:
        msg = res.stderr.decode("utf-8", errors="replace").strip()
        raise RuntimeError(f"ffmpeg decode failed for {path.name} (rc={res.returncode}): {msg}")
    want = n_samples * 2
    if len(res.stdout) != want:
        raise RuntimeError(
            f"ffmpeg decoded byte count mismatch for {path.name}: got {len(res.stdout)}, want {want}"
        )
    out = array.array("h")
    out.frombytes(res.stdout)
    if sys.byteorder != "little":
        out.byteswap()
    return out


def fft_dif_radix2(data: list[complex]) -> list[complex]:
    """Iterative decimation-in-frequency (Gentleman-Sande) radix-2 FFT."""
    n = len(data)
    step = n
    while step >= 2:
        half = step >> 1
        ang = -2.0 * math.pi / step
        twiddles = [complex(math.cos(ang * k), math.sin(ang * k)) for k in range(half)]
        for base in range(0, n, step):
            for k in range(half):
                u = data[base + k]
                v = data[base + k + half]
                data[base + k] = u + v
                data[base + k + half] = (u - v) * twiddles[k]
        step = half
    # Bit-reversal permutation at end
    j = 0
    for i in range(1, n):
        bit = n >> 1
        while j & bit:
            j ^= bit
            bit >>= 1
        j ^= bit
        if i < j:
            data[i], data[j] = data[j], data[i]
    return data


def _combined_4th_order_bp() -> tuple[tuple[float, ...], tuple[float, ...]]:
    rt2 = math.sqrt(2.0)
    kh = math.tan(math.pi * 3750.0 / SR)
    nh = 1.0 / (1.0 + rt2 * kh + kh * kh)
    bh = (nh, -2.0 * nh, nh)
    ah = (1.0, 2.0 * (kh * kh - 1.0) * nh, (1.0 - rt2 * kh + kh * kh) * nh)

    kl = math.tan(math.pi * 12000.0 / SR)
    nl = 1.0 / (1.0 + rt2 * kl + kl * kl)
    bl = (kl * kl * nl, 2.0 * kl * kl * nl, kl * kl * nl)
    al = (1.0, 2.0 * (kl * kl - 1.0) * nl, (1.0 - rt2 * kl + kl * kl) * nl)

    b = [0.0] * 5
    a = [0.0] * 5
    for i in range(3):
        for j in range(3):
            b[i + j] += bh[i] * bl[j]
            a[i + j] += ah[i] * al[j]
    return tuple(b), tuple(a)


BP_B, BP_A = _combined_4th_order_bp()
WIN_4096 = [0.5 * (1.0 - math.cos(2.0 * math.pi * i / 4096)) for i in range(4096)]
WIN_256 = [0.5 * (1.0 - math.cos(2.0 * math.pi * i / 256)) for i in range(256)]


def flatlines_linear(samples: array.array, min_len: int = 48) -> tuple[int, int, int]:
    """Independent run-length flatline scanner."""
    n = len(samples)
    if n < min_len:
        return 0, 0, 0
    runs = 0
    tot = 0
    mx = 0
    prev = samples[0]
    run_len = 1
    for val in samples[1:]:
        if val == prev:
            run_len += 1
        else:
            if run_len >= min_len:
                runs += 1
                tot += run_len
                if run_len > mx:
                    mx = run_len
            prev = val
            run_len = 1
    if run_len >= min_len:
        runs += 1
        tot += run_len
        if run_len > mx:
            mx = run_len
    return runs, tot, mx


def welch_independent(samples: array.array) -> dict[str, float | int | bool]:
    m_len = 4096
    l_cnt = 120
    step = 24_000
    df = SR / float(m_len)
    w_sum2 = _sumprod(WIN_4096, WIN_4096)
    inv = 1.0 / 32768.0
    psd = [0.0] * (m_len // 2 + 1)

    for idx in range(l_cnt):
        off = idx * step
        chunk = samples[off : off + m_len]
        mu = (sum(chunk) * inv) / m_len
        vec = [complex((chunk[i] * inv - mu) * WIN_4096[i], 0.0) for i in range(m_len)]
        fft_dif_radix2(vec)
        for k in range(m_len // 2 + 1):
            c = vec[k]
            wgt = 1.0 if (k == 0 or k == m_len // 2) else 2.0
            psd[k] += wgt * (c.real * c.real + c.imag * c.imag)

    norm = 1.0 / (l_cnt * w_sum2 * SR)
    for k in range(len(psd)):
        psd[k] *= norm

    def band_db(k0: int, k1: int) -> float:
        e = sum(psd[k0 : k1 + 1]) * df
        return 10.0 * math.log10(e if e > 1e-24 else 1e-24)

    def mpsd_db(k0: int, k1: int) -> float:
        mp = sum(psd[k0 : k1 + 1]) / (k1 - k0 + 1)
        return 10.0 * math.log10(mp if mp > 1e-24 else 1e-24)

    s_db = [10.0 * math.log10(p if p > 1e-24 else 1e-24) for p in psd]
    max_prom = -1e9
    peaks_nb: list[tuple[float, int]] = []
    for k in range(17, 2006):
        ring = s_db[k - 16 : k - 4] + s_db[k + 5 : k + 17]
        med_bg = statistics.median(ring)
        prom = s_db[k] - med_bg
        if prom > max_prom:
            max_prom = prom
        if s_db[k] >= s_db[k - 1] and s_db[k] > s_db[k + 1] and prom >= 12.0:
            peaks_nb.append((prom, k))

    peaks_nb.sort(key=lambda t: (-t[0], t[1]))
    kept: list[int] = []
    for _, k in peaks_nb:
        if all(abs(k - prev_k) >= 5 for prev_k in kept):
            kept.append(k)

    dip = mpsd_db(210, 319) - 0.5 * (mpsd_db(154, 209) + mpsd_db(320, 375))
    return {
        "band_sub20_dbfs": band_db(1, 1),
        "band_low_dbfs": band_db(5, 170),
        "band_notch_dbfs": band_db(210, 319),
        "band_whale_dbfs": band_db(320, 1023),
        "band_high_dbfs": band_db(1024, 2048),
        "notch_dip_db": dip,
        "nb_line_count": len(kept),
        "nb_max_prom_db": max_prom,
        "nb_flag": len(kept) >= 5,
    }


def filter_and_pick_df2t(samples: array.array) -> tuple[array.array, float, list[tuple[int, float, float]]]:
    n = len(samples)
    y = array.array("d", [0.0] * n)
    b0, b1, b2, b3, b4 = BP_B
    _, a1, a2, a3, a4 = BP_A
    z1 = z2 = z3 = z4 = 0.0
    inv = 1.0 / 32768.0

    n_blk = n // 48
    rms_1ms = [0.0] * n_blk
    max_1ms = [0.0] * n_blk
    s2 = 0.0
    s4 = 0.0
    bi = 0
    rem = 48
    bs2 = 0.0
    bmx = 0.0

    for i, raw in enumerate(samples):
        x = raw * inv
        o = b0 * x + z1
        z1 = b1 * x - a1 * o + z2
        z2 = b2 * x - a2 * o + z3
        z3 = b3 * x - a3 * o + z4
        z4 = b4 * x - a4 * o
        y[i] = o
        o2 = o * o
        ao = o if o >= 0.0 else -o
        if i >= 480:
            s2 += o2
            s4 += o2 * o2
        bs2 += o2
        if ao > bmx:
            bmx = ao
        rem -= 1
        if rem == 0:
            rms_1ms[bi] = math.sqrt(bs2 / 48.0)
            max_1ms[bi] = bmx
            bi += 1
            rem = 48
            bs2 = 0.0
            bmx = 0.0

    neff = n - 480
    m2 = s2 / neff
    m4 = s4 / neff
    kurt = (m4 / (m2 * m2) - 3.0) if m2 > 0.0 else 0.0

    n_secs = n // SR
    floors = [0.0] * n_secs
    for s in range(n_secs):
        lo = s * 1000 + (10 if s == 0 else 0)
        hi = (s + 1) * 1000
        floors[s] = statistics.median(rms_1ms[lo:hi])

    limit = min(n - 2892, 2_877_000)
    raw_cands: list[tuple[float, int, float]] = []
    for b in range(10, (limit // 48) + 1):
        fl = floors[b // 1000]
        if fl <= 0.0:
            continue
        thr = 10.0 * fl
        if max_1ms[b] < thr:
            continue
        st = max(480, b * 48)
        en = min(limit, (b + 1) * 48)
        for idx in range(st, en):
            av = abs(y[idx])
            if av >= thr and av >= abs(y[idx - 1]) and av > abs(y[idx + 1]):
                raw_cands.append((av, idx, av / fl))

    # Independent bisect-based NMS
    raw_cands.sort(key=lambda t: (-t[0], t[1]))
    kept_idx: list[int] = []
    kept_full: list[tuple[int, float, float]] = []
    for amp, idx, snr in raw_cands:
        pos = bisect.bisect_left(kept_idx, idx)
        too_close = False
        if pos > 0 and idx - kept_idx[pos - 1] < 1200:
            too_close = True
        if pos < len(kept_idx) and kept_idx[pos] - idx < 1200:
            too_close = True
        if not too_close:
            kept_idx.insert(pos, idx)
            kept_full.append((idx, amp, snr))

    kept_full.sort(key=lambda t: t[0])
    return y, kurt, kept_full


def find_ticks_independent(
    peaks: list[tuple[int, float, float]],
) -> tuple[bool, int, float | None, float | None, set[int]]:
    if len(peaks) < 10:
        return False, 0, None, None, set()
    top = sorted(peaks, key=lambda t: (-t[1], t[0]))[:120]
    top.sort(key=lambda t: t[0])
    ts = [t[0] / float(SR) for t in top]
    ps = [t[0] for t in top]
    nt = len(ts)

    bins = [0] * 2502
    for i in range(nt):
        for j in range(i + 1, nt):
            dt = ts[j] - ts[i]
            if dt >= 5.0:
                break
            if dt >= 0.050:
                bins[int(dt / 0.002)] += 1

    cand_scores = [(bins[b - 1] + bins[b] + bins[b + 1], b) for b in range(25, 2500) if bins[b - 1] + bins[b] + bins[b + 1] > 0]
    if not cand_scores:
        return False, 0, None, None, set()
    cand_scores.sort(key=lambda t: (-t[0], t[1]))
    chosen_bins: list[int] = []
    for _, b in cand_scores:
        if all(abs(b - prev_b) >= 5 for prev_b in chosen_bins):
            chosen_bins.append(b)
            if len(chosen_bins) == 5:
                break

    best_tuple = None
    best_data = None
    for b in chosen_bins:
        tc = (b + 0.5) * 0.002
        tol = max(0.002, 0.005 * tc)
        for s in range(nt):
            seq = [s]
            cur = s
            while True:
                t0 = ts[cur]
                nxt = -1
                min_err = tol + 1.0
                k = bisect.bisect_left(ts, t0 + tc - tol, cur + 1)
                while k < nt and ts[k] <= t0 + tc + tol:
                    err = abs((ts[k] - t0) - tc)
                    if err <= tol and err < min_err:
                        min_err = err
                        nxt = k
                    k += 1
                if nxt == -1:
                    break
                seq.append(nxt)
                cur = nxt
            m = len(seq)
            if m < 2:
                continue
            gaps = [ts[seq[r + 1]] - ts[seq[r]] for r in range(m - 1)]
            mu = sum(gaps) / len(gaps)
            sd = statistics.pstdev(gaps)
            cv = sd / mu
            rank = (-m, cv, tc, s)
            if best_tuple is None or rank < best_tuple:
                best_tuple = rank
                best_data = (m, mu, cv, [ps[i] for i in seq])

    if best_data is None:
        return False, 0, None, None, set()
    m, per, cv, chain_ps = best_data
    flag = (m >= 10) and (cv < 0.01)
    return flag, m, per, cv, (set(chain_ps) if flag else set())


def score_slice_independent(
    samples: array.array,
    hdr_ok: bool,
    tot_samples: int,
    meta: dict[str, str],
) -> dict[str, object]:
    n = len(samples)
    if n != N_SAMPLES:
        raise RuntimeError(f"Expected {N_SAMPLES} samples, got {n}")
    inv = 1.0 / 32768.0
    dc_mu = (sum(samples) * inv) / n
    dc_flag = abs(dc_mu) > 0.01

    mean_sq = (_sumprod(samples, samples) * inv * inv) / n
    rms = math.sqrt(max(0.0, mean_sq - dc_mu * dc_mu))
    rms_dbfs = 20.0 * math.log10(rms if rms > 1e-12 else 1e-12)

    lo_s = min(samples)
    hi_s = max(samples)
    pk = max(-lo_s, hi_s) * inv
    peak_dbfs = 20.0 * math.log10(pk if pk > 1e-12 else 1e-12)

    clip_cnt = 0
    if lo_s <= -32767 or hi_s >= 32767:
        for val in samples:
            if val <= -32767 or val >= 32767:
                clip_cnt += 1
    clip_pct = 100.0 * clip_cnt / n
    clip_flag = clip_pct > 0.1

    fl_runs, fl_samples, fl_max = flatlines_linear(samples, 48)
    fl_flag = fl_runs > 0

    w = welch_independent(samples)
    y, kurt, peaks = filter_and_pick_df2t(samples)
    t_flag, t_n, t_per, t_cv, t_set = find_ticks_independent(peaks)

    n_glitch = 0
    n_low = 0
    n_high = 0
    w_clicks: list[tuple[int, float, float]] = []
    s_cands: list[tuple[int, float, float]] = []

    for p, amp, snr in peaks:
        if p in t_set:
            continue
        p_raw = p - 12
        best_r = -1.0
        for j in range(p - 12, p + 13):
            av = abs(samples[j] * inv - dc_mu)
            if av > best_r:
                best_r = av
                p_raw = j
        if best_r <= 0.0:
            n_glitch += 1
            continue
        cnt = sum(1 for j in range(p_raw - 4, p_raw + 5) if abs(samples[j] * inv - dc_mu) >= 0.25 * best_r)
        if cnt < 2:
            n_glitch += 1
            continue

        seg = samples[p - 64 : p + 192]
        mseg = (sum(seg) * inv) / 256.0
        v256 = [complex((seg[i] * inv - mseg) * WIN_256[i], 0.0) for i in range(256)]
        fft_dif_radix2(v256)
        e_lo = sum(v256[k].real * v256[k].real + v256[k].imag * v256[k].imag for k in range(3, 11))
        e_mi = sum(v256[k].real * v256[k].real + v256[k].imag * v256[k].imag for k in range(20, 65))
        e_hi = sum(v256[k].real * v256[k].real + v256[k].imag * v256[k].imag for k in range(65, 121))
        r_ml = 10.0 * math.log10((e_mi + 1e-24) / (e_lo + 1e-24))
        r_mh = 10.0 * math.log10((e_mi + 1e-24) / (e_hi + 1e-24))

        if r_ml >= 0.0 and r_mh >= 3.0:
            s_cands.append((p, amp, snr))
        if r_ml < 3.0:
            n_low += 1
        elif r_mh < 3.0:
            n_high += 1
        else:
            w_clicks.append((p, amp, snr))

    def best_train(cands, lo_ici, hi_ici, min_m):
        best_rk = None
        best_ob = None
        for tier in (10.0, 15.0, 20.0):
            sub = [c for c in cands if c[2] >= tier]
            if len(sub) < min_m:
                continue
            runs = []
            cur = []
            pdt = None
            for k in range(len(sub) - 1):
                dt = (sub[k + 1][0] - sub[k][0]) / float(SR)
                if lo_ici <= dt <= hi_ici:
                    if not cur:
                        cur = [sub[k], sub[k + 1]]
                        pdt = dt
                    elif max(dt, pdt) / min(dt, pdt) <= 1.60:
                        cur.append(sub[k + 1])
                        pdt = dt
                    else:
                        if len(cur) >= min_m:
                            runs.append(cur)
                        cur = [sub[k], sub[k + 1]]
                        pdt = dt
                else:
                    if len(cur) >= min_m:
                        runs.append(cur)
                    cur = []
                    pdt = None
            if len(cur) >= min_m:
                runs.append(cur)
            for run in runs:
                m = len(run)
                dts = [(run[r + 1][0] - run[r][0]) / float(SR) for r in range(m - 1)]
                med = statistics.median(dts)
                if not (lo_ici <= med <= hi_ici):
                    continue
                mu = sum(dts) / len(dts)
                cv = statistics.pstdev(dts) / mu
                if not (0.015 <= cv <= 0.25):
                    continue
                inb = sum(1 for d in dts if 0.75 * med <= d <= 1.25 * med) / len(dts)
                if inb < 0.75:
                    continue
                amps = sorted(c[1] for c in run)
                if amps[int(0.90 * (m - 1))] / amps[int(0.10 * (m - 1))] > 5.0:
                    continue
                rk = (-m, cv, -tier, run[0][0])
                if best_rk is None or rk < best_rk:
                    best_rk = rk
                    best_ob = (m, med, cv, run)
        return best_ob

    reg = best_train(w_clicks, 0.35, 2.50, 8)
    slw = best_train(s_cands, 2.50, 8.00, 5)

    if reg is not None:
        env_src = "train"
        env_clicks = reg[3]
    elif len(w_clicks) >= 8:
        env_src = "top_whale_clicks"
        env_clicks = sorted(w_clicks, key=lambda c: (-c[1], c[0]))[:30]
    else:
        env_src = "none"
        env_clicks = []

    if env_clicks:
        ebar = [0.0] * 2861
        for p, _, _ in env_clicks:
            base = p - 48
            evec = [0.0] * 2928
            for k in range(2928):
                # Direct 12-sample squared average (independent of sliding sum)
                s_idx = base + k
                acc = 0.0
                for j in range(12):
                    v = y[s_idx + j]
                    acc += v * v
                evec[k] = acc / 12.0
            kp = 36
            kv = evec[36]
            for k in range(37, 61):
                if evec[k] > kv:
                    kv = evec[k]
                    kp = k
            for tau in range(2861):
                ebar[tau] += evec[kp + tau] / kv
        nc = float(len(env_clicks))
        ebar = [v / nc for v in ebar]

        def win_peak(a: int, b: int) -> tuple[float, float, float]:
            bt = a
            bv = ebar[a]
            for t in range(a + 1, b + 1):
                if ebar[t] > bv:
                    bv = ebar[t]
                    bt = t
            med = statistics.median(ebar[a : b + 1])
            return bt / 48.0, bv, bv / (med if med > 1e-24 else 1e-24)

        ipi_ms, ipi_rat, ipi_prm = win_peak(96, 432)
        ea_ms, ea_rat, ea_prm = win_peak(433, 1421)
        ef_ms, ef_rat, ef_prm = win_peak(1440, 2856)
        ipi_ok = (2.1 <= ipi_ms <= 8.9) and (ipi_rat >= 0.08) and (ipi_prm >= 2.5)
    else:
        ipi_ms = ipi_rat = ipi_prm = ea_ms = ea_rat = ea_prm = ef_ms = ef_rat = ef_prm = None
        ipi_ok = False

    bw = float(w["band_whale_dbfs"])
    bh = float(w["band_high_dbfs"])
    imp_min = len(peaks)
    reef_masked = (imp_min >= 120) or (bw >= -65.0 and kurt >= 5.0 and bh >= bw - 6.0)
    fault = bool(clip_flag or fl_flag or dc_flag or t_flag or w["nb_flag"])

    return {
        "idx": meta["idx"],
        "deployment": meta["deployment"],
        "utc_date": meta["utc_date"],
        "utc_start": meta["utc_start"],
        "slot": int(meta["slot"]),
        "local_filename": meta["local_filename"],
        "header_ok": hdr_ok,
        "full_dur_s": tot_samples / float(SR),
        "dc_mu": dc_mu,
        "dc_flag": dc_flag,
        "rms_dbfs": rms_dbfs,
        "peak_dbfs": peak_dbfs,
        "clip_count": clip_cnt,
        "clip_pct": clip_pct,
        "clip_flag": clip_flag,
        "flatline_runs": fl_runs,
        "flatline_samples": fl_samples,
        "max_flatline_samples": fl_max,
        "flatline_flag": fl_flag,
        "band_sub20_dbfs": float(w["band_sub20_dbfs"]),
        "band_low_dbfs": float(w["band_low_dbfs"]),
        "band_notch_dbfs": float(w["band_notch_dbfs"]),
        "band_whale_dbfs": bw,
        "band_high_dbfs": bh,
        "notch_dip_db": float(w["notch_dip_db"]),
        "nb_line_count": int(w["nb_line_count"]),
        "nb_max_prom_db": float(w["nb_max_prom_db"]),
        "nb_flag": bool(w["nb_flag"]),
        "whale_band_kurtosis": kurt,
        "impulses_per_min": imp_min,
        "tick_flag": t_flag,
        "tick_chain_n": t_n,
        "tick_period_s": t_per,
        "tick_cv": t_cv,
        "n_glitch": n_glitch,
        "n_low_knock": n_low,
        "n_high_shrimp": n_high,
        "n_whale_spectral": len(w_clicks),
        "whale_train_found": reg is not None,
        "train_clicks": reg[0] if reg is not None else 0,
        "train_median_ici_s": reg[1] if reg is not None else None,
        "train_ici_cv": reg[2] if reg is not None else None,
        "slow_train_found": slw is not None,
        "envelope_source": env_src,
        "ipi_peak_ms": ipi_ms,
        "ipi_peak_ratio": ipi_rat,
        "ipi_prominence": ipi_prm,
        "ipi_consistent": ipi_ok,
        "echo_allowed_ms": ea_ms,
        "echo_allowed_ratio": ea_rat,
        "echo_allowed_prom": ea_prm,
        "echo_forbid_ms": ef_ms,
        "echo_forbid_ratio": ef_rat,
        "echo_forbid_prom": ef_prm,
        "reef_shrimp_masked": reef_masked,
        "integrity_fault": fault,
    }


def _check_not_non_finite_str(tok: str, label: str) -> None:
    low = tok.strip().lower()
    if low in NON_FINITE_TOKENS:
        raise RuntimeError(f"Non-finite token rejected for {label}: {tok!r}")


def compare_field(
    label: str,
    summary_tok: str,
    recomputed: object,
    kind: str,
    decimals: int = 0,
) -> None:
    """Strict symmetric field comparator.

    Bans NaN and +/-inf symmetrically on BOTH sides while preserving exact NA pairs.
    """
    _check_not_non_finite_str(summary_tok, f"summary[{label}]")
    if isinstance(recomputed, str):
        _check_not_non_finite_str(recomputed, f"recomputed[{label}]")
    elif isinstance(recomputed, float):
        if math.isnan(recomputed) or math.isinf(recomputed):
            raise RuntimeError(f"Non-finite recomputed float rejected for {label}: {recomputed!r}")

    s_is_na = summary_tok == "NA"
    r_is_na = (recomputed is None) or (recomputed == "NA")
    if s_is_na or r_is_na:
        if s_is_na and r_is_na:
            return
        raise RuntimeError(
            f"NA mismatch for {label}: summary={summary_tok!r}, recomputed={recomputed!r}"
        )

    if kind in ("str", "int"):
        exp = str(recomputed)
        if summary_tok != exp:
            raise RuntimeError(f"Mismatch for {label}: summary={summary_tok!r}, recomputed={exp!r}")
        return

    if kind == "float":
        if "e" in summary_tok.lower():
            raise RuntimeError(f"Disallowed scientific notation in summary for {label}: {summary_tok!r}")
        try:
            s_val = float(summary_tok)
        except ValueError as exc:
            raise RuntimeError(f"Unparseable float in summary for {label}: {summary_tok!r}") from exc
        if math.isnan(s_val) or math.isinf(s_val):
            raise RuntimeError(f"Non-finite parsed float in summary for {label}: {summary_tok!r}")
        r_val = float(recomputed)
        if math.isnan(r_val) or math.isinf(r_val):
            raise RuntimeError(f"Non-finite recomputed float for {label}: {recomputed!r}")
        tol = 0.6 * (10.0 ** (-decimals))
        if abs(s_val - r_val) > tol:
            raise RuntimeError(
                f"Numeric mismatch for {label}: summary={s_val} vs recomputed={r_val} (tol={tol})"
            )
        return

    raise RuntimeError(f"Unknown comparison kind {kind!r} for {label}")


def build_expected_specs(
    rows: list[dict[str, object]],
    plan_sha: str,
    manifest_sha: str,
) -> list[tuple[str, list[tuple[str, object, str, int]]]]:
    n_hdr_fail = sum(1 for r in rows if not r["header_ok"])
    n_clip = sum(1 for r in rows if r["clip_flag"])
    n_flat = sum(1 for r in rows if r["flatline_flag"])
    n_dc = sum(1 for r in rows if r["dc_flag"])
    n_tick = sum(1 for r in rows if r["tick_flag"])
    n_nb = sum(1 for r in rows if r["nb_flag"])
    n_fault = sum(1 for r in rows if r["integrity_fault"])
    n_masked = sum(1 for r in rows if r["reef_shrimp_masked"])
    n_w_dates = len({r["utc_date"] for r in rows if r["whale_train_found"]})
    n_ipi_dates = len({r["utc_date"] for r in rows if r["whale_train_found"] and r["ipi_consistent"]})
    n_slow_dates = len({r["utc_date"] for r in rows if r["slow_train_found"]})

    if n_hdr_fail >= 1 or n_fault >= 6 or (n_w_dates == 0 and n_masked >= 12):
        verdict = "HARDWARE_OR_UNSUITABLE"
    elif n_w_dates >= 3 and n_ipi_dates >= 1:
        verdict = "USABLE_ARCHIVE"
    else:
        verdict = "LOW_YIELD_ARCHIVE"

    def med(key: str, sub: list[dict[str, object]] | None = None) -> float:
        src = rows if sub is None else sub
        return statistics.median([float(r[key]) for r in src])

    specs: list[tuple[str, list[tuple[str, object, str, int]]]] = []

    def add_kv(key: str, val: object, kind: str, dec: int = 0) -> None:
        specs.append(("KV", [(key, val, kind, dec)]))

    add_kv("PILOT", "samoa-onms-intake", "str")
    add_kv("ARCHIVE", "noaa-passive-bioacoustic/onms/audio/as01", "str")
    add_kv("PLAN_SHA256", plan_sha, "str")
    add_kv("MANIFEST_SHA256", manifest_sha, "str")
    add_kv("SLICES_ANALYZED", len(rows), "int")
    add_kv("UNIQUE_UTC_DATES", len({r["utc_date"] for r in rows}), "int")
    add_kv("DECODED_SAMPLES_PER_SLICE", N_SAMPLES, "int")
    add_kv("VERDICT", verdict, "str")
    add_kv("N_HEADER_FAIL", n_hdr_fail, "int")
    add_kv("N_INTEGRITY_FAULT_SLICES", n_fault, "int")
    add_kv("N_CLIP_FLAG", n_clip, "int")
    add_kv("N_FLATLINE_FLAG", n_flat, "int")
    add_kv("N_DC_FLAG", n_dc, "int")
    add_kv("N_TICK_FLAG", n_tick, "int")
    add_kv("N_NB_FLAG", n_nb, "int")
    add_kv("N_REEF_MASKED_SLICES", n_masked, "int")
    add_kv("N_WHALE_TRAIN_DATES", n_w_dates, "int")
    add_kv("N_WHALE_IPI_DATES", n_ipi_dates, "int")
    add_kv("N_SLOW_TRAIN_DATES", n_slow_dates, "int")
    add_kv("MEDIAN_FULL_DUR_S", med("full_dur_s"), "float", 3)
    add_kv("MEDIAN_RMS_DBFS", med("rms_dbfs"), "float", 2)
    add_kv("MEDIAN_BAND_SUB20_DBFS", med("band_sub20_dbfs"), "float", 2)
    add_kv("MEDIAN_BAND_LOW_DBFS", med("band_low_dbfs"), "float", 2)
    add_kv("MEDIAN_BAND_NOTCH_DBFS", med("band_notch_dbfs"), "float", 2)
    add_kv("MEDIAN_BAND_WHALE_DBFS", med("band_whale_dbfs"), "float", 2)
    add_kv("MEDIAN_BAND_WHALE_SPL_DB", med("band_whale_dbfs") + SENS_DB, "float", 2)
    add_kv("MEDIAN_BAND_HIGH_DBFS", med("band_high_dbfs"), "float", 2)
    add_kv("MEDIAN_NOTCH_DIP_DB", med("notch_dip_db"), "float", 2)
    add_kv("MEDIAN_WHALE_KURTOSIS", med("whale_band_kurtosis"), "float", 2)
    add_kv("MEDIAN_IMPULSES_PER_MIN", med("impulses_per_min"), "float", 1)
    add_kv("TOTAL_IMPULSES", sum(int(r["impulses_per_min"]) for r in rows), "int")
    add_kv("TOTAL_GLITCH", sum(int(r["n_glitch"]) for r in rows), "int")
    add_kv("TOTAL_LOW_KNOCK", sum(int(r["n_low_knock"]) for r in rows), "int")
    add_kv("TOTAL_HIGH_SHRIMP", sum(int(r["n_high_shrimp"]) for r in rows), "int")
    add_kv("TOTAL_WHALE_SPECTRAL", sum(int(r["n_whale_spectral"]) for r in rows), "int")

    for dep in ("onms_as01_20230317", "onms_as01_20240224"):
        sub = [r for r in rows if r["deployment"] == dep]
        specs.append(
            (
                "PIPE_KV",
                [
                    ("tag", "DEPLOYMENT", "str", 0),
                    ("dep", dep, "str", 0),
                    ("n", len(sub), "int", 0),
                    ("med_whale_dbfs", med("band_whale_dbfs", sub), "float", 2),
                    ("med_high_dbfs", med("band_high_dbfs", sub), "float", 2),
                    ("med_notch_dip_db", med("notch_dip_db", sub), "float", 2),
                    ("med_kurt", med("whale_band_kurtosis", sub), "float", 2),
                    ("med_imp", med("impulses_per_min", sub), "float", 1),
                    ("reef_masked", sum(1 for r in sub if r["reef_shrimp_masked"]), "int", 0),
                    ("whale_trains", sum(1 for r in sub if r["whale_train_found"]), "int", 0),
                ],
            )
        )

    for sl in range(4):
        sub = [r for r in rows if r["slot"] == sl]
        specs.append(
            (
                "PIPE_KV",
                [
                    ("tag", "DIURNAL_SLOT", "str", 0),
                    ("slot", sl, "int", 0),
                    ("n", len(sub), "int", 0),
                    ("med_whale_dbfs", med("band_whale_dbfs", sub), "float", 2),
                    ("med_high_dbfs", med("band_high_dbfs", sub), "float", 2),
                    ("med_kurt", med("whale_band_kurtosis", sub), "float", 2),
                    ("med_imp", med("impulses_per_min", sub), "float", 1),
                    ("reef_masked", sum(1 for r in sub if r["reef_shrimp_masked"]), "int", 0),
                ],
            )
        )

    expected_header = (
        "SLICE_HEADER|idx|deployment|utc_date|utc_start|slot|local_filename|header_ok|"
        "full_dur_s|dc_mu|rms_dbfs|peak_dbfs|clip_count|clip_pct|flat_runs|flat_samples|flat_max|"
        "sub20_dbfs|low_dbfs|notch_dbfs|whale_dbfs|high_dbfs|notch_dip_db|nb_lines|"
        "nb_max_prom_db|kurt|imp_min|tick_flag|tick_n|tick_per_s|tick_cv|glitch|"
        "low_knock|high_shrimp|whale_spec|train_found|train_clicks|train_med_ici_s|"
        "train_cv|slow_found|env_src|ipi_ms|ipi_ratio|ipi_prom|ipi_ok|echo_a_ms|"
        "echo_a_ratio|echo_a_prom|echo_f_ms|echo_f_ratio|echo_f_prom|reef_masked|fault"
    )
    specs.append(("EXACT", [("header", expected_header, "str", 0)]))

    for r in rows:
        specs.append(
            (
                "SLICE",
                [
                    ("tag", "SLICE", "str", 0),
                    ("idx", r["idx"], "str", 0),
                    ("deployment", r["deployment"], "str", 0),
                    ("utc_date", r["utc_date"], "str", 0),
                    ("utc_start", r["utc_start"], "str", 0),
                    ("slot", r["slot"], "int", 0),
                    ("local_filename", r["local_filename"], "str", 0),
                    ("header_ok", 1 if r["header_ok"] else 0, "int", 0),
                    ("full_dur_s", r["full_dur_s"], "float", 3),
                    ("dc_mu", r["dc_mu"], "float", 6),
                    ("rms_dbfs", r["rms_dbfs"], "float", 2),
                    ("peak_dbfs", r["peak_dbfs"], "float", 2),
                    ("clip_count", r["clip_count"], "int", 0),
                    ("clip_pct", r["clip_pct"], "float", 4),
                    ("flat_runs", r["flatline_runs"], "int", 0),
                    ("flat_samples", r["flatline_samples"], "int", 0),
                    ("flat_max", r["max_flatline_samples"], "int", 0),
                    ("sub20_dbfs", r["band_sub20_dbfs"], "float", 2),
                    ("low_dbfs", r["band_low_dbfs"], "float", 2),
                    ("notch_dbfs", r["band_notch_dbfs"], "float", 2),
                    ("whale_dbfs", r["band_whale_dbfs"], "float", 2),
                    ("high_dbfs", r["band_high_dbfs"], "float", 2),
                    ("notch_dip_db", r["notch_dip_db"], "float", 2),
                    ("nb_lines", r["nb_line_count"], "int", 0),
                    ("nb_max_prom_db", r["nb_max_prom_db"], "float", 2),
                    ("kurt", r["whale_band_kurtosis"], "float", 2),
                    ("imp_min", r["impulses_per_min"], "int", 0),
                    ("tick_flag", 1 if r["tick_flag"] else 0, "int", 0),
                    ("tick_n", r["tick_chain_n"], "int", 0),
                    ("tick_per_s", r["tick_period_s"], "float", 4),
                    ("tick_cv", r["tick_cv"], "float", 6),
                    ("glitch", r["n_glitch"], "int", 0),
                    ("low_knock", r["n_low_knock"], "int", 0),
                    ("high_shrimp", r["n_high_shrimp"], "int", 0),
                    ("whale_spec", r["n_whale_spectral"], "int", 0),
                    ("train_found", 1 if r["whale_train_found"] else 0, "int", 0),
                    ("train_clicks", r["train_clicks"], "int", 0),
                    ("train_med_ici_s", r["train_median_ici_s"], "float", 4),
                    ("train_cv", r["train_ici_cv"], "float", 4),
                    ("slow_found", 1 if r["slow_train_found"] else 0, "int", 0),
                    ("env_src", r["envelope_source"], "str", 0),
                    ("ipi_ms", r["ipi_peak_ms"], "float", 3),
                    ("ipi_ratio", r["ipi_peak_ratio"], "float", 4),
                    ("ipi_prom", r["ipi_prominence"], "float", 2),
                    ("ipi_ok", 1 if r["ipi_consistent"] else 0, "int", 0),
                    ("echo_a_ms", r["echo_allowed_ms"], "float", 3),
                    ("echo_a_ratio", r["echo_allowed_ratio"], "float", 4),
                    ("echo_a_prom", r["echo_allowed_prom"], "float", 2),
                    ("echo_f_ms", r["echo_forbid_ms"], "float", 3),
                    ("echo_f_ratio", r["echo_forbid_ratio"], "float", 4),
                    ("echo_f_prom", r["echo_forbid_prom"], "float", 2),
                    ("reef_masked", 1 if r["reef_shrimp_masked"] else 0, "int", 0),
                    ("fault", 1 if r["integrity_fault"] else 0, "int", 0),
                ],
            )
        )

    return specs


def verify_summary_lines(
    summary_text: str,
    specs: list[tuple[str, list[tuple[str, object, str, int]]]],
) -> int:
    if "\r" in summary_text:
        raise RuntimeError("summary.txt contains CR bytes (Unix LF required)")
    actual_lines = summary_text.splitlines()
    if len(actual_lines) != len(specs):
        raise RuntimeError(
            f"summary.txt line count mismatch: expected {len(specs)}, got {len(actual_lines)}"
        )

    verified = 0
    for lineno, (line, (mode, items)) in enumerate(zip(actual_lines, specs), start=1):
        if mode == "KV":
            key, exp_val, kind, dec = items[0]
            if "=" not in line:
                raise RuntimeError(f"Line {lineno}: expected KEY=VALUE for {key}, got {line!r}")
            ak, av = line.split("=", 1)
            if ak != key:
                raise RuntimeError(f"Line {lineno}: key mismatch {ak!r} != {key!r}")
            compare_field(f"L{lineno}:{key}", av, exp_val, kind, dec)
        elif mode == "EXACT":
            _, exp_str, _, _ = items[0]
            if line != exp_str:
                raise RuntimeError(f"Line {lineno}: header line mismatch")
        elif mode == "PIPE_KV":
            parts = line.split("|")
            if len(parts) != len(items):
                raise RuntimeError(
                    f"Line {lineno}: field count mismatch {len(parts)} != {len(items)}"
                )
            for idx_col, (tok, (key, exp_val, kind, dec)) in enumerate(zip(parts, items)):
                if idx_col < 2:
                    compare_field(f"L{lineno}:{key}", tok, exp_val, kind, dec)
                else:
                    if "=" not in tok:
                        raise RuntimeError(f"Line {lineno}: expected {key}=VALUE, got {tok!r}")
                    ak, av = tok.split("=", 1)
                    if ak != key:
                        raise RuntimeError(f"Line {lineno}: col key mismatch {ak!r} != {key!r}")
                    compare_field(f"L{lineno}:{key}", av, exp_val, kind, dec)
        elif mode == "SLICE":
            parts = line.split("|")
            if len(parts) != len(items):
                raise RuntimeError(
                    f"Line {lineno}: SLICE column count mismatch {len(parts)} != {len(items)}"
                )
            for tok, (key, exp_val, kind, dec) in zip(parts, items):
                compare_field(f"L{lineno}:{key}", tok, exp_val, kind, dec)
        else:
            raise RuntimeError(f"Unknown line verification mode {mode!r}")
        verified += 1

    return verified


def _expect_err(fn, substr: str, name: str) -> None:
    try:
        fn()
    except RuntimeError as exc:
        if substr not in str(exc):
            raise RuntimeError(
                f"Self-test {name}: expected RuntimeError with {substr!r}, got {str(exc)!r}"
            )
        return
    raise RuntimeError(f"Self-test {name}: expected RuntimeError with {substr!r}, got none")


def run_self_test() -> None:
    # 1. _sumprod fallback check
    if abs(_sumprod([2.0, -3.0, 4.0], [5.0, 6.0, 7.0]) - 20.0) > 1e-12:
        raise RuntimeError("Self-test _sumprod failed")

    # 2. Symmetric NaN / +/-inf ban on BOTH sides while preserving NA
    compare_field("ok_na", "NA", None, "float", 3)
    compare_field("ok_na_str", "NA", "NA", "float", 3)
    compare_field("ok_float", "1.234", 1.2341, "float", 3)
    _expect_err(lambda: compare_field("s_nan", "nan", 1.0, "float", 3), "Non-finite", "summary nan")
    _expect_err(lambda: compare_field("s_inf", "inf", 1.0, "float", 3), "Non-finite", "summary inf")
    _expect_err(lambda: compare_field("s_ninf", "-inf", 1.0, "float", 3), "Non-finite", "summary -inf")
    _expect_err(lambda: compare_field("r_nan", "1.0", float("nan"), "float", 3), "Non-finite", "recomp nan")
    _expect_err(lambda: compare_field("r_inf", "1.0", float("inf"), "float", 3), "Non-finite", "recomp inf")
    _expect_err(lambda: compare_field("r_ninf", "1.0", float("-inf"), "float", 3), "Non-finite", "recomp -inf")
    _expect_err(lambda: compare_field("both_nan", "NaN", float("nan"), "float", 3), "Non-finite", "both nan")
    _expect_err(lambda: compare_field("both_inf", "inf", float("inf"), "float", 3), "Non-finite", "both inf")
    _expect_err(lambda: compare_field("na_mis1", "NA", 1.0, "float", 3), "NA mismatch", "summary NA vs float")
    _expect_err(lambda: compare_field("na_mis2", "1.0", None, "float", 3), "NA mismatch", "float vs recomp NA")
    _expect_err(lambda: compare_field("sci", "1.25e-04", 0.000125, "float", 4), "scientific notation", "sci notation ban")
    _expect_err(lambda: compare_field("num_mis", "1.23", 1.25, "float", 2), "Numeric mismatch", "float mismatch")

    # 3. DIF FFT Parseval check
    vec = [complex(math.sin(0.27 * i) + 0.5 * math.cos(1.13 * i), 0.0) for i in range(256)]
    e_time = sum(v.real * v.real for v in vec)
    fft_dif_radix2(vec)
    e_freq = sum(v.real * v.real + v.imag * v.imag for v in vec) / 256.0
    if abs(e_time - e_freq) > 1e-9:
        raise RuntimeError(f"Self-test DIF FFT Parseval failed: {e_time} vs {e_freq}")

    # 4. Flatline linear scanner boundary test
    arr_f = array.array("h", [i % 4 for i in range(300)])
    for i in range(50, 97):
        arr_f[i] = -321
    if flatlines_linear(arr_f, 48)[0] != 0:
        raise RuntimeError("Self-test linear flatline 47 failed")
    arr_f[97] = -321
    if flatlines_linear(arr_f, 48) != (1, 48, 48):
        raise RuntimeError("Self-test linear flatline 48 failed")

    # 5. Tick detector n=9 vs n=10
    p9 = [(int((2.0 + i * 0.4) * SR), 0.4, 20.0) for i in range(9)]
    if find_ticks_independent(p9)[0]:
        raise RuntimeError("Self-test tick n=9 falsely flagged")
    p10 = [(int((2.0 + i * 0.4) * SR), 0.4, 20.0) for i in range(10)]
    tf, tn, tper, tcv, _ = find_ticks_independent(p10)
    if not tf or tn != 10 or abs(tper - 0.4) > 0.002 or tcv >= 0.01:
        raise RuntimeError(f"Self-test tick n=10 failed: {(tf, tn, tper, tcv)}")

    # 6. Independent ffmpeg truncated FLAC decode + pre-decode gate error checks
    with tempfile.TemporaryDirectory() as td:
        td_p = pathlib.Path(td)
        wav_p = td_p / "ref.wav"
        flac_p = td_p / "ref.flac"
        trunc_p = td_p / "ref_trunc.flac"
        n_tot = SR * 4
        n_cut = SR * 2
        sig = [int(4000 * math.cos(2.0 * math.pi * 750.0 * i / SR)) for i in range(n_tot)]
        with wave.open(str(wav_p), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(SR)
            wf.writeframes(struct.pack(f"<{n_tot}h", *sig))
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-i", str(wav_p), str(flac_p)],
            check=True,
        )
        raw_flac = flac_p.read_bytes()
        trunc_p.write_bytes(raw_flac[: int(len(raw_flac) * 0.75)])
        dec = decode_via_ffmpeg(trunc_p, n_cut)
        if list(dec) != sig[:n_cut]:
            raise RuntimeError("Self-test ffmpeg truncated FLAC decode mismatch")

        bad_f = td_p / "bad.flac"
        bad_f.write_bytes(b"NOPE" + b"\x00" * 50)
        _expect_err(lambda: read_streaminfo_struct(bad_f), "Bad FLAC magic", "bad FLAC magic")

        p_copy = td_p / "plan.md"
        p_copy.write_bytes(DEFAULT_PLAN.read_bytes())
        m_crlf = td_p / "m_crlf.csv"
        m_crlf.write_bytes(b"a,b\r\n1,2\r\n")
        _expect_err(
            lambda: gate_all_inputs(p_copy, m_crlf, td_p, "1" * 64, "1" * 64),
            "plan.md SHA-256 mismatch",
            "bad plan sha",
        )
        _expect_err(
            lambda: gate_all_inputs(p_copy, m_crlf, td_p, PINNED_PLAN_SHA256, "1" * 64),
            "Unix LF only",
            "crlf manifest",
        )
        m_copy = td_p / "manifest.csv"
        m_copy.write_bytes(DEFAULT_MANIFEST.read_bytes())
        _expect_err(
            lambda: gate_all_inputs(p_copy, m_copy, td_p, PINNED_PLAN_SHA256, "1" * 64),
            "manifest.csv SHA-256 mismatch",
            "bad manifest sha",
        )
        _expect_err(
            lambda: gate_all_inputs(p_copy, m_copy, td_p, PINNED_PLAN_SHA256, PINNED_MANIFEST_SHA256),
            "Cached FLAC prefix missing",
            "missing cache file",
        )

    print("SELF-TEST PASS (recount.py): symmetric NaN/inf ban, NA preservation, DIF FFT, ffmpeg decode, and pre-decode gate checks passed.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Independent 100%-line recount for NOAA ONMS AS01 pilot.")
    parser.add_argument("--cache-dir", type=pathlib.Path, default=None, help="External FLAC prefix cache directory.")
    parser.add_argument("--summary", type=pathlib.Path, default=DEFAULT_SUMMARY, help="Path to summary.txt to verify.")
    parser.add_argument("--self-test", action="store_true", help="Run offline independent self-tests.")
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

    if not args.summary.is_file():
        raise RuntimeError(f"Missing summary file: {args.summary.name}")

    m_rows = gate_all_inputs(
        DEFAULT_PLAN, DEFAULT_MANIFEST, cache_dir, PINNED_PLAN_SHA256, PINNED_MANIFEST_SHA256
    )

    recomputed: list[dict[str, object]] = []
    for row in m_rows:
        fp = cache_dir / row["local_filename"]
        hdr_ok, tot_samples = read_streaminfo_struct(fp)
        samples = decode_via_ffmpeg(fp, N_SAMPLES)
        recomputed.append(score_slice_independent(samples, hdr_ok, tot_samples, row))

    specs = build_expected_specs(recomputed, PINNED_PLAN_SHA256, PINNED_MANIFEST_SHA256)
    summary_text = args.summary.read_text(encoding="utf-8")
    n_verified = verify_summary_lines(summary_text, specs)
    print(f"RECOUNT PASS: verified {n_verified}/{len(specs)} lines (100.0%, 0 skipped, 0 mismatches).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
