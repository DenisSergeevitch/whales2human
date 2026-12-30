#!/usr/bin/env python3
"""Independent pure-stdlib sensitivity & limit audit for T-5054.

Addresses all three limits flagged in PR #5054 review while keeping frozen
Commit 1 files and frozen outputs (tracks.csv, summary.json, results.txt,
recount.txt) completely unchanged.

Usage:
    python3 -I experiments/kalman-slow-click-3d/audit_limits.py > experiments/kalman-slow-click-3d/audit_limits.txt
"""
import csv
import math
import os
import random
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))


def quantile(vals, q):
    s = sorted(vals)
    pos = q * (len(s) - 1)
    lo = int(math.floor(pos))
    hi = min(len(s) - 1, lo + 1)
    frac = pos - lo
    return s[lo] * (1.0 - frac) + s[hi] * frac


def wk_boot(rows, key, reps=4000, seed=5054, alpha=0.025):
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
    mb = sum(sb.values()) / sum(nb.values()) if bout else float("nan")
    mc = sum(sc.values()) / sum(nc.values()) if ctrl else float("nan")
    diff_obs = mb - mc
    paired = [w for w in weeks if nb[w] > 0 and nc[w] > 0]
    eq_wk = (
        sum((sb[w] / nb[w]) - (sc[w] / nc[w]) for w in paired) / len(paired)
        if paired
        else float("nan")
    )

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
    s22_b = [r[key] for r in bout if r["season"] == "2022"]
    s22_c = [r[key] for r in ctrl if r["season"] == "2022"]
    s24_b = [r[key] for r in bout if r["season"] == "2024"]
    s24_c = [r[key] for r in ctrl if r["season"] == "2024"]
    d22 = (sum(s22_b) / len(s22_b) - sum(s22_c) / len(s22_c)) if (s22_b and s22_c) else float("nan")
    d24 = (sum(s24_b) / len(s24_b) - sum(s24_c) / len(s24_c)) if (s24_b and s24_c) else float("nan")
    return {
        "n_bout": len(bout),
        "n_ctrl": len(ctrl),
        "n_weeks": nw,
        "mean_bout": mb,
        "mean_ctrl": mc,
        "diff": diff_obs,
        "eq_wk": eq_wk,
        "ci_lo": lo,
        "ci_hi": hi,
        "p": p_two,
        "d22": d22,
        "d24": d24,
    }


def paired_rec_boot(rows, key, reps=4000, seed=5054, alpha=0.025):
    by_b = defaultdict(list)
    by_c = defaultdict(list)
    rec_season = {}
    for r in rows:
        if not math.isfinite(r[key]):
            continue
        rec_season[r["recording"]] = r["season"]
        if r["kind"] == "BOUT":
            by_b[r["recording"]].append(r[key])
        else:
            by_c[r["recording"]].append(r[key])
    recs = sorted(set(by_b) & set(by_c))
    diffs_obs = [
        (sum(by_b[rc]) / len(by_b[rc])) - (sum(by_c[rc]) / len(by_c[rc]))
        for rc in recs
    ]
    mean_obs = sum(diffs_obs) / len(diffs_obs)
    d22 = [d for rc, d in zip(recs, diffs_obs) if rec_season[rc] == "2022"]
    d24 = [d for rc, d in zip(recs, diffs_obs) if rec_season[rc] == "2024"]

    rng = random.Random(seed)
    n = len(diffs_obs)
    boots = []
    for _ in range(reps):
        s = 0.0
        for _ in range(n):
            s += diffs_obs[rng.randrange(n)]
        boots.append(s / n)
    lo = quantile(boots, alpha / 2.0)
    hi = quantile(boots, 1.0 - alpha / 2.0)
    p_lo = (1.0 + sum(1 for d in boots if d <= 0.0)) / (1.0 + len(boots))
    p_hi = (1.0 + sum(1 for d in boots if d >= 0.0)) / (1.0 + len(boots))
    p_two = min(1.0, 2.0 * min(p_lo, p_hi))
    return {
        "n_recs": n,
        "mean": mean_obs,
        "ci_lo": lo,
        "ci_hi": hi,
        "p": p_two,
        "n22": len(d22),
        "m22": sum(d22) / len(d22) if d22 else float("nan"),
        "n24": len(d24),
        "m24": sum(d24) / len(d24) if d24 else float("nan"),
    }


