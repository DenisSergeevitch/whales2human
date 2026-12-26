"""Second program, no shared code. recount.py GOC   (needs depth.npz made by the first program)

No forecast: the change of depth over two minutes less the change over the two minutes before, at the bottom of dives, every two
minutes so that windows do not overlap. Spearman correlation between two whales of a group at the same clock time. Chance: one
whale's record moved by 40 to 160 minutes, both still at the bottom. That keeps no common shape of dives begun together. So the same
is done again after the mean course of the whale's other dives at that time since the start has been taken away (--shape). Groups: 27 March 2007 until 30 March, and 4405883-4405910."""
import itertools
import sys

import numpy as np
from scipy.stats import rankdata

f = np.load(sys.argv[1] + "/depth.npz")


def bend(w, end):
    t, z = f[w + "_t"], f[w + "_z"]
    t, z = t[t < end], z[t < end]
    grid = np.arange(np.ceil(t[0] / 120) * 120, t[-1], 120)
    i = np.clip(np.searchsorted(t, grid), 0, len(t) - 1)
    d = z[i]
    up = np.flatnonzero(z < 10)
    out, since = np.full(len(grid), np.nan), np.full(len(grid), -1)
    for k in range(1, len(grid) - 1):
        n = np.searchsorted(up, i[k])
        if n == 0 or n == len(up):
            continue
        a, b = up[n - 1], up[n]
        top = z[a:b].max()
        if top >= 200 and z[i[k - 1]:i[k + 1] + 1].min() > .7 * top and i[k + 1] - i[k - 1] < 250:
            out[k], since[k] = d[k + 1] - 2 * d[k] + d[k - 1], (i[k] - a) // 120
    if "--shape" in sys.argv:
        raw = out.copy()
        for s in np.unique(since[since >= 0]):
            m = since == s
            out[m] = raw[m] - (raw[m].sum() - raw[m]) / max(m.sum() - 1, 1) if m.sum() > 1 else np.nan
    return {int(g // 120): v for g, v in zip(grid, out) if v == v}


rng = np.random.default_rng(6)
for lag in (0, 1):
    X = []
    for names, end in ((["4400837", "4405841", "4405843", "4405963"], 1175212800), (["4405883", "4405910"], 1175990400)):
        B = {w: bend(w, end) for w in names}
        X += [(B[a], B[b]) for a, b in itertools.combinations(names, 2)]
    if lag:
        X = X + [(b, a) for a, b in X]

    def agree(move):
        x, y = [], []
        for n, (a, b) in enumerate(X):
            for k, v in a.items():
                if k + lag + move[n] in b:
                    x.append(v); y.append(b[k + lag + move[n]])
        return np.corrcoef(rankdata(x), rankdata(y))[0, 1], len(x)

    r, n = agree([0] * len(X))
    null = np.array([agree(rng.choice([-1, 1], len(X)) * rng.integers(20, 81, len(X)))[0] for _ in range(999)])
    print(f"{'same two minutes' if not lag else 'one goes two minutes before'}: rank correlation {r:+.3f} over {n} pairs of windows; moved {null.mean():+.3f} (to {np.percentile(null, 95):+.3f}), p {(1 + (null >= r).sum()) / 1000:.3f}")
