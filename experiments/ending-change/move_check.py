"""Second calculation of M1 and M4 with ranks. Usage: move_check.py S19A.csv S06_DIR"""
import glob
import sys

import numpy as np
import pandas as pd
from scipy.io import loadmat
from scipy.stats import rankdata

random = np.random.RandomState(21)
d = pd.read_csv(sys.argv[1])
gaps = [f"ICI{k}" for k in range(1, 41)]
own = d[(d.Tag != "sw133b") & (d.Focal == 1)]
drop = set()
for one, a in own.groupby("Tag"):
    for two, b in own.groupby("Tag"):
        if one < two and one[:-1] == two[:-1]:
            same = [(i, j) for i, u in zip(a.index, a[gaps].fillna(0).values) for j, v in zip(b.index, b[gaps].fillna(0).values) if np.abs(u - v).max() < .002]
            lag = np.array([d.TsTo[i] - d.TsTo[j] for i, j in same])
            drop |= {k for q, near in zip(same, np.abs(lag - np.median(lag)) < 1 if len(lag) else []) if near for k in q}
d = d.drop(index=list(drop))
d = d[(d.Tag != "sw133b") & d.Focal.notna()]
best = d.groupby("Tag").size().reset_index(name="n").assign(day=lambda x: x.Tag.str[:-1]).sort_values("n").groupby("day").Tag.last()
d = d[d.Tag.isin(best) & d.nClicks.between(4, 10) & ~d.guy_coda_type.str.endswith("i")]
parts = []
for (tag, kind, n), g in d.groupby(["Tag", "guy_coda_type", "nClicks"]):
    x = g[gaps[:n - 1]].values
    g = g[(x > 0).all(1) & (np.abs(x / np.median(x, axis=0) - 1) <= .5).all(1)]
    if len(g) >= 8:
        x = np.log(g[gaps[:n - 1]].values)
        o = np.log(np.exp(x[:, :-1]).mean(1))
        fit = np.polyfit(o, x[:, -1], 1)
        parts.append(g.assign(ending=(rankdata(x[:, -1] - np.polyval(fit, o)) - .5) / len(g)))
d = pd.concat(parts)


def rest(y, x):
    x = np.column_stack([np.ones(len(y))] + [rankdata(v) for v in x])
    y = rankdata(y)
    return y - x @ np.linalg.pinv(x) @ y


for label, who in (("M1 own calls", 1), ("M4 calls of others", 0)):
    real, null = [], []
    for tag, g in d[d.Focal == who].groupby("Tag"):
        if len(g) < 10:
            continue
        m = loadmat(glob.glob(f"{sys.argv[2]}/*_{tag[2:]}prh*.mat")[0])
        time = np.arange(len(m["p"])) / m["fs"][0, 0]
        at = lambda t: np.interp(t, time, m["p"][:, 0])
        row = []
        for shift in np.r_[0, random.uniform(60, 600, 300) * random.choice([-1, 1], 300)]:
            a, b = g.TsTo.values + shift, g.TsTo.values + g.Duration.values + shift
            ok = (a > 60) & (b + 30 < time[-1])
            if ok.sum() < 10:
                continue
            a, b = a[ok], b[ok]
            before, earlier = at(a) - at(a - 30), at(a - 30) - at(a - 60)
            row.append(np.corrcoef(rankdata(g.ending.values[ok]), rest(at(b + 30) - at(b), [before, before - earlier, at(a)]))[0, 1])
        real.append(row[0])
        null.append(np.array(row[1:]))
    fake = np.mean([random.choice(n, 4000) for n in null], axis=0)
    r = np.mean(real)
    print(f"{label}: r by ranks {r:+.3f}  p {(1 + np.sum(np.abs(fake - fake.mean()) >= abs(r - fake.mean()))) / 4001:.4f}  tags {len(real)}  above 0 {np.sum(np.array(real) > 0)}")
