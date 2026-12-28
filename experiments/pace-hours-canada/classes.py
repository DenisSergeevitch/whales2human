"""What is left between other whales, without borrowing the likeness of a whale with itself from another sea. After the score.

A class of near pairs by the difference of spacing holds a share q of one whale come back, more where the spacings
are nearly equal. If other whales are alike by O and a returned whale by S in every class, the likeness is O + q (S - O)."""
import csv
import gzip

import numpy as np

from score import NEAR, Trains, draws

T = Trains()
z = T.usual(T.y)
R = list(csv.DictReader(gzip.open("clear-trains.csv.gz", "rt")))
start, end = (np.array([float(r[k]) for r in R]) for k in ("start", "end"))
by = {}
for k, r in enumerate(R):
    by.setdefault(r["file"], []).append(k)
turn, over = [], []
for g in by.values():
    for a, i in enumerate(g):
        for j in g[a + 1:]:
            (turn if end[i] < start[j] or end[j] < start[i] else over).append((i, j))
turn, over = np.array(turn).T, np.array(over).T
gap = lambda p: abs(T.sp[p[0]] - T.sp[p[1]])
near, far = T.pairs(NEAR), T.pairs((120, 720))
edges = [0, 0.04, 0.15, 0.3, 1.0, 99]
cls = lambda p: np.digitize(gap(p), edges[1:-1], right=True)
m, K = T.week.max() + 1, len(edges) - 1
D = np.vstack([np.ones(m), draws(m, 2000)])          # the first row is the data itself
i, j = near
both = np.bincount(np.r_[i, j], minlength=len(z))
w = 1 / np.sqrt(both[i] * both[j])
c_near = cls(near)
top = np.array([D @ np.bincount(T.week[i[c_near == c]], (w * z[i] * z[j])[c_near == c], m) for c in range(K)])
low = np.array([D @ np.bincount(T.week[i[c_near == c]], (w * (z[i] ** 2 + z[j] ** 2) / 2)[c_near == c], m) for c in range(K)])
L = top / low                                        # likeness of near pairs, by class and draw
count = lambda p: np.array([D @ np.bincount(T.week[p[0]][cls(p) == c], None, m).astype(float) for c in range(K)])
N, F = count(near), count(far)
N, F = N / N.sum(0), F / F.sum(0)
print("class of spacing difference, ms:", ", ".join(f"{a} to {b}" for a, b in zip(edges, edges[1:])))
print("likeness of near pairs:", " ".join(f"{v:+.2f}" for v in L[:, 0]))
for name, one in (("trains in turn in one recording", turn), ("overlapping trains", over)):
    O1 = count(one)
    O1 = O1 / O1.sum(0)
    r = (N[0] - F[0]) / (O1[0] - F[0])               # share of all near pairs that are one whale, by the narrowest class
    q = np.clip(r * O1 / N, 0, 1)
    wt = low                                          # classes weighted by what they hold
    qm, Lm = (wt * q).sum(0) / wt.sum(0), (wt * L).sum(0) / wt.sum(0)
    slope = (wt * (q - qm) * (L - Lm)).sum(0) / (wt * (q - qm) ** 2).sum(0)
    O = Lm - slope * qm
    S = O + slope
    ci = lambda v: f"{v[0]:+.2f} ({np.percentile(v[1:], 2.5):+.2f} to {np.percentile(v[1:], 97.5):+.2f})"
    print(f"one whale sampled by {name}: returns {r[0]:.0%} of near pairs; share by class", " ".join(f"{v:.0%}" for v in q[:, 0]))
    print(f"  other whales {ci(O)}; a returned whale {ci(S)}")
    print("  likeness if a returned whale were +0.67 and others what A leaves, by class:", " ".join(f"{v:+.2f}" for v in q[:, 0] * 0.67 + (1 - q[:, 0]) * 0.16))
