"""Post hoc after the second independent review (2026-12-22) of heard-coda surfacing.

Written after the frozen result and after P1-P6. It reuses the frozen scorer's
point builder and model (heard_coda_surfacing.py, imported unchanged) and leaves
its output unchanged. Nothing here changes the verdict.

R1. Contrast by date: cue-negative (H=0) points on each scored date, the mean
    gain of the other seven dates in the primary folds, the mean over dates with
    at least five cue-negative points, and 2014-04-16 under causal coverage (P4).
R2. Planted cue (rough power check): replace H by a synthetic flag drawn for each
    point given its outcome only, with the observed prevalence (796/997) and a
    fixed odds ratio for surfacing. Same leave-one-date-out score and scored-date
    rule; 1,000 runs per odds ratio, seed 20261222 + 8. The rotation p is not
    computed for planted runs.

    python3 -I experiments/heard_coda_surfacing_review2.py --retag RETAG.csv --tags S06_DIR [--runs 1000]
"""
import argparse
import importlib.util
import math
from pathlib import Path

import numpy as np


def scorer():
    p = Path(__file__).resolve().with_name("heard_coda_surfacing.py")
    spec = importlib.util.spec_from_file_location("heard_coda_surfacing", p)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


def points(h, retag, tagdir, extend=0.0):
    codas = h.load_retag(retag)
    pts = []
    for tag in sorted(h.DATE):
        c = codas.get(tag, [])
        if sum(x[1] == 0 for x in c) == 0 or sum(x[1] == 1 for x in c) == 0:
            continue
        rec = h.load_prh(tagdir, tag)
        if rec is None:
            continue
        pts += h.build_points(tag, c, rec, extend=extend)[0]
    return pts


def planted_rates(prev, base, odds):
    """P(S=1 | y=0), P(S=1 | y=1) with the given marginal prevalence and odds ratio."""
    lo, hi = 1e-9, 1 - 1e-9
    for _ in range(200):
        q0 = (lo + hi) / 2
        q1 = odds * q0 / (1 - q0 + odds * q0)
        if base * q1 + (1 - base) * q0 > prev:
            hi = q0
        else:
            lo = q0
    return q0, q1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--retag", required=True)
    ap.add_argument("--tags", required=True)
    ap.add_argument("--runs", type=int, default=1000)
    a = ap.parse_args()
    h = scorer()

    pts = points(h, a.retag, a.tags)
    res = h.lodo(pts, "H")
    sc = h.scored(res)
    G, npos, nd = h.summary(res)
    print(f"## Guard: frozen primary\npoints {len(pts)} cue+ {sum(p['H'] for p in pts)} "
          f"surfacing {sum(p['y'] for p in pts)}; gain {G:+.6f} ({npos}/{nd})")

    print("\n## R1 (post hoc, second review): contrast by scored date, primary folds")
    neg_total = sum(1 - p["H"] for p in pts)
    gain = {d: v["bb"] - v["bc"] for d, v in sc.items()}
    neg = {d: v["n"] - v["cue"] for d, v in sc.items()}
    for d in sc:
        print(f"{d}: n={sc[d]['n']} H=0 {neg[d]} gain {gain[d]:+.6f}")
    low = [d for d in sc if neg[d] <= 2]
    print(f"dates with <=2 cue-negative points: {', '.join(low)}; they hold {sum(neg[d] for d in low)} of "
          f"{neg_total} cue-negative points and {len(low)}/{len(sc)} of the equal-date weight")
    rest = [d for d in sc if d != "2014-04-16"]
    print(f"other {len(rest)} dates, same folds (2014-04-16 kept in training): mean {np.mean([gain[d] for d in rest]):+.6f}, "
          f"positive {sum(gain[d] > 0 for d in rest)}/{len(rest)}")
    five = [d for d in sc if neg[d] >= 5]
    print(f"dates with >=5 cue-negative points ({len(five)}): mean {np.mean([gain[d] for d in five]):+.6f}, "
          f"positive {sum(gain[d] > 0 for d in five)}/{len(five)}")
    cp = points(h, a.retag, a.tags, extend=h.BOUT_GAP)
    r4 = h.scored(h.lodo(cp, "H"))
    v = r4["2014-04-16"]
    print(f"P4 causal coverage, 2014-04-16: n={v['n']} H=0 {v['n'] - v['cue']} gain {v['bb'] - v['bc']:+.6f}")

    print("\n## R2 (post hoc, second review): planted cue with the observed prevalence")
    y = np.array([p["y"] for p in pts])
    prev, base = float(np.mean([p["H"] for p in pts])), float(y.mean())
    rng = np.random.default_rng(h.SEED + 8)
    print(f"prevalence {prev:.3f}, surfacing base rate {base:.3f}, runs {a.runs} per odds ratio, seed {h.SEED + 8}")
    for odds in (1.0, 2.0, 4.0):
        q0, q1 = planted_rates(prev, base, odds)
        gs, wins = [], []
        for _ in range(a.runs):
            s = np.where(y == 1, rng.random(len(y)) < q1, rng.random(len(y)) < q0).astype(int)
            for p, x in zip(pts, s):
                p["S"] = int(x)
            g, pn, n = h.summary(h.lodo(pts, "S"))
            gs.append(g)
            wins.append(g >= 0.002 and pn >= math.ceil(2 * n / 3))
        gs = np.array(gs)
        print(f"odds ratio {odds:g} (P(S=1|y=0) {q0:.3f}, P(S=1|y=1) {q1:.3f}): mean gain {gs.mean():+.6f}, "
              f"median {np.median(gs):+.6f}; gain >= +0.002 in {int((gs >= 0.002).sum())}/{len(gs)}; "
              f"also positive on >= 2/3 of dates in {int(sum(wins))}/{len(gs)}")


if __name__ == "__main__":
    main()
