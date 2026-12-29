"""Exact margins for the order score on fixed 30-second comparison windows."""

from collections import defaultdict
from fractions import Fraction as F
from itertools import combinations, product

EPS = F(1, 10000)
LOW, HIGH = 1-F(20, 10**6), 1+F(20, 10**6)


def pairs(marks):
    for i, j in combinations(range(len(marks)), 2):
        x, y, a = marks[i]
        xx, yy, b = marks[j]
        if abs(xx-x) <= 30:
            yield i, j, xx-x, yy-y, a-b


def split(groups):
    by = defaultdict(list)
    for (unit, _, _), marks in groups.items():
        by[unit].append(marks)
    return list(by.values())


def rates(block, move=F(0), only_opposite=False):
    """Test both sides of a tie and the tie itself, for a whole tag pair."""
    grid = {LOW, HIGH, F(1)}
    for marks in block:
        for i, j, x, y, sign in pairs(marks):
            if only_opposite and not sign:
                continue
            # x - q*y + sign*2*move*(1+q) = +/- EPS.
            shift = 2*sign*move
            if y != shift:
                for t in (EPS, -EPS):
                    q = (x+shift-t)/(y-shift)
                    if LOW < q < HIGH:
                        grid.add(q)
    ordered = sorted(grid)
    return sorted(grid | {(x+y)/2 for x, y in zip(ordered, ordered[1:])})


def value(u):
    return int(u > EPS)-int(u < -EPS)


def moved(block, q, d):
    return sum(value(sign*(x-q*y)+2*d*(1+q)) for marks in block
               for _, _, x, y, sign in pairs(marks) if sign)


def timing(groups, us, maximize=False):
    better = max if maximize else min
    d = F(us if maximize else -us, 10**6)
    return sum(better(moved(block, q, d) for q in rates(block, d, True))
               for block in split(groups))


def first_loss(groups):
    if timing(groups, 0) <= 0:
        return 0
    lo, hi = 0, 1
    while timing(groups, hi) > 0:
        lo, hi = hi, 2*hi
    while hi-lo > 1:
        mid = (lo+hi)//2
        if timing(groups, mid) <= 0:
            hi = mid
        else:
            lo = mid
    return hi


def margins(block, q):
    """D and the best reductions from free flips or balanced exchanges."""
    total, calls = 0, 0
    flips, swaps = [], []
    for marks in block:
        weights = [0]*len(marks)
        calls += len(marks)
        for i, j, x, y, sign in pairs(marks):
            w = value(x-q*y)
            weights[i] += w
            weights[j] -= w
            total += sign*w
        left = sorted((w for w, (_, _, a) in zip(weights, marks) if a), reverse=True)
        right = sorted(w for w, (_, _, a) in zip(weights, marks) if not a)
        flips.extend(left)
        flips.extend(-w for w in right)
        swaps.extend(x-y for x, y in zip(left, right))

    def best(savings, step):
        # At most k changed calls, whether or not k is even.
        gains = sorted(savings, reverse=True)
        result = [total]
        for k in range(1, calls+1):
            reduce = 0
            if k % step == 0 and k//step <= len(gains):
                reduce = max(0, gains[k//step-1])
            result.append(result[-1]-reduce)
        return tuple(result)
    return best(flips, 1), best(swaps, 2)


def combine(a, b):
    return tuple(min(a[j]+b[k-j] for j in range(max(0, k+1-len(b)), min(k+1, len(a))))
                 for k in range(len(a)+len(b)-1))


def changes(groups, fixed):
    free, keep = (0,), (0,)
    for block in split(groups):
        options = [margins(block, q) for q in ([F(1)] if fixed else rates(block))]
        a, b = zip(*options)
        free = combine(free, tuple(map(min, zip(*a))))
        keep = combine(keep, tuple(map(min, zip(*b))))
    return free, keep


def matching(marks, q, favorable=False):
    """Cardinality, least and greatest score among largest matchings."""
    right = [i for i, (_, _, z) in enumerate(marks) if z]
    left = [i for i, (_, _, z) in enumerate(marks) if not z]
    if len(left) < len(right):
        right, left = left, right
    index = {x: 1 << k for k, x in enumerate(right)}
    edges = defaultdict(list)
    for i, j, x, y, sign in pairs(marks):
        score = sign*value(x-q*y)
        if score and (not favorable or score > 0):
            if i in index:
                i, j = j, i
            edges[i].append((index[j], score))
    table = {0: (0, 0)}
    for v in left:
        fresh = table.copy()
        for bit, val in edges[v]:
            for used, (lo, hi) in table.items():
                if not (used & bit):
                    a, b = fresh.get(used | bit, (len(marks), -len(marks)))
                    fresh[used | bit] = min(a, lo+val), max(b, hi+val)
        table = fresh
    n = max(k.bit_count() for k in table)
    best = [z for k, z in table.items() if k.bit_count() == n]
    return n, min(a for a, _ in best), max(b for _, b in best)


def support(groups, fixed):
    # Disjoint excerpts have separate vertices. Synchronize q before summing.
    totals = {(0, 0, 0, 0)}
    for block in split(groups):
        outcomes = set()
        for q in ([F(1)] if fixed else rates(block, only_opposite=True)):
            scores = [(*matching(v, q), matching(v, q, True)[0]) for v in block]
            outcomes.add(tuple(map(sum, zip(*scores))))
        totals = {tuple(x+y for x, y in zip(a, b)) for a, b in product(totals, outcomes)}
    bound = lambda r: (min(r), max(r))
    counts, minima, maxima, good = zip(*totals)
    ratios = [F(n+lo, 2*n) for n, lo, _, _ in totals if n]
    return (*bound(counts), min(minima), max(maxima), *bound(good),
            min(ratios) if min(counts) > 0 else None)
