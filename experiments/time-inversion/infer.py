"""Exact two-role inversion for the rational examples. No observational data."""

from fractions import Fraction as F
from itertools import combinations
from math import isqrt


def matrix(*rows):
    return tuple(tuple(map(F, row)) for row in rows)


I = matrix((1, 0), (0, 1))


def tr(a):
    return tuple(zip(*a, strict=True))


def mm(a, *others):
    for b in others:
        a = tuple(tuple(sum(u*v for u, v in zip(row, col, strict=True))
                        for col in tr(b)) for row in a)
    return a


def mul(c, a):
    return tuple(tuple(c*v for v in row) for row in a)


def add(a, *bs):
    for b in bs:
        a = tuple(tuple(x+y for x, y in zip(v, w, strict=True))
                  for v, w in zip(a, b, strict=True))
    return a


def diag(x, y):
    return matrix((x, 0), (0, y))


def det(a):
    (x, y), (v, w) = a
    return x*w-y*v


def inv(a):
    (x, y), (v, w) = a
    return mul(F(1)/det(a), matrix((w, -y), (-v, x)))


def trace(a):
    return a[0][0]+a[1][1]


def block(a, indices):
    return tuple(tuple(a[i][j] for j in indices) for i in indices)


def root(x):
    """Only for examples where this root is rational."""
    t = F(isqrt(x.numerator), isqrt(x.denominator))
    if t*t != x:
        raise ValueError("This example needs a nonrational square root")
    return t


def recover(triples, times):
    """triples[k][i][j] = Pr(i,k,j), times[i][j] = E[gap * 1_{i,j}]."""
    m = len(triples)
    outer = add(*triples)
    pair = matrix(*([sum(triples[k][i]) for k in range(m)] for i in range(m)))
    subset = next(j for j in combinations(range(m), 2) if det(block(outer, j)))
    norm = inv(block(outer, subset))
    operators = [mm(block(t, subset), norm) for t in triples]
    for anchor in operators:
        delta = trace(anchor)**2-4*det(anchor)
        if delta:
            difference = root(delta)
            small = (trace(anchor)-difference)/2
            break
    else:
        raise ValueError("No distinguishable marks")
    row = [(trace(mm(anchor, v))-small*trace(v))/difference for v in operators]
    e = matrix(row, [trace(v)-x for v, x in zip(operators, row, strict=True)])
    assert all(min(r) > 0 and sum(r) == 1 for r in e)
    right = inv(tuple(tuple(v[i] for i in subset) for v in e))
    joint = mm(tr(right), block(pair, subset), right)
    w = tuple(map(sum, joint))
    left = mm(inv(diag(*w)), tr(right))
    q = mm(left, block(pair, subset), right)
    h = mm(left, block(times, subset), right)
    assert all(min(r) > 0 and sum(r) == 1 for r in q)
    assert mm((w,), q) == (w,)
    a = inv(q)
    b = mm(a, h, a)
    return e, w, a, b, (mm(a, left), block(pair, subset), mm(right, a))


def parameters(a, b):
    alpha, beta = -a[0][1], -a[1][0]
    u, v = -b[0][1]/alpha, -b[1][0]/beta
    big_u, big_v = b[0][0]/alpha, b[1][1]/beta
    assert min(u, v, big_u, big_v) > 0
    return alpha, beta, u, v, big_u, big_v


def from_diagonals(a, b, x, y):
    """Check all means, both retentions and every entry of the true chain."""
    alpha, beta, u, v, big_u, big_v = parameters(a, b)
    if min(x, y) <= 0 or x+y != u+v:
        return None
    rates = (alpha*(big_u/x-1), beta*(big_v/y-1))
    if min(rates) < 1:
        return None
    d = tuple(1/k for k in rates)
    p_inv = add(I, mm(diag(*d), add(a, mul(-1, I))))
    if not det(p_inv):
        return None
    p = inv(p_inv)
    if any(min(r) <= 0 or sum(r) != 1 for r in p):
        return None
    return p, d, matrix((x, v), (u, y))


def one_end(a, b, which):
    _, _, u, v, _, _ = parameters(a, b)
    x, y = {"origin": (v, u), "destination": (u, v)}[which]
    return from_diagonals(a, b, x, y)


def additive(a, b, coverage):
    """Solve the quadratic for these exact rational examples."""
    alpha, beta, u, v, big_u, big_v = parameters(a, b)
    c = alpha*beta/(alpha+beta)
    r = 2+1/(c*coverage)
    if r <= 0:
        return []
    total = u+v
    sum_x = total+(big_u-big_v)/r
    diff = sum_x**2-4*big_u*total/r
    if diff < 0:
        return []
    roots = {(sum_x+sign*root(diff))/2 for sign in (-1, 1)}
    return [answer for x in sorted(roots)
            if (answer := from_diagonals(a, b, x, total-x)) is not None]


def rounding(a, b, factors, tick, which):
    """Interval for the switch fraction given exact mark probabilities."""
    left, pair, right = factors
    absolute = lambda m: matrix(*([abs(x) for x in row] for row in m))
    radius = mul(tick, mm(absolute(left), pair, absolute(right)))
    bounds = []
    for i in (0, 1):
        j = 1-i
        r, s = (j, i) if which == "origin" else (i, j)
        center = b[r][s]/a[r][s]
        width = radius[r][s]/abs(a[r][s])
        if center <= width:
            return None
        values = [1-a[i][i]+(b[i][i]+z*radius[i][i])/(center+t*width)
                  for z in (-1, 1) for t in (-1, 1)]
        if max(values) < 1:
            return None
        bounds.append((max(F(1), min(values)), max(values)))
    # Bound L = 1/coverage and the denominator of lambda separately.
    alpha, beta, *_ = parameters(a, b)
    c = alpha*beta/(alpha+beta)
    weight = beta/(alpha+beta)
    l = [weight*x+(1-weight)*y for x in bounds[0] for y in bounds[1]]
    inv_lambda = [1+alpha/x+beta/y for x in bounds[0] for y in bounds[1]]
    if min(inv_lambda) <= 0 <= max(inv_lambda):
        return None
    switches = [2*c/(x*y) for x in l for y in inv_lambda]
    return max(0, min(switches)), min(1, max(switches))
