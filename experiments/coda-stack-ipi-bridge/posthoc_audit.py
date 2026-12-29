#!/usr/bin/env python3
"""Exploratory post-hoc audit addressing Round-1 & Round-2 blind review findings.

Explicitly exploratory (run after all 23 PHR_B calls had been evaluated in frozen v2).
Frozen v2 T-2994 tables (results/t2994_*) are preserved unchanged; val_s07_views.tsv omits
raw/invertible S19A columns while keeping val_summary.json aggregates unchanged. This audit:
  1. Removes the median_filter(..., mode='reflect') 1.80 ms boundary detrend bias via
     mode='nearest' + strict interior local maxima in (1.84, 9.96) ms (including on T-3794
     halves) and runs on S07+S19A, the EXACT same 480 synthetic PHR_B waveforms as validate.py
     (seed=20261232, identical SNR/IPI/RNG loop), and all 23 T-2994 PHR_B calls + quiet controls.
  2. Measures direct-path-anchored pure interior cepstra (zero AC involvement; note that
     _q_curve_from_z retains reflect median_filter, disclosed in the report): global interior
     cepstrum maxima on D and E, echo cepstrum at d_cep_lag +/- 0.15 ms and etw_spacing +/- 0.15 ms,
     compared against the empirical matched quiet-window echo cepstrum null distribution.
"""
from __future__ import annotations

import csv
import json
import math
import pathlib
import statistics
import sys
import tempfile

import numpy as np
import soundfile as sf
from scipy.ndimage import gaussian_filter1d, median_filter

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import eval_t2994 as ev
import stack_estimator as se
import validate as val


def stacked_rbar_unbiased(cuts: list[dict]) -> np.ndarray:
    """Detrend stacked log-envelope AC with mode='nearest' (zero bias on monotonic decay)."""
    rb = gaussian_filter1d(np.mean([c["ac_exc"] for c in cuts], axis=0), se.SMOOTH_AC_MS / se.LAG_STEP_MS)
    return rb - median_filter(rb, round(se.MED_WIN_MS / se.LAG_STEP_MS) + 1, mode="nearest")


def pick_joint_interior(a_v: np.ndarray, q_v: np.ndarray, lr: np.ndarray) -> tuple[float, float, float, float]:
    """Joint AC+cepstrum peak strictly over interior local maxima in (EDGE_LO_MS, EDGE_HI_MS)."""
    a_norm = np.maximum(a_v, 0.0) / max(float(np.percentile(np.maximum(a_v, 0.0), 75)), 0.015)
    q_norm = np.sqrt(np.maximum(q_v, 0.0) / max(float(np.median(q_v)), 1.0))
    score = a_norm + q_norm
    loc = np.zeros(len(score), dtype=bool)
    loc[1:-1] = (score[1:-1] > score[:-2]) & (score[1:-1] >= score[2:])
    loc &= (lr > se.EDGE_LO_MS) & (lr < se.EDGE_HI_MS)
    if np.any(loc):
        idxs = np.where(loc)[0]
        k = int(idxs[int(np.argmax(score[idxs]))])
    else:
        interior = np.where((lr > se.EDGE_LO_MS) & (lr < se.EDGE_HI_MS))[0]
        k = int(interior[int(np.argmax(score[interior]))])
    ipi = float(lr[k])
    far = (
        (np.abs(lr - ipi) > se.EXCL_1X_MS)
        & (np.abs(lr - 2.0 * ipi) > se.EXCL_2X_MS)
        & (np.abs(lr - 3.0 * ipi) > se.EXCL_3X_MS)
    )
    a_far = max(float(a_v[far].max()) if np.any(far) else 0.0, se.AC_FLOOR)
    q_far = max(float(q_v[far].max()) if np.any(far) else 1.0, se.CEP_FLOOR)
    return ipi, float(a_v[k]) / a_far, float(q_v[k]) / q_far, float(a_v[k])


