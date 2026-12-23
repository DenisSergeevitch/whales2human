"""Chosen after the score. checks.py D"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import range_and_step as r  # noqa: E402

clicks = r.m.read(sys.argv[1] + "/clall.txt")
when, away, deep, _ = r.ranges(clicks)
t, each = r.blocks(when, away)
far = np.median(each, 1)
a, b = r.depths(sys.argv[1])
step = r.in_step(t, a, b)
ok = np.isfinite(step)

every = np.array([r.score(c[ok], step[ok]) for c in each.T])
print(f"each clock line by itself: Spearman {every[:, 0].min():+.2f} to {every[:, 0].max():+.2f}, "
      f"{np.mean([r.verdict(*e) != 'no such link shown' for e in every]):.0%} of {len(every)} would pass")
for half in (900, 1200, 1500, 2700, 3600):
    r.HALF = half
    s = r.in_step(t, a, b)
    for name, use in (("the blocks of the score", ok & np.isfinite(s)), ("every block with that window", np.isfinite(s))):
        q, p = r.score(far[use], s[use])
        print(f"{2 * half // 60} minutes of depth instead of 60, {name} ({use.sum()}): Spearman {q:+.2f}, p {p:.3f}  -> {r.verdict(q, p)}")
r.HALF = 1800
quiet = ok & np.array([a[2][np.abs(a[0] - w) <= 1800].all() for w in t])
print(f"{quiet.sum()} blocks in the source's baseline only: Spearman {r.score(far[quiet], step[quiet])[0]:+.2f}, p {r.score(far[quiet], step[quiet])[1]:.3f}")
drop = [np.ptp(np.delete(each, k, 0), axis=0).min() for k in range(len(t))]
print(f"change of range that every clock line requires, without any one block: at least {min(drop):.0f} m")

print("in step more than two whales diving at unrelated times? The other whale's depth moved by 2 to 10 hours, wrapped round")
near = far <= np.median(far[ok])
span = max(a[0][0], b[0][0]), min(a[0][-1], b[0][-1])
clock = np.arange(span[0], span[1], 60)
za, zb = np.interp(clock, a[0], a[1]), np.interp(clock, b[0], b[1])


def level(zb, use):
    out = []
    for w in t[use]:
        k = np.abs(clock - w) <= 1800
        out.append(np.corrcoef(za[k], zb[k])[0, 1])
    return np.median(out)


shifts = [s for s in range(120, len(clock) - 120, 5)]
for name, use in (("nearer half", ok & near), ("farther half", ok & ~near), ("all", ok)):
    null = np.array([level(np.roll(zb, s), use) for s in shifts])
    print(f"  {name:12s} {far[use].min():.0f} to {far[use].max():.0f} m  median {level(zb, use):+.2f}, moved {np.median(null):+.2f}, "
          f"as high in {(null >= level(zb, use)).mean():.1%} of {len(shifts)}")
