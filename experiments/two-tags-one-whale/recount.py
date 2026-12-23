"""Second calculation of the two medians, sharing no code with same_whale.py. recount.py DIR

Plain loops over the minutes. The clock of 248 is found again: each tag's start by laying its minutes on its own click depths,
and the shift between the tags from the clicks both list. Prints medians and counts only.
"""
import bisect
import statistics as st
import sys
from collections import Counter

import rdata

folder = sys.argv[1]
table = rdata.read_rda(folder + "/Supplementary_data.Rdata")["mtab"]
rows = {}
for tag, when, depth in zip(table["ind"], table["datetime"], table["depth_first"]):
    rows.setdefault(str(tag), []).append((float(when), float(depth)))
rows = {k: sorted(v) for k, v in rows.items() if k[5:] in ("248a", "248b", "250a", "250b")}
click = {"sw19_248a": [], "sw19_248b": []}
with open(folder + "/clall.txt") as f:
    next(f)
    for line in f:
        _, s, tag, z = line.split()
        tag = tag.strip('"')
        if tag in click:
            click[tag].append((float(s), float(z)))
for v in click.values():
    v.sort()


def leaving(v):
    """Walk through the minutes; at each arrival below 200 m go back to the last minute above 10 m."""
    out, last = [], None
    for i, (_, z) in enumerate(v):
        if z < 10:
            last = i
        elif z >= 200 and last is not None and last + 2 < len(v):
            (t1, z1), (t2, z2) = v[last + 1], v[last + 2]
            rate = (z2 - z1) / 60
            if .5 <= rate <= 3:
                out.append(t1 - (z1 - 10) / rate)
            last = None
    return out


def depth_at(v, s):
    i = bisect.bisect(v, (s,))
    if 0 < i < len(v) and v[i][0] - v[i - 1][0] < 2:
        (s0, z0), (s1, z1) = v[i - 1], v[i]
        return z0 + (z1 - z0) * (s - s0) / (s1 - s0) if s1 > s0 else z0
    return None


def origin(tag):
    """UTC second of the tag's zero, by halving steps around the best whole-record fit."""
    v, m = click[tag], [r for r in rows[tag] if r[1] > 100][::3]
    centre, step = rows[tag][0][0] - 3600, 20.
    grid = [centre + step * k for k in range(-400, 401)]
    while True:
        best = []
        for o in grid:
            miss = [abs(d - r[1]) for r in m if (d := depth_at(v, r[0] - o)) is not None]
            best.append((st.median(miss) if len(miss) > 15 else 9e9, o))
        centre = min(best)[1]
        if step < .01:
            return centre
        step /= 4
        grid = [centre + step * k for k in range(-12, 13)]


def shift():
    """248a minus 248b on their own clocks: the commonest difference within 6 s of the field log's 6,586 s, near two hours into a."""
    b = [s for s, _ in click["sw19_248b"]]
    count = Counter()
    for s, _ in click["sw19_248a"]:
        if 5400 < s < 9000:
            for u in b[bisect.bisect(b, s - 6592):bisect.bisect(b, s - 6580)]:
                count[round((s - u) / .005)] += 1
    return count.most_common(1)[0][0] * .005


def pairs(a, b):
    return [min((y - x for y in b), key=abs) for x in a if min(abs(y - x) for y in b) < 90]


stamp = shift() - (origin("sw19_248b") - origin("sw19_248a"))
one = pairs(leaving(rows["sw19_248a"]), [t + stamp for t in leaving(rows["sw19_248b"])])
two = pairs(leaving(rows["sw19_250a"]), leaving(rows["sw19_250b"]))
print(f"stamps of 248b off by {stamp:+.2f} s")
print(f"248, without its first three departures: {len(one) - 3}, median {st.median(one[3:]):+.2f} s")
print(f"250: {len(two)}, median {st.median(two):+.2f} s, {sum(x > 0 for x in two)} with b later")
