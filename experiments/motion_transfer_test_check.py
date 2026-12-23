"""T-936. Separate feature implementation and raw-unit QR on shared selected windows."""
from collections import Counter, defaultdict
from itertools import pairwise
from math import cos, degrees, dist, fsum, hypot, log, log1p, remainder, sin, tau
from pathlib import Path
from statistics import median
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import motion_transfer_test as main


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


def row(p,a,raw,acc):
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
    x.append(log(p.gaps[0]/sec))
    old=x+[log((a.gaps[1]+a.gaps[2])/sec)]
    gaps=[log(t/sec) for t in a.gaps[:3]]
    new=x+sorted(gaps)+[opening[-1]*opening[-1]]
    models=[old,old+[gaps[0]],new]+[new+[gap] for gap in gaps]
    return models,measures(acc[121:])[0][0]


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
    values,targets=zip(*(row(*r[2:]) for r in rows))
    models=list(map(np.asarray,zip(*values)))
    y=np.asarray(targets)
    for label,result,n,prev,_ in original:
        _,_,view=label
        split={"original":main.TAGS,"alternate":main.ALT,"omitted":main.OMITTED}[view]
        groups=defaultdict(list)
        for i,(d,tag,*_) in enumerate(rows):
            if tag in split and counts[tag]>=2:
                groups[d].append(i)
        assert sum(map(len,groups.values()))==n
        assert len({rows[i][2].row for ix in groups.values() for i in ix})==prev
        checks=[]
        for d,test in sorted(groups.items()):
            train=[j for j,t in enumerate(rows) if t[0]!=d and t[1] in main.TAGS]

            def score(ix):
                daily=[]
                coeffs=[fit(x[ix],y[ix]) for x in models]
                for i in test:
                    preds=[x[i]@b for x,b in zip(models,coeffs)]
                    preds.append(fsum(preds[-3:])/3)
                    daily.append(abs(np.asarray(preds)-y[i]))
                return [*np.mean(daily,0),coeffs[3][-1]*models[3][ix,-1].std()]

            checks.append(score(train))
            if view=="omitted":
                ids={rows[i][2].identity for i in test}
                subset=[j for j in train if rows[j][2].identity not in ids]
                print("posthoc wearer exclusion",*label,d,len(train),len(subset),
                      *np.round(score(subset),10))
        np.testing.assert_allclose(result,checks,atol=1e-9,rtol=0.)
        print("checked",*label,n,len(groups),"max error",np.max(abs(result-checks)))


if __name__=="__main__":
    for rows,linear in main.datasets(*sys.argv[1:]):
        for first in (False,True):
            check(rows,first,linear)
