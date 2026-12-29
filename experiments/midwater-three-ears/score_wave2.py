#!/usr/bin/env python3
"""Pre-registered Wave 2 blind Test scorer for FRAM F5-17 mid-water 3-ear recovery.
Implements experiments/midwater-three-ears/plan.md Section 6 (commit a68a22891a).
Selects 420 strictly disjoint unseen active-season files (70/month across
2016-08 [11..31], 2016-09..2016-12, 2017-07 [01..18]) with >= 4.0 h spacing.
Deletes every downloaded FLAC immediately after decoding; stores only derived CSVs.
"""
import argparse
import base64
import csv
import hashlib
import json
import os
import subprocess
import tempfile
import threading
import time
import urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime

import numpy as np
from scipy.ndimage import median_filter
from scipy.optimize import least_squares
from scipy.signal import butter, find_peaks, hilbert, sosfiltfilt
from scipy.stats import binomtest

PLAN_COMMIT = "a68a22891a"
GCS_API = "https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o"
GCS_DL = "https://storage.googleapis.com/noaa-passive-bioacoustic/"
PREFIX = "fram/audio/fram_f5-17_sv1088/audio/"
OUT_DIR = os.path.dirname(os.path.abspath(__file__))

Z_S = 808.0
H_BOT = 2100.0
C_SOUND = 1475.0
DT_BOT_MAX = 2.0 * (H_BOT - Z_S) / C_SOUND * 1000.0  # 1751.86 ms
ZONE_B_LO, ZONE_B_HI = 1120.0, 1752.0              # 632 ms unambiguous bottom
ZONE_C_LO, ZONE_C_HI = 1780.0, 2200.0              # 420 ms unphysical beyond-bottom

TEST_MIN_DATE = "20160811"
TEST_MAX_DATE = "20170718"
WAVE2_MONTHS = ["201608", "201609", "201610", "201611", "201612", "201707"]
N_PER_MONTH = 70
MIN_GAP_SEC = 14400
JITTER_SEED = 20261229
MAX_WORKERS = 6

FS = 48000
MAX_LAG = 2210
Z_PRI, W_PRI = 7.5, 7
Z_SEC, W_SEC = 6.5, 7

# Precompute zero-phase bandpass filters (read-only across threads)
SOS_MAIN = butter(4, [2000, 14000], btype="bandpass", fs=FS, output="sos")
SOS_POL = butter(4, [1000, 8000], btype="bandpass", fs=FS, output="sos")


def parse_utc_ts(bn):
    ts_str = bn.split("_")[-1][:15]
    return datetime.strptime(ts_str, "%Y%m%d-%H%M%S")


def list_wave2_manifest():
    wave1_path = os.path.join(OUT_DIR, "manifest.csv")
    with open(wave1_path, newline="") as f:
        wave1_files = {row["file"] for row in csv.DictReader(f)}

    by_month = defaultdict(list)
    tok = None
    while True:
        u = f"{GCS_API}?prefix={PREFIX}&maxResults=1000&fields=items(name,size,md5Hash,crc32c),nextPageToken"
        if tok:
            u += f"&pageToken={tok}"
        d = json.loads(urllib.request.urlopen(u, timeout=30).read().decode())
        for o in d.get("items", []):
            bn = o["name"].split("/")[-1]
            if not bn.endswith(".flac"):
                continue
            dt = bn.split("_")[-1][:8]
            if TEST_MIN_DATE <= dt <= TEST_MAX_DATE:
                ym = dt[:6]
                if ym in WAVE2_MONTHS and bn not in wave1_files:
                    by_month[ym].append(o)
        tok = d.get("nextPageToken")
        if not tok:
            break

    selected = []
    prev_ts = None
    for ym in WAVE2_MONTHS:
        arr = sorted(by_month[ym], key=lambda x: x["name"])
        n_avail = len(arr)
        assert n_avail >= N_PER_MONTH, f"Month {ym} has only {n_avail} unseen files"
        last_idx = -1
        for k in range(N_PER_MONTH):
            target = int((k + 0.5) * n_avail / N_PER_MONTH)
            idx = max(target, last_idx + 1)
            while idx < n_avail:
                bn = arr[idx]["name"].split("/")[-1]
                ts = parse_utc_ts(bn)
                if prev_ts is None or (ts - prev_ts).total_seconds() >= MIN_GAP_SEC:
                    break
                idx += 1
            assert idx < n_avail, f"Could not satisfy >= {MIN_GAP_SEC}s gap for {ym} slot {k}"
            p = arr[idx]
            bn = p["name"].split("/")[-1]
            ts = parse_utc_ts(bn)
            dt = bn.split("_")[-1][:8]
            assert TEST_MIN_DATE <= dt <= TEST_MAX_DATE, f"SPLIT VIOLATION: {bn}"
            assert dt[:6] in WAVE2_MONTHS, f"MONTH VIOLATION: {bn}"
            selected.append({
                "file": bn,
                "gcs_path": p["name"],
                "month": f"{ym[:4]}-{ym[4:]}",
                "date": f"{dt[:4]}-{dt[4:6]}-{dt[6:]}",
                "utc_ts": ts.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "size_bytes": int(p.get("size", 0)),
                "md5_b64": p.get("md5Hash", ""),
                "crc32c": p.get("crc32c", ""),
                "month_total_avail": n_avail,
            })
            prev_ts = ts
            last_idx = idx

    # Verify global invariants
    assert len(selected) == 420, f"Expected 420 files, got {len(selected)}"
    sel_names = {m["file"] for m in selected}
    assert len(sel_names) == 420, "Duplicate filenames in Wave 2 manifest"
    assert len(wave1_files & sel_names) == 0, "Overlap with Wave 1 manifest!"
    ts_list = [datetime.strptime(m["utc_ts"], "%Y-%m-%dT%H:%M:%SZ") for m in selected]
    gaps = [(ts_list[i] - ts_list[i - 1]).total_seconds() for i in range(1, len(ts_list))]
    min_gap = min(gaps)
    assert min_gap >= MIN_GAP_SEC, f"Spacing violation: min_gap={min_gap}s"
    return selected, min_gap


