"""Necessary compactness screen from timing plus pressure, allowing any image choices."""
from fractions import Fraction as F
from functools import lru_cache
from math import isqrt

from sample import MU

C, V = 1500, 5
L = C*C - V*V
TICKS = 10**12  # ticks per ms


def marks(samples, q):
    for p in samples:
        for i, pair in enumerate(p.marks):
            depth = []
            for side, (t, _, _) in enumerate(pair):
                k0, z = p.pressure[side]
                r = q if side else 1
                j = t // 100
                cap = min(z[k-k0]+1000+V*r*(abs(t-100*k)+MU) for k in (j, j+1))
                assert cap > 0
                depth.append(cap)
            label = (p.first, i, pair[0][1], pair[1][1])
            yield label, pair[0][0]-q*pair[1][0], 4*L*depth[0]*depth[1]


def intervals(info, q, distance):
    out = []
    for label, center, term in info:
        z = C**2 * distance**2 + term
        # Upper and lower square roots differ by at most 1/TICKS mm*m/s.
        n = isqrt(z.numerator*TICKS**2//z.denominator)
        upper = MU*(1+q) + F(V*distance*TICKS+n+1, L*TICKS)
        out.append((center-upper, center+upper, label))
    return out


def intersect(rows, omit=None):
    lower = max((lo, row) for lo, hi, row in rows if row[2] != omit)
    upper = min((hi, row) for lo, hi, row in rows if row[2] != omit)
    a, b = lower[0], upper[0]
    if a <= b:
        assert a+2*F(1, L*TICKS) <= b, 'refine enclosures before claiming intersection'
    return a, b, lower[1], upper[1]


def constant(samples):
    """Least D surviving the necessary test, with a separate optimization per omission."""
    info = list(marks(samples, F(1)))
    lines = sorted({r[0][2] for r in info})

    @lru_cache(None)
    def rows(d):
        return intervals(info, F(1), d)

    results = []
    for omit in [None] + lines:
        def possible(d):
            a, b, _, _ = intersect(rows(d), omit)
            return a <= b

        if possible(0):
            lo = hi = 0
        else:
            lo, hi = 0, 1000
            while not possible(hi):
                lo, hi = hi, hi*2
            while hi-lo > 1:
                mid = (lo+hi)//2
                if possible(mid):
                    hi = mid
                else:
                    lo = mid
        a, b, left, right = intersect(rows(lo), omit)
        results.append((omit, lo, hi, left, right))
    return results


def summary(samples, clock, report):
    table = constant(samples)
    print('omit_A lower_mm upper_mm latest_lower(first,index,A,B) earliest_upper(first,index,A,B)',
          file=report)
    for row in table:
        print(*row[:3], *(','.join(map(str, t)) for t in row[3:]), file=report)
    print('constant full', *table[0])
    best = min(table[1:], key=lambda row: (row[1], row[0]))
    print('constant easiest omission', *best)
    print('constant excluded at 20m after single series loss',
          sum(r[1] >= 20000 for r in table[1:]), '/', len(table)-1)
    for q, name in [(F(1), 'constant')] + ([(clock[1], 'fitted'), (2-clock[1], 'reversed')]
                                            if clock else []):
        a, b, l, r = intersect(intervals(list(marks(samples, q)), q, 20000))
        print(name, '20m intercept bounds ms', f'{float(a):.9f}', f'{float(b):.9f}', l, r)
        if name == 'fitted':
            assert min(abs(clock[0]-x) for x in (a, b)) > F(1, L*TICKS)
            print('fitted intercept inside', a < clock[0] < b)


def fixed_distance(p, clock):
    """Post hoc. Least cap passing the screen for this excerpt at the fixed line."""
    b, q = clock
    items = list(marks([p], q))
    lo, hi = -1, 20000
    while hi-lo > 1:
        d = (lo+hi)//2
        a, c, _, _ = intersect(intervals(items, q, d))
        if a <= b <= c:
            assert min(b-a, c-b) > F(1, L*TICKS)
            hi = d
        else:
            lo = d
    print('fitted necessary bracket mm', max(0, lo), hi)
