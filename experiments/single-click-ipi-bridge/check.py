#!/usr/bin/env python3
"""Independent Python 3 stdlib verifier for T261227-c510 (zero imports from estimator/validate/eval).

Fail-closed verification of:
  1. val_summary.json vs val_s07_clicks.tsv, val_s07_views.tsv, val_synth_trials.tsv
     (including view pairs, real_pair_*, gross2, t3794_nom_excl1, cp95, gate_checks, validation_status).
  2. t2994_summary.json (when present, or whenever any t2994_*.tsv exists) vs t2994_clicks.tsv,
     t2994_calls.tsv, t2994_noise_clicks.tsv, requiring all 12 exact targets and 3 exchanges,
     recomputing medians/MADs/seabed intervals/PR #3794 bounds in 42-digit Decimal, and computing
     exchange verdicts strictly from recomputed medians (never trusting TSV d_med_ms).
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
MAD_MAX = D("0.15")
DIFF_MIN = D("0.30")
SHIFT_TOL = D("0.50")
MED_TOL = D("0.0002")

EXPECTED_TARGETS = {
    ("PHR_B_13_200603_054500.x.flac", "834.7672", "enc32_20200603_0558", 1): (D("990.0"), D("226.8")),
    ("PHR_B_13_200603_054500.x.flac", "854.0570", "enc32_20200603_0558", 1): (D("990.0"), D("226.6")),
    ("PHR_B_13_200603_054500.x.flac", "892.7896", "enc32_20200603_0558", 1): (D("990.0"), D("224.4")),
    ("PHR_B_13_200603_054500.x.flac", "900.8727", "enc32_20200603_0558", 1): (D("990.0"), D("217.2")),
    ("PHR_B_13_200603_054500.x.flac", "906.9058", "enc32_20200603_0558", 1): (D("990.0"), D("225.8")),
    ("PHR_B_13_200603_054500.x.flac", "1668.1332", "enc32_20200603_0558", 0): (D("990.0"), D("305.3")),
    ("PHR_B_13_200607_214615.x.flac", "15.3206", "enc33_20200607_2146", 1): (D("990.0"), D("142.7")),
    ("PHR_B_13_200607_214615.x.flac", "24.6944", "enc33_20200607_2146", 1): (D("990.0"), D("143.4")),
    ("PHR_B_16_240315_144230.x.flac", "2073.0827", "enc51_20240315_1517", 1): (D("1163.0"), D("155.0")),
    ("PHR_B_16_240315_144230.x.flac", "2074.7542", "enc51_20240315_1517", 1): (D("1163.0"), D("155.3")),
    ("PHR_B_16_240315_144230.x.flac", "2181.0738", "enc51_20240315_1517", 1): (D("1163.0"), D("162.5")),
    ("PHR_B_16_240315_144230.x.flac", "2184.3944", "enc51_20240315_1517", 1): (D("1163.0"), D("165.1")),
}
EXPECTED_EXCHANGES = {"enc32_20200603_0558", "enc33_20200607_2146", "enc51_20240315_1517"}


def _d(s: str) -> Decimal | None:
    if s in ("", None):
        return None
    v = D(s)
    return v if v.is_finite() else None


def _med(vals: list[Decimal]) -> Decimal | None:
    if not vals:
        return None
    s = sorted(vals)
    n = len(s)
    return s[n // 2] if n % 2 == 1 else (s[n // 2 - 1] + s[n // 2]) / D(2)


def _mad(vals: list[Decimal], m: Decimal) -> Decimal | None:
    return _med([abs(v - m) for v in vals]) if vals else None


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
    a = M * (ld - tol)
    b = M * (le + tol)
    s0 = M * (S - D(1))
    s1 = M * max(D(0), S - W - D(1))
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


def _ex_verdict_dec(recomp_calls: list[dict]) -> dict:
    elig = [
        c for c in recomp_calls
        if c["in_exchange"] == 1
        and c["status"] == "verified_dual"
        and c["bimodal"] == 0
        and c["t3794_nom_excl"] == 1
        and c["d_med"] is not None
    ]
    if len(elig) < 2:
        return {"n_elig": len(elig), "verdict": "unresolved"}
    vals = [c["d_med"] for c in elig]
    span = max(vals) - min(vals)
    v = "multi_caller" if span >= DIFF_MIN else ("single_consistent" if span <= TOL else "unresolved")
    return {"n_elig": len(elig), "verdict": v}


def verify_validation(res_dir: pathlib.Path, errs: list[str]) -> None:
    s_path = res_dir / "val_summary.json"
    if not s_path.is_file():
        errs.append("val_summary.json missing")
        return
    rep = json.loads(s_path.read_text(encoding="utf-8"))
    s07_c = _read_tsv(res_dir / "val_s07_clicks.tsv")
    s07_v = _read_tsv(res_dir / "val_s07_views.tsv")
    synth = _read_tsv(res_dir / "val_synth_trials.tsv")
    if len(s07_v) != rep["s07_sw061b"]["n_matched_views"]:
        errs.append("s07 n_matched_views mismatch")

    recomp_foc: dict[str, dict] = {}
    for key, foc in (("wearer_focal1", "1"), ("non_wearer_focal0", "0")):
        got = rep["s07_sw061b"][key]
        vs = [r for r in s07_v if r["focal"] == foc]
        cs = [r for r in s07_c if r["focal"] == foc]
        bad_cols = {"tab_ipi_ms", "tab_med_ms", "rec", "abs_err_ms"}
        if any(bad_cols & set(r.keys()) for r in cs) or any(bad_cols & set(r.keys()) for r in vs):
            errs.append(f"s07 {key} exposes raw or invertible S19A columns ({sorted(bad_cols)} forbidden)")
        vc = [r for r in vs if int(r["n_c0_conf"]) >= 2 and int(r["has_tab"]) == 1]
        cc = [r for r in cs if r["c0_conf"] == "confident" and int(r["has_tab"]) == 1]
        vg = sum(int(r["gross_gt5pct"]) for r in vc)
        cg = sum(int(r["gross_gt5pct"]) for r in cc)
        vsp = sum(int(r["within_false_split"]) for r in vc)
        chp = [r for r in cs if r["ch_agree"] != ""]
        cha = sum(int(r["ch_agree"]) for r in chp)
        npairs = nsplit = 0
        for i in range(len(vc)):
            for j in range(i + 1, len(vc)):
                npairs += 1
                if abs(D(vc[i]["c0_med_ms"]) - D(vc[j]["c0_med_ms"])) >= DIFF_MIN:
                    nsplit += 1
        if (len(vs), len(vc), vg, vsp) != (got["n_views"], got["n_views_conf_ge2"], got["view_gross_gt5pct"], got["view_within_false_split"]):
            errs.append(f"s07 {key} view metrics mismatch")
        if got["view_med_abs_err_ms"] is None or D(str(got["view_med_abs_err_ms"])) < D(0):
            errs.append(f"s07 {key} invalid view_med_abs_err_ms")
        if (len(cs), len(cc), cg, len(chp), cha) != (got["n_clicks"], got["n_clicks_conf_with_tab"], got["click_gross_gt5pct"], got["n_ch_pairs"], got["n_ch_agree_015"]):
            errs.append(f"s07 {key} click/ch metrics mismatch")
        if got["click_med_abs_err_ms"] is None or D(str(got["click_med_abs_err_ms"])) < D(0):
            errs.append(f"s07 {key} invalid click_med_abs_err_ms")
        if (npairs, nsplit) != (got["n_view_pairs"], got["n_view_pairs_split_ge030"]):
            errs.append(f"s07 {key} view_pairs mismatch")
        recomp_foc[key] = {"vc": len(vc), "vg": vg, "vsp": vsp}

    clean = [r for r in s07_v if int(r["n_c0_conf"]) >= 2 and r["within_010_ms"] == "1"]
    wc = [r for r in clean if r["focal"] == "1"]
    sw_n = sum(1 for i in range(len(wc)) for j in range(i + 1, len(wc)))
    sw_s = sum(1 for i in range(len(wc)) for j in range(i + 1, len(wc)) if abs(D(wc[i]["c0_med_ms"]) - D(wc[j]["c0_med_ms"])) >= DIFF_MIN)
    if (sw_n, sw_s) != (rep["s07_sw061b"]["real_pair_same_whale"]["n_pairs"], rep["s07_sw061b"]["real_pair_same_whale"]["n_false_split"]):
        errs.append("s07 real_pair_same_whale mismatch")
    dw_got = rep["s07_sw061b"]["real_pair_diff_ipi_ge030"]
    max_pairs = len(clean) * (len(clean) - 1) // 2
    if not (0 <= dw_got["n_true_split"] <= dw_got["n_pairs"] <= max_pairs):
        errs.append("s07 real_pair_diff_ipi_ge030 bounds mismatch")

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
        if sum(int(r["bimodal1"]) for r in sub) != got["n_bimodal1"]:
            errs.append(f"synth {cond} n_bimodal1 mismatch")
        g1 = sum(1 for r in sub if r["err1_ms"] != "" and r["true_ipi1_ms"] != "" and abs(D(r["est_ipi1_ms"]) / D(r["true_ipi1_ms"]) - D(1)) > D("0.05"))
        g2 = sum(1 for r in sub if r["err2_ms"] != "" and r["true_ipi2_ms"] != "" and abs(D(r["est_ipi2_ms"]) / D(r["true_ipi2_ms"]) - D(1)) > D("0.05"))
        if g1 != got["n_gross_gt5pct"] or g2 != got["n_gross2_gt5pct"]:
            errs.append(f"synth {cond} gross error mismatch")
        n_res = sum(1 for r in sub if r["ex_verdict"] in ("multi_caller", "single_consistent"))
        if n_res != got["n_ex_resolved"]:
            errs.append(f"synth {cond} n_ex_resolved mismatch")
        n_mc = sum(1 for r in sub if r["ex_verdict"] == "multi_caller")
        if cond == "single_clean" and n_mc == 0 and n_res > 0:
            exp_cp = round(1.0 - (0.05 ** (1.0 / n_res)), 4)
            if got["cp95_upper_false_split"] != exp_cp:
                errs.append(f"synth single_clean cp95 mismatch: {exp_cp} != {got['cp95_upper_false_split']}")
        recomp_syn[cond] = {
            "n_trials": len(sub),
            "vd": sum(1 for r in sub if r["status1"] == "verified_dual"),
            "mc": sum(1 for r in sub if r["ex_verdict"] == "multi_caller"),
        }

    w1 = recomp_foc["wearer_focal1"]
    safety = {
        "s07_wearer_gross_le_5pct": D(w1["vg"]) / D(max(w1["vc"], 1)) <= D("0.05"),
        "s07_wearer_within_split_le_5pct": D(w1["vsp"]) / D(max(w1["vc"], 1)) <= D("0.05"),
        "synth_single_clean_false_split_eq_0": recomp_syn["single_clean"]["mc"] == 0,
        "synth_single_seabed_fp_le_5pct": recomp_syn["single_pulse_seabed"]["vd"] <= int(0.05 * recomp_syn["single_pulse_seabed"]["n_trials"]),
        "synth_single_moving_bottom_fp_le_5pct": recomp_syn["single_moving_bottom"]["vd"] <= int(0.05 * recomp_syn["single_moving_bottom"]["n_trials"]),
        "synth_noise_fp_eq_0": recomp_syn["noise_only"]["vd"] == 0,
    }
    power_ok = recomp_syn["two_whales_sep"]["mc"] >= int(0.70 * recomp_syn["two_whales_sep"]["n_trials"])
    exp_gates = {**safety, "synth_two_whales_sep_ge_70pct": power_ok}
    if exp_gates != rep["gate_checks"]:
        errs.append(f"gate_checks mismatch: {exp_gates} != {rep['gate_checks']}")
    exp_status = "FAILED" if not all(safety.values()) else ("VALIDATED" if power_ok else "LIMITED_POWER")
    if exp_status != rep["validation_status"]:
        errs.append(f"validation_status mismatch: {exp_status} != {rep['validation_status']}")


def verify_t2994(res_dir: pathlib.Path, errs: list[str], pre_scoring: bool = False) -> None:
    s_path = res_dir / "t2994_summary.json"
    any_tsv = any((res_dir / fn).exists() for fn in ("t2994_clicks.tsv", "t2994_calls.tsv", "t2994_noise_clicks.tsv"))
    if pre_scoring and not s_path.is_file() and not any_tsv:
        return
    if not s_path.is_file() or not all((res_dir / fn).is_file() for fn in ("t2994_clicks.tsv", "t2994_calls.tsv", "t2994_noise_clicks.tsv")):
        errs.append("missing or incomplete t2994 output set")
        return

    rep = json.loads(s_path.read_text(encoding="utf-8"))
    clicks = _read_tsv(res_dir / "t2994_clicks.tsv")
    calls = _read_tsv(res_dir / "t2994_calls.tsv")
    noise = _read_tsv(res_dir / "t2994_noise_clicks.tsv")

    seen_targets = {(c["file_name"], c["call_start_s"], c["exchange_id"], int(c["in_exchange"])) for c in calls}
    if seen_targets != set(EXPECTED_TARGETS.keys()):
        errs.append(f"t2994 target set mismatch: got {len(seen_targets)}, expected {len(EXPECTED_TARGETS)}")
    if set(rep["exchanges"].keys()) != EXPECTED_EXCHANGES:
        errs.append(f"t2994 exchanges key mismatch: {sorted(rep['exchanges'].keys())}")
    val_rep = json.loads((res_dir / "val_summary.json").read_text(encoding="utf-8"))
    if rep.get("validation_status") != val_rep.get("validation_status") or rep.get("validation_status") not in ("VALIDATED", "LIMITED_POWER"):
        errs.append(f"t2994 validation_status mismatch: {rep.get('validation_status')} != {val_rep.get('validation_status')}")

    recomp_calls: list[dict] = []
    for call in calls:
        sub = [r for r in clicks if r["file_name"] == call["file_name"] and r["call_start_s"] == call["call_start_s"]]
        if len(sub) != int(call["n_clicks"]):
            errs.append(f"call {call['file_name']}@{call['call_start_s']} n_clicks mismatch")
            continue
        dc = [D(r["d_ipi_ms"]) for r in sub if r["d_conf"] == "confident"]
        ec = [D(r["e_ipi_ms"]) for r in sub if r["e_conf"] == "confident"]
        dm = _med(dc)
        dmad = _mad(dc, dm) if dm is not None else None
        em = _med(ec)
        emad = _mad(ec, em) if em is not None else None
        tsv_dm = _d(call["d_med_ms"])
        if (dm is None) != (tsv_dm is None) or (dm is not None and abs(dm - tsv_dm) > MED_TOL):
            errs.append(f"call {call['file_name']}@{call['call_start_s']} d_med_ms mismatch: {dm} != {tsv_dm}")
        tsv_em = _d(call["e_med_ms"])
        if (em is None) != (tsv_em is None) or (em is not None and abs(em - tsv_em) > MED_TOL):
            errs.append(f"call {call['file_name']}@{call['call_start_s']} e_med_ms mismatch: {em} != {tsv_em}")

        d_ok = len(dc) >= 2 and dmad is not None and dmad <= MAD_MAX
        e_ok = len(ec) >= 2 and emad is not None and emad <= MAD_MAX
        tkey = (call["file_name"], call["call_start_s"], call["exchange_id"], int(call["in_exchange"]))
        exp_H, exp_S = EXPECTED_TARGETS[tkey]
        H, S, T = D(call["z_h_m"]), D(call["echo_ms_t2994"]), D(call["dur_s"])
        if H != exp_H or S != exp_S:
            errs.append(f"call {call['file_name']}@{call['call_start_s']} z_h/echo_ms mismatch")
        lags = [v for r in sub if (v := _d(r["echo_lag_ms"])) is not None]
        exp_W = max(D(1), max(lags) - min(lags)) if len(lags) >= 2 else D(4)
        W = D(call["dt_drift_ms"])
        if abs(W - exp_W) > D("0.002"):
            errs.append(f"call {call['file_name']}@{call['call_start_s']} dt_drift_ms mismatch: {W} != {exp_W}")

        iv = _seabed_iv_dec(dm, S, H) if dm is not None else None
        sh_flag = False
        if dm is not None and iv is not None:
            e_diff = em is None or abs(em - dm) > TOL
            hit_med = e_ok and em is not None and e_diff and (iv[0] - SHIFT_TOL <= em <= iv[1] + SHIFT_TOL)
            n_sh_clk = sum(1 for r in sub if r["d_conf"] == "confident" and int(r["seabed_shift"]) == 1)
            sh_flag = bool(hit_med or (n_sh_clk >= 2 and e_diff and (iv[1] - dm) > SHIFT_TOL))

        if d_ok and e_ok and dm is not None and em is not None and abs(dm - em) <= TOL and not sh_flag:
            st = "verified_dual"
        elif d_ok and sh_flag:
            st = "shifted_seabed"
        elif d_ok and e_ok and dm is not None and em is not None and abs(dm - em) > TOL:
            st = "disagreed_other"
        elif d_ok:
            st = "direct_only_conf"
        else:
            st = "unclear"

        bim = int(len(dc) >= 2 and max(dc) - min(dc) >= DIFF_MIN)
        if st != call["status"]:
            errs.append(f"call {call['file_name']}@{call['call_start_s']} status mismatch: {st} != {call['status']}")
        if int(sh_flag) != int(call["seabed_shift"]) or bim != int(call["bimodal_call"]):
            errs.append(f"call {call['file_name']}@{call['call_start_s']} flags mismatch")

        nh = len(sub) // 2
        d1 = _med([D(r["d_ipi_ms"]) for r in sub[:nh] if r["d_conf"] == "confident"])
        d2 = _med([D(r["d_ipi_ms"]) for r in sub[nh:] if r["d_conf"] == "confident"])
        e1 = _med([D(r["e_ipi_ms"]) for r in sub[:nh] if r["e_conf"] == "confident"])
        e2 = _med([D(r["e_ipi_ms"]) for r in sub[nh:] if r["e_conf"] == "confident"])
        n_abs, n_exc = _t3794_dual_dec(d1, d2, e1, e2, H, T, S, W, False)
        _, s_exc = _t3794_dual_dec(d1, d2, e1, e2, H, T, S, W, True)
        if int(n_abs) != int(call["t3794_nom_abstain"]) or int(n_exc) != int(call["t3794_nom_union_excl"]) or int(s_exc) != int(call["t3794_str_union_excl"]):
            errs.append(f"call {call['file_name']}@{call['call_start_s']} t3794 mismatch")

        recomp_calls.append({
            "exchange_id": call["exchange_id"], "in_exchange": int(call["in_exchange"]),
            "status": st, "bimodal": bim, "t3794_nom_excl": int(n_exc), "d_med": dm,
        })

    prim = [r for r in recomp_calls if r["in_exchange"] == 1]
    if len(prim) != rep["n_exchange_calls"] or (len(recomp_calls) - len(prim)) != rep["n_diag_calls"]:
        errs.append("call count mismatch")
    for st in ("verified_dual", "shifted_seabed", "disagreed_other", "direct_only_conf", "unclear"):
        if sum(1 for r in prim if r["status"] == st) != rep[f"n_{st}"]:
            errs.append(f"n_{st} mismatch")
    if sum(r["bimodal"] for r in prim) != rep["n_bimodal_calls"]:
        errs.append("n_bimodal_calls mismatch")
    if len(noise) != rep["n_noise_tested"] or sum(1 for r in noise if r["conf"] == "confident") != rep["n_noise_confident"]:
        errs.append("noise count mismatch")

    for ex_id in sorted(EXPECTED_EXCHANGES):
        got = rep["exchanges"].get(ex_id, {})
        exp = _ex_verdict_dec([r for r in recomp_calls if r["exchange_id"] == ex_id])
        if exp["n_elig"] != got.get("n_elig") or exp["verdict"] != got.get("verdict"):
            errs.append(f"exchange {ex_id} mismatch: {exp} != {got}")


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
    ap.add_argument("--pre-scoring", action="store_true", help="Allow absent T-2994 files for pre-scoring checks")
    args = ap.parse_args()
    res_dir = pathlib.Path(args.results_dir)
    errs: list[str] = []
    verify_validation(res_dir, errs)
    verify_t2994(res_dir, errs, pre_scoring=args.pre_scoring)
    if not args.pre_scoring:
        verify_readme_sha256(res_dir, errs)
    if errs:
        print("CHECK FAIL:", *errs, sep="\n  ", file=sys.stderr)
        return 1
    print("CHECK PASS (0 mismatches)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
