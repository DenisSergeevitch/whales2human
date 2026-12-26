"""Harsher seas than the plan allowed, and how much more easily the arrays find fast whales. Chosen after the score.   python3 after.py"""
import sys
from multiprocessing import Pool

import numpy as np

import sea as S

BASE = dict(shared=0.9, lost=1.0, stray=0.5, slower=0.0, extra=0.1, fade=4.0)
CASES = [("base", {}), ("everything shared", dict(shared=1.0)), ("everything shared, for days", dict(shared=1.0, fade=48.0)), ("much slower whales", dict(slower=0.8)),
         ("half as many whales again, unfound or not", dict(extra=0.5)), ("twice the clicks missed", dict(lost=2.0)), ("three times the clicks missed", dict(lost=3.0)),
         ("all of it: shared for days, slower, extra 0.5, twice missed", dict(shared=1.0, fade=48.0, slower=0.8, extra=0.5, lost=2.0))]
PAIRS = 5


def one(a):
    k, n, g = a
    truth = []
    F, V = S.sea((300 + n, dict(BASE, **CASES[k][1], sign=g)), truth)
    y, v = np.array([w["y"] for w in truth]), np.zeros(len(truth), bool)
    for q in V:                                            # a whale is found if a track of its pace (10%) lies in its time
        i = [j for j, w in enumerate(truth) if w["site"] == q["site"] and w["first"] - 90 < q["first"] and w["last"] + 90 > q["last"] and abs(w["y"] - q["y"]) < 0.1 and not v[j]]
        if i:
            v[min(i, key=lambda j: abs(y[j] - q["y"]))] = True
    lo = y > np.median(y)
    R = S.real()
    return S.slope(V), S.likeness(V), np.mean(abs(np.log(S.looks(F, V) / S.looks(*R)))), v[~lo].mean(), v[lo].mean(), np.median(y[lo]) - np.median(y[~lo])


if __name__ == "__main__":
    F, W = S.real()
    v, d = S.slope(W, reps=S.REPS)
    print(f"The real slope is {v:+.2f}%. Its upper end reaches 0 when the seas make {np.percentile(d, 97.5):+.2f}% or more")
    with Pool(S.JOBS) as P:
        A = np.array(P.map(one, [(k, n, g) for k in range(len(CASES)) for n in range(PAIRS) for g in (1, -1)], chunksize=1)).reshape(len(CASES), PAIRS, 2, 6)
    for (name, _), a in zip(CASES, A):
        q, m = a[:, :, 0].mean(1), a.mean((0, 1))
        print(f"{name}: without a link {q.mean():+.2f}% ({q.std(ddof=1) / PAIRS ** 0.5:.2f}), distance {m[2]:.3f}, likeness {m[1]:+.2f}; found {m[3]:.0%} of the faster half and {m[4]:.0%} of the slower, {100 * np.log(m[3] / m[4]) / (100 * m[5]):.2f}% more for each 1% of pace", flush=True)
    print("Real slope, files or whales left out")
    n = np.array([w["file"]["n"] for w in W])
    for name, k in (("without files with one or two whales", n > 2), ("without files with 12 whales or more", n < 12)):
        u, d = S.slope([w for w, q in zip(W, k) if q], reps=S.REPS)
        print(f"   {name}: {u:+.1f}% ({np.percentile(d, 2.5):+.1f} to {np.percentile(d, 97.5):+.1f}), {k.sum()} whales")
