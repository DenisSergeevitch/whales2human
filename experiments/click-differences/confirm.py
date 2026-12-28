"""Validate certificates by determinants and an independent covariance recount.

Usage: python -I confirm.py RETAGGED PAIRS
Read the integer certificate rows from the accompanying certify.txt.
"""
from fractions import Fraction as F
from itertools import permutations
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import repeat


def determinant(mat,n):
    answer = F()
    for order in permutations(range(n)):
        flips = sum(order[i]>order[j] for i in range(n) for j in range(i+1,n))
        term = (-1)**flips
        for i,j in enumerate(order):
            term *= mat[i][j]
        answer += term
    return answer


def definite(m):
    return (all(list(x)==list(y) for x,y in zip(m,zip(*m))) and
            all(determinant(m,n)>0 for n in (1,2,3,4)))


def validate(observed, fields):
    v,w,r = observed
    lower, upper = [F(n,100000000) for n in fields[:2]]
    assert 0<=lower<=upper<=1 and upper-lower<=F(1,10**6)
    if upper == 0:
        u = min((w-r/3)/8,r/3)
        masses = [v-9*(r/3-u)-u, r/3-u, u, w-9*u-(r/3-u)]
        assert min(masses)>=0
        assert sum(x*y for x,y in zip(masses,[1,9,1,0]))==v
        assert sum(x*y for x,y in zip(masses,[0,1,9,1]))==w
        assert 3*(masses[1]+masses[2])==r
        return 'zero'
    a, seed, *size = [F(k,10**16) for k in fields[2:]]
    h = ((a,-1),(-1,(r+r-v*a)/w))
    assert h[0][0]*v+2*h[0][1]*r+h[1][1]*w == 0
    left, right = (1,3,1,0),(0,1,3,1)
    rays = list(zip(left,right))
    check = []
    for i,x in enumerate(rays):
        row = []
        for j,y in enumerate(rays):
            value = sum(h[d][e]*x[d]*y[e] for d in (0,1) for e in (0,1))
            row.append(value if i==j else -lower*abs(value))
        check.append(row)
    assert definite(check)

    # Construct the symmetric signed-correlation witness directly.
    signs = [1,1,-1,-1]
    m = [[-seed*x*y*s*t for y,t in zip(size,signs)] for x,s in zip(size,signs)]
    for i,x in enumerate(size):
        m[i][i] = x*x

    def bilinear(x,y):
        return sum(m[i][j]*x[i]*y[j] for i in range(4) for j in range(4))

    scale = (v+w)/(bilinear(left,left)+bilinear(right,right))
    m = [[u*scale for u in row] for row in m]
    for i,x in enumerate((left,right)):
        for j,y in enumerate((left,right)):
            m[3*i][3*j] += ((v,r),(r,w))[i][j]-bilinear(x,y)
    assert definite(m)
    for i in range(4):
        for j in range(i):
            assert m[i][j]**2 <= upper**2*m[i][i]*m[j][j]
    assert [bilinear(left,left),bilinear(right,right),bilinear(left,right)] == [v,w,r]
    return f'({float(lower):.8f}, {float(upper):.8f}]'


if __name__ == '__main__':
    rows = repeat.arrays(*map(Path,sys.argv[1:]))
    panels = {k:repeat.panel(v) for k,v in zip(('primary','intersection'),rows)}
    seen = set()
    for raw in Path(__file__).with_name('certify.txt').read_text(encoding='utf-8-sig').splitlines():
        p = raw.split(',')
        if p[0] in panels:
            slot = int(p[1])-1
            assert 0<=slot<5 and (p[0],slot) not in seen
            seen.add((p[0],slot))
            print(p[0], slot+1, validate(panels[p[0]][slot],list(map(int,p[2:]))))
    assert len(seen)==10
