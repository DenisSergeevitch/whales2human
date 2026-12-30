"""Regression for the forecast on a large, bounded, exactly centered design."""

from pathlib import Path
import sys
import unittest
from unittest.mock import patch
import warnings

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import grid


class NumericalFit(unittest.TestCase):
    def setUp(self):
        # The last fold sees 8,192 training rows, half at each of -1 and +1.
        # Zero-variance controls also exercise the small-scale guard.
        self.x = np.zeros((12288, 16))
        self.x[:, 0] = np.tile([-1.0, 1.0], 6144)
        self.x[8192:8194, 0] = [-4.0, 4.0]
        self.y = (self.x[:, 0] > 0).astype(float)
        self.groups = np.arange(len(self.y)) // 4096
        self.weights = np.ones(len(self.y))

    def test_ridge_and_clipping(self):
        with warnings.catch_warnings():
            warnings.simplefilter("error", RuntimeWarning)
            p = grid.predict(self.x, self.y, self.groups, self.weights)
        self.assertTrue(np.isfinite(p).all())
        # Training mean 1/2, standardized slope (1/2)/(1+0.1).
        np.testing.assert_allclose(p[8192:8196], [0.0, 1.0, 1 / 22, 21 / 22], rtol=0, atol=5e-13)

    def test_unclipped_scores(self):
        q = grid.predict(self.x, self.y, self.groups, self.weights, clip=False)
        np.testing.assert_allclose(q[8192:8194], [0.5 - 20 / 11, 0.5 + 20 / 11], rtol=0, atol=5e-13)

    def test_nonfinite_coefficients_cannot_be_clipped_away(self):
        bad = np.full(self.x.shape[1], np.inf)
        with patch("numpy.linalg.solve", return_value=bad):
            with self.assertRaisesRegex(FloatingPointError, "coefficients"):
                grid.predict(self.x, self.y, self.groups, self.weights)

    def test_large_weighted_sum_and_shape(self):
        x = np.tile([0.0, 1.0, 2.0, 3.0], 2048)
        w = np.full(len(x), 1 / len(x))
        with warnings.catch_warnings():
            warnings.simplefilter("error", RuntimeWarning)
            self.assertEqual(grid.weighted_sum(w, x), 1.5)
        with self.assertRaises(ValueError):
            grid.weighted_sum(w[:, None], x)

    def test_uneven_fold_weights_and_constant_feature(self):
        x = np.array(
            [[1, 7, 2], [2, 7, 3], [3, 7, 5], [5, 7, 7], [6, 7, 8], [8, 7, 1], [1, 7, 9]],
            dtype=float,
        )
        y = np.array([0, 0, 1, 1, 0, 1, 0], dtype=float)
        w = np.array([1, 2, 3, 0, 1, 2, 1], dtype=float)
        fold = np.array([1, 1, 2, 2, 2, 3, 3])
        actual = grid.predict(x, y, fold, w, clip=False)
        # Separate augmented least-squares solve, including the ungraded row at test time.
        for group in (1, 2, 3):
            keep = (fold != group) & (w > 0)
            v = w[keep] / w[keep].sum()
            mu = np.average(x[keep], axis=0, weights=v)
            sd = np.sqrt(np.average((x[keep] - mu) ** 2, axis=0, weights=v))
            sd[sd < 1e-9] = 1
            z = np.column_stack((np.ones(len(y)), (x - mu) / sd))
            design = np.vstack((z[keep] * np.sqrt(v)[:, None], np.sqrt(0.1) * np.eye(4)[1:]))
            rhs = np.r_[np.sqrt(v) * y[keep], np.zeros(3)]
            beta = np.linalg.lstsq(design, rhs, rcond=None)[0]
            oracle = [sum(row * beta) for row in z[fold == group]]
            np.testing.assert_allclose(actual[fold == group], oracle, atol=1e-12, rtol=0)

    def test_empty_training_fold(self):
        self.groups.fill(0)
        with self.assertRaisesRegex(ValueError, "training weight"):
            grid.predict(self.x, self.y, self.groups, self.weights)

    def test_bad_held_out_value_fails_before_clipping(self):
        self.x[0, 0] = np.inf
        with self.assertRaisesRegex(FloatingPointError, "finite"):
            grid.predict(self.x, self.y, self.groups, self.weights)


if __name__ == "__main__":
    unittest.main()
