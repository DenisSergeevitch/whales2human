#!/usr/bin/env python3
"""Pre-scoring validation for T261227-c510 (NO T-2994 audio accessed).

1. Real stereo tag ground truth: S07 (sw061b clips 1204-1422, HF orrp/DSWP CC BY 4.0)
   joined to S19A (commit aab40e2, SHA-256 verified) via audio_ipi.py's sequence_map.
   Note: single stereo tag (Focal=1 wearer has 0% table error per T-748; Focal=0 has 22.5%).
2. Synthetic PHR_B seabed-bounce mixtures (200 kHz, z_h in {990, 1163} m, h_bot in {10, 14.5} m,
   dt in {143, 155, 165, 226} ms, 40 trials/condition, fresh holdout seed 20261229).
"""
from __future__ import annotations

import concurrent.futures
import csv
import hashlib
import json
import math
import pathlib
import sys
import tempfile
import urllib.request

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfiltfilt

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import estimator as est

S19A_URL = "https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv"
S19A_SHA256 = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
S07_BASE = "https://huggingface.co/datasets/orrp/DSWP/resolve/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be/"

SYNTH_SR = 200000
SYNTH_TRIALS = 40
# Fresh holdout seed (20261228 was used while identifying and fixing the seabed probe DC-baseline bug)
SYNTH_SEED = 20261229
SYNTH_ZH = (990.0, 1163.0)
SYNTH_DT_MS = (143.0, 155.0, 165.0, 226.0)


