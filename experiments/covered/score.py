"""Does the table miss a call while the wearer itself is calling? See plan.md.

Usage: python3 -I experiments/covered/score.py S19A.csv S06_DIR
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
        if z.min() < 2 or z.max() > 200:
            continue
        kind = "covered" if np.any((o1 < off[k]) & (o2 > on[k])) else "just after" if np.any((on[k] >= o2) & (on[k] - o2 < 2)) else "free"
        rows.append((a, b, a[:-1], y.Focal.values[k] == 1, kind, strict[k], loose[k]))
r = pd.DataFrame(rows, columns="a b day own kind strict loose".split())
rng = np.random.default_rng(1)


def compare(g, how, kind):
    """Difference of listed shares and a one-sided p from shuffling inside each date; bootstrap over calls."""
    g = g[g.kind.isin([kind, "free"])]
    dates = [(q.kind.values == kind, q[how].values.astype(float)) for _, q in g.groupby("day") if q.kind.nunique() == 2]
    if not dates:
        return "no date has both"
    weight = np.array([c.sum() for c, _ in dates], float)

    def diff(sets):
        return np.average([v[c].mean() - v[~c].mean() for c, v in sets], weights=weight)

    real = diff(dates)
    null = np.array([diff([(rng.permutation(c), v) for c, v in dates]) for _ in range(10000)])
    boot = []
    for _ in range(4000):
        boot.append(diff([(np.r_[np.ones(c.sum(), bool), np.zeros((~c).sum(), bool)], np.r_[rng.choice(v[c], c.sum()), rng.choice(v[~c], (~c).sum())]) for c, v in dates]))
    lo, hi = np.quantile(boot, [.025, .975])
    return f"{100 * real:+.0f} points ({100 * lo:+.0f} to {100 * hi:+.0f}), one-sided p {(1 + np.sum(null <= real + 1e-12)) / 10001:.4f}, dates {len(dates)}"


for own, label in ((True, "Calls of the second wearer"), (False, "Other calls listed on the second tag, no verdict")):
    g = r[r.own == own]
    print(label, len(g))
    for how, text in (("strict", "same number of clicks"), ("loose", "any call not credited to the first wearer")):
        print(f"  {text}: " + ", ".join(f"{k} {int(q[how].sum())}/{len(q)}" for k, q in g.groupby("kind")))
        for kind in ("covered", "just after"):
            print(f"     {kind:10} against free: {compare(g, how, kind)}")
print(r[r.own].groupby(["day", "kind"]).strict.agg(["sum", "count"]).astype(int).to_string())
