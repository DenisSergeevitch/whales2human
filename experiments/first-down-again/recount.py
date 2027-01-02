"""Second program, no shared code. recount.py clall.txt

|log depth of B's new hunt - log depth of A's present hunt| less the mean of the same with the hunts of A just before and after.
Below zero: nearer to where A is now. Hunts: usual clicks (more than 0.2 s apart), cut at silences of 480 s, 10 minutes or more, middle
click deeper than 200 m. Chance: signs dealt out by pair of whales."""
import csv
import itertools
import sys

import numpy as np

CLOCK = [{"sw14_119a": 0, "sw14_119b": 1870.17}, {"sw15_061b": 0, "sw15_061c": 3833.84},
         {"sw15_078a": 0, "sw15_078b": 1224.22, "sw15_078c": 2466.84}, {"sw15_090a": 0, "sw15_090b": 1449.72},
         {"sw15_091a": 0, "sw15_091b": 2011.47}, {"sw18_140a": 0, "sw18_140b": 2093.46}, {"sw21_215a": 0, "sw21_215b": 13570.05},
         {"sw02_254a": 40164, "sw02_254b": 37731, "sw02_254c": 38055}, {"pm10_222a": 44400, "pm10_222b": 45360},
         {"pm10_228a": 36960, "pm10_228b": 43560}]
rows = {}
with open(sys.argv[1]) as f:
    next(f)
    for line in f:
        _, t, tag, z = line.split()
        if z != "NA":
            rows.setdefault(tag.strip('"'), []).append((float(t), float(z)))


def hunts(k):
    a = np.array(sorted(rows[k]))
    if k == "sw15_078c":
        a = a[a[:, 0] < 16316]
    g = np.diff(a[:, 0])
    a = a[1:-1][(g[:-1] > .2) & (g[1:] > .2)]
    out = []
    for r in np.split(a, np.flatnonzero(np.diff(a[:, 0]) > 480) + 1):
        if len(r) > 50 and r[-1, 0] - r[0, 0] > 600 and np.median(r[:, 1]) > 200:
            out.append((r[0, 0], r[-1, 0], np.log(np.median(r[:, 1]))))
    return np.array(out)


rng = np.random.default_rng(8)
d, who = [], []
for n, g in enumerate(CLOCK):
    H = {k: hunts(k) + [g[k], g[k], 0] for k in g}
    for b, a in itertools.permutations(g, 2):
        for T, _, h in H[b]:
            i = np.searchsorted(H[a][:, 0], T) - 1
            if 0 < i < len(H[a]) - 1 and H[a][i, 0] + 360 <= T <= H[a][i, 1]:
                d.append(abs(h - H[a][i, 2]) - (abs(h - H[a][i - 1, 2]) + abs(h - H[a][i + 1, 2])) / 2)
                who.append(f"{n}{min(a, b)}{max(a, b)}")
d = np.array(d)
u, k = np.unique(who, return_inverse=True)
s = np.bincount(k, d)
null = rng.choice([-1, 1], (9999, len(u))) @ s / len(d)
print(f"{len(d)} hunts, {len(u)} pairs: nearer to A's present hunt than to those before and after by {-d.mean():+.4f} (log depth; chance to {np.percentile(null, 95):+.4f}), p {(1 + (null <= d.mean()).sum()) / 10000:.3f}; in {(d < 0).mean():.0%} of hunts")