def fmt(label, res):
    return (
        f"  {label:38s} nB={res['n_bout']:3d} nC={res['n_ctrl']:3d} wk={res['n_weeks']:2d} "
        f"BOUT={res['mean_bout']:+.4f} CTRL={res['mean_ctrl']:+.4f} "
        f"diff={res['diff']:+.4f} (eq_wk={res['eq_wk']:+.4f}) "
        f"97.5% CI [{res['ci_lo']:+.4f}, {res['ci_hi']:+.4f}] p={res['p']:.4f} "
        f"(2022={res['d22']:+.4f}, 2024={res['d24']:+.4f})"
    )


def main():
    bouts = defaultdict(list)
    for yr in ("2022", "2024"):
        p = os.path.join(REPO, f"experiments/slow-listeners/{yr}-bouts.csv")
        with open(p, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                bouts[r["recording"]].append(
                    (float(r["begin"]), float(r["end"]), float(r["bearing"]))
                )
    for rec in bouts:
        bouts[rec].sort()

    with open(os.path.join(HERE, "manifest.csv"), encoding="utf-8") as f:
        man = list(csv.DictReader(f))
    man_by_id = {m["row_id"]: m for m in man}
    man_line = {m["row_id"]: idx for idx, m in enumerate(man, 2)}
    man_by_rec = defaultdict(list)
    for m in man:
        man_by_rec[m["recording"]].append(m)

    tracks = []
    with open(os.path.join(HERE, "tracks.csv"), encoding="utf-8") as f:
        for idx, r in enumerate(csv.DictReader(f), 2):
            tracks.append({
                "line": idx,
                "row_id": r["row_id"],
                "season": r["season"],
                "recording": r["recording"],
                "iso_week": r["iso_week"],
                "kind": r["kind"],
                "t_anchor": float(r["t_anchor"]),
                "active": int(r["active"]),
                "has_pr30": int(r["has_pr30"]),
                "dv_el_kf": float(r["dv_el_kf"]),
                "z_pr30": float(r["z_pr30"]),
            })

    # --- LIMIT 1: Disjointness & skipped-bout spacing ---
    bad_onset = []
    bad_end = []
    bout_end_map = {}
    for m in man:
        if m["kind"] != "BOUT":
            continue
        t0 = float(m["t_anchor"])
        bs = bouts[m["recording"]]
        exact = [(b0, b1) for b0, b1, _ in bs if abs(b0 - t0) < 0.02]
        assert exact, f"Missing bout for {m['row_id']}"
        bout_end_map[m["row_id"]] = exact[0][1]

        prev_b = [(b0, b1) for b0, b1, _ in bs if b0 < t0 - 1e-6]
        if prev_b:
            last_b0 = max(b0 for b0, _ in prev_b)
            last_b1 = max(b1 for _, b1 in prev_b)
            if t0 - last_b0 < 90.0:
                bad_onset.append((man_line[m["row_id"]], m["row_id"], t0, last_b0, last_b1))
            if t0 - last_b1 < 90.0:
                bad_end.append((man_line[m["row_id"]], m["row_id"], t0, last_b0, last_b1))

    bad_onset_ids = {x[1] for x in bad_onset}
    bad_end_ids = {x[1] for x in bad_end}

    # Check exact control core vs full 125-s slice overlaps
    core_overlaps = 0
    slice_overlaps = []
    for rec, items in man_by_rec.items():
        bs_m = [m for m in items if m["kind"] == "BOUT"]
        cs_m = [m for m in items if m["kind"] == "CTRL"]
        for bm in bs_m:
            bs0 = float(bm["slice_start"])
            bs1 = bs0 + float(bm["slice_dur"])
            for cm in cs_m:
                tc = float(cm["t_anchor"])
                cs0 = float(cm["slice_start"])
                cs1 = cs0 + float(cm["slice_dur"])
                # build_manifest.py:137-142 checks [tc-60, tc+60] vs every bout [b0-5, b1+60]
                for b0, b1, _ in bouts[rec]:
                    if not (tc + 60.0 < b0 - 5.0 or tc - 60.0 > b1 + 60.0):
                        core_overlaps += 1
                ov = min(bs1, cs1) - max(bs0, cs0)
                if ov > 0.0:
                    slice_overlaps.append((man_line[bm["row_id"]], man_line[cm["row_id"]], bm["row_id"], cm["row_id"], ov))

    # Strict 125-s slice disjointness after enforcing >=90 s post-end silence on BOUTs
    retained_bouts_by_rec = defaultdict(list)
    for m in man:
        if m["kind"] == "BOUT" and m["row_id"] not in bad_end_ids:
            s0 = float(m["slice_start"])
            retained_bouts_by_rec[m["recording"]].append((s0, s0 + float(m["slice_dur"])))
    ov_ctrl_ids_strict = set()
    for m in man:
        if m["kind"] == "CTRL":
            c0 = float(m["slice_start"])
            c1 = c0 + float(m["slice_dur"])
            for b0, b1 in retained_bouts_by_rec[m["recording"]]:
                if min(b1, c1) - max(b0, c0) > 0.0:
                    ov_ctrl_ids_strict.add(m["row_id"])
                    break

    # Also check ALL-bout slice overlap (without changing BOUT set) for transparency
    ov_ctrl_all = {x[3] for x in slice_overlaps}

    # --- LIMIT 2: Retrospective caller_az & timing subset ---
    bouts_gt32 = [m["row_id"] for m in man if m["kind"] == "BOUT" and bout_end_map[m["row_id"]] > float(m["t_anchor"]) + 32.0]
    bouts_le32_ids = {m["row_id"] for m in man if m["kind"] == "BOUT" and bout_end_map[m["row_id"]] <= float(m["t_anchor"]) + 32.0}
    ctrls_before_ids = set()
    ctrls_after_ids = set()
    for m in man:
        if m["kind"] == "CTRL":
            tc = float(m["t_anchor"])
            first_b = min(float(x["t_anchor"]) for x in man_by_rec[m["recording"]] if x["kind"] == "BOUT")
            if tc < first_b:
                ctrls_before_ids.add(m["row_id"])
            else:
                ctrls_after_ids.add(m["row_id"])

    act = [r for r in tracks if r["active"] == 1]
    pr = [r for r in act if r["has_pr30"] == 1]

    print("=== T-5054 LIMIT & SENSITIVITY AUDIT (frozen tracks.csv unchanged) ===")
    print("\n--- LIMIT 1: Disjointness & skipped-bout spacing ---")
    print("What build_manifest.py:137-142 enforces:")
    print(f"  CTRL core [tc-60, tc+60] vs any bout [b0-5, b1+60] overlaps: {core_overlaps}")
    print(f"  Full 125-s fetched slice [t_anchor-60, t_anchor+65] BOUT-CTRL overlaps: {len(slice_overlaps)} pairs ({len(ov_ctrl_all)}/402 CTRL rows)")
    # Locate manifest 320 & 322 specifically
    ex320 = [x for x in slice_overlaps if x[0] == 320 and x[1] == 322]
    if ex320:
        l1, l2, id1, id2, ov = ex320[0]
        print(f"  Example manifest.csv:{l1} ({id1}) & :{l2} ({id2}) slice overlap: {ov:.2f} s")
    print(f"  NOTE: slice_start = t_anchor - 60.0, slice_dur = 125.0 -> slice covers [t_anchor-60, t_anchor+65].")

    print("\nSkipped-bout spacing violations (build_manifest.py:100-106 never updates last_t on skipped bouts):")
    print(f"  BOUTs < 90 s from every preceding bout onset: {len(bad_onset)}/493")
    for line_no, rid, t0, lb0, lb1 in bad_onset:
        t_lines = [r["line"] for r in tracks if r["row_id"] == rid]
        t_act = [r["line"] for r in act if r["row_id"] == rid]
        print(f"    manifest.csv:{line_no} {rid}: t0={t0:.2f}, prev_onset={lb0:.2f} (dt={t0-lb0:.2f} s), prev_end={lb1:.2f} (dt_end={t0-lb1:+.2f} s), tracks_lines={t_lines}, active_lines={t_act}")
    print(f"  BOUTs < 90 s of silence after preceding bout end: {len(bad_end)}/493")
    print(f"    Affected active tracks: Q1={sum(1 for r in act if r['row_id'] in bad_end_ids)}, Q2={sum(1 for r in pr if r['row_id'] in bad_end_ids)}")
    print(f"  CTRL rows whose 125-s slice overlaps a retained (>=90 s post-end) BOUT slice: {len(ov_ctrl_ids_strict)}/402")

    subsets = [
        ("Frozen baseline", lambda r: True),
        ("1a: >=90 s from preceding onset", lambda r: r["row_id"] not in bad_onset_ids),
        ("1b: >=90 s silence after last end", lambda r: r["row_id"] not in bad_end_ids),
        ("1c: 1b + disjoint 125-s slices", lambda r: r["row_id"] not in bad_end_ids and r["row_id"] not in ov_ctrl_ids_strict),
    ]
    print("\nRecounts for Q1 (dv_el_kf, deg/min) [4,000 ISO-week bootstrap resamples, 97.5% Bonf. CI]:")
    for lbl, pred in subsets:
        print(fmt(lbl, wk_boot([r for r in act if pred(r)], "dv_el_kf", seed=50541)))
    print("\nRecounts for Q2 (z_pr30, signed) [4,000 ISO-week bootstrap resamples, 97.5% Bonf. CI]:")
    for lbl, pred in subsets:
        print(fmt(lbl, wk_boot([r for r in pr if pred(r)], "z_pr30", seed=50542)))

    print("\n--- LIMIT 2: Retrospective caller_az & track survival ---")
    print(f"  BOUTs with last slow-click mark > t_anchor + 32 s: {len(bouts_gt32)}/493 (<= +32 s: {len(bouts_le32_ids)}/493)")
    print(f"  CTRLs preceding their reference bout (first elig bout): {len(ctrls_before_ids)}/402 (following: {len(ctrls_after_ids)}/402)")
    t2_pred = lambda r: (r["row_id"] in bouts_le32_ids) if r["kind"] == "BOUT" else (r["row_id"] in ctrls_after_ids)
    print(fmt("2a: Q1 (bouts<=+32s, ctrls after ref)", wk_boot([r for r in act if t2_pred(r)], "dv_el_kf", seed=50543)))
    print(fmt("2b: Q2 (bouts<=+32s, ctrls after ref)", wk_boot([r for r in pr if t2_pred(r)], "z_pr30", seed=50544)))

    print("\n--- LIMIT 3: Equal-weighted paired-recording sensitivity ---")
    p_q1 = paired_rec_boot(act, "dv_el_kf", seed=50545)
    p_q2 = paired_rec_boot(pr, "z_pr30", seed=50546)
    print(
        f"  Q1 paired active recs={p_q1['n_recs']}: eq-weighted diff={p_q1['mean']:+.4f} deg/min "
        f"97.5% CI [{p_q1['ci_lo']:+.4f}, {p_q1['ci_hi']:+.4f}] p={p_q1['p']:.4f} "
        f"(2022: n={p_q1['n22']} {p_q1['m22']:+.4f}, 2024: n={p_q1['n24']} {p_q1['m24']:+.4f})"
    )
    print(
        f"  Q2 paired prompt recs={p_q2['n_recs']}: eq-weighted diff={p_q2['mean']:+.4f} "
        f"97.5% CI [{p_q2['ci_lo']:+.4f}, {p_q2['ci_hi']:+.4f}] p={p_q2['p']:.4f} "
        f"(2022: n={p_q2['n22']} {p_q2['m22']:+.4f}, 2024: n={p_q2['n24']} {p_q2['m24']:+.4f})"
    )


if __name__ == "__main__":
    main()
