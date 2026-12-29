"""Small synthetic checks of the cohort, movement bounds and score."""

from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cohort
import run


class Links(unittest.TestCase):
    def test_step_before_period_and_exclusive_end(self):
        t = np.arange(39) * cohort.S
        kept, _, _ = cohort.windows(t, cohort.S, t[-1], 13)
        np.testing.assert_array_equal(kept, [t[13]])

    def test_tolerance_and_reversed_gaps(self):
        gaps = np.arange(12) * (cohort.S // 50) + cohort.S
        a = ([1], gaps[None, :], [0])
        b = ([2], gaps[None, :] + cohort.S // 200, [0])
        self.assertEqual(cohort.pair(a, b), [(1, 2)])
        self.assertEqual(cohort.pair(a, b, reverse=True), [])
        b[1][0, -1] += 1
        self.assertEqual(cohort.pair(a, b), [])

    def test_ambiguous_and_overlapping_windows(self):
        gaps = np.array([[cohort.S] * 12, [2*cohort.S] * 12])
        a = ([1, 2], gaps, [0, 13])
        b = ([3, 4], gaps, [0, 12])
        self.assertEqual(cohort.pair(a, b), [])
        b[2][1] = 13
        self.assertEqual(cohort.pair(a, b), [(1, 3), (2, 4)])
        self.assertEqual(cohort.pair(a, ([3, 4], gaps[[0, 0]], [0, 13])), [])

    def test_cutoff_strictly_in_past(self):
        s = cohort.S
        grids = [([0, 60*s, 120*s], [0., 60., 500.]), ([25*s, 85*s], [10., 500.])]
        self.assertEqual(cohort.earlier(grids, 85*s), 15.)
        with self.assertRaises(ValueError):
            cohort.earlier(grids, 25*s)


class Motion(unittest.TestCase):
    def test_bracket_interior_exact_and_no_extrapolation(self):
        points = np.array([[0, 2, 3], [50, 12, 8]])
        point, span = run.position(points, 20)
        np.testing.assert_allclose(point, [6, 5])
        self.assertEqual(span, 50)
        self.assertEqual(run.position(points, 50)[1], 0)
        for t in (-1, 51):
            self.assertEqual(run.position(points, t), (None, None))

    def test_finite_sorted_unique_positions(self):
        d = {"Deploy": np.array(["B"]*3), "time": np.array([3, 2, 1]),
             "Lat": np.array([1., np.nan, 0.]), "Lon": np.zeros(3)}
        np.testing.assert_array_equal(run.positions(d, "B", "time")[:, 0], [1, 3])
        d["time"][0] = 1
        with self.assertRaises(ValueError):
            run.positions(d, "B", "time")

    def test_motion_uses_both_ages_and_position_errors(self):
        a = np.array([[1., 0., 0.]])
        b = np.array([[2., 60., 80.]])
        self.assertEqual(run.limits(a, b, 5, 3, 10), (59, 141, False))

    def test_map_limit_and_one_second_slack(self):
        t = run.ENDS[0]
        a = np.array([[t - 200, 0., 0.]])
        self.assertEqual(run.limits(a, a, t, 3, 100), (0, 598, True))

    def test_within_tag_speed_conflict(self):
        a = np.array([[1., 0., 0.], [11., 30., 40.]])
        self.assertTrue(run.compatible(a, 3, 10))
        self.assertFalse(run.compatible(a, 3, 9))

    def test_hour_weight_and_vertical_gap(self):
        rows = [cohort.Case(1, 0, 300, .1)] * 3 + [cohort.Case(2, 1, 0, .4)]
        self.assertAlmostEqual(run.fitted(rows), 300)
        err = run.errors(rows, 0)
        self.assertAlmostEqual(run.grouped(rows, err, np.mean).mean(), 250)

    def test_signed_offset_before_absolute_value(self):
        row = cohort.Case(1, 1000., 0, -.2)
        self.assertAlmostEqual(run.target([row], .1, -50)[0], .25)


class ReviewChecks(unittest.TestCase):
    def test_paired_hours_ties_and_resampling_with_replacement(self):
        delta = np.array([[1., 0.]] * 5 + [[1., 6.]])
        tails, intervals = run.hour_spread(delta)
        # One nonzero hour ties on every flip. Its bootstrap mean counts its draws.
        np.testing.assert_array_equal(tails, [2, 64])
        np.testing.assert_array_equal(intervals, [[1, 0], [1, 3]])
        with self.assertRaises(ValueError):
            run.hour_spread(delta[:-1])

    def test_hindsight_grid_weights_hours_and_includes_last_metre(self):
        rows = [cohort.Case(1, 0, 0, 0)] * 3
        rows += [cohort.Case(hour, 0, 0, .2) for hour in (2, 3)]
        distance, score = run.hindsight_constant(rows)
        self.assertEqual(distance, 300)
        self.assertAlmostEqual(score, 200/3)


if __name__ == "__main__":
    unittest.main()
