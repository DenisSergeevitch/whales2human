"""Exact two-path timing check. No data files needed for the synthetic tests.

Usage: python3 -IB gap_check.py
Each (series, midpoint, lag) is one retained pair of arrivals. Use int, Fraction,
Decimal or decimal strings in a single time unit. r is dimensionless. The solver
uses the entire closed [lo, hi]. The geometric condition H > M is separate.
"""
from fractions import Fraction as F
from itertools import combinations, product
from math import lcm
from random import Random


def exact(x):
    if isinstance(x, float):
        raise TypeError("Pass an exact time or a decimal string")
    return F(x)


def solve(points, g, lo, hi, r=F(3, 500), allow_twins=False):
    """Return maximal closed intervals of H, keeping feasible singletons."""
    data = [(key, exact(t), exact(lag)) for key, t, lag in points]
    g, lo, hi, r = map(exact, (g, lo, hi, r))
    if g < 0 or lo > hi or not 0 <= r < 2:
        raise ValueError("Require g >= 0, lo <= hi and 0 <= r < 2")
    scale = lcm(g.denominator, lo.denominator, hi.denominator,
                *(x.denominator for _, t, lag in data for x in (t, lag)))
    g, lo, hi = (int(x * scale) for x in (g, lo, hi))
    ids = {key: 2*i for i, key in enumerate(dict.fromkeys(x[0] for x in data))}
    rows = [(ids[key], int(t * scale), int(lag * scale)) for key, t, lag in data]

    # 2*i + a is the literal "series i uses path a".
    permanent, windows = set(), set()
    bounds = {lo, hi}
    for (i, t, l), (j, u, h) in combinations(rows, 2):
        d = t - u
        if abs(l-h) * r.denominator > abs(d) * r.numerator or abs(d) < g:
            if i == j:
                return []
            permanent.update(((i, j), (i+1, j+1)))
        if i == j or not g:
            continue
        for a, b, center in ((i+1, j, d), (i, j+1, -d)):
            left, right = center - g, center + g
            if left >= hi or right <= lo:
                continue
            # These are OPEN windows. The optional hole is the exact twin.
            for x, y in (((left, center), (center, right)) if allow_twins
                         else ((left, right),)):
                if x < hi and y > lo:
                    windows.add((a, b, x, y))
                    if lo <= x <= hi:
                        bounds.add(x)
                    if lo <= y <= hi:
                        bounds.add(y)

    values = sorted(bounds)
    pos = {x: 2*i for i, x in enumerate(values)}
    n = 2 * len(ids)
    width = 2 * len(values) - 1
    full = (1 << width) - 1
    # Even bits represent endpoint values. Odd bits represent open cells.
    # Reachability for every H is computed in parallel by bitwise operations.
    reach = [[full if i == j else 0 for j in range(n)] for i in range(n)]
    for a, b in permanent:
        reach[a][b ^ 1] = reach[b][a ^ 1] = full
    for a, b, x, y in windows:
        first = 0 if x < lo else pos[x] + 1
        stop = width if y > hi else pos[y]
        mask = ((1 << (stop-first)) - 1) << first
        reach[a][b ^ 1] |= mask
        reach[b][a ^ 1] |= mask

    # Boolean Floyd-Warshall over the implication graph for each bit.
    for k, out in enumerate(reach):
        active = [(j, mask) for j, mask in enumerate(out) if mask]
        for row in reach:
            via = row[k]
            if via:
                for j, mask in active:
                    row[j] |= via & mask
    good = full
    for i in range(0, n, 2):
        good &= ~(reach[i][i+1] & reach[i+1][i])

    # A finite union of closed timing solutions is closed. Any run of
    # feasible bits must begin and end at an even index, including ties.
    result = []
    while good:
        first = (good & -good).bit_length() - 1
        after = (good | (good-1)) + 1
        stop = (after & -after).bit_length() - 1
        assert first % 2 == 0 and stop % 2 == 1
        result.append((F(values[first//2], scale), F(values[(stop-1)//2], scale)))
        good >>= stop
        good <<= stop
    return result


def oracle(points, g, lo, hi, r, twins):
    """Independent small integer cases. All boundaries fall on integer ticks."""
    keys = list(dict.fromkeys(key for key, _, _ in points))
    feasible = set()
    for labels in product((0, 1), repeat=len(keys)):
        x = dict(zip(keys, labels))
        if any(x[i] == x[j] and abs(a-b) > r * abs(t-u)
               for (i, t, a), (j, u, b) in combinations(points, 2)):
            continue
        for h in range(2 * lo, 2 * hi + 1):
            emit = [(2*t - h*x[i], x[i]) for i, t, _ in points]
            if all(abs(s-v) >= 2*g or (twins and s == v and i != j)
                   for (s, i), (v, j) in combinations(emit, 2)):
                feasible.add(h)
    ans = []
    for h in sorted(feasible):
        if h-1 not in feasible:
            first = h
        if h+1 not in feasible:
            assert first % 2 == h % 2 == 0
            ans.append((first//2, h//2))
    return ans


def tests():
    a = [('A', 0, 0), ('B', 6, 1), ('B', 8, 1), ('A', 14, 0)]
    for twins in (False, True):
        expected = [(0, 5), (7, 7), (9, 11)]
        if twins:
            expected[1:2] = [(6, 6), (7, 7), (8, 8)]
        assert solve(a, 1, 0, 11, 0, twins) == expected
        assert solve(a, 1, 7, 7, 0, twins) == [(7, 7)]
        assert solve(a, 1, 5, 9, 0, twins) == [(5, 5)] + expected[1:-1] + [(9, 9)]
        print('twins', twins, 'closed intervals', expected)
    assert solve(a, 3, 0, 11) == []
    assert solve([(0, 0, 0), (1, 7, 1), (2, 10, 2)], 0, 0, 1, 0) == []
    assert solve([(0, 0, 0), (0, 500, 3)], 500, 2, 5) == [(2, 5)]
    assert solve([(0, 0, 0), (0, 500, '3.0000000000000001')], 0, 0, 1) == []
    rgen = Random(18063)
    for rep in range(500):
        items = [(rgen.randrange(5), rgen.randrange(16), rgen.randrange(4))
                 for _ in range(rgen.randrange(9))]
        g = rgen.randrange(5)
        lo = rgen.randrange(5)
        hi = rgen.randrange(lo, 18)
        rate = rgen.choice((F(0), F(3, 500), F(1, 3), F(5, 4)))
        s = F(1, rgen.choice((1, 3, 1009)))
        # Permutation, common time origin, lag offset and rational rescaling.
        data = [(i, t*s + 10**18, l*s-7) for i, t, l in reversed(items)]
        for twins in (False, True):
            want = [(a*s, b*s) for a, b in oracle(items, g, lo, hi, rate, twins)]
            got = solve(data, g*s, lo*s, hi*s, rate, twins)
            assert got == want, (rep, data, g, lo, hi, twins, want, got)
    print('1000 random comparisons against exhaustive labeling passed')


if __name__ == '__main__':
    tests()
