"""Planned checks that decide nothing. extra.py course|way gps.csv"""
import sys

import numpy as np

import company as c
from tracks import load, rows


def line(name, D, what, n=999):
    if len(D[1]) < 40 or len(np.unique(D[3])) < 2:
        print(f"  {name:44s} too few ({len(D[1])})")
        return
    real, null, p = c.test(D, np.random.default_rng(5), what == "way", n)
    _, by, w = c.gain(*D[:4], True)
    print(f"  {name:44s} {real:+.1%} of the error, by chance {null.mean():+.1%}, p {p:.3f}, weight {w[-1]:+.3f}, {len(D[1])} moments in {len(by)} encounters")


def main():
    what, path = sys.argv[1:3]
    T = load(path)
    R = rows(T)
    D = c.table(R, what)
    line("as planned", D, what)
    for e in np.unique(D[3]):
        k = D[3] != e
        line(f"without {e}", tuple(x[k] for x in D[:5]) + ([],), what)
    if what == "course":
        print("how far does it reach? the nearest companion in each ring")
        for lo, hi in ((0, 1), (1, 2), (2, 5), (5, 10), (10, 20), (20, 80), (80, 300)):
            line(f"{lo} to {hi} km", c.table(R, what, (lo, hi)), what)
        print("only the course of the day? the same companion's course 3 to 12 hours away instead")
        X, C, Y, E, B, W = D
        rng, real = np.random.default_rng(6), c.gain(X, C, Y, E)
        near = [min(((n["d"], a) for a, n in r["near"].items() if n["d"] < c.NEAR), default=None) for r in R if r["enc"]]
        who = [x[1] for x in near if x]
        V = {a: [(r["t"], r["own1"]) for r in R if r["b"] == a] for a in T}
        got, use = [], None
        for _ in range(200):
            Z, ok = C.copy(), np.zeros(len(C), bool)
            for i, (a, (_, t)) in enumerate(zip(who, W)):
                q = [v for s, v in V[a] if 3 * 3600 <= abs(s - t) <= 12 * 3600]
                if q:
                    Z[i], ok[i] = q[rng.integers(len(q))], True
            use = ok
            got.append(c.gain(X[ok], Z[ok], Y[ok], E[ok]))
        real = c.gain(X[use], C[use], Y[use], E[use])
        print(f"  its course now {real:+.1%}, at another time {np.mean(got):+.1%} (highest of 200 {max(got):+.1%}), {use.sum()} moments")
    for name, kw in (("fixes from 4 satellites", {"sats": 4}), ("fixes from 6 satellites", {"sats": 6})):
        line(name, c.table(rows(load(path, **kw)), what), what)
    for h in (.67, 2., 3.):
        line(f"the next {h} hours", c.table(rows(T, ahead=h), what), what)
    for b in (3, 12, 24):
        c.BLOCK = b * 3600
        line(f"blocks of {b} hours", c.table(R, what), what)


if __name__ == "__main__":
    main()
