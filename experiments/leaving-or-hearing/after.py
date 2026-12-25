"""Chosen after the score: what a second tag lists around a departure, by its own depth, and the old contrast once more. after.py S06 retag.csv"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import leaving as v  # noqa: E402

# Seconds to add to each tag's clock (T-1229, and shared codas for 133). 091a and 078c skip seconds (T-429).
ADD = {"sw14_119a": 0, "sw14_119b": 1870.17, "sw15_061b": 0, "sw15_078a": 0, "sw15_078b": 1224.22, "sw15_078c": 2466.84,
       "sw15_090a": 0, "sw15_090b": 1449.72, "sw15_091a": 0, "sw15_091b": 2011.47, "sw16_133a": 0, "sw16_133b": 109.28}
SKIP = {"sw15_091a": (6432, 11.23)}
tags = v.load(sys.argv[1], sys.argv[2])


def common(tag, t):
    at, n = SKIP.get(tag, (np.inf, 0))
    return np.asarray(t, float) + np.where(np.asarray(t) > at, n, 0) + ADD[tag]


def depth(tag, when):
    p, fs, _ = tags[tag]
    t = np.asarray(when) - ADD[tag]
    at, n = SKIP.get(tag, (np.inf, 0))
    i = np.round(np.where(t - n > at, t - n, t) * fs).astype(int)
    return np.where((i >= 0) & (i < len(p)), p[np.clip(i, 0, len(p) - 1)], np.nan)


print("departures of one whale while the second tag stays 2 to 200 m under water for the whole two minutes")
for name, lo, hi in (("before", -120, 0), ("after", 0, 120)):
    n = own = other = 0
    for a in tags:
        for start, _ in v.dives(*tags[a][:2]):
            t = float(common(a, start))
            for b in tags:
                if b != a and b[:8] == a[:8]:
                    z, w = depth(b, np.arange(t + lo, t + hi + 1)), common(b, tags[b][2][:, 0])
                    if np.isfinite(z).all() and z.min() >= 2 and z.max() <= 200 and w[0] - 600 <= t <= w[-1] + 600:
                        q = common(a, tags[a][2][:, 0])
                        n += 1
                        other += bool(((w > t + lo) & (w <= t + hi)).any())
                        own += bool(((q > t + lo) & (q <= t + hi)).any())
    print(f"  two minutes {name}: {n} cases, a coda on the second tag in {other}, on the tag of the whale that leaves in {own}")
print("the same tag, dives within the hours with listed codas: a coda in two minutes")
r = {k: [] for k in ("last at the surface before leaving", "first under water", "last under water", "first at the surface after coming up")}
for tag, (p, fs, c) in tags.items():
    for a, b in v.dives(p, fs):
        if a >= c[0, 0] - 600 and b <= c[-1, 0] + 600:
            for k, (x, y) in zip(r, ((a - 120, a), (a, a + 120), (b - 120, b), (b, b + 120))):
                r[k].append(bool(((c[:, 0] > x) & (c[:, 0] <= y)).any()))
for k, x in r.items():
    print(f"  {k}: {sum(x)} of {len(x)}")
rng, n = np.random.default_rng(20261222), 38
for x, y in ((.4, .2), (.4, .1), (.4, .05)):
    hit = [v.verdict(*v.count([("", a, b) for a, b in zip(rng.random(n) < x, rng.random(n) < y)])) == "tied to leaving" for _ in range(4000)]
    print(f"power at the share seen on the way down: {x:.0%} against {y:.0%} on the way up: {np.mean(hit):.0%}")
d, u = v.count(v.rows(tags))
half = 1.96 * np.sqrt(d + u - (d - u) ** 2 / n) / n
print(f"way down less way up: {(d - u) / n:+.0%} of dives, rough 95% range {(d - u) / n - half:+.0%} to {(d - u) / n + half:+.0%}, dives taken as independent")
k = [(a, b) for a, b in zip(r["first at the surface after coming up"], r["last at the surface before leaving"])]
a, b = sum(x and not y for x, y in k), sum(y and not x for x, y in k)
print(f"at the surface: only after coming up {a}, only before leaving {b}, two-sided p {v.sign(a, a + b):.4f}")
