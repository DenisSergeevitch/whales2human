"""Supplementary exact tail counts for the whole-week bootstrap law."""
from collections import Counter
from fractions import Fraction
from math import gcd

import numpy as np

from diagnostics import allocations
from weekly import strata


def convolution(shifts, top):
    """k-fold sum distribution truncated above top. Little-endian 56-bit limbs."""
    k = len(shifts)
    assert 1 <= k <= 128  # adding k limbs and a carry stays below 2**64
    width = 56
    limbs = ((k**k).bit_length() + width - 1) // width
    a = np.zeros((limbs, 1), dtype=np.uint64)
    a[0, 0] = 1
    for _ in range(k):
        size = min(top + 1, a.shape[1] + max(shifts))
        b = np.zeros((limbs, size), dtype=np.uint64)
        for offset in shifts:
            n = min(a.shape[1], size - offset)
            if n > 0:
                b[:, offset:offset+n] += a[:, :n]
        for j in range(limbs - 1):
            b[j+1] += b[j] >> width
            b[j] &= (1 << width) - 1
        assert int(b[-1].max()) < 1 << width
        a = b
    return sum(sum(map(int, row)) << (width*j) for j, row in enumerate(a))


def coefficients(shifts, top):
    """Independent Python integers. For F=P^k use P F' = k P' F."""
    k = len(shifts)
    p = Counter(shifts)
    first = p.pop(0)
    terms = sorted(p.items())
    f = [first**k]
    for i in range(1, top+1):
        num = 0
        for j, count in terms:
            if j > i:
                break
            num += ((k+1)*j - i) * count * f[i-j]
        value, rem = divmod(num, first*i)
        assert rem == 0 and value >= 0
        f.append(value)
    return sum(f)


def tail(margins):
    """Probability that the sum of k resampled integer margins is <= 0."""
    k = len(margins)
    if min(margins) > 0:
        return Fraction(0)
    if max(margins) <= 0:
        return Fraction(1)
    lower = min(margins)
    offsets = [x - lower for x in margins]
    unit = gcd(*offsets)
    shifts = [x // unit for x in offsets]
    top = (-k * lower) // unit
    count = convolution(shifts, top)
    assert count == coefficients(shifts, top)
    return Fraction(count, k**k)


def rates(panel):
    """Each tail has its own least and most adverse fixed filling."""
    for sign in (1, -1):
        margins = [[12*s.n + sign*25*s.d for s in row]
                   for row in panel if row[0].n]
        yield tail([max(v) for v in margins]), tail([min(v) for v in margins])


def report_tails(table):
    for panel in strata(table):
        k = sum(row[0].n > 0 for row in panel)
        for name, (best, worst) in zip(("<=-4", ">=+4"), rates(panel)):
            assert best <= worst
            status = "below" if 40*worst < 1 else "above" if 40*worst > 1 else "equal"
            print("exact", k, name, "min/max %", f"{float(100*best):.10g}",
                  f"{float(100*worst):.10g}", "max", status, "2.5%")


def example_tails(table, witness):
    base = [next(s for s in row if not s.cost) for row in table.values()]
    for name, states in (("none", base), ("three", witness)):
        masses = [tail([12*s.n + sign*25*s.d for s in states if s.n])
                  for sign in (1, -1)]
        print("exact 2022", name, "<=-4 / >=+4 %", *(f"{float(100*x):.9f}" for x in masses))


def enclosure(margins):
    """Outward probability bounds. Lost rounding mass cannot increase later."""
    k = len(margins)
    assert 1 <= k <= 128
    scale = 1 << 56
    if min(margins) > 0:
        return Fraction(0), Fraction(0)
    if max(margins) <= 0:
        return Fraction(1), Fraction(1)
    lower = min(margins)
    offsets = [m - lower for m in margins]
    end = -k * lower + 1
    a = np.array([scale], dtype=np.uint64)
    lost = 0
    for _ in range(k):
        b = np.zeros(min(end, len(a) + max(offsets)), dtype=np.uint64)
        for x in offsets:
            n = min(len(a), len(b)-x)
            if n > 0:
                b[x:x+n] += a[:n]
        # sum(a) <= scale and even k coincident copies fit in uint64.
        b //= k
        a = b
        lost += len(b)
    total = int(a.sum())
    return Fraction(total, scale), Fraction(min(total+lost, scale), scale)


def exact_minimum(table):
    """Least admissions that pass the exact-law diagnostic in 2022."""
    def margin(s):
        return 12*s.n + 25*s.d

    rows = list(table.values())
    assert all(bool(r[0].n) == bool(r[-1].n) for r in rows)
    assert sum(r[0].n > 0 for r in rows) == 30
    assert sum(min(s.n for s in r) for r in rows) >= 300
    assert sum(min(12*s.n - 25*s.d for s in r) for r in rows) > 0
    assert tail([min(12*s.n - 25*s.d for s in r) for r in rows if r[0].n]) < Fraction(1, 40)
    reduced = []
    for row in rows:
        choices = []
        for price in sorted({s.cost for s in row}):
            best = max((s for s in row if s.cost == price), key=margin)
            if not choices or margin(best) > margin(choices[-1]):
                choices.append(best)
        reduced.append(choices)
    assert sum(margin(r[0]) for r in reduced) > 0
    exhausted, prior = [], Fraction(1)
    for cost in range(1 + sum(r[-1].cost for r in reduced)):
        tried, best_upper, candidates = 0, Fraction(1), []
        for choice in allocations(reduced, cost):
            tried += 1
            m = [margin(s) for s in choice if s.n]
            lo, hi = enclosure(m)
            if 40*lo < 1:
                p = tail(m)
                assert lo <= p <= hi
                if 40*p < 1:
                    return exhausted, choice
            # Keep every possible minimizer at an exhausted cost. Weekly
            # permutations give identical laws. Count all surviving ties.
            if lo <= best_upper:
                candidates.append((lo, tuple(sorted(m))))
                best_upper = min(best_upper, hi)
        if tried:
            contenders = {m for lo, m in candidates if lo <= best_upper}
            best = min(map(tail, contenders))
            assert 40*best >= 1
            prior = min(best, prior)
            print("cost", cost, "best exact lower tail % at or below cost",
                  f"{float(100*prior):.9f}")
        exhausted.append(tried)
    return exhausted, None
