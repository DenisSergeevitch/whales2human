"""Descriptive timing cue in TBB/Sam and its out-of-pair checks."""
from collections import Counter
from pathlib import Path
import sys
import numpy as np
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parent))
import contact_signals as study  # noqa: E402

root,hist,out = map(Path,sys.argv[1:])
tags = study.streams(root/study.TIMES)
duet = pd.read_csv(out/"duet.csv")
def peak(g):
    return g.index(max(g))+1 if g.count(max(g)) == 1 else 0
rows=[]
for tag,block in tags.items():
    for a in block:
        if a.kind!="5R1" or a.n!=5:
            continue
        paired=a.code in set(duet.source)|set(duet.other)
        rows.append(dict(tag=tag,name=a.name,code=a.code,wearer=a.wear,paired=paired,
                         valid=a.ok,peak=peak(a.g),first_gt_second=a.g[0]>a.g[1]))
tab=pd.DataFrame(rows)
tab.to_csv(out/"longest.csv",index=False)
print("TBB and Sam, total and eligible")
key=["tag","name","wearer","paired"]
which=tab[tab.name.isin(["TBB","SAM"])]
print(which.groupby(key).valid.agg(["sum","count"]))
ok=tab[tab.valid & tab.peak.ne(0)]
cand=ok[ok.name.isin(["TBB","SAM"])]
print(pd.crosstab([cand[k] for k in key],cand.peak))
print(cand.groupby(key).first_gt_second.sum())
print("all focal",pd.crosstab([ok[ok.wearer].tag,ok[ok.wearer].name],ok[ok.wearer].peak))
ref=study.known(hist)
old=pd.DataFrame([(date,u,i,k,peak(g)) for (t,u,i),v in ref.items() if t=="5R1" and len(v)>=3
                  for date,k,g in v],columns=["day","unit","id","code","peak"])
old.to_csv(out/"historical-longest.csv",index=False)
print(pd.crosstab([old.unit,old.id],old.peak))
test=pd.read_csv(out/"identity.csv",dtype={"caller":str,"rival":str})
test=test[test.kind.eq("5R1")&test.both.eq(1)].copy()
def mode(v):
    count=Counter(x for x in v if x)
    if not count:
        return None
    best=count.most_common()
    return None if len(best)>1 and best[0][1]==best[1][1] else best[0][0]
def assign(r):
    lib=old[(old.day!=r.day) & (old.unit==r.unit)]
    a,b=[mode(lib[lib.id==animal].peak) for animal in (r.caller,r.rival)]
    g=old.loc[old.code==r.code,"peak"].item()
    if not a or not b or not g or a==b:
        return .5
    return .5+.5*((a==g)-(b==g))
test["cue"]=[assign(r) for r in test.itertuples()]
v=test.groupby(["day","pair","caller"])[["shape","cue"]].mean().groupby(level=[0,1]).mean()
print(v)
print(v.groupby(level=0).mean().mean())
