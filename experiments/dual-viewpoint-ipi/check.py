#!/usr/bin/env python3
"""Independent zero-shared-code verifier for experiments/dual-viewpoint-ipi (`python3 -I`).

Written directly from experiments/dual-viewpoint-ipi/plan.md without importing score.py or pipeline.py.
Scope (explicit): verifies manifest/table integrity and independently recounts derived track tables
(it does not download or re-hash the original NOAA NCEI FLAC recordings).

Verifies:
  1. Strict file-level DEV exclusion and zero SDCLDE15 audio overlap across schedule/screen/processed/tracks,
     plus per-track `block_utc` ISO-week check verifying zero clear tracks fall inside any DEV week.
  2. Recorded 64-char SHA-256 consistency between processed.tsv and tracks.tsv, per-week cap compliance,
     and physical eligibility invariants on every track row.
  3. Exact independent recount of primary (including within-ocean Rule 19 decoys & stratified decoys),
     co-primary (D1-E2, E1-D2), subgroups (swing>=6dB, sign_flip, small<4.3, large>=4.3),
     noise control, and seabed-shift / P2 summaries against score.py JSON outputs.
  4. Offline `--self-test` validating PASS, FAIL, INCONCLUSIVE (below support), LOWO-failure, and pair-selection independence.
"""
from __future__ import annotations

import argparse
import csv
import datetime
import json
import math
import pathlib
import random
import re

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


def independent_panel(cases: list[tuple[float, float, str, str, str, str]], tol: float = 0.15, n_perm: int = 5000, seed: int = 777777) -> dict:
    """cases: list of (ipi_a, ipi_b, ocean, week_key, dep_key, dt_strat)."""
    n = len(cases)
    if n == 0:
        return {
            "n": 0, "hits": 0, "n_weeks": 0, "rate": None, "eq_week_rate": None,
            "decoy_rate": None, "decoy_n": 0, "decoy_strat_rate": None, "excess_pp": None,
            "p_perm": None, "lowo_min": None, "lodo_min": None, "verdict": "INCONCLUSIVE (below support)",
        }
    hits = sum(1 for a, b, _, _, _, _ in cases if abs(a - b) <= tol)
    rate = hits / n

    wks: dict[str, list[tuple[float, float]]] = {}
    deps: dict[str, list[tuple[float, float]]] = {}
    oc_wks: dict[str, set[str]] = {}
    for a, b, oc, w, d, _st in cases:
        wks.setdefault(w, []).append((a, b))
        deps.setdefault(d, []).append((a, b))
        oc_wks.setdefault(oc, set()).add(w)
    wk_list = sorted(wks.keys())
    nw = len(wk_list)
    eq_week = sum(sum(1 for a, b in wks[w] if abs(a - b) <= tol) / len(wks[w]) for w in wk_list) / nw

    # Cross-week decoys within the SAME ocean (plan.md Rule 19)
    dtot = dhit = stot = shit = 0
    for i in range(n):
        ai, _, oci, wi, _, sti = cases[i]
        for j in range(n):
            _, bj, ocj, wj, _, stj = cases[j]
            if oci == ocj and wi != wj:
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
            sum(1 for a, b, _, w, _, _ in cases if w != drop_w and abs(a - b) <= tol) / sum(1 for _, _, _, w, _, _ in cases if w != drop_w)
            for drop_w in wk_list
        )
        if len(deps) >= 2:
            lodo_min = min(
                sum(1 for a, b, _, _, d, _ in cases if d != drop_d and abs(a - b) <= tol) / sum(1 for _, _, _, _, d, _ in cases if d != drop_d)
                for drop_d in deps
            )
        can_derange = all(len(ws) >= 2 for ws in oc_wks.values())
        if can_derange:
            rng = random.Random(seed)
            ge = 0
            sorted_oc_wks = {oc: sorted(ws) for oc, ws in oc_wks.items()}
            for _ in range(n_perm):
                ph = 0
                for _oc, ows in sorted_oc_wks.items():
                    m_w = len(ows)
                    # Sattolo's single-cycle derangement (independent algorithm from score.py)
                    perm = list(range(m_w))
                    for idx in range(m_w - 1, 0, -1):
                        j = rng.randrange(idx)
                        perm[idx], perm[j] = perm[j], perm[idx]
                    for wi, w in enumerate(ows):
                        partner = wks[ows[perm[wi]]]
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


