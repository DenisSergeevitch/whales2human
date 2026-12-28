"""Exact finite witnesses for T-4399. Python 3.11+, no packages or files."""
from collections import defaultdict
from fractions import Fraction as R
from itertools import product
from math import prod
import argparse


def cheb(k, x):
    """T_k by doubling, also for large exact rational arguments."""
    if k < 0:
        raise ValueError("nonnegative degree required")
    a, b = 1, x
    for bit in bin(k)[2:]:
        cross = 2*a*b - x
        if bit == "0":
            a, b = 2*a*a - 1, cross
        else:
            a, b = cross, 2*b*b - 1
    return a


def bound(k, b, gamma):
    if k < 1 or not 0 < gamma <= b < 1:
        raise ValueError("require k >= 1 and 0 < gamma <= b < 1")
    return R(2)/(1 + cheb(k, 1 + 2*gamma/b))


def design(k, b, gamma, alpha, d):
    """Sufficient length, given a guaranteed lower bound d on visible U."""
    c = bound(k, b, gamma)
    if not 0 < alpha <= 1 or not 0 < d <= 18:
        raise ValueError("require share in (0,1] and floor in (0,18]")
    if alpha <= c:
        return None  # sufficient test does not apply
    h = k + (k % 2 == 0)
    if d == 18:
        r = 1
    else:
        z = (18+d)/(18-d)

        def ok(n):
            return cheb(n, z)*(alpha-c) > alpha+c

        lo, hi = 0, 1
        while not ok(hi):
            lo, hi = hi, 2*hi
        while hi-lo > 1:
            mid = (lo+hi)//2
            if ok(mid):
                hi = mid
            else:
                lo = mid
        r = hi
        assert ok(r) and not ok(r-1)
    return r, 2*h+k+6 + (r-1)*(2*h+6)


def interpol(nodes, x):
    return [prod((x-y)/(z-y) for y in nodes if y != z) for z in nodes]


def extrema(k, b):
    # All extrema rational for these three degrees.
    return [[R(0), b], [R(0), b/2, b], [R(0), b/4, 3*b/4, b]][k-1]


def common(k, b, gamma, t):
    xs = extrema(k, b)
    c = bound(k, b, gamma)
    left = {}
    right = {(-gamma, t): c}
    for i, (x, v) in enumerate(zip(xs, interpol(xs, -gamma))):
        assert (-1)**i*v > 0
        (left if i % 2 == 0 else right)[x, t] = c*abs(v)
    moment = lambda law, j: sum(v*x**j for (x, _), v in law.items())
    diff = [moment(left, j)-moment(right, j) for j in range(k+2)]
    assert not any(diff[:-1]) and diff[-1] != 0
    return left, right, diff[-1]


def weak(b, gamma, limit, alpha):
    """Four marks. Correlated corrections on a 4 by 2 grid."""
    xs = extrema(3, b)
    ts = [limit, limit/2]
    li = interpol(xs, -gamma)
    t = limit
    while True:
        t /= 2
        lj = interpol([R(0)] + [z*z for z in ts], t*t)[1:]
        if alpha*sum(map(abs, li))*sum(map(abs, lj)) <= 1-alpha:
            break
    null = defaultdict(R, {(0, t): alpha})
    alt = defaultdict(R, {(-gamma, t): alpha})
    for x, u in zip(xs, li):
        for y, v in zip(ts, lj):
            a = alpha*u*v
            pos, neg = (null, alt) if a > 0 else (alt, null)
            pos[x, y] += abs(a)
            neg[0, y] += abs(a)
    for law in (null, alt):
        law[0, limit] += 1-sum(law.values())
    return dict(null), dict(alt), t


def mul(a, b):
    return tuple(tuple(sum(x*y for x, y in zip(row, col))
                       for col in zip(*b)) for row in a)


