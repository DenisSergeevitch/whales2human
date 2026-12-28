"""T-4409. Exact maximization of a concave piecewise quadratic on a 3-simplex."""

from collections import Counter
from fractions import Fraction as Q
from itertools import combinations
from math import gcd, lcm


ZERO = (Q(0),)*3
UNIT = tuple(tuple(Q(i == j) for i in range(3)) for j in range(3))


def dot(a, b):
    return sum(x*y for x, y in zip(a, b, strict=True))


def add(a, b):
    return tuple(x+y for x, y in zip(a, b, strict=True))


def sub(a, b):
    return tuple(x-y for x, y in zip(a, b, strict=True))


def scale(a, k):
    return tuple(x*k for x in a)


def average(a):
    return tuple(sum(col)/Q(len(a)) for col in zip(*a, strict=True))


def product(m, v):
    return tuple(dot(row, v) for row in m)


def cuts(groups):
    """Integer normals with both signs, rejecting duplicate cutting planes."""
    lines = set()
    for g in groups:
        for a, b in combinations(g, 2):
            d = sub(a, b)
            if min(d) < 0 < max(d):
                t = scale(d, lcm(*(x.denominator for x in d)))
                z = gcd(*map(int, t))
                if next(x for x in t if x) < 0:
                    z = -z
                lines.add(tuple(int(x)//z for x in t))
    return sorted(lines)


def split(poly, line):
    h = [dot(p, line) for p in poly]
    if min(h) >= 0 or max(h) <= 0:
        return [poly]
    neg, pos = [], []
    for j, b in enumerate(poly):
        a, u, v = poly[j-1], h[j-1], h[j]
        if u*v < 0:
            p = add(a, scale(sub(b, a), u/(u-v)))
            neg.append(p)
            pos.append(p)
        if v <= 0:
            neg.append(b)
        if v >= 0:
            pos.append(b)
    return [neg, pos]


def fan(groups):
    """Partition the direction triangle into triangles of constant adverse order."""
    pieces = [list(UNIT)]
    for line in cuts(groups):
        pieces = [cell for p in pieces for cell in split(p, line)]
    triangles = []
    area = 0
    for p in pieces:
        for j in range(2, len(p)):
            a, b, c = p[0], p[j-1], p[j]
            twice = (b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
            assert twice > 0
            area += twice
            triangles.append((a, b, c))
    assert area == 1
    return triangles


def solve(a, b):
    """Gauss-Jordan elimination, returning None for singular systems."""
    rows = [[*r, z] for r, z in zip(a, b, strict=True)]
    for i in range(len(rows)):
        pivot = next((j for j in range(i, len(rows)) if rows[j][i]), None)
        if pivot is None:
            return None
        rows[i], rows[pivot] = rows[pivot], rows[i]
        rows[i] = scale(rows[i], Q(1)/rows[i][i])
        for j in range(len(rows)):
            if j != i:
                rows[j] = sub(rows[j], scale(rows[i], rows[j][i]))
    return tuple(row[-1] for row in rows)


def stationary(face, a, h):
    """Stationary point in the relative interior or boundary of a simplex."""
    if len(face) == 1:
        return face[0]
    start = face[0]
    directions = [sub(x, start) for x in face[1:]]
    grad = sub(a, scale(product(h, start), 2))
    basis = [product(h, d) for d in directions]
    matrix = [[2*dot(d, g) for g in basis] for d in directions]
    weights = solve(matrix, [dot(grad, d) for d in directions])
    if weights is None or min(weights) < 0 or sum(weights) > 1:
        return None
    x = start
    for w, d in zip(weights, directions):
        x = add(x, scale(d, w))
    return x


def optimum(base, groups, h):
    """Maximize base.x + sum w min_{g in G} g.x - x'Hx."""
    best = None
    triangles = fan(groups)
    for tri in triangles:
        middle = average(tri)
        a = base
        for g, w in groups.items():
            active = min(g, key=lambda x: dot(x, middle))
            a = add(a, scale(active, w))
            for p in tri:
                assert dot(p, active) == min(dot(p, d) for d in g)
        for k in range(1, 5):
            for face in combinations((ZERO, *tri), k):
                x = stationary(face, a, h)
                if x is None:
                    continue
                value = dot(x, sub(a, product(h, x)))
                key = (-value, sum(x), x)
                if best is None or key < best:
                    best = key
    loss, _, x = best
    assert min(x) >= 0 and sum(x) <= 1 and loss <= 0
    certify(x, base, groups, h)
    return -loss, x, len(triangles)


def certify(x, base, groups, h):
    """Check all feasible directional derivatives at x, without the original fan."""
    # A displacement y-x ranges over the simplex translated by -x.
    # The origin is an interior point or a boundary point of that polytope.
    # Test the piecewise-linear derivative on its faces, split only at active ties.
    linear = sub(base, scale(product(h, x), 2))
    tied = Counter()
    for g, w in groups.items():
        low = min(dot(x, d) for d in g)
        active = tuple(d for d in g if dot(x, d) == low)
        if len(active) == 1:
            linear = add(linear, scale(active[0], w))
        else:
            tied[active] += w
    pieces = [[sub(v, x) for v in face] for face in combinations((ZERO, *UNIT), 3)]
    for g in tied:
        for a, b in combinations(g, 2):
            pieces = [cell for p in pieces for cell in split(p, sub(a, b))]
    for d in {p for face in pieces for p in face}:
        slope = dot(linear, d) + sum(w*min(dot(r, d) for r in g) for g, w in tied.items())
        assert slope <= 0


def grid_check(base, groups, h, maximum):
    """Check every mixture in sixteenths using an equivalent integer polynomial."""
    den = lcm(*(q.denominator for row in [base, *h] for q in row),
              *(v.denominator for v in groups.values()), maximum.denominator)
    # Bring each weighted gradient to a common denominator too.
    den = lcm(den, *((w*q).denominator for g, w in groups.items() for d in g for q in d))
    a = tuple(int(den*t*16) for t in base)
    m = [tuple(int(den*t) for t in row) for row in h]
    slopes = [[tuple(int(den*w*t*16) for t in row) for row in g] for g, w in groups.items()]
    for i in range(17):
        for j in range(17-i):
            for k in range(17-i-j):
                x = (i, j, k)
                val = dot(x, sub(a, product(m, x))) + sum(min(dot(x, d) for d in g) for g in slopes)
                assert val <= maximum*den*256
