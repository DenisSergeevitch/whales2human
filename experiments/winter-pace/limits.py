"""Checks chosen after the score, no vote. How far does the winter answer depend on the method?

  python3 limits.py

Uses second.py, which another agent of the same model wrote from the text of plan.md before it read winter.py.
"""
import collections

import numpy as np

import second as M

CLEAN, CLEAR = "clean-trains.csv.gz", "clear-trains.csv.gz"


def show(label, r):
    print(f"  {label}: {M.pct(*r)}")


def within(d, seed):
    """Raw pace by day less evening, compared only inside one week of a deployment. Weeks with both sides count."""
    y, day, eve, wk, ok, sol = M.prep(d)
    use = day | eve
    g = np.unique(wk[use], return_inverse=True)[1]
    x, v, n = day[use].astype(float), d["p"][use], np.bincount(g)
    x, v = x - (np.bincount(g, x) / n)[g], v - (np.bincount(g, v) / n)[g]
    a, b = np.bincount(g, x * x), np.bincount(g, x * v)
    i = np.random.default_rng(seed).integers(0, len(a), (4000, len(a)))
    return (b.sum() / a.sum(), b[i].sum(1) / a[i].sum(1)), int((a > 1e-9).sum())


print("Raw pace, compared only within a week")
got = []
for seed, season in enumerate(("winter", "summer")):
    r, n = within(M.load(CLEAN, season), seed)
    got.append(r)
    show(f"{season}, {n} weeks with both", r)
show("winter less summer", (got[0][0] - got[1][0], got[0][1] - got[1][1]))

d = M.load(CLEAN)
y, day, eve, wk, ok, sol = M.prep(d)
print("Longer blocks in place of weeks")
for days in (14, 28):
    for start in (0, days // 2):
        block = np.array([f"{a}:{int((h + 24 * start) // (24 * days))}" for a, h in zip(d["dep"], d["h"])])
        show(f"{days} days, start moved by {start}", M.boot(y, day, eve, block))

print("Pulse spacing less its usual value, by day less evening")
for season in ("winter", "summer"):
    e = M.load(CLEAR, season)
    q = M.prep(e)
    show(season, M.boot(M.less(e, e["s"]), q[1], q[2], q[3]))

print("Spread of the pace less its usual value, logarithm:", " ".join(
    f"{t[:5]} {np.nanstd(M.prep(M.load(t))[0]):.3f}" for t in (CLEAN, CLEAR)))

print("Power with the real hours, the sign of each week turned at random, 500 runs")
dummy = ((sol >= 6) & (sol < 15)).astype(float)
rest = y - np.where(day, y[day].mean(), np.where(eve, y[eve].mean(), 0))
use = day | eve
w = np.unique(wk[use], return_inverse=True)[1]
m, a, b = w.max() + 1, day[use], eve[use]
na, nb = np.bincount(w, a, m), np.bincount(w, b, m)
for planted in (0, 3, 5, 7, 10):
    for label, shape in (("after the usual pace is taken off, as in power.txt", dummy), ("in the raw pace", M.less(d, dummy))):
        rng, out = np.random.default_rng(5), collections.Counter()
        for _ in range(500):
            v = rest[use] * rng.choice([-1, 1], m)[w] + np.log(1 - planted / 100) * shape[use]
            sa, sb = np.bincount(w, v * a, m), np.bincount(w, v * b, m)
            i = rng.integers(0, m, (500, m))
            lo, hi = np.percentile(sa[i].sum(1) / na[i].sum(1) - sb[i].sum(1) / nb[i].sum(1), [2.5, 97.5])
            out["holds" if hi < 0 else "the opposite" if lo > 0 else "not there at the size of summer" if lo > np.log(0.9) else "not clear"] += 1
        print(f"  {planted}% {label}:", ", ".join(f"{k} {n / 5:.0f}%" for k, n in sorted(out.items())))
