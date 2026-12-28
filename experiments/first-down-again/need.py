"""How many new dates would settle it? Whole dates are drawn again from the ten, B is made to go 14% of the way. need.py clall.txt"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

import again as g


def one(a):
    T, n, share, seed = a
    y, X, P, W = T
    rng, hit, m = np.random.default_rng(seed), [], []
    date = np.array([w[0][:8] for w in W])
    names = np.unique(date)
    for _ in range(6):
        Y, XX, C, WW, true = [], [], [], [], []
        for k, d in enumerate(rng.choice(names, n)):
            for i in np.flatnonzero(date == d):
                c = P[i][rng.integers(1, len(P[i]))]
                Y.append(y[i] + share * (c - y[i])); XX.append(X[i]); C.append(P[i]); WW.append((W[i][0] + str(k), W[i][1] + str(k))); true.append(c)
        hit.append(g.test((np.array(Y), np.array(XX), C, WW), rng, 199, np.array(true))[2] <= .05)
        m.append(len(Y))
    return n, np.mean(hit), np.mean(m)


if __name__ == "__main__":
    T = g.rows(g.cs.read(sys.argv[1]))
    with ProcessPoolExecutor(3) as ex:
        f = list(ex.map(one, [(T, n, .14, 100 * n + j) for n in (10, 20, 40, 60) for j in range(30)]))
    for n in (10, 20, 40, 60):
        print(f"{n} dates like these, about {np.mean([m for k, _, m in f if k == n]):.0f} hunts: a pull of 14% is found in {np.mean([h for k, h, _ in f if k == n]):.0%} of 180 seas")
