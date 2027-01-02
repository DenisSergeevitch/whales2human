"""Boundary-only losses and affine clock scales, after the primary test."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations,product
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fit import panel,best,CASES,MS


def losses(x,y,slope):
    for i,j in combinations(range(len(x)),2):
        u,v=x[j]-x[i],y[j]-y[i]
        yield (abs(v-u)-slope*(u+v))/4


def contiguous(x,y,case):
    maximum=0
    for i,j in product(range(len(x)),range(len(y))):
        k=min(len(x)-i,len(y)-j)
        for n in range(k,maximum,-1):
            if all(z<=case.err for z in losses(x[i:i+n],y[j:j+n],case.slope())):
                maximum=n
                break
    return maximum


def interval(x,y,case,sigma):
    c,v=case.sound,case.speed
    a=F(c-v,c+v)**2
    budget=2*(1+a)*sigma
    spans=[(x[j]-x[i],y[j]-y[i]) for i,j in combinations(range(len(x)),2)]
    lo=max((a*u-budget)/v for u,v in spans)
    hi=min((u+budget)/(a*v) for u,v in spans)
    assert hi>0
    return lo,hi


def run(data,case):
    totals=Counter()
    internal=set()
    limits={}
    for g,rows in data.items():
        peak=F(0)
        for x,y in rows:
            n,m=len(x),len(y)
            k=len(best(x,y,case))
            r=contiguous(x,y,case)
            assert 1<=r<=k
            if r<k:
                internal.add(g)
            totals['internal links']+=int(r<k)
            totals['extra losses if boundary only']+=2*(k-r)
            floor=max(3,(3*min(n,m)+4)//5)
            totals['supported freely']+=int(k>=floor)
            totals['supported boundary']+=int(r>=floor)
            if n!=m:
                continue
            sigma=max(F(0),max(losses(x,y,case.slope())))
            peak=max(peak,sigma)
            lo,hi=interval(x,y,case,sigma)
            assert lo<=1<=hi and (not sigma or lo==1 or hi==1)
            lo,hi=interval(x,y,case,case.err)
            assert (k==n)==(lo<=1<=hi)
            for ppm in (0,20,1000,None):
                if ppm is None:
                    valid=lo<=hi
                    rate=hi
                else:
                    margin=F(ppm,1000000)
                    rate=min(hi,1+margin)
                    valid=max(lo,1-margin)<=rate
                if valid:
                    assert all(z<=case.err for z in losses(x,[t*rate for t in y],case.slope()))
                totals["incompatible ppm "+str(ppm)]+=not valid
        limits[g]=peak
    print("groups with unavoidable internal loss at optimum",len(internal))
    print(sorted(totals.items()))
    print("largest sigma ms, min and max on omission",
          *(float(t/MS) for t in (max(limits.values()),*sorted(limits.values())[-2:])))


if __name__=='__main__':
    data,skip,stats=panel(*sys.argv[1:])
    for key in ('main','peaks'):
        print(key)
        run(data,CASES[key])
