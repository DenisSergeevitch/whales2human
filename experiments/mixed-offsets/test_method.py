"""Checks for the timing split, offset search and scores."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run


class OffsetTest(unittest.TestCase):
    def test_projection_matches_original_feature(self):
        rng = np.random.default_rng(13)
        d = rng.normal(size=(1200, 3))
        w = rng.normal(size=15)
        t = 30 + np.arange(48)*.653
        ticks = np.array([-200, -75, -2, 0, 1, 92, 200])
        expected = [run.vector(d, t + k/20)[0] @ w for k in ticks]
        np.testing.assert_allclose(run.project(d, t, w, ticks), expected, atol=1e-12)

    def test_exclude_whole_trains_touching_guard(self):
        rows = np.array([[0, 20], [20, 38], [40, 60], [62, 80], [80, 100]])
        early, late = run.sides(rows)
        np.testing.assert_array_equal(np.flatnonzero(early), [0])
        np.testing.assert_array_equal(np.flatnonzero(late), [4])

    def test_opposite_errors_and_limits(self):
        means = np.zeros((401, 2))
        # A half-sample error leaves the two neighboring peaks tied.
        means[199:202] = np.array([.5, 1, .5])[:, None]
        np.testing.assert_array_equal(run.fit(means, [100, -100]), [0, 0])
        np.testing.assert_array_equal(run.fit(means, [25, -75]), [1, -1])

    def test_ties_use_correction_size_then_sign(self):
        means = np.zeros((401, 2))
        np.testing.assert_array_equal(run.fit(means, [8, -50]), [8, -50])
        means[[206, 210, 212], 0] = 1
        np.testing.assert_array_equal(run.fit(means, [8, -50]), [6, -50])

    def test_equal_list_weights_and_ties(self):
        # Two A trains (one tie), one B miss and a C train tied with B.
        scores = np.array([[[2, 1]], [[0, 0]], [[1, 0]], [[0, 1]]])
        result = run.metrics(scores, np.array([0, 0, 1, 2]), np.zeros(2, int))
        np.testing.assert_allclose(result, [1, 0, .25, .5])

    def test_hit_boundary_and_sensor_columns(self):
        scores = np.zeros((3, 9, 2))
        scores[0, 6, 0] = scores[1, 1, 1] = 1
        result = run.metrics(scores, np.arange(3), np.array([2, -3]))
        np.testing.assert_allclose(result, [.5, .125, 1, 1])


if __name__ == "__main__":
    unittest.main()
