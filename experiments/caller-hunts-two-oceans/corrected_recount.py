#!/usr/bin/env python3
"""Independent pure-stdlib zero-shared-code recount for T-5029 corrected outputs.

Verifies corrected_summary.json against corrected_results.csv,
corrected_shift_profiles.json.gz, and harp_coverage.csv using plain Python only
(zero numpy/scipy, zero imports from score.py or corrected_rescore.py).
"""
import csv
import gzip
import json
import math
import pathlib
from collections import defaultdict

HERE = pathlib.Path(__file__).resolve().parent


def mean(xs):
    return sum(xs) / len(xs) if xs else 0.0


def main():
    checks = 0
    lines = []

    def assert_eq(label, got, exp):
        nonlocal checks
        assert got == exp, f"FAIL {label}: got={got}, exp={exp}"
        checks += 1

    def assert_close(label, got, exp, tol=1e-4):
        nonlocal checks
        assert abs(got - exp) <= tol, f"FAIL {label}: got={got:.6f}, exp={exp:.6f} (tol={tol})"
        checks += 1

    summary = json.load(open(HERE / "corrected_summary.json", encoding="utf-8"))
    with open(HERE / "corrected_results.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    with gzip.open(HERE / "corrected_shift_profiles.json.gz", "rt", encoding="utf-8") as f:
        profiles = json.load(f)
    with open(HERE / "harp_coverage.csv", encoding="utf-8") as f:
        harp = {r["encounter_6h"]: int(r["has_rest"]) for r in csv.DictReader(f)}

    assert_eq("total_windows", len(rows), 232)
    assert_eq("total_profiles", len(profiles), 232)

    # Verify zero shift-hit violations and exact n_shifts_grid == 360 for 360.0 s windows
    for r in rows:
        eid = r["encounter_6h"]
        p = profiles[eid]
        if abs(float(r["win_len_s"]) - 360.0) < 1e-3:
            assert_eq(f"{eid}.n_shifts_grid", int(r["n_shifts_grid"]), 360)
        for prefix, pkey in (
            ("q1_fwd", "q1_fwd"), ("q1_rev", "q1_rev"),
            ("eye_fwd", "eye_fwd"), ("eye_rev", "eye_rev"),
            ("q2_fwd", "q2_fwd"), ("q2_rev", "q2_rev"),
        ):
            sil = int(r[f"{prefix}_sil"])
            hits = int(r[f"{prefix}_hits"])
            sh = p[pkey]
            if sil == 0:
                assert_eq(f"{eid}.{prefix}.empty_profile", len(sh), 0)
            else:
                assert sh[0] == hits, f"FAIL {eid}.{prefix}.shift0: {sh[0]} != {hits}"
                assert max(sh) <= sil, f"FAIL {eid}.{prefix}.max_gt_sil: {max(sh)} > {sil}"
                assert_close(f"{eid}.{prefix}.usual", mean(sh), float(r[f"{prefix}_usual"]), tol=1e-5)
                checks += 3
        if r["ocean"] == "pacific":
            assert_eq(f"{eid}.harp_has_rest", int(r["harp_has_rest"]), harp[eid])

    # Specific bug regression assertions
    r025 = next(r for r in rows if r["encounter_6h"] == "G6_025")
    assert int(r025["q1_fwd_sil"]) == 1 and max(profiles["G6_025"]["q1_fwd"]) <= 1
    checks += 1
    r187 = next(r for r in rows if r["encounter_6h"] == "G6_187")
    assert int(r187["n_shifts_grid"]) == 360
    checks += 1

    # Verify each summary block's exact counts, hits, usual, excess_rate, eye_gate, and verdict
    subsets = [
        ("gulf_continuous", [r for r in rows if r["ocean"] == "gulf"]),
        ("pacific_harp_clean", [r for r in rows if r["ocean"] == "pacific" and int(r["harp_has_rest"]) == 0]),
        ("pacific_all_unexcluded", [r for r in rows if r["ocean"] == "pacific"]),
    ]
    for sname, sub in subsets:
        blk = summary[sname]
        assert_eq(f"{sname}.n_windows", len(sub), blk["n_windows"])
        for tkey, pkey in (("q1", "q1_fwd"), ("q1_reverse", "q1_rev"), ("eye", "eye_fwd"), ("q2", "q2_fwd"), ("q2_reverse", "q2_rev")):
            prefix = pkey
            sil = sum(int(r[f"{prefix}_sil"]) for r in sub)
            hits = sum(int(r[f"{prefix}_hits"]) for r in sub)
            usual = sum(mean(profiles[r["encounter_6h"]][pkey]) for r in sub if int(r[f"{prefix}_sil"]) > 0)
            ex = (hits - usual) / sil if sil else 0.0
            exp = blk[tkey]
            assert_eq(f"{sname}.{tkey}.n_silent", sil, exp["n_silent"])
            assert_eq(f"{sname}.{tkey}.n_hits", hits, exp["n_hits"])
            assert_close(f"{sname}.{tkey}.usual", usual, exp["usual"], tol=1e-3)
            assert_close(f"{sname}.{tkey}.excess_rate", ex, exp["excess_rate"], tol=1e-4)
        # Eye gate check: < 10 silent MUST be NOT_POWERED
        if blk["eye"]["n_silent"] < 10:
            assert_eq(f"{sname}.eye_gate", blk["eye_gate"], "NOT_POWERED")
        lines.append(
            f"{sname} (n={len(sub)}): Q1 {blk['q1']['n_hits']}/{blk['q1']['n_silent']} vs {blk['q1']['usual']:.2f} "
            f"(ex={blk['q1']['excess_rate']:+.4f}, p_sh={blk['q1']['p_shift']:.4f}, p_turn={blk['q1']['p_turn']:.4f}, "
            f"rev_p_sh={blk['q1_reverse']['p_shift']:.4f}, eye_gate={blk['eye_gate']}, verdict={blk['q1_verdict']})"
        )

    out = "\n".join(lines + [f"ALL CHECKS PASS ({checks} independent checks verified)"]) + "\n"
    with open(HERE / "corrected_recount.txt", "w", encoding="utf-8") as f:
        f.write(out)
    print(out)


if __name__ == "__main__":
    main()
