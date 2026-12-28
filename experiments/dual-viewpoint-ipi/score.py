#!/usr/bin/env python3
"""Pure-stdlib frozen scorer for experiments/dual-viewpoint-ipi (runnable with `python3 -I`).

Implements every primary, co-primary, subgroup, decoy, week-clustered permutation,
week-bootstrap CI, leave-one-week-out, leave-one-deployment-out, and physical control test
specified in experiments/dual-viewpoint-ipi/plan.md.
"""
from __future__ import annotations

import argparse
import collections
import csv
import json
import math
import pathlib
import random
import statistics
import sys

# ---- Frozen scoring constants (plan.md Rules 17-24) ----
Q_MIN_PRIMARY = 2.0
MATCH_TOL_MS = 0.15
SMALL_WHALE_CUTOFF_MS = 4.3
VIEWPOINT_SWING_DB = 6.0
MIN_TRACKS_GO = 40
MIN_WEEKS_GO = 12
GO_RATE_MIN = 0.75
GO_EXCESS_PP_MIN = 25.0
GO_PERM_P_MAX = 0.01
N_PERM = 5000
N_BOOT = 2000
SEED = 20261225


def _flt(val: str) -> float:
    if val is None or val == "":
        return float("nan")
    return float(val)


def select_cross_pair(row: dict, q_min: float = Q_MIN_PRIMARY, mode: str = "primary", use_alt: bool = False):
    """Return (ipi_a, ipi_b, q_min_pair, pair_kind) or None if below quality threshold.
    Selection uses ONLY individual-half peak quality (NEVER agreement |ipi_a - ipi_b|!)."""
    if use_alt:
        d1, qd1 = _flt(row["d1_alt_ms"]), _flt(row["d1_alt_q"])
        e2, qe2 = _flt(row["e2_alt_ms"]), _flt(row["e2_alt_q"])
        e1, qe1 = _flt(row["e1_alt_ms"]), _flt(row["e1_alt_q"])
        d2, qd2 = _flt(row["d2_alt_ms"]), _flt(row["d2_alt_q"])
    else:
        d1, qd1 = _flt(row["d1_ipi_ms"]), _flt(row["d1_q"])
        e2, qe2 = _flt(row["e2_ipi_ms"]), _flt(row["e2_q"])
        e1, qe1 = _flt(row["e1_ipi_ms"]), _flt(row["e1_q"])
        d2, qd2 = _flt(row["d2_ipi_ms"]), _flt(row["d2_q"])

    q12 = min(qd1, qe2) if (not math.isnan(d1) and not math.isnan(e2)) else 0.0
    q21 = min(qe1, qd2) if (not math.isnan(e1) and not math.isnan(d2)) else 0.0

    if mode == "d1_e2":
        return (d1, e2, q12, "D1-E2") if q12 >= q_min else None
    if mode == "e1_d2":
        return (e1, d2, q21, "E1-D2") if q21 >= q_min else None
    # Primary: pick whichever disjoint cross-path pair has larger min(q) (tie -> D1-E2)
    best_q = max(q12, q21)
    if best_q < q_min:
        return None
    if q12 >= q21:
        return (d1, e2, q12, "D1-E2")
    return (e1, d2, q21, "E1-D2")


def dt_stratum(dt_ms: float) -> str:
    if dt_ms < 60.0:
        return "35-60ms"
    if dt_ms < 120.0:
        return "60-120ms"
    if dt_ms < 250.0:
        return "120-250ms"
    return "250+ms"


