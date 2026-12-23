"""Post hoc: what are the missing overlaps in the second set, and what does depth do to listing?

Usage: python3 -I experiments/covered/missing.py S19A.csv S06_DIR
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
depth, rows = {}, []
for tag in d.Tag.unique():
    path = next(pathlib.Path(sys.argv[2]).glob(f"sw??_{tag[2:]}prh*.mat"), None)
    if path:
        m = scipy.io.loadmat(path, variable_names=["p", "fs"])
        fs, p = float(m["fs"].squeeze()), m["p"].ravel()
        depth[tag] = p[np.minimum(np.round(np.arange(int(len(p) / fs)) * fs).astype(int), len(p) - 1)]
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
    copy = np.zeros(len(y), bool)
    good = (np.abs(lag - offset) < .5) & (x.Focal.values[i] == 1)
    copy[j[good]] = True
    on = y.TsTo.values + offset
    off = on + y.Duration.values
    mine = x.Focal.values == 1
    o1, o2 = x.TsTo.values[mine], x.TsTo.values[mine] + x.Duration.values[mine]
    close = (np.abs(x.TsTo.values[:, None] - on) < 1) & ~mine[:, None]
    strict, loose = (close & count).any(0), close.any(0)
    for k in range(len(y)):
        if copy[k] or on[k] < 0 or off[k] >= len(depth[a]) - 1:
            continue
        z = depth[a][int(on[k]):int(np.ceil(off[k])) + 1]
        if z.min() < 2:
            continue
        kind = "covered" if np.any((o1 < off[k]) & (o2 > on[k])) else "just after" if np.any((on[k] >= o2) & (on[k] - o2 < 2)) else "free"
        w = np.abs(o1 - on[k]).argmin() if len(o1) else 0
        apart = np.hypot(o1[w] - on[k], o2[w] - off[k]) if len(o1) else np.inf
        deep_b = depth[b][min(int(y.TsTo.values[k]), len(depth[b]) - 1)]
        rows.append((a, b, a[:-1], y.Focal.values[k] == 1, kind, strict[k], loose[k], z.max(), deep_b, apart, on[k]))
r = pd.DataFrame(rows, columns="a b day own kind strict loose depth other apart time".split())
low = r[r.depth <= 200]
g = low[~low.own & (low.kind == "covered")]
for name, q in (("listed", g[g.loose]), ("missing", g[~g.loose])):
    print(f"second set, covered, {name}: {len(q)}, of these start and end both within 0.15 s of the first wearer's own call: {int((q.apart < .15).sum())}")
q = g[g.apart >= .15]
print(f"without those: listed {int(q.loose.sum())}/{len(q)}")
print("Calls of the second wearer by the depth of the first tag")
for lo, hi in ((2, 50), (50, 200), (200, 500), (500, 3000)):
    q = r[r.own & (r.depth > lo) & (r.depth <= hi)]
    print(f"  {lo} to {hi} m: listed {int(q.loose.sum())}/{len(q)}, dates {q.day.nunique()}, median depth of the second whale {q.other.median():.0f} m")
print("All calls listed on the second tag, first tag deeper than 200 m, by difference in depth")
q = r[r.depth > 200]
for lo, hi in ((0, 100), (100, 300), (300, 600), (600, 3000)):
    k = q[((q.depth - q.other).abs() > lo) & ((q.depth - q.other).abs() <= hi)]
    print(f"  {lo} to {hi} m apart: listed {int(k.loose.sum())}/{len(k)}, dates {k.day.nunique()}")
print("All calls by depth of the first tag and difference in depth (listed/calls, dates)")
r["gap"] = (r.depth - r.other).abs()
for lo, hi in ((2, 50), (50, 200), (200, 400), (400, 3000)):
    cells = []
    for u, v in ((0, 50), (50, 100), (100, 200), (200, 3000)):
        k = r[(r.depth > lo) & (r.depth <= hi) & (r.gap >= u) & (r.gap < v)]
        cells.append(f"{u}-{v} m: {int(k.loose.sum())}/{len(k)} ({k.day.nunique()})")
    print(f"  first tag {lo} to {hi} m | " + " | ".join(cells))
print("Pairs with the first tag deeper than 200 m")
for (a, b), k in r[r.depth > 200].groupby(["a", "b"]):
    near, far = k[k.gap < 100], k[k.gap >= 100]
    print(f"  {a} hears {b}: within 100 m {int(near.loose.sum())}/{len(near)}, farther {int(far.loose.sum())}/{len(far)}")
print("Listed calls by depth of the tag, between its first and last moment deeper than 20 m (all 2014 to 2016 tags)")
total = {}
for tag, z in depth.items():
    down = np.flatnonzero(z > 20)
    z = np.where((np.arange(len(z)) >= down[0]) & (np.arange(len(z)) <= down[-1]), z, np.nan)
    s = d[d.Tag == tag].TsTo.values.astype(int)
    s = s[s < len(z)]
    for lo, hi in ((-99, 1), (1, 2), (2, 200), (200, 400), (400, 9999)):
        inside = (z >= lo) & (z < hi)
        n = total.setdefault((lo, hi), [0, 0])
        n[0] += inside.sum() / 3600
        n[1] += int(inside[s].sum())
hours = sum(h for h, _ in total.values())
for (lo, hi), (h, n) in total.items():
    print(f"  {max(lo, 0)} to {hi} m: {h:.1f} h ({100 * h / hours:.0f}%), listed calls {n}, {n / h:.1f} per hour")
w = {t: np.flatnonzero(z > 20)[[0, -1]] for t, z in depth.items()}
k = r[r.own & (r.depth <= 200) & np.array([w[a][0] <= t <= w[a][1] for a, t in zip(r.a, r.time)])]
print("Calls of the second wearer while the first tag was surely worn:", ", ".join(f"{q} {int(v.loose.sum())}/{len(v)}" for q, v in k.groupby("kind")))