def _half_ipi_unbiased(cuts: list[dict], fs: int, band: tuple[float, float] = se.BAND_PRIMARY) -> float | None:
    """Edge-fixed half-coda IPI for T-3794 disjoint-half bounds (no reflect AC bias)."""
    valid = [c for c in cuts if c["snr_db"] >= se.MIN_CLICK_SNR_DB]
    if not valid:
        return None
    rbar = stacked_rbar_unbiased(valid)
    q_c = se._q_curve_from_z(se._cep_z_matrix([c["cut_t"] for c in valid], fs, band))
    in_r = (se.LAG_GRID >= se.SEARCH_LO_MS) & (se.LAG_GRID <= se.SEARCH_HI_MS)
    ipi = pick_joint_interior(rbar[in_r], q_c[in_r], se.LAG_GRID[in_r])[0]
    return ipi if (se.EDGE_LO_MS < ipi < se.EDGE_HI_MS) else None


def stack_coda_edge_fixed(
    cuts: list[dict], fs: int, band: tuple[float, float] = se.BAND_PRIMARY, min_clicks: int = se.MIN_CLEAN_CLICKS,
) -> dict:
    """Edge-fixed coda stack (mode='nearest' + strict interior local maxima; same quality/JK rules)."""
    valid = [c for c in cuts if c["snr_db"] >= se.MIN_CLICK_SNR_DB]
    n = len(valid)
    if n < min_clicks:
        return {
            "n_valid": n, "ipi_ms": float("nan"), "q_ac": 0.0, "q_cep": 0.0, "ac_pk": 0.0,
            "jk_ok": False, "conf": "abstain", "reason": "too_few_clicks", "q_c_in": None, "lr": None,
        }
    rbar = stacked_rbar_unbiased(valid)
    z_t = se._cep_z_matrix([c["cut_t"] for c in valid], fs, band)
    q_c = se._q_curve_from_z(z_t)
    in_r = (se.LAG_GRID >= se.SEARCH_LO_MS) & (se.LAG_GRID <= se.SEARCH_HI_MS)
    lr = se.LAG_GRID[in_r]

    ipi, q_ac, q_cep, ac_pk = pick_joint_interior(rbar[in_r], q_c[in_r], lr)
    loo_diffs, loo_qs = [], []
    for drop in range(n):
        idx = [i for i in range(n) if i != drop]
        rb_s = stacked_rbar_unbiased([valid[i] for i in idx])
        qc_s = se._q_curve_from_z(z_t[idx])
        r_s = pick_joint_interior(rb_s[in_r], qc_s[in_r], lr)
        loo_diffs.append(abs(r_s[0] - ipi))
        loo_qs.append(max(r_s[1], r_s[2]))
    jk_ok = max(loo_diffs) <= se.JACKKNIFE_MAX_DIFF_MS and min(loo_qs) >= se.JACKKNIFE_MIN_Q
    non_edge = se.EDGE_LO_MS < ipi < se.EDGE_HI_MS
    qual_ok = (
        (q_ac >= 2.0 and ac_pk >= 0.04 and q_cep >= 1.1)
        or (q_cep >= 2.0 and q_ac >= 1.3 and ac_pk >= 0.03)
        or (q_ac >= 2.8 and ac_pk >= 0.07)
    )
    if not non_edge:
        conf, reason = "low", "edge_or_out_of_range"
    elif not qual_ok:
        conf, reason = "low", "low_joint_quality"
    elif not jk_ok:
        conf, reason = "low", "jackknife_unstable"
    else:
        conf, reason = "confident", "ok"
    return {
        "n_valid": n, "ipi_ms": ipi, "q_ac": q_ac, "q_cep": q_cep, "ac_pk": ac_pk,
        "jk_ok": jk_ok, "conf": conf, "reason": reason, "q_c_in": q_c[in_r], "lr": lr,
    }