def evaluate_panel(items: list[dict], tol_ms: float = MATCH_TOL_MS, do_perm: bool = True, seed: int = SEED) -> dict:
    """Compute exact match rate, cross-week decoy rate, week-clustered permutation p-value,
    week-bootstrap 95% CI, equal-week-weighted rate, LOWO, and LODO."""
    n = len(items)
    if n == 0:
        return {"n": 0, "n_weeks": 0, "n_deps": 0, "hits": 0, "rate": None, "decoy_rate": None, "excess_pp": None, "p_perm": None}

    hits = sum(1 for x in items if abs(x["a"] - x["b"]) <= tol_ms)
    rate = hits / n
    diffs = sorted(abs(x["a"] - x["b"]) for x in items)
    med_abs_diff = statistics.median(diffs)

    by_week: dict[str, list[dict]] = collections.defaultdict(list)
    by_dep: dict[str, list[dict]] = collections.defaultdict(list)
    for x in items:
        by_week[x["week"]].append(x)
        by_dep[x["dep"]].append(x)
    weeks = sorted(by_week.keys())
    deps = sorted(by_dep.keys())
    n_weeks = len(weeks)

    # Equal-week-weighted match rate
    wk_rates = [sum(1 for x in by_week[w] if abs(x["a"] - x["b"]) <= tol_ms) / len(by_week[w]) for w in weeks]
    eq_week_rate = sum(wk_rates) / n_weeks

    # Cross-week decoy rate (plan.md Rule 19): pair a_i with b_j from DIFFERENT ISO weeks IN THE SAME OCEAN
    dec_tot, dec_hit = 0, 0
    dec_strat_tot, dec_strat_hit = 0, 0
    for i, xi in enumerate(items):
        for j, xj in enumerate(items):
            if xi["ocean"] == xj["ocean"] and xi["week"] != xj["week"]:
                dec_tot += 1
                if abs(xi["a"] - xj["b"]) <= tol_ms:
                    dec_hit += 1
                if xi["dt_stratum"] == xj["dt_stratum"]:
                    dec_strat_tot += 1
                    if abs(xi["a"] - xj["b"]) <= tol_ms:
                        dec_strat_hit += 1
    decoy_rate = (dec_hit / dec_tot) if dec_tot > 0 else None
    decoy_strat_rate = (dec_strat_hit / dec_strat_tot) if dec_strat_tot > 0 else None
    excess_pp = (rate - decoy_rate) * 100.0 if decoy_rate is not None else None

    # Equal-week decoy rate & week-clustered permutation test (permute week labels across weeks!)
    p_perm = None
    ci_lo, ci_hi = None, None
    eq_ci_lo, eq_ci_hi = None, None
    lowo_min_rate, lowo_min_week = None, None
    lodo_min_rate, lodo_min_dep = None, None

    if do_perm and n_weeks >= 2:
        rng = random.Random(seed)
        # Week-clustered derangement permutation within each ocean (plan.md Rule 19/20)
        by_ocean_weeks: dict[str, list[str]] = collections.defaultdict(list)
        for w in weeks:
            oc_key = w.split(":", 1)[0]
            by_ocean_weeks[oc_key].append(w)
        can_derange = all(len(ws) >= 2 for ws in by_ocean_weeks.values())
        ge_cnt = 0
        if can_derange:
            for _ in range(N_PERM):
                p_hits = 0
                for _oc_key, oc_weeks in by_ocean_weeks.items():
                    m_w = len(oc_weeks)
                    perm = list(range(m_w))
                    while True:
                        rng.shuffle(perm)
                        if all(perm[idx] != idx for idx in range(m_w)):
                            break
                    for wi, w in enumerate(oc_weeks):
                        other_b = by_week[oc_weeks[perm[wi]]]
                        m_o = len(other_b)
                        for x in by_week[w]:
                            bj = other_b[rng.randrange(m_o)]["b"]
                            if abs(x["a"] - bj) <= tol_ms:
                                p_hits += 1
                if p_hits >= hits:
                    ge_cnt += 1
            p_perm = (ge_cnt + 1) / (N_PERM + 1)

        # Whole-week bootstrap 95% CI
        boot_rates = []
        boot_eq = []
        for _ in range(N_BOOT):
            b_n, b_h = 0, 0
            b_wk_sum = 0.0
            for _k in range(n_weeks):
                w = weeks[rng.randrange(n_weeks)]
                grp = by_week[w]
                gh = sum(1 for x in grp if abs(x["a"] - x["b"]) <= tol_ms)
                b_n += len(grp)
                b_h += gh
                b_wk_sum += gh / len(grp)
            boot_rates.append(b_h / b_n)
            boot_eq.append(b_wk_sum / n_weeks)
        boot_rates.sort()
        boot_eq.sort()
        ci_lo = boot_rates[int(0.025 * N_BOOT)]
        ci_hi = boot_rates[int(0.975 * N_BOOT)]
        eq_ci_lo = boot_eq[int(0.025 * N_BOOT)]
        eq_ci_hi = boot_eq[int(0.975 * N_BOOT)]

        # Leave-one-week-out (LOWO)
        lowo_min_rate = 2.0
        for drop_w in weeks:
            rem = [x for x in items if x["week"] != drop_w]
            if rem:
                rr = sum(1 for x in rem if abs(x["a"] - x["b"]) <= tol_ms) / len(rem)
                if rr < lowo_min_rate:
                    lowo_min_rate = rr
                    lowo_min_week = drop_w

        # Leave-one-deployment-out (LODO)
        if len(deps) >= 2:
            lodo_min_rate = 2.0
            for drop_d in deps:
                rem = [x for x in items if x["dep"] != drop_d]
                if rem:
                    rr = sum(1 for x in rem if abs(x["a"] - x["b"]) <= tol_ms) / len(rem)
                    if rr < lodo_min_rate:
                        lodo_min_rate = rr
                        lodo_min_dep = drop_d

    # Also compute distinct whale IPI spread (0.2 ms bins, IQR)
    vals = sorted(x["a"] for x in items)
    iqr_ipi = (vals[int(0.75 * (n - 1))] - vals[int(0.25 * (n - 1))]) if n >= 4 else 0.0
    n_bins_02 = len(set(round(v * 5.0) / 5.0 for v in vals))

    return {
        "n": n,
        "n_weeks": n_weeks,
        "n_deps": len(deps),
        "hits": hits,
        "rate": round(rate, 4),
        "ci95": [round(ci_lo, 4), round(ci_hi, 4)] if ci_lo is not None else None,
        "eq_week_rate": round(eq_week_rate, 4),
        "eq_week_ci95": [round(eq_ci_lo, 4), round(eq_ci_hi, 4)] if eq_ci_lo is not None else None,
        "med_abs_diff_ms": round(med_abs_diff, 3),
        "decoy_rate": round(decoy_rate, 4) if decoy_rate is not None else None,
        "decoy_n": dec_tot,
        "decoy_strat_rate": round(decoy_strat_rate, 4) if decoy_strat_rate is not None else None,
        "decoy_strat_n": dec_strat_tot,
        "excess_pp": round(excess_pp, 2) if excess_pp is not None else None,
        "p_perm": round(p_perm, 5) if p_perm is not None else None,
        "lowo_min_rate": round(lowo_min_rate, 4) if lowo_min_rate is not None else None,
        "lowo_min_week": lowo_min_week,
        "lodo_min_rate": round(lodo_min_rate, 4) if lodo_min_rate is not None else None,
        "lodo_min_dep": lodo_min_dep,
        "ipi_min_ms": round(vals[0], 2),
        "ipi_med_ms": round(statistics.median(vals), 2),
        "ipi_max_ms": round(vals[-1], 2),
        "ipi_iqr_ms": round(iqr_ipi, 2),
        "ipi_distinct_02ms_bins": n_bins_02,
    }


