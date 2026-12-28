"""Checks after the score of newcomer.py, they decide nothing.   python3 newcomer_after.py"""
import numpy as np

import lead as L
import newcomer as N


def rows(names, lags):
    """newcomer, recording, day, whales heard in it, and the two sums of each pair; and the chance index"""
    out, C = [], [N.cases(n) for n in names]
    rng = np.random.default_rng(0)
    chance = np.mean([n.sum() / m.sum() for _ in range(N.DRAWS) for n, m, _ in [N.index(C, lags, rng)]])
    for d, q in C:
        n, m, use = L.terms(d["z"], q, np.ones(len(q)), lags)
        many = np.array([(d["recording"] == r).sum() for r in d["recording"][q[use, 0]]])
        out += zip([f"{a} {b:.0f}" for a, b in zip(d["recording"][q[use, 0]], d["whale"][q[use, 0]])], d["recording"][q[use, 0]], d["station_day"][q[use, 0]], many, n, m)
    return out, chance


def weighted(label, R, chance, unit, floor=0.0):
    """The index with every unit (day, recording, newcomer) alike. Each unit counts by one, its two sums divided by its pairs"""
    k = np.unique([r[unit] for r in R], return_inverse=True)[1]
    c = np.bincount(k)[k]
    n, m, day = (np.array([r[i] for r in R]) for i in (4, 5, 2))
    v = L.judge(n / c, m / c, day)
    L.say(label, (v[0] - chance, [x - chance for x in v[1]], v[2], v[3] - chance, v[4]), len(R))


for head, names in (("test", L.SETS["test"]), ("development", L.SETS["development"]), ("both", [n for s in L.SETS.values() for n in s])):
    print(f"{head}, 1 to 3 minutes, less chance")
    R, chance = rows(names, L.BANDS["1 to 3 min"])
    n, m, day = (np.array([r[i] for r in R]) for i in (4, 5, 2))
    v = L.judge(n, m, day)
    L.say("every pair alike", (v[0] - chance, [x - chance for x in v[1]], v[2], v[3] - chance, v[4]), len(R))
    weighted("every newcomer alike", R, chance, 0)
    weighted("every recording alike", R, chance, 1)
    weighted("every day alike", R, chance, 2)
    for lo, hi in ((2, 2), (3, 4), (5, 99)):
        weighted(f"{lo} to {hi} whales, every recording alike" if hi < 99 else f"{lo} whales or more, every recording alike", [r for r in R if lo <= r[3] <= hi], chance, 1)
