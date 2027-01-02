"""T-4447. Centered integer enclosures for fixed, independent qualifying runs."""
from argparse import ArgumentParser
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from math import isqrt, lcm, prod


def certify(a, c, e, b, q):
    """Integer sign null using t=(a+b)/q and d=(a*b-c*e)/q²."""
    m, w = a+b, a*b-c*e
    if m > q:
        return "persistence"
    if m < q and (4*w <= -q*q if 2*m <= q else w <= -m*(q-m)):
        return "excess"
    return "abstain"


def lattice(q):
    rows = [(i, j) for i in range(1, q) for j in range(1, q+1-i)]
    counts = defaultdict(int)
    for (a, c), (e, b) in product(rows, repeat=2):
        label = certify(a, c, e, b, q)
        for x, y in product(range(c, q+1-a), range(e, q+1-b)):
            value = q-x-y
            if label == "persistence":
                assert value > 0
            elif label == "excess":
                assert value < 0
            if value >= 0 and a+b < q:
                A = max(a, b)
                assert c+e <= q
                if 2*A >= q:
                    assert c*e <= A*(q-A)
                else:
                    assert 4*c*e <= q*q
            counts[label] += 1
    print("lattice denominator", q, "K", len(rows)**2,
          "K,P", sum(counts.values()), sorted(counts.items()))


class Polynomial(dict):
    """Sparse homogeneous polynomials. A monomial stores every factor index."""
    def __add__(self, other):
        result = Polynomial(self)
        for k, v in other.items():
            result[k] = result.get(k, 0) + v
            if not result[k]:
                del result[k]
        return result

    def __neg__(self):
        return Polynomial({m: -a for m, a in self.items()})

    def __sub__(self, other):
        return self + (-other)

    def __mul__(self, other):
        if isinstance(other, int):
            return Polynomial({m: a*other for m, a in self.items()})
        result = defaultdict(int)
        for i, a in self.items():
            for j, b in other.items():
                result[tuple(sorted(i+j))] += a*b
        return Polynomial({k: x for k, x in result.items() if x})

    def band(self, center, radius, n):
        """Expand at the observed panel and enclose each remaining monomial."""
        coefficients = defaultdict(int)
        for factors, value in self.items():
            for subset in range(1 << len(factors)):
                keep = []
                term = value
                for pos, index in enumerate(factors):
                    if subset >> pos & 1:
                        keep.append(index)
                    else:
                        term *= center[index]
                coefficients[tuple(keep)] += term
        low = high = 0
        for powers, amount in coefficients.items():
            lo, hi = amount, amount
            for index in set(powers):
                m = powers.count(index)
                left = -min(radius, center[index])
                right = min(radius, n-center[index])
                if m % 2:
                    left, right = left**m, right**m
                else:
                    left, right = 0, max(left**m, right**m)
                values = (lo*left, lo*right, hi*left, hi*right)
                lo, hi = min(values), max(values)
            low += lo
            high += hi
        return low, high


def matrix_product(a, b):
    return tuple(a[i]*b[j]+a[i+1]*b[j+2] for i in (0, 2) for j in (0, 1))


def det(a):
    return a[0]*a[3] - a[1]*a[2]


def matrices():
    h, g, t = [[Polynomial({(idx,): 1}) for idx in range(j, j+4)]
               for j in (0, 4, 8)]
    adj = h[3], -h[1], -h[2], h[0]
    diff = tuple(a-b for a, b in zip(h, t))
    m = matrix_product(matrix_product(g, adj), matrix_product(diff, adj))
    D = det(h)
    L = D*D
    W = det(g)*det(diff)
    Z = m[0] + m[3] - L
    return D, W, Z, (W-Z)*4+L, L-Z*2


D, W, Z, BALANCED, HALF = matrices()


def classify(h, g, t):
    for row in (h, g, t):
        if len(row) != 4 or any(type(x) is not int or x < 0 for x in row):
            raise ValueError("use four nonnegative integer counts per table")
    if not sum(h) or any(x > y for x, y in zip(g, h)):
        raise ValueError("require a nonempty H and G <= H entry by entry")
    if any(sum(t[i:i+2]) > sum(h[i:i+2]) for i in [0, 2]):
        raise ValueError("too many third marks for this first mark")
    return recentered(tuple(h), tuple(g), tuple(t))


def recentered(h, g, t, check=None):
    n = sum(h)
    x = h+g+t
    if check is not None:
        trace, delta = check
        def value(poly):
            return sum(c*prod(x[j] for j in ids) for ids, c in poly.items())
        scale = value(D)**2
        assert value(Z) == (1-trace)*scale
        assert value(W) == (1-trace+delta)*scale
    rad = 1+isqrt(4*n-1)
    lo, hi = D.band(x, rad, n)
    if lo <= 0 <= hi:
        return "abstain"
    zl, zh = Z.band(x, rad, n)
    if zh < 0:
        return "persistence"
    if zl > 0:
        if BALANCED.band(x, rad, n)[1] < 0:
            return "excess"
        upper = max(lo*lo, hi*hi)*max(0, W.band(x, rad, n)[1])
        if HALF.band(x, rad, n)[0] > 0 and zl*zl > upper:
            return "excess"
    return "abstain"


def panels(a, c, e, b):
    # Q = 10 A / det(110 I - K_int) using K = K_int / 100.
    # Work with unnormalized columns of A = adj(110 I - K_int).
    A = 110-b, c, e, 110-a
    delta = det(A)
    assert delta > 0
    z = (A[0]+A[2], A[1]+A[3])
    square = matrix_product(A, A)
    H = tuple(x*z[i//2] for i, x in enumerate(A))
    denom = sum(H)
    rows = [tuple(F(x, denom) for x in H),
            (F(z[0]*delta, 100*denom), F(0), F(0), F(z[1]*delta, 100*denom)),
            tuple(F(10*x*z[i//2], delta*denom) for i, x in enumerate(square))]
    assert sum(rows[0]) == 1
    unit = lcm(*(x.denominator for v in rows for x in v))
    for j in range(15):
        n = unit*10**j
        yield n, [tuple(int(x*n) for x in v) for v in rows]


TEST = [
    ("ambiguous", (40, 20, 20, 40), None),
    ("trace", (60, 15, 15, 60), 4732000),
    ("balanced", (20, 70, 70, 20), 25600000),
    ("capped", (40, 58, 58, 40), 61440000000),
    ("boundary", (20, 50, 58, 20), None),
    ("stochastic", (60, 40, 40, 60), 16200000),
]


def stress():
    for name, k, quoted in TEST:
        expected = certify(*k, 100)
        t, d = F(k[0]+k[3], 100), F(det(k), 10000)
        first = None
        for n, rows in panels(*k):
            label = recentered(*rows, check=(t, d))
            assert label in (expected, "abstain")
            if label != "abstain" and first is None:
                first = n
            assert classify(*rows) == label
        print(name, "quoted", quoted, "recentered", first)
    for j in range(15):
        m = 10**j
        x = ((m,)*4, (0,)*4, (m,)*4)
        assert recentered(*x) == "abstain"
        assert classify(*x) == "abstain"
    print("singular control and 90 panels checked")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    for key in ["h", "g", "t"]:
        parser.add_argument("--"+key, type=int, nargs=4)
    arg = parser.parse_args()
    if any([arg.h, arg.g, arg.t]):
        if not all([arg.h, arg.g, arg.t]):
            parser.error("provide all three tables")
        print(classify(arg.h, arg.g, arg.t))
    else:
        lattice(17)
        stress()