def download_and_decode(gcs_path, local_path, dur_s=180, expected_size=None, expected_md5_b64=None):
    try:
        for attempt in range(4):
            try:
                urllib.request.urlretrieve(GCS_DL + gcs_path, local_path)
                break
            except Exception:
                if attempt == 3:
                    raise
                time.sleep(1.5 * (attempt + 1))
        if expected_size is not None and int(expected_size) > 0:
            got_size = os.path.getsize(local_path)
            if got_size != int(expected_size):
                raise RuntimeError(f"size mismatch for {gcs_path}: got {got_size}, expected {expected_size}")
        if expected_md5_b64:
            md5 = hashlib.md5()
            with open(local_path, "rb") as fh:
                for chunk in iter(lambda: fh.read(1024 * 1024), b""):
                    md5.update(chunk)
            got_md5 = base64.b64encode(md5.digest()).decode("ascii")
            if got_md5 != expected_md5_b64:
                raise RuntimeError(f"md5 mismatch for {gcs_path}: got {got_md5}, expected {expected_md5_b64}")
        raw = subprocess.run(
            ["ffmpeg", "-loglevel", "error", "-i", local_path, "-t", str(dur_s), "-ac", "1", "-f", "s16le", "-"],
            capture_output=True,
            check=True,
        ).stdout
    finally:
        if os.path.exists(local_path):
            os.remove(local_path)
    return np.frombuffer(raw, dtype=np.int16).astype(np.float64)


def preprocess(x):
    xf = sosfiltfilt(SOS_MAIN, x)
    xp = sosfiltfilt(SOS_POL, x)
    bs = 48
    n_b = len(xf) // bs
    e_ms = np.max(np.abs(xf[: n_b * bs].reshape(n_b, bs)), axis=1) + 1e-9
    le = np.log10(e_ms)
    le_norm = le - median_filter(le, size=201)
    return le_norm, xf, xp


def peak_w(z, i):
    h = z[i] * 0.5
    lo, hi = i, i
    while lo > 0 and z[lo] > h:
        lo -= 1
    while hi < len(z) - 1 and z[hi] > h:
        hi += 1
    return hi - lo


def solve_rz(ds_ms, db_ms):
    ds = ds_ms / 1000.0 * C_SOUND
    db = db_ms / 1000.0 * C_SOUND
    if ds <= 0 or db <= 0 or ds >= 2.0 * Z_S or db >= 2.0 * (H_BOT - Z_S):
        return None

    def res(v):
        r, zw = v
        d0 = np.hypot(r, zw - Z_S)
        return [
            np.hypot(r, zw + Z_S) - d0 - ds,
            np.hypot(r, 2.0 * H_BOT - zw - Z_S) - d0 - db,
        ]

    best = None
    for r0 in (1500.0, 4500.0, 9000.0):
        for z0 in (300.0, 800.0, 1300.0):
            s = least_squares(res, [r0, z0], bounds=([50.0, 20.0], [20000.0, 2050.0]), max_nfev=150)
            err = float(np.hypot(*s.fun))
            if best is None or err < best[0]:
                best = (err, float(s.x[0]), float(s.x[1]))
    if best and best[0] <= 15.0:
        return {"r_m": round(best[1], 1), "z_m": round(best[2], 1), "err_m": round(best[0], 3)}
    return None


def hilbert_polarity(xp, abs_pks_ms, lag_ms):
    w_p = int(0.0020 * FS)
    r_s = int(0.0015 * FS)
    corrs = []
    for pm in abs_pks_ms:
        i0 = int(round(pm * FS / 1000.0))
        i1 = int(round((pm + lag_ms) * FS / 1000.0))
        if i0 - r_s - w_p < 0 or i1 + r_s + w_p >= len(xp):
            continue
        env0 = np.abs(hilbert(xp[i0 - r_s : i0 + r_s + 1]))
        i0 = i0 - r_s + int(np.argmax(env0))
        env1 = np.abs(hilbert(xp[i1 - r_s : i1 + r_s + 1]))
        if np.max(env1) < 2.0 * (np.median(env1) + 1e-9):
            continue
        i1 = i1 - r_s + int(np.argmax(env1))
        a = xp[i0 - w_p : i0 + w_p]
        b = xp[i1 - w_p : i1 + w_p]
        c0 = float(np.dot(a, b) / ((np.linalg.norm(a) + 1e-9) * (np.linalg.norm(b) + 1e-9)))
        corrs.append(c0)
    if not corrs:
        return None
    return round(float(np.median(corrs)), 4)


def cepstrum_ipi(xf, abs_pks_ms, lag_ms):
    """Descriptive mean real cepstrum IPI in [3.0, 9.0] ms ([144..432] samples).
    Uses 12 ms click snippet [i0 - 96 : i0 + 480] around local Hilbert peak on xf.
    """
    r_s = int(0.0015 * FS)   # 72 samples (+/- 1.5 ms)
    pre = 96                 # 2 ms pre-peak
    post = 480               # 10 ms post-peak -> 576 samples (12 ms)
    q_lo, q_hi = 144, 432    # 3.0 to 9.0 ms at 48 kHz
    ceps = []
    for pm in abs_pks_ms:
        i0 = int(round((pm + lag_ms) * FS / 1000.0))
        if i0 - r_s - pre < 0 or i0 + r_s + post >= len(xf):
            continue
        env = np.abs(hilbert(xf[i0 - r_s : i0 + r_s + 1]))
        pk_idx = i0 - r_s + int(np.argmax(env))
        if pk_idx - pre < 0 or pk_idx + post > len(xf):
            continue
        seg = xf[pk_idx - pre : pk_idx + post]
        spec = np.log(np.abs(np.fft.fft(seg)) + 1e-9)
        cep = np.fft.ifft(spec).real
        ceps.append(cep[q_lo : q_hi + 1])
    if len(ceps) < 5:
        return "", ""
    mean_cep = np.mean(ceps, axis=0)
    med = float(np.median(mean_cep))
    mad = float(np.median(np.abs(mean_cep - med)) * 1.4826) + 1e-12
    rel = mean_cep - med
    best_i = int(np.argmax(rel))
    ipi_ms = (q_lo + best_i) / FS * 1000.0
    snr = rel[best_i] / mad
    return round(float(ipi_ms), 3), round(float(snr), 2)


