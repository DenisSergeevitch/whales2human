"""Chosen after the second score. checks_2.py DIR clall.txt. Is a pause a fair stand-in for a mark? Counts and rates only."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import later as e  # noqa: E402

c = e.c
z, flat, old, marks = c.load(Path(sys.argv[1]))
clicks = e.cs.read(Path(sys.argv[2]))
rng = np.random.default_rng(2)
grid = np.arange(e.START, e.END, 60)
j = e.index(grid)
(s0, b0), (s1, b1) = e.pauses(clicks, c.mc.CLOCK), e.pauses(clicks, grid)
d0, d1 = c.at(z, old) >= c.DEEP, c.at(z, j) >= c.DEEP


def agree(x, w):
    a, y = x[w, d0[w]] > 0, marks[w, d0[w]] > 0
    return f"finds {a[y].mean():.0%} of marks, {a[~y].mean():.0%} of unmarked minutes"


print("1. agreement with the marks in deep minutes until 15:30")
long0, long1 = np.zeros_like(s0), np.zeros_like(s1)
for w in range(3):
    v, y = s0[w, d0[w]], marks[w, d0[w]] > 0
    cuts = np.arange(1, 40)
    best = max(cuts, key=lambda k: (v[y] >= k).mean() - (v[~y] >= k).mean())
    long0[w], long1[w] = s0[w] >= best, s1[w] >= best
    print(f"   whale {'ABC'[w]}: first pause (scored) {agree(e.first(b0), w)}; at least {best} s of pause {agree(long0, w)}")
q, r = c.rows(z, flat, old), c.rows(z, flat, j)
early = q[(q[:, 3] <= 139) & (q[:, 1] == 0)]
n0, n1 = c.turned(long0, z, old, rng, 9999), c.turned(long1, z, j, rng, 9999)
print("2. seconds of pause as the cue, where the lead was found")
c.line("   until 13:34, whale A", early, long0, n0)
c.line("   until 15:30, all whales", q, long0, n0)
print("3. the same cue in the evening")
c.line("   all whales", r, long1, n1)
c.line("   whale A", r[r[:, 1] == 0], long1, n1)
f1 = e.first(long1)
c.line("   first minute of each run, all whales", r, f1, c.turned(f1, z, j, rng, 4999))
m, o = c.design(r[r[:, 1] == 0]), r[r[:, 1] == 0]
x, xn = c.cues(o, long1), c.cues(o, n1)
ok = [v for v in np.arange(-.4, .4001, .01)
      if (1 + (abs(c.gain(o[:, 4] - v * x, xn, m)) >= abs(c.gain(o[:, 4] - v * x, x, m))).sum()) / 10000 > .05]
print(f"   whale A, not rejected at 5% two-sided: {min(ok):+.2f} to {max(ok):+.2f} m/s")
