#!/usr/bin/env python3
"""How often would the counts of plan.md say "held"? The known encounters are drawn again and again, and in a share of them the call is put at another moment, where nothing is known to happen.

    python3 power.py known [TRIES] > power.txt
"""
import sys
from multiprocessing import Pool
import numpy as np
from turn import EARLY, table

SHARES, SIZES = (1., .75, .5, .35, 0.), (60, 80, 100, 120, 150, 180)


def load(folder):
    """For every encounter the values of the four counts at the call (first) and at every other moment."""
    T = table(folder, "net"), table(folder, "net", "past_whole", "foretold"), table(folder, "others"), table(folder, "leave"); return [[(v, o, m) for v, o, m in (t[c] for t in T)] for c in T[0] if all(c in t for t in T)]


def chance(rows, g, n=2000):
    x = np.zeros(n); s = 0.
    for v, o in rows: b = np.r_[v, o]; x += b[g.integers(0, len(b), n)]; s += v
    return float((x >= s - 1e-9).mean())


def tries(a):
    folder, size, share, n, seed = a; E = load(folder); g = np.random.default_rng(seed); out = np.zeros(3)
    for _ in range(n):
        S = [E[i] for i in g.integers(0, len(E), size)]; Q = [[], [], [], [], []]
        for e in S:
            fake = g.random() >= share; at = g.choice([m for m in e[1][2] if m >= EARLY]) if fake else 0; pick = lambda k: e[k][1][list(e[k][2]).index(at)] if fake else e[k][0]
            for k in range(4): Q[k].append((pick(k), e[k][1]))
            Q[4].append((pick(3), e[3][1][e[3][2] < 0]))
        p = [chance(q, g) for q in Q]; out += [max(p[:2]) <= .01, max(p[:3]) <= .01, max(p[3:]) <= .025]
    return out / n


if __name__ == "__main__":
    folder, n = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 400; J = [(folder, a, b, n, i) for i, (a, b) in enumerate((a, b) for a in SIZES for b in SHARES)]
    with Pool(4) as p: R = dict(zip([j[1:3] for j in J], p.map(tries, J, chunksize=1)))
    for i, name in enumerate(("first question, counts 1 and 2", "counts 1, 2 and 3 (more than one whale)", "second question, both counts")):
        print(f"{name}: of 100 tries so many say 'held' ({n} tries each)\nencounters  " + "".join(f"{f'{s:.0%} of the calls':>20s}" for s in SHARES))
        for a in SIZES: print(f"{a:10d}  " + "".join(f"{100 * R[a, b][i]:20.0f}" for b in SHARES))