def _block_iso_week(block_utc: str) -> str:
    dt = datetime.datetime.fromisoformat(block_utc.replace("Z", "+00:00"))
    iy, iw, _ = dt.isocalendar()
    return f"{iy}-W{iw:02d}"


def cross_check_ocean_block(sub_tracks: list[dict], oc_label: str, ref_oc: dict | None) -> float:
    """Recount primary, co-primary, key subgroups, noise, and seabed/P2 summaries against ref_oc."""
    max_diff = 0.0

    def extract_cases(mode: str = "primary", pred=None):
        out = []
        for r in sub_tracks:
            if pred is not None and not pred(r):
                continue
            sel = pick_pair(r, q_cut=2.0, which=mode, alt_band=False)
            if sel is None:
                continue
            a, b, kind = sel
            out.append((a, b, r["ocean"], f"{r['ocean']}:{r['iso_week']}", r["deployment"], stratum_of(float(r["dt_med_ms"])), kind, r))
        return out

    prim_full = extract_cases("primary")
    prim_cases = [x[:6] for x in prim_full]
    ind = independent_panel(prim_cases)

    # Noise control
    noise_clear = noise_match = 0
    for r in sub_tracks:
        nq1 = min(parse_float(r["noise_d1_q"]), parse_float(r["noise_e2_q"]))
        nq2 = min(parse_float(r["noise_e1_q"]), parse_float(r["noise_d2_q"]))
        if max(nq1, nq2) >= 2.0:
            noise_clear += 1
            na = parse_float(r["noise_d1_ipi_ms"] if nq1 >= nq2 else r["noise_e1_ipi_ms"])
            nb = parse_float(r["noise_e2_ipi_ms"] if nq1 >= nq2 else r["noise_d2_ipi_ms"])
            if abs(na - nb) <= 0.15:
                noise_match += 1

    # Seabed & P2 control
    obs_sh = [(b - a) if kind == "D1-E2" else (a - b) for a, b, _, _, _, _, kind, _ in prim_full]
    pred_sh = [float(r["bot_shift_pred_ms"]) for _, _, _, _, _, _, _, r in prim_full]
    near_bot = sum(1 for o, p in zip(obs_sh, pred_sh) if abs(o - p) <= 0.50)

    print(
        f"[CHECK {oc_label:8s}] n={ind['n']} hits={ind['hits']} rate={ind['rate']:.4f} "
        f"eq_wk={ind['eq_week_rate']:.4f} dec={ind['decoy_rate']:.4f} exc={ind['excess_pp']:.2f} "
        f"p={ind['p_perm']:.5f} lowo={ind['lowo_min']:.4f} lodo={ind['lodo_min']:.4f} "
        f"noise={noise_match}/{len(sub_tracks)} verdict={ind['verdict']}"
    )

    if ref_oc is None:
        return max_diff

    def cmp_panel(ind_p: dict, ref_p: dict, tag: str):
        nonlocal max_diff
        assert ind_p["n"] == ref_p["n"], f"{tag} n mismatch: {ind_p['n']} vs {ref_p['n']}"
        assert ind_p["hits"] == ref_p["hits"], f"{tag} hits mismatch: {ind_p['hits']} vs {ref_p['hits']}"
        assert ind_p["n_weeks"] == ref_p["n_weeks"], f"{tag} n_weeks mismatch"
        assert ind_p["decoy_n"] == ref_p.get("decoy_n", ind_p["decoy_n"]), f"{tag} decoy_n mismatch"
        for k_i, k_r in [
            ("rate", "rate"), ("eq_week_rate", "eq_week_rate"), ("decoy_rate", "decoy_rate"),
            ("decoy_strat_rate", "decoy_strat_rate"), ("lowo_min", "lowo_min_rate"), ("lodo_min", "lodo_min_rate"),
        ]:
            if ind_p[k_i] is not None and ref_p.get(k_r) is not None:
                d = abs(round(ind_p[k_i], 4) - ref_p[k_r])
                max_diff = max(max_diff, d)
                assert d <= 1e-4, f"{tag} {k_i} diff {d}: {ind_p[k_i]} vs {ref_p[k_r]}"
        if ind_p["excess_pp"] is not None and ref_p.get("excess_pp") is not None:
            d_exc = abs(round(ind_p["excess_pp"], 2) - ref_p["excess_pp"])
            assert d_exc <= 0.02, f"{tag} excess diff {d_exc}"

    rp = ref_oc["primary"]
    assert ind["verdict"] == rp["verdict"], f"{oc_label} verdict mismatch: {ind['verdict']} vs {rp['verdict']}"
    cmp_panel(ind, rp, f"{oc_label}.primary")

    # Cross-check co-primary & key subgroups (exact counts, rates, within-ocean decoys)
    subgroup_specs = [
        ("co_d1_e2", [x[:6] for x in extract_cases("d1_e2")]),
        ("co_e1_d2", [x[:6] for x in extract_cases("e1_d2")]),
        ("viewpoint_swing_6db", [x[:6] for x in extract_cases("primary", lambda r: float(r["dsnr_swing_db"]) >= 6.0)]),
        ("viewpoint_sign_flip", [x[:6] for x in extract_cases("primary", lambda r: int(r["dsnr_sign_flip"]) == 1)]),
        ("small_whales_lt_4_3ms", [x[:6] for x in prim_full if min(x[0], x[1]) < 4.3]),
        ("large_whales_ge_4_3ms", [x[:6] for x in prim_full if min(x[0], x[1]) >= 4.3]),
    ]
    for s_key, s_cases in subgroup_specs:
        if s_key in ref_oc and ref_oc[s_key]["n"] > 0:
            sp = independent_panel(s_cases, n_perm=500, seed=777777)
            cmp_panel(sp, ref_oc[s_key], f"{oc_label}.{s_key}")

    rnc = ref_oc["noise_control"]
    assert noise_clear == rnc["noise_clear"] and noise_match == rnc["noise_match"], f"{oc_label} noise mismatch"
    if obs_sh and "seabed_and_p2_control" in ref_oc:
        bc = ref_oc["seabed_and_p2_control"]
        assert abs(round(median_sorted(obs_sh), 3) - bc["obs_echo_minus_dir_med_ms"]) <= 1e-3
        assert abs(round(median_sorted(pred_sh), 3) - bc["pred_seabed_shift_med_ms"]) <= 1e-3
        assert near_bot == bc["near_seabed_pred_within_05ms"]

    return max_diff


