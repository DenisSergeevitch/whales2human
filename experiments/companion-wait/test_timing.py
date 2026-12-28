"""Opposite sides, a simultaneous surfacing and the five-minute boundary."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from companion_wait import share, sums  # noqa: E402


def test_timing():
    gaps = np.array([[-2, -2, 0, 0, -1, 1], [2, -6, 2, -1, -6, 6]])
    y = np.array([[8], [5]])
    on = np.array([[1], [0]])
    rows = [("sw15_078", y, on, gaps)]
    expected = np.array([[0, .5, .5, 0, 0, 0]] * 2)
    np.testing.assert_array_equal(share(y, on, gaps, same_side=True), expected)
    np.testing.assert_array_equal(sums(rows, same_side=True)["sw15_078"], expected)
    np.testing.assert_array_equal(share(y, on, np.abs(gaps)), [[.5, .5, .5, .5, 0, 0]] * 2)


if __name__ == "__main__":
    test_timing()
