"""Our own count of the finding of #1487 that this test rests on: which codas of one tag does the other tag list, by its depth?

deaf.py S06 retag.csv          Written from the page of #1487, without its programs. Added after the score.
"""
import csv
import sys
from itertools import permutations
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import leaving as v  # noqa: E402

ADD = {"sw14_119a": 0, "sw14_119b": 1870.17, "sw15_078a": 0, "sw15_078b": 1224.22, "sw15_078c": 2466.84,
       "sw15_090a": 0, "sw15_090b": 1449.72, "sw15_091a": 0, "sw15_091b": 2011.47, "sw16_133a": 0, "sw16_133b": 109.28}
SKIP = {"sw15_091a": (6432, 11.23)}
BANDS = [(-9, .5), (.5, 1), (1, 2), (2, 5), (5, 50), (50, 200), (200, 9999)]
tags = v.load(sys.argv[1], sys.argv[2])
calls, names = {t: [] for t in ADD}, {t[5:]: t for t in ADD}
with open(sys.argv[2], newline="", encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        t = names.get(r["Tag"][2:])
        if t:
            g = [float(r[f"ICI{i}"] or 0) for i in range(1, 41)]
            calls[t].append((float(r["TsTo"]), int(float(r["nClicks"])), sum(g), float(r["Focal"] or 0) == 1))


def common(tag, t):
    at, n = SKIP.get(tag, (np.inf, 0))
    return t + (n if t > at else 0) + ADD[tag]


def own(tag, t):
    t -= ADD[tag]
    at, n = SKIP.get(tag, (np.inf, 0))
    return t - n if t - n > at else t


count, by_pair = {b: [0, 0] for b in BANDS}, {}
for a, b in permutations(ADD, 2):
    if a[:8] != b[:8] or not calls[a] or not calls[b]:
        continue
    p, fs, _ = tags[a]
    mine = [(common(a, t), n) for t, n, _, _ in calls[a]]
    lo, hi = min(mine)[0], max(mine)[0]
    for t, n, long, _ in calls[b]:
        u = common(b, t)
        if lo <= u <= hi:
            i = int(own(a, u) * fs)
            z = p[max(i, 0):i + int(long * fs) + 1]
            if len(z):
                band = next(x for x in BANDS if x[0] <= z.min() < x[1])
                hit = any(abs(w - u) <= 1 and m == n for w, m in mine)
                count[band][0] += hit
                count[band][1] += 1
                if z.min() < .5 or 2 <= z.min() < 200:
                    k = by_pair.setdefault((a[2:], b[2:]), [0, 0, 0, 0])
                    k[0 if z.min() < .5 else 2] += hit
                    k[1 if z.min() < .5 else 3] += 1
print("codas on the second tag that the first tag lists too, by the shallowest depth of the first during the coda")
for (x, y), (h, n) in count.items():
    print(f"  {max(x, 0):g} to {y:g} m: {h} of {n}" + (f", {h / n:.0%}" if n else ""))
print("by ordered pair, listed at the surface (under 0.5 m) and at 2 to 200 m")
for (a, b), (h, n, k, m) in by_pair.items():
    print(f"  {a} hears {b}: {h} of {n}, {k} of {m}")
