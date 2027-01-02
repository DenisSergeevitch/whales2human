#!/usr/bin/env python3
"""How sure is the test? From the scatter of the known whales and the list of recordings that will be read.

    python3 power.py known_counted.csv known.csv hours.csv > power.txt

1. The scatter of the known whales is split into four parts: between places, between hydrophones at one place, between recordings of one hydrophone and between whales of one recording (greatest likelihood, normal).
2. As many recordings hold a whale that counts as among the known ones. Whales with that scatter are made for hours.csv, 400 times, and counted by rule 1 as in verdict.py. The same with half the scatter between places, with none, and with a scatter between hydrophones.
3. Rule 2: how often does the rank correlation pass, if the true worth of a site and the strength by the sonar agree so and so well?
"""
import csv, sys
from collections import Counter, defaultdict
import numpy as np
from scipy.optimize import minimize
import islands
from rules import chance, column, rest
from verdict import NEAR, NUMBERS, PLACE, RECORDINGS, SITES, load, orders

rng = np.random.default_rng(1)


def parts(R, y):
    """Scatter of places, hydrophones, recordings, whales."""
    K = [[tuple(r[k] for k in q) for r in R] for q in (("place",), ("place", "hydrophone"), ("recording",))]; Z = [np.array([[a == b for b in v] for a in v], float) for v in K]; n = len(y); one = np.ones(n)
    def far(x): L = np.linalg.cholesky(np.eye(n) * np.exp(2 * x[3]) + sum(np.exp(2 * x[i]) * Z[i] for i in range(3))); o, z = np.linalg.solve(L, one), np.linalg.solve(L, y); m = (o @ z) / (o @ o); return .5 * ((z - m * o) ** 2).sum() + np.log(np.diag(L)).sum() + .5 * np.log(o @ o)
    return np.exp(min((minimize(far, np.log(y.std() * np.array(a)), method="Nelder-Mead", options=dict(maxiter=4000, xatol=1e-3, fatol=1e-4)) for a in ((.5, .3, .5, .5), (.2, .5, .5, .5), (.6, .05, .4, .6))), key=lambda r: r.fun).x)


def make(S, U, share, whales):
    """One made-up test: the worth of each site (places of one site are alike), and the middle of the recordings of each hydrophone and of each site."""
    P = {p: rng.normal(0, S[0]) for p in sorted({NEAR.get(p, p) for p, _ in U})}; B, A = {}, defaultdict(list)
    for (p, h), n in U.items(): q = NEAR.get(p, p); w = rng.normal(0, S[1]); v = [P[q] + w + rng.normal(0, S[2]) + np.median(rng.normal(0, S[3], rng.choice(whales))) for _ in range(rng.binomial(n, share))]; B[p, h] = v; A[q] += v
    return P, {u: np.median(v) for u, v in B.items() if len(v) >= RECORDINGS}, {p: np.median(v) for p, v in A.items() if len(v) >= PLACE}


if __name__ == "__main__":
    R = load(sys.argv[1]); known = list(csv.DictReader(open(sys.argv[2]))); H = list(csv.DictReader(open(sys.argv[3]))); n = Counter(r["recording"] for r in R); share, whales = len(n) / len(known), list(n.values()); U = dict(sorted(Counter((r["place"], islands.RECORDERS[r["deployment"]]["hydrophone"]) for r in H).items()))
    print(f"known: {len(R)} whales that count in {len(n)} of {len(known)} recordings. To be read: {len(H)} recordings of {len(U)} hydrophones at {len({p for p, _ in U})} places\n")
    for k, name in NUMBERS:
        S = parts(R, rest(R, column(R, k))); print(f"{name}: scatter between places {S[0]:.2f}, hydrophones of one place {S[1]:.2f}, recordings of one hydrophone {S[2]:.2f}, whales of one recording {S[3]:.2f}")
        for what, f, h in (("places as far apart as they seem", 1, 0), ("half as far apart", .5, 0), ("as far apart, and hydrophones half as much", 1, .5), ("all places alike", 0, 0), ("all places alike, hydrophones as far apart as places seem", 0, 1)):
            T = [S[0] * f, max(S[1], S[0] * h), S[2], S[3]]; c, m = [], []
            for _ in range(400): _, V, _ = make(T, U, share, whales); q = Counter(p for p, _ in V); g = [u for u in V if q[u[0]] > 1]; m.append(len(g)); c.append(chance(np.array([p for p, _ in g]), np.array([V[u] for u in g]), 300, int(rng.integers(1 << 30))) if len({p for p, _ in g}) > 1 else 1.)
            print(f"   rule 1, {what}: a chance of .025 or less in {100 * np.mean(np.array(c) <= .025):.0f} of 100 tries ({np.median(m):.0f} hydrophones)")
        if k == "all_db":
            for r in (1., .9, .75, .5, 0.):
                hit, m = 0, []
                for _ in range(400):
                    P, _, V = make(S, U, share, whales); s = sorted(V); m.append(len(s)); sonar = r * np.array([P[q] / S[0] for q in s]) + np.sqrt(1 - r * r) * rng.normal(size=len(s))
                    if len(s) >= SITES: hit += orders(sonar, np.array([V[q] for q in s]), 2000)[1] <= .05
                print(f"   rule 2, sonar and true worth agree by {r:.2f} (correlation): yes in {hit / 4:.0f} of 100 tries ({np.median(m):.0f} sites)")
