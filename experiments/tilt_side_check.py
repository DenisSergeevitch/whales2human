"""T-940. Scalar target, QR and explicit cue swaps after shared selection."""
from collections import Counter, defaultdict
from itertools import pairwise
from math import cos, degrees, fsum, log, remainder, sin, tau
from pathlib import Path
from statistics import median
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import tilt_side as main


def target(z):
    d=[abs(float(b)-float(a)) for a,b in pairwise(z[0,::10])]
    s=[abs(fsum(map(sin,z[1,i:i+10]))/10) for i in range(1,61,10)]
    count=sum((d[i]<d[i+1] and s[i]<s[i+1]) or (d[i]>d[i+1] and s[i]>s[i+1])
              for i in range(5))
    return fsum(d)/6,fsum(s)/6,count/5


def row(p,a,raw):
    sec=main.SEC
    opening=[log(sum(call.gaps[:3])/sec) for call in (p,a)]
    x=[1.,log((a.start-p.start)/sec),*opening]
    for j,seq in enumerate(raw[:,60:121]):
        steps=[b-a for a,b in pairwise(seq)]
        if j:
            steps=[degrees(remainder(t,tau)) for t in steps]
        if j==3:
            x.extend((sin(seq[-1]),cos(seq[-1])))
        else:
            x.append(degrees(seq[-1]) if j else seq[-1])
        x.extend([fsum(steps),fsum(map(abs,steps))])
    x.extend(target(raw[:,60:121]))
    ratios=[log(call.gaps[2]/call.gaps[0]) for call in (a,p)]
    cue=-abs(ratios[0]-ratios[1])
    return x+ratios+[cue],target(raw[:,121:])[-1]


def fit(x,y):
    sd=x.std(0)
    sd[sd<1e-12]=1.
    sd[0]=0.
    q,r=np.linalg.qr(np.vstack([x,np.sqrt(10.)*np.diag(sd)]))
    return np.linalg.solve(r,q[:len(y)].T@y)


def check(source,first,linear):
    original=list(main.evaluate(source,first,linear))
    kept={}
    for item in source:
        kept.setdefault(item[2].row if first else item[3].row,item)
    rows=list(kept.values())
    counts=Counter(t[1] for t in rows)
    x,y=map(np.asarray,zip(*(row(*r[2:]) for r in rows)))
    history=x[:,:-3]
    mismatch=np.c_[history,x[:,-1]]
    separate=x[:,:-1]
    for label,result,n,prev,swaps,_ in original:
        _,_,view=label
        split={"original":main.TAGS,"alternate":main.ALT,"omitted":main.OMITTED}[view]
        groups=defaultdict(list)
        for i,(d,tag,*_) in enumerate(rows):
            if tag in split and counts[tag]>=2:
                groups[d].append(i)
        assert sum(map(len,groups.values()))==n
        assert len({rows[i][2].row for ix in groups.values() for i in ix})==prev
        checks=[]
        exchanged=0
        for d,test in sorted(groups.items()):
            train=[j for j,t in enumerate(rows) if t[0]!=d and t[1] in main.TAGS]
            base,more,both,added=[fit(model[train],y[train])
                                  for model in (history,mismatch,separate,x)]
            middle=median(y[train])
            daily=[]
            for i in test:
                other=[]
                for j in test:
                    if j!=i and rows[i][1]==rows[j][1]:
                        alt=mismatch[i].copy()
                        alt[-1]=x[j,-1]
                        other.append(abs(alt@more-y[i]))
                exchanged+=len(other)
                daily.append([abs(history[i]@base-y[i]),abs(mismatch[i]@more-y[i]),
                              abs(middle-y[i]),fsum(other)/len(other),
                              abs(separate[i]@both-y[i]),abs(x[i]@added-y[i])])
            scale=x[train,-1].std()
            checks.append([*np.mean(daily,0),more[-1]*scale,added[-1]*scale])
        assert exchanged==swaps
        np.testing.assert_allclose(result,checks,atol=1e-9,rtol=0.)
        print("checked",*label,n,len(groups),exchanged,"max error",np.max(abs(result-checks)))


if __name__=="__main__":
    values=[]
    for rows,linear in main.datasets(*sys.argv[1:]):
        values.append({a.row:row(p,a,r)[1] for d,k,p,a,r in rows if k=="134a"})
        for first in (False,True):
            check(rows,first,linear)
    assert values[0].keys()==values[1].keys()
    print("posthoc 134a agreement changes",sum(v!=values[1][i] for i,v in values[0].items()),
          "of",len(values[0]))
