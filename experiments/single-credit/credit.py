"""One order per stretch for the observations and all comparison placements."""
from bisect import bisect_left, bisect_right
from itertools import pairwise
from math import fsum, isclose

from readings import T
from shifts import Expected


def cells(raw, mobile, starts, unit=T):
    origin = raw[0]
    end = raw[-1] - origin
    width = end + 4*unit
    moved = tuple(t-origin for t in mobile)
    fixed = tuple(sorted(set(t-origin for t in raw) - set(moved)))
    support = Expected(fixed, moved, width, end, 60*unit)
    t = [s-origin for s in starts]
    edges = {-1, 0, width}
    for s in t:
        edges.update(v for v in (s-10*unit, s, s+4*unit, s+10*unit)
                     if 0 <= v <= width)
    data = [[], []]
    counts = [[0, 0, 0], [0, 0, 0]]
    for x, y in pairwise(sorted(edges)):
        seen = bisect_right(moved, y) - bisect_right(moved, x)
        # Each interval (x,y] has constant eligibility and sign.
        full = seen*width - len(moved)*(y-max(0, x))
        fixed_ends = seen*support.n - support.through(y)+support.through(x)
        m = bisect_left(t, y)
        for k, (a, b) in enumerate(((bisect_left(t, y-4*unit), m),
                                    (bisect_left(t, y-10*unit), bisect_left(t, y+10*unit)))):
            if a < b:
                counts[k][0] += seen
                counts[k][1] += seen*(b-a)
                counts[k][2] += seen*(b-a > 1)
                data[k].append((a, m, b, full, fixed_ends))
    return counts, data, (width, support.n)


def prepare(data, weights, mode):
    """rows is common to both contrasts, indexed by right candidate limit."""
    rows = [[] for _ in range(len(weights)+1)]
    for k, panel in enumerate(data):
        for rec in panel:
            i, mid, stop = rec[:3]
            v = rec[3+mode]
            if v:
                terms = [v*weights[j]*(1 if j < mid else -1)
                         for j in range(i, stop)]
                rows[stop].append((k, i, terms))
    return rows


def replay(rows, order):
    """Score one shared priority order or a named comparison."""
    n = len(rows)-1
    if isinstance(order, tuple):
        assert sorted(order) == list(range(n))
        ranks = [0]*n
        for r, idx in enumerate(order):
            ranks[idx] = r
    additions = [[], []]
    for end, cells_ in enumerate(rows):
        for gate, start, terms in cells_:
            if order == "all":
                term = sum(terms)
            elif order == "uniform":
                term = fsum(terms)/len(terms)
            else:
                best = min(range(start, end), key=ranks.__getitem__)
                term = terms[best-start]
            additions[gate].append(term)
    return tuple(map(fsum if order == 'uniform' else sum, additions))


def orders(rows):
    """Four orders realizing min A, max A, min B and max B respectively."""
    n = len(rows)-1
    dp = {(i, i): (0,)*4 for i in range(n+1)}
    pick = {}
    for i in reversed(range(n)):
        gains = [[0]*n for _ in range(2)]
        for j in range(i+1, n+1):
            # For this left limit add cells ending at j-1.
            for gate, start, terms in rows[j]:
                if start >= i:
                    for k, term in enumerate(terms, start):
                        gains[gate][k] += term
            values = [float("-inf")]*4
            winners = [None]*4
            for k in range(i, j):
                left, right = dp[i, k], dp[k+1, j]
                a, b = gains[0][k], gains[1][k]
                for h, inc in enumerate((-a, a, -b, b)):
                    total = left[h] + inc + right[h]
                    if total > values[h]:
                        values[h], winners[h] = total, k
            dp[i, j] = values
            pick[i, j] = winners

    def visit(i, j, h):
        if i < j:
            k = pick[i, j][h]
            yield k
            yield from visit(i, k, h)
            yield from visit(k+1, j, h)

    for h in range(4):
        order = tuple(visit(0, n, h))
        estimate = replay(rows, order)[h//2]
        assert isclose(estimate, dp[0, n][h]*(1 if h%2 else -1), abs_tol=1e-11)
        yield order


LABELS = ("all", "earliest", "latest", "uniform", "min A", "max A", "min B", "max B")


def scores(data, weights, mode):
    table = prepare(data, weights, mode)
    first = tuple(range(len(weights)))
    strategies = ("all", first, first[::-1], "uniform", *orders(table))
    return [replay(table, order) for order in strategies]
