"""Exact interval allocation. No dependency on recordings."""
from fractions import Fraction
from itertools import pairwise
from typing import NamedTuple


class Bounds(NamedTuple):
    witnesses: int
    least_new: int
    least_extra: int
    most_extra: int


def window(left, right, t, path=Fraction(2, 5)):
    """Two paired starts (A, B) in seconds. Return an interval or a reason."""
    limits = []
    for a, b in (left, right):
        lag = t - b
        width = path + Fraction(1, 50000)*abs(lag)
        limits.append((a + lag - width, a + lag + width))
    low = max(x for x, _ in limits)
    high = min(y for _, y in limits)
    if low > high:
        return 'inconsistent'
    if low == high:
        return 'point'
    if not left[0] < low < high < right[0]:
        return 'boundary'
    return low, high


def choices(starts, interval):
    """Interior listed rows have even addresses, open gaps odd addresses."""
    lo, hi = interval
    assert starts[0] <= lo < hi <= starts[-1]
    points = [2*i for i, t in enumerate(starts[1:-1], 1) if lo <= t <= hi]
    gaps = [2*i+1 for i, (x, y) in enumerate(pairwise(starts))
            if max(lo, x) < min(hi, y)]
    assert gaps
    return points, gaps


def matched(edges):
    """Augment one witness at a time through alternating paths."""
    owner = {}

    def add(i, seen):
        for slot in edges[i]:
            if slot in seen:
                continue
            seen.add(slot)
            if slot not in owner or add(owner[slot], seen):
                owner[slot] = i
                return True
        return False

    for i in range(len(edges)):
        add(i, set())
    return len(owner)


def bounds(starts, intervals):
    assert len(starts) >= 2 and all(x < y for x, y in pairwise(starts))
    options = [choices(starts, x) for x in intervals]
    n = len(options)
    least = n - matched([rows for rows, _ in options])
    excess = n - matched([rows + gaps for rows, gaps in options])
    # Fewest distinct open gaps covering all witnesses.
    hits = 0
    last = -1
    for end, begin in sorted((gaps[-1], gaps[0]) for _, gaps in options):
        if last < begin:
            hits += 1
            last = end
    assert 0 <= excess <= least <= n and excess <= n - hits
    return Bounds(n, least, excess, n - hits)


def more_needed(n, ceiling, slots, target=3):
    """Fewest additional starts compatible with reaching target excess."""
    if not slots:
        return None
    return max(0, target - ceiling) if n else target + 1
