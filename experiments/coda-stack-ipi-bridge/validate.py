#!/usr/bin/env python3
"""Pre-scoring validation for v2 coda-stacked IPI estimator (ZERO T-2994 audio accessed).

1. Real stereo tag ground truth: S07 (sw061b clips 1204-1422, HF orrp/DSWP CC BY 4.0)
   joined to S19A (commit aab40e2, SHA-256 verified) via audio_ipi.py's sequence_map.
2. Synthetic PHR_B 12-condition suite (200 kHz, z_h in {990, 1163} m, h_bot in {10, 14.5} m,
   40 trials/condition, fresh holdout seed 20261232; pre-freeze dev seeds 20261228/20261230/20261231
   disclosed in plan.md). Always calls process_call_stack with noisy nominal echo_ms (+/-3.5 ms)
   and zero oracle echo times, identical to eval_t2994.py.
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
import stack_estimator as se

S19A_URL = "https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv"
S19A_SHA256 = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
S07_BASE = "https://huggingface.co/datasets/orrp/DSWP/resolve/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be/"

SYNTH_SR = 200000
SYNTH_TRIALS = 40
SYNTH_SEED = 20261232  # Fresh holdout seed (20261228, 20261230, 20261231 were pre-freeze dev seeds)
SYNTH_ECHO_OFFSET_MS = 3.5  # Realistic nominal echo_ms catalog offset (cf. 2184.3944 at -3.9 ms)
SYNTH_ZH = (990.0, 1163.0)
SYNTH_DT_MS = (143.0, 155.0, 165.0, 226.0)


def _fetch_bytes(url: str, dst: pathlib.Path) -> None:
    req = urllib.request.Request(url, headers={"User-Agent": "whales2human-t261227-c510-v2/1.0"})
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
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
            list(ex.map(lambda c: _fetch_bytes(f"{S07_BASE}{c}.wav", s07_dir / f"{c}.wav"), missing))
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
    view_rows: list[dict] = []

    for clip, line in pairs:
        if line is None:
            continue
        r = rows[line - 2]
        x, fs = sf.read(str(s07_dir / f"{clip}.wav"), always_2d=True, dtype="float64")
        fs_i = int(fs)
        n = int(r["nClicks"])
        gaps = [float(r[f"ICI{k}"]) for k in range(1, min(n, 41))]
        clicks = list(0.5 + np.cumsum([0.0] + gaps))
        tab_ipis = [float(r[f"IPI{k}"]) for k in range(1, min(n, 40) + 1)]
        tab_valid = [v for v in tab_ipis if 0.0 < v < 100.0]
        tab_med = float(np.median(tab_valid)) if tab_valid else float("nan")
        focal = int(float(r["Focal"])) if r["Focal"] not in ("", None) else -1

        c0_cuts, c1_cuts = [], []
        for tm in clicks:
            if not se.has_neighbor_collision(tm, clicks, ignore_time=tm):
                c0 = se.extract_click_cut(x[:, 0], fs_i, tm, se.SEARCH_DIRECT_S)
                if c0 is not None and not se.has_neighbor_collision(c0["t_anchor_s"], clicks, ignore_time=tm):
                    c0_cuts.append(c0)
                if x.shape[1] > 1:
                    c1 = se.extract_click_cut(x[:, 1], fs_i, tm, se.SEARCH_DIRECT_S)
                    if c1 is not None and not se.has_neighbor_collision(c1["t_anchor_s"], clicks, ignore_time=tm):
                        c1_cuts.append(c1)

        s0 = se.stack_coda_path(c0_cuts, fs_i)
        s1 = se.stack_coda_path(c1_cuts, fs_i)
        ch_agree = ""
        if s0["conf"] == "confident" and s1["conf"] == "confident":
            ch_agree = str(int(round(abs(s0["ipi_ms"] - s1["ipi_ms"]), 6) <= se.MATCH_TOL_MS))
        c0_s = _fmt(s0["ipi_ms"])
        tm_s = _fmt(tab_med)
        has_tab = int(tm_s != "")
        gross = ""
        err_mem = float("nan")
        if c0_s != "" and tm_s != "":
            c0_f, tm_f = float(c0_s), float(tm_s)
            err_mem = abs(c0_f - tm_f)
            gross = str(int(abs(c0_f / tm_f - 1.0) > 0.05))
        view_rows.append({
            "clip": clip, "s19a_line": line, "focal": focal,
            "n_clicks": n, "n_c0_valid": s0["n_valid"], "has_tab": has_tab,
            "c0_ipi_ms": c0_s, "gross_gt5pct": gross,
            "c0_q_ac": _fmt(s0["q_ac"], 2), "c0_q_cep": _fmt(s0["q_cep"], 2),
            "c0_loo_ms": _fmt(s0["loo_max_diff_ms"]), "c0_guard": s0["guard"],
            "c0_conf": s0["conf"], "c0_reason": s0["reason"],
            "c1_ipi_ms": _fmt(s1["ipi_ms"]), "c1_conf": s1["conf"],
            "ch_agree": ch_agree,
            "_abs_err_mem": err_mem,
        })

    view_fields = [k for k in view_rows[0].keys() if not k.startswith("_")]
    _write_tsv(out_dir / "val_s07_views.tsv", view_fields, view_rows)

    def _agg(foc: int) -> dict:
        vs = [v for v in view_rows if v["focal"] == foc]
        vc = [v for v in vs if v["c0_conf"] == "confident" and int(v["has_tab"]) == 1]
        errs = [v["_abs_err_mem"] for v in vc if math.isfinite(v["_abs_err_mem"])]
        gross = sum(int(v["gross_gt5pct"]) for v in vc)
        chp = [v for v in vs if v["ch_agree"] != ""]
        npairs = nsplit = 0
        for i in range(len(vc)):
            mi = float(vc[i]["c0_ipi_ms"])
            for j in range(i + 1, len(vc)):
                npairs += 1
                if round(abs(mi - float(vc[j]["c0_ipi_ms"])), 6) >= se.DIFF_MIN_MS:
                    nsplit += 1
        return {
            "n_views": len(vs),
            "n_views_conf": len(vc),
            "view_med_abs_err_ms": round(float(np.median(errs)), 4) if errs else None,
            "view_gross_gt5pct": gross,
            "n_ch_pairs": len(chp),
            "n_ch_agree_015": sum(int(v["ch_agree"]) for v in chp),
            "n_view_pairs": npairs,
            "n_view_pairs_split_ge030": nsplit,
        }

    return {
        "s19a_sha256": S19A_SHA256,
        "n_matched_views": len(view_rows),
        "wearer_focal1": _agg(1),
        "non_wearer_focal0": _agg(0),
    }


def _add_pulse(buf: np.ndarray, t_s: float, amp: float, fc: float, width_s: float, phase: float) -> None:
    half = int(4.5 * width_s * SYNTH_SR)
    i0 = int(round(t_s * SYNTH_SR))
    lo, hi = max(0, i0 - half), min(len(buf), i0 + half + 1)
    if hi <= lo:
        return
    tt = (np.arange(lo, hi, dtype=np.float64) - t_s * SYNTH_SR) / SYNTH_SR
    buf[lo:hi] += amp * np.exp(-0.5 * (tt / width_s) ** 2) * np.cos(2.0 * np.pi * fc * tt + phase)


def _synth_coda(
    rng: np.random.Generator, z_h: float, h_bot: float, dt_ms: float, ipi_ms: float | None,
    snr_db: float, cond: str, n_clicks: int = 6,
) -> tuple[np.ndarray, list[float]]:
    icis = rng.uniform(0.055, 0.190, size=n_clicks - 1)
    marks = list(0.25 + np.cumsum(np.concatenate(([0.0], icis))))
    dur_s = marks[-1] + dt_ms * 1e-3 + 0.35
    x = np.zeros(int(math.ceil(dur_s * SYNTH_SR)), dtype=np.float64)
    fc = float(rng.uniform(6000.0, 12000.0))
    width_s = float(rng.uniform(0.00008, 0.00016))
    phase = float(rng.uniform(0.0, 2.0 * np.pi))
    lp = butter(1, 12000.0, btype="lowpass", fs=SYNTH_SR, output="sos")
    sd = np.zeros_like(x)
    se_buf = np.zeros_like(x)

    if cond in ("single_pulse_seabed", "large_lag_seabed", "single_moving_bottom"):
        ld0 = float(rng.uniform(5.4, 6.5)) if cond == "large_lag_seabed" else float(rng.uniform(2.4, 7.0))
        sol = se.solve_seabed_geometry(ld0, dt_ms, z_h, h_bot)
        le0, z0, r0 = sol if sol is not None else (ld0 + (2.0 * h_bot / z_h) * dt_ms, 0.75 * dt_ms, 5000.0)
        ang = float(rng.uniform(0.0, 2.0 * np.pi))
        vr, vz = 20.0 * math.cos(ang), 20.0 * math.sin(ang)
        for t0 in marks:
            if cond == "single_moving_bottom":
                el = t0 - marks[0]
                rk = max(100.0, r0 + vr * el)
                zk = min(max(20.0, z0 + vz * el), z_h - 20.0)
                dk = math.hypot(rk, z_h - zk)
                dbk = math.hypot(rk, z_h + 2.0 * h_bot - zk)
                ek = math.hypot(rk, z_h + zk)
                ebk = math.hypot(rk, z_h + 2.0 * h_bot + zk)
                ldk, lek, dtk = (dbk - dk) / 1.5, (ebk - ek) / 1.5, (ek - dk) / 1.5
            else:
                ldk, lek, dtk = ld0, le0, dt_ms
            g = 10.0 ** float(rng.normal(0.0, 0.08))
            _add_pulse(sd, t0, g, fc, width_s, phase)
            _add_pulse(sd, t0 + ldk * 1e-3, -0.60 * g, fc, width_s, phase)
            te = t0 + dtk * 1e-3 + float(rng.normal(0.0, 0.00015))
            _add_pulse(se_buf, te, -0.65 * g, fc, width_s, phase)
            _add_pulse(se_buf, te + lek * 1e-3, 0.39 * g, fc, width_s, phase)
    elif cond != "noise_only":
        assert ipi_ms is not None
        amps = [1.0, 0.15, 0.05] if cond == "offaxis_weak_p1" else [float(rng.uniform(0.35, 1.0)), 1.0, float(rng.uniform(0.25, 0.55)), float(rng.uniform(0.08, 0.22))]
        bld = float(rng.uniform(2.2, 3.2))
        ble = se.exact_seabed_e_lag(bld, dt_ms, z_h, h_bot) or (bld + (2.0 * h_bot / z_h) * dt_ms)
        sub_u, sub_a = float(rng.uniform(0.35, 0.65)), float(rng.uniform(0.25, 0.50))
        for k, t0 in enumerate(marks):
            g = 10.0 ** float(rng.normal(0.0, 0.08))
            comps = [(p * ipi_ms * 1e-3 * (1.0 + float(rng.normal(0.0, 0.002))), g * a) for p, a in enumerate(amps)]
            if cond == "single_subpulse":
                comps.append((sub_u * ipi_ms * 1e-3, g * sub_a))
            if cond == "single_bystander" and k % 2 == 0:
                comps.append((float(rng.uniform(0.002, 0.015)), g * float(rng.uniform(0.5, 1.4))))
            for rel, a in comps:
                _add_pulse(sd, t0 + rel, a, fc, width_s, phase)
                if cond == "real_ipi_plus_seabed":
                    _add_pulse(sd, t0 + rel + bld * 1e-3, -0.35 * a, fc, width_s, phase)
            te = t0 + dt_ms * 1e-3 + float(rng.normal(0.0, 0.00015))
            for rel, a in comps:
                _add_pulse(se_buf, te + rel, -0.65 * a, fc, width_s, phase)
                if cond == "real_ipi_plus_seabed":
                    _add_pulse(se_buf, te + rel + ble * 1e-3, 0.65 * 0.35 * a, fc, width_s, phase)

    se_buf = sosfiltfilt(lp, se_buf)
    x = sd + se_buf
    if cond != "noise_only":
        x = x / max(float(np.max(np.abs(x))), 0.25) * 0.4
    sigma = 0.4 / (10.0 ** (snr_db / 20.0))
    ns = butter(2, [1000.0, 30000.0], btype="bandpass", fs=SYNTH_SR, output="sos")
    noise = sosfiltfilt(ns, rng.normal(0.0, 1.0, len(x)))
    noise *= sigma / max(float(np.std(noise)), 1e-12)
    return x + noise, marks


def _med_clean_e_snr(caudit: list[dict]) -> float | None:
    vals = [r["e_snr_db"] for r in caudit if r["e_collision"] == 0 and math.isfinite(r["e_snr_db"])]
    return float(np.median(vals)) if vals else None


def validate_synth(out_dir: pathlib.Path) -> dict:
    rng = np.random.default_rng(SYNTH_SEED)
    conds = (
        "single_clean", "single_pulse_seabed", "large_lag_seabed", "single_moving_bottom",
        "offaxis_weak_p1", "real_ipi_plus_seabed", "single_subpulse",
        "two_whales_sep", "two_whales_tight", "low_snr_two_whales", "single_bystander", "noise_only",
    )
    trials: list[dict] = []
    summary: dict[str, dict] = {}
    for cond in conds:
        rows_c: list[dict] = []
        for tid in range(SYNTH_TRIALS):
            z_h = float(SYNTH_ZH[tid % len(SYNTH_ZH)])
            h_bot = 14.5 if cond in ("large_lag_seabed", "single_moving_bottom") else (10.0 if (tid // 2) % 2 == 0 else 14.5)
            dt_ms = (226.0 if tid % 2 == 0 else 305.0) if cond == "large_lag_seabed" else float(SYNTH_DT_MS[tid % len(SYNTH_DT_MS)])
            if cond == "offaxis_weak_p1":
                snr_db = float(rng.uniform(22.0, 34.0))
            elif cond == "low_snr_two_whales":
                snr_db = float(rng.uniform(12.0, 16.0))
            else:
                snr_db = float(rng.uniform(16.0, 30.0))
            n_clk = int(rng.integers(5, 9))

            if cond in ("single_clean", "two_whales_sep", "two_whales_tight", "low_snr_two_whales"):
                i1 = float(rng.uniform(2.2, 7.5 if cond == "single_clean" else 6.0))
                if cond == "single_clean":
                    i2 = i1
                elif cond == "two_whales_tight":
                    i2 = i1 + float(rng.uniform(0.30, 0.45))
                else:
                    i2 = i1 + float(rng.uniform(0.40, 2.00))
                x1, m1 = _synth_coda(rng, z_h, h_bot, dt_ms, i1, snr_db, "single_clean", n_clk)
                x2, m2 = _synth_coda(rng, z_h, h_bot, dt_ms, i2, snr_db, "single_clean", n_clk)
                dt_nom1 = dt_ms + float(rng.uniform(-SYNTH_ECHO_OFFSET_MS, SYNTH_ECHO_OFFSET_MS))
                dt_nom2 = dt_ms + float(rng.uniform(-SYNTH_ECHO_OFFSET_MS, SYNTH_ECHO_OFFSET_MS))
                c1, a1 = se.process_call_stack(x1, SYNTH_SR, 0.0, m1, dt_nom1, z_h, m1)
                c2, a2 = se.process_call_stack(x2, SYNTH_SR, 0.0, m2, dt_nom2, z_h, m2)
                c1["in_exchange"] = c2["in_exchange"] = 1
                ev = se.exchange_verdict([c1, c2])
                pair_feas = int(min(c1["n_d_valid"], c1["n_e_valid"], c2["n_d_valid"], c2["n_e_valid"]) >= se.MIN_CLEAN_CLICKS)
                e_snr1, e_snr2 = _med_clean_e_snr(a1), _med_clean_e_snr(a2)
                min_e_snr = min(v for v in (e_snr1, e_snr2) if v is not None) if (e_snr1 is not None or e_snr2 is not None) else None
                rec = {
                    "cond": cond, "trial": tid, "z_h_m": z_h, "h_bot_m": h_bot, "dt_ms": dt_ms,
                    "dt_nom1_ms": round(dt_nom1, 2), "med_e_snr1_db": _fmt(e_snr1, 2), "min_pair_e_snr_db": _fmt(min_e_snr, 2),
                    "true_ipi1_ms": round(i1, 4), "true_ipi2_ms": round(i2, 4),
                    "pair_feasible": pair_feas,
                    "status1": c1["status"], "status2": c2["status"],
                    "est_ipi1_ms": _fmt(c1["d_ipi_ms"]), "est_ipi2_ms": _fmt(c2["d_ipi_ms"]),
                    "err1_ms": _fmt(abs(c1["d_ipi_ms"] - i1) if c1["d_ipi_ms"] is not None else None),
                    "err2_ms": _fmt(abs(c2["d_ipi_ms"] - i2) if c2["d_ipi_ms"] is not None else None),
                    "seabed_shift1": c1["seabed_shift"], "d_jk_ok1": c1["d_jk_ok"],
                    "t3794_nom_excl1": c1["t3794_nom_union_excl"],
                    "ex_verdict": ev["verdict"],
                }
            else:
                i1 = None if cond in ("single_pulse_seabed", "large_lag_seabed", "single_moving_bottom", "noise_only") else float(rng.uniform(2.2, 7.5))
                x1, m1 = _synth_coda(rng, z_h, h_bot, dt_ms, i1, snr_db, cond, n_clk)
                dt_nom1 = dt_ms + float(rng.uniform(-SYNTH_ECHO_OFFSET_MS, SYNTH_ECHO_OFFSET_MS))
                c1, a1 = se.process_call_stack(x1, SYNTH_SR, 0.0, m1, dt_nom1, z_h, m1)
                e_snr1 = _med_clean_e_snr(a1)
                rec = {
                    "cond": cond, "trial": tid, "z_h_m": z_h, "h_bot_m": h_bot, "dt_ms": dt_ms,
                    "dt_nom1_ms": round(dt_nom1, 2), "med_e_snr1_db": _fmt(e_snr1, 2), "min_pair_e_snr_db": "",
                    "true_ipi1_ms": _fmt(i1), "true_ipi2_ms": "",
                    "pair_feasible": 0,
                    "status1": c1["status"], "status2": "",
                    "est_ipi1_ms": _fmt(c1["d_ipi_ms"]), "est_ipi2_ms": "",
                    "err1_ms": _fmt(abs(c1["d_ipi_ms"] - i1) if (i1 is not None and c1["d_ipi_ms"] is not None) else None),
                    "err2_ms": "",
                    "seabed_shift1": c1["seabed_shift"], "d_jk_ok1": c1["d_jk_ok"],
                    "t3794_nom_excl1": c1["t3794_nom_union_excl"],
                    "ex_verdict": "",
                }
            rows_c.append(rec)
            trials.append(rec)

        errs_vd = [float(r["err1_ms"]) for r in rows_c if r["err1_ms"] != "" and r["status1"] == "verified_dual"]
        gross1 = sum(1 for r in rows_c if r["status1"] == "verified_dual" and r["true_ipi1_ms"] != "" and abs(float(r["est_ipi1_ms"]) / float(r["true_ipi1_ms"]) - 1.0) > 0.05)
        gross2 = sum(1 for r in rows_c if r["status2"] == "verified_dual" and r["true_ipi2_ms"] != "" and abs(float(r["est_ipi2_ms"]) / float(r["true_ipi2_ms"]) - 1.0) > 0.05)
        n_res = sum(1 for r in rows_c if r["ex_verdict"] in ("multi_caller", "single_consistent"))
        n_mc = sum(1 for r in rows_c if r["ex_verdict"] == "multi_caller")
        n_feas = sum(int(r["pair_feasible"]) for r in rows_c)
        entry = {
            "n_trials": len(rows_c),
            "n_pair_feasible": n_feas,
            "n_verified_dual": sum(1 for r in rows_c if r["status1"] == "verified_dual"),
            "n_shifted_seabed": sum(1 for r in rows_c if r["status1"] == "shifted_seabed"),
            "n_disagreed_other": sum(1 for r in rows_c if r["status1"] == "disagreed_other"),
            "n_direct_only_conf": sum(1 for r in rows_c if r["status1"] == "direct_only_conf"),
            "n_unclear": sum(1 for r in rows_c if r["status1"] == "unclear"),
            "n_t3794_nom_excl1": sum(int(r["t3794_nom_excl1"]) for r in rows_c),
            "med_abs_err_vd_ms": round(float(np.median(errs_vd)), 4) if errs_vd else None,
            "n_gross_vd1": gross1,
            "n_gross_vd2": gross2,
            "n_ex_multi_caller": n_mc,
            "n_ex_single_consistent": sum(1 for r in rows_c if r["ex_verdict"] == "single_consistent"),
            "n_ex_unresolved": sum(1 for r in rows_c if r["ex_verdict"] == "unresolved"),
            "n_ex_resolved": n_res,
            "cp95_upper_false_split": _cp95_upper_zero(n_res) if (cond == "single_clean" and n_mc == 0) else None,
        }
        if cond == "two_whales_sep":
            bands = {}
            for bname, pred in (("lt12_db", lambda v: v < 12.0), ("12_18_db", lambda v: 12.0 <= v < 18.0), ("ge18_db", lambda v: v >= 18.0)):
                sub_b = [r for r in rows_c if r["min_pair_e_snr_db"] != "" and pred(float(r["min_pair_e_snr_db"]))]
                bands[bname] = {"n_trials": len(sub_b), "n_multi_caller": sum(1 for r in sub_b if r["ex_verdict"] == "multi_caller")}
            entry["echo_snr_bands"] = bands
        summary[cond] = entry

    _write_tsv(out_dir / "val_synth_trials.tsv", list(trials[0].keys()), trials)
    return summary


def main() -> int:
    out_dir = HERE / "results"
    with tempfile.TemporaryDirectory(prefix="w2h_s07_v2_") as td:
        s19a_path, s07_dir = _download_s07_and_s19a(pathlib.Path(td))
        s07_res = validate_s07(s19a_path, s07_dir, out_dir)
    synth_res = validate_synth(out_dir)

    w1 = s07_res["wearer_focal1"]
    safety = {
        "s07_wearer_gross_le_5pct": w1["view_gross_gt5pct"] / max(w1["n_views_conf"], 1) <= 0.05,
        "s07_same_whale_split_le_5pct": w1["n_view_pairs_split_ge030"] / max(w1["n_view_pairs"], 1) <= 0.05,
        "synth_single_clean_false_split_eq_0": synth_res["single_clean"]["n_ex_multi_caller"] == 0 and synth_res["single_clean"]["n_ex_resolved"] >= 15,
        "synth_single_seabed_fp_le_5pct": synth_res["single_pulse_seabed"]["n_verified_dual"] <= int(0.05 * SYNTH_TRIALS),
        "synth_large_lag_seabed_fp_le_5pct": synth_res["large_lag_seabed"]["n_verified_dual"] <= int(0.05 * SYNTH_TRIALS),
        "synth_single_moving_bottom_fp_le_5pct": synth_res["single_moving_bottom"]["n_verified_dual"] <= int(0.05 * SYNTH_TRIALS),
        "synth_noise_fp_eq_0": synth_res["noise_only"]["n_verified_dual"] == 0,
    }
    tw = synth_res["two_whales_sep"]
    power_uncond = tw["n_ex_multi_caller"] >= int(0.50 * SYNTH_TRIALS)
    power_cond = tw["n_pair_feasible"] > 0 and (tw["n_ex_multi_caller"] / tw["n_pair_feasible"]) >= 0.75
    gate_checks = {**safety, "synth_two_whales_uncond_ge_50pct": power_uncond, "synth_two_whales_cond_ge_75pct": power_cond}
    if not all(safety.values()):
        status = "FAILED"
    elif power_uncond and power_cond:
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
