#!/usr/bin/env python3
"""Stream/extract 4-channel vertical-array sperm whale tracks from WHOI/BOEM SHRU FLACs.

Outputs compact per-minute track summaries (tracks-minute.csv) and optional
per-file metadata/SHA-256 checksums. Raw FLACs are stored only in an external
work directory and deleted immediately after extraction when --delete-raw is set.
"""
from __future__ import annotations

import argparse
import base64
import csv
import datetime as dt
import hashlib
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from typing import Any

import numpy as np
import soundfile as sf
from scipy.signal import butter, find_peaks, sosfiltfilt

# Frozen physical and algorithmic constants (must match plan.md)
EXPECTED_SR = 9766
Z_M = np.array([0.0, 25.0, 75.0, 100.0], dtype=np.float64)  # 175, 200, 250, 275 m
SOUND_SPEED = 1500.0
BLOCK_S = 300
MIN_TAIL_S = 10
BAND_SW = (2000.0, 4600.0)
BAND_LF = (20.0, 200.0)
ENV_WIN = 7
THR_SIGMA = 6.5
REFRACT_S = 0.018
MAX_D03_S = 0.072
TOL_MID_S = 0.0020
MAX_ABS_SIN_EL = 0.85
MAX_RMS_MS = 0.85
LF_THR_MULT = 8.0
LF_MIN_SEP_S = 4.0
HIGH_AIRGUN_PM = 3.0
PLACEBO_SHIFT_S = 1.037

# Causal tracker & species screen (calibrated on dev 2018-07-07 before any holdout)
TRK_MAX_DT_S = 20.0
TRK_MAX_DSEL = 0.025
TRK_EMA_ALPHA = 0.15
TRK_MIN_DUR_S = 120.0
TRK_MIN_CLICKS = 40
TRK_ICI_LO = 0.25
TRK_ICI_HI = 1.80
TRK_GAP_LO = 0.04
TRK_GAP_HI = 4.00
TRK_MAX_HILO_DB = -5.0

# Echo veto
ECHO_BIN_S = 60.0
ECHO_MIN_CLICKS = 10
ECHO_HALF_MS = 500.0
ECHO_STEP_MS = 4.0
ECHO_BIN_PEAK_MIN = 10
ECHO_BIN_ENRICH_MIN = 5.0
ECHO_POOL_PEAK_MIN = 20
ECHO_POOL_ENRICH_MIN = 4.0

# Minute grid & causal propagation guard
GUARD_S = 5.0
VALID_ICI_LO = 0.15
VALID_ICI_HI = 2.50

GCS_BASE = "https://storage.googleapis.com/noaa-passive-bioacoustic/"


def sha256_and_md5(path: Path) -> tuple[str, str]:
    h256 = hashlib.sha256()
    hmd5 = hashlib.md5()
    with open(path, "rb") as f:
        while chunk := f.read(8 * 1024 * 1024):
            h256.update(chunk)
            hmd5.update(chunk)
    return h256.hexdigest(), base64.b64encode(hmd5.digest()).decode("ascii")


def download_gcs(gcs_path: str, dest: Path, retries: int = 3) -> None:
    url = GCS_BASE + gcs_path
    tmp = dest.with_suffix(".part")
    for attempt in range(1, retries + 1):
        try:
            subprocess.run(
                ["curl", "-fLsS", "--retry", "2", "--max-time", "600", url, "-o", str(tmp)],
                check=True,
            )
            tmp.rename(dest)
            return
        except Exception as exc:
            if tmp.exists():
                tmp.unlink()
            if attempt == retries:
                raise RuntimeError(f"Download failed after {retries} attempts: {url}: {exc}") from exc
            time.sleep(2 * attempt)


def _iter_sf(flac_path: Path, block_frames: int):
    with sf.SoundFile(str(flac_path)) as f:
        while True:
            x = f.read(frames=block_frames, dtype="float32", always_2d=True)
            if len(x) == 0:
                break
            yield x


