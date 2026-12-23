"""Chosen after the score. checks.py DIR. Counts and rates only."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import come_closer as c  # noqa: E402

z, flat, j, marks = c.load(Path(sys.argv[1]))
rng = np.random.default_rng(1)
null = c.turned(marks, z, j, rng, 4999)
r = c.rows(z, flat, j)
m, x, xn = c.design(r), c.cues(r, marks), c.cues(r, null)
print("1. effects that the turned marks do not reject, two-sided 5%")
keep = []
for e in np.arange(-.2, .2001, .005):
    y = r[:, 4] - e * x
    keep += [e] if (1 + (abs(c.gain(y, xn, m)) >= abs(c.gain(y, x, m))).sum()) / 5000 > .05 else []
print(f"   {min(keep):+.3f} to {max(keep):+.3f} m/s")
mid = np.median(r[:, 3])
clock = lambda k: f"{int(c.mc.CLOCK[int(k)] // 3600)}:{int(c.mc.CLOCK[int(k)] // 60 % 60):02d}"
print("2. the first half ends at", clock(mid))
early, late = r[r[:, 3] <= mid], r[r[:, 3] > mid]
(g1, b1, *_), (g2, b2, *_) = c.score(early, marks, null), c.score(late, marks, null)
print(f"   first minus second half {g1 - g2:+.3f}, p either way {(1 + (abs(b1 - b2) >= abs(g1 - g2)).sum()) / 5000:.4f}")
q = c.rows(z, flat, j, wait=-c.AHEAD)
c.line("   first half, placebo before the mark", q[q[:, 3] <= mid], marks, null)
for w in range(3):
    c.line(f"   first half, marks of {'ABC'[w]}", early[early[:, 1] == w], marks, null)
print("3. the first half against the best of all thirds, halves and whales tried on turned marks")
parts = [early, late] + [r[r[:, 1] == w] for w in range(3)] + [r[(r[:, 1] != w) & (r[:, 2] != w)] for w in range(3)]
t = np.array([[(g - b.mean()) / b.std(), *((b - b.mean()) / b.std())] for g, b, *_ in (c.score(p, marks, null) for p in parts)])
print(f"   best of {len(parts)} parts, p closer {(1 + (t[:, 1:].max(0) >= t[:, 0].max()).sum()) / 5000:.4f}")
print("4. other limits")
for deep in (200, 400):
    s = c.rows(z, flat, j, deep=deep)
    c.line(f"   feeding whale at {deep} m or deeper", s, marks, c.turned(marks, z, j, rng, 4999, deep))
first = marks * (np.c_[np.zeros(3), marks[:, :-1]] == 0)
c.line("   only the first minute of each run of marks", r, first, c.turned(first, z, j, rng, 4999))
for shift in (-1, 1):
    moved = np.roll(marks, shift, axis=1)
    c.line(f"   marks moved by {shift:+d} min", r, moved, c.turned(moved, z, j, rng, 4999))
