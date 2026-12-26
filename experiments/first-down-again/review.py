"""After an internal review: air guns on one date, and what the comparison lets through. review.py clall.txt"""
import sys

import numpy as np

import again as g

C = g.cs.read(sys.argv[1])
keep_range = g.REACH


def rows(steps=None, quiet=False):
    """as again.rows, but with chosen substitutes and, if asked, without hunts begun before the air guns were an hour gone"""
    y, X, P, W = [], [], [], []
    for date, gs in g.GROUPS.items():
        for n, q in enumerate(gs):
            H = {k: g.hunts(*C[k], *g.cs.SPAN.get((date, n, k), (-np.inf, np.inf))) for k in q}
            for b in q:
                for j in range(1, len(H[b])):
                    T, best = H[b][j, 0] + q[b], None
                    if quiet and T < g.cs.QUIET.get(date, -np.inf):
                        continue
                    for a in q:
                        if a == b or len(H[a]) < 4:
                            continue
                        i = np.searchsorted(H[a][:, 0] + q[a], T, "right") - 1
                        if i >= 0 and H[a][i, 1] + q[a] >= T:
                            s = T - q[a] - H[a][i, 0]
                            if s >= g.SINCE and (best is None or s < best[0]):
                                best = (s, a, i)
                    if best is None:
                        continue
                    s, a, i = best
                    c = [g.sofar(*C[a], H[a][i + k], s) for k in [0] + list(steps or [k for k in range(-6, 7) if k]) if 0 <= i + k < len(H[a])]
                    if np.isnan(c[0]) or sum(x == x for x in c) < (2 if steps else 4):
                        continue
                    h = H[b][:, 2]
                    y.append(h[j]); X.append((h[j - 1], h[max(0, j - 3):j].mean())); P.append(np.array([x for x in c if x == x])); W.append((b, a))
    return np.array(y), np.array(X), P, W


for name, how in (("as planned", {}), ("2002 without the time of the air guns", {"quiet": True}), ("only earlier hunts of A", {"steps": range(-6, 0)}),
                  ("only later hunts of A", {"steps": range(1, 7)}), ("only the hunt before and the hunt after", {"steps": (-1, 1)})):
    T = rows(**how)
    w, r, p, mean, hi = g.test(T, np.random.default_rng(32), 9999)
    print(f"  {name}: goes {w:+.0%}, r {r:+.3f}, substitutes {mean:+.3f} (to {hi:+.3f}), p {p:.4f}, {len(T[0])} hunts, {len(T[0]) - g.base(T[1], T[3]).shape[1]} degrees of freedom")
