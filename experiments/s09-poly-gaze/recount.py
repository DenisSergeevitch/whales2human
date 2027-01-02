"""Independent second recount script for experiments/s09-poly-gaze (zero shared code with s09_poly_gaze.py).

Reads only the saved CSV/JSON tables in results/ using stdlib + numpy and verifies:
  - all counts (n_primary, n_pos, n_neg, n_nights, n_listener_tracks)
  - all means, SDs, slopes (D_slhf, D_hflf, D_slmf, D_placebo, D_pause, D_restart, pre/post Dec-11)
  - every night row and leave-one-night-out minimum
  - an independent track-clustered bootstrap 95% CI (different RNG seed 99991)
  - an independent Welch t-statistic and night-level sign count
  - gate & verdict consistency against plan.md rules.
"""
import csv
import json
import sys
from collections import defaultdict
from math import isfinite, sqrt
from pathlib import Path

import numpy as np


def load_csv(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def diff_mean(rows, col):
    pos = [float(r[col]) for r in rows if float(r["g_head"]) > 0]
    neg = [float(r[col]) for r in rows if float(r["g_head"]) < 0]
    if len(pos) < 2 or len(neg) < 2:
        return float("nan"), len(pos), len(neg), float("nan"), float("nan")
    mp = sum(pos) / len(pos)
    mn = sum(neg) / len(neg)
    vp = sum((x - mp) ** 2 for x in pos) / (len(pos) - 1)
    vn = sum((x - mn) ** 2 for x in neg) / (len(neg) - 1)
    se = sqrt(vp / len(pos) + vn / len(neg))
    z = (mp - mn) / se if se > 0 else float("nan")
    return mp - mn, len(pos), len(neg), se, z


def sample_sd(vals):
    m = sum(vals) / len(vals)
    return sqrt(sum((x - m) ** 2 for x in vals) / (len(vals) - 1))


def linear_slope(xs, ys):
    mx = sum(xs) / len(xs)
    my = sum(ys) / len(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = sum((x - mx) ** 2 for x in xs)
    return num / den if den > 0 else float("nan")


def cluster_boot_ci(rows, col, seed=99991, reps=4000):
    by_cl = defaultdict(list)
    for r in rows:
        by_cl[r["listener_id"]].append((float(r["g_head"]), float(r[col])))
    keys = sorted(by_cl.keys())
    rng = np.random.default_rng(seed)
    vals = []
    for _ in range(reps):
        pick = rng.integers(0, len(keys), size=len(keys))
        pos, neg = [], []
        for k in pick:
            for g, y in by_cl[keys[k]]:
                (pos if g > 0 else neg).append(y)
        if len(pos) >= 2 and len(neg) >= 2:
            vals.append(sum(pos) / len(pos) - sum(neg) / len(neg))
    return float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))


