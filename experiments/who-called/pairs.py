#!/usr/bin/env python3
"""Two questions of @crimeacs in the review of #3137 and a third one like it, asked after the counts of plan.md, without a vote.

    python3 pairs.py every-case.csv clock-every-case.csv ../hawaii-codas.csv > pairs.txt

1. ONE PAIR, MANY CASES. Several new calls can be held against the same two earlier ones. How many pairs of earlier calls are there, and what is the score if each pair counts once?
2. BODY OR PLACE. If the sound told only the place, two whales far apart in direction should be easier to tell than two close together. The distance is how far the delay of the other whale's call lies from that of the new call.
3. A FEW BIG ENCOUNTERS. One encounter holds 82 of the 240 cases. What is the score if every encounter counts the same, whatever it holds?
The first range draws whole encounters by lot, 10,000 times, the second the pairs, both from the 2.5th to the 97.5th percentile.
"""
import csv, sys
from collections import Counter, defaultdict
import numpy as np

read = lambda f: list(csv.DictReader(open(f))); DRAWS = 10000
delay = {(r["encounter"], round(float(r["start"]), 4)): float(r["delay_ms"]) for r in read(sys.argv[3])}


def ranges(value, weight, group, seed=1):
    """share of right answers = sum of value over sum of weight, whole groups drawn by lot"""
    g, k = np.unique(group, return_inverse=True); v = np.bincount(k, value); w = np.bincount(k, weight); d = np.random.default_rng(seed).integers(0, len(g), (DRAWS, len(g))); s = v[d].sum(1) / w[d].sum(1); return np.percentile(s, (2.5, 97.5))


for name, path in (("Rules 1 to 3", sys.argv[1]), ("Rule 4", sys.argv[2])):
    R = [r for r in read(path) if r["right"]]; right = np.array([int(r["right"]) for r in R], float); enc = np.array([r["encounter"] for r in R]); pair = [(r["encounter"], r["own_call"], r["other_call"]) for r in R]; n = Counter(pair); many = [p for p in n if n[p] > 1]
    print(f"{name}: {len(R)} cases, right {right.sum():.0f} = {100 * right.mean():.0f} of 100\n\n1. ONE PAIR, MANY CASES\n   {len(n)} pairs of earlier calls. {len(many)} serve more than one case, the most {max(n.values())}. {sum(n[p] for p in many)} cases lie in such pairs")
    got = defaultdict(list); [got[p].append(x) for p, x in zip(pair, right)]; P = sorted(got); m = np.array([np.mean(got[p]) for p in P]); lo, hi = ranges(m, np.ones(len(P)), [p[0] for p in P]); a, b = ranges(m, np.ones(len(P)), np.arange(len(P)))
    print(f"   each pair counted once: {100 * m.mean():.0f} of 100, encounters drawn by lot {100 * lo:.0f} to {100 * hi:.0f}, pairs drawn by lot {100 * a:.0f} to {100 * b:.0f}")
    gap = np.array([abs(delay[r["encounter"], round(float(r["call"]), 4)] - delay[r["encounter"], round(float(r["other_call"]), 4)]) for r in R]); print("\n2. BODY OR PLACE")
    for lo, hi in ((1, 2), (2, 4), (4, 8), (8, 99)): q = (gap >= lo) & (gap < hi); print(f"   {f'{lo} to {hi} ms' if hi < 99 else 'over 8 ms'} between the two whales: right {right[q].sum():.0f} of {q.sum()} = {100 * right[q].mean():.0f} of 100")
    far = gap >= 4; e, k = np.unique(enc, return_inverse=True); T = [np.bincount(k, x) for x in (right * far, far * 1., right * ~far, ~far * 1.)]; d = np.random.default_rng(2).integers(0, len(e), (DRAWS, len(e)))
    with np.errstate(all="ignore"): s = T[0][d].sum(1) / T[1][d].sum(1) - T[2][d].sum(1) / T[3][d].sum(1)
    print(f"   4 ms or more, less the closer ones: {100 * (right[far].mean() - right[~far].mean()):+.0f} of 100, encounters drawn by lot {np.nanpercentile(100 * s, 2.5):+.0f} to {np.nanpercentile(100 * s, 97.5):+.0f}")
    print("\n3. EVERY ENCOUNTER COUNTS THE SAME\n   right: " + ", ".join(f"{int(right[k == i].sum())} of {int((k == i).sum())}" for i in range(len(e))))
    for least in (1, 3): i = [j for j in range(len(e)) if (k == j).sum() >= least]; m = np.array([right[k == j].mean() for j in i]); lo, hi = ranges(m, np.ones(len(m)), np.arange(len(m)), 3); print(f"   {'all' if least == 1 else 'those with 3 cases or more'}: {100 * m.mean():.0f} of 100, encounters drawn by lot {100 * lo:.0f} to {100 * hi:.0f}, {len(m)} encounters")
    print()
