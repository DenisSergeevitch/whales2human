"""Synthetic checks of signed depth history and the paired hour contrasts."""

from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import age

S = age.S


class DepthAge(unittest.TestCase):
    def test_staggered_grids_preserve_sign_and_exclude_cutoff(self):
        a = [(0, 0.), (60*S, 0.), (120*S, 60.)]
        b = [(25*S, 0.), (85*S, 45.), (145*S, 9999.)]
        self.assertEqual(age.signed_gap([a, b], 145*S), -20.)
        self.assertEqual(age.signed_gap([b[:-1], a], 145*S), 20.)
        self.assertIsNone(age.signed_gap([a, b], 25*S))

    def test_shift_moves_all_three_readings_across_a_crossing(self):
        g = np.array([[8., 3., -2., -7.]])
        np.testing.assert_array_equal(age.predictors(g), [[[8, 3, 8], [3, -2, 3]]])
        g[0, 0] = -100
        np.testing.assert_array_equal(age.predictors(g)[0, 0, 1:], [3, 8])

    def test_fitted_length_keeps_clips_and_weights_hours_equally(self):
        a = age.Case(1, 0, .2, np.array([400, 0]))
        b = age.Case(2, 0, .2, np.array([0, 0]))
        train = [a, a, a, b]
        self.assertEqual(age.fit(train, age.target(train), 0), 150)
        self.assertEqual(age.fit(train, age.target(train), 1), 300)

    def test_hold_and_line_use_common_length(self):
        rows = [age.Case(1, 0, .5, np.array([450, 0, -450]))]
        errors = age.errors(rows, age.target(rows), 600)
        np.testing.assert_allclose(errors, [[[0, 100, 0]]])
        np.testing.assert_allclose(age.gains(errors), [[[100, 0]]])

    def test_clock_is_applied_before_absolute_value(self):
        case = age.Case(1, 1000, -.2, np.zeros(3))
        self.assertAlmostEqual(age.target([case], .1, -50)[0], .25)

    def test_hour_bootstrap_and_joint_weights(self):
        x = np.array([[0., 1.]]*5 + [[6., 1.]])
        np.testing.assert_array_equal(age.spread(x), [[0, 1], [3, 1]])
        with self.assertRaises(ValueError):
            age.spread(x[:-1])

    def test_threshold_inclusive_but_omission_and_shift_ties_fail(self):
        shifted = np.array([[9., 11.], [10., 12.]])
        omitted = np.ones((9, 2))
        self.assertTrue(age.decision(np.array([10., 12.]), shifted, omitted))
        self.assertFalse(age.decision(np.array([9.99, 12.]), shifted, omitted))
        self.assertFalse(age.decision(np.array([10., 11.5]), shifted, omitted))
        omitted[8, 1] = 0
        self.assertFalse(age.decision(np.array([10., 12.]), shifted, omitted))


if __name__ == "__main__":
    unittest.main()
