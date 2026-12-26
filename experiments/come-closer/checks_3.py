"""Chosen after the third score. checks_3.py DIR clall.txt. Why would near companions feed less beside each other? Counts and rates only."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import feed_near as f  # noqa: E402

c, e = f.c, f.e
z, flat, old, marks = c.load(Path(sys.argv[1]))
clicks = e.cs.read(Path(sys.argv[2]))
rng = np.random.default_rng(3)
N = 2999


def centred(r):
    r = r.copy()
    for k in range(3):
        r[r[:, 0] == k, 6] -= r[r[:, 0] == k, 6].mean()
    return r


def test(name, fed, grid, limit=None, change=None, **kw):
    j = e.index(grid)
    r = centred(f.rows(z, flat, j, fed, **kw))
    r = r if change is None else change(r)
    f.line("   " + name, r, fed, c.turned(fed, z, j, rng, N))
    return r


fed = f.feeding(clicks)
print("Distance against the pair's own usual throughout. The last figures of each row are the ones asked about.")
print("1. plotted marks in place of pauses, 11:15 to 15:30")
test("marks", marks, c.mc.CLOCK)
test("pauses, same hours", f.feeding(clicks, c.mc.CLOCK), c.mc.CLOCK)
print("2. other limits for feeding")
for s in (5, 12, 20):
    test(f"{s} s of pause", f.feeding(clicks, limit=(s, s, s)), f.GRID)
print("3. minutes since the feeding whale went deep, and their product with distance, held as well")
j = e.index(f.GRID)
down = c.at(z, j) >= c.DEEP
since = np.zeros(down.shape)
for m in range(1, down.shape[1]):
    since[:, m] = np.where(down[:, m], since[:, m - 1] + 1, 0)
plain = f.design


def held(r):
    a = since[r[:, 1].astype(int), r[:, 3].astype(int)] / 10
    b = r[:, 7] / 10
    return np.c_[plain(r), a, a ** 2, a * r[:, 6], b * r[:, 6], r[:, 5] * r[:, 6]]


f.design = held
test("held", fed, f.GRID)
f.design = plain
print("4. clicks on both tags dropped from both lists before looking for pauses")
clean = dict(clicks)
tags = e.cs.DEPTH["sw02_254"][0]
for a in tags:
    t = np.unique(clicks[a][0]) + tags[a]
    drop = np.unique(np.concatenate([e.cs.shared(t, np.unique(clicks[b][0]) + tags[b]) for b in tags if b != a]))
    keep = ~np.isin(t, drop)
    clean[a] = (t[keep] - tags[a], None)
    print(f"   {a}: {len(drop)} clicks dropped")
test("dropped", f.feeding(clean), f.GRID)
print("5. the same minute, and how often companions feed by distance")
r = test("same minute", fed, f.GRID, ahead=1, lead=-1)
q = f.rows(z, flat, j, fed, 1, -1)
on = c.cues(q, fed) > 0
for lo, hi in ((0, 500), (500, 1000), (1000, 1500), (1500, 9999)):
    k = (1000 * 2 ** q[:, 6] >= lo) & (1000 * 2 ** q[:, 6] < hi)
    print(f"   {lo} to {hi} m: {q[k & on, 4].mean():.0%} of {(k & on).sum()} minutes beside feeding, {q[k & ~on, 4].mean():.0%} of {(k & ~on).sum()} others")
print("6. each halving of distance, without each hour of the day in turn")
r = centred(f.rows(z, flat, j, fed))
hour = f.GRID[r[:, 3].astype(int)] // 3600
print("   " + ", ".join(f"{h}h {f.fit(r[hour != h], c.cues(r[hour != h], fed))[1][0]:+.3f}" for h in sorted(set(hour))))
print("7. the link in the plotted marks: before, after, and without each whale")
j = e.index(c.mc.CLOCK)
for name, kw in (("next 3 min", {}), ("same minute", dict(ahead=1, lead=-1)), ("three minutes before", dict(lead=-4)), ("next minute", dict(ahead=1)),
                 ("minutes 4 to 6", dict(lead=3)), ("next 6 min", dict(ahead=6))):
    test(name, marks, c.mc.CLOCK, **kw)
for w in range(3):
    test("without whale " + "ABC"[w], marks, c.mc.CLOCK, change=lambda r, w=w: r[(r[:, 1] != w) & (r[:, 2] != w)])
