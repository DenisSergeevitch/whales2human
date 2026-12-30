#!/usr/bin/env python3
"""Waveform spec-vs-code sensitivity audit for T-5029.

Tests the three waveform differences flagged in PR #5029 review without touching
frozen Commit 1 files or frozen Commit 2 outputs:
  1. Centered 512-sample colour FFT (starts = peaks_dec*4 - 256 vs frozen -128).
  2. Strictly causal waveform prefix detector for Q2 (causal FIR, trailing energy,
     backward-only noise floor, left-to-right refractory peak picker, causal FFT
     ending at the peak) with a live prefix-invariance assertion on P6_025.
  3. Uncollapsed coda peaks for Q3 IPI on all centered-FFT Q1 hits (no 20 ms
     collapse on coda clicks).

Default output goes to a fresh temp directory unless --out-dir is passed.
"""
import argparse
import csv
import json
import pathlib
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.signal import butter, firwin, sosfilt

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import score as sc  # noqa: E402
import corrected_rescore as cr  # noqa: E402


def colour_db_offset(x_full, peaks_dec, fs, pre_offset):
    if len(peaks_dec) == 0:
        return np.zeros(0, dtype=np.float64)
    n_fft = 512
    starts = np.clip(peaks_dec * sc.Q_DECIM - pre_offset, 0, max(0, len(x_full) - n_fft))
    win = np.hanning(n_fft).astype(np.float32)
    segs = x_full[starts[:, None] + np.arange(n_fft)] * win
    mag2 = np.abs(np.fft.rfft(segs, axis=1)) ** 2
    freqs = np.fft.rfftfreq(n_fft, 1.0 / fs)
    hi = np.maximum(
        mag2[:, (freqs >= 25e3) & (freqs < 40e3)].sum(axis=1),
        mag2[:, (freqs >= 40e3) & (freqs < 60e3)].sum(axis=1),
    )
    lo = np.maximum(
        mag2[:, (freqs >= 6e3) & (freqs < 10e3)].sum(axis=1),
        mag2[:, (freqs >= 10e3) & (freqs < 16e3)].sum(axis=1),
    )
    return 10.0 * np.log10(np.maximum(hi, 1e-20)) - 10.0 * np.log10(np.maximum(lo, 1e-20))


def detect_clicks_centered(x_full, fs, pre_offset=256):
    fir = firwin(sc.FIR_TAPS, sc.LP_HZ, fs=fs, window=("kaiser", 6.0)).astype(np.float32)
    y_lp = np.convolve(x_full, fir, mode="same")[:: sc.Q_DECIM].astype(np.float32)
    fs_d = fs / sc.Q_DECIM
    sos_d = butter(4, sc.HP_HZ, btype="high", fs=fs_d, output="sos")
    y_hp = sosfilt(sos_d, y_lp)
    e = sc._sliding_energy_f64(y_hp, sc.WIN_ENERGY)
    bin_step = 12
    n_b = len(e) // bin_step
    if n_b < 8:
        return np.zeros(0), np.zeros(0, dtype=np.float32)
    b_max = e[: n_b * bin_step].reshape(n_b, bin_step).max(axis=1)
    m = n_b // sc.NOISE_HOP + 1
    md = np.array(
        [
            np.median(b_max[max(0, k * sc.NOISE_HOP - 4 * sc.NOISE_HOP) : min(n_b, k * sc.NOISE_HOP + 4 * sc.NOISE_HOP) : 7])
            for k in range(m)
        ],
        dtype=np.float64,
    )
    noise_block = np.interp(np.arange(n_b), np.arange(m) * sc.NOISE_HOP, md)
    refract = max(1, int(round(sc.REFRACT_S * fs_d)))
    p_prim = sc._detect_peaks(e, noise_block, bin_step, sc.PRIMARY_DB, refract)
    col_p = colour_db_offset(x_full, p_prim, fs, pre_offset)
    t_prim = p_prim[col_p <= sc.COLOUR_MAX_DB] / fs_d
    sos_full = butter(4, sc.HP_HZ, btype="high", fs=fs, output="sos")
    x_hp_full = sosfilt(sos_full, x_full)
    return t_prim, x_hp_full