def run_self_test():
    rng = random.Random(42)
    # 1. Strong 18-week dataset -> PASS (GO)
    good = []
    for w in range(18):
        base = 3.5 + 0.25 * w
        for _ in range(4):
            a = base + rng.gauss(0, 0.03)
            b = a + rng.gauss(0, 0.03)
            good.append((a, b, "Atlantic", f"Atlantic:W{w:02d}", f"D{w%2}", "60-120ms"))
    r_good = independent_panel(good, n_perm=500, seed=1)
    assert r_good["verdict"] == "PASS (GO)", f"Expected PASS, got {r_good}"

    # 2. Pure random null -> FAIL
    null = []
    for w in range(18):
        for _ in range(4):
            null.append((rng.uniform(3.0, 8.5), rng.uniform(3.0, 8.5), "Atlantic", f"Atlantic:W{w:02d}", f"D{w%2}", "60-120ms"))
    r_null = independent_panel(null, n_perm=500, seed=2)
    assert r_null["verdict"] == "FAIL", f"Expected FAIL, got {r_null}"

    # 3. Below support (11 weeks) -> INCONCLUSIVE (below support)
    r_low = independent_panel([c for c in good if int(c[3].split(":W")[1]) < 11], n_perm=200, seed=3)
    assert r_low["verdict"] == "INCONCLUSIVE (below support)", f"Expected below support, got {r_low}"

    # 4. Dominant-week artifact (1 giant week with 40 hits, 11 weeks with 0/2) -> NOT PASS
    dom = [("5.0", "5.0")]  # placeholder unused
    dom_cases = [(5.0, 5.0, "Atlantic", "Atlantic:W00", "D0", "60-120ms")] * 40 + [
        (3.5 + 0.3 * w, 8.0, "Atlantic", f"Atlantic:W{w:02d}", f"D{w%2}", "60-120ms")
        for w in range(1, 13) for _ in range(2)
    ]
    r_dom = independent_panel(dom_cases, n_perm=200, seed=4)
    assert r_dom["verdict"] != "PASS (GO)" and r_dom["lowo_min"] < 0.05, f"Dominant week must fail LOWO: {r_dom}"

    # 5. Pair selection invariance to agreement (only min(q) matters)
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
            assert r["date_utc"] < "2009-04-23", f"SDCLDE15 audio overlap in schedule: {r}"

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
            assert HEX64_RE.match(r["file_sha256"]), f"Invalid SHA-256 format in processed.tsv: {r}"
            sha_by_file[r["file_name"]] = r["file_sha256"]

    sub35_count = 0
    boundary_dev_raw = 0
    for tr in tracks:
        assert (tr["ocean"], tr["iso_week"]) not in DEV_EXCLUDED, f"DEV week in tracks.tsv: {tr}"
        bwk = _block_iso_week(tr["block_utc"])
        if (tr["ocean"], bwk) in DEV_EXCLUDED:
            boundary_dev_raw += 1
            assert pick_pair(tr, 2.0, "primary") is None, f"Clear track crossed midnight into DEV week {bwk}: {tr}"
        if tr["ocean"] == "Pacific" and "socal" in tr["deployment"].lower():
            assert tr["date_utc"] < "2009-04-23", f"SDCLDE15 audio overlap in tracks.tsv: {tr}"
        assert tr["file_name"] in sha_by_file, f"Track file missing from processed.tsv: {tr['file_name']}"
        assert tr["file_sha256"] == sha_by_file[tr["file_name"]], f"SHA-256 mismatch on {tr['file_name']}"
        assert int(tr["n_pairs"]) >= 30
        assert float(tr["dur_s"]) >= 30.0
        assert 0.30 <= float(tr["med_ici_s"]) <= 2.50
        assert float(tr["fast_gap_frac"]) < 0.05
        assert float(tr["dt_med_ms"]) >= 30.0
        if float(tr["dt_med_ms"]) < 35.0:
            sub35_count += 1
        assert float(tr["rough_ms"]) <= 0.70 + 1e-6
        exp_bot = round((2.0 * float(tr["h_bot_m"]) / float(tr["z_h_m"])) * float(tr["dt_med_ms"]), 3)
        assert abs(float(tr["bot_shift_pred_ms"]) - exp_bot) <= 0.015, f"Seabed shift formula mismatch: {tr['bot_shift_pred_ms']} vs {exp_bot}"
    if sub35_count:
        print(f"  [NOTE] {sub35_count} track(s) drifted into [30.0, 35.0) ms during line extension (still > 26.7 ms seabed ceiling).")
    if boundary_dev_raw:
        print(f"  [NOTE] {boundary_dev_raw} unclear raw track(s) (0 clear) crossed UTC midnight into a DEV-excluded ISO week.")

    ref = json.loads(results_json.read_text()) if (results_json and results_json.exists()) else None
    oceans = sorted(set(r["ocean"] for r in tracks))
    max_diff = 0.0
    for oc in oceans + (["Combined"] if len(oceans) > 1 else []):
        sub = tracks if oc == "Combined" else [r for r in tracks if r["ocean"] == oc]
        d = cross_check_ocean_block(sub, oc, ref["oceans"][oc] if ref else None)
        max_diff = max(max_diff, d)

    print(
        f"INDEPENDENT DERIVED-TABLE VERIFICATION PASS: {len(sched)} scheduled, {len(proc)} Stage-B manifests "
        f"(recorded SHA-256 consistent), {len(tracks)} tracks, max_diff={max_diff:.2e}"
    )