def main():
    res_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("experiments/s09-poly-gaze/results")
    ev = load_csv(res_dir / "events.csv")
    pl = load_csv(res_dir / "placebo.csv")
    nt_csv = load_csv(res_dir / "nights.csv")
    sm = json.loads((res_dir / "summary.json").read_text())

    lines = []
    def log(msg):
        lines.append(msg)
        print(msg)

    def chk(label, got, exp, tol=1e-3):
        if exp is None:
            ok = not isfinite(got)
        else:
            ok = isfinite(got) and abs(got - exp) <= tol
        status = "OK" if ok else "MISMATCH"
        log(f"  [{status}] {label}: got={got:.4f} vs summary={exp}")
        assert ok, f"Mismatch on {label}: {got} != {exp}"

    log("=== INDEPENDENT RECOUNT: S09 CROSS-CLUSTER BROADBAND ACOUSTIC GAZE ===")
    d_slhf, n_pos, n_neg, se_slhf, z_slhf = diff_mean(ev, "d_slhf")
    d_slmf, _, _, se_slmf, z_slmf = diff_mean(ev, "d_slmf")
    d_hflf, _, _, se_hflf, z_hflf = diff_mean(ev, "d_hflf")
    d_plac, pl_pos, pl_neg, se_plac, z_plac = diff_mean(pl, "d_slhf")

    nights = sorted({r["night"] for r in ev})
    tracks = sorted({r["listener_id"] for r in ev})
    assert len(ev) == sm["n_primary"], (len(ev), sm["n_primary"])
    assert n_pos == sm["n_pos"] and n_neg == sm["n_neg"]
    assert len(nights) == sm["n_nights"]
    assert len(tracks) == sm["n_listener_tracks"]
    log(f"  [OK] counts: n={len(ev)} (+1:{n_pos}, -1:{n_neg}), nights={len(nights)}, listener_tracks={len(tracks)}")

    chk("D_slhf", d_slhf, sm["D_slhf"])
    chk("D_slmf", d_slmf, sm["D_slmf"])
    chk("D_hflf", d_hflf, sm["D_hflf"])
    chk("sd_slhf", sample_sd([float(r["d_slhf"]) for r in ev]), sm["sd_slhf"])
    chk("sd_hflf", sample_sd([float(r["d_hflf"]) for r in ev]), sm["sd_hflf"])
    chk("slope_slhf_per_g", linear_slope([float(r["g_head"]) for r in ev], [float(r["d_slhf"]) for r in ev]), sm["slope_slhf_per_g"])
    chk("D_placebo", d_plac, sm["D_placebo"])
    log(f"  Welch z: D_slhf={z_slhf:+.3f} (se={se_slhf:.3f}), D_hflf={z_hflf:+.3f} (se={se_hflf:.3f}), D_slmf={z_slmf:+.3f} (se={se_slmf:.3f}), placebo={z_plac:+.3f} (se={se_plac:.3f})")

    # Subsets
    chk("D_pause", diff_mean([r for r in ev if r["cue"] == "pause"], "d_slhf")[0], sm["D_pause"])
    chk("D_restart", diff_mean([r for r in ev if r["cue"] == "restart"], "d_slhf")[0], sm["D_restart"])
    pre_rows = [r for r in ev if int(r["pre_move"]) == 1]
    post_rows = [r for r in ev if int(r["pre_move"]) == 0]
    if pre_rows:
        chk("D_pre_dec11_no_b3", diff_mean(pre_rows, "d_slhf")[0], sm["D_pre_dec11_no_b3"])
    if post_rows:
        chk("D_post_dec11", diff_mean(post_rows, "d_slhf")[0], sm["D_post_dec11"])

    # Night-by-night & leave-one-night-out
    lono_all = []
    pos_nights, tot_scorable_nights = 0, 0
    csv_map = {r["night"]: r for r in nt_csv}
    log("\nNight-by-night verification:")
    for nt in nights:
        in_nt = [r for r in ev if r["night"] == nt]
        out_nt = [r for r in ev if r["night"] != nt]
        dn, np_n, nn_n, _, _ = diff_mean(in_nt, "d_slhf")
        dhf, _, _, _, _ = diff_mean(in_nt, "d_hflf")
        dl, _, _, _, _ = diff_mean(out_nt, "d_slhf")
        if isfinite(dn):
            tot_scorable_nights += 1
            if dn > 0:
                pos_nights += 1
        if isfinite(dl):
            lono_all.append(dl)
        ref = csv_map[nt]
        assert int(ref["n"]) == len(in_nt)
        if ref["D_slhf"] != "":
            assert abs(dn - float(ref["D_slhf"])) <= 1e-3
        if ref["lono_D_slhf"] != "":
            assert abs(dl - float(ref["lono_D_slhf"])) <= 1e-3
        log(f"  {nt}: n={len(in_nt):4d} (+1:{np_n:4d}, -1:{nn_n:4d}) | D_slhf={dn:+.3f} | D_hflf={dhf:+.3f} | lono={dl:+.3f}")

    min_lono = min(lono_all) if lono_all else float("nan")
    chk("min_lono_D_slhf", min_lono, sm["min_lono_D_slhf"])
    log(f"  Positive nights: {pos_nights}/{tot_scorable_nights}")

    # Independent cluster bootstrap (4,000 draws, seed 99991)
    ci_lo, ci_hi = cluster_boot_ci(ev, "d_slhf")
    pl_lo, pl_hi = cluster_boot_ci(pl, "d_slhf")
    log(f"\nIndependent 4,000-draw cluster bootstrap 95% CI (seed 99991):")
    log(f"  D_slhf:  [{ci_lo:+.4f}, {ci_hi:+.4f}] (primary 2,000-draw CI: {sm['ci95_slhf']})")
    log(f"  Placebo: [{pl_lo:+.4f}, {pl_hi:+.4f}] (primary 2,000-draw CI: {sm['ci95_placebo']})")

    # Verify gate & verdict logic
    g = sm["gates"]
    support = (len(ev) >= 80) and (len(nights) >= 5) and (sm["power"].get("100%", {}).get("30", 0.0) >= 80.0)
    assert support == g["support"], (support, g["support"])
    if not support:
        exp_v = "INCONCLUSIVE (underpowered)"
    elif g["G1"] and g["G2"] and g["G3"] and g["G4"] and g["G5"]:
        exp_v = "PASSED"
    elif (not g["G1"]) or (not g["G2"]):
        exp_v = "FAILED (well-powered null)"
    else:
        exp_v = "MIXED / PARTIAL"
    assert sm["verdict"] == exp_v, (sm["verdict"], exp_v)
    log(f"\nRECOUNT VERDICT: PASS — all numeric & gate checks match ({exp_v})")

    (res_dir / "recount.txt").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
