"""Chosen after the score: how far apart the departures were, and what the rule for "together" does. checks.py S06 retag.csv"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import new_pair as n  # noqa: E402

m = n.m
depth, codas = n.new(sys.argv[1], sys.argv[2])
a, b = n.PAIR + "a", n.PAIR + "b"
s = {t: m.stays(t, *depth[t]) for t in depth}
print("dives below 200 m that follow a stay: " + ", ".join(f"{t[5:]} {len(v)}" for t, v in s.items()))
gap = np.array(sorted(abs(x[1] - y[1]) / 60 for x in s[a] for y in s[b] if min(x[1], y[1]) - max(x[0], y[0]) >= 60))
print(f"stays with both up: {len(gap)}; minutes between the two departures: least {gap.min():.1f}, median {np.median(gap):.1f}, most {gap.max():.1f}")
near = np.array([min(abs(x[1] - y[1]) for y in s[b]) for x in s[a]]) / 60
print(f"133a: {(near <= 1).sum()} of {len(near)} departures within 1 min of one by 133b, {(near <= 5).sum()} within 5 min")
for sec in (120, 300, 600):
    m.TOGETHER = sec
    r = m.shared(depth, together=sec)
    print(f"  together = within {sec // 60} min: {sum(x[4] for x in r)} of {len(r)} stays")
m.TOGETHER = 60.0
for level in (5, 25):
    print(f"  surface = above {level} m: {len(m.shared(depth, surface=level))} stays, {sum(x[4] for x in m.shared(depth, surface=level))} together")
for t in depth:
    w = codas[t][:, 0]
    d = np.array([x[1] for x in s[t]])
    before = sum(((w > x - 120) & (w <= x)).any() for x in d)
    after = sum(((w > x) & (w <= x + 120)).any() for x in d)
    print(f"  {t[5:]} alone, own codas list: {len(d)} departures, a coda in the 2 min before {before}, after {after}")
    p, fs = depth[t]
    i = np.round((w - m.PAIRS[n.PAIR][t[8]]) * fs).astype(int)
    print(f"    depth when a coda is listed: above 10 m {np.mean(p[i[i < len(p)]] < 10):.0%}, median {np.median(p[i[i < len(p)]]):.0f} m")
print("the departures within 1 min of each other that the rule leaves out:")
w = m.heard(codas, [a, b])
for x in s[a]:
    for y in s[b]:
        if abs(x[1] - y[1]) < 60:
            up, end = min(x[1], y[1]) - max(x[0], y[0]), min(x[1], y[1])
            print(f"  both up for {max(up, 0):.0f} s (the plan asks for 60); a coda in the 2 min before {bool(((w > end - 120) & (w <= end)).any())}, after {bool(((w > end) & (w <= end + 120)).any())}")
rng, luck, inside, hit = np.random.default_rng(20261222), 0.0, 0, 0
for t in depth:
    c = codas[t][:, 0]
    for x in s[t]:
        if c[0] - 600 <= x[1] <= c[-1] + 600:
            d = rng.uniform(c[0] - 600, c[-1] + 600, 20000)
            luck += np.mean(np.searchsorted(c, d + 120, "right") > np.searchsorted(c, d, "right"))
            inside += 1
            hit += bool(((c > x[1]) & (c <= x[1] + 120)).any())
print(f"single departures within the hours with listed codas: {inside}; a coda in the 2 min after {hit}, at random times {luck:.1f}")
