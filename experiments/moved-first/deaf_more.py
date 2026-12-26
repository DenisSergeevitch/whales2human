"""Post hoc: could distance or time explain the calls missing at the surface?

Usage: python3 -I experiments/moved-first/deaf_more.py S19A.csv S06_DIR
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
rows = []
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
    at = y.TsTo.values + offset
    heard = (count & (np.abs(x.TsTo.values[:, None] - at) < 1)).any(0)
    for t, e, h, own, tb in zip(at, at + y.Duration.values, heard, y.Focal.values, y.TsTo.values):
        if 0 < t and e < len(depth[a]) - 1:
            z = depth[a][int(t):int(np.ceil(e)) + 1]
            rows.append((a, b, t, z.min(), z.max(), depth[b][min(int(tb), len(depth[b]) - 1)], own, h))
r = pd.DataFrame(rows, columns="a b t top low other own heard".split())
r["day"] = r.a.str[:-1]


def show(name, g):
    print(f"  {name:44} {g.heard.sum():4}/{len(g):4}  {100 * g.heard.mean() if len(g) else float('nan'):5.1f}%   dates {g.day.nunique()}")


print("Share of calls listed on the other tag, by the shallowest depth of this tag during the call")
for lo, hi in ((-9, .5), (.5, 1), (1, 2), (2, 3), (3, 5), (5, 10), (10, 50), (50, 200), (200, 2000)):
    show(f"{max(lo, 0)} to {hi} m", r[(r.top >= lo) & (r.top < hi)])
up, low = r.top < 2, (r.top >= 2) & (r.low <= 50)
print("The other whale shallower than 50 m as well, so the two are not far apart in depth")
show("surface", r[up & (r.other < 50)])
show("below", r[low & (r.other < 50)])
print("Calls of the second wearer, credited on its own tag, so a strong call nearby")
show("surface", r[up & (r.own == 1)])
show("below", r[low & (r.own == 1)])
print("Only calls with one of the other kind within 2 minutes")
keep = np.zeros(len(r), bool)
for _, g in r.groupby(["a", "b"]):
    for i in g.index:
        n = g[(g.t - r.t[i]).abs() <= 120]
        keep[i] = (up[i] and low[n.index].any()) or (low[i] and up[n.index].any())
show("surface", r[keep & up])
show("below", r[keep & low])
for (a, b), g in r[keep].groupby(["a", "b"]):
    print(f"    {a} hears {b}: surface {g.heard[up[g.index]].sum()}/{up[g.index].sum()}  below {g.heard[low[g.index]].sum()}/{low[g.index].sum()}")
