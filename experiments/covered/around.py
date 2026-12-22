"""How far away is the nearest listed call of the first tag? And the tag pairs the test left out. After review.

Usage: python3 -I experiments/covered/around.py S19A.csv S06_DIR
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
depth = {}
for tag in d.Tag.unique():
    path = next(pathlib.Path(sys.argv[2]).glob(f"sw??_{tag[2:]}prh*.mat"), None)
    if path:
        m = scipy.io.loadmat(path, variable_names=["p", "fs"])
        fs, p = float(m["fs"].squeeze()), m["p"].ravel()
        depth[tag] = p[np.minimum(np.round(np.arange(int(len(p) / fs)) * fs).astype(int), len(p) - 1)]
written = pd.to_datetime(d.groupby("Tag").TagOnTime.first(), errors="coerce", dayfirst=True, format="mixed")


def look(a, b, offset, own, label):
    x, y = d[d.Tag == a], d[(d.Tag == b) & ((d.Focal == 1) | (not own))]
    z, listed = depth[a], x.TsTo.values
    on = y.TsTo.values + offset
    keep = (on >= 0) & (on < len(z) - 1)
    on, n = on[keep], y.nClicks.values[keep]
    at = z[on.astype(int)]
    near = np.abs(listed[:, None] - on).min(0)
    hit = ((np.abs(listed[:, None] - on) < 1) & (x.nClicks.values[:, None] == n)).any(0)
    span = (on >= listed.min()) & (on <= listed.max())
    print(f"{a} hears {b}, {label}, offset {offset:.1f} s, {'calls of the second wearer' if own else 'all calls'}")
    for name, m in (("2 to 200 m", (at >= 2) & (at <= 200)), ("200 to 400 m", (at > 200) & (at <= 400)), ("below 400 m", at > 400)):
        if m.any():
            q = near[m]
            print(f"  {name:12} listed {hit[m].sum():3}/{m.sum():3}, inside the annotated span of the first tag {span[m].sum():3}, nearest listed call: {np.min(q):.0f} to {np.max(q):.0f} s, median {np.median(q):.0f}, within 300 s for {np.sum(q <= 300)}")


for a, b in itertools.permutations(sorted(depth), 2):
    if a[:-1] != b[:-1]:
        continue
    x, y = d[d.Tag == a], d[d.Tag == b]
    i, j = np.nonzero((x.nClicks.values[:, None] == y.nClicks.values) & (np.abs(x[gaps].values[:, None] - y[gaps].values[None]).max(2) < .002))
    lag = x.TsTo.values[i] - y.TsTo.values[j]
    near = np.array([np.sum(np.abs(lag - v) < .5) for v in lag])
    if len(lag) and near.max() >= 5:
        for own in (True, False):
            look(a, b, np.median(lag[np.abs(lag - lag[near.argmax()]) < .5]), own, "clock from shared calls")
    else:
        w = (written[b] - written[a]).total_seconds()
        if np.isfinite(w):
            for own in (True, False):
                look(a, b, w, own, "LEFT OUT of the test, clock from written times")
        else:
            print(a, "hears", b, "LEFT OUT, no written time")
