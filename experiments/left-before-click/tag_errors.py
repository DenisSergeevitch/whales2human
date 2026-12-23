"""Chosen after the score and after #1514 and #1487: two errors of the tags. tag_errors.py clall.txt S06 s19a.csv   Counts only.

#1514: two tags on one whale can disagree by seconds. So one tag of each pair is moved by up to 10 s and the counts are taken again.
#1487: a tag at the surface misses most codas. So how many codas of one tag does the other list, by the other's own depth, and could the tags hear
in the last minute before the 23 departures?
"""
import csv
import sys
from collections import defaultdict
from itertools import permutations
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import left_before_click as m  # noqa: E402

clicks, tags, codas = m.cs.read(sys.argv[1]), m.pressure(Path(sys.argv[2])), defaultdict(list)
with open(sys.argv[3]) as f:
    for r in csv.DictReader(f):
        codas[r["Tag"][2:]].append(float(r["TsTo"]))
assert all(codas[t[5:]] for t in tags if t != "sw15_061c"), "no codas found for a tag"
dives = {t: m.departures(*v) for t, v in tags.items()}
until = {t: m.cs.SPAN.get((t[:8], 0, t), (0, np.inf))[1] for t in tags}


def cases(d, x, y, slip):
    """As in together.py: the gap to the companion's departure, with y's pressure `slip` seconds later. Also the first whale's departure."""
    g, (p, fs), out = m.cs.SHARED_CLICKS[d][0], tags[y], []
    dy, below = dives[y], np.flatnonzero(tags[y][0] > 50) / fs
    for leave in dives[x]:
        at = leave + g[x] - g[y] - slip
        k = np.searchsorted(dy, at)
        if not 0 <= at < len(p) / fs or k == len(dy) or leave > until[x] or dy[k] > until[y]:
            continue
        came = np.searchsorted(below, dy[k])
        if came and below[came - 1] <= at:
            out.append((dy[k] - at, leave))
    return out


print("one tag of each pair moved")
rows = [q for q in m.joint(clicks) if q[3] in tags]
for slip in (-10, -5, 0, 5, 10):
    early = sum(m.left(*tags[y], t1 - o) + o + slip < t0 for _, _, t0, y, o, t1, _, _ in rows)
    gaps = [q[0] for d in m.DATES for x, y in permutations(m.cs.SHARED_CLICKS[d][0], 2) for q in cases(d, x, y, slip if x < y else -slip)]
    print(f"  by {slip:+3d} s: gone before the first click {early} of {len(rows)}; companion leaves within 10 s {sum(g < 10 for g in gaps)}, within 60 s {sum(g < 60 for g in gaps)} of {len(gaps)}")

print("codas on one tag that the other lists within 1 s, by the depth of the other, while it is on a whale and its list runs")
bins, table = ((-5, .5), (.5, 2), (2, 5), (5, 50), (50, 3000)), defaultdict(lambda: [0, 0])
by = defaultdict(lambda: [0, 0, 0, 0])
for d in m.DATES:
    g = m.cs.SHARED_CLICKS[d][0]
    for x, y in permutations(g, 2):
        a, b = np.array(sorted(codas[x[5:]])), np.array(sorted(codas[y[5:]]))
        if not len(a) or not len(b):
            continue
        (p, fs), a = tags[y], a[a <= until[x]] + g[x] - g[y]
        wet = np.flatnonzero(p > 20) / fs
        a = a[(a >= max(wet[0], b[0])) & (a <= min(wet[-1], b[-1], until[y]))]
        for c in a:
            z = p[int(c * fs)]
            k = next(i for i, (lo, hi) in enumerate(bins) if lo <= z < hi)
            hit = np.abs(b - c).min() < 1
            table[k][0] += hit
            table[k][1] += 1
            if z < .5 or 5 <= z < 50:
                by[y][0 if z < .5 else 2] += hit
                by[y][1 if z < .5 else 3] += 1
for k, (lo, hi) in enumerate(bins):
    print(f"  {max(lo, 0):g} to {hi:g} m: {table[k][0]} of {table[k][1]}")
print("  by listening tag, above 0.5 m and at 5 to 50 m: " + ", ".join(f"{d} {a} of {b} and {c} of {e}" for d, (a, b, c, e) in sorted(by.items())))

heard = []
for d in m.DATES:
    g = m.cs.SHARED_CLICKS[d][0]
    for x, y in permutations(g, 2):
        for _, leave in cases(d, x, y, 0):
            for name, start in (("before", leave - 60), ("after", leave)):
                wet = np.zeros(60, bool)
                for t in (x, y):
                    if codas[t[5:]]:                                     # 061c has no list
                        p, fs = tags[t]
                        s = start + g[x] - g[t] + np.arange(60) + .5
                        wet |= p[np.clip((s * fs).astype(int), 0, len(p) - 1)] > 2
                heard.append((name, wet.mean()))
for name in ("before", "after"):
    h = np.array([v for n, v in heard if n == name])
    print(f"  the minute {name} the first whale leaves: a tag with a coda list is deeper than 2 m for a median {np.median(h):.0%} of it, never in {(h == 0).sum()} of {len(h)}")
