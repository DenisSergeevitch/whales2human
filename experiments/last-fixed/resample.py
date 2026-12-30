"""T-4279. Empirical bootstrap of 14 fixed test-day scores with verified rounding."""
from collections import Counter, defaultdict
from functools import lru_cache
from fractions import Fraction as Q
from itertools import combinations_with_replacement
from math import comb, factorial, floor, ceil

import numpy as np

M = 10**14
N = 14
TOTAL = N**N
assert TOTAL < 2**63


def ln_range(y, terms=24):
    assert 1 <= y <= 2
    z = (y-1)/(y+1)
    s = 2*sum(z**(2*i+1)/(2*i+1) for i in range(terms))
    return s, s+2*z**(2*terms+1)/((2*terms+1)*(1-z*z))


LOGTWO = ln_range(Q(2))


@lru_cache(None)
def log2_range(x):
    """Enclose M times log2 of a positive fraction between two integers."""
    assert isinstance(x, Q) and x > 0
    e = x.numerator.bit_length()-x.denominator.bit_length()
    if x < Q(2)**e:
        e -= 1
    a, b = ln_range(x*Q(2)**-e)
    low = floor((e+a/LOGTWO[1])*M)
    high = ceil((e+b/LOGTWO[0])*M)
    assert 0 <= high-low <= 2
    return low, high


def half(values):
    """Combine frequencies for two independent groups of seven draws each."""
    freq = Counter()
    for ids in combinations_with_replacement(range(N), 7):
        mass = factorial(7)
        for v in Counter(ids).values():
            mass //= factorial(v)
        freq[sum(values[i] for i in ids)] += mass
    assert sum(freq.values()) == N**7 and len(freq) <= comb(20, 7)
    assert 4*max(map(abs, freq)) < 2**63
    a = np.array(sorted(freq), dtype=np.int64)
    w = np.array([freq[int(x)] for x in a], dtype=np.int64)
    c = np.r_[np.int64(0), np.cumsum(w)]

    def count(k):
        # Nonnegative products with sum at most TOTAL, safe in 64 bits.
        return int(w @ c[np.searchsorted(a, np.int64(k)-a, side='right')])

    assert count(2*a[-1]) == TOTAL and count(2*a[0]-1) == 0

    def quantile(p):
        lo, hi = int(2*a[0])-1, int(2*a[-1])
        while hi-lo > 1:
            m = (lo+hi)//2
            if 40*count(m) >= p*TOTAL:
                hi = m
            else:
                lo = m
        assert 40*count(hi) >= p*TOTAL > 40*count(hi-1)
        return hi

    return count(0), quantile(1), quantile(39)


def alternative(values):
    """Independent 6+8 calculation using ordered sums and Python integers."""
    a = {0: 1}
    for j in range(8):
        b = defaultdict(int)
        for v in values:
            for z, m in a.items():
                b[z+v] += m
        a = b
        if j == 5:
            first = a
    assert sum(first.values()) == N**6 and sum(a.values()) == N**8
    ordered = sorted(a, reverse=True)
    total = weight = 0
    for z in reversed(sorted(first)):
        while ordered and ordered[-1]+z <= 0:
            weight += a[ordered.pop()]
        total += weight*first[z]
    return total


def exact(bounds):
    """The input lists pairs of lower and upper integers, one per window by day."""
    days = []
    for group in bounds.values():
        a, b = zip(*group)
        days.append((sum(a)//len(group), -(-sum(b)//len(group))))
    assert len(days) == N and all(0 <= b-a <= 3 for a, b in days)
    x, y = zip(*days)
    a, b = half(x), half(y)
    assert a[0] == alternative(x) == alternative(y) == b[0]
    print('nonpositive mass', a[0], TOTAL, 'share', f'{a[0]/TOTAL:.11f}')
    print('2.5% and 97.5% quantiles, numerator ranges over', M*N)
    for low, high in zip(a[1:], b[1:]):
        assert 0 <= high-low <= 3*N
        print(low, high, 'about', f'{(low+high)/(2*M*N):+.10f}')
