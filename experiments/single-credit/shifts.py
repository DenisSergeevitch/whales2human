"""Exact legal shifts and expected counts. All positions are integer ticks."""
from bisect import bisect_left
from itertools import pairwise


def allowed(fixed, other, width, end, gap):
    """Return disjoint half-open integer ranges. Positions start at zero."""
    if not other:
        return [(0, width)]
    if not (0 in fixed and end in fixed):
        anchor = 0 if 0 not in fixed else end
        ok = []
        for shift in sorted((anchor-y) % width for y in other):
            times = sorted([*fixed, *((u+shift) % width for u in other)])
            if times[0] == 0 and times[-1] == end and all(
                    0 < b-a <= gap for a, b in pairwise(times)):
                ok.append((shift, shift+1))
        return ok

    blocked = []

    def forbid(start, length):
        if length <= 0:
            return
        a = start % width
        b = a + length
        blocked.append((a, min(b, width)))
        if b > width:
            blocked.append((0, b-width))

    for u, nxt in pairwise([*other, other[0]+width]):
        forbid(end+1-u, width-end-1)
        for x in fixed:
            forbid(x-u, 1)
        distance = nxt-u
        if distance <= gap:
            continue
        for x, z in pairwise(fixed):
            if z-x <= gap:
                continue
            # A long empty span can begin after x or after shifted u.
            forbid(x+gap-distance+1-u, distance-gap)
            forbid(x-u, z-x-gap)
    result = []
    pos = 0
    for a, b in sorted(blocked):
        if a > pos:
            result.append((pos, a))
        pos = max(pos, b)
    if pos < width:
        result.append((pos, width))
    return result


class Expected:
    """Total occupancy, as a prefix sum over positions in one stretch."""

    def __init__(self, fixed, other, width, end, gap):
        support = allowed(fixed, other, width, end, gap)
        assert support and support[0][0] == 0
        self.n = sum(b-a for a, b in support)
        jumps = []
        for y in other:
            for a, b in support:
                i = (a+y) % width
                j = i+b-a
                jumps.extend([(i, 1), (min(width, j), -1)])
                if j > width:
                    jumps.extend([(0, 1), (j-width, -1)])
        self.x, self.height, self.sum = [0], [0], [0]
        for t, change in sorted(jumps):
            self.sum.append(self.sum[-1] + self.height[-1]*(t-self.x[-1]))
            self.height.append(self.height[-1]+change)
            self.x.append(t)
        assert self.sum[-1] == self.n*len(other) and self.height[-1] == 0

    def through(self, last):
        if last < 0:
            return 0
        k = bisect_left(self.x, last+1)-1
        return self.sum[k] + self.height[k]*(last+1-self.x[k])
