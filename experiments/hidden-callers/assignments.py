"""Exact switch contrasts from one anonymous interval coloring per piece."""
from bisect import bisect_left
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction as Q
from functools import cached_property, lru_cache
from itertools import pairwise
from math import lcm


def changes(bits):
    return sum(x != y for x, y in pairwise(bits))


@dataclass(frozen=True)
class Piece:
    rank: int
    word: tuple             # focal bits in listed order
    intervals: tuple        # exact (first, last) click times
    labels: tuple           # for zeros only, +1 is B, -1 excludes B

    @property
    def n(self):
        return len(self.word)

    @property
    def m(self):
        return len(self.labels)

    @cached_property
    def adjacent(self):
        zeros = [i for i, x in enumerate(self.word) if not x]
        assert len(zeros) == self.m
        return tuple(j > 0 and zeros[j-1]+1 == i for j, i in enumerate(zeros))

    @cached_property
    def releases(self):
        times = [t for bit, (t, _) in zip(self.word, self.intervals) if not bit]
        return tuple(bisect_left(times, end) for bit, (_, end) in zip(self.word, self.intervals)
                     if not bit)

    @cached_property
    def width(self):
        return max((sum(e > j for e in self.releases[:j+1]) for j in range(self.m)), default=0)

    @cached_property
    def binary(self):
        return self.n*changes(self.word)-2*self.m*(self.n-self.m)

    def value(self, counts, extra):
        # Numerator only. Denominator is the piece length.
        return self.binary + self.n*extra + sum(c*c for c in counts)-self.m**2

    def verify(self, colors, check_time=True):
        """Recompute all speaker counts, intervals and switches directly."""
        if 1 in self.labels:
            assert all(not a or (x == 0) == (a == 1)
                       for a, x in zip(self.labels, colors, strict=True))
        assert len(colors) == self.m
        full = []
        pos = iter(colors)
        for i, bit in enumerate(self.word):
            label = -1 if bit else next(pos)
            if check_time:
                for j, x in enumerate(full):
                    if x == label:
                        assert self.intervals[j][1] <= self.intervals[i][0]
            full.append(label)
        sizes = Counter(full)
        score = self.n*changes(full)-self.n**2+sum(a*a for a in sizes.values())
        return score


def signature(counts, fixed):
    """B counts separately when named, all remaining speakers are anonymous."""
    a = int(fixed)
    return counts[:a]+tuple(sorted(counts[a:], reverse=True))


def update(dest, key, low, high, left, right):
    if key in dest:
        a, b, x, y = dest[key]
        if a <= low:
            low, left = a, x
        if b >= high:
            high, right = b, y
    dest[key] = low, high, left, right


def decode(code, length, base):
    out = []
    for _ in range(length):
        code, x = divmod(code, base)
        out.append(x)
    assert code == 0
    return tuple(reversed(out))


@lru_cache(maxsize=2048)
def orders(adjacent, releases, anchors, cap):
    """Return both achievable extreme switch counts at each count vector."""
    fixed = 1 in anchors
    zeros = (0,)*cap
    active = {(zeros, zeros, -1): (0, 0, 0, 0)}
    base = max(2, cap)
    for i, (adj, release, rule) in enumerate(zip(adjacent, releases, anchors, strict=True)):
        after = {}
        for (counts, busy, last), (lo, hi, left, right) in active.items():
            # The first unused anonymous color represents all unused colors.
            end = counts.index(0, int(fixed))+1 if 0 in counts[int(fixed):] else cap
            for j in range(end):
                if busy[j] > i or (fixed and rule and (j == 0) != (rule == 1)):
                    continue
                new = counts[:j]+(counts[j]+1,)+counts[j+1:]
                locks = busy[:j]+(release,)+busy[j+1:]
                free = tuple(z if z > i+1 else 0 for z in locks)
                cost = int(adj and j != last)
                update(after, (new, free, j), lo+cost, hi+cost, left*base+j, right*base+j)
        active = after
    possibilities = {}
    for (counts, _, _), extremes in active.items():
        update(possibilities, signature(counts, fixed), *extremes)
    return possibilities


def remember(out, h, low, high):
    if h not in out or (low, -high) < (out[h][0], -out[h][1]):
        out[h] = low, high


def bounded(p, cap, occupy=True):
    """At each exact dispersion retain minimum D, then maximum at the same totals."""
    releases = p.releases if occupy else tuple(range(1, p.m+1))
    cap = min(cap, p.m)
    data = orders(p.adjacent, releases, p.labels, cap)
    out = {}
    for counts, (lo, hi, left, right) in data.items():
        a, b = p.value(counts, lo), p.value(counts, hi)
        assert a <= b
        h = p.m-max(counts, default=0)
        remember(out, h, a, b)
    for counts, (lo, hi, left, right) in data.items():
        h = p.m-max(counts, default=0)
        a, b = p.value(counts, lo), p.value(counts, hi)
        if out[h] != (a, b):
            continue
        for code, expected in ((left, a), (right, b)):
            labels = decode(code, p.m, max(2, cap))
            assert p.verify(labels, occupy) == expected
            actual = tuple(labels.count(j) for j in range(cap))
            assert signature(actual, 1 in p.labels) == counts
    return out


@dataclass
class Result:
    total: int
    pooled: Q
    first: int
    initial: Q
    minimum: Q
    threshold: int | None
    before: Q | None
    low: Q | None
    high: Q | None


def combine(panels):
    """Multiple-choice allocation with a common exact denominator."""
    if not panels or any(not v for _, v in panels):
        raise ValueError('No support')
    den = lcm(*(p.n*a.denominator for p, options in panels for pair in options.values() for a in pair))
    totals = {0: (0, 0)}
    for p, options in panels:
        sub = [(k, int(lo*(den//p.n)), int(hi*(den//p.n))) for k, (lo, hi) in options.items()]
        new = {}
        for old, (a, b) in totals.items():
            for k, lo, hi in sub:
                remember(new, old+k, a+lo, b+hi)
        totals = new
    h0 = min(totals)
    threshold = min((k for k, (lo, hi) in totals.items() if lo <= 0), default=None)
    before = low = high = None
    if threshold is not None:
        if h0 < threshold:
            before = Q(min(a for h, (a, b) in totals.items() if h < threshold), den)
            assert before > 0
        low, high = (Q(v, den) for v in totals[threshold])
        assert low <= 0 and low <= high
    return Result(sum(p.n for p, _ in panels), sum(Q(p.binary, p.n) for p, _ in panels),
                  h0, Q(totals[h0][0], den), Q(min(a for a, _ in totals.values()), den),
                  threshold, before, low, high)
