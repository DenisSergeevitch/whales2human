"""Small rational matrices for checking exact laws, with row probabilities."""
from fractions import Fraction as F
from functools import reduce
from operator import add, sub


def eye(n):
    return [[F(i == j) for j in range(n)] for i in range(n)]


def ones(n):
    return [[F(1)] for _ in range(n)]


def combine(op, a, b):
    return [[op(x, y) for x, y in zip(r, s, strict=True)]
            for r, s in zip(a, b, strict=True)]


def minus(a, b):
    return combine(sub, a, b)


def total(arrays):
    return reduce(lambda a, b: combine(add, a, b), arrays)


def product(a, *rest):
    for b in rest:
        cols = list(zip(*b, strict=True))
        a = [[sum(x*y for x, y in zip(row, col, strict=True)) for col in cols]
             for row in a]
    return a


def inverse(a):
    """Gauss-Jordan over the rationals."""
    n = len(a)
    rows = [list(map(F, r)) + s for r, s in zip(a, eye(n), strict=True)]
    for j in range(n):
        pivot = next((i for i in range(j, n) if rows[i][j]), None)
        if pivot is None:
            raise ValueError("singular matrix")
        rows[pivot], rows[j] = rows[j], rows[pivot]
        rows[j] = [x / rows[j][j] for x in rows[j]]
        for i in range(n):
            if i != j and rows[i][j]:
                rows[i] = [x - rows[i][j]*y for x, y in zip(rows[i], rows[j])]
    return [r[n:] for r in rows]


def stationary(p):
    n = len(p)
    system = minus(eye(n), p)
    for row in system:
        row[-1] = F(1)
    w = [inverse(system)[-1]]
    assert product(w, p) == w and min(w[0]) >= 0 and sum(w[0]) == 1
    return w


class Law:
    """At true starts F means miss, D[m] means record m. M skips any misses."""

    def __init__(self, f, d):
        self.f, self.d = f, d
        self.n = n = len(f)
        self.one = ones(n)
        self.p = total([f, *d])
        assert all(min(row) >= 0 for mat in [f, *d] for row in mat)
        assert product(self.p, self.one) == self.one
        # For substochastic F a singular I-F means there is a closed
        # class of perpetual misses. F itself can be singular.
        try:
            runs = inverse(minus(eye(n), f))
        except ValueError as e:
            raise ValueError("no eventual detection") from e
        self.m = [product(runs, event) for event in d]
        self.q = total(self.m)
        assert product(self.q, self.one) == self.one
        self.pi = stationary(self.p)
        self.w = stationary(self.q)
        self.coverage = product(self.pi, total(d), self.one)[0][0]
        assert product(self.w, runs, self.one)[0][0] * self.coverage == 1