def verify_full_corpus(base_dir: pathlib.Path, full_tracks: pathlib.Path, full_results: pathlib.Path):
    waves = [
        (base_dir, 4, 5),
        (base_dir / "wave2", 8, 3),
        (base_dir / "wave3", 99, 3),
    ]
    all_proc_objs: set[str] = set()
    sha_by_file: dict[str, str] = {}
    expected_tracks: list[dict] = []
    for wdir, _ca, _cp in waves:
        with open(wdir / "processed.tsv") as f:
            for r in csv.DictReader(f, delimiter="\t"):
                assert r["gcs_object"] not in all_proc_objs, f"Duplicate Stage-B file across waves: {r['gcs_object']}"
                all_proc_objs.add(r["gcs_object"])
                if not r.get("error"):
                    assert HEX64_RE.match(r["file_sha256"])
                    sha_by_file[r["file_name"]] = r["file_sha256"]
        with open(wdir / "tracks.tsv") as f:
            expected_tracks.extend(list(csv.DictReader(f, delimiter="\t")))

    with open(full_tracks) as f:
        tracks = list(csv.DictReader(f, delimiter="\t"))
    assert tracks == expected_tracks, f"full-tracks.tsv ({len(tracks)}) != exact union of W1+W2+W3 ({len(expected_tracks)})"
    boundary_dev_raw = 0
    for tr in tracks:
        assert tr["file_sha256"] == sha_by_file[tr["file_name"]]
        bwk = _block_iso_week(tr["block_utc"])
        if (tr["ocean"], bwk) in DEV_EXCLUDED:
            boundary_dev_raw += 1
            assert pick_pair(tr, 2.0, "primary") is None
    if boundary_dev_raw:
        print(f"  [NOTE] {boundary_dev_raw} unclear raw track(s) (0 clear) crossed UTC midnight into a DEV-excluded ISO week.")

    ref = json.loads(full_results.read_text())
    max_diff = 0.0
    for oc in ("Atlantic", "Pacific", "Combined"):
        sub = tracks if oc == "Combined" else [r for r in tracks if r["ocean"] == oc]
        d = cross_check_ocean_block(sub, oc, ref["oceans"][oc])
        max_diff = max(max_diff, d)
    print(
        f"FULL 3-WAVE INDEPENDENT VERIFICATION PASS: {len(all_proc_objs)} unique Stage-B manifests "
        f"(0 duplicates, recorded SHA-256 consistent across primary/co-primary/subgroups/controls), "
        f"{len(tracks)} tracks, max_diff={max_diff:.2e}"
    )