def pure_cep_metrics(q_c_in: np.ndarray, lr: np.ndarray, ref_ms: float | None = None) -> dict:
    """Pure interior coherent cepstrum peak and optional direct-referenced echo check (no AC)."""
    idx_int = np.where((lr > se.EDGE_LO_MS) & (lr < se.EDGE_HI_MS))[0]
    k_max = int(idx_int[int(np.argmax(q_c_in[idx_int]))])
    lag_max = float(lr[k_max])
    val_max = float(q_c_in[k_max])
    far_max = (
        (np.abs(lr - lag_max) > se.EXCL_1X_MS)
        & (np.abs(lr - 2.0 * lag_max) > se.EXCL_2X_MS)
        & (np.abs(lr - 3.0 * lag_max) > se.EXCL_3X_MS)
    )
    q_max = val_max / max(float(q_c_in[far_max].max()) if np.any(far_max) else 1.0, se.CEP_FLOOR)
    out = {"cep_lag": lag_max, "cep_val": val_max, "cep_q": q_max}
    if ref_ms is not None and math.isfinite(ref_ms):
        m_ref = np.abs(lr - ref_ms) <= se.MATCH_TOL_MS
        if np.any(m_ref):
            v_ref = float(q_c_in[m_ref].max())
            far_ref = (
                (np.abs(lr - ref_ms) > se.EXCL_1X_MS)
                & (np.abs(lr - 2.0 * ref_ms) > se.EXCL_2X_MS)
                & (np.abs(lr - 3.0 * ref_ms) > se.EXCL_3X_MS)
            )
            q_ref = v_ref / max(float(q_c_in[far_ref].max()) if np.any(far_ref) else 1.0, se.CEP_FLOOR)
            out["at_ref_val"] = v_ref
            out["at_ref_q"] = q_ref
    return out


def _process_call_edge_fixed(
    x: np.ndarray, fs: int, t_off: float, click_times: list[float], echo_ms: float, z_h: float,
    direct_obstacles: list[float],
) -> tuple[dict, dict, dict]:
    """Same anchor/collision geometry as stack_estimator.process_call_stack with edge-fixed stack & halves."""
    obstacles = sorted(direct_obstacles + [t + echo_ms * 1e-3 for t in click_times])
    d_cuts, e_cuts, lags, clean_e_snrs = [], [], [], []
    for t_abs in click_times:
        d_col = se.has_neighbor_collision(t_abs, obstacles, ignore_time=t_abs)
        dc = se.extract_click_cut(x, fs, t_abs - t_off, se.SEARCH_DIRECT_S)
        t_d_abs = t_off + dc["t_anchor_s"] if dc is not None else t_abs
        if dc is not None and not d_col and se.has_neighbor_collision(t_d_abs, obstacles, ignore_time=t_abs):
            d_col = True
        if dc is not None and not d_col:
            d_cuts.append(dc)

        t_e_own = t_abs + echo_ms * 1e-3
        t_e_nom = t_d_abs + echo_ms * 1e-3
        e_col = se.has_neighbor_collision(t_e_nom, obstacles, ignore_time=t_e_own)
        ec = se.extract_click_cut(x, fs, t_e_nom - t_off, se.SEARCH_ECHO_S)
        if ec is not None and not e_col and se.has_neighbor_collision(t_off + ec["t_anchor_s"], obstacles, ignore_time=t_e_own):
            e_col = True
        if ec is not None and not e_col:
            e_cuts.append(ec)
            if math.isfinite(ec["snr_db"]):
                clean_e_snrs.append(ec["snr_db"])
        if dc is not None and ec is not None and not d_col and not e_col:
            lags.append((ec["t_anchor_s"] - dc["t_anchor_s"]) * 1e3)

    d_res = stack_coda_edge_fixed(d_cuts, fs)
    e_res = stack_coda_edge_fixed(e_cuts, fs)
    d_ok = d_res["conf"] == "confident"
    e_ok = e_res["conf"] == "confident"
    vd = int(d_ok and e_ok and round(abs(d_res["ipi_ms"] - e_res["ipi_ms"]), 6) <= se.MATCH_TOL_MS)

    dur_s = click_times[-1] - click_times[0] if len(click_times) >= 2 else 0.0
    dt_drift = max(1.0, max(lags) - min(lags)) if len(lags) >= 2 else 4.0
    d_v = [c for c in d_cuts if c["snr_db"] >= se.MIN_CLICK_SNR_DB]
    e_v = [c for c in e_cuts if c["snr_db"] >= se.MIN_CLICK_SNR_DB]
    nd, ne = len(d_v) // 2, len(e_v) // 2
    d1 = _half_ipi_unbiased(d_v[:nd], fs) if nd >= 1 else None
    d2 = _half_ipi_unbiased(d_v[nd:], fs) if len(d_v) - nd >= 1 else None
    e1 = _half_ipi_unbiased(e_v[:ne], fs) if ne >= 1 else None
    e2 = _half_ipi_unbiased(e_v[ne:], fs) if len(e_v) - ne >= 1 else None
    t3794 = se.check_t3794_dual(d1, d2, e1, e2, z_h, dur_s, echo_ms, dt_drift, (10.0, 14.5), False)
    meta = {
        "in_exchange": 1, "status": "verified_dual" if vd else "other",
        "d_jk_ok": int(d_res["jk_ok"]), "e_jk_ok": int(e_res["jk_ok"]),
        "t3794_nom_union_excl": int(t3794["union_same_half"]),
        "d_ipi_ms": d_res["ipi_ms"], "vd": vd,
        "n_d_valid": d_res["n_valid"], "n_e_valid": e_res["n_valid"],
        "med_clean_e_snr_db": float(np.median(clean_e_snrs)) if clean_e_snrs else None,
    }
    return d_res, e_res, meta


