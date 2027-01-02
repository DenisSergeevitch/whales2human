"""How long is a surely different whale alike? Spans of waiting by the rule of the second step, all seasons together. Made after all scores, no vote.

    python3 waits.py          # waits.txt"""
import numpy as np

import again as G
import more as M
from leak import get

A = G.A
A.LATE = 5400.0                                                             # up to 90 minutes, as the oldest forecast of T-2097
rng = np.random.default_rng(7)
for what in ("depth", "pace", "sideways"):
    print(what)
    for lo, hi in ((1, 5), (5, 12), (12, 25), (25, 90), (12, 90)):
        a, b, late, pairs = [], [], 0, 0
        for season in A.SEASONS:
            P, y, c = get(season, what)
            m = np.isfinite(y[P.i]) & np.isfinite(y[P.j]) & (P.wait >= lo) & (P.wait < hi)
            i, j, k, e, n = P.i[m], P.j[m], P.day[m], c[m], len(P.names)
            w = 1 / np.maximum(np.bincount(j, minlength=len(y)), 1)[j]
            a.append(np.bincount(k, w * e * y[i] * y[j], n))
            b.append(np.bincount(k, w * e ** 2 * (y[i] ** 2 + y[j] ** 2) / 2, n))
            late, pairs = late + len(set(j)), pairs + m.sum()
        a, b = np.concatenate(a), np.concatenate(b)
        a, b = a[b > 0], b[b > 0]
        k = rng.integers(len(a), size=(A.REPS, len(a)))
        l, h = np.percentile(a[k].sum(1) / b[k].sum(1), [2.5, 97.5])
        t = np.mean(rng.choice([-1.0, 1.0], (20000, len(a))) @ a >= a.sum() - 1e-9)
        print(f"  {lo} to {hi} min: {a.sum() / b.sum():+.2f} ({l:+.2f} to {h:+.2f}), {pairs} pairs, {late} later whales, {len(a)} days, days turned as high {t:.4f}")