def _iter_ffmpeg(flac_path: Path, block_frames: int):
    # IMPORTANT: Do NOT pass `-ac 4`, which causes ffmpeg to remix quad -> 4.0/3.1 and zero Ch3!
    # Verified bit-exact (max_diff = 0.00e+00) against soundfile on SHRU_2018_0707_065929.flac.
    cmd = ["ffmpeg", "-v", "error", "-i", str(flac_path), "-f", "f32le", "-acodec", "pcm_f32le", "-"]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    assert proc.stdout is not None
    bpf = 4 * 4
    chunk_bytes = block_frames * bpf
    try:
        while True:
            buf = bytearray()
            while len(buf) < chunk_bytes:
                part = proc.stdout.read(chunk_bytes - len(buf))
                if not part:
                    break
                buf.extend(part)
            if not buf:
                break
            n_frames = len(buf) // bpf
            if n_frames == 0:
                break
            yield np.frombuffer(bytes(buf[: n_frames * bpf]), dtype="<f4").reshape(n_frames, 4).copy()
    finally:
        proc.stdout.close()
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"ffmpeg exited with code {rc} on {flac_path.name}")


def extract_clicks_from_file(
    flac_path: Path, placebo_shift_s: float = 0.0, placebo_stagger: bool = False
) -> tuple[np.ndarray, dict[int, tuple[float, int]], dict[str, Any]]:
    """Return click array (t_s, sin_el, rms_ms, snr, hilo_db), block LF stats, and QC."""
    info = sf.info(str(flac_path))
    sr = int(info.samplerate)
    if info.channels != 4 or abs(sr - EXPECTED_SR) > 2:
        raise ValueError(f"Unexpected format for {flac_path.name}: sr={sr}, ch={info.channels}")

    # Fast check: we can decode directly via ffmpeg (bit-exact with soundfile, handles libsndfile FLAC quirks cleanly).

    sos_sw = butter(4, BAND_SW, btype="bandpass", fs=sr, output="sos")
    sos_lf = butter(4, BAND_LF, btype="bandpass", fs=sr, output="sos")
    env_win = np.ones(ENV_WIN, dtype=np.float32) / float(ENV_WIN)
    refract = int(REFRACT_S * sr)
    lf_sep = int(LF_MIN_SEP_S * sr)
    zz = float(np.dot(Z_M, Z_M))
    han = np.hanning(64).astype(np.float32)
    freqs = np.fft.rfftfreq(64, 1.0 / sr)
    f_lo = (freqs >= 1900.0) & (freqs < 3200.0)
    f_hi = (freqs >= 3200.0) & (freqs <= 4650.0)

    all_hits: list[tuple[float, float, float, float, float]] = []
    block_lf: dict[int, tuple[float, int]] = {}
    raw_pks_ch0 = 0
    n_blocks = 0
    shift_samp = int(round(placebo_shift_s * sr))
    decoder_used = "soundfile"

    def _run_decode(mode: str):
        nonlocal all_hits, block_lf, raw_pks_ch0, n_blocks, decoder_used
        all_hits = []
        block_lf = {}
        raw_pks_ch0 = 0
        n_blocks = 0
        decoder_used = mode
        if mode == "soundfile":
            gen = _iter_sf(flac_path, BLOCK_S * sr)
        else:
            gen = _iter_ffmpeg(flac_path, BLOCK_S * sr)
        s0 = 0.0
        for x in gen:
            dur = len(x) / sr
            if dur < MIN_TAIL_S:
                break
            n_blocks += 1

            # LF airgun monitor on unshifted Ch0
            lf = sosfiltfilt(sos_lf, x[:, 0])
            lfm = float(np.median(np.abs(lf[::16])))
            lfp, _ = find_peaks(np.abs(lf), height=lfm * LF_THR_MULT, distance=lf_sep)
            lf_rate_pm = len(lfp) / (dur / 60.0)
            is_high_ag = 1 if lf_rate_pm >= HIGH_AIRGUN_PM else 0
            m_start = int(s0 // 60)
            m_end = int((s0 + dur) // 60) + 1
            for mb in range(m_start, m_end):
                block_lf[mb] = (lf_rate_pm, is_high_ag)

            y = sosfiltfilt(sos_sw, x, axis=0)
            if placebo_stagger:
                y = y.copy()
                y[:, 1] = np.roll(y[:, 1], int(round(0.413 * sr)))
                y[:, 2] = np.roll(y[:, 2], int(round(1.197 * sr)))
                y[:, 3] = np.roll(y[:, 3], int(round(2.731 * sr)))
            elif shift_samp != 0:
                y = y.copy()
                y[:, 3] = np.roll(y[:, 3], shift_samp)

            env = np.empty_like(y)
            for ch in range(4):
                y2 = y[:, ch] * y[:, ch]
                env[:, ch] = np.sqrt(np.convolve(y2, env_win, mode="same") + 1e-20)

            med = np.median(env[::16], axis=0)
            mad = np.median(np.abs(env[::16] - med), axis=0) * 1.4826
            thr = med + THR_SIGMA * mad

            pks = []
            for ch in range(4):
                pk, _ = find_peaks(env[:, ch], height=thr[ch], distance=refract)
                pks.append(pk)
            raw_pks_ch0 += len(pks[0])

            if min(len(p) for p in pks) > 0:
                t0s = pks[0] / sr
                t1s = pks[1] / sr
                t2s = pks[2] / sr
                t3s = pks[3] / sr
                lo3 = np.searchsorted(t3s, t0s - MAX_D03_S)
                hi3 = np.searchsorted(t3s, t0s + MAX_D03_S)
                for i in range(len(t0s)):
                    a, b = int(lo3[i]), int(hi3[i])
                    if a >= b:
                        continue
                    t0 = float(t0s[i])
                    best = None
                    for j in range(a, b):
                        d03 = float(t3s[j]) - t0
                        pred1 = t0 + 0.25 * d03
                        pred2 = t0 + 0.75 * d03
                        k1 = int(np.searchsorted(t1s, pred1))
                        best_d1 = 1e9
                        t1 = 0.0
                        for kk in (k1 - 1, k1):
                            if 0 <= kk < len(t1s):
                                dd = abs(float(t1s[kk]) - pred1)
                                if dd < best_d1:
                                    best_d1 = dd
                                    t1 = float(t1s[kk])
                        if best_d1 > TOL_MID_S:
                            continue
                        k2 = int(np.searchsorted(t2s, pred2))
                        best_d2 = 1e9
                        t2 = 0.0
                        for kk in (k2 - 1, k2):
                            if 0 <= kk < len(t2s):
                                dd = abs(float(t2s[kk]) - pred2)
                                if dd < best_d2:
                                    best_d2 = dd
                                    t2 = float(t2s[kk])
                        if best_d2 > TOL_MID_S:
                            continue
                        taus = np.array([0.0, t1 - t0, t2 - t0, float(t3s[j]) - t0], dtype=np.float64)
                        se = float(np.dot(Z_M, taus) * SOUND_SPEED / zz)
                        if abs(se) > MAX_ABS_SIN_EL:
                            continue
                        rms_ms = float(np.sqrt(np.mean((taus - Z_M * se / SOUND_SPEED) ** 2)) * 1000.0)
                        if rms_ms <= MAX_RMS_MS and (best is None or rms_ms < best[2]):
                            best = (s0 + t0, se, rms_ms, int(pks[0][i]))
                    if best is not None:
                        p = best[3]
                        if 32 <= p < len(y) - 32:
                            sp = np.abs(np.fft.rfft(y[p - 32 : p + 32, 0] * han)) ** 2
                            e_lo = float(sp[f_lo].sum())
                            e_hi = float(sp[f_hi].sum())
                            hilo_db = float(10.0 * np.log10((e_hi + 1e-18) / (e_lo + 1e-18)))
                        else:
                            hilo_db = 0.0
                        snr = float((env[p, 0] - med[0]) / (mad[0] + 1e-12))
                        all_hits.append((best[0], best[1], best[2], snr, hilo_db))

            s0 += dur

    _run_decode("ffmpeg")

    arr = np.array(all_hits, dtype=np.float64) if all_hits else np.zeros((0, 5), dtype=np.float64)
    qc = {
        "sr": sr,
        "duration_s": round(float(info.duration), 2),
        "decoder": decoder_used,
        "n_blocks": n_blocks,
        "raw_pks_ch0": raw_pks_ch0,
        "coherent_clicks": int(len(arr)),
        "rms_ms_med": round(float(np.median(arr[:, 2])), 4) if len(arr) else None,
        "hilo_db_med": round(float(np.median(arr[:, 4])), 2) if len(arr) else None,
        "lf_high_blocks": int(sum(1 for _, (_, hi) in block_lf.items() if hi)),
    }
    return arr, block_lf, qc


def causal_track_and_filter(clicks: np.ndarray) -> tuple[list[dict[str, Any]], dict[str, int]]:
    """Online causal elevation clustering + sperm-whale track filter."""
    if len(clicks) == 0:
        return [], {"total_tracks": 0, "passing_tracks": 0, "echo_vetoed_pairs": 0}

    # Each track: [id, ema_se, last_t, list_of_indices]
    tracks: list[list[Any]] = []
    active_ids: list[int] = []
    for idx in range(len(clicks)):
        t = float(clicks[idx, 0])
        se = float(clicks[idx, 1])
        # Prune inactive
        new_active = []
        best_tid = None
        best_diff = TRK_MAX_DSEL + 1e-9
        for tid in active_ids:
            tr = tracks[tid]
            if t - tr[2] <= TRK_MAX_DT_S:
                new_active.append(tid)
                diff = abs(se - tr[1])
                if diff <= TRK_MAX_DSEL and diff < best_diff:
                    best_diff = diff
                    best_tid = tid
        active_ids = new_active
        if best_tid is not None:
            tr = tracks[best_tid]
            tr[1] = (1.0 - TRK_EMA_ALPHA) * tr[1] + TRK_EMA_ALPHA * se
            tr[2] = t
            tr[3].append(idx)
        else:
            tid = len(tracks)
            tracks.append([tid, se, t, [idx]])
            active_ids.append(tid)

    passing: list[dict[str, Any]] = []
    for tr in tracks:
        idxs = tr[3]
        if len(idxs) < TRK_MIN_CLICKS:
            continue
        sub = clicks[idxs]
        dur = float(sub[-1, 0] - sub[0, 0])
        if dur < TRK_MIN_DUR_S:
            continue
        icis = np.diff(sub[:, 0])
        icis_ok = icis[(icis >= TRK_GAP_LO) & (icis <= TRK_GAP_HI)]
        if len(icis_ok) < 10:
            continue
        med_ici = float(np.median(icis_ok))
        if not (TRK_ICI_LO <= med_ici <= TRK_ICI_HI):
            continue
        med_hilo = float(np.median(sub[:, 4]))
        if med_hilo > TRK_MAX_HILO_DB:
            continue
        passing.append({
            "track_id": int(tr[0]),
            "clicks": sub,
            "duration_s": dur,
            "med_ici": med_ici,
            "med_hilo_db": med_hilo,
        })

    # Pairwise lag-lock echo veto
    edges = np.arange(-ECHO_HALF_MS, ECHO_HALF_MS + ECHO_STEP_MS, ECHO_STEP_MS)
    n_bins = len(edges) - 1
    vetoed_pairs: list[tuple[int, int]] = []
    for i in range(len(passing)):
        ti = passing[i]["clicks"][:, 0]
        for j in range(i + 1, len(passing)):
            tj = passing[j]["clicks"][:, 0]
            ov_lo = max(float(ti[0]), float(tj[0]))
            ov_hi = min(float(ti[-1]), float(tj[-1]))
            if ov_hi - ov_lo < ECHO_BIN_S:
                continue
            pool_hist = np.zeros(n_bins, dtype=np.int64)
            is_echo = False
            b0 = ov_lo
            while b0 < ov_hi:
                b1 = b0 + ECHO_BIN_S
                ai = ti[(ti >= b0) & (ti < b1)]
                aj = tj[(tj >= b0) & (tj < b1)]
                if len(ai) >= ECHO_MIN_CLICKS and len(aj) >= ECHO_MIN_CLICKS:
                    dts = []
                    for ta in ai:
                        lo = int(np.searchsorted(aj, ta - ECHO_HALF_MS / 1000.0))
                        hi = int(np.searchsorted(aj, ta + ECHO_HALF_MS / 1000.0))
                        if hi > lo:
                            dts.extend(((aj[lo:hi] - ta) * 1000.0).tolist())
                    if dts:
                        h, _ = np.histogram(dts, bins=edges)
                        pool_hist += h
                        pk = int(h.max())
                        mn = max(float(len(dts)) / n_bins, 0.25)
                        if pk >= ECHO_BIN_PEAK_MIN and pk >= ECHO_BIN_ENRICH_MIN * mn:
                            is_echo = True
                            break
                b0 = b1
            if not is_echo and pool_hist.sum() > 0:
                pk = int(pool_hist.max())
                mn = max(float(pool_hist.sum()) / n_bins, 0.5)
                if pk >= ECHO_POOL_PEAK_MIN and pk >= ECHO_POOL_ENRICH_MIN * mn:
                    is_echo = True
            if is_echo:
                vetoed_pairs.append((passing[i]["track_id"], passing[j]["track_id"]))

    stats = {
        "total_tracks": len(tracks),
        "passing_tracks": len(passing),
        "echo_vetoed_pairs": len(vetoed_pairs),
        "echo_pairs_list": vetoed_pairs,
    }
    return passing, stats


def summarize_minutes(
    panel: str,
    deployment: str,
    date: str,
    fname: str,
    start_utc_iso: str,
    passing: list[dict[str, Any]],
    block_lf: dict[int, tuple[float, int]],
) -> list[dict[str, Any]]:
    """Aggregate each passing track onto UTC-aligned 60 s bins.

    Note: row ``m`` stores unguarded stats over ``[m*60, (m+1)*60)`` and guarded
    stats (``g_*``) over ``[m*60 + GUARD_S, (m+1)*60 + GUARD_S)``. For a decision
    at the end of minute ``m`` (``t0 = (m+1)*60``), the planned next-minute target
    ``[t0 + GUARD_S, t0 + 60 + GUARD_S)`` is row ``m + 1``'s ``g_*`` columns.
    """
    t_epoch0 = dt.datetime.fromisoformat(start_utc_iso).timestamp()
    rows: list[dict[str, Any]] = []
    for tr in passing:
        arr = tr["clicks"]
        tid = tr["track_id"]
        ts = arr[:, 0]
        ses = arr[:, 1]
        rmss = arr[:, 2]
        snrs = arr[:, 3]
        hilos = arr[:, 4]
        ts_utc = t_epoch0 + ts
        m_min = int(np.floor(ts_utc[0] / 60.0))
        m_max = int(np.floor(ts_utc[-1] / 60.0))
        for m in range(m_min, m_max + 1):
            lo_utc = m * 60.0
            hi_utc = lo_utc + 60.0
            i0 = int(np.searchsorted(ts_utc, lo_utc, side="left"))
            i1 = int(np.searchsorted(ts_utc, hi_utc, side="left"))
            # Guarded bin for row m: [m*60+5, (m+1)*60+5); decision at end of m targets row m+1's g_* ([t0+5, t0+65))
            g0 = int(np.searchsorted(ts_utc, lo_utc + GUARD_S, side="left"))
            g1 = int(np.searchsorted(ts_utc, hi_utc + GUARD_S, side="left"))
            if i1 - i0 == 0 and g1 - g0 == 0:
                continue

            def win_stats(a: int, b: int) -> tuple[int, int, str, str, str, str, str, str, str]:
                n_c = b - a
                if n_c == 0:
                    return 0, 0, "", "", "", "", "", "", ""
                wt = ts_utc[a:b]
                wse = ses[a:b]
                wsnr = snrs[a:b]
                whilo = hilos[a:b]
                wrms = rmss[a:b]
                if n_c >= 2:
                    dt_s = np.diff(wt)
                    ok = dt_s[(dt_s >= VALID_ICI_LO) & (dt_s <= VALID_ICI_HI)]
                    n_ok = int(len(ok))
                    med_l = f"{float(np.median(np.log(ok))):.5f}" if n_ok else ""
                    max_g = f"{float(dt_s.max()):.2f}"
                else:
                    n_ok, med_l, max_g = 0, "", ""
                se_med = f"{float(np.median(wse)):.5f}"
                se_iqr = f"{float(np.percentile(wse, 75) - np.percentile(wse, 25)):.5f}"
                bin_start = lo_utc if (a == i0 and b == i1) else (lo_utc + GUARD_S)
                last_off = f"{float(wt[-1] - bin_start):.2f}"
                return (
                    n_c,
                    n_ok,
                    med_l,
                    se_med,
                    se_iqr,
                    f"{float(np.median(wsnr)):.2f}",
                    f"{float(np.median(whilo)):.2f}",
                    last_off,
                    max_g,
                    f"{float(np.median(wrms)):.3f}",
                )

            c_st = win_stats(i0, i1)
            g_st = win_stats(g0, g1)
            file_min = int(max(0, (lo_utc - t_epoch0) // 60))
            lf_rate, high_ag = block_lf.get(file_min, (0.0, 0))
            rows.append({
                "panel": panel,
                "deployment": deployment,
                "date": date,
                "file": fname,
                "epoch_min": m,
                "track_id": tid,
                "n_clicks": c_st[0],
                "n_valid_ici": c_st[1],
                "med_log_ici": c_st[2],
                "sin_el_med": c_st[3],
                "sin_el_iqr": c_st[4],
                "med_snr": c_st[5],
                "med_hilo_db": c_st[6],
                "last_click_offset_s": c_st[7],
                "max_gap_s": c_st[8] if len(c_st) > 8 else "",
                "rms_ms_med": c_st[9] if len(c_st) > 9 else "",
                "g_n_clicks": g_st[0],
                "g_n_valid_ici": g_st[1],
                "g_med_log_ici": g_st[2],
                "g_sin_el_med": g_st[3],
                "lf_rate_pm": f"{lf_rate:.2f}",
                "high_airgun": high_ag,
            })
    return rows


def process_one(
    row: dict[str, str],
    work_dir: Path,
    out_dir: Path,
    delete_raw: bool,
    run_placebo: bool,
) -> dict[str, Any]:
    t0 = time.time()
    fname = row["file"]
    flac_path = work_dir / fname
    out_json = out_dir / f"{row['panel']}__{fname}.json"
    if out_json.exists():
        return json.loads(out_json.read_text())

    downloaded = False
    if not flac_path.exists():
        download_gcs(row["gcs_path"], flac_path)
        downloaded = True

    sha256, md5_b64 = sha256_and_md5(flac_path)
    expected_md5 = row.get("md5_b64", "")
    md5_ok = (md5_b64 == expected_md5) if expected_md5 else None
    if md5_ok is False:
        raise RuntimeError(f"MD5 mismatch for {fname}: got {md5_b64}, expected {expected_md5}")

    clicks, block_lf, qc = extract_clicks_from_file(flac_path, placebo_shift_s=0.0)
    passing, trk_stats = causal_track_and_filter(clicks)
    min_rows = summarize_minutes(
        row["panel"], row["deployment"], row["date"], fname, row["start_utc"], passing, block_lf
    )

    placebo_info = None
    if run_placebo:
        p_clicks, _, p_qc = extract_clicks_from_file(flac_path, placebo_shift_s=PLACEBO_SHIFT_S)
        _, p_stats = causal_track_and_filter(p_clicks)
        collapse = 1.0 - (p_qc["coherent_clicks"] / max(qc["coherent_clicks"], 1))
        ps_clicks, _, ps_qc = extract_clicks_from_file(flac_path, placebo_stagger=True)
        _, ps_stats = causal_track_and_filter(ps_clicks)
        ps_collapse = 1.0 - (ps_qc["coherent_clicks"] / max(qc["coherent_clicks"], 1))
        placebo_info = {
            "ch3_shift_s": PLACEBO_SHIFT_S,
            "ch3_coherent_clicks": p_qc["coherent_clicks"],
            "ch3_collapse_frac": round(collapse, 5),
            "ch3_passing_tracks": p_stats["passing_tracks"],
            "stagger_shifts_s": [0.413, 1.197, 2.731],
            "stagger_coherent_clicks": ps_qc["coherent_clicks"],
            "stagger_collapse_frac": round(ps_collapse, 5),
            "stagger_passing_tracks": ps_stats["passing_tracks"],
        }

    # Save click array externally in out_dir (not committed) for fast independent check
    if len(clicks):
        np.savez_compressed(
            out_dir / f"{row['panel']}__{fname}.clicks.npz",
            clicks=clicks.astype(np.float32),
        )

    if delete_raw and downloaded and flac_path.exists():
        flac_path.unlink()

    res = {
        "panel": row["panel"],
        "deployment": row["deployment"],
        "date": row["date"],
        "file": fname,
        "start_utc": row["start_utc"],
        "size_bytes": int(row["size_bytes"]),
        "sha256": sha256,
        "md5_b64": md5_b64,
        "md5_ok": md5_ok,
        "qc": qc,
        "track_stats": {
            "total_tracks": trk_stats["total_tracks"],
            "passing_tracks": trk_stats["passing_tracks"],
            "echo_vetoed_pairs": trk_stats["echo_vetoed_pairs"],
            "echo_pairs_list": trk_stats["echo_pairs_list"],
        },
        "placebo": placebo_info,
        "minute_rows": min_rows,
        "elapsed_s": round(time.time() - t0, 2),
    }
    out_json.write_text(json.dumps(res))
    return res


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", default="experiments/shru-pace/files.csv")
    ap.add_argument("--work-dir", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--only-panel", nargs="*", default=None)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--delete-raw", action="store_true")
    ap.add_argument("--placebo-files", nargs="*", default=None, help="Filenames to also run +1.037s Ch4 shift placebo on")
    ap.add_argument("--placebo-all", action="store_true")
    ap.add_argument("--export-csv", default=None)
    ap.add_argument("--export-sha", default=None)
    ap.add_argument("--export-qc", default=None)
    args = ap.parse_args()

    work_dir = Path(args.work_dir)
    out_dir = Path(args.out_dir)
    work_dir.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)

    with open(args.manifest) as f:
        rows = list(csv.DictReader(f))
    if args.only_panel:
        keep = set(args.only_panel)
        rows = [r for r in rows if r["panel"] in keep]

    placebo_set = set(args.placebo_files or [])
    results: list[dict[str, Any]] = []
    if args.workers <= 1 or len(rows) <= 1:
        for r in rows:
            res = process_one(r, work_dir, out_dir, args.delete_raw, args.placebo_all or r["file"] in placebo_set)
            results.append(res)
            print(
                f"[{res['panel']}] {res['date']} {res['file']}: "
                f"coh={res['qc']['coherent_clicks']} rms={res['qc']['rms_ms_med']}ms "
                f"trks={res['track_stats']['passing_tracks']} echo_v={res['track_stats']['echo_vetoed_pairs']} "
                f"mins={len(res['minute_rows'])} ({res['elapsed_s']}s)"
                + (f" placebo_stagger={res['placebo']['stagger_coherent_clicks']} ({100*res['placebo']['stagger_collapse_frac']:.2f}%, trks={res['placebo']['stagger_passing_tracks']})" if res["placebo"] else ""),
                flush=True,
            )
    else:
        with ProcessPoolExecutor(max_workers=args.workers) as ex:
            futs = {
                ex.submit(process_one, r, work_dir, out_dir, args.delete_raw, args.placebo_all or r["file"] in placebo_set): r
                for r in rows
            }
            for fut in as_completed(futs):
                res = fut.result()
                results.append(res)
                print(
                    f"[{res['panel']}] {res['date']} {res['file']}: "
                    f"coh={res['qc']['coherent_clicks']} rms={res['qc']['rms_ms_med']}ms "
                    f"trks={res['track_stats']['passing_tracks']} echo_v={res['track_stats']['echo_vetoed_pairs']} "
                    f"mins={len(res['minute_rows'])} ({res['elapsed_s']}s)"
                    + (f" placebo_stagger={res['placebo']['stagger_coherent_clicks']} ({100*res['placebo']['stagger_collapse_frac']:.2f}%, trks={res['placebo']['stagger_passing_tracks']})" if res["placebo"] else ""),
                    flush=True,
                )

    results.sort(key=lambda r: (r["panel"], r["date"], r["file"]))

    if args.export_csv:
        cols = [
            "panel", "deployment", "date", "file", "epoch_min", "track_id",
            "n_clicks", "n_valid_ici", "med_log_ici", "sin_el_med", "sin_el_iqr",
            "med_snr", "med_hilo_db", "last_click_offset_s", "max_gap_s", "rms_ms_med",
            "g_n_clicks", "g_n_valid_ici", "g_med_log_ici", "g_sin_el_med",
            "lf_rate_pm", "high_airgun",
        ]
        with open(args.export_csv, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader()
            for res in results:
                for mr in res["minute_rows"]:
                    w.writerow(mr)
        print(f"Wrote {args.export_csv}", flush=True)

    if args.export_sha:
        with open(args.export_sha, "w") as f:
            for res in results:
                f.write(f"{res['sha256']}  {res['panel']}/{res['file']}\n")
        print(f"Wrote {args.export_sha}", flush=True)

    if args.export_qc:
        qc_summary = []
        for res in results:
            qc_summary.append({
                k: res[k] for k in ("panel", "deployment", "date", "file", "size_bytes", "sha256", "md5_ok", "qc", "track_stats", "placebo")
            } | {"n_minute_rows": len(res["minute_rows"])})
        Path(args.export_qc).write_text(json.dumps(qc_summary, indent=2))
        print(f"Wrote {args.export_qc}", flush=True)


if __name__ == "__main__":
    main()
