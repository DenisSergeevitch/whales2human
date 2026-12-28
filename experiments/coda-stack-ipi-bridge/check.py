#!/usr/bin/env python3
"""Independent Python 3 stdlib verifier for v2 coda-stack-ipi-bridge (zero imports from experiment code).

Fail-closed verification of:
  1. val_summary.json vs val_s07_views.tsv and val_synth_trials.tsv (including unfiltered
     wearer_focal1 view_pairs, gross1/gross2, t3794_nom_excl1, pair_feasible, echo_snr_bands,
     cp95, gate_checks, validation_status).
  2. t2994_summary.json (when present, or whenever any t2994_*.tsv exists) vs t2994_calls.tsv,
     t2994_click_lags.tsv, and t2994_noise_calls.tsv: verifies all 23 exact targets across both strata,
     independently recomputes n_clicks/n_d_col/n_e_col/n_d_valid/n_e_valid/dt_drift_ms from click lags,
     seabed intervals and PR #3794 dual-{10, 14.5} m bounds in 42-digit Decimal, call statuses, noise
     counts, and exchange verdicts.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import pathlib
import sys
from decimal import Decimal, getcontext

getcontext().prec = 42
D = Decimal
EPS = D("0.000001")
C = D("1500")
M = D("1.5")
TOL = D("0.15")
DIFF_MIN = D("0.30")
SHIFT_TOL = D("0.50")
PROBE_MIN = D("2.0")
MIN_SNR = D("6.0")

# (stratum, file_name, call_start_s, exchange_id, in_exchange): (z_h_m, echo_ms)
# in_exchange reproduces T-2994 aside.py NEAR=120 s / SAME=12 ms on level calls (eye=='call') and
# extends the same thresholds to same-direction down calls (enc35 diving exchange).
EXPECTED_TARGETS = {
    ("exploratory_reanalysis", "PHR_B_13_200603_054500.x.flac", "834.7672", "enc32_20200603_0558", 1): (D("990.0"), D("226.8")),
    ("exploratory_reanalysis", "PHR_B_13_200603_054500.x.flac", "854.0570", "enc32_20200603_0558", 1): (D("990.0"), D("226.6")),
    ("exploratory_reanalysis", "PHR_B_13_200603_054500.x.flac", "892.7896", "enc32_20200603_0558", 1): (D("990.0"), D("224.4")),
    ("exploratory_reanalysis", "PHR_B_13_200603_054500.x.flac", "900.8727", "enc32_20200603_0558", 0): (D("990.0"), D("217.2")),
    ("exploratory_reanalysis", "PHR_B_13_200603_054500.x.flac", "906.9058", "enc32_20200603_0558", 1): (D("990.0"), D("225.8")),
    ("exploratory_reanalysis", "PHR_B_13_200603_054500.x.flac", "1668.1332", "enc32_20200603_0558", 0): (D("990.0"), D("305.3")),
    ("exploratory_reanalysis", "PHR_B_13_200607_214615.x.flac", "15.3206", "enc33_20200607_2146", 1): (D("990.0"), D("142.7")),
    ("exploratory_reanalysis", "PHR_B_13_200607_214615.x.flac", "24.6944", "enc33_20200607_2146", 1): (D("990.0"), D("143.4")),
    ("exploratory_reanalysis", "PHR_B_16_240315_144230.x.flac", "2073.0827", "enc51_20240315_1517", 1): (D("1163.0"), D("155.0")),
    ("exploratory_reanalysis", "PHR_B_16_240315_144230.x.flac", "2074.7542", "enc51_20240315_1517", 1): (D("1163.0"), D("155.3")),
    ("exploratory_reanalysis", "PHR_B_16_240315_144230.x.flac", "2181.0738", "enc51_20240315_1517", 1): (D("1163.0"), D("162.5")),
    ("exploratory_reanalysis", "PHR_B_16_240315_144230.x.flac", "2184.3944", "enc51_20240315_1517", 1): (D("1163.0"), D("165.1")),
    ("unopened_in_task", "PHR_B_13_200611_223845.x.flac", "43.1673", "enc34_20200611_2238", 0): (D("990.0"), D("115.4")),
    ("unopened_in_task", "PHR_B_13_200611_223845.x.flac", "1684.0882", "enc34_20200611_2238", 0): (D("990.0"), D("158.9")),
    ("unopened_in_task", "PHR_B_13_200611_231615.x.flac", "768.3399", "enc34_20200611_2316", 0): (D("990.0"), D("269.5")),
    ("unopened_in_task", "PHR_B_13_200611_231615.x.flac", "772.0029", "enc34_20200611_2316", 0): (D("990.0"), D("246.7")),
    ("unopened_in_task", "PHR_B_13_200623_024615.x.flac", "1919.2159", "enc35_20200623_0246", 0): (D("990.0"), D("115.2")),
    ("unopened_in_task", "PHR_B_13_200623_024615.x.flac", "2232.5510", "enc35_20200623_0246", 1): (D("990.0"), D("292.6")),
    ("unopened_in_task", "PHR_B_13_200623_024615.x.flac", "2236.0277", "enc35_20200623_0246", 1): (D("990.0"), D("295.9")),
    ("unopened_in_task", "PHR_B_13_200623_032345.x.flac", "69.6463", "enc35_20200623_0323", 0): (D("990.0"), D("221.7")),
    ("unopened_in_task", "PHR_B_13_200623_032345.x.flac", "181.1894", "enc35_20200623_0323", 0): (D("990.0"), D("147.8")),
    ("unopened_in_task", "PHR_B_16_240626_211230.x.flac", "806.3193", "enc55_20240626_2112", 0): (D("1163.0"), D("231.8")),
    ("unopened_in_task", "PHR_B_16_240626_211230.x.flac", "1368.4658", "enc55_20240626_2112", 0): (D("1163.0"), D("169.7")),
}
EXPECTED_EXCHANGES = {
    "exploratory_reanalysis": {"enc32_20200603_0558", "enc33_20200607_2146", "enc51_20240315_1517"},
    "unopened_in_task": {"enc35_20200623_0246"},
}


def _d(s: str) -> Decimal | None:
    if s in ("", None):
        return None
    v = D(s)
    return v if v.is_finite() else None


def _seabed_e_dec(ld: Decimal, dt: Decimal, H: Decimal, h: Decimal) -> Decimal | None:
    a, s = M * ld, M * dt
    if not (D(0) < a < D(2) * h and D(0) < s < D(2) * H):
        return None
    z = (D(2) * h * (H + h) / a - a / D(2) + s / D(2)) / (D(2) * H / s + D(2) * h / a)
    d = D(2) * H * z / s - s / D(2)
    if z <= D(0) or z >= H or d <= abs(H - z):
        return None
    r2 = d * d - (H - z) * (H - z)
    if r2 < D(0):
        return None
    e = (r2 + (H + z) * (H + z)).sqrt()
    eb = (r2 + (H + D(2) * h + z) * (H + D(2) * h + z)).sqrt()
    return (eb - e) / M


def _seabed_iv_dec(ld: Decimal, dt: Decimal, H: Decimal) -> tuple[Decimal, Decimal] | None:
    hs = [D(10) + D("4.5") * D(i) / D(16) for i in range(17)]
    vals = [v for h in hs if (v := _seabed_e_dec(ld, dt, H, h)) is not None]
    return (min(vals), max(vals)) if vals else None


def _grad(lag_m: Decimal, depth_m: Decimal) -> Decimal:
    x = lag_m / (D(2) * depth_m)
    return x / (D(1) - x * x).sqrt()


def _pair_bound(ld: Decimal, le: Decimal, H: Decimal, h: Decimal, T: Decimal, S: Decimal, W: Decimal, stress: bool) -> tuple[bool, bool, Decimal, Decimal] | None:
    V = D(20) if stress else D(10)
    tol = D("0.50") if stress else D("0.25")
    pad = D("2.01") if stress else D("0.01")
    a, b = M * (ld - tol), M * (le + tol)
    s0, s1 = M * (S - D(1)), M * max(D(0), S - W - D(1))
    if not (D(0) <= a < D(2) * h and D(0) <= b < D(2) * h and D(0) <= s1 <= s0 < D(2) * H):
        return None
    A, B, P, Q = _grad(a, h), _grad(b, h), _grad(s0, H), _grad(s1, H)
    U = H + h
    L = V * C * (T + pad) / (C - V)
    u, v = (D(1) + A * A).sqrt(), (D(1) + B * B).sqrt()
    upper = (U + L * u) / (P + A)
    lo = U - b / D(2) - L * v
    med = lo - max(D(0), B - P) * upper > EPS
    near = U / (A + Q)
    far = (U - b / D(2)) / (B - Q) if B > Q else D("Infinity")
    need = max(D(0), far - near)
    return med, med or (need > L + EPS), need, L


def _t3794_dual_dec(d1: Decimal | None, d2: Decimal | None, e1: Decimal | None, e2: Decimal | None, H: Decimal, T: Decimal, S: Decimal, W: Decimal, stress: bool) -> tuple[bool, bool]:
    if d1 is not None and e2 is not None:
        ld, le = d1, e2
    elif d2 is not None and e1 is not None:
        ld, le = d2, e1
    else:
        return True, False
    abstains, excl = [], []
    for h in (D(10), D("14.5")):
        main = _pair_bound(ld, le, H, h, T, S, W, stress)
        if main is None:
            abstains.append(True)
            excl.append(False)
            continue
        _med, rng, _need, L = main
        same = D(0)
        for li, lj in ((d1, e1), (d2, e2)):
            if li is not None and lj is not None:
                sh = _pair_bound(li, lj, H, h, T, S, W, stress)
                if sh is not None:
                    same += sh[2]
        abstains.append(False)
        excl.append(rng or same > L + EPS)
    return any(abstains), all(excl)


def _read_tsv(path: pathlib.Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def _ex_verdict_dec(rows: list[dict], noise_ok: bool = True) -> dict:
    elig = [
        r for r in rows
        if r["in_exchange"] == 1 and r["status"] == "verified_dual"
        and r["d_jk_ok"] == 1 and r["e_jk_ok"] == 1 and r["t3794_nom_excl"] == 1
        and r["d_ipi"] is not None
    ]
    vals = [r["d_ipi"] for r in elig]
    span = (max(vals) - min(vals)) if len(elig) >= 2 else None
    if not noise_ok:
        return {"n_elig": len(elig), "span_ms": float(round(span, 4)) if span is not None else None, "verdict": "invalidated_by_noise_control"}
    if len(elig) < 2 or span is None:
        return {"n_elig": len(elig), "span_ms": None, "verdict": "unresolved"}
    v = "multi_caller" if span >= DIFF_MIN else ("single_consistent" if span <= TOL else "unresolved")
    return {"n_elig": len(elig), "span_ms": float(round(span, 4)), "verdict": v}


def verify_validation(res_dir: pathlib.Path, errs: list[str]) -> None:
    s_path = res_dir / "val_summary.json"
    if not s_path.is_file():
        errs.append("val_summary.json missing")
        return
    rep = json.loads(s_path.read_text(encoding="utf-8"))
    s07_v = _read_tsv(res_dir / "val_s07_views.tsv")
    synth = _read_tsv(res_dir / "val_synth_trials.tsv")
    if len(s07_v) != rep["s07_sw061b"]["n_matched_views"]:
        errs.append("s07 n_matched_views mismatch")

    recomp_foc: dict[str, dict] = {}
    for key, foc in (("wearer_focal1", "1"), ("non_wearer_focal0", "0")):
        got = rep["s07_sw061b"][key]
        vs = [r for r in s07_v if r["focal"] == foc]
        bad_cols = {"tab_med_ms", "tab_ipi_ms", "rec", "abs_err_ms"}
        if any(bad_cols & set(r.keys()) for r in vs):
            errs.append(f"s07 {key} exposes raw or invertible S19A columns ({sorted(bad_cols)} forbidden)")
        vc = [r for r in vs if r["c0_conf"] == "confident" and int(r["has_tab"]) == 1]
        vg = sum(int(r["gross_gt5pct"]) for r in vc)
        chp = [r for r in vs if r["ch_agree"] != ""]
        cha = sum(int(r["ch_agree"]) for r in chp)
        npairs = sum(1 for i in range(len(vc)) for j in range(i + 1, len(vc)))
        nsplit = sum(1 for i in range(len(vc)) for j in range(i + 1, len(vc)) if abs(D(vc[i]["c0_ipi_ms"]) - D(vc[j]["c0_ipi_ms"])) >= DIFF_MIN)
        if (len(vs), len(vc), vg, len(chp), cha, npairs, nsplit) != (
            got["n_views"], got["n_views_conf"], got["view_gross_gt5pct"],
            got["n_ch_pairs"], got["n_ch_agree_015"], got["n_view_pairs"], got["n_view_pairs_split_ge030"],
        ):
            errs.append(f"s07 {key} metrics mismatch")
        if got["view_med_abs_err_ms"] is None or D(str(got["view_med_abs_err_ms"])) < D(0):
            errs.append(f"s07 {key} invalid view_med_abs_err_ms")
        recomp_foc[key] = {"vc": len(vc), "vg": vg, "npairs": npairs, "nsplit": nsplit}

    recomp_syn: dict[str, dict] = {}
    for cond, got in rep["synthetic_phr_b"].items():
        sub = [r for r in synth if r["cond"] == cond]
        if len(sub) != got["n_trials"]:
            errs.append(f"synth {cond} n_trials mismatch")
        for st in ("verified_dual", "shifted_seabed", "disagreed_other", "direct_only_conf", "unclear"):
            if sum(1 for r in sub if r["status1"] == st) != got[f"n_{st}"]:
                errs.append(f"synth {cond} n_{st} mismatch")
        for ev in ("multi_caller", "single_consistent", "unresolved"):
            if sum(1 for r in sub if r["ex_verdict"] == ev) != got[f"n_ex_{ev}"]:
                errs.append(f"synth {cond} n_ex_{ev} mismatch")
        if sum(int(r["t3794_nom_excl1"]) for r in sub) != got["n_t3794_nom_excl1"]:
            errs.append(f"synth {cond} n_t3794_nom_excl1 mismatch")
        if sum(int(r["pair_feasible"]) for r in sub) != got["n_pair_feasible"]:
            errs.append(f"synth {cond} n_pair_feasible mismatch")
        g1 = sum(1 for r in sub if r["status1"] == "verified_dual" and r["true_ipi1_ms"] != "" and abs(D(r["est_ipi1_ms"]) / D(r["true_ipi1_ms"]) - D(1)) > D("0.05"))
        g2 = sum(1 for r in sub if r["status2"] == "verified_dual" and r["true_ipi2_ms"] != "" and abs(D(r["est_ipi2_ms"]) / D(r["true_ipi2_ms"]) - D(1)) > D("0.05"))
        if g1 != got["n_gross_vd1"] or g2 != got["n_gross_vd2"]:
            errs.append(f"synth {cond} gross_vd mismatch")
        n_res = sum(1 for r in sub if r["ex_verdict"] in ("multi_caller", "single_consistent"))
        n_mc = sum(1 for r in sub if r["ex_verdict"] == "multi_caller")
        if n_res != got["n_ex_resolved"]:
            errs.append(f"synth {cond} n_ex_resolved mismatch")
        if cond == "single_clean" and n_mc == 0 and n_res > 0:
            exp_cp = round(1.0 - (0.05 ** (1.0 / n_res)), 4)
            if got["cp95_upper_false_split"] != exp_cp:
                errs.append(f"synth single_clean cp95 mismatch")
        if cond == "two_whales_sep":
            exp_bands = {}
            for bname, pred in (("lt12_db", lambda v: v < D(12)), ("12_18_db", lambda v: D(12) <= v < D(18)), ("ge18_db", lambda v: v >= D(18))):
                sb = [r for r in sub if r["min_pair_e_snr_db"] != "" and pred(D(r["min_pair_e_snr_db"]))]
                exp_bands[bname] = {"n_trials": len(sb), "n_multi_caller": sum(1 for r in sb if r["ex_verdict"] == "multi_caller")}
            if exp_bands != got.get("echo_snr_bands"):
                errs.append(f"synth two_whales_sep echo_snr_bands mismatch: {exp_bands} != {got.get('echo_snr_bands')}")
        recomp_syn[cond] = {
            "n_trials": len(sub), "feas": sum(int(r["pair_feasible"]) for r in sub),
            "vd": sum(1 for r in sub if r["status1"] == "verified_dual"),
            "mc": n_mc, "res": n_res,
        }

    w1 = recomp_foc["wearer_focal1"]
    safety = {
        "s07_wearer_gross_le_5pct": D(w1["vg"]) / D(max(w1["vc"], 1)) <= D("0.05"),
        "s07_same_whale_split_le_5pct": D(w1["nsplit"]) / D(max(w1["npairs"], 1)) <= D("0.05"),
        "synth_single_clean_false_split_eq_0": recomp_syn["single_clean"]["mc"] == 0 and recomp_syn["single_clean"]["res"] >= 15,
        "synth_single_seabed_fp_le_5pct": recomp_syn["single_pulse_seabed"]["vd"] <= int(0.05 * recomp_syn["single_pulse_seabed"]["n_trials"]),
        "synth_large_lag_seabed_fp_le_5pct": recomp_syn["large_lag_seabed"]["vd"] <= int(0.05 * recomp_syn["large_lag_seabed"]["n_trials"]),
        "synth_single_moving_bottom_fp_le_5pct": recomp_syn["single_moving_bottom"]["vd"] <= int(0.05 * recomp_syn["single_moving_bottom"]["n_trials"]),
        "synth_noise_fp_eq_0": recomp_syn["noise_only"]["vd"] == 0,
    }
    tw = recomp_syn["two_whales_sep"]
    p_un = tw["mc"] >= int(0.50 * tw["n_trials"])
    p_co = tw["feas"] > 0 and D(tw["mc"]) / D(tw["feas"]) >= D("0.75")
    exp_gates = {**safety, "synth_two_whales_uncond_ge_50pct": p_un, "synth_two_whales_cond_ge_75pct": p_co}
    if exp_gates != rep["gate_checks"]:
        errs.append(f"gate_checks mismatch: {exp_gates} != {rep['gate_checks']}")
    exp_st = "FAILED" if not all(safety.values()) else ("VALIDATED" if (p_un and p_co) else "LIMITED_POWER")
    if exp_st != rep["validation_status"]:
        errs.append(f"validation_status mismatch: {exp_st} != {rep['validation_status']}")


def _recomp_path_conf(n_valid: int, ipi: Decimal | None, qa: Decimal | None, qc: Decimal | None, pk: Decimal | None, jk_ok: int) -> tuple[str, str]:
    if n_valid < 3:
        return "abstain", "too_few_clicks"
    if ipi is None or qa is None or qc is None or pk is None:
        return "low", "missing_metrics"
    non_edge = D("1.84") < ipi < D("9.96")
    qual_ok = (
        (qa >= D("2.0") and pk >= D("0.04") and qc >= D("1.1"))
        or (qc >= D("2.0") and qa >= D("1.3") and pk >= D("0.03"))
        or (qa >= D("2.8") and pk >= D("0.07"))
    )
    if not non_edge:
        return "low", "edge_or_out_of_range"
    if not qual_ok:
        return "low", "low_joint_quality"
    if jk_ok != 1:
        return "low", "jackknife_unstable"
    return "confident", "ok"


def _load_etw_sources(errs: list[str]) -> dict[tuple[str, str], Decimal]:
    repo_root = pathlib.Path(__file__).resolve().parent.parent.parent
    etw_src: dict[tuple[str, str], Decimal] = {}
    for fn in ("known-read.csv", "test-read.csv"):
        ep = repo_root / "experiments/echo-tells-who" / fn
        if not ep.is_file():
            errs.append(f"missing required echo-tells-who reference file: {ep.name}")
            continue
        with ep.open(newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                etw_src[(row["recording"], f"{float(row['start']):.4f}")] = D(row["spacing"])
    return etw_src


def verify_t2994(res_dir: pathlib.Path, errs: list[str], pre_scoring: bool = False) -> None:
    s_path = res_dir / "t2994_summary.json"
    any_tsv = any((res_dir / fn).exists() for fn in ("t2994_calls.tsv", "t2994_click_lags.tsv", "t2994_noise_calls.tsv"))
    if pre_scoring and not s_path.is_file() and not any_tsv:
        return
    if not s_path.is_file() or not all((res_dir / fn).is_file() for fn in ("t2994_calls.tsv", "t2994_click_lags.tsv", "t2994_noise_calls.tsv")):
        errs.append("missing or incomplete t2994 output set")
        return

    rep = json.loads(s_path.read_text(encoding="utf-8"))
    val_rep = json.loads((res_dir / "val_summary.json").read_text(encoding="utf-8"))
    if rep.get("validation_status") != val_rep.get("validation_status") or rep.get("validation_status") not in ("VALIDATED", "LIMITED_POWER"):
        errs.append("t2994 validation_status mismatch")

    calls = _read_tsv(res_dir / "t2994_calls.tsv")
    clicks = _read_tsv(res_dir / "t2994_click_lags.tsv")
    noise = _read_tsv(res_dir / "t2994_noise_calls.tsv")
    etw_src = _load_etw_sources(errs)

    seen = {(c["stratum"], c["file_name"], c["call_start_s"], c["exchange_id"], int(c["in_exchange"])) for c in calls}
    if seen != set(EXPECTED_TARGETS.keys()):
        errs.append(f"t2994 target set mismatch: {len(seen)} vs {len(EXPECTED_TARGETS)}")

    recomp: list[dict] = []
    for call in calls:
        tkey = (call["stratum"], call["file_name"], call["call_start_s"], call["exchange_id"], int(call["in_exchange"]))
        exp_H, exp_S = EXPECTED_TARGETS[tkey]
        H, S, T = D(call["z_h_m"]), D(call["echo_ms_t2994"]), D(call["dur_s"])
        if H != exp_H or S != exp_S:
            errs.append(f"call {call['file_name']}@{call['call_start_s']} z_h/echo_ms mismatch")

        sub = [r for r in clicks if r["file_name"] == call["file_name"] and r["call_start_s"] == call["call_start_s"]]
        if len(sub) != int(call["n_clicks"]):
            errs.append(f"call {call['file_name']}@{call['call_start_s']} n_clicks mismatch")
        if sum(int(r["d_collision"]) for r in sub) != int(call["n_d_col"]) or sum(int(r["e_collision"]) for r in sub) != int(call["n_e_col"]):
            errs.append(f"call {call['file_name']}@{call['call_start_s']} collision count mismatch")
        ndv = sum(1 for r in sub if int(r["d_collision"]) == 0 and (v := _d(r["d_snr_db"])) is not None and v >= MIN_SNR)
        nev = sum(1 for r in sub if int(r["e_collision"]) == 0 and (v := _d(r["e_snr_db"])) is not None and v >= MIN_SNR)
        if ndv != int(call["n_d_valid"]) or nev != int(call["n_e_valid"]):
            errs.append(f"call {call['file_name']}@{call['call_start_s']} valid count mismatch: {ndv},{nev} != {call['n_d_valid']},{call['n_e_valid']}")

        lags = [v for r in sub if (v := _d(r["echo_lag_ms"])) is not None]
        exp_W = max(D(1), max(lags) - min(lags)) if len(lags) >= 2 else D(4)
        W = D(call["dt_drift_ms"])
        if abs(W - exp_W) > D("0.002"):
            errs.append(f"call {call['file_name']}@{call['call_start_s']} dt_drift_ms mismatch: {W} != {exp_W}")

        di, ei = _d(call["d_ipi_ms"]), _d(call["e_ipi_ms"])
        exp_dc, exp_dr = _recomp_path_conf(ndv, di, _d(call["d_q_ac"]), _d(call["d_q_cep"]), _d(call["d_ac_pk"]), int(call["d_jk_ok"]))
        exp_ec, exp_er = _recomp_path_conf(nev, ei, _d(call["e_q_ac"]), _d(call["e_q_cep"]), _d(call["e_ac_pk"]), int(call["e_jk_ok"]))
        if (exp_dc, exp_dr) != (call["d_conf"], call["d_reason"]):
            errs.append(f"call {call['file_name']}@{call['call_start_s']} d_conf/reason mismatch: {(exp_dc, exp_dr)} != {(call['d_conf'], call['d_reason'])}")
        if (exp_ec, exp_er) != (call["e_conf"], call["e_reason"]):
            errs.append(f"call {call['file_name']}@{call['call_start_s']} e_conf/reason mismatch: {(exp_ec, exp_er)} != {(call['e_conf'], call['e_reason'])}")
        if int(call["d_jk_ok"]) == 1 and ((dl := _d(call.get("d_loo_ms", ""))) is None or dl > D("0.12")):
            errs.append(f"call {call['file_name']}@{call['call_start_s']} d_jk_ok=1 contradicts d_loo_ms={call.get('d_loo_ms')}")
        if int(call["e_jk_ok"]) == 1 and ((el := _d(call.get("e_loo_ms", ""))) is None or el > D("0.12")):
            errs.append(f"call {call['file_name']}@{call['call_start_s']} e_jk_ok=1 contradicts e_loo_ms={call.get('e_loo_ms')}")

        d_ok = exp_dc == "confident"
        e_ok = exp_ec == "confident"
        iv = _seabed_iv_dec(di, S, H) if (d_ok and di is not None) else None
        sh = False
        if d_ok and di is not None and iv is not None:
            e_diff = ei is None or abs(ei - di) > TOL
            hit_e = e_ok and ei is not None and e_diff and (iv[0] - SHIFT_TOL <= ei <= iv[1] + SHIFT_TOL)
            pa, pq = _d(call["e_probe_ac"]), _d(call["e_probe_q"])
            hit_p = (iv[1] - di) > SHIFT_TOL and ((pa is not None and pa >= PROBE_MIN) or (pq is not None and pq >= PROBE_MIN)) and (not e_ok or e_diff)
            sh = bool(hit_e or hit_p)

        if d_ok and e_ok and di is not None and ei is not None and abs(di - ei) <= TOL:
            st = "verified_dual"
        elif d_ok and sh:
            st = "shifted_seabed"
        elif d_ok and e_ok and di is not None and ei is not None and abs(di - ei) > TOL:
            st = "disagreed_other"
        elif d_ok:
            st = "direct_only_conf"
        else:
            st = "unclear"

        if st != call["status"] or int(sh) != int(call["seabed_shift"]):
            errs.append(f"call {call['file_name']}@{call['call_start_s']} status/seabed mismatch: {st},{int(sh)} != {call['status']},{call['seabed_shift']}")

        etw_sp = _d(call.get("etw_spacing_ms", ""))
        d_m_etw = _d(call.get("d_minus_etw_ms", ""))
        parts = call["file_name"].split("_")
        stamp = f"20{parts[3]}_{parts[4].split('.')[0]}"
        if (stamp, call["call_start_s"]) not in etw_src:
            errs.append(f"call {call['file_name']}@{call['call_start_s']} missing from echo-tells-who reference CSVs")
        elif etw_sp != etw_src[(stamp, call["call_start_s"])]:
            errs.append(f"call {call['file_name']}@{call['call_start_s']} etw_spacing_ms != echo-tells-who source")
        if di is not None and etw_sp is not None:
            if d_m_etw is None or abs((di - etw_sp) - d_m_etw) > D("0.0005"):
                errs.append(f"call {call['file_name']}@{call['call_start_s']} d_minus_etw_ms mismatch")

        d1, d2, e1, e2 = _d(call["d1_ms"]), _d(call["d2_ms"]), _d(call["e1_ms"]), _d(call["e2_ms"])
        n_abs, n_exc = _t3794_dual_dec(d1, d2, e1, e2, H, T, S, W, False)
        _, s_exc = _t3794_dual_dec(d1, d2, e1, e2, H, T, S, W, True)
        if int(n_abs) != int(call["t3794_nom_abstain"]) or int(n_exc) != int(call["t3794_nom_union_excl"]) or int(s_exc) != int(call["t3794_str_union_excl"]):
            errs.append(f"call {call['file_name']}@{call['call_start_s']} t3794 mismatch")

        recomp.append({
            "stratum": call["stratum"], "exchange_id": call["exchange_id"],
            "in_exchange": int(call["in_exchange"]), "status": st,
            "d_jk_ok": int(call["d_jk_ok"]), "e_jk_ok": int(call["e_jk_ok"]),
            "t3794_nom_excl": int(n_exc), "d_ipi": di, "d_minus_etw": d_m_etw,
        })

    for st_name, exp_ex in EXPECTED_EXCHANGES.items():
        got_s = rep["strata"].get(st_name)
        if got_s is None:
            errs.append(f"missing stratum {st_name}")
            continue
        sub = [r for r in recomp if r["stratum"] == st_name]
        prim = [r for r in sub if r["in_exchange"] == 1]
        if len(prim) != got_s["n_exchange_calls"] or (len(sub) - len(prim)) != got_s["n_non_exchange_calls"]:
            errs.append(f"{st_name} call count mismatch")
        vd_all = [r for r in sub if r["status"] == "verified_dual"]
        if len(vd_all) != got_s["n_all_verified_dual"]:
            errs.append(f"{st_name} n_all_verified_dual mismatch")
        for st in ("verified_dual", "shifted_seabed", "disagreed_other", "direct_only_conf", "unclear"):
            if sum(1 for r in prim if r["status"] == st) != got_s[f"n_ex_{st}"]:
                errs.append(f"{st_name} n_ex_{st} mismatch")
        etw_ag = sum(1 for r in vd_all if r["d_minus_etw"] is not None and abs(r["d_minus_etw"]) <= TOL)
        if etw_ag != got_s["n_vd_etw_agree_015"]:
            errs.append(f"{st_name} n_vd_etw_agree_015 mismatch")
        nsub = [r for r in noise if r["stratum"] == st_name]
        n_usable = 0
        n_nvd = 0
        for nr in nsub:
            nq = int(nr["n_quiet"])
            if nq >= 3:
                n_usable += 1
            nd, ne = _d(nr.get("d_ipi_ms", "")), _d(nr.get("e_ipi_ms", ""))
            exp_nv = int(nr.get("d_conf") == "confident" and nr.get("e_conf") == "confident" and nd is not None and ne is not None and abs(nd - ne) <= TOL)
            if exp_nv != int(nr["noise_verified_dual"]):
                errs.append(f"{st_name} noise {nr['file_name']}@{nr['call_start_s']} noise_verified_dual mismatch")
            n_nvd += exp_nv
        noise_ok = n_nvd == 0 and n_usable >= (len(nsub) + 1) // 2
        if (
            len(nsub) != got_s["n_noise_calls"]
            or n_usable != got_s["n_noise_usable"]
            or n_nvd != got_s["n_noise_verified_dual"]
            or noise_ok != got_s["noise_control_passed"]
        ):
            errs.append(f"{st_name} noise control mismatch")
        if set(got_s["exchanges"].keys()) != exp_ex:
            errs.append(f"{st_name} exchanges key mismatch")
        for ex_id in sorted(exp_ex):
            exp = _ex_verdict_dec([r for r in sub if r["exchange_id"] == ex_id], noise_ok=noise_ok)
            got = got_s["exchanges"].get(ex_id, {})
            if exp["n_elig"] != got.get("n_elig") or exp["verdict"] != got.get("verdict") or exp["span_ms"] != got.get("span_ms"):
                errs.append(f"{st_name} {ex_id} mismatch: {exp} != {got}")


def _med_dec(vals: list[Decimal]) -> Decimal:
    s = sorted(vals)
    n = len(s)
    return s[n // 2] if n % 2 == 1 else (s[n // 2 - 1] + s[n // 2]) / D(2)


def verify_posthoc(res_dir: pathlib.Path, errs: list[str], pre_scoring: bool = False) -> None:
    s_path = res_dir / "posthoc_summary.json"
    any_ph = any((res_dir / fn).exists() for fn in ("posthoc_t2994_audit.tsv", "posthoc_noise_audit.tsv"))
    if pre_scoring and not s_path.is_file() and not any_ph:
        return
    if not s_path.is_file() or not all((res_dir / fn).is_file() for fn in ("posthoc_t2994_audit.tsv", "posthoc_noise_audit.tsv", "t2994_click_lags.tsv")):
        errs.append("incomplete or missing posthoc audit output set")
        return

    rep = json.loads(s_path.read_text(encoding="utf-8"))
    efv = rep.get("edge_fixed_validation")
    if not isinstance(efv, dict):
        errs.append("posthoc edge_fixed_validation missing")
    else:
        w1 = efv["s07_sw061b"]["wearer_focal1"]
        syn = efv["synthetic_phr_b"]
        ef_safety = {
            "s07_wearer_gross_le_5pct": D(w1["view_gross_gt5pct"]) / D(max(w1["n_views_conf"], 1)) <= D("0.05"),
            "s07_same_whale_split_le_5pct": D(w1["n_view_pairs_split_ge030"]) / D(max(w1["n_view_pairs"], 1)) <= D("0.05"),
            "synth_single_clean_false_split_eq_0": syn["single_clean"]["n_ex_multi_caller"] == 0 and syn["single_clean"]["n_ex_resolved"] >= 15,
            "synth_single_seabed_fp_le_5pct": syn["single_pulse_seabed"]["n_verified_dual"] <= int(0.05 * syn["single_pulse_seabed"]["n_trials"]),
            "synth_large_lag_seabed_fp_le_5pct": syn["large_lag_seabed"]["n_verified_dual"] <= int(0.05 * syn["large_lag_seabed"]["n_trials"]),
            "synth_single_moving_bottom_fp_le_5pct": syn["single_moving_bottom"]["n_verified_dual"] <= int(0.05 * syn["single_moving_bottom"]["n_trials"]),
            "synth_noise_fp_eq_0": syn["noise_only"]["n_verified_dual"] == 0,
        }
        tw = syn["two_whales_sep"]
        ef_un = tw["n_ex_multi_caller"] >= int(0.50 * tw["n_trials"])
        ef_co = tw["n_pair_feasible"] > 0 and D(tw["n_ex_multi_caller"]) / D(tw["n_pair_feasible"]) >= D("0.75")
        exp_ef_gates = {**ef_safety, "synth_two_whales_uncond_ge_50pct": ef_un, "synth_two_whales_cond_ge_75pct": ef_co}
        if exp_ef_gates != efv.get("gate_checks"):
            errs.append(f"posthoc edge_fixed_validation gate_checks mismatch: {exp_ef_gates} != {efv.get('gate_checks')}")
        exp_ef_st = "FAILED" if not all(ef_safety.values()) else ("VALIDATED" if (ef_un and ef_co) else "LIMITED_POWER")
        if exp_ef_st != efv.get("validation_status"):
            errs.append(f"posthoc edge_fixed_validation validation_status mismatch: {exp_ef_st} != {efv.get('validation_status')}")

    ph = rep["t2994_posthoc"]
    calls = _read_tsv(res_dir / "posthoc_t2994_audit.tsv")
    noise = _read_tsv(res_dir / "posthoc_noise_audit.tsv")
    clicks = _read_tsv(res_dir / "t2994_click_lags.tsv")
    etw_src = _load_etw_sources(errs)

    seen = {(c["stratum"], c["file_name"], c["call_start_s"], c["exchange_id"], int(c["in_exchange"])) for c in calls}
    if seen != set(EXPECTED_TARGETS.keys()):
        errs.append(f"posthoc target set mismatch: {len(seen)} vs {len(EXPECTED_TARGETS)}")

    n_ef_d = n_ef_e = n_ef_vd = 0
    valid_e_meds: list[Decimal] = []
    for c in calls:
        sub = [r for r in clicks if r["file_name"] == c["file_name"] and r["call_start_s"] == c["call_start_s"]]
        ndv = sum(1 for r in sub if int(r["d_collision"]) == 0 and (v := _d(r["d_snr_db"])) is not None and v >= MIN_SNR)
        es = [v for r in sub if int(r["e_collision"]) == 0 and (v := _d(r["e_snr_db"])) is not None and v >= MIN_SNR]
        valid_e_meds.append(_med_dec(es))

        di, ei = _d(c["ef_d_ipi_ms"]), _d(c["ef_e_ipi_ms"])
        exp_dc, _ = _recomp_path_conf(ndv, di, _d(c["ef_d_q_ac"]), _d(c["ef_d_q_cep"]), _d(c["ef_d_ac_pk"]), int(c["ef_d_jk_ok"]))
        exp_ec, _ = _recomp_path_conf(len(es), ei, _d(c["ef_e_q_ac"]), _d(c["ef_e_q_cep"]), _d(c["ef_e_ac_pk"]), int(c["ef_e_jk_ok"]))
        if exp_dc != c["ef_d_conf"] or exp_ec != c["ef_e_conf"]:
            errs.append(f"posthoc {c['file_name']}@{c['call_start_s']} ef_conf mismatch")
        exp_vd = int(exp_dc == "confident" and exp_ec == "confident" and di is not None and ei is not None and abs(di - ei) <= TOL)
        if exp_vd != int(c["ef_verified_dual"]):
            errs.append(f"posthoc {c['file_name']}@{c['call_start_s']} ef_verified_dual mismatch")
        n_ef_d += int(exp_dc == "confident")
        n_ef_e += int(exp_ec == "confident")
        n_ef_vd += exp_vd

        parts = c["file_name"].split("_")
        stamp = f"20{parts[3]}_{parts[4].split('.')[0]}"
        if (stamp, c["call_start_s"]) not in etw_src or _d(c["etw_spacing_ms"]) != etw_src[(stamp, c["call_start_s"])]:
            errs.append(f"posthoc {c['file_name']}@{c['call_start_s']} etw_spacing_ms mismatch")

    null_g = [D(r["noise_e_cep_val"]) for r in noise if r["noise_e_cep_val"] != ""]
    null_d = [D(r["noise_e_at_dcep_val"]) for r in noise if r["noise_e_at_dcep_val"] != ""]
    null_g_max = max(null_g)
    null_d_max = max(null_d)
    null_g_med = _med_dec(null_g)
    null_d_med = _med_dec(null_d)

    exp_eff = {}
    for st in ("exploratory_reanalysis", "unopened_in_task"):
        sub = [r for r in noise if r["stratum"] == st]
        nb = sum(1 for r in sub if r["ef_d_conf"] != "abstain" and r["ef_e_conf"] != "abstain")
        if any(int(r["noise_both_non_abstain"]) != int(r["ef_d_conf"] != "abstain" and r["ef_e_conf"] != "abstain") for r in sub):
            errs.append(f"posthoc {st} noise_both_non_abstain mismatch")
        exp_eff[st] = {
            "n_calls": len(sub),
            "n_quiet_ge3": sum(1 for r in sub if int(r["n_quiet"]) >= 3),
            "n_both_non_abstain": nb,
            "both_half_met": nb >= (len(sub) + 1) // 2,
        }

    checks = [
        ("n_calls", len(calls), ph["n_calls"]),
        ("n_exchange_calls", sum(int(c["in_exchange"]) for c in calls), ph["n_exchange_calls"]),
        ("n_ef_d_conf", n_ef_d, ph["n_ef_d_conf"]),
        ("n_ef_e_conf", n_ef_e, ph["n_ef_e_conf"]),
        ("n_ef_verified_dual", n_ef_vd, ph["n_ef_verified_dual"]),
        ("n_ef_noise_verified_dual", sum(int(r["ef_noise_verified_dual"]) for r in noise), ph["n_ef_noise_verified_dual"]),
        ("n_calls_med_valid_e_snr_ge12", sum(1 for v in valid_e_meds if v >= D("12")), ph["n_calls_med_valid_e_snr_ge12"]),
        ("n_calls_med_valid_e_snr_ge15_8", sum(1 for v in valid_e_meds if v >= D("15.8")), ph["n_calls_med_valid_e_snr_ge15_8"]),
        ("n_calls_med_valid_e_snr_ge18", sum(1 for v in valid_e_meds if v >= D("18")), ph["n_calls_med_valid_e_snr_ge18"]),
        ("quiet_echo_null.n_eval", len(null_g), ph["quiet_echo_null"]["n_eval"]),
        ("quiet_echo_null.global_max_median", float(round(null_g_med, 2)), ph["quiet_echo_null"]["global_max_median"]),
        ("quiet_echo_null.global_max_max", float(round(null_g_max, 2)), ph["quiet_echo_null"]["global_max_max"]),
        ("quiet_echo_null.at_dcep_median", float(round(null_d_med, 2)), ph["quiet_echo_null"]["at_dcep_median"]),
        ("quiet_echo_null.at_dcep_max", float(round(null_d_max, 2)), ph["quiet_echo_null"]["at_dcep_max"]),
        ("n_below_quiet_null_at_dcep_all", sum(1 for c in calls if D(c["e_at_dcep_val"]) <= null_d_max), ph["n_below_quiet_null_at_dcep_all"]),
        ("n_below_quiet_null_at_dcep_ex", sum(1 for c in calls if int(c["in_exchange"]) == 1 and D(c["e_at_dcep_val"]) <= null_d_max), ph["n_below_quiet_null_at_dcep_ex"]),
        ("n_below_quiet_null_global_all", sum(1 for c in calls if D(c["e_cep_val"]) <= null_g_max), ph["n_below_quiet_null_global_all"]),
        ("above_quiet_null_at_dcep_calls", [f"{c['exchange_id']}@{c['call_start_s']}" for c in calls if D(c["e_at_dcep_val"]) > null_d_max], ph["above_quiet_null_at_dcep_calls"]),
        ("above_quiet_null_global_calls", [f"{c['exchange_id']}@{c['call_start_s']}" for c in calls if D(c["e_cep_val"]) > null_g_max], ph["above_quiet_null_global_calls"]),
        ("n_pure_cep_at_dcep_q_ge2", sum(1 for c in calls if D(c["e_at_dcep_q"]) >= D("2")), ph["n_pure_cep_at_dcep_q_ge2"]),
        ("n_pure_cep_at_dcep_q_ge1_5", sum(1 for c in calls if D(c["e_at_dcep_q"]) >= D("1.5")), ph["n_pure_cep_at_dcep_q_ge1_5"]),
        ("n_pure_cep_at_etw_q_ge2", sum(1 for c in calls if D(c["e_at_etw_q"]) >= D("2")), ph["n_pure_cep_at_etw_q_ge2"]),
        ("effective_noise_coverage", exp_eff, ph["effective_noise_coverage"]),
    ]
    for label, exp_v, got_v in checks:
        if exp_v != got_v:
            errs.append(f"posthoc {label} mismatch: {exp_v} != {got_v}")


def verify_readme_sha256(res_dir: pathlib.Path, errs: list[str]) -> None:
    readme_path = res_dir.parent / "README.md"
    if not readme_path.is_file():
        errs.append(f"missing README.md for SHA-256 verification: {readme_path.name}")
        return
    txt = readme_path.read_text(encoding="utf-8")
    for fp in sorted(res_dir.iterdir()):
        if not fp.is_file():
            continue
        h = hashlib.sha256(fp.read_bytes()).hexdigest()
        if h not in txt:
            errs.append(f"README.md missing or mismatched SHA-256 for results/{fp.name}: {h}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("results_dir", nargs="?", default=str(pathlib.Path(__file__).resolve().parent / "results"))
    ap.add_argument("--pre-scoring", action="store_true", help="Allow absent T-2994 and post-hoc files for pre-scoring checks")
    args = ap.parse_args()
    res_dir = pathlib.Path(args.results_dir)
    errs: list[str] = []
    verify_validation(res_dir, errs)
    verify_t2994(res_dir, errs, pre_scoring=args.pre_scoring)
    verify_posthoc(res_dir, errs, pre_scoring=args.pre_scoring)
    if not args.pre_scoring:
        verify_readme_sha256(res_dir, errs)
    if errs:
        print("CHECK FAIL:", *errs, sep="\n  ", file=sys.stderr)
        return 1
    print("CHECK PASS (0 mismatches)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
