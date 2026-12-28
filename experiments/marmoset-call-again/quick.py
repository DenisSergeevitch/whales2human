"""Chosen after the score: only quick answers, most of which are real ones. Uses the planned program. NumPy.
    python3 -I experiments/marmoset-call-again/quick.py DATA

The planned model, but a call counts as answered only if another's call starts within W s after hers ends (and more than
0.15 s before her next one). Pairs with a later call only are left out, so quick answers stand against silence."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import marmosets as Q  # noqa: E402
S, T = Q.S, Q.T
rng = np.random.default_rng(9)
for name, tags in (("WILD", T.wild(sys.argv[1], "real")), ("CAGE", T.cage(sys.argv[1], "real"))):
    D = T.data(tags)
    a, b = D.at["a"], D.at["b"]
    u = Q.unit(D)
    print(f"\n=== {name}: {D.n} pairs, somebody calls between her two in {int((D.design(D.oth)[:, 0] == 0).sum())}, "
          f"with the others moved in time in {np.mean([(D.design(D.moved(rng))[:, 0] == 0).sum() for _ in range(100)]):.0f}")

    def fit(oth, W, part=None, y=D.y):
        X = D.design(oth)
        fast = np.zeros(D.n, bool)
        for k, o in enumerate(oth):
            i = np.flatnonzero(D.sess == k)
            if len(o) and len(i):
                s = np.sort(o[:, 0])
                hi = np.minimum(a[1][i] + W, b[0][i] - S.JOINT)
                fast[i] = np.searchsorted(s, hi) > np.searchsorted(s, a[1][i], "left")
        keep = fast | (X[:, 0] == 1)
        if part is not None:
            keep &= part
        X[:, 0] = ~fast
        return (np.linalg.pinv(X[keep])[0] @ y[keep]), fast & keep, ~fast & keep
    for W in (1, 2, 3):
        e, f, q = fit(D.oth, W)
        j = np.array([fit(D.oth, W, u != d)[0] for d in sorted(set(u))])
        m = len(j)
        w = Q.t975(m) * np.sqrt((m - 1) / m * np.sum((j - j.mean()) ** 2))
        null = [fit(D.moved(rng), W) for _ in range(200)]
        z, nf = np.array([x[0] for x in null]), np.mean([x[1].sum() for x in null])
        print(f"answer within {W} s: silence {int(D.y[q].sum())}/{q.sum()} ({100 * D.y[q].mean():.0f}%), quick answer {int(D.y[f].sum())}/{f.sum()} ({100 * D.y[f].mean():.0f}%), "
              f"by chance {nf:.0f} such pairs | {100 * e:+.1f} ({100 * (e - w):+.1f} to {100 * (e + w):+.1f}), chance {100 * np.median(z):+.1f} +- {196 * z.std():.1f}, p {S.pvalue(z, e):.3f}")
