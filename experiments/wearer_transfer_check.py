"""T-945. Separate feature implementation and raw-unit QR on shared selected windows."""
from collections import Counter, defaultdict
from itertools import pairwise
from math import cos, degrees, dist, fsum, hypot, log, log1p, remainder, sin, tau
from pathlib import Path
from statistics import median
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import wearer_transfer as main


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


def row(p,a,raw,acc,past):
    ix=slice(0,61) if past else slice(60,121)
    sec=main.SEC
    opening=[log(sum(call.gaps[:3])/sec) for call in (p,a)]
    x=[1.,log((a.start-p.start)/sec),*opening]
    for j,seq in enumerate(raw[:,ix]):
        steps=[b-a for a,b in pairwise(seq)]
        if j:
            steps=[degrees(remainder(t,tau)) for t in steps]
        if j==3:
            x.extend((sin(seq[-1]),cos(seq[-1])))
        else:
            x.append(degrees(seq[-1]) if j else seq[-1])
        x.extend([fsum(steps),fsum(map(abs,steps))])
    previous,total,peak=measures(acc[ix])
    x.extend([total,peak,*previous])
    x.append(log(p.gaps[0]/sec))

    gaps=[log(t/sec) for t in a.gaps[:3]]
    history=x+sorted(gaps)+[opening[-1]*opening[-1]]
    return history,gaps,measures(acc[60:121] if past else acc[121:])[0][0]


def fit(x,y):
    sd=x.std(0)
    sd[sd<1e-12]=1.
    sd[0]=0.
    q,r=np.linalg.qr(np.vstack([x,np.sqrt(10.)*np.diag(sd)]))
    return np.linalg.solve(r,q[:len(y)].T@y)


def check(source,first):
    kept={}
    for item in source:
        kept.setdefault(item[2].row if first else item[3].row,item)
    rows=list(kept.values())
    counts=Counter(t[1] for t in rows)
    for label,result,n,prev,ids,_ in main.evaluate(source,first):
        _,phase,view=label
        h,g,y=map(np.asarray,zip(*(row(*r[2:],phase=="before") for r in rows)))
        x=np.c_[h,g[:,0]]
        split={"original":main.TAGS,"alternate":main.ALT,"omitted":main.OMITTED}[view]
        groups=defaultdict(list)
        for i,(d,tag,*_) in enumerate(rows):
            if tag in split and counts[tag]>=2:
                groups[d].append(i)
        assert sum(map(len,groups.values()))==n
        assert len({rows[i][2].row for ix in groups.values() for i in ix})==prev
        assert len({rows[i][2].identity for ix in groups.values() for i in ix})==ids
        checks=[]
        for d,test in sorted(groups.items()):
            exclude={rows[i][2].identity for i in test}
            train=[j for j,t in enumerate(rows) if t[0]!=d and t[1] in main.TAGS]
            keep=[j for j in train if rows[j][2].identity not in exclude]
            b0,b1=fit(h[train],y[train]),fit(x[train],y[train])
            b2,b3=fit(h[keep],y[keep]),fit(x[keep],y[keep])
            fixed=median(y[keep])
            loss=[]
            for i in test:
                pred=lambda v: np.append(h[i],v)@b3
                order=fsum(map(pred,g[i]))/3
                others=[abs(pred(g[j,0])-y[i]) for j in test if i!=j and rows[i][1]==rows[j][1]]
                scores=[h[i]@b0,x[i]@b1,h[i]@b2,x[i]@b3,order,fixed]
                loss.append([*(abs(z-y[i]) for z in scores),fsum(others)/len(others)])
            checks.append([*np.mean(loss,0),b3[-1]*x[keep,-1].std()])
        np.testing.assert_allclose(result,checks,atol=1e-9,rtol=0.)
        print("checked",*label,n,len(groups),"max error",np.max(abs(result-checks)))


if __name__=="__main__":
    source=list(main.cases(*sys.argv[1:]))
    for first in (False,True):
        check(source,first)
