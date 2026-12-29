"""Artificial examples and independent shortest-path and optimization checks."""
from decimal import Decimal, localcontext
from itertools import product
from math import inf, isqrt
from pathlib import Path
import random
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import five
from travel import M, MM, Problem, less
from program import solve


def audit(data,u,v,lengths,extra):
    """Complete an integer-base graph independently by shortest paths."""
    assert data.lower == data.upper
    n = len(data.ids)
    a,b = n,n+1
    nodes = range(n+2)
    d = [[0 if i == j else inf for j in nodes] for i in nodes]
    for i in data.ids:
        for j in data.ids:
            d[i][j] = data.lower[i][j]
        s = a if i < data.n else b
        d[i][s] = d[s][i] = lengths[i]
    if extra is not None:
        d[a][b] = d[b][a] = extra
    for k,i,j in product(nodes,repeat=3):
        d[i][j] = min(d[i][j],d[i][k]+d[k][j])
    assert all(0 <= v < inf for row in d for v in row)
    for i in data.ids:
        assert all(d[i][j] == data.lower[i][j] for j in data.ids)
        src,sent = (a,u) if i < data.n else (b,v)
        lo,hi = data.bounds[i]
        assert d[src][i] == lengths[i]
        assert lo <= sent+d[src][i] <= hi
    if extra is not None:
        assert d[a][b] <= extra <= v-u


def line(points,marks,e=0):
    return Problem([((m-e)*M,(m+e)*M) for m in marks],
                   [[((a-b)*M)**2 for b in points] for a in points])


def special():
    # Displaced stations. Using each recorder alone gives 20, all give 0.
    crossing = line((0,10,10,0),(0,10,10,20))
    assert crossing.ceiling().same == 20*M and crossing.ceiling().value == 0
    assert crossing.witness([0,10*M,10*M,20*M],0,audit) is not None
    assert five.minimum(crossing,1) is None
    # Inconsistent row, opposite orders, exact reply limit and one colocated source.
    broken = line((0,10,0,10),(0,11,0,10))
    assert broken.ceiling() is None and solve(broken,'limit') is None
    for marks in ((0,10,10,0),(10,0,0,10)):
        x = line((0,10,0,10),marks)
        assert x.ceiling().value == -10*M and five.minimum(x) is None
    same = line((0,10,0,10),(0,10,1,11))
    assert same.ceiling().value == M
    assert five.minimum(same,M) == (10*M,10*M)
    assert five.minimum(same,M+1) is None
    assert five.envelope(same,M,True,audit) == 10*M
    assert same.witness([0,10*M,M,11*M],M,audit) == 10*M
    # The added edge need not be shortest. All receiver edges must still survive.
    audit(line((0,0),(0,10)),0,10*M,[0,0],10*M)
    # Exact arrivals from sources (0,5) and (0,-5), no error.
    pos = ((-12,0),(12,0),(0,1),(0,-1))*2
    marks = (13,13,4,6,16,16,9,7)
    squares = [[sum((p-q)**2 for p,q in zip(s,t))*M*M for s in pos] for t in pos]
    case = Problem([(t*M,t*M) for t in marks],squares)
    assert all(sum((u-v)**2 for u,v in zip(s,(0,5 if i<4 else -5))) ==
               (marks[i]-(0 if i<4 else 3))**2 for i,s in enumerate(pos))
    assert case.ceiling().value == M and abs(solve(case,'limit')-M)<1
    lower,upper = five.minimum(case,M)
    assert lower <= upper
    assert case.witness([m*M for m in marks],M) is not None
    print('inconsistent, reversed, colocated, moving, sharp boundary and direct examples passed')
    print('direct separation 10, time available 3, metric ceiling 1. Radius at ceiling in ticks',
          lower,upper)


def comparisons():
    with localcontext() as ctx:
        ctx.prec = 50
        terms = [(i,k) for i in range(-4,5) for k in range(17)]
        values = {pair:pair[0]+Decimal(pair[1]).sqrt() for pair in terms}
        for u,v in product(terms,repeat=2):
            assert less(u,v) == (values[u]<values[v])
    print('radical order tests',len(terms)**2)


def generated():
    rng = random.Random(4276)
    audited = 0
    largest = 0
    for trial in range(120):
        n = 1+trial%5
        dim = 1+trial%3
        def point():
            return tuple(rng.randrange(-200000,200001) for _ in range(dim))
        def sq(p,q):
            return sum((x-y)**2 for x,y in zip(p,q))*MM**2
        old = [point() for i in range(n)]
        new = [point() for i in range(n)] if trial % 2 else old
        receivers = old+new
        x,y = point(),point()
        r = (trial%7)*M
        v = isqrt(sq(x,y))+1+r+rng.randrange(0,20*M)
        t = [isqrt(sq(x,z)) for z in old]+[v+isqrt(sq(y,z)) for z in new]
        boxes = [(s-rng.randrange(MM,M),s+rng.randrange(MM,M)) for s in t]
        data = Problem(boxes,[[sq(p,q) for q in receivers] for p in receivers])
        assert data.ceiling().value >= r
        assert abs(solve(data,'limit')-data.ceiling().value) < 3
        for arm in (None,r):
            low,high = five.minimum(data,arm)
            l,h = solve(data,'free' if arm is None else 'reply',arm or 0)
            assert l <= high and low <= h
            largest = max(largest,high-low)
            if dim == 1:
                if arm is not None:
                    assert low == five.envelope(data,arm,True,audit)
                assert data.witness(t,arm,audit) is not None
                audited += 1
    print('artificial panels 120, LP comparisons 360, shortest-path arms',audited,
          'widest formula interval in ticks',largest)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O')
    special()
    comparisons()
    generated()