def channel(b, x, t):
    """Return pairs of mark operators for unchecked, no, yes in state space."""
    states = (1, -1)
    mat = lambda f: tuple(tuple(f(i, j) for j in states) for i in states)
    miss = mat(lambda i, j: (b+x*i*j)/2)
    ops = {}
    for y in (0, 1):
        s = 2*y-1
        free = mat(lambda i, j: R(1, 4)+s*t*(i+j)/2)
        yes = mat(lambda i, j: (1-b)/4+s*t*((1-x)*i+(1-b)*j)/2)
        no = mul(miss, free)
        for i, j in product(range(2), repeat=2):
            assert min(miss[i][j], yes[i][j], no[i][j]) >= 0
            assert yes[i][j]+no[i][j] == free[i][j]
        ops[y] = {None: free, 0: no, 1: yes}
    p = mat(lambda i, j: (1+x*i*j)/2)
    for i, j in product(range(2), repeat=2):
        assert p[i][j] == miss[i][j]+sum(v[1][i][j] for v in ops.values())
        assert sum(v[None][i][j] for v in ops.values()) == R(1, 2)
    return ops


def experiment(b, law):
    assert all(v >= 0 and t > 0 for (x, t), v in law.items())
    assert sum(law.values()) == 1
    return [(v, channel(b, x, t)) for (x, t), v in law.items() if v]


def prob(mix, marks, gaps):
    total = R(0)
    for weight, ops in mix:
        row = ((R(1, 2), R(1, 2)),)
        for y, a in zip(marks, (None,)+gaps, strict=True):
            row = mul(row, ops[y][a])
        total += weight*sum(row[0])
    return total


def verify(b, null, alt, k, nmax=4):
    left, right = experiment(b, null), experiment(b, alt)
    checked = 0
    for n in range(1, nmax+1):
        mass = defaultdict(R)
        for gaps in product((None, 0, 1), repeat=n-1):
            mask = tuple(q is not None for q in gaps)
            if sum(mask) > k:
                continue
            for marks in product((0, 1), repeat=n):
                v = prob(left, marks, gaps)
                assert v == prob(right, marks, gaps)
                mass[mask] += v
                checked += 1
        assert set(mass.values()) == {R(1)}
    return checked


def examples():
    b, g = R(1, 2), R(1, 4)
    t = (1-b)/(8*(1+b))
    for k in (1, 2, 3):
        a, z, delta = common(k, b, g, t)
        n = verify(b, a, z, k)
        print("k", k, "critical", bound(k, b, g), "cells", n,
              "next moment difference", delta)
    a, z, weak_t = weak(b, g, t, R(99, 100))
    print("ordinary 99/100, t", weak_t, "cells", verify(b, a, z, 3))
    for name, law in (("null", a), ("alternative", z)):
        print(name, "as (lambda, t, mass)")
        for (x, y), v in sorted(law.items()):
            if v:
                print(" ", x, y, v)
    for answer in (None, 1):
        for n in (5, 6):
            args = ((1,)*n, (answer,)*(n-1))
            delta = prob(experiment(b, a), *args)-prob(experiment(b, z), *args)
            print("all ones", n, "answer", answer, "difference", delta)
    d = 18*t**4
    print("floor", d, "degree and length", design(1, b, g, R(4, 5), d))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--k", type=int)
    parser.add_argument("--b", type=R, default=R(1, 2))
    parser.add_argument("--gamma", type=R, default=R(1, 4))
    parser.add_argument("--alpha", type=R)
    parser.add_argument("--floor", type=R)
    a = parser.parse_args()
    if a.k is None:
        examples()
    else:
        print("critical share", bound(a.k, a.b, a.gamma))
        h = a.k + (a.k % 2 == 0)
        print("weighted length", 2*h+a.k+5)
        if a.alpha is not None and a.floor is not None:
            v = design(a.k, a.b, a.gamma, a.alpha, a.floor)
            print("ordinary degree and length", v or "no guarantee by this test")
