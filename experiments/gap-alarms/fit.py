"""Recover a two-role measurement law on exact rational population tables."""
from fractions import Fraction as R
from itertools import combinations, product
from math import isqrt, prod

I = tuple(map(R, (1, 0, 0, 1)))
B = (1, 2, 4)
STATES = (0, 1)


def sub(a, b):
    return tuple(x-y for x, y in zip(a, b, strict=True))


def add(a, b):
    return tuple(x+y for x, y in zip(a, b, strict=True))


def times(x, a):
    return tuple(x*y for y in a)


def mm(a, *rest):
    for b in rest:
        a = tuple(a[i]*b[j]+a[i+1]*b[j+2] for i in [0, 2] for j in [0, 1])
    return a


def det(a):
    return a[0]*a[3]-a[1]*a[2]


def inv(a):
    return times(1/det(a), (a[3], -a[1], -a[2], a[0]))


def row(r, m):
    return r[0]*m[0]+r[1]*m[2], r[0]*m[1]+r[1]*m[3]


def bilinear(r, m, s):
    v, w = row(r, m)
    return v*s[0]+w*s[1]


def coeff(a, b):
    # Ordered by power of r1 then by power of s1.
    v = [R(0)]*9
    for i, j in product(range(4), repeat=2):
        v[3*(i//2+j//2)+(i % 2+j % 2)] += a[i]*b[j]
    return v


def minors(z):
    return [sub(coeff(z[i], z[j+k]), coeff(z[j], z[i+k]))
            for k in B for i, j in combinations([u for u in range(8) if not u & k], 2)]


def kernel(rows):
    a = [list(r) for r in rows]
    pivot = []
    for j in range(9):
        r = len(pivot)
        i = next((i for i in range(r, len(a)) if a[i][j]), None)
        if i is None:
            continue
        pivot.append(j)
        a[i], a[r] = a[r], a[i]
        a[r] = times(1/a[r][j], a[r])
        for k in range(len(a)):
            if k != r:
                a[k] = sub(a[k], times(a[k][j], a[r]))
    basis = []
    for j in range(9):
        if j not in pivot:
            x = [R(0)]*9
            x[j] = R(1)
            for i, k in enumerate(pivot):
                x[k] = -a[i][j]
            basis.append(x)
    return basis


def roots(a, b, c):
    """Two distinct projective roots of a*t*t + b*t + c."""
    if a == 0:
        assert b
        return -c/b, None
    d = b*b-4*a*c
    assert d > 0
    q = R(isqrt(d.numerator), isqrt(d.denominator))
    if q*q != d:
        raise ValueError("this replay supports rational roots only")
    return sorted([(-b+q)/(2*a), (-b-q)/(2*a)])


def axes(basis):
    # Intersect the projective kernel line with a nontrivial 2 x 2 minor.
    u, v = basis
    for i, j in combinations(range(3), 2):
        for h, k in combinations(range(3), 2):
            ix = [3*i+h, 3*i+k, 3*j+h, 3*j+k]
            x = [u[q] for q in ix]
            y = [v[q] for q in ix]
            a, c = det(y), det(x)
            b = det(add(x, y))-a-c
            if a or b or c:
                out = []
                for t in roots(a, b, c):
                    n = v if t is None else add(u, times(t, v))
                    col = next(q for q in range(3) if any(n[q::3]))
                    pos = next(q for q in range(0, 9, 3) if any(n[q:q+3]))
                    out.append((linear(n[col::3]), linear(n[pos:pos+3])))
                return out
    raise ValueError("no independent axes")


def linear(v):
    assert v[0]*v[2] == v[1]**2 and any(v)
    return (R(1), v[1]/v[0]) if v[0] else (R(0), R(1))


def pencil(w, k):
    i, j = [u for u in B if u != k]
    a = [w[m] for m in [0, i, j, i+j]]
    b = [w[m+k] for m in [0, i, j, i+j]]
    assert det(a)
    return roots(det(a), det(sub(b, a))-det(a)-det(b), det(b))


def fit(g, triples, no):
    # triples[x] has first and last marks on its axes, x in the middle.
    z = [mm(inv(table), g) for table in no]
    assert z[0] == I
    null = kernel(minors(z))
    rank = 9-len(null)
    if rank != 7:
        return rank, None
    (r0, s1), (r1, s0) = axes(null)
    raw = (s0[0], s1[0], s0[1], s1[1])
    v = inv(raw)
    s = [times(v[0]+v[1], s0), times(v[2]+v[3], s1)]
    vinv = (s[0][0], s[1][0], s[0][1], s[1][1])
    v = inv(vinv)
    rows = []
    rates = []
    for r, col in zip((r0, r1), s):
        w = [bilinear(r, m, col) for m in z]
        pairs = [pencil(w, k) for k in B]
        rates.append(tuple(h for l, h in pairs))
        lo, hi = pairs[0]
        scale = (w[1]-lo*w[0])/(hi-lo)
        rows.extend(times(1/scale, r))
    assert rates[0] == rates[1]
    false = tuple(1-1/x for x in rates[0])
    r = mm(rows, vinv)
    f = sub(I, r)
    sens = []
    for i, k in enumerate(B):
        silent = sub(I, times(1-false[i], mm(rows, z[k], vinv)))
        sens.append(tuple(1-x/y for x, y in zip(silent, f)))
    labels = [mm(r, v, inv(g), h, vinv) for h in triples]
    p = add(f, add(*labels))
    assert p[0]+p[1] == p[2]+p[3] == 1
    assert all(0 < x < 1 for m in [f, *labels, *sens] for x in m)
    assert all(0 <= x < 1 for x in false)
    return rank, (f, tuple(labels), tuple(sens), false)
