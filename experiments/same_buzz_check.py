"""Rebuild T-1248 eligibility by a table join, refit by augmented least squares."""
import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import rdata

path = Path(sys.argv[1])
assert hashlib.sha256(path.read_bytes()).hexdigest() == (
    "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb")
m = rdata.read_rda(path)["mtab"]
tables = []
for name in "sw05_199a sw05_199b sw05_199c sw17_182a sw17_182b sw17_186a sw17_186b".split():
    g = m[m.Tag_ID == name].copy()
    t = np.rint(g.Start_UTC.to_numpy(float)*1000).astype(int)
    assert (np.diff(t)==60000).all()
    v = g[["depth_first","fl_rate","RC_prop","BUZZ_prop","nBUZZ"]].astype(float)
    v.columns = ["z","s","r","b","n"]
    v["base"] = (g.Session=="Baseline").astype(float)
    valid = np.isfinite(v).all(axis=1) & (v.base == 1)
    f = pd.DataFrame(dict(tag=name[-4:],group=int(name[-4:-1]),t=t,z=v.z,
                          row=g.index.astype(int),cue=g.index.astype(int).to_numpy()))
    f["cue"] = f.row.shift()
    for k in range(1,6):
        f[f"d{k}"] = v.z.diff().shift(k-1)
        for col in "srb":
            f[f"{col}{k}"] = v[col].shift(k)
        f[f"x{k}"] = (v.n.shift(k)>0).astype(int)
    peak = ((v.s.diff()>=2) & (v.s.diff(-1)>=2)).astype(int)
    f["y"] = peak-peak.shift(-1)
    f["follow"] = ((v.base==1) & np.isfinite(v.s)).rolling(3).sum().shift(-2)==3
    tables.append(f[(valid.rolling(5).sum().shift()==5) & np.isfinite(f.z)])

v = pd.concat(tables)
# Two candidate minute buckets cover all possible lags.
b = v[v.z>=20].copy()
b["slot"] = (b.t-30000)//60000
a = v.assign(slot=v.t//60000)
ab = b.merge(pd.concat([a,a.assign(slot=a.slot+1)]),on=["group","slot"],suffixes=("B","A"))
ab["lag"] = (ab.tB-ab.tA)/1000
ok = (ab.tagA!=ab.tagB) & (ab.lag>=30) & (ab.lag<90)
ab = ab[ok].sort_values(["lag","tagA"]).drop_duplicates("rowB")
d = ab[(ab.x2A==0) & ab.followB].copy().set_index("rowB").sort_index()
saved = pd.read_csv(sys.argv[2]).set_index("start").sort_index()
assert d.index.equals(saved.index)
for first, second in [("cueA","cue"),("x1A","x"),("yB","y"),("group","group")]:
    assert (d[first]==saved[second]).all()

def cols(role):
    return ["z"+role]+[f"{k}{i}{role}" for k in "dsrbx" for i in range(1,6)
                       if not (role=="A" and i==1 and k in "rbx")]


d["gap"] = abs(d.zA-d.zB)
h = cols("B")
c = h+cols("A")+["gap","lag"]
for group in d.group.unique():
    train = d.group!=group
    for model, fields, target in [("H",h,"yB"),("C",c,"yB"),("q",c,"x1A")]:
        X = d[fields].to_numpy(float)
        sd = X[train].std(0)
        sd[sd == 0] = 1
        z = (X-X[train].mean(0))/sd
        design = np.column_stack([np.ones(len(d)),z])
        penalty = np.eye(design.shape[1])[1:]*np.sqrt(10)
        w = np.linalg.lstsq(np.vstack([design[train],penalty]),
                            np.r_[d.loc[train,target],np.zeros(len(fields))],rcond=None)[0]
        d.loc[~train,model] = design[~train]@w
d["q"] = d.q.clip(0,1)
d["F"] = d.C+(d.x1A-d.q)/20
np.testing.assert_allclose(d[["H","C","q","F"]],saved[["H","C","q","F"]],atol=1e-8,rtol=0)
print(d[["H","C","F"]].sub(d.yB,axis=0).pow(2).groupby(d.group).mean().mean())
d["buzz"] = d.b1B+d.b2B>0
d["rise"] = d.s1B>d.s2B
assert ((~d.buzz & ~d.rise)==saved.quiet).all()
print(pd.crosstab([d.buzz,d.rise,d.x1A],d.yB))
for sub in [d,d.sort_values(["tB","tagB"]).drop_duplicates("cueA")]:
    means = sub.groupby(["group","x1A"]).yB.mean().unstack()
    print(pd.crosstab(sub.x1A,sub.yB), (means[1]-means[0]).mean())
