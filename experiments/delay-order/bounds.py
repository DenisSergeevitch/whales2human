"""Bounds on the number of switches. All times are exact integer ticks."""

from bisect import bisect_left, bisect_right
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction as Q
from itertools import pairwise

# TsTo has four decimals at most. Keep motion dilations integral as well.
SECOND = 10_000 * 149


def ticks(t):
    x = t * SECOND
    assert x == int(x) and int(x) % 149 == 0
    return int(x)


def changes(word):
    return sum(u != v for u, v in pairwise(word))


def reference(n, a):
    return Q(2*a*(n-a), n)


@dataclass(frozen=True)
class Series:
    t: tuple
    x: tuple

    @classmethod
    def from_piece(cls, p):
        return cls(tuple(ticks(u.t) for u in p.rows), p.roles)

    @property
    def u(self):
        return reference(len(self.x), sum(self.x))

    @property
    def streams(self):
        return tuple(tuple(t for t, b in zip(self.t, self.x) if k == b)
                     for k in (0, 1))


def available(streams, used, D, both):
    """Choose one of the two first remaining marks in original label order."""
    for b in (0, 1):
        p, q = streams[b], streams[1-b]
        i, j = used[b], used[1-b]
        if i < len(p) and (j == len(q) or p[i] - (D if both or b == 0 else 0) <= q[j]):
            yield b


def verify_order(streams, order, D, both):
    """Earliest placement in the proposed order. Ties are allowed."""
    seen, previous = [0, 0], None
    for b in order:
        t = streams[b][seen[b]]
        seen[b] += 1
        lo = t - (D if both or b == 0 else 0)
        previous = lo if previous is None else max(lo, previous)
        assert previous <= t
    assert tuple(seen) == tuple(map(len, streams))


def pooled(series, D, both):
    streams = series.streams
    ways = {(0, -1): (0, 0)}
    for index in range(len(series.x)):
        after = {}
        for (used1, last), (s, bits) in ways.items():
            for b in available(streams, (index-used1, used1), D, both):
                key = used1+b, b
                z = s+(last >= 0 and b != last), 2*bits+b
                if key not in after or z < after[key]:
                    after[key] = z
        ways = after
    best, bits = min(ways.values())
    order = tuple(map(int, format(bits, f'0{len(series.x)}b')))
    verify_order(streams, order, D, both)
    assert changes(order) == best
    return best


def merge(parts):
    """Union of closed intervals, retaining isolated points."""
    out = []
    for a, b in sorted(parts):
        if out and a <= out[-1][1]:
            out[-1] = out[-1][0], max(out[-1][1], b)
        else:
            out.append((a, b))
    return out


def moving(series, D, smooth, verify=False, gap=0):
    """Assign the zeros to bins between ones. Carry possible last delays."""
    y, x = series.streams
    if not y or not x:
        return 0
    states = {(0, 0): [(0, D)]}
    history = []
    for index, t in enumerate(y):
        radius = (2 * ((t-y[index-1])//149)) if smooth and index else 0
        new = defaultdict(list)
        for k in range(bisect_left(x, t-D), bisect_right(x, t)+1):
            # k is the count of ones before this zero.
            lo = max(0, t-x[k]+gap) if k < len(x) else 0
            hi = min(D, t-x[k-1]-gap) if k else D
            for (prev, cost), intervals in states.items():
                if prev > k:
                    continue
                z = 2-(k == 0) if index == 0 else cost+2*(prev != k)
                for a, b in intervals:
                    left, right = max(lo, a-radius), min(hi, b+radius)
                    if left <= right:
                        new[k, z].append((left, right))
        states = {key: merge(v) for key, v in new.items()}
        if verify:
            history.append((states, radius))
    best, k, z = min((z-(k == len(x)), k, z) for k, z in states)
    if verify:
        d = states[k, z][0][0]
        bins = [k]
        delays = [d]
        for j in range(len(y)-1, 0, -1):
            radius = history[j][1]
            k, z, d = next(
                (p, s, max(a, d-radius))
                for (p, s), intervals in history[j-1][0].items()
                if p <= k and z == s+2*(p != k)
                for a, b in intervals if max(a, d-radius) <= min(b, d+radius))
            bins.append(k)
            delays.append(d)
        verify_bins(x, y, D, smooth, bins[::-1], delays[::-1], best, gap)
    return best


def verify_bins(x, y, D, smooth, bins, delays, best, gap):
    order = []
    values = []
    previous = 0
    for i, (k, d) in enumerate(zip(bins, delays, strict=True)):
        assert previous <= k <= len(x) and 0 <= d <= D
        if i:
            assert 149*abs(d-delays[i-1]) <= 2*(y[i]-y[i-1])*smooth
        order.extend([1]*(k-previous) + [0])
        values.extend(x[previous:k] + (y[i]-d,))
        previous = k
    order.extend([1]*(len(x)-previous))
    values.extend(x[previous:])
    assert values == sorted(values)
    if gap:
        assert all(b-a >= gap for a, b in pairwise(values))
    assert changes(order) == best


def least(series, D, model, verify=False):
    if model in ('P', 'A'):
        return pooled(series, D, model == 'A')
    assert model in ('C', 'M')
    return moving(series, D, model == 'M', verify)


def strict(series, D, model, right=False, verify=False):
    """Strict order at exact D or on its open right neighborhood."""
    if model in ('P', 'A'):
        return pooled(series, D if right or D == 0 else D-1, model == 'A')
    scaled = Series(tuple(4*t for t in series.t), series.x)
    return moving(scaled, 4*D+2*right, model == 'M', verify, gap=1)


def critical(panel, model, open_right=False):
    """First D reaching the shuffle mean. Double before bisection."""
    candidates = {0}
    for block in panel:
        y, x = block.streams
        for a in y:
            for b in x:
                if a >= b or model == 'A':
                    candidates.add(abs(a-b))
    grid = sorted(candidates)
    U = sum(b.u for b in panel)

    def cost(i, check=False):
        if open_right:
            return sum(strict(b, grid[i], model, True, check) for b in panel)
        return sum(least(b, grid[i], model, check) for b in panel)

    if cost(0) <= U:
        return None, None, 0, cost(0, True)
    low = 0
    hi = bisect_right(grid, SECOND//5)-1
    while cost(hi) > U:
        low = hi
        if low+1 == len(grid):
            return grid[low], cost(low, True), None, None
        hi = max(low+1, bisect_right(grid, 2*grid[low])-1)
    while hi-low > 1:
        pivot = (hi+low)//2
        if cost(pivot) > U:
            low = pivot
        else:
            hi = pivot
    return grid[low], cost(low, True), grid[hi], cost(hi, True)