def detect_clicks_causal_prefix(x_full, fs):
    """Strictly causal click detector: x_full[:k] produces identical detections < k/fs."""
    fir = firwin(sc.FIR_TAPS, sc.LP_HZ, fs=fs, window=("kaiser", 6.0)).astype(np.float32)
    y_lp = np.convolve(x_full, fir, mode="full")[: len(x_full)][:: sc.Q_DECIM].astype(np.float32)
    fs_d = fs / sc.Q_DECIM
    sos_d = butter(4, sc.HP_HZ, btype="high", fs=fs_d, output="sos")
    y_hp = sosfilt(sos_d, y_lp)
    # Trailing causal energy window of length WIN_ENERGY
    y2 = y_hp.astype(np.float64) ** 2
    cs = np.empty(len(y2) + 1, dtype=np.float64)
    cs[0] = 0.0
    np.cumsum(y2, out=cs[1:])
    idx = np.arange(len(y2))
    hi = idx + 1
    lo = np.maximum(0, hi - sc.WIN_ENERGY)
    e = np.maximum((cs[hi] - cs[lo]) / float(sc.WIN_ENERGY), 1e-20)

    bin_step = 12
    n_b = len(e) // bin_step
    if n_b < 8:
        return np.zeros(0, dtype=np.float64)
    b_max = e[: n_b * bin_step].reshape(n_b, bin_step).max(axis=1)
    # Backward-only past block median updated at multiples of NOISE_HOP (bit-identical block fill)
    noise_block = np.empty(n_b, dtype=np.float64)
    hop = sc.NOISE_HOP
    cur = float(np.median(b_max[: min(n_b, 8)]))
    noise_block[: min(n_b, hop)] = cur
    for b0 in range(hop, n_b, hop):
        cur = float(np.median(b_max[max(0, b0 - 8 * hop) : b0 : 7]))
        noise_block[b0 : min(n_b, b0 + hop)] = cur

    thr = (10.0 ** (sc.PRIMARY_DB / 10.0)) * noise_block[np.minimum(np.arange(len(e)) // bin_step, n_b - 1)]
    cand = np.flatnonzero(e >= thr)
    refract = max(1, int(round(sc.REFRACT_S * fs_d)))
    peaks = []
    last_p = -refract - 1
    for p in cand.tolist():
        if p - last_p > refract:
            peaks.append(p)
            last_p = p
    if not peaks:
        return np.zeros(0, dtype=np.float64)
    p_arr = np.asarray(peaks, dtype=np.int64)
    # Strictly causal 512-sample FFT ending at peak (uses only samples <= peak*Q_DECIM)
    n_fft = 512
    p_ok = p_arr[p_arr * sc.Q_DECIM + 1 >= n_fft]
    if len(p_ok) == 0:
        return np.zeros(0, dtype=np.float64)
    starts = p_ok * sc.Q_DECIM + 1 - n_fft
    win = np.hanning(n_fft).astype(np.float32)
    segs = x_full[starts[:, None] + np.arange(n_fft)] * win
    mag2 = np.abs(np.fft.rfft(segs, axis=1)) ** 2
    freqs = np.fft.rfftfreq(n_fft, 1.0 / fs)
    hi_v = np.maximum(
        mag2[:, (freqs >= 25e3) & (freqs < 40e3)].sum(axis=1),
        mag2[:, (freqs >= 40e3) & (freqs < 60e3)].sum(axis=1),
    )
    lo_v = np.maximum(
        mag2[:, (freqs >= 6e3) & (freqs < 10e3)].sum(axis=1),
        mag2[:, (freqs >= 10e3) & (freqs < 16e3)].sum(axis=1),
    )
    col = 10.0 * np.log10(np.maximum(hi_v, 1e-20)) - 10.0 * np.log10(np.maximum(lo_v, 1e-20))
    return p_ok[col <= sc.COLOUR_MAX_DB].astype(np.float64) / fs_d


def process_one(job):
    m_row, local_rows = job
    oc = m_row["ocean"]
    eid = m_row["encounter_6h"]
    e2 = m_row["encounter_2d"]
    url = sc.BUCKETS[oc] + m_row["flac_path"]
    ws = float(m_row["win_start_s"])
    we = float(m_row["win_end_s"])
    wl = we - ws
    x, t0_actual, fs = sc.fetch_window_audio(url, int(m_row["bytes"]), ws, we)
    i0 = max(0, int(round((ws - t0_actual) * fs)))
    i1 = min(len(x), i0 + int(round(wl * fs)))
    xw = x[i0:i1]

    t_cent, x_hp_full = detect_clicks_centered(xw, fs, pre_offset=256)
    t_caus = detect_clicks_causal_prefix(xw, fs)

    win_rows = [(a - ws, z - ws, eye) for a, z, eye in local_rows if (z - ws) >= 0.0 and (a - ws) <= wl]
    all_rows_az = [(a, z) for a, z, _ in win_rows]
    bouts = cr.rows_to_bouts(win_rows)
    bouts_in = [(a, z, eye) for a, z, eye in bouts if a >= sc.SILENT_PRE_S and z <= wl - sc.SILENT_PRE_S]
    q1_calls = [(a, z) for a, z, _ in bouts_in]
    eye_calls = [(a, z) for a, z, eye in bouts_in if eye]
    rows_in = [(a, z) for a, z, _ in win_rows if a >= sc.SILENT_PRE_S and z <= wl - sc.SILENT_PRE_S]
    q2_fwd_rows = cr.select_q2_forecasts(rows_in, reverse=False)
    q2_rev_rows = cr.select_q2_forecasts(rows_in, reverse=True)

    # Centered-FFT Q1, eye, Q2 with corrected shifts
    q1_fs, q1_fh, q1_fsh = cr.shift_profile_corrected(t_cent, all_rows_az, q1_calls, False, False, wl)
    q1_rs, q1_rh, q1_rsh = cr.shift_profile_corrected(t_cent, all_rows_az, q1_calls, False, True, wl)
    e_fs, e_fh, e_fsh = cr.shift_profile_corrected(t_cent, all_rows_az, eye_calls, False, False, wl) if eye_calls else (0, 0, [])
    e_rs, e_rh, e_rsh = cr.shift_profile_corrected(t_cent, all_rows_az, eye_calls, False, True, wl) if eye_calls else (0, 0, [])
    q2_fs, q2_fh, q2_fsh = cr.shift_profile_corrected(t_cent, all_rows_az, q2_fwd_rows, True, False, wl)
    q2_rs, q2_rh, q2_rsh = cr.shift_profile_corrected(t_cent, all_rows_az, q2_rev_rows, True, True, wl)

    # Strictly causal prefix Q2 (backward-only waveform detection + corrected shifts)
    qc_fs, qc_fh, qc_fsh = cr.shift_profile_corrected(t_caus, all_rows_az, q2_fwd_rows, True, False, wl)
    qc_rs, qc_rh, qc_rsh = cr.shift_profile_corrected(t_caus, all_rows_az, q2_rev_rows, True, True, wl)

    # Uncollapsed Q3 IPI on every centered-FFT Q1 hit (no 20 ms collapse on coda clicks)
    uncol_pairs = []
    for ca, cz in q1_calls:
        sil, hit, s_first = cr.eval_call_forward(t_cent, all_rows_az, ca, cz, False, wl)
        if sil and hit and s_first is not None:
            c_raw = t_cent[(t_cent >= ca - sc.ROW_EX_PRE_S) & (t_cent <= cz + sc.ROW_EX_POST_S)]
            h_raw = t_cent[(t_cent >= s_first) & (t_cent <= s_first + sc.STEADY_WIN_S)]
            h_clicks, _ = sc._collapse_copies(h_raw, sc.COPY_COLLAPSE_S)
            c_vals = [v for tc in c_raw if (v := sc.extract_click_ipi_ms(x_hp_full, fs, float(tc))) is not None]
            h_vals = [v for th in h_clicks if (v := sc.extract_click_ipi_ms(x_hp_full, fs, float(th))) is not None]
            c_ipi = sc.summarize_ipi(c_vals)
            h_ipi = sc.summarize_ipi(h_vals)
            if c_ipi is not None and h_ipi is not None:
                uncol_pairs.append({"encounter_6h": eid, "encounter_2d": e2, "coda_ipi": round(c_ipi, 4), "hunt_ipi": round(h_ipi, 4)})

    return {
        "ocean": oc,
        "encounter_6h": eid,
        "encounter_2d": e2,
        "harp_has_rest": 0,
        "n_cent": int(len(t_cent)),
        "n_caus": int(len(t_caus)),
        "q1": {"encounter_2d": e2, "fwd_silent": q1_fs, "fwd_hits": q1_fh, "fwd_shifts": q1_fsh, "rev_silent": q1_rs, "rev_hits": q1_rh, "rev_shifts": q1_rsh},
        "eye": {"encounter_2d": e2, "fwd_silent": e_fs, "fwd_hits": e_fh, "fwd_shifts": e_fsh, "rev_silent": e_rs, "rev_hits": e_rh, "rev_shifts": e_rsh},
        "q2": {"encounter_2d": e2, "fwd_silent": q2_fs, "fwd_hits": q2_fh, "fwd_shifts": q2_fsh, "rev_silent": q2_rs, "rev_hits": q2_rh, "rev_shifts": q2_rsh},
        "q2_causal_prefix": {"encounter_2d": e2, "fwd_silent": qc_fs, "fwd_hits": qc_fh, "fwd_shifts": qc_fsh, "rev_silent": qc_rs, "rev_hits": qc_rh, "rev_shifts": qc_rsh},
        "q3_uncollapsed_pairs": uncol_pairs,
    }


def _safe_one(job):
    try:
        return True, process_one(job), None
    except Exception as e:
        return False, job[0]["encounter_6h"], str(e)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check-p6025", action="store_true", help="Verify P6_025 centered FFT count & causal prefix invariance")
    ap.add_argument("--run", action="store_true", help="Stream all 220 continuous windows (181 Gulf + 39 HARP-clean Pacific)")
    ap.add_argument("--out-dir", default=None, help="Output directory (defaults to fresh mkdtemp)")
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()

    out_dir = pathlib.Path(args.out_dir) if args.out_dir else pathlib.Path(tempfile.mkdtemp(prefix="caller_hunts_spec_"))
    out_dir.mkdir(parents=True, exist_ok=True)

    with open(HERE / "manifest.csv", encoding="utf-8") as f:
        man = list(csv.DictReader(f))
    with open(HERE / "harp_coverage.csv", encoding="utf-8") as f:
        harp_map = {r["encounter_6h"]: int(r["has_rest"]) for r in csv.DictReader(f)}

    if args.check_p6025:
        row = next(r for r in man if r["encounter_6h"] == "P6_025")
        url = sc.BUCKETS["pacific"] + row["flac_path"]
        ws, we = float(row["win_start_s"]), float(row["win_end_s"])
        x, t0_actual, fs = sc.fetch_window_audio(url, int(row["bytes"]), ws, we)
        i0 = max(0, int(round((ws - t0_actual) * fs)))
        i1 = min(len(x), i0 + int(round((we - ws) * fs)))
        xw = x[i0:i1]
        t_froz, _ = detect_clicks_centered(xw, fs, pre_offset=128)
        t_cent, _ = detect_clicks_centered(xw, fs, pre_offset=256)
        cut_s = 120.0
        cut_n = int(round(cut_s * fs))
        t_full_c = detect_clicks_causal_prefix(xw, fs)
        t_pref_c = detect_clicks_causal_prefix(xw[:cut_n], fs)
        in_full = t_full_c[t_full_c < cut_s - 0.01]
        in_pref = t_pref_c[t_pref_c < cut_s - 0.01]
        pref_exact = bool(np.array_equal(in_full, in_pref))
        print(f"P6_025 frozen (-128) primary clicks:   {len(t_froz)}")
        print(f"P6_025 centered (-256) primary clicks: {len(t_cent)}")
        print(f"P6_025 causal prefix (<{cut_s} s): full={len(in_full)}, prefix={len(in_pref)}, exact_equal={pref_exact}")
        return

    if not args.run:
        ap.error("Pass --check-p6025 or --run")

    rows_by_key = sc.load_all_rows_by_key()
    jobs = []
    for r in man:
        if r["ocean"] == "pacific" and harp_map.get(r["encounter_6h"], 0) == 1:
            continue
        lr = rows_by_key[(r["ocean"], r["deployment"], r["file"])]
        jobs.append((r, lr))
    print(f"Streaming {len(jobs)} continuous windows (181 Gulf + 39 HARP-clean Pacific) into {out_dir}")

    ckpt = out_dir / "spec_windows.jsonl"
    done = {}
    if ckpt.exists():
        with open(ckpt, encoding="utf-8") as f:
            for line in f:
                d = json.loads(line)
                done[d["encounter_6h"]] = d
    todo = [j for j in jobs if j[0]["encounter_6h"] not in done]
    print(f"Already cached: {len(done)}, remaining: {len(todo)}")

    fails = []
    with open(ckpt, "a", encoding="utf-8") as fout:
        with ProcessPoolExecutor(max_workers=args.workers) as ex:
            for k, (ok, payload, err) in enumerate(ex.map(_safe_one, todo), 1):
                if ok:
                    done[payload["encounter_6h"]] = payload
                    fout.write(json.dumps(payload, separators=(",", ":")) + "\n")
                    fout.flush()
                else:
                    fails.append({"encounter_6h": payload, "error": err})
                    print(f"  FAIL {payload}: {err}", flush=True)
                if k % 25 == 0 or k == len(todo):
                    print(f"  progress: {len(done)}/{len(jobs)} ok, {len(fails)} failed", flush=True)

    results = sorted(done.values(), key=lambda d: d["encounter_6h"])
    out = {}
    for oc in ("gulf", "pacific"):
        sub = [r for r in results if r["ocean"] == oc]
        cent = cr.evaluate_subset(sub, f"{oc}_centered_fft", harp_clean_only=False)
        q2cp = cr.score_collection([r["q2_causal_prefix"] for r in sub], [5029, 51], [5029, 52], [5029, 53], reverse_primary=False)
        q2cp_rev = cr.score_collection([r["q2_causal_prefix"] for r in sub], [5029, 61], [5029, 62], [5029, 63], reverse_primary=True)
        uncol = [p for r in sub for p in r["q3_uncollapsed_pairs"]]
        out[oc] = {
            "n_windows": len(sub),
            "centered_fft": cent,
            "q2_causal_prefix": {
                "forward": q2cp,
                "reverse": {
                    "n_silent": q2cp_rev["n_silent"],
                    "n_hits": q2cp_rev["n_hits"],
                    "usual": q2cp_rev["usual"],
                    "excess_rate": q2cp_rev["excess_rate"],
                    "p_shift": q2cp_rev["p_shift"],
                },
            },
            "q3_uncollapsed_n_pairs": len(uncol),
            "q3_uncollapsed_pairs": uncol,
        }
    out["n_failed"] = len(fails)
    out["failed"] = fails
    with open(out_dir / "spec_summary.json", "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
