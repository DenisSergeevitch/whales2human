"""Is the surface loss missing annotation? By bout, and by what the first tag lists around it. After review.

Usage: python3 -I experiments/moved-first/bouts.py S19A.csv S06_DIR
Only while the first tag was surely on a whale. A bout is a run of calls listed on the second tag
in one depth class of the first tag, split at gaps over 120 s.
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
rng, depth, rows = np.random.default_rng(3), {}, []
for tag in d.Tag.unique():
    path = next(pathlib.Path(sys.argv[2]).glob(f"sw??_{tag[2:]}prh*.mat"), None)
    if path:
        m = scipy.io.loadmat(path, variable_names=["p", "fs"])
        fs, p = float(m["fs"].squeeze()), m["p"].ravel()
        z = p[np.minimum(np.round(np.arange(int(len(p) / fs)) * fs).astype(int), len(p) - 1)].astype(float)
        down = np.flatnonzero(z > 20)
        z[:down[0]] = z[down[-1] + 1:] = np.nan
        depth[tag] = z
for a, b in itertools.permutations(sorted(depth), 2):
    if a[:-1] != b[:-1]:
        continue
    x, y = d[d.Tag == a], d[d.Tag == b]
    count = x.nClicks.values[:, None] == y.nClicks.values
    i, j = np.nonzero(count & (np.abs(x[gaps].values[:, None] - y[gaps].values[None]).max(2) < .002))
    lag = x.TsTo.values[i] - y.TsTo.values[j]
    near = np.array([np.sum(np.abs(lag - v) < .5) for v in lag])
    if not len(lag) or near.max() < 5:
        continue
    offset = np.median(lag[np.abs(lag - lag[near.argmax()]) < .5])
    on, off = y.TsTo.values + offset, y.TsTo.values + offset + y.Duration.values
    close = np.abs(x.TsTo.values[:, None] - on) < 1
    heard = (close & count).any(0)
    for k in range(len(y)):
        if on[k] < 0 or off[k] >= len(depth[a]) - 1:
            continue
        q = depth[a][np.linspace(int(on[k]), int(np.ceil(off[k])), 4).astype(int)]
        if not np.isfinite(q).all():
            continue
        kind = "surface" if q.min() < 2 else "under" if q.max() <= 200 else "deep"
        other = x.TsTo.values[~close[:, k]] - on[k]
        before, after = -other[other < 0], other[other > 0]
        rows.append((a, b, kind, on[k], heard[k], before.min(initial=np.inf), after.min(initial=np.inf)))
r = pd.DataFrame(rows, columns="a b kind on heard before after".split()).sort_values(["a", "b", "on"])
new = (r.a != r.a.shift()) | (r.b != r.b.shift()) | (r.kind != r.kind.shift()) | (r.on - r.on.shift() > 120)
r["bout"] = new.cumsum()
g = r.groupby("bout").agg(a=("a", "first"), b=("b", "first"), kind=("kind", "first"), start=("on", "min"), end=("on", "max"), listed=("heard", "sum"), calls=("heard", "size"), before=("before", "min"), after=("after", "min"))
g["share"] = g.listed / g.calls
print("Bouts with the first tag at the surface (nearest listed call of that tag before the bout and after it, s)")
for q in g[g.kind == "surface"].itertuples():
    outside = d[d.Tag == q.a].TsTo.values
    print(f"  {q.a} hears {q.b}  {q.start:7.0f} to {q.end:7.0f} s  listed {q.listed:3}/{q.calls:3}  last before {q.start - outside[outside < q.start - 1].max(initial=-np.inf):6.0f}  next after {outside[outside > q.end + 1].min(initial=np.inf) - q.end:6.0f}")
for name, cut in (("every bout", g), ("bouts of 3 calls or more", g[g.calls >= 3])):
    print(name)
    for kind in ("surface", "under"):
        q = cut[cut.kind == kind]
        print(f"  {kind:8} bouts {len(q):3}  calls {q.listed.sum():3}/{q.calls.sum():3}  mean share {q.share.mean():.2f}  none listed {(q.listed == 0).sum()}  all listed {(q.listed == q.calls).sum()}")
    dates = [(v.kind.values == "surface", v.share.values) for _, v in cut[cut.kind != "deep"].groupby(cut.a.str[:-1]) if v[v.kind != "deep"].kind.nunique() == 2]
    diff = lambda s: np.average([v[c].mean() - v[~c].mean() for c, v in s], weights=[c.sum() for c, _ in s])
    real = diff(dates)
    null = np.array([diff([(rng.permutation(c), v) for c, v in dates]) for _ in range(10000)])
    print(f"  surface minus under, bouts shuffled inside {len(dates)} dates: {100 * real:+.0f} points, one-sided p {(1 + np.sum(null <= real + 1e-12)) / 10001:.4f}")
print("Calls by what the first tag lists around them")
for w in (30, 60, 120, 300):
    line = []
    for kind in ("surface", "under", "deep"):
        q = r[r.kind == kind]
        both, one = (q.before <= w) & (q.after <= w), (q.before <= w) ^ (q.after <= w)
        line.append(f"{kind}: both sides {q.heard[both].sum()}/{both.sum()}, one side {q.heard[one].sum()}/{one.sum()}, neither {q.heard[~both & ~one].sum()}/{(~both & ~one).sum()}")
    print(f"  within {w:3} s | " + " | ".join(line))
