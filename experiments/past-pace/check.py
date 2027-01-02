"""Rebuild prefixes, enumerate endpoint corners and integrate between sign changes."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from geometry import MS2, bounds, placement
from panel import forecasts, read


def prefix_check(group, pair, past, matching):
    cutoff = min(c.times[0] for c in pair)
    # Hide all later starts and clip any unfinished span to the cutoff.
    spans = {c.line: (c.times[0], min(c.times[-1], cutoff))
             for c in group if c.times[0] < cutoff}
    solos = {}
    for c in group:
        if c.line not in spans:
            continue
        start, end = spans[c.line]
        if end == cutoff or any(i != c.line and a < end and b > start
                                for i, (a, b) in spans.items()):
            continue
        key = (c.role, c.form if matching else None)
        solos[key] = max(solos.get(key, (end, 0)), (end, c.line))
    for current, expected in zip(pair, past):
        key = (current.role, current.form if matching else None)
        assert solos.get(key, (0, 0))[1] == (expected.line if expected else 0)


def corners(A, B, delta, K):
    ratios = []
    for i, j, k, l in product((-delta, delta), repeat=4):
        u, v, w, z = A[0]+i, A[-1]+j, B[0]+k, B[-1]+l
        h = max(0, min(v, z)-max(u, w))
        for c, x, y in product((1, K), repeat=3):
            ratios.append((c*h+x*(v-u-h)) / (c*h+y*(z-w-h)))
    return min(ratios), max(ratios)


def segments(A, B, r, q, delta, K):
    """Sign of (integral A - r*q² integral B) at every extreme speed.

    Interpolate each piecewise linear function on the B-offset axis.
    Repeat in reciprocal orientation for the other side of the interval.
    """
    a, b = A[-1]-A[0], B[-1]-B[0]
    start, end = (F(0), a) if A[0] < B[0] else (-b, F(0))
    excluded = [(i-A[0]) - (j-B[0]) for i in A for j in B]
    cuts = {start, end}
    for z in excluded:
        cuts.update((z-MS2, z+MS2))
    checks = []
    for sign, p, s, R in [(1, a, b, r*q*q), (-1, b, a, q*q/r)]:
        i, j, k, l = delta, p-delta, -delta, s+delta
        knots = sorted({start, end} | {sign*(x-y) for x in (i, j) for y in (k, l)})
        cuts.update(knots)
        def differences(t, i=i, j=j, k=k, l=l, R=R, sign=sign):
            h = max(0, min(j, l+sign*t)-max(i, k+sign*t))
            return [c*h+x*(j-i-h) - R*(c*h+y*(l-k-h))
                    for c, x, y in product((1, K), repeat=3)]
        checks.append(differences)
        for lo, hi in zip(knots, knots[1:]):
            for z, w in zip(differences(lo), differences(hi)):
                if z*w < 0:
                    cuts.add(lo + z*(hi-lo)/(z-w))
    cuts = sorted(z for z in cuts if start <= z <= end)
    bad = total = F(0)
    for lo, hi in zip(cuts, cuts[1:]):
        t = (lo+hi)/2
        if any(abs(t-z) <= MS2 for z in excluded):
            continue
        total += hi-lo
        if any(min(test(t)) > 0 for test in checks):
            bad += hi-lo
    return bad/total if total else None


def verify(A, B, r, q=F(103, 100), delta=MS2, K=2):
    assert bounds(A, B, delta, K) == corners(A, B, delta, K)
    assert placement(A, B, r, q, delta, K) == segments(A, B, r, q, delta, K)


def main(path):
    a, b = (F(0), F(1)), (F(1, 4), F(3, 4))
    assert bounds(a, a, F(0)) == (1, 1)
    assert bounds(a, b, F(0)) == (F(3, 2), 3)
    assert bounds(a, (F(1), F(2)), F(0)) == (F(1, 2), 2)
    for r, delta in product((F(1, 4), F(1), F(3, 2), F(5, 2), F(4)), (F(0), MS2)):
        verify(a, b, r, F(1), delta)
        verify(b, a, 1/r, F(1), delta)
    print("synthetic containment, ties, disjoint spans and reversed roles passed")
    for field, matching in [("guy_coda_type", False), ("guy_coda_type", True),
                            ("decision_tree_coda_type", True)]:
        panel, counts = forecasts(read(path, field), matching, prefix_check)
        for case in panel:
            A, B = (c.times for c in case.current)
            verify(A, B, case.past[0].duration / case.past[1].duration)
        print(field, "matching", matching, "prefixes", counts["kept"],
              "corner and offset checks", len(panel))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
