"""Second program, no shared code: pandas resampling, plain correlation, chance by moving one whale by whole days or hours.
recount_again.py FILE.csv"""
import itertools
import sys

import numpy as np
import pandas as pd

d = pd.read_csv(sys.argv[1], low_memory=False)
d = d[(d["gps:satellite-count"] >= 5) & (d["manually-marked-outlier"].astype(str).str.lower() != "true")].dropna(subset=["location-lat"])
d["t"] = pd.to_datetime(d["timestamp"], format="mixed", utc=True)
tracks = {}
for w, q in d.sort_values("t").groupby("individual-local-identifier"):
    q = q.drop_duplicates("t").set_index("t")
    x = pd.DataFrame({"e": q["location-long"] * 111.195 * np.cos(np.radians(28)), "n": q["location-lat"] * 111.195})
    for _ in range(5):                                                         # single fixes off by an impossible distance on both sides
        s = np.hypot(x.e.diff(), x.n.diff()) / np.maximum(x.index.to_series().diff().dt.total_seconds() / 3600, .1)
        x = x[~((s > 15) & (s.shift(-1) > 15))]
    hours = pd.date_range(x.index[0].ceil("h"), x.index[-1].floor("h"), freq="h")
    i = x.reindex(x.index.union(hours)).interpolate("time").reindex(hours)
    f = x.index.to_series()
    before, after = f.reindex(f.index.union(hours)).ffill().reindex(hours), f.reindex(f.index.union(hours)).bfill().reindex(hours)
    i[(after - before).dt.total_seconds().to_numpy() > 5400] = np.nan
    v = i.shift(-1) - i
    tracks[w] = (i, v - .9397 * v.shift(1) + .2536 * (v.shift(1) + v.shift(2) + v.shift(3)) / 3)
rng, near = np.random.default_rng(6), {}
for a, b in itertools.combinations(tracks, 2):
    (pa, na), (pb, nb) = tracks[a], tracks[b]
    j = pa.index.intersection(pb.index)
    if len(j):
        D = np.hypot(pa.e[j] - pb.e[j], pa.n[j] - pb.n[j])
        x = pd.concat([na.loc[j], nb.loc[j]], axis=1).to_numpy()
        ok = np.isfinite(x).all(1) & (D < 5).to_numpy()
        if ok.sum() >= 10:
            near[a, b] = (x, ok)
def agree(x, y): return (x * y).sum() / np.sqrt((x * x).sum() * (y * y).sum())
for (a, b), (x, ok) in near.items():
    null = []
    for s in range(12, len(x) - 12):
        y = np.roll(x[:, 2:], s, 0)
        k = ok & np.isfinite(y).all(1)
        if k.sum() > .5 * ok.sum():
            null.append(agree(x[k, :2], y[k]))
    print(f"{a} - {b}: {ok.sum()} hours, {agree(x[ok, :2], x[ok, 2:]):+.3f}; the second moved by 12 hours or more: {np.mean(null):+.3f}, largest of {len(null)}: {max(null):+.3f}")
