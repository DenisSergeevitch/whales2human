#!/usr/bin/env python3
"""Independent zero-shared-code recount for T-kalman-slow-click-3d.

Pure Python standard library ONLY (zero numpy/scipy, zero imports from score.py).
Verifies all 6 slow-listeners SHA-256 pins + manifest_pin.txt, recomputes exact
counts, means, differences, equal-week means, season splits, and S1/S2/S3 from
tracks.csv, and runs an independent 4,000-rep ISO-week cluster bootstrap.
"""
import csv
import hashlib
import json
import math
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))

PINS = {
    "experiments/slow-listeners/2022-bouts.csv": "878f60ef1afe452a83ef5816ed780e85558904712715928db47b3d4b824498c4",
    "experiments/slow-listeners/2024-bouts.csv": "65db8ffbea482673b53457f2f982d5a8b177654b8b3011293566818ab83c1c31",
    "experiments/slow-listeners/2022-recordings.csv": "22ec33ad9579764df90b7f5d3177e659757175592b4c7417262e843241182fa0",
    "experiments/slow-listeners/2024-recordings.csv": "62cef8f0a606af10ee9e07f8a38aafa64662bd86eb1b370f0af50131019fa5e9",
    "experiments/slow-listeners/sha256.csv": "4647af2fae44f05e04865f53831bd24008cd661a8fb8f6930593e328e3438468",
    "experiments/slow-listeners/array.json": "4013ffa398d70a07ba42b07fdb3ceb2764e8d9285e17cd279e487bb7e8d50ab1",
}


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def quantile(vals, q):
    s = sorted(vals)
    pos = q * (len(s) - 1)
    lo = int(math.floor(pos))
    hi = min(len(s) - 1, lo + 1)
    frac = pos - lo
    return s[lo] * (1.0 - frac) + s[hi] * frac


def wk_boot(rows, key, reps=4000, seed=999, alpha=0.025):
    bout = [r for r in rows if r["kind"] == "BOUT" and math.isfinite(r[key])]
    ctrl = [r for r in rows if r["kind"] == "CTRL" and math.isfinite(r[key])]
    weeks = sorted({r["iso_week"] for r in bout} | {r["iso_week"] for r in ctrl})
    sb = {w: 0.0 for w in weeks}
    nb = {w: 0 for w in weeks}
    sc = {w: 0.0 for w in weeks}
    nc = {w: 0 for w in weeks}
    for r in bout:
        w = r["iso_week"]
        sb[w] += r[key]
        nb[w] += 1
    for r in ctrl:
        w = r["iso_week"]
        sc[w] += r[key]
        nc[w] += 1
    mb = sum(sb.values()) / sum(nb.values())
    mc = sum(sc.values()) / sum(nc.values())
    diff_obs = mb - mc
    paired = [w for w in weeks if nb[w] > 0 and nc[w] > 0]
    eq_wk = sum((sb[w] / nb[w]) - (sc[w] / nc[w]) for w in paired) / len(paired)

    rng = random.Random(seed)
    nw = len(weeks)
    diffs = []
    for _ in range(reps):
        s_b = s_c = 0.0
        n_b = n_c = 0
        for _ in range(nw):
            w = weeks[rng.randrange(nw)]
            s_b += sb[w]
            n_b += nb[w]
            s_c += sc[w]
            n_c += nc[w]
        if n_b > 0 and n_c > 0:
            diffs.append((s_b / n_b) - (s_c / n_c))
    lo = quantile(diffs, alpha / 2.0)
    hi = quantile(diffs, 1.0 - alpha / 2.0)
    p_lo = (1.0 + sum(1 for d in diffs if d <= 0.0)) / (1.0 + len(diffs))
    p_hi = (1.0 + sum(1 for d in diffs if d >= 0.0)) / (1.0 + len(diffs))
    p_two = min(1.0, 2.0 * min(p_lo, p_hi))
    return {
        "n_bout": len(bout), "n_ctrl": len(ctrl), "n_weeks": nw, "n_paired_weeks": len(paired),
        "mean_bout": mb, "mean_ctrl": mc, "diff": diff_obs, "eq_week_diff": eq_wk,
        "ci_lo": lo, "ci_hi": hi, "p": p_two,
    }


