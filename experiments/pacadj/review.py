"""Post hoc paired counts and weighting diagnostics on the unchanged main roster."""
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.special import expit
from scipy.stats import binomtest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score

paths = sys.argv[1:]
cells = Counter()
for day, seq in score.support.sessions(*paths, Counter()):
    for typ, _, a, b in score.support.match(seq, Counter()):
        middle = seq[b[3]+1][1]
        assert b[4] == b[3]+2
        cells["unknown"] += middle == "#N/A"
        cells[middle == typ, seq[b[4]][1] == typ] += 1
print("untyped middle", cells["unknown"])
for matched in (True, False):
    print("middle matches", matched, "end repeats / total", cells[matched,True],
          sum(cells[matched,x] for x in (False,True)))

day, typ, z, adj, y = map(np.array,zip(*score.panel(paths,False)))
assert (adj[::2]==1).all() and (adj[1::2]==0).all()
a,b = y[::2],y[1::2]
wins, losses = int(sum(a>b)),int(sum(a<b))
print("sets adjacent interrupted",len(a),sum(a),sum(b))
print("discordant",wins,losses,"nominal exact p %.6f"%binomtest(wins,wins+losses).pvalue)
diffs = [((a-b)[day[::2]==d]) for d in np.unique(day)]
for label,group in [("small",[v for v in diffs if len(v)<=2]),("all",diffs)]:
    print(label,"dates",len(group),"sum of date differences %.6f"%sum(v.mean() for v in group))

years = np.array([d[:4] for d in day])
loss = np.empty((len(day),2))
for yr in np.unique(years):
    train = years != yr
    print("test",yr,"training share from 2000 %.6f"%np.mean(years[train]=="2000"))
    sd = z[train].std(axis=0)
    x = np.column_stack([np.ones(len(day)),(z-z[train].mean(axis=0))/np.where(sd==0,1,sd),
                         typ[:,None]==np.unique(typ[train])])
    for i,design in enumerate([x,np.column_stack([x,adj])]):
        w = score.fit(design[train],y[train])
        loss[~train,i] = (expit(design[~train]@w)-y[~train])**2
date_loss = np.array([loss[day==d].mean(axis=0) for d in np.unique(day)])
for label,values in [("pooled",loss),("equal dates",date_loss)]:
    base,full = values.mean(axis=0)
    print(label,"Brier %.8f %.8f gain percent %.5f"%(base,full,100*(1-full/base)))
