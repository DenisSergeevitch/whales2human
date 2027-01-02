"""Examples with analytically known answers. No observations required."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from coupling import Triangle, pair


def examples():
    # Same-time case: the reverse direction is the time-reversed correlation.
    x = np.sqrt(2) * np.array([1., 0., -1., 0.])
    y = np.sqrt(2) * np.array([0., 1., 0., -1.])
    grid = (1, -1, 2, -2)
    same, aligned = pair(x, y, grid)
    np.testing.assert_allclose([same.var(), aligned.var()], [.5, 1])
    # A directional statistic need not have this property.
    same, aligned = pair(x, x, grid)
    np.testing.assert_allclose([same.var(), aligned.var()], [1, .5])

    # Every feasible triangle has one edge of absolute length 3 in expectation,
    # and at most one in any draw. The other two lengths must then be 1 and 2.
    # The indicators below each have mean 1/3. Their intersection can occupy
    # 0 or 1/3: take cyclic or anticyclic orders of (1,2,3), with both signs.
    # Thus their centered sum has variance from 2/9 to 8/9.
    s = np.array([-3, -2, -1, 1, 2, 3])
    x = (abs(s) == 1) - 1/3
    y = (abs(s) == 2) - 1/3
    lo, hi = Triangle(s).extrema(x, y, np.zeros_like(x))
    np.testing.assert_allclose([lo.cost, hi.cost], [2/9, 8/9])

    # With only lengths 1 and 2 every valid triple needs one 2, but the
    # three required marginals together call for 1.5 per triple.
    try:
        Triangle(grid).extrema(x[:4], y[:4], y[:4])
    except ArithmeticError as error:
        if "infeasible" not in str(error).lower():
            raise
    else:
        raise AssertionError("impossible marginals were accepted")
    print("PASS: two pair controls, triangle endpoints and infeasible grid")


if __name__ == "__main__":
    examples()
