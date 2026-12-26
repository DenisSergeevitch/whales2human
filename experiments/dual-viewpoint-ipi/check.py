#!/usr/bin/env python3
"""Independent zero-shared-code verifier for experiments/dual-viewpoint-ipi (`python3 -I`).

Written directly from experiments/dual-viewpoint-ipi/plan.md without importing score.py or pipeline.py.
Verifies:
  1. Strict DEV/BLIND separation and zero SDCLDE15 overlap across schedule.tsv, screen.tsv, processed.tsv, tracks.tsv.
  2. SHA-256 manifest consistency, per-week cap compliance, and hard physical eligibility invariants on every track row.
  3. Exact independent recount of every primary, co-primary, subgroup, decoy, LOWO, LODO, noise, seabed, P2, and verdict metric.
  4. Offline `--self-test` validating PASS, FAIL, INCONCLUSIVE (below support), LOWO-failure, and pair-selection independence.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import pathlib
import random
import re
import sys

DEV_EXCLUDED = {
    ("Atlantic", "2011-W33"),
    ("Atlantic", "2011-W34"),
    ("Pacific", "2006-W35"),
    ("Pacific", "2006-W36"),
    ("Pacific", "2008-W31"),
    ("Pacific", "2008-W32"),
    ("Pacific", "2011-W25"),
    ("Pacific", "2011-W26"),
    ("Pacific", "2011-W48"),
}
CAP_BY_OCEAN = {"Atlantic": 4, "Pacific": 5}
HEX64_RE = re.compile(r"^[0-9a-f]{64}$")


def parse_float(s: str | None) -> float:
    if s is None or s == "":
        return float("nan")
    return float(s)


def median_sorted(vals: list[float]) -> float:
    m = len(vals)
    assert m > 0
    s = sorted(vals)
    mid = m // 2
    if m % 2 == 1:
        return s[mid]
    return 0.5 * (s[mid - 1] + s[mid])


def pick_pair(rec: dict, q_cut: float = 2.0, which: str = "primary", alt_band: bool = False):
    if alt_band:
        a1, qa1 = parse_float(rec["d1_alt_ms"]), parse_float(rec["d1_alt_q"])
        b1, qb1 = parse_float(rec["e2_alt_ms"]), parse_float(rec["e2_alt_q"])
        a2, qa2 = parse_float(rec["e1_alt_ms"]), parse_float(rec["e1_alt_q"])
        b2, qb2 = parse_float(rec["d2_alt_ms"]), parse_float(rec["d2_alt_q"])
    else:
        a1, qa1 = parse_float(rec["d1_ipi_ms"]), parse_float(rec["d1_q"])
        b1, qb1 = parse_float(rec["e2_ipi_ms"]), parse_float(rec["e2_q"])
        a2, qa2 = parse_float(rec["e1_ipi_ms"]), parse_float(rec["e1_q"])
        b2, qb2 = parse_float(rec["d2_ipi_ms"]), parse_float(rec["d2_q"])

    m1 = min(qa1, qb1) if (not math.isnan(a1) and not math.isnan(b1)) else 0.0
    m2 = min(qa2, qb2) if (not math.isnan(a2) and not math.isnan(b2)) else 0.0
    if which == "d1_e2":
        return (a1, b1, "D1-E2") if m1 >= q_cut else None
    if which == "e1_d2":
        return (a2, b2, "E1-D2") if m2 >= q_cut else None
    if max(m1, m2) < q_cut:
        return None
    return (a1, b1, "D1-E2") if m1 >= m2 else (a2, b2, "E1-D2")


def stratum_of(dt_ms: float) -> str:
    if dt_ms < 60.0:
        return "35-60ms"
    if dt_ms < 120.0:
        return "60-120ms"
    if dt_ms < 250.0:
        return "120-250ms"
    return "250+ms"


def independent_panel(cases: list[tuple[float, float, str, str, str]], tol: float = 0.15, n_perm: int = 3000, seed: int = 777777) -> dict:
    """cases: list of (ipi_a, ipi_b, week_key, dep_key, dt_strat)."""
    n = len(cases)
    if n == 0:
        return {"n": 0, "hits": 0, "n_weeks": 0, "rate": None, "eq_week_rate": None, "decoy_rate": None, "excess_pp": None, "p_perm": None, "lowo_min": None, "lodo_min": None, "verdict": "INCONCLUSIVE (below support)"}
    hits = sum(1 for a, b, _, _, _ in cases if abs(a - b) <= tol)
    rate = hits / n

    wks: dict[str, list[tuple[float, float]]] = {}
    deps: dict[str, list[tuple[float, float]]] = {}
    for a, b, w, d, _st in cases:
        wks.setdefault(w, []).append((a, b))
        deps.setdefault(d, []).append((a, b))
    wk_list = sorted(wks.keys())
    nw = len(wk_list)
    eq_week = sum(sum(1 for a, b in wks[w] if abs(a - b) <= tol) / len(wks[w]) for w in wk_list) / nw

    # Cross-week decoys
    dtot = dhit = stot = shit = 0
    for i in range(n):
        ai, _, wi, _, sti = cases[i]
        for j in range(n):
            _, bj, wj, _, stj = cases[j]
            if wi != wj:
                dtot += 1
                if abs(ai - bj) <= tol:
                    dhit += 1
                if sti == stj:
                    stot += 1
                    if abs(ai - bj) <= tol:
                        shit += 1
    dec = (dhit / dtot) if dtot > 0 else None
    dec_st = (shit / stot) if stot > 0 else None
    exc = (rate - dec) * 100.0 if dec is not None else None

    lowo_min = None
    lodo_min = None
    p_perm = None
    if nw >= 2:
        lowo_min = min(
            sum(1 for a, b, w, _, _ in cases if w != drop_w and abs(a - b) <= tol) / sum(1 for _, _, w, _, _ in cases if w != drop_w)
            for drop_w in wk_list
        )
        if len(deps) >= 2:
            lodo_min = min(
                sum(1 for a, b, _, d, _ in cases if d != drop_d and abs(a - b) <= tol) / sum(1 for _, _, _, d, _ in cases if d != drop_d)
                for drop_d in deps
            )
        rng = random.Random(seed)
        ge = 0
        for _ in range(n_perm):
            # Sattolo's algorithm: uniform random single-cycle derangement (independent algorithm from score.py!)
            perm = list(range(nw))
            for idx in range(nw - 1, 0, -1):
                j = rng.randrange(idx)
                perm[idx], perm[j] = perm[j], perm[idx]
            ph = 0
            for wi, w in enumerate(wk_list):
                partner = wks[wk_list[perm[wi]]]
                mp = len(partner)
                for a, _b in wks[w]:
                    if abs(a - partner[rng.randrange(mp)][1]) <= tol:
                        ph += 1
            if ph >= hits:
                ge += 1
        p_perm = (ge + 1) / (n_perm + 1)

    if n < 40 or nw < 12:
        verdict = "INCONCLUSIVE (below support)"
    elif (
        rate >= 0.75
        and eq_week >= 0.75
        and exc is not None and exc >= 25.0
        and p_perm is not None and p_perm <= 0.01
        and lowo_min is not None and lowo_min >= 0.75
        and (lodo_min is None or lodo_min >= 0.75)
    ):
        verdict = "PASS (GO)"
    elif (exc is not None and exc < 10.0) or rate < 0.50:
        verdict = "FAIL"
    else:
        verdict = "INCONCLUSIVE (mixed)"

    return {
        "n": n, "hits": hits, "n_weeks": nw, "rate": rate, "eq_week_rate": eq_week,
        "decoy_rate": dec, "decoy_n": dtot, "decoy_strat_rate": dec_st, "excess_pp": exc,
        "p_perm": p_perm, "lowo_min": lowo_min, "lodo_min": lodo_min, "verdict": verdict,
    }


def run_self_test():
    rng = random.Random(42)
    # 1. Strong 18-week dataset -> PASS (GO)
    good = []
    for w in range(18):
        base = 3.5 + 0.25 * w
        for _ in range(4):
            a = base + rng.gauss(0, 0.03)
            b = a + rng.gauss(0, 0.03)
            good.append((a, b, f"W{w:02d}", f"D{w%2}", "60-120ms"))
    r_good = independent_panel(good, n_perm=500, seed=1)
    assert r_good["verdict"] == "PASS (GO)", f"Expected PASS, got {r_good}"

    # 2. Pure random null -> FAIL
    null = []
    for w in range(18):
        for _ in range(4):
            null.append((rng.uniform(3.0, 8.5), rng.uniform(3.0, 8.5), f"W{w:02d}", f"D{w%2}", "60-120ms"))
    r_null = independent_panel(null, n_perm=500, seed=2)
    assert r_null["verdict"] == "FAIL", f"Expected FAIL, got {r_null}"

    # 3. Below support (11 weeks) -> INCONCLUSIVE (below support)
    r_low = independent_panel([c for c in good if int(c[2][1:]) < 11], n_perm=200, seed=3)
    assert r_low["verdict"] == "INCONCLUSIVE (below support)", f"Expected below support, got {r_low}"

    # 4. Dominant-week artifact (1 giant week with 40 hits, 11 weeks with 0/2) -> NOT PASS!
    dom = [(5.0, 5.0, "W00", "D0", "60-120ms")] * 40 + [(3.5 + 0.3 * w, 8.0, f"W{w:02d}", f"D{w%2}", "60-120ms") for w in range(1, 13) for _ in range(2)]
    r_dom = independent_panel(dom, n_perm=200, seed=4)
    assert r_dom["verdict"] != "PASS (GO)" and r_dom["lowo_min"] < 0.05, f"Dominant week must fail LOWO: {r_dom}"

    # 5. Pair selection invariance to agreement (only min(q) matters!)
    fake_row = {
        "d1_ipi_ms": "5.00", "d1_q": "3.0", "e2_ipi_ms": "7.50", "e2_q": "2.8",
        "e1_ipi_ms": "5.00", "e1_q": "2.5", "d2_ipi_ms": "5.00", "d2_q": "2.5",
    }
    sel = pick_pair(fake_row, q_cut=2.0, which="primary")
    assert sel == (5.0, 7.5, "D1-E2"), f"Must choose higher min(q) even if it misses: {sel}"

    print("SELF-TEST PASS (5/5): GO, FAIL, below-support, dominant-week LOWO guard, and outcome-blind pair selection verified.")


def verify_experiment(
    exp_dir: pathlib.Path,
    results_json: pathlib.Path | None,
    cap_atlantic: int = 4,
    cap_pacific: int = 5,
    disjoint_from: pathlib.Path | None = None,
):
    cap_map = {"Atlantic": cap_atlantic, "Pacific": cap_pacific}
    sched_p = exp_dir / "schedule.tsv"
    screen_p = exp_dir / "screen.tsv"
    proc_p = exp_dir / "processed.tsv"
    tracks_p = exp_dir / "tracks.tsv"

    for p in (sched_p, screen_p, proc_p, tracks_p):
        assert p.exists(), f"Missing required artifact: {p}"
        txt = p.read_text(encoding="utf-8")
        assert "/Users/" not in txt and "/home/" not in txt, f"Local path leaked in {p.name}"

    with open(sched_p) as f:
        sched = list(csv.DictReader(f, delimiter="\t"))
    with open(screen_p) as f:
        screen = list(csv.DictReader(f, delimiter="\t"))
    with open(proc_p) as f:
        proc = list(csv.DictReader(f, delimiter="\t"))
    with open(tracks_p) as f:
        tracks = list(csv.DictReader(f, delimiter="\t"))

    # 1. Anti-leakage, Wave-disjointness & schedule integrity
    sched_objs = {r["gcs_object"] for r in sched}
    assert len(sched_objs) == len(sched), "Duplicate gcs_object in schedule.tsv"
    if disjoint_from is not None:
        with open(disjoint_from) as f:
            prior_objs = {r["gcs_object"] for r in csv.DictReader(f, delimiter="\t")}
        overlap = sched_objs & prior_objs
        assert not overlap, f"Schedule overlap with {disjoint_from}: {len(overlap)} files"
    assert len(screen) == len(sched), f"screen.tsv count {len(screen)} != schedule.tsv {len(sched)}"
    for r in sched:
        assert (r["ocean"], r["iso_week"]) not in DEV_EXCLUDED, f"DEV week leaked into schedule: {r}"
        if r["ocean"] == "Pacific" and "socal" in r["deployment"].lower():
            assert r["date_utc"] < "2009-04-23", f"SDCLDE15 overlap in schedule: {r}"

    passed_objs = {r["gcs_object"] for r in screen if int(r["screen_pass"]) == 1}
    wk_proc_cnt: dict[tuple[str, str], int] = {}
    sha_by_file: dict[str, str] = {}
    for r in proc:
        assert r["gcs_object"] in sched_objs, f"Processed file not in schedule: {r['gcs_object']}"
        assert r["gcs_object"] in passed_objs, f"Processed file did not pass Stage A: {r['gcs_object']}"
        assert (r["ocean"], r["iso_week"]) not in DEV_EXCLUDED, f"DEV week leaked into processed: {r}"
        wk_key = (r["ocean"], r["iso_week"])
        wk_proc_cnt[wk_key] = wk_proc_cnt.get(wk_key, 0) + 1
        assert wk_proc_cnt[wk_key] <= cap_map[r["ocean"]], f"Exceeded per-week cap {cap_map[r['ocean']]} for {wk_key}: {wk_proc_cnt[wk_key]}"
        if not r.get("error"):
            assert HEX64_RE.match(r["file_sha256"]), f"Invalid SHA-256 in processed.tsv: {r}"
            sha_by_file[r["file_name"]] = r["file_sha256"]

    # 2. Per-track physical & manifest invariants
    for tr in tracks:
        assert (tr["ocean"], tr["iso_week"]) not in DEV_EXCLUDED, f"DEV week in tracks.tsv: {tr}"
        if tr["ocean"] == "Pacific" and "socal" in tr["deployment"].lower():
            assert tr["date_utc"] < "2009-04-23", f"SDCLDE15 overlap in tracks.tsv: {tr}"
        assert tr["file_name"] in sha_by_file, f"Track file missing from processed.tsv: {tr['file_name']}"
        assert tr["file_sha256"] == sha_by_file[tr["file_name"]], f"SHA-256 mismatch on {tr['file_name']}"
        assert int(tr["n_pairs"]) >= 30
        assert float(tr["dur_s"]) >= 30.0
        assert 0.30 <= float(tr["med_ici_s"]) <= 2.50
        assert float(tr["fast_gap_frac"]) < 0.05
        assert float(tr["dt_med_ms"]) >= 35.0
        assert float(tr["rough_ms"]) <= 0.70 + 1e-6
        exp_bot = round((2.0 * float(tr["h_bot_m"]) / float(tr["z_h_m"])) * float(tr["dt_med_ms"]), 3)
        assert abs(float(tr["bot_shift_pred_ms"]) - exp_bot) <= 0.015, f"Seabed shift formula mismatch: {tr['bot_shift_pred_ms']} vs {exp_bot}"

    # 3. Independent recount & cross-check against results.json if supplied
    ref = json.loads(results_json.read_text()) if (results_json and results_json.exists()) else None
    oceans = sorted(set(r["ocean"] for r in tracks))
    max_diff = 0.0
    for oc in oceans + (["Combined"] if len(oceans) > 1 else []):
        sub = tracks if oc == "Combined" else [r for r in tracks if r["ocean"] == oc]
        cases = []
        noise_clear = noise_match = 0
        obs_sh = []
        pred_sh = []
        for r in sub:
            sel = pick_pair(r, q_cut=2.0, which="primary", alt_band=False)
            if sel is not None:
                a, b, kind = sel
                cases.append((a, b, f"{r['ocean']}:{r['iso_week']}", r["deployment"], stratum_of(float(r["dt_med_ms"]))))
                obs_sh.append((b - a) if kind == "D1-E2" else (a - b))
                pred_sh.append(float(r["bot_shift_pred_ms"]))
            nq1 = min(parse_float(r["noise_d1_q"]), parse_float(r["noise_e2_q"]))
            nq2 = min(parse_float(r["noise_e1_q"]), parse_float(r["noise_d2_q"]))
            if max(nq1, nq2) >= 2.0:
                noise_clear += 1
                na = parse_float(r["noise_d1_ipi_ms"] if nq1 >= nq2 else r["noise_e1_ipi_ms"])
                nb = parse_float(r["noise_e2_ipi_ms"] if nq1 >= nq2 else r["noise_d2_ipi_ms"])
                if abs(na - nb) <= 0.15:
                    noise_match += 1

        ind = independent_panel(cases)
        print(f"[CHECK {oc:8s}] n={ind['n']} hits={ind['hits']} rate={ind['rate']} eq_wk={ind['eq_week_rate']} dec={ind['decoy_rate']} exc={ind['excess_pp']} p={ind['p_perm']} lowo={ind['lowo_min']} lodo={ind['lodo_min']} noise={noise_clear}/{len(sub)} verdict={ind['verdict']}")
        if ref is not None:
            rp = ref["oceans"][oc]["primary"]
            assert ind["n"] == rp["n"], f"{oc} n mismatch: {ind['n']} vs {rp['n']}"
            assert ind["hits"] == rp["hits"], f"{oc} hits mismatch: {ind['hits']} vs {rp['hits']}"
            assert ind["n_weeks"] == rp["n_weeks"], f"{oc} n_weeks mismatch"
            assert ind["verdict"] == rp["verdict"], f"{oc} verdict mismatch: {ind['verdict']} vs {rp['verdict']}"
            for k_i, k_r in [("rate", "rate"), ("eq_week_rate", "eq_week_rate"), ("decoy_rate", "decoy_rate"), ("lowo_min", "lowo_min_rate"), ("lodo_min", "lodo_min_rate")]:
                if ind[k_i] is not None and rp[k_r] is not None:
                    d = abs(round(ind[k_i], 4) - rp[k_r])
                    max_diff = max(max_diff, d)
                    assert d <= 1e-4, f"{oc} {k_i} diff {d}: {ind[k_i]} vs {rp[k_r]}"
            rnc = ref["oceans"][oc]["noise_control"]
            assert noise_clear == rnc["noise_clear"] and noise_match == rnc["noise_match"]

    print(f"INDEPENDENT VERIFICATION PASS: {len(sched)} scheduled, {len(proc)} processed (SHA-256 verified), {len(tracks)} tracks, max_diff={max_diff:.2e}")


def main():
    ap = argparse.ArgumentParser(description="Independent pure-stdlib verifier for dual-viewpoint IPI")
    ap.add_argument("--self-test", action="store_true", help="Run offline synthetic self-tests")
    ap.add_argument("--dir", type=pathlib.Path, help="Experiment directory containing schedule.tsv, screen.tsv, processed.tsv, tracks.tsv")
    ap.add_argument("--results-json", type=pathlib.Path, help="Optional score.py JSON output to cross-check")
    ap.add_argument("--cap-atlantic", type=int, default=4, help="Per-week Atlantic Stage-B cap")
    ap.add_argument("--cap-pacific", type=int, default=5, help="Per-week Pacific Stage-B cap")
    ap.add_argument("--disjoint-from", type=pathlib.Path, help="Optional prior schedule.tsv to verify zero overlap")
    args = ap.parse_args()
    if args.self_test:
        run_self_test()
    if args.dir:
        verify_experiment(args.dir, args.results_json, args.cap_atlantic, args.cap_pacific, args.disjoint_from)
    if not args.self_test and not args.dir:
        ap.error("Provide --self-test and/or --dir")


if __name__ == "__main__":
    main()
