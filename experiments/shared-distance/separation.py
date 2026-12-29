"""Strictly positive separation in the explicit direct-path examples."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from motion import C, V, LIMIT, domain, MS, panel


def motion(t,x,v):
    assert all(abs(x[i]-x[j]) <= v*abs(t[i]-t[j]) for i,j in combinations(range(len(t)),2))


def verify(times,lags,w,h,sigma,floor):
    # Measured arrival average fixed. First source 3 m outboard.
    x,y,u,v,events=[],[],[],[],[]
    for i,(a,b) in enumerate(times):
        p=max(floor,max(abs(d-h)-2*sigma-w[i][j] for j,d in enumerate(lags)))
        assert floor<=p<=LIMIT
        u.append(-p*C/2)
        v.append(p*C/2)
        left=lags[i]>h or (lags[i]==h and h<max(lags))
        source=u[i]-3 if left else v[i]+3
        e=(a+b-h-p)/2-F(3,C)
        x.append(e+abs(u[i]-source)/C)
        y.append(e+abs(v[i]-source)/C)
        assert min(x[i],y[i])-e==F(3,C)
        assert abs(x[i]-a)<=sigma and abs(y[i]-b+h)<=sigma
        events.append((e,left))
    motion(x,u,V)
    motion(y,v,V)
    events.sort()
    assert len({t for t,left in events})==len(events)
    return sum(a[1]==b[1] for a,b in zip(events,events[1:]))


def best(block,sigma):
    times,lags,w,a,b=domain(block,sigma)
    assert a<=b
    z=sorted(lags)
    candidates={a,b}
    candidates.update((u+v)/2 for u,v in zip(z,z[1:]) if a<=(u+v)/2<=b)
    results={}
    for key in ('any','single','mixed'):
        possible=[(min(LIMIT,2*sigma+min(abs(d-h) for d in lags)),-h)
                  for h in candidates if key=='any' or (z[0]<h<z[-1])==(key=='mixed')]
        if not possible:
            results[key]=F(0),0
            continue
        floor,minus_h=max(possible)
        turns=verify(times,lags,w,-minus_h,sigma,floor)
        results[key]=floor*C,turns
    return results


if __name__=='__main__':
    rows,skip=panel(*sys.argv[1:],quiet=True)
    for sigma in (MS/2,5*MS/2):
        solutions=[best(block,sigma) for block in rows.values()]
        print("ms, minimum free floor m, returns in free witnesses, blocks with returns",
              float(sigma/MS),float(min(x['any'][0] for x in solutions)),
              sum(x['any'][1] for x in solutions),sum(x['any'][1]>0 for x in solutions))
        for r in [1,5,10,20]:
            scores=Counter({k:0 for k in ('any','single','mixed','either')})
            for x in solutions:
                for k in x:
                    scores[k]+=x[k][0]>=r
                scores['either']+=min(x['mixed'][0],x['single'][0])>=r
            print('floor m',r,sorted(scores.items()))
