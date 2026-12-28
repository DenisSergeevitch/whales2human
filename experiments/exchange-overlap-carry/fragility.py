"""POST HOC, 26 December 2026, after the result and after a review. Not planned.

How firmly does the planned May 2018 score rest on single clips and on the way
the development rows were cleaned, and how often would the planned rule have
seen an effect of the development size? None of this decides anything.

usage: python3 -I fragility.py --data DIR --result result.json --out FILE
"""
import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score  # noqa: E402
import timing_split as ts  # noqa: E402

SIMS = 1000


def tag(row):
    return row["unit"][:6]


def later_twins(units):
    """Codas of a later-lettered tag whose click count and gaps (within 2 ms)
    match a coda of an earlier-lettered tag of the same date."""
    seen = {}
    for u in units:
        for c in units[u]:
            seen.setdefault((u[2:5], len(c["clicks"])), []).append(
                (u[:6], np.diff(c["clicks"]), c))
    out = set()
    for group in seen.values():
        for t, g, c in group:
            if any(t2 < t and np.all(np.abs(g2 - g) < 0.002) for t2, g2, _ in group):
                out.add(id(c))
    return out


def simulate(mod, may, scale):
    """Share of verdicts if the frozen full model were true in May.

    Outcomes are drawn one by one with the cues and features held at their
    observed values. The shuffle condition is left out, so HELD is an upper
    bound."""
    F, R = mod.mat(may, True), mod.mat(may, False)
    w = mod.wF.copy()
    w[-1] *= scale
    p = 1.0 / (1.0 + np.exp(-F @ w))
    units = np.array([r["unit"] for r in may])
    ids = sorted(set(units))
    inside = np.array([units == i for i in ids], float)
    n = inside.sum(1)
    first = np.array([r["group"] == "2018-05-20" for r in may])
    rng = np.random.default_rng(score.SEED)
    tally = dict(HELD=0, UNDECIDED=0, FAILED=0)
    for _ in range(SIMS):
        y = (rng.random(len(p)) < p).astype(float)
        d = score.ll(F, mod.wF, y) - score.ll(R, mod.wR, y)
        pick = rng.integers(0, len(ids), (score.NBOOT, len(ids)))
        low, high = np.percentile((inside @ d)[pick].sum(1) / n[pick].sum(1), [2.5, 97.5])
        if d.mean() <= 0 or high < 0:
            tally["FAILED"] += 1
        elif low > 0 and d[first].mean() > 0 and d[~first].mean() > 0:
            tally["HELD"] += 1
        else:
            tally["UNDECIDED"] += 1
    return {k: v / SIMS for k, v in tally.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--result", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    sets = ts.load(a.data)
    rows = {k: ts.build(u, g) for k, (u, g) in sets.items()}
    dev, may = rows["dev"], rows["may"]
    mod = ts.Model(dev, ts.BASE)
    d = mod.gains(may)
    ref = json.load(open(a.result))["primary"]["may"]
    assert len(d) == ref["n"] and abs(d.mean() - ref["gain"]) < 1e-9
    units = np.array([r["unit"] for r in may])
    clips = {i: dict(n=int((units == i).sum()), gain=float(d[units == i].mean()),
                     gain_without=float(d[units != i].mean())) for i in sorted(set(units))}
    without = [c["gain_without"] for c in clips.values()]
    big = sorted((c["n"] for c in clips.values()), reverse=True)

    def fit_on(train, test=may):
        m = ts.Model(train, ts.BASE)
        g = m.gains(test)
        return dict(n_dev=len(train), n_may=len(test), cue_weight=float(m.wF[-1]),
                    may_gain=float(g.mean()),
                    may_ci_clips=ts.cluster_ci(g, [r["unit"] for r in test]))

    codas = {}
    for u, c in sets["dev"][0].items():
        codas[u[:6]] = codas.get(u[:6], 0) + len(c)
    main_tag = {}
    for t in sorted(codas):
        best = main_tag.get(t[2:5])
        if best is None or codas[t] > codas[best]:
            main_tag[t[2:5]] = t
    twins = later_twins(sets["dev"][0])
    wide = {k: ts.build(u, g, shared=0.005) for k, (u, g) in sets.items()}
    res = dict(
        note="POST HOC, after result.json and a review",
        clips=clips,
        clip_summary=dict(changes_in_largest=big[0], changes_in_two_largest=sum(big[:2]),
                          gain_without_one_min=min(without), gain_without_one_max=max(without),
                          clips_whose_removal_makes_gain_positive=sum(w > 0 for w in without),
                          clips=len(clips)),
        development_rows={
            "as_planned": fit_on(dev),
            "one_tag_per_date": fit_on([r for r in dev if main_tag[r["unit"][2:5]] == tag(r)]),
            "changes_with_a_twin_coda_dropped": fit_on(
                [r for r in dev if not any(id(c) in twins for c in r["pair"])]),
            "shared_click_screen_5_ms_development_only": fit_on(wide["dev"]),
            "shared_click_screen_5_ms_everywhere": fit_on(wide["dev"], wide["may"])},
        fit_without_one_date={
            g: fit_on([r for r in dev if r["group"] != g])
            for g in sorted(set(r["group"] for r in dev))},
        tags_kept_one_per_date=sorted(main_tag.values()),
        simulated_verdicts={
            "cue_weight_as_fitted": simulate(mod, may, 1.0),
            "no_cue_effect": simulate(mod, may, 0.0)})
    with open(a.out, "w") as f:
        json.dump(res, f, indent=1, sort_keys=True)
        f.write("\n")
    print(json.dumps(res["clip_summary"]))
    for k, r in list(res["development_rows"].items()) + [
            ("without " + g, r) for g, r in res["fit_without_one_date"].items()]:
        print("%-42s dev %d May %d weight %+.3f gain %+.4f"
              % (k, r["n_dev"], r["n_may"], r["cue_weight"], r["may_gain"]))
    print(json.dumps(res["simulated_verdicts"]))


if __name__ == "__main__":
    main()
