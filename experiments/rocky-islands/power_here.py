#!/usr/bin/env python3
"""How sure can the test be with the recordings that it got?

    python3 power_here.py known_three.csv counted.csv > power_here.txt

As power.py, but with the recordings that hold a whale that counts. Of counted.csv only their number at each hydrophone and the number of whales in each are used, no echo. The scatter is that of the known whales.
"""
import sys
from collections import Counter, defaultdict
import numpy as np
import islands
from power import parts
from rules import chance, column, rest
from verdict import NEAR, NUMBERS, PLACE, RECORDINGS, SITES, load, orders

TRIES = 400; rng = np.random.default_rng(3)


def make(S, H):
    """One made-up test: the true worth of each site, the middle of each hydrophone with enough recordings, the middle of each site with enough."""
    P = {q: rng.normal(0, S[0]) for q in sorted({NEAR.get(p, p) for p, _ in H})}; B, A = {}, defaultdict(list)
    for (p, h), W in H.items(): q = NEAR.get(p, p); w = rng.normal(0, S[1]); v = [P[q] + w + rng.normal(0, S[2]) + np.median(rng.normal(0, S[3], n)) for n in W]; B[p, h] = v; A[q] += v
    return P, {u: np.median(v) for u, v in B.items() if len(v) >= RECORDINGS}, {q: np.median(v) for q, v in A.items() if len(v) >= PLACE}


if __name__ == "__main__":
    R, Q = load(sys.argv[1]), load(sys.argv[2]); n = Counter((r["place"], r["hydrophone"], r["recording"]) for r in Q); H = defaultdict(list); [H[p, h].append(v) for (p, h, _), v in sorted(n.items())]
    print(f"{len(Q)} whales in {len(n)} recordings of {len(H)} hydrophones at {len({p for p, _ in H})} places; the scatter from {len(R)} known whales\n")
    for k, name in NUMBERS:
        S = parts(R, rest(R, column(R, k))); print(f"{name}: scatter between places {S[0]:.2f}, hydrophones of one place {S[1]:.2f}, recordings of one hydrophone {S[2]:.2f}, whales of one recording {S[3]:.2f}")
        for what, f, h in (("places as far apart as they seem", 1, 0), ("half as far apart", .5, 0), ("as far apart, and hydrophones half as much", 1, .5), ("all places alike", 0, 0), ("all places alike, hydrophones as far apart as places seem", 0, 1)):
            T, c, m = [S[0] * f, max(S[1], S[0] * h), S[2], S[3]], [], []
            for _ in range(TRIES): V = make(T, H)[1]; q = Counter(p for p, _ in V); g = [u for u in V if q[u[0]] > 1]; m.append(len(g)); c.append(chance(np.array([p for p, _ in g]), np.array([V[u] for u in g]), 300, int(rng.integers(1 << 30))) if len({p for p, _ in g}) > 1 else 1.)
            print(f"   rule 1, {what}: a chance of .025 or less in {100 * np.mean(np.array(c) <= .025):.0f} of 100 tries ({np.median(m):.0f} hydrophones)")
        if k != "all_db": continue
        for r in (1., .9, .75, .5, 0.):
            hit, m = 0, []
            for _ in range(TRIES):
                P, _, V = make(S, H); s = sorted(V); m.append(len(s)); sonar = r * np.array([P[q] / S[0] for q in s]) + np.sqrt(1 - r * r) * rng.normal(size=len(s))
                hit += len(s) > 2 and orders(sonar, np.array([V[q] for q in s]), 2000)[1] <= .05
            print(f"   rule 2, sonar and true worth agree by {r:.2f} (correlation): yes in {100 * hit / TRIES:.0f} of 100 tries ({np.median(m):.0f} sites, {SITES} needed)")
