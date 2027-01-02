"""T-4277. Minimum change of an equal design with both margins fixed."""

import argparse
import sys
from fractions import Fraction
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csr_matrix, hstack, identity, kron, vstack

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pace  # noqa: E402


def rational(a):
    return [Fraction(float(t)).limit_denominator(10**6) for t in a]


def dot(u, v):
    return sum(int(a)*b for a, b in zip(u, v, strict=True))


def multiply(matrix, x):
    m = matrix.tocsr()
    assert m.shape[1] == len(x)
    out = []
    for i in range(m.shape[0]):
        out.append(sum(int(m.data[k])*x[m.indices[k]]
                       for k in range(m.indptr[i], m.indptr[i+1])))
    return out


def certified(c, a, b, m, d):
    """Minimum c*x subject to a*x=b, m*x<=d and nonnegative x."""
    assert all(v.dtype.kind in "iu" for v in (c, a, b, m, d))
    result = linprog(c, A_ub=m, b_ub=d, A_eq=a, b_eq=b, method="highs")
    if not result.success:
        raise ArithmeticError(result.message)
    x = rational(result.x)
    y = rational(result.eqlin.marginals)
    z = rational(result.ineqlin.marginals)
    if min(x) < 0 or max(z) > 0:
        raise ArithmeticError("sign")
    if multiply(a, x) != b.tolist():
        raise ArithmeticError("margin")
    if any(v > rhs for v, rhs in zip(multiply(m, x), d.tolist(), strict=True)):
        raise ArithmeticError("primal")
    if any(u+v > rhs for u, v, rhs in zip(multiply(a.T, y), multiply(m.T, z), c.tolist(), strict=True)):
        raise ArithmeticError("dual")
    if dot(c, x) != dot(b, y) + dot(d, z):
        raise ArithmeticError("objectives")
    return dot(c, x), x


def closest(gaps, totals, tv):
    """x has mean one, in multiples of the product design mass."""
    donors, levels = gaps.shape
    n = donors * levels
    k = n if tv else 1
    zero = np.zeros(n, dtype=int)
    one = np.ones(n, dtype=int)
    eye = identity(n, dtype=int)
    rows = kron(identity(donors, dtype=int), np.ones((1, levels), dtype=int))
    cols = kron(np.ones((1, donors), dtype=int), identity(levels, dtype=int))
    a = hstack([vstack([rows, cols]), csr_matrix((donors + levels, k), dtype=int)])
    b = np.r_[np.full(donors, levels), np.full(levels, donors)]
    gap = gaps.ravel()
    tilt = csr_matrix(np.r_[gap, np.zeros(k, dtype=int)][None, :])
    limit = eye if tv else csr_matrix(one[:, None])
    constraints = [tilt, hstack([eye, -limit])]
    rhs = np.r_[0, one]
    if not tv:
        constraints.append(hstack([-eye, -limit]))
        rhs = np.r_[rhs, -one]
    c = np.r_[zero, np.ones(k, dtype=int)]
    m = vstack(constraints)
    minimum, solution = certified(c, a, b, m, rhs)
    x = solution[:n]
    if not dot(totals.ravel(), x):
        # Keep the optimum fixed. A positive-yield solution, if any, is needed.
        e, q = minimum.numerator, minimum.denominator
        _, solution = certified(np.r_[-totals.ravel(), np.zeros(k, dtype=int)],
                                vstack([a, csr_matrix((q*c)[None, :])]), np.r_[b, e], m, rhs)
        x = solution[:n]
    yield_sum = dot(totals.ravel(), x)
    assert yield_sum > 0 and dot(gap, x) == 0
    assert minimum == (sum(abs(t-1) for t in x)/2 if tv else max(abs(t-1) for t in x))
    return minimum/n if tv else minimum, yield_sum/(2*n)


def free(gaps):
    """First possible symmetric relative change without fixed margins, up to 100%."""
    v = sorted(gaps.ravel().tolist())
    median = v[len(v)//2]
    dev = sum(abs(t-median) for t in v)
    radius = Fraction(sum(v), dev)
    assert 0 < radius <= 1
    signs = [(median > t) - (median < t) for t in v]
    neutral = -Fraction(sum(signs), signs.count(0))
    assert abs(neutral) <= 1
    x = [1 + (s or neutral)*radius for s in signs]
    assert sum(x) == len(v) and min(x) >= 0 and dot(v, x) == 0
    return radius


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", type=Path)
    toy = np.array([[2, -1], [-1, 2]])
    assert closest(toy, abs(toy), True)[0] == Fraction(1, 6)
    assert closest(toy, abs(toy), False)[0] == free(toy) == Fraction(1, 3)
    print("two by two check passed")
    fast, _ = pace.design(parser.parse_args().table)
    mass = pace.support_after_cut(pace.array(fast, False, 20))[:, 2:, :]
    gaps = mass[:, :, 0] - mass[:, :, 1]
    totals = mass.sum(axis=2)
    assert (gaps.sum(), totals.sum()) == (38, 346)
    # Independent lower bounds using fixed row sums alone.
    minimum = gaps.min(axis=1, keepdims=True)
    median = np.sort(gaps, axis=1)[:, 2:3]
    nonnegative = gaps - minimum
    excess = int(np.maximum(nonnegative-2, 0).sum())
    spread = int(np.abs(gaps-median).sum())
    tv_bound = Fraction(int(gaps.sum())-excess, 2*gaps.size)
    relative_bound = Fraction(int(gaps.sum()), spread)
    print("counts by signed gap", sorted(Counter(gaps.ravel().tolist()).items()))
    print("after subtracting row minima", sorted(Counter(nonnegative.ravel().tolist()).items()))
    print("excess over two, absolute deviation from row medians", excess, spread)
    print("free relative threshold", free(gaps))
    for tv in [True, False]:
        val, remaining = closest(gaps, totals, tv)
        assert val == (tv_bound if tv else relative_bound)
        print("TV" if tv else "relative", str(val), float(val))
        print("attained, yield sum", str(remaining), float(remaining))


if __name__ == "__main__":
    main()
