"""Exact power over all orientation counts at fixed unordered-pair quotas."""
from fractions import Fraction as R
from itertools import product
from math import comb, prod
from conditional import upper, reverse, ALPHA


def quotas(m):
    # Hold the two forward-count differences fixed within each line.
    b = [comb(m, i) for i in range(m+1)]
    winners = [0, 0, 0]
    cells = 0
    for u, v in product(range(-m, m+1), repeat=2):
        lo, hi = max(0, -u, -v), min(m, m-u, m-v)
        if lo > hi:
            continue
        base = [b[t+u]*b[t+v]*b[t] for t in range(lo, hi+1)]
        total = sum(w << (t+lo) for t, w in enumerate(base))
        tail = 0
        cells += len(base)
        for t in range(hi, lo-1, -1):
            w = base[t-lo]
            tail += w << t
            if tail*40 > total:
                break
            # Integer weights for the three product-binomial laws.
            winners[0] += w << (t+u)
            winners[1] += w << (3*t+u+v)
            winners[2] += w << (3*t+2*u+v)
    assert cells == (m+1)**3
    return tuple(R(n, d**m) for n, d in zip(winners, (12, 27, 30)))


def direct(m):
    checks = [(R(2, 3), R(1, 2), R(1, 2)), (R(2, 3),)*3, (R(4, 5), R(2, 3), R(1, 2))]
    result = [R(0)]*3
    for x in product(range(m+1), repeat=3):
        table = x + tuple(m-t for t in x) + (0,)
        if upper(table) <= ALPHA < upper(reverse(table)):
            for i, p in enumerate(checks):
                result[i] += prod(comb(m, t)*r**t*(1-r)**(m-t) for t, r in zip(x, p))
    return tuple(result)


if __name__ == '__main__':
    print('quota, total, boundary, balanced, unequal')
    for m in (10, 20, 40, 80, 160):
        values = quotas(m)
        assert values[0] <= ALPHA
        if m == 10:
            assert values == direct(m)
        print(m, 3*m, *(f'{float(x):.9f}' for x in values))
