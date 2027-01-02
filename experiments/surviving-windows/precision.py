"""Centered confidence guard and independent polynomial checks for T-4405."""
from collections import Counter
from itertools import product
from math import isqrt, lcm, factorial
from pathlib import Path
from fractions import Fraction as R
import runpy

root = Path(__file__).parent
api = runpy.run_path(str(root/"recover.py"))
examples = runpy.run_path(str(root/"verify.py"))


class Poly(Counter):
    """Integer coefficients with sorted tuples of variable indices."""

    def __add__(self, other):
        out = self.copy()
        out.update(other)
        return out

    def __neg__(self):
        return Poly({k: -v for k, v in self.items()})

    def __sub__(self, other):
        return self + (-other)

    def __mul__(self, other):
        out = Poly()
        for u, a in self.items():
            for v, b in other.items():
                out[tuple(sorted(u+v))] += a*b
        return out

    def derivative(self, i):
        d = Poly()
        for m, c in self.items():
            if i in m:
                j = m.index(i)
                d[m[:j]+m[j+1:]] += c*m.count(i)
        return d

    def evaluate(self, values):
        result = 0
        for monomial, factor in self.items():
            for i in monomial:
                factor *= values[i]
            result += factor
        return result

    def enclosure(self, e):
        radius = sum(abs(v)*e**len(m) for m, v in self.items() if m)
        return self[()]-radius, self[()]+radius

    def guard(self, e):
        # A run contributes to exactly one H cell, possibly the same G
        # cell and at most one T cell in the same row.
        grad = [self.derivative(i) for i in range(12)]
        limits = []
        for i, g, t in product(range(4), range(2), (None, 0, 1)):
            z = grad[i]
            if g:
                z = z+grad[4+i]
            if t is not None:
                z = z+grad[8+2*(i//2)+t]
            limits.append(z.enclosure(e))
        span = max(a[1] for a in limits)-min(a[0] for a in limits)
        rest = sum((len(m)-1)*abs(c)*e**len(m)
                   for m, c in self.items() if len(m) > 1)
        radius = span*e+rest
        return self[()]-radius, self[()]+radius


def expand(h, g, t):
    centered = [Poly({(): value, (i,): 1}) for i, value in enumerate((*h, *g, *t))]
    d, _, v = api["invariants"](centered[:4], centered[4:8], centered[8:])
    return d, v


def inspect(h, g, t):
    api["inspect"](h, g, t)  # check that the input counts are valid
    # 28 exp(-6.5) < .05
    e = 1+isqrt((13*sum(h)-1)//4)
    d, v = expand(h, g, t)
    # Intersect two enclosures for each polynomial, both using the same
    # simultaneous event with the slightly increased 12-count radius.
    def bounds(p):
        a, b = p.guard(e)
        c, d = p.enclosure(e)
        return max(a, c), min(b, d)

    left, right = bounds(d)
    lo, hi = bounds(v)
    if left <= 0 <= right or lo <= 0 <= hi:
        return "abstain"
    return "positive" if lo > 0 else "negative"


def check():
    assert sum(R(13, 2)**j/factorial(j) for j in range(19)) > 560
    h = [12, 31, 24, 15]
    g = [10, 23, 18, 12]
    t = [20, 6, 8, 24]
    c = h+g+t
    d, f = expand(h, g, t)
    grad = [[p.derivative(i) for i in range(12)] for p in (d, f)]
    count = 0
    for v in product((-1, 1), repeat=12):
        points = [x+y for x, y in zip(c, v)]
        a, _, b = api["invariants"](points[:4], points[4:8], points[8:])
        for p, q, y in zip((d, f), grad, (a, b)):
            assert p.evaluate(v) == y
            err = sum(v[i]*q[i].evaluate(v) for i in range(12))
            remainder = sum((len(m)-1)*coef*prod_sign(m, v)
                            for m, coef in p.items() if len(m) > 1)
            assert y-p[()] == err-remainder
            lo, hi = p.enclosure(1)
            assert lo <= y <= hi
        count += 1
    print("signed substitutions", count)


def prod_sign(m, x):
    v = 1
    for i in m:
        v *= x[i]
    return v


def compare(model, expected):
    tables = examples["tables"](model)
    base = lcm(*(x.denominator for m in tables for x in m))
    first = [None, None]
    for j in range(11):
        n = base*10**j
        z = [[int(v*n) for v in m] for m in tables]
        for k, fn in enumerate([api["inspect"], inspect]):
            actual = fn(*z)
            assert actual in ("abstain", expected)
            if actual != "abstain" and first[k] is None:
                first[k] = n
    print(expected, "first on grid, ordinary and centered", *first)


if __name__ == "__main__":
    check()
    compare(examples["lengths"](R(1, 4)), "positive")
    compare(examples["lengths"](R(3, 4)), "negative")
    compare(examples["two_marks"](0), "abstain")
    p = examples["sym"](1, R(1, 4))
    m = examples["scale"](R(3, 8), p)
    compare(examples["mechanism"](examples["ZERO"], m, m, p), "abstain")
