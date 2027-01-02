"""After the second score, asked for by @crimeacs in review: how much hangs on the days and on the long types 6i to 10i?

Usage: python3 -I experiments/two-forms-apart/caribbean_days.py S28V.xlsx DominicaCodas.csv        Uses caribbean.py."""
import importlib.util
import pathlib
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("caribbean", pathlib.Path(__file__).with_name("caribbean.py"))
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)

m = C.table(*sys.argv[1:3])
kinds, code, rec, by_day = C.index(m)
pace = np.array([np.median(m.pace.values[code == i]) for i in range(len(kinds))])
long = np.array([k.endswith("i") for k in kinds])
pairs = list(C.all_k(code, rec, by_day, kinds))
inside, between = (np.full((len(by_day), len(pairs)), np.nan) for _ in range(2))
for d, idx in enumerate(by_day):
    t = np.zeros((rec[idx].max() + 1, len(kinds)))
    np.add.at(t, (rec[idx], code[idx]), 1)
    for q, (x, y) in enumerate(pairs):
        u = t[:, [x, y]]
        if u.sum(0).min() < 3:
            continue
        u = u[u.sum(1) >= 3]
        if len(u) < 2 or u.sum(0).min() == 0:
            continue
        a, b = u.sum(0)
        n = u.sum(1)
        unlike, every = (u[:, 0] * u[:, 1]).sum(), (n * (n - 1) / 2).sum()
        inside[d, q], between[d, q] = unlike / every, (a * b - unlike) / ((a + b) * (a + b - 1) / 2 - every)
x, y = np.array(pairs).T
gap, family = abs(pace[x] - pace[y]), long[x] & long[y]
rng = np.random.default_rng(20261229)


def link(days, use, least=1, p=pace):
    w = ~np.isnan(inside[days])
    ok = use & (w.sum(0) >= least)
    k = 1 - np.nansum(inside[days], 0)[ok] / np.nansum(between[days], 0)[ok]
    return C.corr(abs(p[x] - p[y])[ok], k)


every, yes = np.arange(len(by_day)), np.ones(len(pairs), bool)
real = link(every, yes)
print(f"{len(pairs)} pairs, {family.sum()} of them inside 6i to 10i, {len(by_day)} days; link {real:+.3f}, without the {family.sum()} pairs {link(every, ~family):+.3f}")
null = []
for _ in range(10000):
    p = pace.copy()
    for g in (long, ~long):
        p[g] = rng.permutation(p[g])
    null.append(link(every, yes, 1, p))
null = np.array(null)
print(f"paces dealt anew only among 6i to 10i and only among the other types: chance middle {np.median(null):+.2f}, p {(1 + (null >= real - 1e-12).sum()) / 10001:.3f}")
k = 1 - np.nansum(inside, 0) / np.nansum(between, 0)
r = np.corrcoef([C.ranks(v) for v in (gap, k, family.astype(float))])
print(f"rank correlation with being a pair of 6i to 10i held fixed {(r[0, 1] - r[0, 2] * r[1, 2]) / np.sqrt((1 - r[0, 2] ** 2) * (1 - r[1, 2] ** 2)):+.2f}")
draws = rng.integers(len(by_day), size=(4000, len(by_day)))
for name, use in (("all pairs", yes), (f"without the {family.sum()} pairs", ~family)):
    for least in (1, 5):
        v = np.array([link(d, use, least) for d in draws])
        print(f"days drawn anew, {name}, pairs with {least} drawn days or more: {np.quantile(v, .025):+.2f} to {np.quantile(v, .975):+.2f}, middle {np.median(v):+.2f}")
one = [link(np.delete(every, d), yes) for d in every]
print(f"without any one day {min(one):+.2f} to {max(one):+.2f}")