def eval_stack(le_win, pks, z_thr, w_max):
    if len(pks) < 12:
        return {"1e": 0, "2e": 0, "rz": 0, "nB": 0, "nC": 0, "peaks": [], "sol": None, "uniq_b": 0, "dom_ici": 0.0}
    dom_ici = float(np.median(np.diff(np.sort(pks)))) if len(pks) >= 5 else 0.0
    stk = np.zeros(MAX_LAG)
    cnt = 0
    for p in pks:
        idx = int(p)
        if 0 <= idx and idx + MAX_LAG <= len(le_win):
            stk += le_win[idx : idx + MAX_LAG]
            cnt += 1
    if cnt < 10:
        return {"1e": 0, "2e": 0, "rz": 0, "nB": 0, "nC": 0, "peaks": [], "sol": None, "uniq_b": 0, "dom_ici": round(dom_ici, 1)}
    stk /= cnt
    resid = stk - median_filter(stk, size=61)
    mad = np.median(np.abs(resid[20:])) * 1.4826 + 1e-6
    z = resid / mad
    z[:20] = 0.0
    ep, _ = find_peaks(z, height=z_thr, distance=12)

    kept_phys = []
    n_B = 0
    n_C = 0
    for i in sorted(ep, key=lambda k: z[k], reverse=True):
        wd = peak_w(z, i)
        if wd > w_max:
            continue
        if dom_ici > 0:
            skip = False
            for m in (1, 2, 3):
                if abs(i - m * dom_ici) <= 35.0 and not (z[i] >= 10.0 and wd <= 6):
                    skip = True
            if skip:
                continue
        if ZONE_B_LO <= i <= ZONE_B_HI:
            n_B += 1
        elif ZONE_C_LO <= i <= ZONE_C_HI:
            n_C += 1
        if i <= DT_BOT_MAX:
            if not any(abs(i - pr["lag_ms"]) <= 10.0 or abs(i - 2.0 * pr["lag_ms"]) <= 10.0 for pr in kept_phys):
                kept_phys.append({"lag_ms": float(i), "z": round(float(z[i]), 3), "w_ms": int(wd)})

    has1 = int(len(kept_phys) >= 1)
    has2 = int(len(kept_phys) >= 2)
    sol_chosen = None
    has_rz = 0
    uniq_b = 0
    if has2:
        l1, l2 = kept_phys[0]["lag_ms"], kept_phys[1]["lag_ms"]
        s_ab = solve_rz(l1, l2)
        s_ba = solve_rz(l2, l1)
        if s_ab or s_ba:
            has_rz = 1
            if (l1 >= ZONE_B_LO) or (l2 >= ZONE_B_LO) or (bool(s_ab) != bool(s_ba)):
                uniq_b = 1
            sol_chosen = s_ab if s_ab else s_ba
            if s_ab and s_ba and l1 >= ZONE_B_LO:
                sol_chosen = s_ba
    return {
        "1e": has1,
        "2e": has2,
        "rz": has_rz,
        "nB": n_B,
        "nC": n_C,
        "peaks": kept_phys[:2],
        "sol": sol_chosen,
        "uniq_b": uniq_b,
        "dom_ici": round(dom_ici, 1),
    }


def mcnemar_one_sided(n_real_only, n_null_only):
    n = n_real_only + n_null_only
    if n == 0:
        return 1.0
    return float(binomtest(n_real_only, n, 0.5, alternative="greater").pvalue)


def process_one(idx, meta, tmp_dir):
    local_path = os.path.join(tmp_dir, f"{idx:03d}_{meta['file']}")
    x = download_and_decode(
        meta["gcs_path"], local_path, dur_s=180,
        expected_size=meta.get("size_bytes"),
        expected_md5_b64=meta.get("md5_b64"),
    )
    le_norm, xf, xp = preprocess(x)

    wins = []
    for t0 in (0, 30, 60, 90, 120):
        b0 = t0 * 1000
        if b0 + 30000 + MAX_LAG > len(le_norm):
            continue
        pks, _ = find_peaks(le_norm[b0 : b0 + 30000], height=0.65, distance=260)
        if len(pks) < 12:
            continue
        le_win = le_norm[b0 : b0 + 30000 + MAX_LAG].astype(np.float32)
        rp = eval_stack(le_win, pks, Z_PRI, W_PRI)
        rs = eval_stack(le_win, pks, Z_SEC, W_SEC)

        pol1 = ""
        pol2 = ""
        abs_pks = [b0 + int(p) for p in pks]
        if rs["1e"] and len(rs["peaks"]) >= 1:
            v1 = hilbert_polarity(xp, abs_pks, rs["peaks"][0]["lag_ms"])
            pol1 = "" if v1 is None else v1
            if len(rs["peaks"]) >= 2:
                v2 = hilbert_polarity(xp, abs_pks, rs["peaks"][1]["lag_ms"])
                pol2 = "" if v2 is None else v2

        ipi_d, ipi_d_snr = "", ""
        ipi_e1, ipi_e1_snr = "", ""
        ipi_e2, ipi_e2_snr = "", ""
        if rp["rz"] == 1 and len(rp["peaks"]) >= 2:
            ipi_d, ipi_d_snr = cepstrum_ipi(xf, abs_pks, 0.0)
            ipi_e1, ipi_e1_snr = cepstrum_ipi(xf, abs_pks, rp["peaks"][0]["lag_ms"])
            ipi_e2, ipi_e2_snr = cepstrum_ipi(xf, abs_pks, rp["peaks"][1]["lag_ms"])

        wins.append({
            "manifest_idx": idx,
            "file": meta["file"],
            "month": meta["month"],
            "date": meta["date"],
            "t0": t0,
            "n_trig": int(len(pks)),
            "dom_ici_ms": rp["dom_ici"],
            "le_win": le_win,
            "pks": pks.copy(),
            "rp": rp,
            "rs": rs,
            "pol1": pol1,
            "pol2": pol2,
            "ipi_dir_ms": ipi_d,
            "ipi_dir_snr": ipi_d_snr,
            "ipi_e1_ms": ipi_e1,
            "ipi_e1_snr": ipi_e1_snr,
            "ipi_e2_ms": ipi_e2,
            "ipi_e2_snr": ipi_e2_snr,
        })
    return wins


