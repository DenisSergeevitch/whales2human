"""After the score: the one pair that stayed together. pair.py FILE.csv"""
import sys

import numpy as np

import again as g

A, B = "2003GoM-Pma-00843", "2013GoM-Pma-00840"
T = g.load(sys.argv[1]); P = g.grid(T); N = g.news(P, g.WEIGHTS); rng = np.random.default_rng(2)
h = lambda q: str(np.datetime64(int(q * 3600), "s"))[:16]
both = np.array(sorted(set(P[A]) & set(P[B]))); d = np.array([np.hypot(*(P[A][q] - P[B][q])) for q in both])
for k in (A, B): print(k, "fixes", len(T[k]), h(T[k][0, 0]), "to", h(T[k][-1, 0]), "largest gap %.0f h" % np.diff(T[k][:, 0]).max(), "median gap %.0f min" % (60 * np.median(np.diff(T[k][:, 0]))), "whole hours", len(P[k]))
print("common hours", len(both), "first", h(both[0]), "last", h(both[-1]))
for a in range(0, len(both), max(1, len(both) // 24)): print("  ", h(both[a]), "%.1f km" % d[a])
X = g.pairs({k: P[k] for k in (A, B)}, N); near = X[0] < 5; q = np.array([q for q in N[A] if q in N[B] and q in P[B]])
print("near hours from", h(q[near].min()), "to", h(q[near].max()), "; days", len(set(q[near] // 24)))
a, b, s = X[1][near], X[2][near], X[3][near]
half = np.median(q[near])
for n, k in (("first half", q[near] <= half), ("second half", q[near] > half)): r, p, _ = g.test(a[k], b[k], s[k], rng); print(f"{n}: {r:+.3f}, p {p:.4f}, {k.sum()} hours")
# turning and speeding apart, along and across the own course of the last hour
def split(k, t):
    v = P[k][t] - P[k][t - 1]; u = v / max(np.hypot(*v), 1e-9); r = N[k][t]; return r @ u, u[0] * r[1] - u[1] * r[0]
Z = np.array([split(A, t) + split(B, t) for t in q[near]])
for n, i, j in (("speeding up", 0, 2), ("turning left or right", 1, 3)):
    blocks = np.unique(s); r = np.corrcoef(Z[:, i], Z[:, j])[0, 1]
    sg = rng.choice([-1, 1], (4999, len(blocks))); d1 = np.array([(Z[s == x, i] * Z[s == x, j]).sum() for x in blocks]); print(f"{n}: r {r:+.2f}, p {(1 + (sg @ d1 >= d1.sum()).sum()) / 5000:.4f}")
print("who comes later? agreement with B taken later by h hours")
for lag in range(-4, 5):
    Y = g.pairs({k: P[k] for k in (A, B)}, N, lag); k = Y[0] < 5; print(f"  {lag:+d}: {g.test(Y[1][k], Y[2][k], Y[3][k], rng, 99)[0]:+.3f}")
print("own news one, two, three hours apart", [round(float(np.mean([g.test(*(np.array([N[k][t + (l if i else 0)] for t in N[k] if t + l in N[k]]) for i in (0, 1)), np.array([t // 6 for t in N[k] if t + l in N[k]]), rng, 9)[0] for k in (A, B)])), 2) for l in (1, 2, 3)])
# only hours whose both ends lie within 20 minutes of real fixes of both whales, so that a straight line cannot spread one change over two hours
def real(k, t): v = T[k][:, 0]; return min(abs(v - t)) < 1 / 3 and min(abs(v - t - 1)) < 1 / 3 and min(abs(v - t + 1)) < 1 / 3
k = np.array([real(A, t) and real(B, t) for t in q[near]]); print("hours with fixes near each end:", k.sum()); 
if k.sum() > 10: print("  %+.3f, p %.4f" % g.test(a[k], b[k], s[k], rng)[:2])