def main():
    ap = argparse.ArgumentParser(description="Independent pure-stdlib verifier for dual-viewpoint IPI")
    ap.add_argument("--self-test", action="store_true", help="Run offline synthetic self-tests")
    ap.add_argument("--dir", type=pathlib.Path, help="Experiment directory containing schedule.tsv, screen.tsv, processed.tsv, tracks.tsv")
    ap.add_argument("--results-json", type=pathlib.Path, help="Optional score.py JSON output to cross-check")
    ap.add_argument("--cap-atlantic", type=int, default=4, help="Per-week Atlantic Stage-B cap")
    ap.add_argument("--cap-pacific", type=int, default=5, help="Per-week Pacific Stage-B cap")
    ap.add_argument("--disjoint-from", type=pathlib.Path, help="Optional prior schedule.tsv to verify zero overlap")
    ap.add_argument("--verify-full", type=pathlib.Path, help="Base experiment directory to verify full 3-wave corpus")
    args = ap.parse_args()
    if args.self_test:
        run_self_test()
    if args.dir:
        verify_experiment(args.dir, args.results_json, args.cap_atlantic, args.cap_pacific, args.disjoint_from)
    if args.verify_full:
        verify_full_corpus(args.verify_full, args.verify_full / "full-tracks.tsv", args.verify_full / "full-results.json")
    if not args.self_test and not args.dir and not args.verify_full:
        ap.error("Provide --self-test, --dir, and/or --verify-full")


if __name__ == "__main__":
    main()
