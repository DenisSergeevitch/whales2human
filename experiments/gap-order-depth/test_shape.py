"""Small exact checks with no tag data. Enumerate ordered fits instead of pooling."""

import sys
from fractions import Fraction as F
from itertools import combinations_with_replacement, product
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_shape
import shape


def exhaustive(q, r, w, anchored):
    levels = sorted(set(q))
    # Every optimal constant block is either at zero or at its weighted mean.
    candidates = {F(0)}
    for i, lo in enumerate(levels):
        for hi in levels[i:]:
            keep = [j for j, a in enumerate(q) if lo <= a <= hi]
            candidates.add(sum(w[j] * r[j] for j in keep) / sum(w[j] for j in keep))
    best = F(0)
    for values in combinations_with_replacement(sorted(candidates), len(levels)):
        fit = dict(zip(levels, values))
        if anchored and any(a <= 1 and fit[a] > 0 or a >= 1 and fit[a] < 0 for a in levels):
            continue
        gain = sum(c * (b * b - (b - fit[a]) ** 2) for a, b, c in zip(q, r, w))
        best = max(best, gain)
    return best


def test_bounds():
    w = [F(i, 10) for i in [3, 1, 4, 2]]
    for q in ([2, F(1, 2), 1, 2], [F(3, 4), 3, 2, F(1, 4)], [1] * 4):
        for r in product([-2, 1], repeat=4):
            expected = []
            for sign, anchor in [(1, True), (1, False), (-1, False)]:
                y = [F(sign * b) for b in r]
                best = exhaustive(q, y, w, anchor)
                assert check_shape.curve_gain(zip(q, y, w), anchor) == best
                expected.append(float(best))
            _, actual = shape.ceiling(np.array(q, object), np.array(w, float), np.array(r))
            np.testing.assert_allclose(actual, expected, rtol=0, atol=1e-12)


if __name__ == "__main__":
    test_bounds()
