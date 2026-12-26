"""Sharp three-body speed infima with any one deletion on each tag."""
from decimal import Decimal, localcontext
from fractions import Fraction as F
from itertools import combinations, product
from math import lcm
from pathlib import Path
import runpy
import sys

import numpy as np

reader = runpy.run_path(str(Path(__file__).with_name('marks.py')))['rebuild']


def lists(m):
    scale = lcm(2, *(x.denominator for _,a,b in m for x in (a,b)))
    def side(tag):
        return sorted((int(row[tag+1]*scale), row[0][2*tag:2*tag+2]) for row in m)
    A,B = side(0),side(1)
    return [a for a,_ in A], [b for b,_ in B], scale, A, B


def gaps(x,r,s):
    """Three ranges for the omitted rank d: d <= r, r < d <= s, d > s."""
    return (x[s+1]-x[r+1],x[s+1]-x[r],x[s]-x[r])


def blocks(r,s):
    return (slice(0,r+1),slice(r+1,s+1),slice(s+1,None))


def bound(x,y,w):
    """Exact constraint for two local increments, w = twice the radius."""
    return F(max(0,x-w),y+w),F(max(0,y-w),x+w)


def profile(A,B,w):
    values = [F(0),F(0)]
    active = [None,None]
    for i,j in combinations(range(len(A)),2):
        da = A[j]-A[i]
        db = B[j]-B[i]
        for k,(x,y) in enumerate(((da,db),(db,da))):
            q = values[k]
            if (x-w)*q.denominator > (y+w)*q.numerator:
                values[k] = F(x-w,y+w)
                active[k] = (i,j)
    return (*values,*active)


def surfaces(A,B,w):
    """Rank every possible ratio. Each constraint applies to a rectangle
    of omission choices. Assign it by integer range maxima.
    """
    n = len(A)
    ranks = [F(0)]
    for r,s in combinations(range(n-1),2):
        for x,y in product(gaps(A,r,s), gaps(B,r,s)):
            ranks.extend(bound(x,y,w))
    values = sorted(set(ranks))
    lookup = {x:i for i,x in enumerate(values)}
    z = iter(map(lookup.__getitem__,ranks[1:]))
    P,Q = np.zeros((2,n,n),dtype=np.int32)
    for r,s in combinations(range(n-1),2):
        for i,j in product(blocks(r,s), repeat=2):
            for M in (P,Q):
                view = M[i,j]
                np.maximum(view,next(z),out=view)
    return P,Q,values


def score(p,q,free):
    return max(1,p*q) if free else max(1,p,q)**2


def speed(k2):
    with localcontext() as ctx:
        ctx.prec=50
        v=(Decimal(k2.numerator)/Decimal(k2.denominator)).sqrt().sqrt()
        return f'{1500*(v-1)/(v+1):.3f}'


def remove(x,i):
    return x if i < 0 else x[:i]+x[i+1:]


def result(A,B,w):
    p,q,*_ = profile(A,B,w)
    P,Q,rank = surfaces(A,B,w)
    for free in (True,False):
        original = score(p,q,free),-1,-1
        best = min(original,min((score(rank[P[i,j]],rank[Q[i,j]],free),i,j)
                                 for i,j in np.ndindex(P.shape)))
        yield free, original, best


def run(folder):
    for bout,(m,pool,counts) in enumerate(reader(folder),1):
        A,B,d,ta,tb = lists(m)
        print('exchange',bout,'n',len(A),'counts',counts)
        print('min adjacent gaps in ms',*(str(F(min(y-x for x,y in zip(t,t[1:])),d))
                                           for t in (A,B)))
        for w in (d,2*d):
            for free,initial,best in result(A,B,w):
                for budget,(k2,i,j) in enumerate([initial,best]):
                    a,b = remove(ta,i),remove(tb,j)
                    p,q,u,v = profile([x for x,_ in a],[x for x,_ in b],w)
                    assert score(p,q,free)==k2
                    print('mu',w/(2*d),'free',int(free),'budget',budget,
                          'speed',speed(k2),'K^2',k2,'removed',(i,j),
                          None if i<0 else (ta[i][1],tb[j][1]))
                    for title,ratio,support in [('P',p,u),('Q',q,v)]:
                        print(' ',title,ratio,'post-deletion ranks',support,'rows',
                              [(a[k][1],b[k][1]) for k in support])
                print('K10 passes',best[0]<=F(151,149)**4,flush=True)


if __name__=='__main__':
    run(Path(sys.argv[1]))
