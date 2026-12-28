"""Second-look stress test. Build exact variance polynomials by forward moments.

Requires forward.py alongside. Inputs and inclusion decisions are shared,
but this checker uses no switch-count or interval-expansion formula.
"""
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path
from math import sqrt
import runpy
import sys

src = runpy.run_path(str(Path(__file__).with_name('forward.py')))
P = F(1,4)


def push(x, M, d):
    """Action of the deterministic accept matrix or its increment."""
    L = [[0,0,0,0], [1-x,-1,0,0], [x,0,-1,0], [0,1-x,x,0]]
    if not d:
        for i in range(4):
            L[i][i] += 1
    mul = src['multiply']
    return mul(mul(L,M),list(zip(*L)))


def plus(A,B):
    return [[v+w for v,w in zip(row,col)] for row,col in zip(A,B)]


def polynomial(word):
    """Interior updates have form I + Z L with E Z=1, Var Z=r.

    M maps to (I+L) M (I+L)' + r L M L'. Keep integer matrix
    coefficients of r. Both ends are observed deterministically.
    """
    state = [[[int(i==j==0) for i in range(4)] for j in range(4)]]
    for i,x in enumerate(word):
        fresh = [push(x,B,False) for B in state]
        if 0 < i < len(word)-1:
            fresh.append([[0]*4 for _ in range(4)])
            for k,B in enumerate(state,1):
                fresh[k] = plus(fresh[k],push(x,B,True))
        state = fresh
    score = src['same'](word)
    assert state[0][0][3] == score and state[0][3][3] == score**2
    assert all(B[0][3]==0 and B[3][3]>=0 for B in state[1:])
    return [0]+[B[3][3] for B in state[1:]]


def series(blocks, switch):
    tables = defaultdict(list)
    for tag,word in src['gaps'](blocks,switch):
        if len(word)>2:
            coeff = polynomial(word)
            coeff[0] = (src['same'](word)-int(word[0]==word[-1]))**2
            tables[tag].append(coeff)
    return tables


def pool(tables,omit=None):
    v = defaultdict(int)
    for tag,cases in tables.items():
        if tag != omit:
            for coeff in cases:
                for k,c in enumerate(coeff):
                    v[k] += c
    series = [v[k] for k in range(max(v)+1)]
    while series[-1]==0:
        series.pop()
    return series


def variance(poly,t):
    ratio = (1-t)/t
    score = 0
    for c in reversed(poly):
        score = score*ratio+c
    return t/P*score-poly[0]


def loss(poly,t):
    return variance(poly,t) / min(variance(poly,P),variance(poly,F(1)))


def main(path):
    blocks = src['load'](Path(path))
    tables = [series(blocks,h) for h in (True,False)]
    a,b = map(pool,tables)
    print('coefficients, constant = sum squared changes')
    print('change', *a)
    print('repeat', *b)
    # Sign of d variance / d r is sign of ((1+r)poly' - poly).
    assert a[1] > a[0] and min(a[2:]) >= 0
    assert len(b)==2 and b[1] < b[0]
    def worst(t):
        return max(loss(a,t),loss(b,t))
    grid = min((worst(F(i,1000)),F(i,1000)) for i in range(250,1001))
    lo, hi = P, F(1)
    for _ in range(50):
        mid = (lo+hi)/2
        if loss(a,mid)>loss(b,mid):
            lo = mid
        else:
            hi = mid
    assert loss(a,lo)>loss(b,lo) and loss(a,hi)<=loss(b,hi)
    print('continuous bracket',lo,hi)
    print('continuous t, worst variance ratio', f'{float(lo):.12f}', f'{float(worst(lo)):.12f}')
    print('grid t',grid[1],'loss',f'{float(grid[0]):.12f}')
    for t in (P, F(1,2), (lo+hi)/2, grid[1], F(2,3), F(3,5), F(1)):
        v = [variance(c,t) for c in [a,b]]
        print('t',f'{float(t):.12f}','variances',*(f'{float(x):.9f}' for x in v),
              'ratios',*(f'{float(loss(c,t)):.9f}' for c in [a,b]))
    print('continuous pooled midpoint fixed on every omission')
    for tag in src['TAGS']:
        rows = [pool(tb,tag) for tb in tables]
        vals = [loss(c,(lo+hi)/2) for c in rows]
        print(tag, *(f'{float(x):.9f}' for x in vals))


if __name__ == '__main__':
    main(sys.argv[1])
