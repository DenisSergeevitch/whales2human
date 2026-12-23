"""T-1248 post hoc comparison. Run after the primary checker on the same CSV."""
import runpy
import sys
from pathlib import Path

import numpy as np
import pandas as pd

source, decisions, output = sys.argv[1:]
tags = runpy.run_path(str(Path(__file__).with_name("same_buzz.py")))["load"](Path(source))
d = pd.read_csv(decisions).set_index("start")
assert d.index.is_unique
loc = {row: k for _, _, rows in tags.values() for k, row in enumerate(rows)}
for b, part in d.groupby("B"):
    t, v, rows = tags[b]
    j = part.index.map(loc).to_numpy()
    assert (rows[j] == part.index).all()
    # Same segment iff all intermediate boundaries pass the depth and mask tests.
    segment = np.cumsum(~((v[:, 5] == 1) & (v[:, 0] >= 20)))
    for name, values in dict(segment=segment[j], minute=j, depth=v[j, 0],
                             count=v[j-1, 1], rising=v[j-1, 1] > v[j-2, 1],
                             hunting=v[j-1, 4]+v[j-2, 4] > 0).items():
        d.loc[part.index, name] = values
d["caller"] = [tags[a][1][loc[r]+1, 0] for a, r in zip(d.A, d.cue)]
keys = ["group","A","B","segment","rising","hunting"]
m = d.reset_index()
edges = m[m.x==1].merge(m[m.x==0],on=keys,suffixes=("", "0"))
edges["gap"] = edges.minute0-edges.minute
edges = edges[edges.gap.abs().between(3,15)].copy()
edges["cost"] = ((edges.depth-edges.depth0).abs()+(edges.caller-edges.caller0).abs())/100
edges["cost"] += (edges["count"]-edges.count0).abs()/5 + edges.gap.abs()/15
edges = edges.sort_values(["cost","start","start0"])


def select(edges):
    taken, selected = set(), []
    for e in edges.itertuples():
        if e.start not in taken and e.start0 not in taken:
            selected.append(e.Index)
            taken.update([e.start,e.start0])
    return edges.loc[selected].copy()


def recount(earlier, minimum):
    # Rebuild candidates by walking the B grid, then choose minima one at a time.
    offers = {}
    for r, event in d[d.x==1].iterrows():
        _, v, rows = tags[event.B]
        a = tags[event.A][1]
        i = loc[r]
        for step in range(-15, 0 if earlier else 16):
            j = i+step
            if abs(step)<minimum or not 0<=j<len(rows) or rows[j] not in d.index:
                continue
            q = rows[j]
            other = d.loc[q]
            if other.x or other.A!=event.A:
                continue
            w = v[min(i,j):max(i,j)+1]
            if not ((w[:,5]==1) & (w[:,0]>=20)).all():
                continue
            def state(k):
                return (v[k-2:k,4].max()>0, v[k-1,1]-v[k-2,1]>0)
            if state(i)!=state(j):
                continue
            dz = abs(v[i,0]-v[j,0])+abs(a[loc[event.cue]+1,0]-a[loc[other.cue]+1,0])
            offers[r,q] = dz/100 + (abs(v[i-1,1]-v[j-1,1])/5+abs(step)/15)
    picked = []
    while offers:
        r,q = min(offers,key=lambda k:(offers[k],*k))
        picked.append((r,q))
        offers = {k:c for k,c in offers.items() if k[0]!=r and k[1]!=q}
    return picked


tables = []
for earlier, minimum in [(False,3),(True,3),(True,9)]:
    pool = edges[edges.gap<=-minimum] if earlier else edges
    p = select(pool)
    assert list(zip(p.start,p.start0)) == recount(earlier, minimum)
    p["diff"] = p.y-p.y0
    p["residual"] = p["diff"]-p.C+p.C0
    p["prior"] = p.pre-p.pre0
    p["unequal"] = p["diff"]!=0
    print("earlier only",earlier,"minimum",minimum,"marked, eligible, paired",int(d.x.sum()),pool.start.nunique(),len(p))
    print(pd.crosstab(p.group,p.y),pd.crosstab(p.group,p.y0))
    print(p.groupby("group").agg({"diff":"size","unequal":"sum","prior":"count"}))
    scores = p.groupby("group")[["diff","residual","prior"]].mean()
    print(scores,scores.mean(),(scores.sum()-scores)/2)
    print("median absolute gap minutes, B depth, A depth, strokes",
          p.gap.abs().median(),(p.depth-p.depth0).abs().median(),
          (p.caller-p.caller0).abs().median(),(p["count"]-p.count0).abs().median())
    print(p.loc[p["diff"]!=0,["start","start0","y","y0"]].head(3))
    p["earlier_only"] = earlier
    p["minimum"] = minimum
    tables.append(p)
pd.concat(tables).to_csv(output,index=False)
