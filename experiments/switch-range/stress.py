"""Post-score checks of positive alternatives and genuinely curved extrema."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bounds as b
from check import GRID, measured


def strict_pair():
    base = (F(3,11), F(6,11), F(11,16), F(11,18), F(11,18), F(11,15))
    choices = (b.chain(F(1,500),F(1,1000)), b.chain(F(1,1000),F(1,250)))
    gaps, acc, flux = [], [], []
    eps = F(1,1000)
    for signs in [(0,)*6, *product((-1,1),repeat=6)]:
        a,c,*x = (v+s*eps for v,s in zip(base,signs))
        q = b.chain(a,c)
        assert min(q) > 0 and b.det(q) and 0 < min(x) <= max(x) < 1
        target = (F(99,100),)*2
        (low,_),(high,_) = b.range_of_rates(q,x,target)
        rates = []
        for r in choices:
            rates.append(measured(q,x,r,target))
            f,d0,d1 = b.realize(q,x,r)
            flux.append(min(f+d0+d1))
            acc.append(min((d0,d1)[j%2][j]/(d0[j]+d1[j]) for j in range(4)))
        first,second = rates
        assert low <= second < first <= high
        gaps.append(first-second)
        if signs[0] == 0:
            print("strict pair at center",*rates,"gap",gaps[0])
            print("sharp interval at 99% retained-class floors",low,high)
            for j in range(75,101):
                k = F(j,100)
                (v,_),(w,_) = b.range_of_rates(q,x,(k,k))
                assert v == (3*k-2)/(3*k*k)
                assert w == (3*k-1)/(6*k*k)
            print("additional closed-form checks from 75% to 100%",26)
            corners = b.directions(*b.data(q,x))
            lo,l,u,hi = corners
            scores = [measured(q,x,b.posterior(a,t),None) for a,t in ((hi,lo),(u,l))]
            assert scores == [F(1,3),F(1,3)]
            print("simultaneous accuracy corners without floors",*scores)
    print("center and 64 signed corners, radius",eps)
    print(" smallest gap",min(gaps),float(min(gaps)))
    print(" smallest transition-specific accuracy",min(acc),float(min(acc)))
    print(" smallest miss/mark matrix entry",min(flux),float(min(flux)))
    assert min(flux) > 0 and min(acc) > F(99,100)


def curved(q,x):
    c,e,t,d = b.data(q,x)
    if d >= 0:
        return False
    answer = b.range_of_rates(q,x)
    if not answer:
        return False
    spans = b.edges(e,d,*b.directions(c,e,t,d))
    corners = [measured(q,x,b.posterior(a,b.evaluate(curve,a)),None)
               for left,right,curve in spans for a in (left,right)]
    (small,_),(large,_) = answer
    half_share_value = (1-b.det(b.add(c,e)))/2
    return small < min(corners) or max(corners) < large < half_share_value


def curvature():
    hits = sum(curved(b.chain(a,c),x)
               for a,c in product(GRID[1:-1],repeat=2) if a+c != 1
               for x in product(GRID,repeat=4))
    print("tables needing more than corners and any attainable half share",hits)
    q = b.chain(F(1,4),F(1,2))
    x = (F(1,2),F(1,4),F(1,4),F(3,4))
    (small,_),(large,_) = b.range_of_rates(q,x)
    a = (45+2*b.root(F(102)))/77
    u = 3*(1-a)/(11*a-3)
    r = b.posterior(a,u)
    assert (12851+160*b.root(F(102)))/40656 == small == measured(q,x,r,None)
    assert small < F(5,14) < large == F(425,1008)
    zeros = [(i,j) for i,m in enumerate(b.realize(q,x,r)) for j,w in enumerate(m) if w == 0]
    assert zeros == [(0,3)]
    print("curved example",float(small),"corner minimum",F(5,14),"maximum",large)
    print("sole zero in minimizing mechanism is F[1,1]")


if __name__ == "__main__":
    strict_pair()
    curvature()