def judge_ocean(res: dict) -> str:
    """Apply frozen GO / INCONCLUSIVE / FAIL rules (plan.md Rule 24)."""
    if res["n"] < MIN_TRACKS_GO or res["n_weeks"] < MIN_WEEKS_GO:
        return "INCONCLUSIVE (below support)"
    ok_rate = res["rate"] >= GO_RATE_MIN
    ok_eq = res["eq_week_rate"] >= GO_RATE_MIN
    ok_exc = (res["excess_pp"] is not None) and (res["excess_pp"] >= GO_EXCESS_PP_MIN)
    ok_p = (res["p_perm"] is not None) and (res["p_perm"] <= GO_PERM_P_MAX)
    ok_lowo = (res["lowo_min_rate"] is not None) and (res["lowo_min_rate"] >= GO_RATE_MIN)
    ok_lodo = (res["lodo_min_rate"] is None) or (res["lodo_min_rate"] >= GO_RATE_MIN)
    if ok_rate and ok_eq and ok_exc and ok_p and ok_lowo and ok_lodo:
        return "PASS (GO)"
    if (res["excess_pp"] is not None and res["excess_pp"] < 10.0) or (res["rate"] < 0.50):
        return "FAIL"
    return "INCONCLUSIVE (mixed)"


def score_rows(rows: list[dict], seed: int = SEED) -> dict:
    out: dict = {"total_raw_tracks": len(rows), "oceans": {}}
    oceans = sorted(set(r["ocean"] for r in rows))
    for oc in oceans + (["Combined"] if len(oceans) > 1 else []):
        sub_rows = rows if oc == "Combined" else [r for r in rows if r["ocean"] == oc]

        def build(mode="primary", q_min=Q_MIN_PRIMARY, use_alt=False, pred=None):
            items = []
            for r in sub_rows:
                if pred is not None and not pred(r):
                    continue
                sel = select_cross_pair(r, q_min=q_min, mode=mode, use_alt=use_alt)
                if sel is None:
                    continue
                a, b, qp, kind = sel
                # Signed echo - direct difference for seabed-bounce shift falsification!
                echo_minus_dir = (b - a) if kind == "D1-E2" else (a - b)
                items.append({
                    "a": a, "b": b, "q": qp, "kind": kind,
                    "ocean": r["ocean"],
                    "week": f"{r['ocean']}:{r['iso_week']}",
                    "dep": r["deployment"],
                    "dt_ms": _flt(r["dt_med_ms"]),
                    "dt_stratum": dt_stratum(_flt(r["dt_med_ms"])),
                    "bot_shift_pred_ms": _flt(r["bot_shift_pred_ms"]),
                    "echo_minus_dir_ms": echo_minus_dir,
                    "p2_a": _flt(r["d1_p2_ratio"] if kind == "D1-E2" else r["e1_p2_ratio"]),
                    "p2_b": _flt(r["e2_p2_ratio"] if kind == "D1-E2" else r["d2_p2_ratio"]),
                })
            return items

        prim_items = build("primary", Q_MIN_PRIMARY)
        prim = evaluate_panel(prim_items, MATCH_TOL_MS, do_perm=True, seed=seed)
        prim["verdict"] = judge_ocean(prim)

        # Co-primary splits
        d1e2 = evaluate_panel(build("d1_e2", Q_MIN_PRIMARY), MATCH_TOL_MS, do_perm=True, seed=seed + 1)
        e1d2 = evaluate_panel(build("e1_d2", Q_MIN_PRIMARY), MATCH_TOL_MS, do_perm=True, seed=seed + 2)

        # Pre-registered biological & physical subgroups (on primary selection)
        swing6 = evaluate_panel(build("primary", Q_MIN_PRIMARY, pred=lambda r: _flt(r["dsnr_swing_db"]) >= VIEWPOINT_SWING_DB), MATCH_TOL_MS, do_perm=True, seed=seed + 3)
        sign_flip = evaluate_panel(build("primary", Q_MIN_PRIMARY, pred=lambda r: int(r["dsnr_sign_flip"]) == 1), MATCH_TOL_MS, do_perm=True, seed=seed + 4)
        drift2 = evaluate_panel(build("primary", Q_MIN_PRIMARY, pred=lambda r: _flt(r["dt_drift_ms"]) >= 2.0), MATCH_TOL_MS, do_perm=True, seed=seed + 5)
        drift5 = evaluate_panel(build("primary", Q_MIN_PRIMARY, pred=lambda r: _flt(r["dt_drift_ms"]) >= 5.0), MATCH_TOL_MS, do_perm=False)
        small = evaluate_panel([x for x in prim_items if min(x["a"], x["b"]) < SMALL_WHALE_CUTOFF_MS], MATCH_TOL_MS, do_perm=True, seed=seed + 6)
        large = evaluate_panel([x for x in prim_items if min(x["a"], x["b"]) >= SMALL_WHALE_CUTOFF_MS], MATCH_TOL_MS, do_perm=True, seed=seed + 7)

        # Sensitivity: alternate band (2-14 kHz), stricter/looser q, stricter tolerance (0.10 ms)
        alt_band = evaluate_panel(build("primary", Q_MIN_PRIMARY, use_alt=True), MATCH_TOL_MS, do_perm=False)
        q15 = evaluate_panel(build("primary", 1.5), MATCH_TOL_MS, do_perm=False)
        q25 = evaluate_panel(build("primary", 2.5), MATCH_TOL_MS, do_perm=False)
        tol10 = evaluate_panel(prim_items, 0.10, do_perm=False)

        # Physical controls:
        # 1. Time-shifted background noise control (-0.15 s)
        noise_clear, noise_match = 0, 0
        for r in sub_rows:
            nq12 = min(_flt(r["noise_d1_q"]), _flt(r["noise_e2_q"]))
            nq21 = min(_flt(r["noise_e1_q"]), _flt(r["noise_d2_q"]))
            if max(nq12, nq21) >= Q_MIN_PRIMARY:
                noise_clear += 1
                a = _flt(r["noise_d1_ipi_ms"] if nq12 >= nq21 else r["noise_e1_ipi_ms"])
                b = _flt(r["noise_e2_ipi_ms"] if nq12 >= nq21 else r["noise_d2_ipi_ms"])
                if not math.isnan(a) and not math.isnan(b) and abs(a - b) <= MATCH_TOL_MS:
                    noise_match += 1

        # 2. Seabed-bounce shift falsification:
        #    Predicted echo_minus_dir if seabed bounce = +bot_shift_pred_ms (>= +1.07 ms!)
        #    Observed echo_minus_dir on real matched tracks should be ~0.00 ms!
        bot_ctrl = {}
        if prim_items:
            obs_shifts = [x["echo_minus_dir_ms"] for x in prim_items]
            pred_shifts = [x["bot_shift_pred_ms"] for x in prim_items]
            within_bot_pred = sum(1 for x in prim_items if abs(x["echo_minus_dir_ms"] - x["bot_shift_pred_ms"]) <= 0.50)
            p2_vals = [v for x in prim_items for v in (x["p2_a"], x["p2_b"]) if not math.isnan(v)]
            bot_ctrl = {
                "n": len(prim_items),
                "obs_echo_minus_dir_med_ms": round(statistics.median(obs_shifts), 3),
                "pred_seabed_shift_med_ms": round(statistics.median(pred_shifts), 3),
                "pred_seabed_shift_min_ms": round(min(pred_shifts), 3),
                "near_seabed_pred_within_05ms": within_bot_pred,
                "p2_n_halves": len(p2_vals),
                "p2_med_ratio": round(statistics.median(p2_vals), 2) if p2_vals else None,
                "p2_gt_15_frac": round(sum(1 for v in p2_vals if v > 1.5) / len(p2_vals), 3) if p2_vals else None,
            }

        out["oceans"][oc] = {
            "raw_tracks": len(sub_rows),
            "primary": prim,
            "co_d1_e2": d1e2,
            "co_e1_d2": e1d2,
            "viewpoint_swing_6db": swing6,
            "viewpoint_sign_flip": sign_flip,
            "drift_2ms": drift2,
            "drift_5ms": drift5,
            "small_whales_lt_4_3ms": small,
            "large_whales_ge_4_3ms": large,
            "alt_band_2_14khz": alt_band,
            "sens_q15": q15,
            "sens_q25": q25,
            "sens_tol_010ms": tol10,
            "noise_control": {"raw_tracks": len(sub_rows), "noise_clear": noise_clear, "noise_match": noise_match},
            "seabed_and_p2_control": bot_ctrl,
        }
    return out


