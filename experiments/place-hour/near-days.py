"""python3 near-days.py    whales of the same hour 3 to 15 days away in one season, asked by @solucas1 (#3007). After the score, no vote

Their first test (discoveries/accepted-again.md) asked this for 2019-2020 and stayed undecided. Here with the velocities of years.py, within 1.5 hours round the clock"""
import datetime
import importlib

import numpy as np

import years as Y

A = importlib.import_module("after-years")
D = A.D


def company(name, use):
    """two whales of one recording, whole encounters drawn, widened as everywhere here"""
    a, s = D.company(A.V)
    e = [k for k in np.unique(D.e[use]) if a[k] > 0]
    a, s = a[e], s[e]
    k = np.random.default_rng(20261226).integers(len(a), size=(Y.DRAWS, len(a)))
    v, (lo, hi), f = s.sum() / a.sum(), np.percentile(s[k].sum(1) / a[k].sum(1), [2.5, 97.5]), Y.widening(a)
    print(f"  {name:62s} {len(a):2d} encounters: {v:+.3f}, widened {v - f * (v - lo):+.3f} to {v + f * (hi - v):+.3f}")


if __name__ == "__main__":
    g, w = D.ways(A.V)
    day = np.array([datetime.date(int(r[1][:4]), int(r[1][4:6]), int(r[1][6:])).toordinal() for r in D.R])
    gap = abs(day[:, None] - day[None])
    near = (A.year[:, None] == A.year[None]) & (gap >= 3) & (gap <= 15) & (A.clock <= 1.5)
    other = D.e[:, None] != D.e[None]
    for name, use in (("all seasons", A.year >= 0), ("2019-2020", A.year == 2)):
        print(name)
        company("two whales of one recording", use)
        for more, K in (("", near), (", other encounters only", near & other)):
            K = K & use[:, None] & use[None]
            A.say("same hour, 3 to 15 days away" + more, K, g, w)
            m = np.bincount(D.e, (np.outer(w, w) * K).sum(0))
            print(f"    worth {m.sum() ** 2 / (m**2).sum():.1f} encounters of one size")