def run_excl_w1_swap_only(manifest, w1_dates):
    """Recompute swap null using ONLY eligible non-Wave-1-date donor files (96 files, 324 wins).

    Verifies exact 324/324 parity on real_1e/real_rz/sec_real_1e/sec_real_rz against the
    committed test_windows_wave2.csv and preserves every existing column verbatim.
    """
    t0 = time.time()
    csv_path = os.path.join(OUT_DIR, "test_windows_wave2.csv")
    with open(csv_path, newline="") as f:
        rd = csv.DictReader(f)
        orig_fields = list(rd.fieldnames)
        rows = list(rd)

    elig_rows = [r for r in rows if r["date"] not in w1_dates]
    elig_file_set = {r["file"] for r in elig_rows}
    assert len(rows) == 499, f"expected 499 rows, got {len(rows)}"
    assert len(elig_rows) == 324, f"expected 324 non-W1-date windows, got {len(elig_rows)}"
    assert len(elig_file_set) == 96, f"expected 96 non-W1-date active files, got {len(elig_file_set)}"

    idx_by_file = {m["file"]: i for i, m in enumerate(manifest)}
    target_items = [(idx_by_file[fn], manifest[idx_by_file[fn]]) for fn in sorted(elig_file_set)]
    print(f"[excl-w1-swap] Streaming {len(target_items)} eligible non-W1-date FLACs with size+MD5 verification...", flush=True)

    elig_wins = []
    done = 0
    lock = threading.Lock()
    tmp_dir = tempfile.mkdtemp(prefix="fram_w2_exswap_")
    try:
        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as ex:
            fut_map = {ex.submit(process_one, idx, meta, tmp_dir): meta["file"] for idx, meta in target_items}
            for fut in as_completed(fut_map):
                fn = fut_map[fut]
                wins = fut.result()
                with lock:
                    elig_wins.extend(wins)
                    done += 1
                    if done % 16 == 0 or done == len(target_items):
                        print(f"  [{done:2d}/{len(target_items)}] elapsed={time.time()-t0:5.1f}s wins={len(elig_wins)}", flush=True)
    finally:
        if os.path.isdir(tmp_dir):
            for fn in os.listdir(tmp_dir):
                os.remove(os.path.join(tmp_dir, fn))
            os.rmdir(tmp_dir)

    elig_wins.sort(key=lambda w: (w["manifest_idx"], w["t0"]))
    assert len(elig_wins) == len(elig_rows), f"window count mismatch: {len(elig_wins)} vs {len(elig_rows)}"
    orig_by_key = {(r["file"], int(r["t0"])): r for r in elig_rows}

    # Verify 324/324 exact parity with committed test_windows_wave2.csv
    for w in elig_wins:
        o = orig_by_key[(w["file"], w["t0"])]
        assert int(o["real_1e"]) == w["rp"]["1e"] and int(o["real_rz"]) == w["rp"]["rz"], f"PRI mismatch at {w['file']} t0={w['t0']}"
        assert int(o["sec_real_1e"]) == w["rs"]["1e"] and int(o["sec_real_rz"]) == w["rs"]["rz"], f"SEC mismatch at {w['file']} t0={w['t0']}"
    print("[excl-w1-swap] Verified 324/324 exact parity on real_1e/real_rz/sec_real_1e/sec_real_rz.", flush=True)

    # Swap pairing strictly within eligible non-W1-date windows (different file)
    swap_map = {}
    M = len(elig_wins)
    for i, w in enumerate(elig_wins):
        j = None
        for step in range(1, M):
            cand = (i + step) % M
            if elig_wins[cand]["file"] != w["file"]:
                j = cand
                break
        assert j is not None and elig_wins[j]["date"] not in w1_dates
        sp = eval_stack(elig_wins[j]["le_win"], w["pks"], Z_PRI, W_PRI)
        ss = eval_stack(elig_wins[j]["le_win"], w["pks"], Z_SEC, W_SEC)
        swap_map[(w["file"], w["t0"])] = (sp["1e"], sp["rz"], ss["1e"], ss["rz"])

    new_cols = ["excl_w1_swap_1e", "excl_w1_swap_rz", "excl_w1_sec_swap_1e", "excl_w1_sec_swap_rz"]
    out_fields = orig_fields + [c for c in new_cols if c not in orig_fields]
    for r in rows:
        key = (r["file"], int(r["t0"]))
        if key in swap_map:
            p1, prz, s1, srz = swap_map[key]
            r["excl_w1_swap_1e"] = p1
            r["excl_w1_swap_rz"] = prz
            r["excl_w1_sec_swap_1e"] = s1
            r["excl_w1_sec_swap_rz"] = srz
        else:
            for c in new_cols:
                r[c] = ""

    with open(csv_path, "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=out_fields)
        wr.writeheader()
        wr.writerows(rows)

    for tag, rk, jk, sk1, sk in [
        ("PRI z>=7.5", "real_rz", "jit_rz", "excl_w1_swap_1e", "excl_w1_swap_rz"),
        ("SEC z>=6.5", "sec_real_rz", "sec_jit_rz", "excl_w1_sec_swap_1e", "excl_w1_sec_swap_rz"),
    ]:
        sr = sum(int(r[rk]) for r in elig_rows)
        sj = sum(int(r[jk]) for r in elig_rows)
        ss1 = sum(int(r[sk1]) for r in elig_rows)
        ssz = sum(int(r[sk]) for r in elig_rows)
        w_rs = sum(1 for r in elig_rows if int(r[rk]) == 1 and int(r[sk]) == 0)
        w_sr = sum(1 for r in elig_rows if int(r[rk]) == 0 and int(r[sk]) == 1)
        pw_s = mcnemar_one_sided(w_rs, w_sr)

        af = sorted({r["file"] for r in elig_rows})
        fr = {r["file"] for r in elig_rows if int(r[rk]) == 1}
        fs = {r["file"] for r in elig_rows if int(r[sk]) == 1}
        pf_s = mcnemar_one_sided(len(fr - fs), len(fs - fr))

        ad = sorted({r["date"] for r in elig_rows})
        dr = {r["date"] for r in elig_rows if int(r[rk]) == 1}
        dj = {r["date"] for r in elig_rows if int(r[jk]) == 1}
        ds = {r["date"] for r in elig_rows if int(r[sk]) == 1}
        pd_j = mcnemar_one_sided(len(dr - dj), len(dj - dr))
        pd_s = mcnemar_one_sided(len(dr - ds), len(ds - dr))
        print(
            f"[excl-w1-swap {tag}] wins={sr}/{M} (jit={sj}, swap_1e={ss1}, swap_rz={ssz}, p={pw_s:.3e}) "
            f"| files={len(fr)}/{len(af)} (swap={len(fs)}, p={pf_s:.3e}) "
            f"| dates={len(dr)}/{len(ad)} (jit={len(dj)} p={pd_j:.3e}, swap={len(ds)} p={pd_s:.3e})",
            flush=True,
        )
    print(f"[excl-w1-swap] Updated {csv_path} in {time.time()-t0:.1f} s.", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rebuild-manifest", action="store_true", help="Rebuild manifest_wave2.csv from live GCS listing instead of reading the committed manifest.")
    ap.add_argument("--excl-w1-swap-only", action="store_true", help="Recompute only excl_w1_swap_* on the 96 active non-Wave-1-date files and append columns to test_windows_wave2.csv.")
    args = ap.parse_args()

    t_start = time.time()
    man_path = os.path.join(OUT_DIR, "manifest_wave2.csv")
    if args.rebuild_manifest or not os.path.exists(man_path):
        print(f"Listing FRAM F5-17 Wave 2 blind Test manifest (plan {PLAN_COMMIT})...", flush=True)
        manifest, min_gap_s = list_wave2_manifest()
        with open(man_path, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(manifest[0].keys()))
            w.writeheader()
            w.writerows(manifest)
    else:
        with open(man_path, newline="") as f:
            manifest = list(csv.DictReader(f))
        ts_list = sorted(datetime.strptime(m["utc_ts"], "%Y-%m-%dT%H:%M:%SZ") for m in manifest)
        min_gap_s = min((ts_list[i] - ts_list[i - 1]).total_seconds() for i in range(1, len(ts_list)))
        print(f"Loaded committed manifest {man_path} ({len(manifest)} files, min gap = {min_gap_s / 3600.0:.2f} h).", flush=True)

    w1_dates = set()
    w1_man_path = os.path.join(OUT_DIR, "manifest.csv")
    if os.path.exists(w1_man_path):
        with open(w1_man_path, newline="") as wf:
            w1_dates = {mr["date"] for mr in csv.DictReader(wf)}

    if args.excl_w1_swap_only:
        run_excl_w1_swap_only(manifest, w1_dates)
        return
    print(
        f"Selected {len(manifest)} disjoint Wave 2 files across {len(WAVE2_MONTHS)} active months "
        f"(min spacing = {min_gap_s / 3600.0:.2f} h).",
        flush=True,
    )

    active_wins = []
    errors = []
    done_cnt = 0
    lock = threading.Lock()
    tmp_dir = tempfile.mkdtemp(prefix="fram_w2_")

    try:
        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as ex:
            fut_map = {ex.submit(process_one, idx, meta, tmp_dir): (idx, meta) for idx, meta in enumerate(manifest)}
            for fut in as_completed(fut_map):
                idx, meta = fut_map[fut]
                try:
                    wins = fut.result()
                    with lock:
                        active_wins.extend(wins)
                        done_cnt += 1
                        cur_done = done_cnt
                        cur_act = len(active_wins)
                except Exception as exc:
                    with lock:
                        errors.append({"file": meta["file"], "error": str(exc)})
                        done_cnt += 1
                        cur_done = done_cnt
                        cur_act = len(active_wins)
                    print(f"  ERROR [{cur_done:3d}/{len(manifest)}] {meta['file']}: {exc}", flush=True)
                    continue
                if cur_done % 20 == 0 or cur_done == len(manifest):
                    elapsed = time.time() - t_start
                    print(
                        f"  [{cur_done:3d}/{len(manifest)}] elapsed={elapsed:5.1f}s  "
                        f"act_wins={cur_act:4d}  errors={len(errors)}",
                        flush=True,
                    )
    finally:
        if os.path.isdir(tmp_dir):
            for fn in os.listdir(tmp_dir):
                os.remove(os.path.join(tmp_dir, fn))
            os.rmdir(tmp_dir)

    # Sort deterministically by (manifest_idx, t0) BEFORE jitter RNG & swap pairing
    active_wins.sort(key=lambda w: (w["manifest_idx"], w["t0"]))
    N = len(active_wins)
    print(f"\nWave 2 active windows collected: {N} (decode errors={len(errors)})", flush=True)

    # Sequential deterministic jitter null (seed 20261229)
    rng = np.random.default_rng(JITTER_SEED)
    for w in active_wins:
        pj = np.clip(w["pks"] + rng.uniform(-50.0, 50.0, size=len(w["pks"])), 0, 29999)
        w["jp"] = eval_stack(w["le_win"], pj, Z_PRI, W_PRI)
        w["js"] = eval_stack(w["le_win"], pj, Z_SEC, W_SEC)

    # Eligible-donor swap null strictly excluding all Wave 1 UTC dates
    elig_wins = [w for w in active_wins if w["date"] not in w1_dates]
    elig_swap_map = {}
    M_el = len(elig_wins)
    for i, w in enumerate(elig_wins):
        j_el = None
        for step in range(1, M_el):
            cand = (i + step) % M_el
            if elig_wins[cand]["file"] != w["file"]:
                j_el = cand
                break
        if j_el is not None:
            esp = eval_stack(elig_wins[j_el]["le_win"], w["pks"], Z_PRI, W_PRI)
            ess = eval_stack(elig_wins[j_el]["le_win"], w["pks"], Z_SEC, W_SEC)
            elig_swap_map[(w["file"], w["t0"])] = (esp["1e"], esp["rz"], ess["1e"], ess["rz"])

    # Cross-file swapped-trigger null (next active window from a DIFFERENT file; original full-wave)
    pos_map = {(w["file"], w["t0"]): i for i, w in enumerate(active_wins)}
    rows = []
    for i, w in enumerate(active_wins):
        j = (i + 1) % N
        for step in range(1, N):
            cand = (i + step) % N
            if active_wins[cand]["file"] != w["file"]:
                j = cand
                break
        sp = eval_stack(active_wins[j]["le_win"], w["pks"], Z_PRI, W_PRI)
        ss = eval_stack(active_wins[j]["le_win"], w["pks"], Z_SEC, W_SEC)

        def check_adj(key):
            wr = w[key]
            if not wr["rz"]:
                return 0
            nxt_idx = pos_map.get((w["file"], w["t0"] + 30))
            if nxt_idx is None:
                return 0
            nr = active_wins[nxt_idx][key]
            if not nr["rz"]:
                return 0
            a1, a2 = sorted([p["lag_ms"] for p in wr["peaks"][:2]])
            b1, b2 = sorted([p["lag_ms"] for p in nr["peaks"][:2]])
            return int(abs(a1 - b1) <= 20.0 and abs(a2 - b2) <= 35.0)

        rp, rs, jp, js = w["rp"], w["rs"], w["jp"], w["js"]
        rows.append({
            "file": w["file"],
            "month": w["month"],
            "date": w["date"],
            "t0": w["t0"],
            "n_trig": w["n_trig"],
            "dom_ici_ms": w["dom_ici_ms"],
            "real_1e": rp["1e"],
            "real_2e": rp["2e"],
            "real_rz": rp["rz"],
            "lag1_ms": rp["peaks"][0]["lag_ms"] if len(rp["peaks"]) >= 1 else "",
            "z1": rp["peaks"][0]["z"] if len(rp["peaks"]) >= 1 else "",
            "lag2_ms": rp["peaks"][1]["lag_ms"] if len(rp["peaks"]) >= 2 else "",
            "z2": rp["peaks"][1]["z"] if len(rp["peaks"]) >= 2 else "",
            "r_m": rp["sol"]["r_m"] if rp["sol"] else "",
            "z_m": rp["sol"]["z_m"] if rp["sol"] else "",
            "err_m": rp["sol"]["err_m"] if rp["sol"] else "",
            "unique_bottom_zone": rp["uniq_b"],
            "n_zoneB": rp["nB"],
            "n_zoneC": rp["nC"],
            "jit_1e": jp["1e"],
            "jit_2e": jp["2e"],
            "jit_rz": jp["rz"],
            "swap_1e": sp["1e"],
            "swap_2e": sp["2e"],
            "swap_rz": sp["rz"],
            "adj_cont": check_adj("rp"),
            "sec_real_1e": rs["1e"],
            "sec_real_2e": rs["2e"],
            "sec_real_rz": rs["rz"],
            "sec_lag1_ms": rs["peaks"][0]["lag_ms"] if len(rs["peaks"]) >= 1 else "",
            "sec_lag2_ms": rs["peaks"][1]["lag_ms"] if len(rs["peaks"]) >= 2 else "",
            "sec_r_m": rs["sol"]["r_m"] if rs["sol"] else "",
            "sec_z_m": rs["sol"]["z_m"] if rs["sol"] else "",
            "sec_unique_bottom_zone": rs["uniq_b"],
            "sec_n_zoneB": rs["nB"],
            "sec_n_zoneC": rs["nC"],
            "sec_jit_1e": js["1e"],
            "sec_jit_rz": js["rz"],
            "sec_swap_1e": ss["1e"],
            "sec_swap_rz": ss["rz"],
            "sec_adj_cont": check_adj("rs"),
            "pol1_sec": w["pol1"],
            "pol2_sec": w["pol2"],
            "ipi_dir_ms": w["ipi_dir_ms"],
            "ipi_dir_snr": w["ipi_dir_snr"],
            "ipi_e1_ms": w["ipi_e1_ms"],
            "ipi_e1_snr": w["ipi_e1_snr"],
            "ipi_e2_ms": w["ipi_e2_ms"],
            "ipi_e2_snr": w["ipi_e2_snr"],
            "excl_w1_swap_1e": elig_swap_map[(w["file"], w["t0"])][0] if (w["file"], w["t0"]) in elig_swap_map else "",
            "excl_w1_swap_rz": elig_swap_map[(w["file"], w["t0"])][1] if (w["file"], w["t0"]) in elig_swap_map else "",
            "excl_w1_sec_swap_1e": elig_swap_map[(w["file"], w["t0"])][2] if (w["file"], w["t0"]) in elig_swap_map else "",
            "excl_w1_sec_swap_rz": elig_swap_map[(w["file"], w["t0"])][3] if (w["file"], w["t0"]) in elig_swap_map else "",
        })

    csv_path = os.path.join(OUT_DIR, "test_windows_wave2.csv")
    if rows:
        with open(csv_path, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)

    def summarize(tag, rk1, rkrz, jk1, jkrz, sk1, skrz, nbk, nck, adjk, rmk, l1k, l2k, is_primary=False):
        r1 = sum(r[rk1] for r in rows)
        rrz = sum(r[rkrz] for r in rows)
        j1 = sum(r[jk1] for r in rows)
        jrz = sum(r[jkrz] for r in rows)
        s1 = sum(r[sk1] for r in rows)
        srz = sum(r[skrz] for r in rows)
        nB = sum(r[nbk] for r in rows)
        nC = sum(r[nck] for r in rows)
        adj = sum(r[adjk] for r in rows)
        months_rz = sorted({r["month"] for r in rows if r[rkrz] == 1})

        # Window-level paired McNemar
        rj_only = sum(1 for r in rows if r[rkrz] == 1 and r[jkrz] == 0)
        jr_only = sum(1 for r in rows if r[rkrz] == 0 and r[jkrz] == 1)
        rs_only = sum(1 for r in rows if r[rkrz] == 1 and r[skrz] == 0)
        sr_only = sum(1 for r in rows if r[rkrz] == 0 and r[skrz] == 1)
        p_jit = mcnemar_one_sided(rj_only, jr_only)
        p_swp = mcnemar_one_sided(rs_only, sr_only)
        rat_jit = rrz / jrz if jrz > 0 else float("inf")
        rat_swp = rrz / srz if srz > 0 else float("inf")

        # File/encounter-level paired McNemar
        by_file = defaultdict(lambda: [0, 0, 0])
        for r in rows:
            fn = r["file"]
            if r[rkrz] == 1:
                by_file[fn][0] = 1
            if r[jkrz] == 1:
                by_file[fn][1] = 1
            if r[skrz] == 1:
                by_file[fn][2] = 1
        n_act_files = len({r["file"] for r in rows})
        f_real = sum(v[0] for v in by_file.values())
        f_jit = sum(v[1] for v in by_file.values())
        f_swp = sum(v[2] for v in by_file.values())
        f_rj = sum(1 for v in by_file.values() if v[0] == 1 and v[1] == 0)
        f_jr = sum(1 for v in by_file.values() if v[0] == 0 and v[1] == 1)
        f_rs = sum(1 for v in by_file.values() if v[0] == 1 and v[2] == 0)
        f_sr = sum(1 for v in by_file.values() if v[0] == 0 and v[2] == 1)
        pf_jit = mcnemar_one_sided(f_rj, f_jr)
        pf_swp = mcnemar_one_sided(f_rs, f_sr)

        # Zone B vs Zone C exact binomial (null p0 = 632 / 1052)
        p0_B = 632.0 / (632.0 + 420.0)
        p_zone = float(binomtest(nB, nB + nC, p0_B, alternative="greater").pvalue) if (nB + nC) > 0 else 1.0
        rate_B = nB / 6.32
        rate_C = nC / 4.20

        # LOMO
        all_months = sorted({r["month"] for r in rows})
        lomo_min_exc_jit = None
        lomo_min_rat_jit = None
        lomo_min_exc_swp = None
        lomo_min_rat_swp = None
        for m in all_months:
            sub = [r for r in rows if r["month"] != m]
            sr_ = sum(r[rkrz] for r in sub)
            sj_ = sum(r[jkrz] for r in sub)
            ss_ = sum(r[skrz] for r in sub)
            ej = sr_ - sj_
            es = sr_ - ss_
            rj = sr_ / sj_ if sj_ > 0 else float("inf")
            rs_ = sr_ / ss_ if ss_ > 0 else float("inf")
            lomo_min_exc_jit = ej if lomo_min_exc_jit is None else min(lomo_min_exc_jit, ej)
            lomo_min_rat_jit = rj if lomo_min_rat_jit is None else min(lomo_min_rat_jit, rj)
            lomo_min_exc_swp = es if lomo_min_exc_swp is None else min(lomo_min_exc_swp, es)
            lomo_min_rat_swp = rs_ if lomo_min_rat_swp is None else min(lomo_min_rat_swp, rs_)

        # Adjacent-window continuity vs cross-file non-adjacent real_rz pair match rate
        rz_rows = [r for r in rows if r[rkrz] == 1]
        rz_pos = {(r["file"], r["t0"]) for r in rz_rows}
        n_adj_elig = sum(1 for r in rz_rows if (r["file"], r["t0"] + 30) in pos_map)
        xfile_match = 0
        xfile_total = 0
        for a_i in range(len(rz_rows)):
            ra = rz_rows[a_i]
            a1, a2 = sorted([float(ra[l1k]), float(ra[l2k])])
            for b_i in range(a_i + 1, len(rz_rows)):
                rb = rz_rows[b_i]
                if rb["file"] == ra["file"]:
                    continue
                b1, b2 = sorted([float(rb[l1k]), float(rb[l2k])])
                xfile_total += 1
                if abs(a1 - b1) <= 20.0 and abs(a2 - b2) <= 35.0:
                    xfile_match += 1
        xfile_pct = 100.0 * xfile_match / xfile_total if xfile_total > 0 else 0.0

        # Solver bound audit (r_m >= 19990.0)
        bound_hits = sum(1 for r in rz_rows if float(r[rmk]) >= 19990.0)
        interior_hits = rrz - bound_hits

        g1 = (
            rrz >= 20
            and len(months_rz) >= 4
            and p_jit < 0.01
            and rat_jit >= 5.0
            and p_swp < 0.01
            and rat_swp >= 5.0
            and (lomo_min_exc_jit or 0) > 0
            and (lomo_min_rat_jit or 0) >= 3.0
            and (lomo_min_exc_swp or 0) > 0
            and (lomo_min_rat_swp or 0) >= 3.0
            and f_real >= 10
            and pf_jit < 0.01
            and pf_swp < 0.01
        )
        g2 = (rate_B > rate_C) and (p_zone < 0.01)

        # UTC-date-grouped and Wave-1-date-excluded paired exact McNemar
        w1_dates = set()
        w1_man_path = os.path.join(OUT_DIR, "manifest.csv")
        if os.path.exists(w1_man_path):
            with open(w1_man_path, newline="") as wf:
                w1_dates = {mr["date"] for mr in csv.DictReader(wf)}

        def date_stats(sub_rows, swap_key):
            ad = sorted({r["date"] for r in sub_rows})
            dr = {r["date"] for r in sub_rows if r[rkrz] == 1}
            dj = {r["date"] for r in sub_rows if r[jkrz] == 1}
            ds = {r["date"] for r in sub_rows if int(r[swap_key]) == 1}
            pj = mcnemar_one_sided(len(dr - dj), len(dj - dr))
            ps = mcnemar_one_sided(len(dr - ds), len(ds - dr))
            return len(ad), len(dr), len(dj), pj, len(ds), ps

        nad, ndr, ndj, pdj, nds, pds = date_stats(rows, skrz)
        excl_sk = "excl_w1_swap_rz" if is_primary else "excl_w1_sec_swap_rz"
        sub_excl = [r for r in rows if r["date"] not in w1_dates]
        ex_nad, ex_ndr, ex_ndj, ex_pdj, ex_nds, ex_pds = date_stats(sub_excl, excl_sk)
        ex_rw = sum(r[rkrz] for r in sub_excl)
        ex_jw = sum(r[jkrz] for r in sub_excl)
        ex_sw = sum(int(r[excl_sk]) for r in sub_excl)
        ex_w_rs = sum(1 for r in sub_excl if r[rkrz] == 1 and int(r[excl_sk]) == 0)
        ex_w_sr = sum(1 for r in sub_excl if r[rkrz] == 0 and int(r[excl_sk]) == 1)
        ex_pw_s = mcnemar_one_sided(ex_w_rs, ex_w_sr)

        lines = [
            f"--- {tag} ---",
            f"  active_windows : {N}",
            f"  real 1e / rz   : {r1}/{N} ({100*r1/max(1,N):.1f}%) / {rrz}/{N} ({100*rrz/max(1,N):.1f}%) across {len(months_rz)} months {months_rz}",
            f"  jitter 1e / rz : {j1}/{N} ({100*j1/max(1,N):.1f}%) / {jrz}/{N} ({100*jrz/max(1,N):.1f}%)  [real_only={rj_only}, jit_only={jr_only}, ratio={rat_jit:.2f}x, p={p_jit:.3e}]",
            f"  swap 1e / rz   : {s1}/{N} ({100*s1/max(1,N):.1f}%) / {srz}/{N} ({100*srz/max(1,N):.1f}%)  [real_only={rs_only}, swap_only={sr_only}, ratio={rat_swp:.2f}x, p={p_swp:.3e}]",
            f"  spaced files   : real={f_real}/{n_act_files} | jit={f_jit}/{n_act_files} [ro={f_rj}, jo={f_jr}, p={pf_jit:.3e}] | swap={f_swp}/{n_act_files} [ro={f_rs}, so={f_sr}, p={pf_swp:.3e}]",
            f"  UTC dates (all): real={ndr}/{nad} | jit={ndj}/{nad} (p={pdj:.3e}) | swap={nds}/{nad} (p={pds:.3e})",
            f"  excl W1 dates  : wins={ex_rw}/{len(sub_excl)} (jit={ex_jw}, elig_swap={ex_sw} p={ex_pw_s:.3e}) | dates={ex_ndr}/{ex_nad} (jit={ex_ndj} p={ex_pdj:.3e}, elig_swap={ex_nds} p={ex_pds:.3e})",
            f"  LOMO min exc/rat vs jitter : {lomo_min_exc_jit} / {lomo_min_rat_jit:.2f}x",
            f"  LOMO min exc/rat vs swap   : {lomo_min_exc_swp} / {lomo_min_rat_swp:.2f}x",
            f"  Zone B [1120..1752] (632ms): {nB} ({rate_B:.2f} per 100ms)",
            f"  Zone C [1780..2200] (420ms): {nC} ({rate_C:.2f} per 100ms)  [exact binom p={p_zone:.4e}, p0={p0_B:.4f}]",
            f"  Adj-window continuity (rz) : {adj}/{rrz} ({100*adj/max(1,rrz):.1f}%) [elig={n_adj_elig}] vs xfile pairs {xfile_match}/{xfile_total} ({xfile_pct:.2f}%)",
            f"  Solver bound (r>=19990 m)  : {bound_hits}/{rrz} bound hits | interior={interior_hits}/{rrz}",
            f"  Gate 1 (win+enc excess)    : {'PASS' if g1 else 'FAIL'}",
            f"  Gate 2 (Zone B > Zone C)   : {'PASS' if g2 else 'FAIL'}",
            f"  OVERALL                    : {'PASS' if (g1 and g2) else ('PARTIAL' if g1 else 'FAIL')}",
        ]
        return lines

    act_files_set = {r["file"] for r in rows}
    elapsed_tot = time.time() - t_start
    out_lines = [
        "FRAM F5-17 Mid-Water Three-Ear Wave 2 Blind Test Results",
        f"Plan commit: {PLAN_COMMIT}  |  Files selected: {len(manifest)}  |  Decode errors: {len(errors)}  |  Min gap: {min_gap_s / 3600.0:.2f} h",
        f"Files with >=1 active 30s window: {len(act_files_set)}/{len(manifest)}",
        f"Total active 30s windows: {N}  |  Elapsed: {elapsed_tot:.1f} s  |  Jitter seed: {JITTER_SEED}",
        "",
    ]
    out_lines += summarize(
        "PRIMARY (z >= 7.5, w <= 7 ms)",
        "real_1e", "real_rz", "jit_1e", "jit_rz", "swap_1e", "swap_rz",
        "n_zoneB", "n_zoneC", "adj_cont", "r_m", "lag1_ms", "lag2_ms", is_primary=True,
    )
    out_lines.append("")
    out_lines += summarize(
        "SECONDARY SENSITIVITY (z >= 6.5, w <= 7 ms)",
        "sec_real_1e", "sec_real_rz", "sec_jit_1e", "sec_jit_rz", "sec_swap_1e", "sec_swap_rz",
        "sec_n_zoneB", "sec_n_zoneC", "sec_adj_cont", "sec_r_m", "sec_lag1_ms", "sec_lag2_ms", is_primary=False,
    )
    out_lines.append("")

    # Descriptive polarity & cross-echo IPI diagnostics
    pol1s = [float(r["pol1_sec"]) for r in rows if r["pol1_sec"] != ""]
    if pol1s:
        out_lines.append(
            f"Descriptive Hilbert-peak polarity (sec 1st echo, n={len(pol1s)}): "
            f"median={np.median(pol1s):.4f}, frac_neg={np.mean(np.array(pol1s) < 0):.3f}"
        )

    def ipi_diff_stats(rows_in, ek, esnrk):
        diffs = []
        for r in rows_in:
            if r["real_rz"] != 1:
                continue
            if r["ipi_dir_ms"] == "" or r[ek] == "":
                continue
            if float(r["ipi_dir_snr"]) >= 2.0 and float(r[esnrk]) >= 2.0:
                diffs.append(abs(float(r[ek]) - float(r["ipi_dir_ms"])))
        if not diffs:
            return "n=0"
        arr = np.array(diffs)
        return f"n={len(arr)}, median_abs_diff={np.median(arr):.3f} ms, frac_le_0.5ms={np.mean(arr <= 0.5):.3f}"

    out_lines.append(
        f"Descriptive cross-echo cepstrum IPI (pri rz, SNR>=2.0): "
        f"E1 vs Dir [{ipi_diff_stats(rows, 'ipi_e1_ms', 'ipi_e1_snr')}] | "
        f"E2 vs Dir [{ipi_diff_stats(rows, 'ipi_e2_ms', 'ipi_e2_snr')}]"
    )
    out_lines.append("")
    out_lines.append("Monthly breakdown (files / act_files / act_wins / pri_rz / pri_rz_files / sec_rz / pri_B / pri_C / sec_B / sec_C):")
    for m in sorted({r["month"] for r in manifest}):
        m_files = sum(1 for x in manifest if x["month"] == m)
        sub = [r for r in rows if r["month"] == m]
        af = len({r["file"] for r in sub})
        prf = len({r["file"] for r in sub if r["real_rz"] == 1})
        out_lines.append(
            f"  {m}: files={m_files:2d}  act_files={af:2d}  act={len(sub):3d}  "
            f"pri_rz={sum(r['real_rz'] for r in sub):2d} ({prf:2d}f)  "
            f"sec_rz={sum(r['sec_real_rz'] for r in sub):2d}  "
            f"pri_B={sum(r['n_zoneB'] for r in sub):2d}  pri_C={sum(r['n_zoneC'] for r in sub):2d}  "
            f"sec_B={sum(r['sec_n_zoneB'] for r in sub):2d}  sec_C={sum(r['sec_n_zoneC'] for r in sub):2d}"
        )
    if errors:
        out_lines.append("\nErrors:")
        for e in errors:
            out_lines.append(f"  {e['file']}: {e['error']}")

    res_txt = "\n".join(out_lines) + "\n"
    with open(os.path.join(OUT_DIR, "results_wave2.txt"), "w") as f:
        f.write(res_txt)
    print("\n" + res_txt, flush=True)


if __name__ == "__main__":
    main()
