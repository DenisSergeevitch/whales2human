"""Does a tag at the surface miss calls that a second tag lists? See plan-deaf.md.

Usage: python3 -I experiments/moved-first/deaf.py S19A.csv S06_DIR
"""
import hashlib
import itertools
import pathlib
import sys

import numpy as np
import pandas as pd
import scipy.io

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
if hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest() != SHA:
    sys.exit("unexpected S19A version")
d = pd.read_csv(sys.argv[1])
d = d[d.Tag != "sw133b"].sort_values("TsTo")
gaps = [c for c in d.columns if c[:3] == "ICI" and c[3:].isdigit()]
rng = np.random.default_rng(5)
depth = {}
for tag in d.Tag.unique():
    path = next(pathlib.Path(sys.argv[2]).glob(f"sw??_{tag[2:]}prh*.mat"), None)
    if path:
        m = scipy.io.loadmat(path, variable_names=["p", "fs"])
        fs, p = float(m["fs"].squeeze()), m["p"].ravel()
        depth[tag] = p[np.minimum(np.round(np.arange(int(len(p) / fs)) * fs).astype(int), len(p) - 1)]
out = {"same gaps": [], "same number of clicks": []}
for a, b in itertools.permutations(sorted(depth), 2):
    if a[:-1] != b[:-1]:
        continue
    x, y = d[d.Tag == a], d[d.Tag == b]
    same = (x.nClicks.values[:, None] == y.nClicks.values) & (np.abs(x[gaps].values[:, None] - y[gaps].values[None]).max(2) < .002)
    i, j = np.nonzero(same)
    lag = x.TsTo.values[i] - y.TsTo.values[j]
    if not len(lag):
        print(a, b, "no copies")
        continue
    near = np.array([np.sum(np.abs(lag - v) < .5) for v in lag])
    offset = np.median(lag[np.abs(lag - lag[near.argmax()]) < .5])
    if near.max() < 5:
        print(a, b, "copies on one clock", near.max(), "- left out")
        continue
    at = y.TsTo.values + offset
    end = at + y.Duration.values
    ok = (at > 0) & (end < len(depth[a]) - 1)
    close = np.abs(x.TsTo.values[:, None] - at) < 1
    heard = {"same gaps": (same & close).any(0), "same number of clicks": (close & (x.nClicks.values[:, None] == y.nClicks.values)).any(0)}
    z, n = depth[a], len(depth[a])
    first, last = np.floor(at[ok]).astype(int), np.ceil(end[ok]).astype(int)

    def classes(move):
        q = np.array([z[(np.linspace(s, e, 4).astype(int) + move) % n] for s, e in zip(first, last)])
        top = q.min(1) < 2
        return top, ~top & (q.max(1) <= 50)

    for how, h in heard.items():
        h = h[ok]

        def loss(move):
            top, low = classes(move)
            return h[low].mean() - h[top].mean() if min(top.sum(), low.sum()) >= 5 else np.nan

        top, low = classes(0)
        text = f"{a} hears {b}: copies {near.max():3}, offset {offset:+9.1f} s, {how:21} surface {h[top].sum():3}/{top.sum():3}  below {h[low].sum():3}/{low.sum():3}"
        if np.isfinite(loss(0)):
            null = np.array([loss(k) for k in rng.integers(300, 3601, 2000) * rng.choice([-1, 1], 2000)])
            null = null[np.isfinite(null)]
            if len(null) > 100:
                out[how].append((loss(0), null))
        print(text)
for how, v in out.items():
    if v:
        real = np.mean([r for r, _ in v])
        fake = np.mean([rng.choice(n, 5000) for _, n in v], 0)
        lo, hi = np.quantile(fake - fake.mean(), [.025, .975])
        print(f"{how}: pairs {len(v)}, loss at the surface {100 * real:+.0f} points, shifted {100 * fake.mean():+.0f}, excess {100 * (real - fake.mean()):+.0f} ({100 * (real - fake.mean() - hi):+.0f} to {100 * (real - fake.mean() - lo):+.0f}), one-sided p {(1 + np.sum(fake >= real)) / 5001:.4f}")
