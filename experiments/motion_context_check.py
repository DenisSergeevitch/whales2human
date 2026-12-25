"""T-921. Independent feature calculation, explicit cue swaps and QR after shared selection."""
from collections import Counter, defaultdict
from itertools import pairwise
from math import cos, degrees, dist, fsum, hypot, log, log1p, remainder, sin, tau
from pathlib import Path
from statistics import median
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import motion_context as main


def measures(acc):
    distance=[dist(a,b) for a,b in pairwise(acc)]
    total=fsum(distance)
    radii=[dist(acc[0],a) for a in acc[1:]]
    areas=[]
    for a,b,c in zip(acc,acc[1:],acc[2:]):
        u,v,w=b-a
        r,s,t=c-b
        areas.append(hypot(v*t-w*s,w*r-u*t,u*s-v*r))
    scale=fsum(a*b for a,b in pairwise(distance))
    bound=median(radii[:30])
    return [max(radii)/total if total else 0.,
            1-dist(acc[0],acc[-1])/total if total else 1.,
            fsum(areas)/scale if scale else 0.,
            sum(v<=bound for v in radii[30:])/30.],log1p(total),log1p(max(distance))


def row(p,a,raw,acc,g):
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
    past,total,peak=measures(acc[60:121])
    x.extend([total,peak,*past])
    if g==0:
        x.extend((log(p.gaps[0]/sec),log((a.gaps[1]+a.gaps[2])/sec)))
    u,v,w=[log(t/sec) for t in a.gaps[:3]]
    cue=(u,-abs(opening[1]-opening[0]),w-v,-abs(w-u))[g]
    return x+[cue],measures(acc[121:])[0][g]


def fit(x,y):
    sd=x.std(0)
    sd[sd<1e-12]=1.
    sd[0]=0.
    q,r=np.linalg.qr(np.vstack([x,np.sqrt(10.)*np.diag(sd)]))
    return np.linalg.solve(r,q[:len(y)].T@y)


def check(source,first):
    original=list(main.evaluate(source,first))
    kept={}
    for item in source:
        kept.setdefault(item[2].row if first else item[3].row,item)
    rows=list(kept.values())
    counts=Counter(t[1] for t in rows)
    for label,result,n,prev,swaps,_ in original:
        _,view,key=label
        g=main.KEYS.index(key)
        x,y=map(np.asarray,zip(*(row(*r[2:],g) for r in rows)))
        groups=defaultdict(list)
        for i,(d,tag,*_) in enumerate(rows):
            if (tag in main.ALT)==(view=="alternate") and counts[tag]>=2:
                groups[d].append(i)
        assert sum(map(len,groups.values()))==n
        assert len({rows[i][2].row for ix in groups.values() for i in ix})==prev
        bounded=[]
        checks=[]
        exchanged=0
        for d,test in sorted(groups.items()):
            train=[j for j,t in enumerate(rows) if t[0]!=d and t[1] not in main.ALT]
            more=fit(x[train],y[train])
            history=fit(x[train,:-1],y[train])
            middle=median(y[train])
            daily=[]
            clipped=[]
            for i in test:
                other=[]
                bounded_other=[]
                for j in test:
                    if j!=i and rows[i][1]==rows[j][1]:
                        alt=x[i].copy()
                        alt[-1]=x[j,-1]
                        other.append(abs(alt@more-y[i]))
                        bounded_other.append(abs(np.clip(alt@more,0,1)-y[i]))
                exchanged+=len(other)
                pair=abs(np.clip([x[i]@more,x[i,:-1]@history],0,1)-y[i])
                clipped.append([*pair,fsum(bounded_other)/len(other)])
                daily.append([abs(x[i]@more-y[i]),abs(x[i,:-1]@history-y[i]),
                              abs(middle-y[i]),fsum(other)/len(other)])
            bounded.append(np.mean(clipped,0))
            checks.append([*np.mean(daily,0),more[-1]*x[train,-1].std()])
        print("posthoc clipped",*label,*np.round(np.mean(bounded,0),10))
        assert exchanged==swaps
        np.testing.assert_allclose(result,checks,atol=1e-9,rtol=0.)
        print("checked",*label,n,len(groups),exchanged,"max error",np.max(abs(result-checks)))


if __name__=="__main__":
    rows=list(main.cases(*sys.argv[1:]))
    check(rows,False)
    check(rows,True)
