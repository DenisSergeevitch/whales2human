"""Second look with own code, written after the score. Shares nothing with score.py. NumPy only.

  check.py DIR     DIR holds the two csv files of figshare 29329889
"""
import csv
import sys
from collections import defaultdict
from itertools import combinations

import numpy as np

rng = np.random.default_rng(2025)
folder = sys.argv[1]
session = {}
with open(folder + "/experimental_conditions.csv", encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        for name, phase in (("partname_pre", "before"), ("partname_exp", "together"), ("partname_post", "after")):
            session[r[name].strip()] = int(r["session"]), phase
birds = defaultdict(list)
with open(folder + "/labelled_vocalization_data.csv", encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        if r["type"] == "call":
            birds[(*session[r["part"].strip()], r["id"])].append((float(r["onset"]), float(r["offset"])))
birds = {k: np.array(sorted(v)) for k, v in birds.items() if len(v) > 9}
alone = [k for k in birds if k[1] != "together"]
met = [(a, b) for a, b in combinations([k for k in birds if k[1] == "together"], 2) if a[0] == b[0]]
apart = [(a, b) for a, b in combinations(alone, 2) if a[1] == b[1] and a[2] != b[2] and a[0] != b[0]]
used = {k for p in met for k in p}
others = [(a, b) for a, b in combinations(sorted(used), 2) if a[2] != b[2] and a[0] != b[0]]
print(f"lonely recordings {len(alone)}, real pairs {len(met)}, possible lonely pairs {len(apart)}, possible stranger pairs {len(others)}")


def after(x, y, lo, hi):
    """Calls of x whose end is followed by a start of y after lo to hi s."""
    e = x[:, 1]
    return (np.searchsorted(y[:, 0], e + hi) > np.searchsorted(y[:, 0], e + lo)).sum()


print("\nshare of calls that the other bird follows within a time after their end")
print("  s after the end     real   strangers   lonely")
bins = [(0, .1), (.1, .2), (.2, .3), (.3, .5), (.5, 1), (1, 2), (2, 5), (5, 10)]
for lo, hi in bins:
    row = []
    for ps in (met, others, apart):
        n = sum(len(birds[a]) + len(birds[b]) for a, b in ps)
        row.append(sum(after(birds[a], birds[b], lo, hi) + after(birds[b], birds[a], lo, hi) for a, b in ps) / n)
    print(f"  {lo:4.1f} to {hi:4.1f}   " + "  ".join(f"{x:8.2%}" for x in row))

print("\npairs in which the other bird follows within 0.5 s more often than at 5 to 60 s wrong clocks (5% level)")
for name, ps in (("real", met), ("strangers", others), ("lonely", apart)):
    hit = near = 0
    for a, b in ps:
        x, y = birds[a], birds[b]
        real = after(x, y, 0, .5) + after(y, x, 0, .5)
        null = [after(x + s, y, 0, .5) + after(y, x + s, 0, .5) for s in np.r_[-60:-4.9:1, 5:60.1:1]]
        hit += (1 + sum(n >= real for n in null)) / (1 + len(null)) <= .05
    print(f"  {name}: {hit} of {len(ps)} ({hit / len(ps):.0%})")


def changes(t, who, window):
    """Entries in rows of two callers that alternate, three or more, each within `window` of the last (the count of T-2381)."""
    t, who = t[np.argsort(t)], who[np.argsort(t)]
    total, run, last = 0, 1, t[0]
    for i in range(1, len(t)):
        if t[i] - last > window:
            total, run = total + run * (run > 2), 1
        elif who[i] != who[i - 1]:
            run += 1
        last = t[i]
    return total + run * (run > 2)


print("\nT-2381 with both callers moved anywhere, own code: pairs with p <= .05")
f = .202 / 2.428
for name, ps in (("real", met), ("strangers", others), ("lonely", apart)):
    ps = [ps[i] for i in rng.permutation(len(ps))[:300]]
    hit = 0
    for a, b in ps:
        x, y = birds[a][:, 0], birds[b][:, 0]
        who = np.r_[np.zeros(len(x)), np.ones(len(y))]
        real = changes(np.r_[x, y], who, 3 / f)
        null = [changes(np.r_[(x + rng.uniform(0, 900)) % 900, (y + rng.uniform(0, 900)) % 900], who, 3 / f) for _ in range(100)]
        hit += np.mean([n >= real for n in null]) <= .05
    print(f"  {name}: {hit} of {len(ps)} ({hit / len(ps):.0%})", flush=True)
