"""Independent rational chord calculation and exact small deletion tests."""
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
from random import Random
import runpy
import sys

here = Path(__file__).parent
ex = runpy.run_path(str(here/'exclude.py'))
recount = runpy.run_path(str(here/'recount.py'))['table']
components = runpy.run_path(str(here/'hit.py'))['connected']


def brute(edges):
    vertices = sorted({i for edge in edges for i in edge})
    for n in range(len(vertices)+1):
        good = [s for s in combinations(vertices,n)
                if all(set(s).intersection(e) for e in edges)]
        if good:
            family = list(map(set,good))
            return good[0],set.intersection(*family),set.union(*family)


def tests():
    rng = Random(3389)
    for _ in range(400):
        n = rng.randrange(1,11)
        edges = {tuple(sorted(rng.sample(range(n),rng.randrange(1,min(3,n)+1))))
                 for j in range(rng.randrange(21))}
        assert ex['solve'](ex['prune'](edges)) == brute(edges)
    for v,a in [(5,2),(10,10)]:
        L,K = ex['limits'](v,a)
        for r in (2,4):
            for sign in (-1,1):
                for delta in [F(-1,10**10),0,F(1,10**10)]:
                    for duration in [0, 1500]:
                        y = sign*(r + L*duration + delta)
                        marks = [(1,F(duration)-y/2,F(duration)+y/2),(0,F(0),F(0))]
                        assert bool(ex['enumerate_conflicts'](marks,v,a)[0][r]) == (delta>0)
                    # The midpoint deviation bound for 2 x 100 ms is 5*K ms.
                    y = sign*(r+5*K+delta)
                    marks = [(0,F(0),F(0)),(1,100-y/2,100+y/2),(2,F(200),F(200))]
                    assert bool(ex['enumerate_conflicts'](marks[::-1],v,a)[1][r]) == (delta>0)
        # Saturating lag slope, adversarial endpoint errors.
        for _ in range(100):
            marks = []
            for i in range(6):
                m = F(150*i)
                y = m*L
                ea,eb = [F(rng.randrange(-500,501),1000) for _ in range(2)]
                marks.append((i,m-y/2+ea,m+y/2+eb))
            p,t = ex['enumerate_conflicts'](marks,v,a)
            assert not p[2] and not t[2]
    print('400 small hypergraphs, equality and order tests, 200 noisy curves passed')


def independent(m,v,a):
    # Seconds throughout. Integrate the unsaturated and flat segments separately.
    L = F(v,750)
    K = (a+F(v*v,1000))/(750-F(v,2))
    times = [(x+y)/2000 for _,x,y in m]
    lags = [(y-x)/1000 for _,x,y in m]
    order = sorted(range(len(m)),key=times.__getitem__)
    pairs = {2:{},4:{}}
    triples = {2:{},4:{}}
    for i,j in combinations(order,2):
        seen = abs(lags[i]-lags[j]) - L*(times[j]-times[i])
        for r in pairs:
            if 1000*seen > r:
                pairs[r][tuple(sorted((i,j)))] = 1000*seen-r
    spans = {}
    for i,k in combinations(order,2):
        dt = times[k]-times[i]
        if dt > 0:
            s = min(F(1),2*L/(K*dt))
            spans[i,k] = K*dt*s*s/2+2*L*(1-s)
    for i,j,k in combinations(order,3):
        h,g = times[j]-times[i],times[k]-times[j]
        if h == 0 or g == 0:
            continue
        left = (lags[j]-lags[i])/h
        right = (lags[k]-lags[j])/g
        dif = abs(left-right)-spans[i,k]
        if dif <= 0:
            continue
        err = dif*1000/(1/h+1/g)
        for r in triples:
            if err > r:
                triples[r][tuple(sorted((i,j,k)))] = err-r
    return pairs,triples


def main(folder):
    tests()
    second = recount(folder)
    for m,pool,counts in ex['rebuild'](folder):
        assert next(second) == (m,pool)
        for v,a in [(5,2),(10,10)]:
            p,t = independent(m,v,a)
            assert (p,t) == ex['enumerate_conflicts'](m,v,a)
            for r in (2,4):
                for units in [list(range(len(m))), [key[::2] for key,_,_ in m]]:
                    for family in [set(p[r]),set(p[r])|set(t[r])]:
                        edges = ex['prune'](ex['collapse'](family, units))
                        best,must,may = ex['solve'](edges)
                        pack = ex['disjoint'](edges)
                        assert len(set().union(*map(set,pack))) == sum(map(len,pack))
                        assert len(pack)<=len(best)
                        # Exhaust each component by deletion size.
                        parts = [brute(group) for group in components(edges)]
                        assert tuple(sorted(i for b,_,_ in parts for i in b)) == best
                        assert set().union(*(x for _,x,_ in parts)) == must
                        assert set().union(*(x for _,_,x in parts)) == may
                print('verified both units and both models:',len(m),v,a,r/4,len(p[r]),len(t[r]),flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    main(Path(sys.argv[1]))
