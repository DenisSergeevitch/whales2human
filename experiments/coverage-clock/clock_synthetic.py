"""Synthetic exact clocks. No recordings required."""
from fractions import Fraction as Q
from itertools import product
from math import inf
from clockmath import DRIFT, P, Point, checked, propagate, required, step_limit


def synthetic():
    # Adjacent comparisons pass. One continuous offset still cannot fit.
    hits = [Point(100*k, Q(3*k, 10), k) for k in range(3)]
    assert all(propagate(hits[i:i+2]) for i in range(2))
    assert not propagate(hits)
    assert required(hits) == (Q(298, 1000), 0, Q(98, 1000))
    assert propagate(hits, Q(98, 1000))
    assert not propagate(hits, Q(98, 1000)-Q(1, 10**8))
    # A clock jump is unnecessary in a file anchored on both sides.
    anchors = [Point(0, 0, 0), Point(20, 0, 0)]
    lo, hi = checked(anchors, 10, 0, inf)
    assert (lo, hi) == (10-2*P-10*DRIFT, 10+2*P+10*DRIFT)
    assert checked(anchors, 30, 1, inf) == (-inf, inf)
    assert step_limit(anchors, 10, 0, hi-10, lo+10) == inf
    # Unsupported middle file, exact positive tolerance and a failed limit.
    anchors = [Point(0, 0, 0), Point(20, 0, 2)]
    edge = step_limit(anchors, 10, 1, 1, 19)
    assert edge == 1-2*P-10*DRIFT
    assert checked(anchors, 10, 1, edge) == (9, 11)
    assert checked(anchors, 10, 1, edge+Q(1, 10**8))[0] < 9
    # Same-file contradiction independent of the jump budget.
    impossible = [Point(0, 0, 0), Point(1, 1, 0)]
    assert required(impossible)[2] == inf and not propagate(impossible, inf)

    trials = 0
    for steps in product((0, 1), repeat=3):
        files = [0]
        for x in steps:
            files.append(files[-1]+x)
        for offsets in product((-P, 0, 2*P), repeat=4):
            points = [Point(i*10, v, f) for i, (v, f) in enumerate(zip(offsets, files))]
            base, free, needed = required(points)
            assert propagate(points, 0, base)
            assert propagate(points, inf, free)
            for s in (Q(0), Q(1, 10), Q(1), inf):
                feasible = (free <= P if s == inf else needed <= s)
                assert propagate(points, s) == feasible
                if feasible:
                    a, b = checked(points, 15, files[1], s)
                    assert (10 <= a <= b <= 20) == (s <= step_limit(points, 15, files[1], 10, 20))
                trials += 1
    print('Synthetic clock checks', trials)


if __name__ == '__main__':
    synthetic()
