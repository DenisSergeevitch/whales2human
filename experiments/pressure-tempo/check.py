"""Second calculation, by rank. Usage: check.py S19A.csv S06_DIR  (pandas, SciPy)"""
import glob
import sys

import numpy as np
import pandas as pd
from scipy.io import loadmat
from scipy.stats import kendalltau

d = pd.read_csv(sys.argv[1])
d = d[(d.Tag != "sw133b") & (d.Focal == 1)].reset_index(drop=True)
clicks = d[[f"ICI{k}" for k in range(1, 41)]].fillna(0).values
twice = set()
for (first, one), (second, two) in [(x, y) for x in d.groupby("Tag") for y in d.groupby("Tag") if x[0] < y[0]]:
    if first[:-1] == second[:-1]:
        same = [(i, j) for i in one.index for j in two.index if np.abs(clicks[i] - clicks[j]).max() < .002]
        lag = {p: d.TsTo[p[0]] - d.TsTo[p[1]] for p in same}
        twice |= {k for p in same if abs(lag[p] - np.median(list(lag.values()))) < 1 for k in p}
print("codas credited to two wearers, rows removed", len(twice))
d = d.drop(index=list(twice))
d = d[~d.guy_coda_type.str.endswith("i")].copy()
d["day"] = d.Date.str.replace("מרץ", "03").str.replace("מאי", "05")
d["rhythm"] = d.guy_coda_type.str.replace(r"R\d$", "R", regex=True)
d["depth"] = np.nan
for tag, rows in d.groupby("Tag"):
    m = loadmat(glob.glob(f"{sys.argv[2]}/*_{tag[2:]}prh*.mat")[0])
    at = np.arange(len(m["p"])) / m["fs"][0, 0]
    d.loc[rows.index, "depth"] = np.interp(rows.TsTo, at, m["p"][:, 0], right=np.nan).clip(0)
d = d.dropna(subset=["depth"])
d["pressure"] = np.log10(1 + d.depth / 10)
rows = []
for (day, _, _), g in d.groupby(["day", "Tag", "rhythm"]):
    if len(g) >= 8 and g.pressure.std() >= .1:
        rows.append((day, kendalltau(g.depth, g.Duration)[0], ((g.pressure - g.pressure.mean()) ** 2).sum()))
r = pd.DataFrame(rows, columns=["day", "tau", "w"])
v = (r.tau * r.w).groupby(r.day).sum() / r.w.groupby(r.day).sum()
random = np.random.RandomState(3)
null = np.abs((random.choice([-1, 1], (200000, len(v))) * v.values).mean(1))
print("by date", v.round(3).to_dict())
print(f"mean tau {v.mean():+.4f}  p {np.mean(null >= abs(v.mean()) - 1e-12):.4f}  dates {len(v)}  strata {len(r)}")
