"""Post hoc witnesses with a finite third-receiver distance."""
from fractions import Fraction
from itertools import combinations
import numpy as np
from trees import allowed, roots, costs


def exact_panels(sites):
    """Exact squared distances to each candidate, based on the projected decimals."""
    points = [[Fraction(str(float(x))) for x in p] for p in sites]
    norm = lambda x: sum(s*s for s in x)
    for p in points:
        yield p
    for a,b in combinations(points,2):
        yield [(u+v)/2 for u,v in zip(a,b)]
    for a,b,c in combinations(points,3):
        (x,y,p),(u,v,q) = [(2*(z[0]-a[0]),2*(z[1]-a[1]),norm(z)-norm(a)) for z in (b,c)]
        det = x*v-u*y
        if (det*det <= Fraction(1,10**20)*(x*x+y*y)*(u*u+v*v)):
            continue
        yield [(p*v-q*y)/det,(x*q-u*p)/det]


def finite_reach(sites,panel,m,parents,scores):
    points = [[Fraction(str(float(x))) for x in p] for p in sites]
    subsets = set()
    for a in exact_panels(sites):
        d = [sum((x-y)**2 for x,y in zip(p,a)) for p in points]
        if sorted(d)[2] < Fraction(9999,1000)**2:
            subsets.add(tuple(i for i,v in enumerate(d) if v == min(d)))
    ok = np.array([[i in ids for ids in sorted(subsets)] for i in range(len(sites))])
    old, new = allowed(panel), allowed(ok)
    keys = [sum(1<<int(i) for i in np.flatnonzero(col)) for col in panel.T]
    print("finite reach witnesses",new[keys].sum(),"of",len(keys),"initial anchor sets")
    if not ok.any(1).all():
        print("finite reach: abstain, not all receivers covered")
        return
    if np.array_equal(old,new):
        value = scores[:,1]
    else:
        value = []
        for p in parents:
            r = roots(p)
            mask = np.zeros(len(p),int)
            np.bitwise_or.at(mask,r,1<<m)
            value.append(sum(costs(np.flatnonzero(r==i),p,m,ok)
                             for i in np.flatnonzero(~new[mask])))
        value = np.array(value)
    print("finite reach cuts",round(value.mean(),4),round(100*value.sum()/scores[:,0].sum(),4),"%")
