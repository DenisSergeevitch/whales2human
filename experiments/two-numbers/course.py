#!/usr/bin/env python3
"""Does the late part of the echo have the same course at one place on other days? On two scales: time after the first return, and metres under the sea floor (a layer z metres down answers 2 z sin(angle) / 1500 m/s later).

    python3 course.py whales.csv courses.csv [earlier_whales.csv earlier_courses.csv] > course.txt

One mean course a recording, from .35 to 2.5 m (or .3 to 2.2 ms). Likeness: correlation with the mean course of the other recordings of its place (or of the earlier ones), less that with the other places. By chance: the places are dealt out by lot, 4,000 times.
"""
import csv, sys
from collections import Counter, defaultdict
import numpy as np
from rules import LEAST, load

Z, T = np.arange(.35, 2.51, .05), np.arange(.3, 2.21, .05)
norm = lambda y: (y - y.mean(-1, keepdims=True)) / np.maximum(np.sqrt(((y - y.mean(-1, keepdims=True)) ** 2).sum(-1, keepdims=True)), 1e-12)


def recordings(whales, courses, scale):
    """Place, recording, mean course: of the whales of a recording, each with its highest point at 1."""
    W = {(r["recording"], int(r["whale"])): r for r in load(whales)}; A = defaultdict(list); G = csv.reader(open(courses)); x = np.array([float(v) for v in next(G)[2:]])
    for r in G:
        w = W.get((r[0], int(r[1])))
        if w is None: continue
        y = np.convolve(np.array([float(v) for v in r[2:]]), np.ones(3) / 3, "same"); t = Z * 2 * np.sin(np.radians(w["angle"])) / 1.5 if scale == "metres" else T; A[w["place"], w["recording"]].append(norm(np.interp(t, x, y)))
    return np.array([k[0] for k in A]), [k[1] for k in A], np.array([norm(np.mean(v, 0)) for v in A.values()])


def score(P, C, Q=None, B=None):
    """Mean likeness with the own place less that with the others, for every recording."""
    if Q is None:
        u, g = np.unique(P, return_inverse=True); S = np.stack([C[g == i].sum(0) for i in range(len(u))]); own = (C * norm(S[g] - C)).sum(1); G = C @ norm(S).T
    else: u = np.array(sorted(set(P))); g = np.searchsorted(u, P); G = C @ norm(np.stack([B[Q == q].sum(0) for q in u])).T; own = G[np.arange(len(P)), g]
    G[np.arange(len(P)), g] = np.nan; return own - np.nanmean(G, 1), own


if __name__ == "__main__":
    for scale in ("metres", "time"):
        P, U, C = recordings(sys.argv[1], sys.argv[2], scale); n = Counter(P); Q = B = None
        if sys.argv[3:]: Q, _, B = recordings(sys.argv[3], sys.argv[4], scale); m = Counter(Q); k = np.array([m[p] >= LEAST for p in P])
        else: k = np.array([n[p] >= LEAST for p in P])
        P, C = P[k], C[k]; s, own = score(P, C, Q, B); rng = np.random.default_rng(1); c = np.mean([score(P[rng.permutation(len(P))], C, Q, B)[0].mean() >= s.mean() - 1e-12 for _ in range(4000)])
        print(f"{scale:7s}: likeness with {'the earlier recordings' if Q is not None else 'the other recordings'} of the own place {own.mean():+.2f}, {s.mean():+.3f} more than with other places, chance {c:.4f} ({len(P)} recordings). " + ", ".join(f"{p} {s[P == p].mean():+.2f}" for p in sorted(set(P))))
