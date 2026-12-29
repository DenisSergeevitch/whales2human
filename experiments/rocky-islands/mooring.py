#!/usr/bin/env python3
"""Does a hydrophone keep its two numbers while it lies at one place? Looked at after the count of plan.md. Nothing here has a vote.

    python3 mooring.py counted.csv known_three.csv > mooring.txt

A recording is the middle of its whales, a hydrophone the middle of its recordings, the angle taken out, as in verdict.py.
1. The first half of the recordings of a hydrophone against the second half (five recordings or more): rank correlation over the hydrophones, and the share of 200,000 orders by lot in which it is as high. Once more with ten days or more between the halves, and with one whale of each recording
2. Hydrophones at one place: are the recordings of one more alike than by lot? The recordings are dealt out 20,000 times among the hydrophones of their place. Once all, once one recording in ten days
3. The known recordings of T-2959 against the new ones, hydrophones with two recordings or more in both
"""
import sys
from collections import Counter, defaultdict
import numpy as np
from scipy.stats import rankdata
import islands
from more import recordings, when
from verdict import NUMBERS, load, orders

DAYS, HALF, TRIES = 10., 5, 20000; rng = np.random.default_rng(7)


def halves(M, gap=0.):
    """Hydrophone: middle of its first and of its second half."""
    S = defaultdict(list); [S[u[:2]].append((when(u[2]), v)) for u, v in M.items()]; o = {}
    for h, x in sorted(S.items()):
        x.sort(); c = len(x) // 2; a, b = x[:c], [q for q in x[c:] if q[0] - x[c - 1][0] >= gap]
        if len(x) >= HALF and len(b) > 1: o[h] = np.median([v for _, v in a]), np.median([v for _, v in b]), len(a), len(b)
    return o


def thin(U):
    """One recording of a hydrophone in ten days, the first ones."""
    last, keep = {}, []
    for u in sorted(U, key=lambda u: when(u[2])):
        if when(u[2]) - last.get(u[:2], -1e9) >= DAYS: keep.append(u); last[u[:2]] = when(u[2])
    return keep


def differ(M, U):
    """Chance that the hydrophones of one place differ as much; recordings, hydrophones, places in the count (two recordings or more, two hydrophones or more)."""
    n = Counter(u[:2] for u in U); U = [u for u in U if n[u[:2]] > 1]; H = sorted({u[:2] for u in U}); m = Counter(p for p, _ in H); U = [u for u in U if m[u[0]] > 1]; H = sorted({u[:2] for u in U}); p, g = np.array([u[0] for u in U]), np.array([H.index(u[:2]) for u in U]); v = rankdata([M[u] for u in U]).astype(float)
    for q in set(p): v[p == q] -= v[p == q].mean()
    n = np.bincount(g); size = lambda y: (np.bincount(g, y) ** 2 / n).sum(); own, more = size(v), 0
    for _ in range(TRIES):
        w = v.copy()
        for q in m: k = np.nonzero(p == q)[0]; w[k] = v[rng.permutation(k)]
        more += size(w) >= own - 1e-9
    return (more + 1) / (TRIES + 1), len(U), len(H), len(set(p))


def line(o): r, c = orders(np.array([x[0] for x in o.values()]), np.array([x[1] for x in o.values()])); return f"{len(o)} hydrophones, rank correlation {r:+.2f}, chance {c:.5f}"


if __name__ == "__main__":
    R, K = load(sys.argv[1]), load(sys.argv[2]); first = {}; [first.setdefault(r["recording"], r) for r in R]
    print("1. FIRST HALF AGAINST SECOND HALF of the recordings of a hydrophone at one place")
    for k, name in NUMBERS:
        o = halves(recordings(R, k)); print(f"{name}: {line(o)}. Ten days or more between the halves: {line(halves(recordings(R, k), DAYS))}. The first whale of each recording alone: {line(halves(recordings(list(first.values()), k)))}")
        [print(f"   {h[0]:12s} {h[1]:4s} {a:6.2f} ({m}) {b:6.2f} ({n})") for h, (a, b, m, n) in o.items()]
    print("\n2. HYDROPHONES AT ONE PLACE, recordings dealt out by lot among them")
    for k, name in NUMBERS: M = recordings(R, k); print(f"{name}: " + "; ".join(f"{t} chance {c[0]:.5f} ({c[1]} recordings, {c[2]} hydrophones, {c[3]} places)" for t, c in (("all", differ(M, list(M))), ("one in ten days", differ(M, thin(M))))))
    print("\n3. KNOWN AGAINST NEW RECORDINGS of a hydrophone at one place"); old = {r["recording"] for r in K}
    for k, name in NUMBERS:
        M = recordings(R + K, k); o = {}
        for h in sorted({u[:2] for u in M}):
            a, b = ([v for u, v in M.items() if u[:2] == h and (u[2] in old) == q] for q in (True, False))
            if min(len(a), len(b)) > 1: o[h] = np.median(a), np.median(b), len(a), len(b)
        print(f"{name}: {line(o)}"); [print(f"   {h[0]:12s} {h[1]:4s} {a:6.2f} ({m}) {b:6.2f} ({n})") for h, (a, b, m, n) in o.items()]
