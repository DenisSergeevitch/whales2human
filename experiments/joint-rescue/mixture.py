"""Sharp finite limits for random threshold policies on the M-alone trial."""
import argparse
from bisect import bisect_left
from fractions import Fraction
from pathlib import Path

import numpy as np


def envelope(points):
    """Upper concave envelope of increasing cost, one vertex per distinct cost."""
    best = {}
    for x, y in points:
        best[x] = max(best.get(x, 0), y)
    hull = []
    for x, y in sorted(best.items()):
        while len(hull) >= 2:
            a, b = hull[-2]
            c, d = hull[-1]
            if (d-b)*(x-c) > (y-d)*(c-a):
                break
            hull.pop()
        hull.append((x, y))
    return hull


def certify(bg, weak, budget):
    # A threshold takes the whole block of tied scores. Strong targets affect
    # neither coordinate, so dropping their score-only changes is exact.
    blocks = {}
    for col, values in enumerate((bg, weak)):
        for score in values:
            blocks.setdefault(score, [0, 0])[col] += 1
    points = [(0, 0)]
    for key in sorted(blocks, reverse=True):
        x, y = points[-1]
        a, b = blocks[key]
        points.append((x+a, y+b))
    hull = envelope(points)
    left, right = next((p, q) for p, q in zip(hull, hull[1:])
                       if p[0] <= budget <= q[0])
    x, y = left
    u, v = right
    weight = Fraction(budget-x, u-x)
    value = y + weight*(v-y)
    # Independent reconstruction by two sorted lists and binary search.
    b, w = sorted(bg), sorted(weak)
    counts = {(0, 0)}
    for t in b+w:
        counts.add((len(b)-bisect_left(b, t), len(w)-bisect_left(w, t)))
    assert counts == set(points)
    # Supporting line H <= intercept + slope*F. Taking expectations gives
    # the bound for any randomized threshold independent of the window.
    slope = Fraction(v-y, u-x)
    intercept = y-slope*x
    assert slope >= 0 and left in counts and right in counts
    assert all(h <= intercept+slope*f for f, h in counts)
    assert 0 <= weight <= 1 and (1-weight)*x+weight*u == budget
    assert intercept+slope*budget == value
    deterministic = max(h for f, h in counts if f <= budget)
    assert deterministic <= value
    return deterministic, left, right, weight, slope, intercept, value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--work', type=Path, required=True)
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError('Assertions must be enabled')
    # Tie, strictly dominated point, vertical improvement, whole-block mixing.
    assert certify([1, 1], [1, 1], 1)[-1] == 1
    assert certify([3, 1], [4, 2], 1)[-1] == 2
    assert certify([3, 2, 1], [2, 2], 1)[-1] == 1
    for tag in 'NV':
        a = np.load(args.work / f'strict_{tag}.npy', allow_pickle=False)
        assert a.shape == (8000, 3) and np.isfinite(a).all()
        d, p, q, weight, m, c, val = certify(a[::2, 2], a[1::4, 2], 40)
        print(f'{tag} deterministic {d}, support {p} and {q}, weight on second {weight}')
        print(f'H <= {c} + ({m}) F. At E[F] <= 40, max E[H] = {val} '
              f'({float(val)/20:.5f}% of 2000). Reaches 1000? {val >= 1000}')


if __name__ == '__main__':
    main()
