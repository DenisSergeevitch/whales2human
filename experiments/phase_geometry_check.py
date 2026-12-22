"""Verify T-927 with intersections of nearest-marker regions and raw-unit fits."""
from contextlib import redirect_stdout
from fractions import Fraction as F
from io import StringIO
from itertools import accumulate,product
from pathlib import Path
from statistics import median
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import phase_geometry as model


def pieces(grid):
    # Each mark owns a region extending to the two adjacent midpoints.
    for i,mark in enumerate(grid):
        if i:
            yield (mark+grid[i-1])/2,mark,-1,mark
        if i+1<len(grid):
            yield mark,(mark+grid[i+1])/2,1,-mark


def check(g,t):
    n = len(g)
    actual = [F(v*n,sum(g)) for v in accumulate(g,initial=0)]
    regular = list(map(F,range(n+1)))
    phase = F(t*n,sum(g))%n
    def nearest(grid):
        return min(abs(x-phase) for x in grid)
    y = nearest(regular)-nearest(actual)
    assert y==model.advantage(g,t)
    mu,m,p = model.geometry(g)
    prob,area,total,below,above = [F(0)]*5
    for x,z in product(pieces(regular),pieces(actual)):
        start,end = max(x[0],z[0]),min(x[1],z[1])
        if end<=start:
            continue
        slope,offset = x[2]-z[2],x[3]-z[3]
        def length_positive(a,b):
            if not a:
                return end-start if b>0 else F(0)
            root = min(end,max(start,F(-b,a)))
            return end-root if a>0 else root-start
        total += end-start
        area += (end-start)*(slope*(start+end)/2+offset)
        prob += length_positive(slope,offset)
        above += length_positive(slope,offset-m)
        below += length_positive(-slope,m-offset)
    assert total==n and prob/n==p and area/n==mu
    assert 2*above<=n and 2*below<=n
    return float(y),float(mu),float(m),float(p)


def signal(q,c,k):
    g,h = np.array(q.p.gaps,float),np.array(c.a.gaps,float)
    if not k:
        return -abs(g[1]/sum(g[:2])-h[1]/sum(h[:2]))
    u,v = (np.cumsum(z[:-1])/sum(z) for z in (g,h))
    return -np.min(abs(u[:,None]-v),axis=0).mean()


def compare(data,k,mode):
    keep = model.panel(data,mode)
    pool = model.panel(data,"all") if mode=="extra" else keep
    def row(c):
        g = c.p.gaps if k else c.p.gaps[:2]
        y,mu,m,p = check(g,c.b.start-c.p.end)
        return y,np.array([1.,*model.history(c.p,c.a),mu,m,p,signal(c,c,k)])
    table = {c:row(c) for c in pool}
    scores = []
    for day in sorted({c.day for c in keep}):
        test = [c for c in keep if c.day==day]
        y,x = map(np.array,zip(*(table[c] for c in pool if c.day!=day)))
        def fit(a):
            scale = a.std(axis=0)
            penalty = np.sqrt(10)*np.where(scale<1e-12,1,scale)
            penalty[0] = 0.
            return np.linalg.lstsq(np.vstack((a,np.diag(penalty))),
                                   np.r_[y,np.zeros(a.shape[1])],rcond=None)[0]
        b,v,h,j = fit(x[:,:-4]),fit(np.c_[x[:,:-4],x[:,-1]]),fit(x[:,:-1]),fit(x)
        losses = []
        for case in test:
            z,q = table[case]
            donors = [abs(np.r_[q[:-4],signal(case,c,k)]@v-z) for c in test if c!=case]
            losses.append([abs(q[:-4]@b-z),abs(np.r_[q[:-4],q[-1]]@v-z),np.mean(donors),
                           abs(median(y)-z),abs(z),abs(q[-3]-z),abs(q[:-1]@h-z),abs(q@j-z)])
        scores.append(np.mean(losses,axis=0))
    with redirect_stdout(StringIO()):
        baseline = model.evaluate(data,k,mode)[0][:,:8]
    np.testing.assert_allclose(scores,baseline,atol=1e-9,rtol=0)
    print(k,mode,baseline.size,"losses",np.max(abs(scores-baseline)))


def main(folder):
    for n in (2,3,4):
        for g in product(range(1,6),repeat=n):
            check(g,sum(g)+1)
    uneven=(1,1,1,97)
    check(uneven,20)
    print("uneven example",model.geometry(uneven))
    data = list(model.collect(folder))
    for k in (0,1):
        for mode in ("screen","extra","all"):
            compare(data,k,mode)


if __name__=="__main__":
    main(Path(sys.argv[1]))
