"""Rational bounds on centered regression and date-weighted held-out gain."""
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
from math import floor, isqrt

from archive import SCALE

GRID = 10_000
TINY = SCALE**2 // 10**12


@lru_cache(maxsize=16384)
def scatter(rows):
    """Unnormalized within-cell scatter in squared integer units."""
    n = len(rows)
    if n < 2:
        return Q(0), Q(0), Q(0)
    x, y = sum(r.x for r in rows), sum(r.y for r in rows)
    return (sum(r.x*r.x for r in rows) - Q(x*x, n),
            sum(r.x*r.y for r in rows) - Q(x*y, n),
            sum(r.y*r.y for r in rows) - Q(y*y, n))


def pooled(groups):
    xx = xy = yy = Q(0)
    for cell in groups.values():
        a, b, c = scatter(tuple(cell))
        xx, xy, yy = xx+a, xy+b, yy+c
    return xx, xy, yy


def find_edge(ok):
    """Largest grid point satisfying a downward-closed sign test."""
    lo, hi = -1, 1
    while not ok(Q(lo, GRID)):
        lo *= 2
    while ok(Q(hi, GRID)):
        hi *= 2
    while hi - lo > 1:
        mid = (lo+hi)//2
        if ok(Q(mid, GRID)):
            lo = mid
        else:
            hi = mid
    return Q(lo, GRID)


def slopes(fixed, full):
    x, y, z = fixed
    if full[0] <= TINY:
        return Q(0), Q(0)
    if x <= TINY:
        b = isqrt(floor(full[2]/TINY)) + 1
        return Q(-b), Q(b)
    if fixed == full:
        return y/x, y/x
    a, b, c = (u-v for u, v in zip(full, fixed))
    det = a*c-b*b
    assert min(a, c, det) >= 0

    def below(t, sign):
        # sign = -1 tests the negative of the slope by negating y.
        trace = sign*b-t*a
        left = 2*(sign*y-t*x)+trace
        return left >= 0 and left*left >= trace*trace+det

    return find_edge(lambda t: below(t, 1)), -find_edge(lambda t: below(t, -1))


def extreme_mean(fixed, optional, required, upper=False):
    """Every possible size, taking the best prefix for that size."""
    n, total = len(fixed), sum(fixed)
    choices = [Q(total, n)] if n >= required else []
    for value in sorted(optional, reverse=upper):
        n += 1
        total += value
        if n >= required:
            choices.append(Q(total, n))
    return (max if upper else min)(choices)


def averages(fixed, optional, required=1):
    return tuple(extreme_mean([x[j] for x in fixed], [x[j] for x in optional],
                              required, upper=bool(j)) for j in (0, 1))


@lru_cache(maxsize=16384)
def centers(fixed, optional):
    def axis(name):
        known = [getattr(row, name) for row in fixed]
        extra = [getattr(row, name) for row in optional]
        return (extreme_mean(known, extra, 2), extreme_mean(known, extra, 2, True))
    return axis("x"), axis("y")


def rectangle(row, center, beta):
    xs, ys = center
    if xs[0] == xs[1] and ys[0] == ys[1] and beta[0] == beta[1]:
        residual = row.y-ys[0]
        gain = abs(residual)-abs(residual-beta[0]*(row.x-xs[0]))
        return gain, gain
    vals = [b*(row.x-x) for b, x in product(beta, xs)]
    lo, hi = min(vals), max(vals)
    # For fixed v the gain is monotone in a. For fixed a it peaks at v=a.
    gains = []
    for y in ys:
        a = row.y-y
        gains.extend(abs(a)-abs(a-v) for v in (lo, hi))
        if lo <= a <= hi:
            gains.append(abs(a))
    return min(gains), max(gains)


@dataclass(frozen=True)
class Fold:
    mandatory: int
    possible: int
    beta: tuple
    gain: tuple | None


def group(rows):
    by_cell = defaultdict(list)
    for row in rows:
        by_cell[row.cell].append(row)
    return by_cell


def fold(groups, optional, date, refine=None):
    test = []
    fixed, full = {}, {}
    for cell, rows in groups.items():
        train = [r for r in rows if r.date != date]
        test.extend(r for r in rows if r.date == date)
        full[cell] = train
        fixed[cell] = [r for r in train if r.line not in optional]
    beta = slopes(pooled(fixed), pooled(full))
    known, extra = [], []
    for row in test:
        train = full[row.cell]
        if len(train) < 2:
            continue
        certain = fixed[row.cell]
        uncertain = tuple(s for s in train if s.line in optional)
        means = centers(tuple(certain), uncertain)
        must = row.line not in optional and len(certain) >= 2
        lo, hi = rectangle(row, means, beta)
        if refine and uncertain:
            lo = max(lo, refine(row, tuple(certain), uncertain, beta))
            assert lo <= hi
        (known if must else extra).append((lo, hi))
    gain = None
    if known or extra:
        gain = tuple(g/SCALE for g in averages(known, extra))
    return Fold(len(known), len(known)+len(extra), beta, gain)


def overall(folds):
    mandatory = [f.gain for f in folds if f.mandatory]
    possible = [f.gain for f in folds if not f.mandatory and f.possible]
    if not mandatory and not possible:
        return None
    return averages(mandatory, possible)


def enclose(rows, optional, refine=None):
    groups = group(rows)
    beta = slopes(pooled(group(r for r in rows if r.line not in optional)), pooled(groups))
    dates = sorted({r.date for r in rows})
    folds = {d: fold(groups, optional, d, refine) for d in dates}
    return beta, overall(folds.values()), folds
