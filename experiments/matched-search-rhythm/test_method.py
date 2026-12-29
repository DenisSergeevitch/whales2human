"""Small, artificial schedules. Run with python -I test_method.py."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run


class Schedules(unittest.TestCase):
    def test_match(self):
        t = np.arange(48.)
        # A gap of exactly 36 s is allowed. Earlier wins the tie and cannot recur.
        late = np.stack([t, t + 83, t + 180])
        np.testing.assert_array_equal(run.match(late), [[0, 1]])
        late[1] -= .01
        np.testing.assert_array_equal(run.match(late), [[0, 2]])
        late[1:] = [t * 1.06 + 90, t * 1.13 + 200]
        self.assertEqual(len(run.match(late)), 0)

    def test_local_pace(self):
        t = np.arange(48.)
        bad = t.copy()
        bad[16] += 2
        late = np.stack([t, bad + 90, t * 1.04 + 190, t + 300])
        np.testing.assert_array_equal(run.match(late), [[0, 3]])
        self.assertEqual(len(run.match(late[:2])), 0)

    def test_exchange(self):
        t = np.arange(48.)
        u = 140.2 + 1.02 * t
        u[8] += .25
        pair = np.array([[t, u]])
        swapped = run.swap(pair, run.ANCHORS)
        np.testing.assert_array_equal(swapped[..., run.ANCHORS], pair[..., run.ANCHORS])
        self.assertAlmostEqual(swapped[0, 0, 8], 8 + .25 / 1.02)
        np.testing.assert_allclose(run.swap(swapped, run.ANCHORS), pair)
        np.testing.assert_allclose(np.diff(run.translate(pair)), np.diff(pair[:, ::-1]))

    def test_identical_schedules_tie_at_every_shift(self):
        data = np.random.default_rng(1).normal(size=(6000, 3))
        t = np.arange(48.)
        trains = np.array([[t + 300, t + 400]])
        early = [t + 30, t + 130]
        for votes in run.compare(data, 10, early, trains, extra=True):
            np.testing.assert_array_equal(votes, np.full((1, 2, 3), .5))


class ReviewChecks(unittest.TestCase):
    def test_displacement_boundaries_keep_pairs_together(self):
        distances = {"a": np.array([0., .49, .5, 1., 2., 3.])}
        votes = {"a": np.arange(36).reshape(6, 2, 3)}
        groups = [g["a"] for _, g in run.displacement_groups(votes, distances)]
        self.assertEqual(list(map(len, groups)), [2, 1, 1, 2])
        np.testing.assert_array_equal(np.concatenate(groups), votes["a"])

    def test_equal_tag_weights_and_missing_dates(self):
        (a, b), (c, _) = run.order.DAYS[:2]
        days = run.date_scores({a: np.ones((3, 2, 3)), b: np.zeros((1, 2, 3)),
                                c: np.ones((1, 2, 3))})
        np.testing.assert_array_equal(list(days.values()), [[.5, .5, .5], [1, 1, 1]])

    def test_interval_uses_dates(self):
        self.assertIsNone(run.gain_interval(np.array([2.])))
        # Two dates, one degree of freedom and a standard error of one point.
        np.testing.assert_allclose(run.gain_interval(np.array([1., 3.])),
                                   [-10.7062, 14.7062], atol=1e-4)


if __name__ == "__main__":
    unittest.main()
