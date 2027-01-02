"""Sharp bridge counts for interval-valued marks, conditional on fixed cuts."""
from itertools import pairwise
from typing import NamedTuple


class Range(NamedTuple):
    least: int
    most: int
    always: int  # bit set for each individually necessary join
    ever: int    # bit set for each individually possible join

    def extend(self, bit, statuses):
        return Range(self.least + min(statuses), self.most + max(statuses),
                     self.always | (bit if min(statuses) else 0),
                     self.ever | (bit if max(statuses) else 0))

    def combine(self, other):
        return Range(min(self.least, other.least), max(self.most, other.most),
                     self.always & other.always, self.ever | other.ever)


def connected(x, y, intervals, step):
    """Propagate the feasible interval of the last occupied time."""
    lo, hi, closed_hi = x, x, True
    for a, b in intervals:
        low = max(a, lo)
        high = min(b, hi+step, y)
        # Need a strict increase. The upper step bound is inclusive.
        incl_low = low > lo
        incl_high = high < y and (high < hi+step or closed_hi)
        if low > high or (low == high and not (incl_low and incl_high)):
            return False
        lo, hi, closed_hi = low, high, incl_high
    return y-hi < step or (y-hi == step and closed_hi)


def statuses(x, y, intervals, step):
    """Intervals have positive overlap with the open gap, in endpoint order."""
    out = set()
    left = [x] + [max(x, a) for a, _ in intervals]
    right = [min(y, b) for _, b in intervals] + [y]
    if any(v-u > step for u, v in zip(left, right)):
        out.add(0)
    if connected(x, y, intervals, step):
        out.add(1)
    assert out
    return out


def bridges(times, intervals, movable, step=10):
    assert all(x <= y for x, y in pairwise(times))
    assert all(times[0] < a < b < times[-1] for a, b in intervals)
    assert all(a <= c and b <= d for (a, b), (c, d) in pairwise(intervals))
    current = {0: Range(0, 0, 0, 0)}
    for gap, (x, y) in enumerate(pairwise(times)):
        if x == y:
            assert gap not in movable
            continue
        after = {}
        for start, summary in current.items():
            for stop in range(start, len(intervals)+1):
                if stop > start:
                    a, b = intervals[stop-1]
                    if b <= x or a >= y:
                        break
                if stop < len(intervals) and intervals[stop][1] <= y:
                    continue
                moves = (statuses(x, y, intervals[start:stop], step)
                         if gap in movable else {0})
                trial = summary.extend(1 << gap, moves)
                after[stop] = trial if stop not in after else after[stop].combine(trial)
        current = after
    return current[len(intervals)]


def next_to_old(times, intervals, movable, step=10):
    adjacent = inside = 0
    for i in movable:
        x, y = times[i:i+2]
        for lo, hi in intervals:
            if x < lo and hi < y:
                inside += 1
                adjacent += int(y-x <= 2*step or hi <= x+step or lo >= y-step)
    return inside, adjacent