def run_edge_fixed_validation() -> dict:
    """Re-run S07+S19A and the EXACT same 480 synthetic waveforms as validate.py (seed=20261232)."""
    with tempfile.TemporaryDirectory(prefix="w2h_posthoc_s07_") as td:
        s19a_path, s07_dir = val._download_s07_and_s19a(pathlib.Path(td))
        with s19a_path.open(newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        pairs = val._sequence_map(s07_dir, rows)
        vrows = []
        for clip, line in pairs:
            if line is None:
                continue
            r = rows[line - 2]
            x, fs = sf.read(str(s07_dir / f"{clip}.wav"), always_2d=True, dtype="float64")
            fs_i = int(fs)
            n = int(r["nClicks"])
            gaps = [float(r[f"ICI{k}"]) for k in range(1, min(n, 41))]
            clicks = list(0.5 + np.cumsum([0.0] + gaps))
            tab_valid = [float(r[f"IPI{k}"]) for k in range(1, min(n, 40) + 1) if 0.0 < float(r[f"IPI{k}"]) < 100.0]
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
            s0 = stack_coda_edge_fixed(c0_cuts, fs_i)
            s1 = stack_coda_edge_fixed(c1_cuts, fs_i)
            ch_ag = int(round(abs(s0["ipi_ms"] - s1["ipi_ms"]), 6) <= se.MATCH_TOL_MS) if (s0["conf"] == "confident" and s1["conf"] == "confident") else None
            vrows.append({"focal": focal, "s0": s0, "tab_med": tab_med, "ch_ag": ch_ag})

    def _agg_s07(foc: int) -> dict:
        vs = [v for v in vrows if v["focal"] == foc]
        vc = [v for v in vs if v["s0"]["conf"] == "confident" and math.isfinite(v["tab_med"])]
        errs = [abs(v["s0"]["ipi_ms"] - v["tab_med"]) for v in vc]
        gross = sum(1 for v in vc if abs(v["s0"]["ipi_ms"] / v["tab_med"] - 1.0) > 0.05)
        chp = [v["ch_ag"] for v in vs if v["ch_ag"] is not None]
        npairs = nsplit = 0
        for i in range(len(vc)):
            for j in range(i + 1, len(vc)):
                npairs += 1
                if round(abs(vc[i]["s0"]["ipi_ms"] - vc[j]["s0"]["ipi_ms"]), 6) >= se.DIFF_MIN_MS:
                    nsplit += 1
        return {
            "n_views": len(vs),
            "n_views_conf": len(vc),
            "view_med_abs_err_ms": round(float(np.median(errs)), 4) if errs else None,
            "view_gross_gt5pct": gross,
            "n_ch_pairs": len(chp),
            "n_ch_agree_015": sum(chp),
            "n_view_pairs": npairs,
            "n_view_pairs_split_ge030": nsplit,
        }

    s07_summary = {
        "n_matched_views": len(vrows),
        "wearer_focal1": _agg_s07(1),
        "non_wearer_focal0": _agg_s07(0),
    }

    # Identical RNG/parameter loop to validate.validate_synth() so edge-fixed runs on the EXACT same 480 waveforms
    rng = np.random.default_rng(val.SYNTH_SEED)
    conds = (
        "single_clean", "single_pulse_seabed", "large_lag_seabed", "single_moving_bottom",
        "offaxis_weak_p1", "real_ipi_plus_seabed", "single_subpulse",
        "two_whales_sep", "two_whales_tight", "low_snr_two_whales", "single_bystander", "noise_only",
    )
    syn_summary = {}
    for cond in conds:
        n_vd = n_mc = n_sc = n_feas = 0
        bands = {"lt12_db": [0, 0], "12_18_db": [0, 0], "ge18_db": [0, 0]}
        for tid in range(val.SYNTH_TRIALS):
            z_h = float(val.SYNTH_ZH[tid % len(val.SYNTH_ZH)])
            h_bot = 14.5 if cond in ("large_lag_seabed", "single_moving_bottom") else (10.0 if (tid // 2) % 2 == 0 else 14.5)
            dt_ms = (226.0 if tid % 2 == 0 else 305.0) if cond == "large_lag_seabed" else float(val.SYNTH_DT_MS[tid % len(val.SYNTH_DT_MS)])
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
                x1, m1 = val._synth_coda(rng, z_h, h_bot, dt_ms, i1, snr_db, "single_clean", n_clk)
                x2, m2 = val._synth_coda(rng, z_h, h_bot, dt_ms, i2, snr_db, "single_clean", n_clk)
                dt_nom1 = dt_ms + float(rng.uniform(-val.SYNTH_ECHO_OFFSET_MS, val.SYNTH_ECHO_OFFSET_MS))
                dt_nom2 = dt_ms + float(rng.uniform(-val.SYNTH_ECHO_OFFSET_MS, val.SYNTH_ECHO_OFFSET_MS))
                _d1, _e1, c1 = _process_call_edge_fixed(x1, val.SYNTH_SR, 0.0, m1, dt_nom1, z_h, m1)
                _d2, _e2, c2 = _process_call_edge_fixed(x2, val.SYNTH_SR, 0.0, m2, dt_nom2, z_h, m2)
                n_vd += c1["vd"]
                n_feas += int(min(c1["n_d_valid"], c1["n_e_valid"], c2["n_d_valid"], c2["n_e_valid"]) >= se.MIN_CLEAN_CLICKS)
                ex_v = se.exchange_verdict([c1, c2])["verdict"]
                n_mc += int(ex_v == "multi_caller")
                n_sc += int(ex_v == "single_consistent")
                if cond == "two_whales_sep":
                    es_vals = [v for v in (c1["med_clean_e_snr_db"], c2["med_clean_e_snr_db"]) if v is not None]
                    if es_vals:
                        mp = min(es_vals)
                        bk = "lt12_db" if mp < 12.0 else ("12_18_db" if mp < 18.0 else "ge18_db")
                        bands[bk][0] += 1
                        bands[bk][1] += int(ex_v == "multi_caller")
            else:
                i1 = None if cond in ("single_pulse_seabed", "large_lag_seabed", "single_moving_bottom", "noise_only") else float(rng.uniform(2.2, 7.5))
                x1, m1 = val._synth_coda(rng, z_h, h_bot, dt_ms, i1, snr_db, cond, n_clk)
                dt_nom1 = dt_ms + float(rng.uniform(-val.SYNTH_ECHO_OFFSET_MS, val.SYNTH_ECHO_OFFSET_MS))
                _d1, _e1, c1 = _process_call_edge_fixed(x1, val.SYNTH_SR, 0.0, m1, dt_nom1, z_h, m1)
                n_vd += c1["vd"]

        entry = {
            "n_trials": val.SYNTH_TRIALS,
            "n_pair_feasible": n_feas,
            "n_verified_dual": n_vd,
            "n_ex_multi_caller": n_mc,
            "n_ex_single_consistent": n_sc,
            "n_ex_resolved": n_mc + n_sc,
        }
        if cond == "two_whales_sep":
            entry["echo_snr_bands"] = {k: {"n_trials": v[0], "n_multi_caller": v[1]} for k, v in bands.items()}
        syn_summary[cond] = entry

    w1 = s07_summary["wearer_focal1"]
    safety = {
        "s07_wearer_gross_le_5pct": w1["view_gross_gt5pct"] / max(w1["n_views_conf"], 1) <= 0.05,
        "s07_same_whale_split_le_5pct": w1["n_view_pairs_split_ge030"] / max(w1["n_view_pairs"], 1) <= 0.05,
        "synth_single_clean_false_split_eq_0": syn_summary["single_clean"]["n_ex_multi_caller"] == 0 and syn_summary["single_clean"]["n_ex_resolved"] >= 15,
        "synth_single_seabed_fp_le_5pct": syn_summary["single_pulse_seabed"]["n_verified_dual"] <= int(0.05 * val.SYNTH_TRIALS),
        "synth_large_lag_seabed_fp_le_5pct": syn_summary["large_lag_seabed"]["n_verified_dual"] <= int(0.05 * val.SYNTH_TRIALS),
        "synth_single_moving_bottom_fp_le_5pct": syn_summary["single_moving_bottom"]["n_verified_dual"] <= int(0.05 * val.SYNTH_TRIALS),
        "synth_noise_fp_eq_0": syn_summary["noise_only"]["n_verified_dual"] == 0,
    }
    tw = syn_summary["two_whales_sep"]
    p_un = tw["n_ex_multi_caller"] >= int(0.50 * val.SYNTH_TRIALS)
    p_co = tw["n_pair_feasible"] > 0 and (tw["n_ex_multi_caller"] / tw["n_pair_feasible"]) >= 0.75
    st = "FAILED" if not all(safety.values()) else ("VALIDATED" if (p_un and p_co) else "LIMITED_POWER")
    return {
        "synth_seed": val.SYNTH_SEED,
        "same_waveforms_as_validate_py": True,
        "validation_status": st,
        "gate_checks": {**safety, "synth_two_whales_uncond_ge_50pct": p_un, "synth_two_whales_cond_ge_75pct": p_co},
        "s07_sw061b": s07_summary,
        "synthetic_phr_b": syn_summary,
    }


def run_t2994_posthoc(out_dir: pathlib.Path) -> dict:
    fnames = sorted({t[1] for t in ev.TARGETS})
    meta_map = ev._load_recording_meta(set(fnames))
    role_map = ev._classify_exchange_roles(ev.TARGETS)
    etw_map = ev._load_echo_tells_who()

    call_rows: list[dict] = []
    noise_rows: list[dict] = []

    for fname in fnames:
        m = meta_map[fname]
        parts = fname.split("_")
        stamp = f"20{parts[3]}_{parts[4].split('.')[0]}"
        all_t, by_start = ev._load_catalog_clicks(fname)
        sub_targets = [t for t in ev.TARGETS if t[1] == fname]
        with tempfile.TemporaryDirectory(prefix="w2h_posthoc_phr_") as td:
            dst = pathlib.Path(td) / fname
            ev._download_verify(m["gcs_object"], m["size_bytes"], m["gcs_md5"], m["sha256"], dst)
            blocks = se.parse_harp_blocks(dst)

            for stratum, _fn, ex_id, call_s, echo_ms, _way, _eye, z_h in sub_targets:
                in_ex, _role = role_map[(fname, call_s)]
                key = round(call_s, 4)
                click_times = by_start[key]
                blk = next((s0, s1, sr) for s0, s1, _iso, sr in blocks if s0 <= click_times[0] - 0.8 and click_times[-1] + echo_ms * 1e-3 + 0.8 < s1)
                bs0, bs1, sr = blk
                w0 = max(bs0, click_times[0] - 0.8)
                w1 = min(bs1, click_times[-1] + echo_ms * 1e-3 + 0.8)
                x, sr_r = sf.read(str(dst), start=int(round(w0 * sr)), stop=int(round(w1 * sr)), dtype="float64")
                if x.ndim > 1:
                    x = x[:, 0]
                sr_i = int(sr_r)

                d_ef, e_ef, meta = _process_call_edge_fixed(x, sr_i, w0, click_times, echo_ms, z_h, all_t)
                etw_sp, _etw_h2 = etw_map[(stamp, key)]
                d_cep = pure_cep_metrics(d_ef["q_c_in"], d_ef["lr"])
                e_cep_d = pure_cep_metrics(e_ef["q_c_in"], e_ef["lr"], ref_ms=d_cep["cep_lag"])
                e_cep_etw = pure_cep_metrics(e_ef["q_c_in"], e_ef["lr"], ref_ms=etw_sp)

                call_rows.append({
                    "stratum": stratum, "file_name": fname, "exchange_id": ex_id,
                    "call_start_s": f"{call_s:.4f}", "in_exchange": in_ex,
                    "ef_d_ipi_ms": ev._fmt(d_ef["ipi_ms"]), "ef_d_q_ac": ev._fmt(d_ef["q_ac"], 2),
                    "ef_d_q_cep": ev._fmt(d_ef["q_cep"], 2), "ef_d_ac_pk": ev._fmt(d_ef["ac_pk"], 3),
                    "ef_d_jk_ok": int(d_ef["jk_ok"]), "ef_d_conf": d_ef["conf"],
                    "ef_e_ipi_ms": ev._fmt(e_ef["ipi_ms"]), "ef_e_q_ac": ev._fmt(e_ef["q_ac"], 2),
                    "ef_e_q_cep": ev._fmt(e_ef["q_cep"], 2), "ef_e_ac_pk": ev._fmt(e_ef["ac_pk"], 3),
                    "ef_e_jk_ok": int(e_ef["jk_ok"]), "ef_e_conf": e_ef["conf"],
                    "ef_verified_dual": meta["vd"],
                    "d_cep_lag_ms": ev._fmt(d_cep["cep_lag"]), "d_cep_val": ev._fmt(d_cep["cep_val"], 2),
                    "d_cep_q": ev._fmt(d_cep["cep_q"], 2),
                    "e_cep_lag_ms": ev._fmt(e_cep_d["cep_lag"]), "e_cep_val": ev._fmt(e_cep_d["cep_val"], 2),
                    "e_cep_q": ev._fmt(e_cep_d["cep_q"], 2),
                    "e_at_dcep_val": ev._fmt(e_cep_d.get("at_ref_val"), 2),
                    "e_at_dcep_q": ev._fmt(e_cep_d.get("at_ref_q"), 2),
                    "etw_spacing_ms": f"{etw_sp:.2f}",
                    "e_at_etw_val": ev._fmt(e_cep_etw.get("at_ref_val"), 2),
                    "e_at_etw_q": ev._fmt(e_cep_etw.get("at_ref_q"), 2),
                })

                noise_obs = sorted(all_t + [t + echo_ms * 1e-3 for t in click_times])
                q_times: list[float] = []
                for t_abs in click_times:
                    qt = ev._pick_quiet_time(t_abs, echo_ms, noise_obs, q_times, w0, w1)
                    if qt is not None:
                        q_times.append(qt)
                q_d_cuts = [c for qt in q_times if (c := se.extract_click_cut(x, sr_i, qt - w0, se.SEARCH_DIRECT_S)) is not None]
                q_e_cuts = [c for qt in q_times if (c := se.extract_click_cut(x, sr_i, qt + echo_ms * 1e-3 - w0, se.SEARCH_ECHO_S)) is not None]
                qd = stack_coda_edge_fixed(q_d_cuts, sr_i)
                qe = stack_coda_edge_fixed(q_e_cuts, sr_i)
                q_vd = int(
                    qd["conf"] == "confident" and qe["conf"] == "confident"
                    and round(abs(qd["ipi_ms"] - qe["ipi_ms"]), 6) <= se.MATCH_TOL_MS
                )
                qm = pure_cep_metrics(qe["q_c_in"], qe["lr"], ref_ms=d_cep["cep_lag"]) if qe["q_c_in"] is not None else {}
                noise_rows.append({
                    "stratum": stratum, "file_name": fname, "exchange_id": ex_id,
                    "call_start_s": f"{call_s:.4f}", "n_quiet": len(q_times),
                    "ef_d_conf": qd["conf"], "ef_e_conf": qe["conf"],
                    "ef_noise_verified_dual": q_vd,
                    "noise_both_non_abstain": int(qd["conf"] != "abstain" and qe["conf"] != "abstain"),
                    "noise_e_cep_val": ev._fmt(qm.get("cep_val"), 2),
                    "noise_e_at_dcep_val": ev._fmt(qm.get("at_ref_val"), 2),
                })

    ev._write_tsv(out_dir / "posthoc_t2994_audit.tsv", list(call_rows[0].keys()), call_rows)
    ev._write_tsv(out_dir / "posthoc_noise_audit.tsv", list(noise_rows[0].keys()), noise_rows)

    clicks = list(csv.DictReader((out_dir / "t2994_click_lags.tsv").open(encoding="utf-8"), delimiter="\t"))
    valid_e_meds = []
    for r in call_rows:
        sub = [c for c in clicks if c["file_name"] == r["file_name"] and c["call_start_s"] == r["call_start_s"]]
        es = [float(c["e_snr_db"]) for c in sub if int(c["e_collision"]) == 0 and c["e_snr_db"] != "" and float(c["e_snr_db"]) >= se.MIN_CLICK_SNR_DB]
        valid_e_meds.append(statistics.median(es))

    null_g = [float(r["noise_e_cep_val"]) for r in noise_rows if r["noise_e_cep_val"] != ""]
    null_d = [float(r["noise_e_at_dcep_val"]) for r in noise_rows if r["noise_e_at_dcep_val"] != ""]
    null_g_max = max(null_g)
    null_d_max = max(null_d)

    above_d = [f"{r['exchange_id']}@{r['call_start_s']}" for r in call_rows if float(r["e_at_dcep_val"]) > null_d_max]
    above_g = [f"{r['exchange_id']}@{r['call_start_s']}" for r in call_rows if float(r["e_cep_val"]) > null_g_max]

    eff_noise = {}
    for st in ("exploratory_reanalysis", "unopened_in_task"):
        sub = [r for r in noise_rows if r["stratum"] == st]
        n_both = sum(int(r["noise_both_non_abstain"]) for r in sub)
        eff_noise[st] = {
            "n_calls": len(sub),
            "n_quiet_ge3": sum(1 for r in sub if int(r["n_quiet"]) >= se.MIN_CLEAN_CLICKS),
            "n_both_non_abstain": n_both,
            "both_half_met": n_both >= (len(sub) + 1) // 2,
        }

    return {
        "n_calls": len(call_rows),
        "n_exchange_calls": sum(int(r["in_exchange"]) for r in call_rows),
        "n_ef_d_conf": sum(1 for r in call_rows if r["ef_d_conf"] == "confident"),
        "n_ef_e_conf": sum(1 for r in call_rows if r["ef_e_conf"] == "confident"),
        "n_ef_verified_dual": sum(int(r["ef_verified_dual"]) for r in call_rows),
        "n_ef_noise_verified_dual": sum(int(r["ef_noise_verified_dual"]) for r in noise_rows),
        "n_calls_med_valid_e_snr_ge12": sum(1 for v in valid_e_meds if v >= 12.0),
        "n_calls_med_valid_e_snr_ge15_8": sum(1 for v in valid_e_meds if v >= 15.8),
        "n_calls_med_valid_e_snr_ge18": sum(1 for v in valid_e_meds if v >= 18.0),
        "quiet_echo_null": {
            "n_eval": len(null_g),
            "global_max_median": round(statistics.median(null_g), 2),
            "global_max_max": round(null_g_max, 2),
            "at_dcep_median": round(statistics.median(null_d), 2),
            "at_dcep_max": round(null_d_max, 2),
        },
        "n_below_quiet_null_at_dcep_all": sum(1 for r in call_rows if float(r["e_at_dcep_val"]) <= null_d_max),
        "n_below_quiet_null_at_dcep_ex": sum(1 for r in call_rows if int(r["in_exchange"]) == 1 and float(r["e_at_dcep_val"]) <= null_d_max),
        "n_below_quiet_null_global_all": sum(1 for r in call_rows if float(r["e_cep_val"]) <= null_g_max),
        "above_quiet_null_at_dcep_calls": above_d,
        "above_quiet_null_global_calls": above_g,
        "n_pure_cep_at_dcep_q_ge2": sum(1 for r in call_rows if float(r["e_at_dcep_q"]) >= 2.0),
        "n_pure_cep_at_dcep_q_ge1_5": sum(1 for r in call_rows if float(r["e_at_dcep_q"]) >= 1.5),
        "n_pure_cep_at_etw_q_ge2": sum(1 for r in call_rows if float(r["e_at_etw_q"]) >= 2.0),
        "effective_noise_coverage": eff_noise,
    }


def main() -> int:
    out_dir = HERE / "results"
    ef_val = run_edge_fixed_validation()
    t2994_ph = run_t2994_posthoc(out_dir)
    summary = {
        "exploratory_note": "Post-hoc audit run after viewing all 23 PHR_B calls (Round-1/2 review); T-2994 frozen outputs preserved unchanged and edge_fixed_validation runs on the exact same 480 synthetic waveforms as validate.py.",
        "edge_fixed_validation": ef_val,
        "t2994_posthoc": t2994_ph,
    }
    (out_dir / "posthoc_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
