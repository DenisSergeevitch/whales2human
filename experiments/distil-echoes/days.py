#!/usr/bin/env python3
"""How sure are the four results if few days carry them? Every interval once more by days of a recorder, and widened.

    python3 days.py pacific_pairs.csv gulf_pairs.csv [minutes.csv.gz whales.csv]

The rule is that of @cheack (#2716), as told by @abarsegov (#2969), in a program of our own. Drawing days again gives an interval that is too narrow where few days weigh much. So we make 4,000 worlds with our own days and weights and a known truth, of six kinds: the values of heavy days scatter as much as those of light ones, half as in between, or less, each with a bell or a lopsided shape. Both arms of the interval are multiplied by the smallest number that holds the truth in 95% of the worst kind.
Worth: the number of equal days that would weigh as much, the squared sum of the weights over the sum of their squares.
This is a look after the fact at job 1 (its plan draws recordings, here we draw days) and was written before anybody looked at the hours of jobs 2 to 4.
"""
import csv, sys
import numpy as np

WORLDS, DRAWS = 4000, 2000


def factor(w):
    w = np.asarray(w, float); g = np.random.default_rng(1); light = w.mean() / w; k = np.random.default_rng(2).multinomial(len(w), np.full(len(w), 1 / len(w)), size=DRAWS) * w; k = k / k.sum(1, keepdims=True); worst = 1.
    for lopsided in (0, 1):
        for own in (1., .5, 0.):
            e = g.normal(size=(WORLDS, len(w))); e = (g.exponential(size=e.shape) - 1) if lopsided else e; v = e * np.sqrt(own + (1 - own) * light / light.mean()); m = v @ w / w.sum(); lo, hi = np.percentile(v @ k.T, (2.5, 97.5), axis=1); worst = max(worst, float(np.quantile(np.where(m > 0, m / np.maximum(m - lo, 1e-12), m / np.minimum(m - hi, -1e-12)), .95)))
    return worst


def line(name, m, lo, hi, w, unit=100):
    f = factor(w); print(f"{name}: {unit * m:+.1f} ({unit * lo:+.1f} to {unit * hi:+.1f}), {len(w)} days worth {w.sum() ** 2 / (w ** 2).sum():.1f}, arms x {f:.2f}: {unit * (m - f * (m - lo)):+.1f} to {unit * (m + f * (hi - m)):+.1f}" if unit == 100 else f"{name}: {m:+.2f} ({lo:+.2f} to {hi:+.2f}), {len(w)} days worth {w.sum() ** 2 / (w ** 2).sum():.1f}, arms x {f:.2f}: {m - f * (m - lo):+.2f} to {m + f * (hi - m):+.2f}")


def mean(name, day, v):
    k, q = np.unique([str(d) for d in day], return_inverse=True); n = np.bincount(q).astype(float); h = np.bincount(q, np.asarray(v, float)); B = np.random.default_rng(0).integers(len(k), size=(10000, len(k))); b = h[B].sum(1) / n[B].sum(1); line(name, h.sum() / n.sum(), *np.quantile(b, (.025, .975)), n)


def date(f): return f.split(".")[0][-13:-7] if f.endswith(".x") else f[:8]          # PHR_B_13_200603_070000.x or 20180608_165911


if __name__ == "__main__":
    for name, f in (("JOB 1, Pacific, the test: of 100 overlapping pairs are one call heard twice", sys.argv[1]), ("JOB 1, Gulf, known before", sys.argv[2])): O = [r for r in csv.DictReader(open(f)) if r["kind"] != "row"]; mean(name, [(r["deployment"], date(r["file"])) for r in O], [r["kind"] == "copy" for r in O])
    if sys.argv[3:]:
        import judge
        M, V = [list(csv.DictReader(judge.text(f))) for f in sys.argv[3:5]]; day, A, _ = judge.twice(V); mean("RULE 1, right ground less echo left in", day, A["right"] - A["raw"]); mean("RULE 1, right ground less the echo of another whale", day, A["right"] - A["sham"]); mean("RULE 2, right ground less wrong ground", day, A["right"] - (A["sand"] + A["rock"]) / 2)
        X = judge.tones(M, 4, 2); c = judge.corr(X); w = np.unique([str(x[0]) for x in X], return_counts=True)[1].astype(float); line("RULE 3, distance against high tones", *c[:3], w, 1); q = judge.deep(M, shams=2); w = np.unique([str((k[0], k[1][:8])) for k in q["keys"]], return_counts=True)[1].astype(float); line("RULE 4, depth against the tones beyond the distance", q["own"], q["low"], q["high"], w, 1)
