"""Synthetic checks for the training and evaluation placements."""

from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sample as s


class SampleShift(unittest.TestCase):
    def test_impulse(self):
        s.impulse()

    def test_views_no_wrap(self):
        d = np.arange(60.).reshape(-1, 3)
        zero, early, late = s.views(d)
        np.testing.assert_array_equal(zero, d)
        np.testing.assert_array_equal(early[1:], d[:-1])
        np.testing.assert_array_equal(late[:-1], d[1:])
        self.assertTrue(np.isnan(early[0]).all() and np.isnan(late[-1]).all())

    def test_native_fraction_and_backgrounds(self):
        d = np.random.default_rng(1).normal(size=(1200, 3))
        marks = np.array([28.03125, 31.75, 42.984375])
        for rate in (10, 12.5):
            for view, k in zip(s.views(d), (0, -1, 1), strict=True):
                for row, shift in enumerate((0, -17, 17)):
                    points = []
                    for t in marks:
                        at = (t + shift) * rate
                        i = int(at)
                        a = d[i+k-3:i+k+2]
                        b = d[i+k-2:i+k+3]
                        v = (a + (at - i) * (b - a)).flatten()
                        points.append(v / np.linalg.norm(v))
                    np.testing.assert_allclose(s.vector(view, marks, rate)[row],
                                               np.mean(points, axis=0), atol=1e-12, rtol=0)

    def test_grid_against_individual_projections(self):
        rng = np.random.default_rng(7)
        traces = s.views(rng.normal(size=(1200, 3)))
        w = rng.normal(size=(15, 3))
        t = np.r_[30., 30 + rng.uniform(.3, .8, size=48).cumsum()]
        x = s.grid(traces, w, 12.5, t)
        self.assertEqual(x.shape, (3, 3, 2, 3, 3))
        for k in range(3):
            for j, d in enumerate(traces):
                ref = s.replay.scores(d, 12.5, w[:, k], t)
                np.testing.assert_allclose(x[k, j], ref, atol=1e-12, rtol=0)

    def test_padding_and_disjoint_support(self):
        s.coverage([[17.5, 52]], 88, 130, 0, 148)
        for on, off, start in [(1, 148, 88), (0, 147, 88), (0, 148, 87)]:
            with self.assertRaises(ValueError):
                s.coverage([[17.5, 52]], start, 130, on, off)

    def test_recovery_needs_both_directions_and_both_comparisons(self):
        grid = np.array([[.65, .54, .55], [.49, .62, .46], [.5, .42, .66]])
        self.assertTrue(s.recovery(grid))
        for i, j, value in [(1, 0, .62), (0, 2, .67), (2, 2, .71), (1, 1, .59)]:
            x = grid.copy()
            x[i, j] = value
            self.assertFalse(s.recovery(x))

    def test_sign_bound_is_per_tag_and_direction(self):
        a, b = np.zeros((2, 3, 3))
        a[:, 0] = [.7, .1, .8]
        b[:, 0] = [.6, .9, .2]
        self.assertAlmostEqual((s.upper_bound(a) + s.upper_bound(b)) / 2, .85)
        self.assertAlmostEqual(s.upper_bound((a + b) / 2), .5)


if __name__ == "__main__":
    unittest.main()
