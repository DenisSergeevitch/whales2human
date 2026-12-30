"""Small exact matrices. Only the root finder assumes rational eigenvalues."""
from fractions import Fraction as F
from itertools import permutations
from math import gcd, isqrt, lcm


def transpose(a):
    return [list(r) for r in zip(*a, strict=True)]


def mm(a, *rest):
    for b in rest:
        cols = transpose(b)
        a = [[sum(x*y for x, y in zip(row, col, strict=True)) for col in cols] for row in a]
    return a


def diag(values):
    return [[F(v) if i == j else F(0) for j in range(len(values))]
            for i, v in enumerate(values)]


def identity(n):
    return diag([1]*n)


def column(values):
    return [[F(x)] for x in values]


def scale(a, s):
    return [[x*s for x in row] for row in a]


def add(*arrays):
    return [[sum(entries) for entries in zip(*rows, strict=True)]
            for rows in zip(*arrays, strict=True)]


def sub(a, b):
    return add(a, scale(b, -1))


def inverse(a):
    rows = [list(map(F, x))+y for x, y in zip(a, identity(len(a)), strict=True)]
    for j in range(len(rows)):
        i = next((i for i in range(j, len(rows)) if rows[i][j]), None)
        if i is None:
            raise ValueError("singular matrix")
        rows[i], rows[j] = rows[j], rows[i]
        rows[j] = [x/rows[j][j] for x in rows[j]]
        for k, row in enumerate(rows):
            if k != j:
                rows[k] = [x-row[j]*y for x, y in zip(row, rows[j], strict=True)]
    return [r[len(rows):] for r in rows]


def stationary(p):
    rows = sub(identity(len(p)), p)
    for row in rows:
        row[-1] = F(1)
    w = [inverse(rows)[-1]]
    assert min(w[0]) > 0 and sum(w[0]) == 1 and mm(w, p) == w
    return w


def characteristic(a):
    """Expand det(xI-A) by permutations. Coefficients in ascending powers."""
    n = len(a)
    out = [F(0)]*(n+1)
    for perm in permutations(range(n)):
        sign = (-1)**sum(x > y for i, x in enumerate(perm) for y in perm[i+1:])
        seq = [F(sign)]
        for i, j in enumerate(perm):
            term = [F(0)]*(len(seq)+1)
            for k, coef in enumerate(seq):
                term[k] -= coef*a[i][j]
                if i == j:
                    term[k+1] += coef
            seq = term
        out = [x+y for x, y in zip(out, seq, strict=True)]
    return out


def divisors(n):
    return {d for i in range(1, isqrt(n)+1) if n % i == 0 for d in (i, n//i)}


def roots(a):
    """Distinct rational response probabilities, found without the true c."""
    poly = characteristic(a)
    factors = set()
    while len(poly) > 1:
        if not poly[0]:
            factors.add(F(0))
            poly.pop(0)
            continue
        den = lcm(*(v.denominator for v in poly))
        nums = [int(x*den) for x in poly]
        common = gcd(*nums)
        candidates = sorted({F(x, y) for x in divisors(abs(nums[0])//common)
                             for y in divisors(nums[-1]//common) if x <= y})
        for r in candidates:
            rev = [poly[-1]]
            for term in reversed(poly[1:-1]):
                rev.append(term + r*rev[-1])
            if poly[0] + r*rev[-1] == 0:
                factors.add(r)
                poly = rev[::-1]
                break
        else:
            raise ValueError("no rational response spectrum in [0,1]")
    return sorted(factors)


def projectors(a):
    values = roots(a)
    eye = identity(len(a))
    out = {}
    for c in values:
        result = eye
        for g in values:
            if g != c:
                result = mm(result, scale(sub(a, scale(eye, g)), 1/(c-g)))
        out[c] = result
        assert mm(result, result) == result and mm(a, result) == scale(result, c)
    assert add(*out.values()) == eye
    return out
