"""What could the second program have seen? Asked for in review, written after the score.

Usage: python3 -I experiments/dialect-map/check_power.py S02.csv   (NumPy, pandas; about a minute)
The far-half against near-half rank test of check.py for the choice of types. The positions of sites are dealt
out anew, so nothing true is left. Then the difference of a pair grows by a planted share of the mean difference
from 500 to 10,000 km, on the scale of score.py.
"""
import importlib.util
import pathlib
import sys

import numpy as np
from scipy.stats import rankdata

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
rng = np.random.default_rng(4)
sites, pairs = s.read(sys.argv[1])
far = s.km(sites)
clan = np.array([x["clan"] for x in sites])
p = pairs[pairs.groupby("clan").i.transform("size") >= 4]
groups = [(q.i.values, q.j.values, q.choice.values) for _, q in p.groupby("clan")]
members = [np.flatnonzero(clan == c) for c in np.unique(clan)]


def deal():
    where = np.arange(len(sites))
    for m in members:
        where[m] = rng.permutation(m)
    return where


def gap(ranks, where):
    out = 0
    for (i, j, _), r in zip(groups, ranks):
        d = far[where[i], where[j]]
        half = d > np.median(d)
        out += len(r) * (r[half].mean() - r[~half].mean())
    return out / sum(len(r) for r in ranks)


print("sites", len(sites), "by clan", {str(c): int((clan == c).sum()) for c in np.unique(clan)}, "| pairs", len(p))
used = pairs[pairs.groupby("clan").i.transform("size") >= 2]
for name in ("choice", "form"):
    u = pairs[pairs[name].notna()]
    print(f"clans with two usable pairs or more, {name}:", sorted(c for c, k in u.groupby("clan").size().items() if k >= 2))
mean = p.choice.mean()
for size in (0, .05, .1, .2, .3):
    hits = 0
    for _ in range(400):
        home = deal()
        ranks = []
        for i, j, y in groups:
            x = np.log(far[home[i], home[j]] + 100) / s.FAR
            ranks.append(rankdata(y + size * mean * x) / len(y))
        null = np.array([gap(ranks, deal()) for _ in range(200)])
        hits += abs(gap(ranks, home) - null.mean()) > np.quantile(np.abs(null - null.mean()), .95)
    print(f"choice rises by {100 * size:.0f}% from 500 to 10,000 km: found at p < .05 in {hits / 400:.2f}", flush=True)