def _fetch_bytes(url: str, dst: pathlib.Path) -> None:
    req = urllib.request.Request(url, headers={"User-Agent": "whales2human-t261227-c510/1.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        if resp.status != 200:
            raise OSError(f"HTTP {resp.status} for {url}")
        dst.write_bytes(resp.read())


def _download_s07_and_s19a(cache: pathlib.Path) -> tuple[pathlib.Path, pathlib.Path]:
    s19a = cache / "s19a.csv"
    if not s19a.exists():
        _fetch_bytes(S19A_URL, s19a)
    got_sha = hashlib.sha256(s19a.read_bytes()).hexdigest()
    if got_sha != S19A_SHA256:
        raise ValueError(f"S19A sha256 mismatch: {got_sha} != {S19A_SHA256}")

    s07_dir = cache / "s07"
    s07_dir.mkdir(parents=True, exist_ok=True)
    missing = [c for c in range(1204, 1423) if not (s07_dir / f"{c}.wav").exists()]
    if missing:
        def _dl(c: int) -> None:
            _fetch_bytes(f"{S07_BASE}{c}.wav", s07_dir / f"{c}.wav")
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
            list(ex.map(_dl, missing))
    return s19a, s07_dir


def _sequence_map(s07_dir: pathlib.Path, rows: list[dict]) -> list[tuple[int, int | None]]:
    first: dict[str, int] = {}
    for i, r in enumerate(rows[:218]):
        first.setdefault(r["REC"], i)
    order = sorted(range(2, 220), key=lambda ln: (first[rows[ln - 2]["REC"]], int(rows[ln - 2]["Whale"]), ln))
    pairs: list[tuple[int, int | None]] = []
    j = 0
    for c in range(1204, 1423):
        info = sf.info(str(s07_dir / f"{c}.wav"))
        ok = j < len(order) and abs(info.frames / info.samplerate - 1.0 - float(rows[order[j] - 2]["Duration"])) <= 2.0 / info.samplerate
        pairs.append((c, order[j] if ok else None))
        j += int(ok)
    if j != len(order) or sum(ln is None for _, ln in pairs) != 1:
        raise ValueError("S07 sequence join failed")
    return pairs


def _write_tsv(path: pathlib.Path, fields: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, delimiter="\t", lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fields})


def _fmt(v: float | None, nd: int = 4) -> str:
    return "" if (v is None or not math.isfinite(v)) else f"{v:.{nd}f}"


def _cp95_upper_zero(n: int) -> float | None:
    return None if n <= 0 else round(1.0 - (0.05 ** (1.0 / n)), 4)


def validate_s07(s19a_path: pathlib.Path, s07_dir: pathlib.Path, out_dir: pathlib.Path) -> dict:
    with s19a_path.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    pairs = _sequence_map(s07_dir, rows)
    click_rows: list[dict] = []
    view_rows: list[dict] = []

    for clip, line in pairs:
        if line is None:
            continue
        r = rows[line - 2]
        x, fs = sf.read(str(s07_dir / f"{clip}.wav"), always_2d=True, dtype="float64")
        n = int(r["nClicks"])
        gaps = [float(r[f"ICI{k}"]) for k in range(1, min(n, 41))]
        clicks = list(0.5 + np.cumsum([0.0] + gaps))
        tab_ipis = [float(r[f"IPI{k}"]) for k in range(1, min(n, 40) + 1)]
        tab_valid = [v for v in tab_ipis if 0.0 < v < 100.0]
        tab_med = float(np.median(tab_valid)) if tab_valid else float("nan")
        focal = int(float(r["Focal"])) if r["Focal"] not in ("", None) else -1

        conf_c0: list[float] = []
        for ci, tm in enumerate(clicks):
            r0 = est.extract_click(x[:, 0], int(fs), tm, search_s=est.SEARCH_DIRECT_S)
            r1 = est.extract_click(x[:, 1], int(fs), tm, search_s=est.SEARCH_DIRECT_S) if x.shape[1] > 1 else None
            ti = tab_ipis[ci] if (ci < len(tab_ipis) and 0.0 < tab_ipis[ci] < 100.0) else float("nan")
            ch_agree = ""
            if r0 and r1 and r0["conf"] == "confident" and r1["conf"] == "confident":
                ch_agree = str(int(abs(r0["ipi_ms"] - r1["ipi_ms"]) <= est.MATCH_TOL_MS))
            if r0 and r0["conf"] == "confident":
                conf_c0.append(r0["ipi_ms"])
            c0_s = _fmt(r0["ipi_ms"] if r0 else None)
            ti_s = _fmt(ti)
            has_tab = int(ti_s != "")
            gross = ""
            err_mem = float("nan")
            if c0_s != "" and ti_s != "":
                c0_f, ti_f = float(c0_s), float(ti_s)
                err_mem = abs(c0_f - ti_f)
                gross = str(int(abs(c0_f / ti_f - 1.0) > 0.05))
            click_rows.append({
                "clip": clip, "s19a_line": line, "focal": focal,
                "click_idx": ci, "has_tab": has_tab,
                "c0_ipi_ms": c0_s, "gross_gt5pct": gross,
                "c0_conf": r0["conf"] if r0 else "oob",
                "c0_reason": r0["reason"] if r0 else "oob",
                "c0_snr_db": _fmt(r0["snr_db"] if r0 else None, 2),
                "c0_ac_r": _fmt(r0["ac_r"] if r0 else None, 3),
                "c0_guard": r0["guard"] if r0 else 0,
                "c0_clipped": int(r0["clipped"]) if r0 else 0,
                "c1_ipi_ms": _fmt(r1["ipi_ms"] if r1 else None),
                "c1_conf": r1["conf"] if r1 else "oob",
                "ch_agree": ch_agree,
                "_abs_err_mem": err_mem,
            })

        med0 = float(np.median(conf_c0)) if conf_c0 else float("nan")
        mad0 = float(np.median(np.abs(np.asarray(conf_c0) - med0))) if conf_c0 else float("nan")
        span0 = (max(conf_c0) - min(conf_c0)) if len(conf_c0) >= 2 else float("nan")
        med0_s = _fmt(med0)
        tm_s = _fmt(tab_med)
        v_has_tab = int(tm_s != "")
        v_gross = v_in010 = ""
        v_err_mem = float("nan")
        if med0_s != "" and tm_s != "":
            m_f, t_f = float(med0_s), float(tm_s)
            v_err_mem = abs(m_f - t_f)
            v_gross = str(int(abs(m_f / t_f - 1.0) > 0.05))
            v_in010 = str(int(abs(m_f - t_f) <= 0.10))
        view_rows.append({
            "clip": clip, "s19a_line": line, "focal": focal,
            "n_clicks": n, "n_c0_conf": len(conf_c0), "has_tab": v_has_tab,
            "c0_med_ms": med0_s, "gross_gt5pct": v_gross,
            "within_010_ms": v_in010,
            "c0_mad_ms": _fmt(mad0), "c0_span_ms": _fmt(span0),
            "within_false_split": int(len(conf_c0) >= 2 and span0 >= est.BIMODAL_DIFF_MS),
            "_abs_err_mem": v_err_mem,
            "_tab_med_mem": float(tm_s) if tm_s != "" else float("nan"),
        })

    click_fields = [k for k in click_rows[0].keys() if not k.startswith("_")]
    _write_tsv(out_dir / "val_s07_clicks.tsv", click_fields, click_rows)
    view_fields = [k for k in view_rows[0].keys() if not k.startswith("_")]
    _write_tsv(out_dir / "val_s07_views.tsv", view_fields, view_rows)

    def _agg_focal(foc: int) -> dict:
        v_sub = [v for v in view_rows if v["focal"] == foc]
        c_sub = [c for c in click_rows if c["focal"] == foc]
        c_conf = [c for c in c_sub if c["c0_conf"] == "confident" and int(c["has_tab"]) == 1]
        c_errs = [c["_abs_err_mem"] for c in c_conf if math.isfinite(c["_abs_err_mem"])]
        c_gross = sum(int(c["gross_gt5pct"]) for c in c_conf)
        ch_pairs = [c for c in c_sub if c["ch_agree"] != ""]
        v_conf = [v for v in v_sub if int(v["n_c0_conf"]) >= 2 and int(v["has_tab"]) == 1]
        v_errs = [v["_abs_err_mem"] for v in v_conf if math.isfinite(v["_abs_err_mem"])]
        v_gross = sum(int(v["gross_gt5pct"]) for v in v_conf)
        v_split = sum(int(v["within_false_split"]) for v in v_conf)
        n_pairs = n_split_pairs = 0
        for i in range(len(v_conf)):
            mi = float(v_conf[i]["c0_med_ms"])
            for j in range(i + 1, len(v_conf)):
                n_pairs += 1
                if abs(mi - float(v_conf[j]["c0_med_ms"])) >= est.BIMODAL_DIFF_MS:
                    n_split_pairs += 1
        return {
            "n_views": len(v_sub),
            "n_views_conf_ge2": len(v_conf),
            "view_med_abs_err_ms": round(float(np.median(v_errs)), 4) if v_errs else None,
            "view_gross_gt5pct": v_gross,
            "view_within_false_split": v_split,
            "n_clicks": len(c_sub),
            "n_clicks_conf_with_tab": len(c_conf),
            "click_med_abs_err_ms": round(float(np.median(c_errs)), 4) if c_errs else None,
            "click_gross_gt5pct": c_gross,
            "n_ch_pairs": len(ch_pairs),
            "n_ch_agree_015": sum(int(c["ch_agree"]) for c in ch_pairs),
            "n_view_pairs": n_pairs,
            "n_view_pairs_split_ge030": n_split_pairs,
        }

    clean_views = [
        v for v in view_rows
        if int(v["n_c0_conf"]) >= 2 and v["within_010_ms"] == "1"
    ]
    w_clean = [v for v in clean_views if v["focal"] == 1]
    sw_n = sw_split = 0
    for i in range(len(w_clean)):
        for j in range(i + 1, len(w_clean)):
            sw_n += 1
            if abs(float(w_clean[i]["c0_med_ms"]) - float(w_clean[j]["c0_med_ms"])) >= est.BIMODAL_DIFF_MS:
                sw_split += 1
    dw_n = dw_split = 0
    for i in range(len(clean_views)):
        ti = clean_views[i]["_tab_med_mem"]
        mi = float(clean_views[i]["c0_med_ms"])
        for j in range(i + 1, len(clean_views)):
            tj = clean_views[j]["_tab_med_mem"]
            if abs(ti - tj) >= est.BIMODAL_DIFF_MS:
                dw_n += 1
                if abs(mi - float(clean_views[j]["c0_med_ms"])) >= est.BIMODAL_DIFF_MS:
                    dw_split += 1

    return {
        "s19a_sha256": S19A_SHA256,
        "n_matched_views": len(view_rows),
        "wearer_focal1": _agg_focal(1),
        "non_wearer_focal0": _agg_focal(0),
        "real_pair_same_whale": {"n_pairs": sw_n, "n_false_split": sw_split},
        "real_pair_diff_ipi_ge030": {"n_pairs": dw_n, "n_true_split": dw_split},
    }


def _add_pulse(buf: np.ndarray, t_s: float, amp: float, fc: float, width_s: float, phase: float, fs: int) -> None:
    half = int(4.5 * width_s * fs)
    i0 = int(round(t_s * fs))
    lo = max(0, i0 - half)
    hi = min(len(buf), i0 + half + 1)
    if hi <= lo:
        return
    tt = (np.arange(lo, hi, dtype=np.float64) - t_s * fs) / fs
    buf[lo:hi] += amp * np.exp(-0.5 * (tt / width_s) ** 2) * np.cos(2.0 * np.pi * fc * tt + phase)


def _synth_coda(
    rng: np.random.Generator, z_h: float, h_bot: float, dt_ms: float, ipi_ms: float | None,
    snr_db: float, cond: str, start_s: float = 0.25, n_clicks: int = 6,
) -> tuple[np.ndarray, list[float], list[float], float]:
    """Generate a synthetic PHR_B 200 kHz coda with direct + surface echo (+ optional seabed bounce)."""
    icis = rng.uniform(0.055, 0.190, size=n_clicks - 1)
    marks = list(start_s + np.cumsum(np.concatenate(([0.0], icis))))
    dur_s = marks[-1] + dt_ms * 1e-3 + 0.30
    x = np.zeros(int(math.ceil(dur_s * SYNTH_SR)), dtype=np.float64)
    fc = float(rng.uniform(7000.0, 14000.0))
    width_s = float(rng.uniform(0.00008, 0.00016))
    phase = float(rng.uniform(0.0, 2.0 * np.pi))
    lp_echo = butter(1, 12000.0, btype="lowpass", fs=SYNTH_SR, output="sos")
    sig_d = np.zeros_like(x)
    sig_e = np.zeros_like(x)
    echo_marks: list[float] = []

    if cond in ("single_pulse_seabed", "single_moving_bottom"):
        l_d0 = float(rng.uniform(2.4, 7.5)) if cond == "single_pulse_seabed" else float(rng.uniform(2.4, 5.0))
        sol = est.solve_seabed_geometry(l_d0, dt_ms, z_h, h_bot)
        if sol is None:
            l_e0 = l_d0 + (2.0 * h_bot / z_h) * dt_ms
            z0 = 0.5 * est.M_PER_MS * dt_ms
            r0 = 5000.0
        else:
            l_e0, z0, r0 = sol
        # Physical 20 m/s trajectory for single_moving_bottom (random unit direction in r, z plane)
        ang = float(rng.uniform(0.0, 2.0 * np.pi))
        vr = 20.0 * math.cos(ang)
        vz = 20.0 * math.sin(ang)
        for k, t0 in enumerate(marks):
            if cond == "single_moving_bottom":
                el = t0 - marks[0]
                rk = max(100.0, r0 + vr * el)
                zk = min(max(20.0, z0 + vz * el), z_h - 20.0)
                dk = math.hypot(rk, z_h - zk)
                dbk = math.hypot(rk, z_h + 2.0 * h_bot - zk)
                ek = math.hypot(rk, z_h + zk)
                ebk = math.hypot(rk, z_h + 2.0 * h_bot + zk)
                l_dk = (dbk - dk) / est.M_PER_MS
                l_ek = (ebk - ek) / est.M_PER_MS
                dt_k = (ek - dk) / est.M_PER_MS
            else:
                l_dk, l_ek, dt_k = l_d0, l_e0, dt_ms
            g = 10.0 ** float(rng.normal(0.0, 0.08))
            _add_pulse(sig_d, t0, g, fc, width_s, phase, SYNTH_SR)
            _add_pulse(sig_d, t0 + l_dk * 1e-3, -0.60 * g, fc, width_s, phase, SYNTH_SR)
            te = t0 + dt_k * 1e-3 + float(rng.normal(0.0, 0.00005))
            echo_marks.append(te)
            _add_pulse(sig_e, te, -0.65 * g, fc, width_s, phase, SYNTH_SR)
            _add_pulse(sig_e, te + l_ek * 1e-3, 0.65 * 0.60 * g, fc, width_s, phase, SYNTH_SR)
    elif cond != "noise_only":
        assert ipi_ms is not None
        amps = [float(rng.uniform(0.35, 1.0)), 1.0, float(rng.uniform(0.25, 0.55)), float(rng.uniform(0.08, 0.22))]
        b_ld = float(rng.uniform(2.2, 3.2))
        b_le = est.exact_seabed_e_lag(b_ld, dt_ms, z_h, h_bot)
        if b_le is None:
            b_le = b_ld + (2.0 * h_bot / z_h) * dt_ms
        sub_u = float(rng.uniform(0.35, 0.65))
        sub_a = float(rng.uniform(0.25, 0.50))
        for k, t0 in enumerate(marks):
            g = 10.0 ** float(rng.normal(0.0, 0.08))
            comps = [(p_idx * ipi_ms * 1e-3 * (1.0 + float(rng.normal(0.0, 0.002))), g * a) for p_idx, a in enumerate(amps)]
            if cond == "single_subpulse":
                comps.append((sub_u * ipi_ms * 1e-3, g * sub_a))
            if cond == "single_bystander" and k % 2 == 0:
                comps.append((float(rng.uniform(0.002, 0.015)), g * float(rng.uniform(0.5, 1.4))))
            for rel, a in comps:
                _add_pulse(sig_d, t0 + rel, a, fc, width_s, phase, SYNTH_SR)
                if cond == "real_ipi_plus_seabed":
                    _add_pulse(sig_d, t0 + rel + b_ld * 1e-3, -0.35 * a, fc, width_s, phase, SYNTH_SR)
            te = t0 + dt_ms * 1e-3 + float(rng.normal(0.0, 0.00005))
            echo_marks.append(te)
            for rel, a in comps:
                _add_pulse(sig_e, te + rel, -0.65 * a, fc, width_s, phase, SYNTH_SR)
                if cond == "real_ipi_plus_seabed":
                    _add_pulse(sig_e, te + rel + b_le * 1e-3, 0.65 * 0.35 * a, fc, width_s, phase, SYNTH_SR)
    else:
        echo_marks = [t0 + dt_ms * 1e-3 for t0 in marks]

    sig_e = sosfiltfilt(lp_echo, sig_e)
    x = sig_d + sig_e
    peak = max(float(np.max(np.abs(x))), 0.25)
    if cond != "noise_only":
        x = x / peak * 0.4
    sigma = 0.4 / (10.0 ** (snr_db / 20.0))
    n_sos = butter(2, [1000.0, 30000.0], btype="bandpass", fs=SYNTH_SR, output="sos")
    noise = sosfiltfilt(n_sos, rng.normal(0.0, 1.0, len(x)))
    noise *= sigma / max(float(np.std(noise)), 1e-12)
    x = x + noise
    return x, marks, echo_marks, float(marks[-1] - marks[0])


def _run_synth_call(x: np.ndarray, marks: list[float], echo_marks: list[float], dt_ms: float, z_h: float, dur_s: float) -> dict:
    crows = est.process_call_clicks(
        x, SYNTH_SR, 0.0, marks, dt_ms, z_h, direct_obstacles_abs=list(marks),
        echo_times_abs=list(echo_marks), h_lo=10.0, h_hi=14.5, include_alt=False,
    )
    return est.summarize_call(crows, dt_ms, z_h, dur_s, 10.0, 14.5)


def validate_synth(out_dir: pathlib.Path) -> dict:
    rng = np.random.default_rng(SYNTH_SEED)
    conds = (
        "single_clean", "single_pulse_seabed", "real_ipi_plus_seabed",
        "single_subpulse", "single_moving_bottom",
        "two_whales_sep", "two_whales_tight", "single_bystander", "noise_only",
    )
    trials: list[dict] = []
    summary: dict[str, dict] = {}
    for cond in conds:
        rows_c: list[dict] = []
        for tid in range(SYNTH_TRIALS):
            z_h = float(SYNTH_ZH[tid % len(SYNTH_ZH)])
            h_bot = 10.0 if (tid // 2) % 2 == 0 else 14.5
            dt_ms = float(SYNTH_DT_MS[tid % len(SYNTH_DT_MS)])
            snr_db = float(rng.uniform(12.0, 25.0))
            n_clk = int(rng.integers(5, 9))
            if cond in ("two_whales_sep", "two_whales_tight", "single_clean"):
                ipi1 = float(rng.uniform(2.4, 6.0 if cond != "single_clean" else 7.5))
                if cond == "two_whales_sep":
                    ipi2 = ipi1 + float(rng.uniform(0.40, 2.00))
                elif cond == "two_whales_tight":
                    ipi2 = ipi1 + float(rng.uniform(0.30, 0.45))
                else:
                    ipi2 = ipi1
                x1, m1, e1, d1 = _synth_coda(rng, z_h, h_bot, dt_ms, ipi1, snr_db, "single_clean", n_clicks=n_clk)
                x2, m2, e2, d2 = _synth_coda(rng, z_h, h_bot, dt_ms, ipi2, snr_db, "single_clean", n_clicks=n_clk)
                c1 = {**_run_synth_call(x1, m1, e1, dt_ms, z_h, d1), "in_exchange": 1}
                c2 = {**_run_synth_call(x2, m2, e2, dt_ms, z_h, d2), "in_exchange": 1}
                ev = est.exchange_verdict([c1, c2])
                rec = {
                    "cond": cond, "trial": tid, "z_h_m": z_h, "h_bot_m": h_bot, "dt_ms": dt_ms,
                    "true_ipi1_ms": round(ipi1, 4), "true_ipi2_ms": round(ipi2, 4),
                    "status1": c1["status"], "status2": c2["status"],
                    "est_ipi1_ms": _fmt(c1["d_med_ms"]), "est_ipi2_ms": _fmt(c2["d_med_ms"]),
                    "err1_ms": _fmt(abs(c1["d_med_ms"] - ipi1) if c1["d_med_ms"] is not None else None),
                    "err2_ms": _fmt(abs(c2["d_med_ms"] - ipi2) if c2["d_med_ms"] is not None else None),
                    "seabed_shift1": c1["seabed_shift"], "bimodal1": c1["bimodal_call"],
                    "t3794_nom_excl1": c1["t3794_nom_union_excl"],
                    "ex_verdict": ev["verdict"],
                }
            else:
                ipi1 = None if cond in ("single_pulse_seabed", "single_moving_bottom", "noise_only") else float(rng.uniform(2.4, 7.5))
                if cond == "single_moving_bottom":
                    h_bot = 14.5
                x1, m1, e1, d1 = _synth_coda(rng, z_h, h_bot, dt_ms, ipi1, snr_db, cond, n_clicks=n_clk)
                c1 = _run_synth_call(x1, m1, e1, dt_ms, z_h, d1)
                rec = {
                    "cond": cond, "trial": tid, "z_h_m": z_h, "h_bot_m": h_bot, "dt_ms": dt_ms,
                    "true_ipi1_ms": _fmt(ipi1), "true_ipi2_ms": "",
                    "status1": c1["status"], "status2": "",
                    "est_ipi1_ms": _fmt(c1["d_med_ms"]), "est_ipi2_ms": "",
                    "err1_ms": _fmt(abs(c1["d_med_ms"] - ipi1) if (ipi1 is not None and c1["d_med_ms"] is not None) else None),
                    "err2_ms": "",
                    "seabed_shift1": c1["seabed_shift"], "bimodal1": c1["bimodal_call"],
                    "t3794_nom_excl1": c1["t3794_nom_union_excl"],
                    "ex_verdict": "",
                }
            rows_c.append(rec)
            trials.append(rec)

        errs1 = [float(r["err1_ms"]) for r in rows_c if r["err1_ms"] != ""]
        gross1 = sum(
            1 for r in rows_c
            if r["err1_ms"] != "" and r["true_ipi1_ms"] != "" and abs(float(r["est_ipi1_ms"]) / float(r["true_ipi1_ms"]) - 1.0) > 0.05
        )
        gross2 = sum(
            1 for r in rows_c
            if r["err2_ms"] != "" and r["true_ipi2_ms"] != "" and abs(float(r["est_ipi2_ms"]) / float(r["true_ipi2_ms"]) - 1.0) > 0.05
        )
        n_ex_res = sum(1 for r in rows_c if r["ex_verdict"] in ("multi_caller", "single_consistent"))
        n_ex_mc = sum(1 for r in rows_c if r["ex_verdict"] == "multi_caller")
        summary[cond] = {
            "n_trials": len(rows_c),
            "n_verified_dual": sum(1 for r in rows_c if r["status1"] == "verified_dual"),
            "n_shifted_seabed": sum(1 for r in rows_c if r["status1"] == "shifted_seabed"),
            "n_disagreed_other": sum(1 for r in rows_c if r["status1"] == "disagreed_other"),
            "n_direct_only_conf": sum(1 for r in rows_c if r["status1"] == "direct_only_conf"),
            "n_unclear": sum(1 for r in rows_c if r["status1"] == "unclear"),
            "n_bimodal1": sum(int(r["bimodal1"]) for r in rows_c),
            "n_t3794_nom_excl1": sum(int(r["t3794_nom_excl1"]) for r in rows_c),
            "med_abs_err_ms": round(float(np.median(errs1)), 4) if errs1 else None,
            "n_gross_gt5pct": gross1,
            "n_gross2_gt5pct": gross2,
            "n_ex_multi_caller": n_ex_mc,
            "n_ex_single_consistent": sum(1 for r in rows_c if r["ex_verdict"] == "single_consistent"),
            "n_ex_unresolved": sum(1 for r in rows_c if r["ex_verdict"] == "unresolved"),
            "n_ex_resolved": n_ex_res,
            "cp95_upper_false_split": _cp95_upper_zero(n_ex_res) if (cond == "single_clean" and n_ex_mc == 0) else None,
        }

    _write_tsv(out_dir / "val_synth_trials.tsv", list(trials[0].keys()), trials)
    return summary


def main() -> int:
    out_dir = HERE / "results"
    with tempfile.TemporaryDirectory(prefix="w2h_s07_val_") as td:
        s19a_path, s07_dir = _download_s07_and_s19a(pathlib.Path(td))
        s07_res = validate_s07(s19a_path, s07_dir, out_dir)
    synth_res = validate_synth(out_dir)

    w1 = s07_res["wearer_focal1"]
    s07_gross_rate = w1["view_gross_gt5pct"] / max(w1["n_views_conf_ge2"], 1)
    s07_split_rate = w1["view_within_false_split"] / max(w1["n_views_conf_ge2"], 1)
    safety_checks = {
        "s07_wearer_gross_le_5pct": s07_gross_rate <= 0.05,
        "s07_wearer_within_split_le_5pct": s07_split_rate <= 0.05,
        "synth_single_clean_false_split_eq_0": synth_res["single_clean"]["n_ex_multi_caller"] == 0,
        "synth_single_seabed_fp_le_5pct": synth_res["single_pulse_seabed"]["n_verified_dual"] <= int(0.05 * SYNTH_TRIALS),
        "synth_single_moving_bottom_fp_le_5pct": synth_res["single_moving_bottom"]["n_verified_dual"] <= int(0.05 * SYNTH_TRIALS),
        "synth_noise_fp_eq_0": synth_res["noise_only"]["n_verified_dual"] == 0,
    }
    power_ok = synth_res["two_whales_sep"]["n_ex_multi_caller"] >= int(0.70 * SYNTH_TRIALS)
    gate_checks = {**safety_checks, "synth_two_whales_sep_ge_70pct": power_ok}
    if not all(safety_checks.values()):
        status = "FAILED"
    elif power_ok:
        status = "VALIDATED"
    else:
        status = "LIMITED_POWER"

    res = {
        "synth_seed": SYNTH_SEED,
        "validation_status": status,
        "gate_checks": gate_checks,
        "s07_sw061b": s07_res,
        "synthetic_phr_b": synth_res,
    }
    (out_dir / "val_summary.json").write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(res, indent=2))
    return 0 if status != "FAILED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
