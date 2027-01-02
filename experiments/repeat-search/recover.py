"""T-4547. Recovery from separate single and repeated-search tables.

The direction test is a standalone implementation of the two planes
argument in T-4506/independent.md. It uses the planted multipliers only.
"""
from itertools import combinations, permutations, product
from math import isqrt
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from model import I, ID, CELLS, PAIRS, F, matrix, mul, inverse, minus, scale, Model, table


def root(value):
    r = F(isqrt(value.numerator), isqrt(value.denominator))
    if r*r != value or not r:
        raise ValueError("need a positive rational square in these examples")
    return r


def normal(u,v):
    return tuple(u[i]*v[j] - u[j]*v[i] for i,j in ((1,2),(2,0),(0,1)))


def direction(planes):
    # Every nonzero rank-two right null vector belongs to the same plane.
    def cross(rows):
        for a,b in combinations(rows,2):
            z = normal(a,b)
            if any(z):
                if any(sum(u*v for u,v in zip(z,row)) for row in rows):
                    raise ValueError("inconsistent rank")
                return z
    nulls = [z for mat in planes if (z := cross(mat))]
    eq = cross(nulls)
    if eq is None or not eq[2]:
        raise ValueError("no unique finite axes")
    a,b,c = eq
    d = root(b*b-4*a*c)
    return tuple((F(1),(-b+s*d)/(2*c)) for s in (-1,1))


def axes(operators):
    poly = []
    for m,n in combinations(operators,2):
        coeff = [[F(0)]*3 for _ in range(3)]
        for (i,j),(u,v) in product(CELLS,repeat=2):
            coeff[i+u][j+v] += m[0][i][j]*n[1][u][v] - m[1][i][j]*n[0][u][v]
        poly.append(coeff)
    left = direction([tuple(zip(*m)) for m in poly])
    right = direction(poly)
    for cols in permutations(right):
        w0 = tuple(zip(*cols))
        w = matrix(lambda i,j: w0[i][j]*sum(inverse(w0)[j]))
        r = mul(left,w)
        if all(r[i][i]>0>r[i][1-i] for i in I):
            return left,w,r
    raise ValueError("directions do not have the required signs")


def diagonal(m, pairs):
    """m[(k,)] and m[(k,l)] are the normalized diagonal entries."""
    aa,ab,bb = PAIRS
    d = {(k,l): m[k,]*m[l,]-m[k,l] for k,l in pairs}
    if not all(v>0 for v in d.values()):
        raise ValueError("wrong sign of second moments")
    if aa in d and ab in d:
        ratio = d[aa]/d[ab]
    elif bb in d and ab in d:
        ratio = d[ab]/d[bb]
    else:
        ratio = root(d[aa]/d[bb])
    return ratio, m[0,]-ratio*m[1,], d


def recover(t):
    g = t[(),()]
    pairs = sorted(s for s,w in t if len(s)==2)
    if len(pairs)<2:
        raise ValueError("sufficient test needs two pair types")
    z = {s:mul(inverse(v),g) for (s,w),v in t.items() if not w and s}
    ops = [tuple(mul(inverse(g),t[(),(x,)]) for x in I)]
    for k in I:
        ops.append(tuple(mul(inverse(t[(k,),()]), t[(k,),(x,)], z[k,]) for x in I))
    left,w,r = axes(ops)
    raw = {s:mul(left,v,w) for s,v in z.items()}
    data = [{s:a[i][i]/r[i][i] for s,a in raw.items()} for i in I]
    rho, intercept, moments = zip(*(diagonal(m,pairs) for m in data))
    if rho[0] == rho[1]:
        raise ValueError("parallel alarm lines")
    b1 = (intercept[0]-intercept[1])/(rho[1]-rho[0])
    b = intercept[0]+rho[0]*b1, b1
    k,l = pairs[0]
    f = [(m[k,]-b[k])*(m[l,]-b[l])/moments[i][k,l] for i,m in enumerate(data)]
    row = [(1-f[i])/r[i][i] for i in I]
    miss = minus(ID,scale(row,r))
    def transform(a):
        return scale(row,mul(left,a,w))
    d = tuple(map(transform,ops[0]))
    def arrays(k):
        nat = minus(scale((b[k],b[k]),ID),scale(row,raw[k,]))
        hide = transform(ops[1+k][0])
        return (matrix(lambda i,j: 1-nat[i][j]/(b[k]*miss[i][j])),
                matrix(lambda i,j: 1-hide[i][j]/(b[k]*d[0][i][j])))
    natural,planted = zip(*(arrays(k) for k in I))
    fit = Model(miss,d,natural,planted,b)
    if table(fit,pairs) != t:
        raise ValueError("observable residual")
    return fit