def main():
    ap = argparse.ArgumentParser(description="Pure-stdlib frozen scorer for dual-viewpoint IPI")
    ap.add_argument("tracks_tsv", type=pathlib.Path)
    ap.add_argument("--json-out", type=pathlib.Path, help="Optional JSON summary path")
    args = ap.parse_args()
    with open(args.tracks_tsv) as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    res = score_rows(rows)
    if args.json_out:
        with open(args.json_out, "w") as f:
            json.dump(res, f, indent=2)
    for oc, d in res["oceans"].items():
        p = d["primary"]
        print(f"\n==================== {oc.upper()} (raw_tracks={d['raw_tracks']}) ====================")
        if p["n"] == 0:
            print("  No clear tracks (q >= 2.0).")
            continue
        print(f"  VERDICT: {p['verdict']}")
        ci_s = f"{100*p['ci95'][0]:.1f}-{100*p['ci95'][1]:.1f}%" if p["ci95"] is not None else "n/a"
        print(f"  PRIMARY (q>=2.0, <=0.15ms): {p['hits']}/{p['n']} = {100*p['rate']:.1f}% (95% wk-CI {ci_s}) | weeks={p['n_weeks']} deps={p['n_deps']} | eq-wk={100*p['eq_week_rate']:.1f}%")
        dr_s = f"{100*p['decoy_rate']:.1f}%" if p["decoy_rate"] is not None else "n/a"
        ds_s = f"{100*p['decoy_strat_rate']:.1f}%" if p["decoy_strat_rate"] is not None else "n/a"
        ex_s = f"{p['excess_pp']:+.1f} pp" if p["excess_pp"] is not None else "n/a"
        pp_s = f"{p['p_perm']:.5f}" if p["p_perm"] is not None else "n/a"
        print(f"  DECOY (cross-week): {dr_s} (n={p['decoy_n']}) | strat-dt={ds_s} | EXCESS={ex_s} | p_perm={pp_s}")
        lowo_s = f"{100*p['lowo_min_rate']:.1f}% (drop {p['lowo_min_week']})" if p["lowo_min_rate"] is not None else "n/a"
        lodo_s = f" | LODO min={100*p['lodo_min_rate']:.1f}% (drop {p['lodo_min_dep']})" if p["lodo_min_rate"] is not None else ""
        print(f"  ROBUSTNESS: med|Δ|={p['med_abs_diff_ms']:.3f}ms | LOWO min={lowo_s}{lodo_s}")
        print(f"  IPI SPREAD: [{p['ipi_min_ms']:.2f}, {p['ipi_max_ms']:.2f}] ms, median={p['ipi_med_ms']:.2f}ms, IQR={p['ipi_iqr_ms']:.2f}ms, distinct 0.2ms bins={p['ipi_distinct_02ms_bins']}")
        for lbl, key in [
            ("Co-primary D1-E2", "co_d1_e2"),
            ("Co-primary E1-D2", "co_e1_d2"),
            ("Viewpoint swing >= 6 dB", "viewpoint_swing_6db"),
            ("Viewpoint sign-flip (dSNR crosses 0)", "viewpoint_sign_flip"),
            ("Drift >= 2.0 ms", "drift_2ms"),
            ("Drift >= 5.0 ms", "drift_5ms"),
            ("Small whales (< 4.3 ms)", "small_whales_lt_4_3ms"),
            ("Large whales (>= 4.3 ms)", "large_whales_ge_4_3ms"),
            ("Alt band (2-14 kHz)", "alt_band_2_14khz"),
            ("Tolerance <= 0.10 ms", "sens_tol_010ms"),
        ]:
            s = d[key]
            if s["n"] > 0:
                dr = f", decoy={100*s['decoy_rate']:.1f}%" if s["decoy_rate"] is not None else ""
                print(f"    {lbl:36s}: {s['hits']:3d}/{s['n']:3d} ({100*s['rate']:5.1f}%) wks={s['n_weeks']:2d}{dr}")
            else:
                print(f"    {lbl:36s}:   0/  0")
        nc = d["noise_control"]
        bc = d["seabed_and_p2_control"]
        print(f"  NOISE CONTROL (-0.15s): clear={nc['noise_clear']}/{nc['raw_tracks']}, match={nc['noise_match']}/{nc['raw_tracks']}")
        if bc:
            print(f"  SEABED & P2 CONTROL: obs(echo-dir)={bc['obs_echo_minus_dir_med_ms']:+.3f}ms vs pred_seabed={bc['pred_seabed_shift_med_ms']:+.3f}ms (min +{bc['pred_seabed_shift_min_ms']:.2f}ms, near_seabed={bc['near_seabed_pred_within_05ms']}/{bc['n']}) | P2 med={bc['p2_med_ratio']} (>1.5: {bc['p2_gt_15_frac']})")


if __name__ == "__main__":
    main()
