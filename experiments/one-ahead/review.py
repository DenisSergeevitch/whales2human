"""After an internal review: is the gain steady in time, how sure is the weight, and is it a repair of poor fixes? review.py GOM/gps.csv"""
import sys

import numpy as np

import again
import one_ahead as o

rng = np.random.default_rng(41)
T = again.load(sys.argv[1])
who, t, X, C, Y = o.rows(T)
k, F = o.folds(t)
R = o.rest(X, C)
Z = np.concatenate([X, R[:, None]], 1)


def fit(Z, Y):
    return np.linalg.solve(np.einsum("nkx,njx->kj", Z, Z), np.einsum("nkx,nx->k", Z, Y))


e0, e1 = np.zeros(len(t)), np.zeros(len(t))
for f in range(o.FOLDS):
    a, b = F != f, F == f
    e0[b] = ((Y[b] - np.einsum("nkx,k->nx", X[b], fit(X[a], Y[a]))) ** 2).sum(1)
    e1[b] = ((Y[b] - np.einsum("nkx,k->nx", Z[b], fit(Z[a], Y[a]))) ** 2).sum(1)
print(f"all: {1 - e1.sum() / e0.sum():+.2%}; by stretch of time:", ", ".join(f"{1 - e1[F == f].sum() / e0[F == f].sum():+.1%}" for f in range(o.FOLDS)))
for h in (6, 24):
    u, j = np.unique((t // h).astype(int), return_inverse=True)
    A = np.array([np.einsum("nkx,njx->kj", Z[j == q], Z[j == q]) for q in range(len(u))])
    B = np.array([np.einsum("nkx,nx->k", Z[j == q], Y[j == q]) for q in range(len(u))])
    s0, s1 = np.bincount(j, e0), np.bincount(j, e1)
    w, g = [], []
    for _ in range(4999):
        q = rng.integers(len(u), size=len(u))
        w.append(np.linalg.solve(A[q].sum(0), B[q].sum(0))[-1]); g.append(1 - s1[q].sum() / s0[q].sum())
    print(f"blocks of {h} h drawn again: weight {fit(Z, Y)[-1]:+.2f} (95% {np.percentile(w, 2.5):+.2f} to {np.percentile(w, 97.5):+.2f}), gain 95% {np.percentile(g, 2.5):+.1%} to {np.percentile(g, 97.5):+.1%}, at or below zero in {np.mean(np.array(g) <= 0):.0%}")
low = {n: o.rows(again.load(sys.argv[1], n)) for n in (4, 5, 6)}
for n, (_, a, b, c, d) in low.items():
    r, w = o.gain(b, o.rest(b, c), d, o.folds(a)[1])
    print(f"at least {n} satellites: gain {r:+.1%}, weight {w:+.2f}, {len(a)} forecasts")
share = {p: len(again.load(sys.argv[1], 6)[p]) / len(T[p]) for p in o.PAIR}
g, w = [], []
for _ in range(300):
    thin = {p: T[p][np.sort(rng.permutation(len(T[p]))[:int(share[p] * len(T[p]))])] for p in o.PAIR}
    _, a, b, c, d = o.rows(thin)
    r = o.gain(b, o.rest(b, c), d, o.folds(a)[1])
    g.append(r[0]); w.append(r[1])
r6 = o.gain(low[6][2], o.rest(low[6][2], low[6][3]), low[6][4], o.folds(low[6][1])[1])
print(f"as many fixes as with 6 satellites, chosen at random: gain as low as there in {np.mean(np.array(g) <= r6[0]):.0%} of 300 draws, weight as low in {np.mean(np.array(w) <= r6[1]):.1%}")
