"""Chosen after the score: the course itself, not its change. course.py S06

T-1254 found a common course of whales that hunt at the same time. Here: cosine between the courses of two tagged companions
over the same ten minutes, against the same pair with the second whale moved by half an hour or more, for all moments and
for moments with both whales deeper than 200 m, or both shallower than 50 m, on average."""
import sys

import numpy as np

import heading_turn as h

R = h.load(sys.argv[1])
for k in ("sw14_119b", "sw16_133b"):                                            # broken compasses, see repaired.py
    del R[k]
W = 600


def table(tag):
    t0, C, z = R[tag]
    D = np.r_[0, np.cumsum(z)]
    t = np.arange(int(np.ceil(t0 / h.STEP)) * h.STEP, t0 + len(z) - W, h.STEP)
    i = t - t0
    return t, np.array([h.unit(v) for v in C[i + W] - C[i]]), (D[i + W] - D[i]) / W


X = {k: table(k) for k in R}
rng = np.random.default_rng(1)
for name, ok in (("all moments", lambda a, b: np.ones(a.shape, bool)), ("both deeper than 200 m", lambda a, b: (a > 200) & (b > 200)), ("both shallower than 50 m", lambda a, b: (a < 50) & (b < 50))):
    rows, line = [], []
    for a, b, _ in h.mates(R):
        (ta, va, za), (tb, vb, zb) = X[a], X[b]
        i = np.flatnonzero(np.isin(ta, tb))
        j = np.searchsorted(tb, ta[i])
        k = np.r_[0, np.arange(6, len(tb) - 5)]
        g = (j[None] + k[:, None]) % len(tb)
        o = np.broadcast_to(ok(za[i][None], zb[g]), g.shape)
        rows.append((((va[i][None] * vb[g]).sum(2) * o).sum(1), o.sum(1)))
        line.append(f"{a[2:]}{b[-1]} {rows[-1][0][0] / max(o[0].sum(), 1):+.2f} ({o[0].sum()})")
    f = lambda q: sum(r[0][i] for r, i in zip(rows, q)) / np.maximum(1, sum(r[1][i] for r, i in zip(rows, q)))
    real, null = float(f([0] * len(rows))), f([rng.integers(1, len(r[0]), 9999) for r in rows])
    print(f"{name}: cosine {real:+.3f}, moved {null.mean():+.3f} (to {np.percentile(null, 95):+.3f}), p {(1 + (null >= real).sum()) / 10000:.4f}; " + ", ".join(line))
    if name != "both shallower than 50 m":
        for d in sorted({x[0][:8] for x in h.mates(R)}):
            K = [r for r, m in zip(rows, h.mates(R)) if m[0][:8] != d]
            f2 = lambda q: sum(r[0][i] for r, i in zip(K, q)) / np.maximum(1, sum(r[1][i] for r, i in zip(K, q)))
            a, n = float(f2([0] * len(K))), f2([rng.integers(1, len(r[0]), 4999) for r in K])
            print(f"   without {d}: {a:+.3f}, moved {n.mean():+.3f}, p {(1 + (n >= a).sum()) / 5000:.4f}")
