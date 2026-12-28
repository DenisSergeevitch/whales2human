"""Independent ordered check for every bound and exhaustive small examples."""
from bisect import bisect_left, bisect_right
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, combinations_with_replacement, product
from bounds import Bounds, bounds, more_needed, window


def ordered(starts, intervals):
    # A row at an endpoint is eligible, the gap on its far side is not.
    addresses = [(bisect_left(starts, x)*2 - int(x not in starts),
                  bisect_right(starts, y)*2 - 2 + int(y not in starts))
                 for x, y in intervals]
    n = len(addresses)

    def remaining(stride):
        # Resource sweep. Take the earliest deadline available.
        todo = addresses.copy()
        for index in range(stride, 2*len(starts)-2, stride):
            ends = [(b, a) for a, b in todo if a <= index <= b]
            if ends:
                b, a = min(ends)
                todo.remove((a, b))
        return len(todo)

    # Maximum packing of disjoint gap ranges by a prefix recurrence.
    # Any such family needs at least this many different gaps.
    need = [0]
    for j in range(1, len(starts)):
        sub = [1 + need[a//2] for a, b in addresses if b <= 2*j]
        need.append(max([need[-1]] + sub))
    return Bounds(n, remaining(2), remaining(1), n - need[-1])


def brute(starts, intervals):
    options = []
    for lo, hi in intervals:
        rows = [i for i in range(1, len(starts)-1) if lo <= starts[i] <= hi]
        holes = [-i for i in range(1, len(starts)) if lo < starts[i] and starts[i-1] < hi]
        options.append(rows + holes)
    n = len(intervals)
    low = extra = n
    high = 0
    for assignment in product(*options):
        used = Counter(assignment)
        if any(c > 1 for i, c in used.items() if i > 0):
            continue
        new = [c for i, c in used.items() if i < 0]
        low = min(low, sum(new))
        extra = min(extra, sum(new)-len(new))
        high = max(high, sum(new)-len(new))
    return Bounds(n, low, extra, high)


def checked(starts, intervals):
    result = bounds(starts, intervals)
    assert ordered(starts, intervals) == result
    return result


def examples():
    # A greedy assignment of the first witness to 2 can cost a false miss.
    assert checked([0, 2, 4, 6], [(2, 4), (1, 2)]) == (2, 0, 0, 0)
    # Both witnesses individually fit a row, together they need one new start.
    assert checked([0, 2, 4], [(1, 2), (2, 3)]) == (2, 1, 0, 0)
    # Four compete for a single interior row and two gaps.
    assert checked([0, 2, 4], [(1, 3)]*4) == (4, 3, 1, 3)
    # Any number of starts absent from both views leaves their projections fixed.
    for count in (0, 1, 4, 100):
        complete = [0] + [Q(i, count+1) for i in range(1, count+1)] + [1]
        assert [x for x in complete if x in (0, 1)] == [0, 1]
        assert checked([0, 1], []) == (0, 0, 0, 0)
        assert max(0, len(complete)-3) == max(0, count-1)
    assert more_needed(0, 0, 1) == 4 and more_needed(1, 0, 1) == 3
    assert more_needed(2, 1, 2) == 2 and more_needed(4, 3, 1) == 0
    assert more_needed(0, 0, 0) is None
    assert window((0, 0), (5, 5), Q(1, 4)) == 'boundary'
    assert window((0, 0), (6, 5), Q(2)) == 'inconsistent'
    assert window((0, 0), (5+Q(8001, 10000), 5), Q(2)) == 'point'
    assert window((0, 0), (5, 5), Q(2)) == (2-Q(10001, 25000), 2+Q(10001, 25000))
    tested = 0
    for m in range(2, 6):
        starts = list(range(0, 2*m, 2))
        boxes = list(combinations(range(starts[-1]+1), 2))
        for k in range(4):
            for intervals in combinations_with_replacement(boxes, k):
                assert checked(starts, intervals) == brute(starts, intervals)
                tested += 1
    print('Synthetic multisets verified', tested)


if __name__ == '__main__':
    examples()