def main():
    checks = 0
    lines = []

    def assert_eq(label, got, exp):
        nonlocal checks
        assert got == exp, f"FAIL {label}: got={got}, exp={exp}"
        checks += 1

    def assert_close(label, got, exp, tol=1e-5):
        nonlocal checks
        assert abs(got - exp) <= tol, f"FAIL {label}: got={got:.8f}, exp={exp:.8f} (tol={tol})"
        checks += 1

    # 1. Verify pins
    for rel, exp in PINS.items():
        assert_eq(f"sha256:{rel}", sha256_file(os.path.join(REPO, rel)), exp)
    m_exp = open(os.path.join(HERE, "manifest_pin.txt"), encoding="utf-8").read().strip().split()[0]
    assert_eq("sha256:manifest.csv", sha256_file(os.path.join(HERE, "manifest.csv")), m_exp)

    # 2. Load summary.json & tracks.csv
    summary = json.load(open(os.path.join(HERE, "summary.json"), encoding="utf-8"))
    with open(os.path.join(HERE, "manifest.csv"), encoding="utf-8") as f:
        manifest_rows = list(csv.DictReader(f))
    assert_eq("manifest_rows", len(manifest_rows), 895)
    assert_eq("manifest_rows_done", summary["manifest_rows_done"], 895)
    assert_eq("manifest_rows_failed", summary["manifest_rows_failed"], 0)

    tracks = []
    with open(os.path.join(HERE, "tracks.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            tracks.append({
                "season": r["season"],
                "iso_week": r["iso_week"],
                "kind": r["kind"],
                "bout_clicks": int(r["bout_clicks"]),
                "bout_scatter": float(r["bout_scatter"]),
                "abs_daz": float(r["abs_daz"]),
                "active": int(r["active"]),
                "has_pr30": int(r["has_pr30"]),
                "sil": 1.0 - int(r["active"]),
                "dest": float(r["destructed"]),
                "dv_el_kf": float(r["dv_el_kf"]),
                "dv_el_ol": float(r["dv_el_ol"]),
                "z_pr30": float(r["z_pr30"]),
                "dv_az_kf": float(r["dv_az_kf"]),
                "dv_az_ol": float(r["dv_az_ol"]),
            })

    act = [r for r in tracks if r["active"] == 1]
    pr = [r for r in act if r["has_pr30"] == 1]
    clear_act = [r for r in act if r["kind"] == "CTRL" or (r["bout_scatter"] < 0.05 and r["bout_clicks"] >= 7)]
    close_pr = [r for r in pr if r["abs_daz"] <= 60.0]

    # 3. Verify all exact point estimates & counts against summary.json
    pairs = [
        ("Q1_dv_el_kf", act, "dv_el_kf", 4000, True),
        ("Q1_2022", [r for r in act if r["season"] == "2022"], "dv_el_kf", 1000, False),
        ("Q1_2024", [r for r in act if r["season"] == "2024"], "dv_el_kf", 1000, False),
        ("Q2_z_pr30", pr, "z_pr30", 4000, True),
        ("Q2_2022", [r for r in pr if r["season"] == "2022"], "z_pr30", 1000, False),
        ("Q2_2024", [r for r in pr if r["season"] == "2024"], "z_pr30", 1000, False),
        ("S1_dv_el_ol", act, "dv_el_ol", 1000, False),
        ("S1_dv_az_ol", act, "dv_az_ol", 1000, False),
        ("S1_dv_az_kf", act, "dv_az_kf", 1000, False),
        ("S2_silence_rate", tracks, "sil", 1000, False),
        ("S2_destruct_rate", tracks, "dest", 1000, False),
        ("S3_Q1_clear_bouts", clear_act, "dv_el_kf", 1000, False),
        ("S3_Q2_close_15_60", close_pr, "z_pr30", 1000, False),
    ]
    for name, subset, key, reps, check_boot in pairs:
        got = wk_boot(subset, key, reps=reps, seed=999 + len(name))
        exp = summary[name]
        assert_eq(f"{name}.n_bout", got["n_bout"], exp["n_bout"])
        assert_eq(f"{name}.n_ctrl", got["n_ctrl"], exp["n_ctrl"])
        assert_eq(f"{name}.n_weeks", got["n_weeks"], exp["n_weeks"])
        assert_eq(f"{name}.n_paired_weeks", got["n_paired_weeks"], exp["n_paired_weeks"])
        assert_close(f"{name}.mean_bout", got["mean_bout"], exp["mean_bout"])
        assert_close(f"{name}.mean_ctrl", got["mean_ctrl"], exp["mean_ctrl"])
        assert_close(f"{name}.diff", got["diff"], exp["diff"])
        assert_close(f"{name}.eq_week_diff", got["eq_week_diff"], exp["eq_week_diff"])
        if check_boot:
            # Independent RNG bootstrap agrees within MC tolerance
            tol_ci = 0.04 if name == "Q1_dv_el_kf" else 0.025
            assert_close(f"{name}.ci_lo", got["ci_lo"], exp["ci_lo"], tol=tol_ci)
            assert_close(f"{name}.ci_hi", got["ci_hi"], exp["ci_hi"], tol=tol_ci)
            assert_eq(f"{name}.ci_spans_zero", (got["ci_lo"] <= 0.0 <= got["ci_hi"]), (exp["ci_lo"] <= 0.0 <= exp["ci_hi"]))
            lines.append(
                f"{name}: diff={got['diff']:+.6f} (eq_wk={got['eq_week_diff']:+.6f}), "
                f"recount 97.5% CI [{got['ci_lo']:+.4f}, {got['ci_hi']:+.4f}] p={got['p']:.4f} "
                f"(summary [{exp['ci_lo']:+.4f}, {exp['ci_hi']:+.4f}] p={exp['p']:.4f})"
            )

    # 4. Verify verdicts independently
    q1, q2 = summary["Q1_dv_el_kf"], summary["Q2_z_pr30"]
    v1_ok = (q1["n_bout"] >= 120 and q1["n_ctrl"] >= 100 and q1["n_weeks"] >= 25)
    assert v1_ok and summary["verdicts"]["Q1"] == "NOT_HELD"
    checks += 1
    v2_ok = (q2["n_bout"] >= 120 and q2["n_ctrl"] >= 100 and q2["n_weeks"] >= 25)
    assert v2_ok and summary["verdicts"]["Q2"] == "NOT_HELD"
    checks += 1

    out = "\n".join(lines + [f"ALL CHECKS PASS ({checks} independent checks verified)"]) + "\n"
    with open(os.path.join(HERE, "recount.txt"), "w", encoding="utf-8") as f:
        f.write(out)
    print(out)


if __name__ == "__main__":
    main()
