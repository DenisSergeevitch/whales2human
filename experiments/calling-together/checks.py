"""Chosen after the score. checks.py S06 retag.csv. Counts only."""
import sys
from itertools import combinations
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import calling_together as m  # noqa: E402

folder, table = sys.argv[1:3]
depth, codas = m.load(folder, table, m.OLD)
rows = m.shared(depth, m.OLD)
y, day = np.array([r[4] < m.TOGETHER for r in rows]), np.array([r[0] for r in rows])
L = np.array([r[3] - r[2] for r in rows]) / 60
k = np.array([m.called(codas, r[1], r[2], r[3]) for r in rows])


def tail(p, n, seen, y):
    """chance of `seen` or more calling stays among the joint ones, given n calling stays in all"""
    def spread(q):
        d = np.array([1.])
        for x in q:
            d = np.convolve(d, [1 - x, x])
        return d
    a, b = spread(p[y]), spread(p[~y])
    w = np.array([a[i] * b[n - i] if 0 <= n - i < len(b) else 0 for i in range(len(a))])
    w /= w.sum()
    return w @ np.arange(len(a)), w[seen:].sum()


def rate(L, k):
    r = np.geomspace(1e-4, 10, 4000)
    p = -np.expm1(-np.outer(r, L))
    return r[np.argmax(np.where(k, np.log(p), -np.outer(r, L)).sum(1))]


r = rate(L, k)
print("1. codas falling evenly in time, one rate for all: joint stays with a coda, expected %.1f, seen %d, p %.3f" % (*[tail(-np.expm1(-r * L), k.sum(), 0, y)[0]], (k & y).sum(), tail(-np.expm1(-r * L), k.sum(), (k & y).sum(), y)[1]))
print("   if length did not matter: expected %.1f, p %.4f" % tail(np.full(len(L), k.mean()), k.sum(), (k & y).sum(), y))
q = np.isin(day, [d for d in set(day) if 0 < y[day == d].sum() < (day == d).sum()])
print(f"   dates with both kinds of ending: {len(set(day[q]))}, with {q.sum()} stays, joint {(y & q).sum()}")
for d in sorted(set(day)):
    i = day == d
    print(f"   {d}: joint {(k & y & i).sum()} of {(y & i).sum()} with a coda, apart {(k & ~y & i).sum()} of {(~y & i).sum()}")

print("2. codas from both tags pooled need both tags: joint departures by offset error on the new dates")
dn, cn = m.load(folder, table, m.NEW)
for d in m.NEW:
    A, B = ([x[1] for x in m.rests(d + s, *dn[d + s], m.NEW)] for s in "ab")
    near = lambda s: sum(np.abs(np.array(A) - b - s).min() < 60 for b in B)
    every = np.array([near(s) for s in range(-7200, 7201, 30)])
    print(f"   {d}: departures within 60 s at the clock used {near(0)}, an hour earlier {near(-3600)}, an hour later {near(3600)}, any offset within 2 h: mean {every.mean():.2f}, most {every.max()}")

print("3. listed codas on the new dates, whole records")
for d in m.NEW:
    print(f"   {d}: " + ", ".join(f"{t[-1]} {len(cn[t])} codas, {sum(((cn[t] >= a) & (cn[t] <= b)).any() for a, b in m.rests(t, *dn[t], m.NEW))} of {len(m.rests(t, *dn[t], m.NEW))} own rests hold one" for t in (d + "a", d + "b")))

print("4. definitions: together within, surface line -> joint with a coda, apart with a coda, equal time difference and p")
for line in (5., 10., 25.):
    m.SURFACE = line
    R = m.shared(depth, m.OLD)
    for near in (30., 60., 120.):
        yy, dd = np.array([r[4] < near for r in R]), np.array([r[0] for r in R])
        kk = np.array([m.called(codas, r[1], r[2], r[3]) for r in R])
        e = m.exact(m.matches(R, codas), yy, dd)
        print(f"   {line:4.0f} m, {near:4.0f} s: {(kk & yy).sum()} of {yy.sum()}, {(kk & ~yy).sum()} of {(~yy).sum()}, {e[0]:+.3f}, p {e[2]:.3f}")
