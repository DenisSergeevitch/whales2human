"""Synthetic checks of the T-1262 timing, folds and disrupted histories."""
import math
import unittest
from dataclasses import replace

import numpy as np

from role_recovery import Call, Window, features, predict, rotated


def example():
    p, q, a, x = (Call(i, i * 2., .5, .2, 4, role)
                  for i, role in enumerate([2, 1, 1, 3]))
    return Window("day", "tag", "rec", p, q, a, p, x)


class RecoveryTest(unittest.TestCase):
    def test_deadlines(self):
        w = example()
        self.assertTrue(w.repeat and w.switch)
        main, times = features(w, True, "both")
        self.assertEqual((main, times), features(replace(w, x=None), True, "both"))
        self.assertEqual(times, [math.log1p(1.5), math.log(.2)])
        self.assertEqual(main[-2:], [math.log1p(4.25), math.exp(-4.25)])
        main, times = features(w, False, "both")
        self.assertEqual(main[-2:], [math.log1p(5.5), math.exp(-5.5)])
        self.assertEqual(times[0], math.log1p(1.5))

    def test_unavailable_role_is_distinct_from_a_recent_call(self):
        w = example()
        w = replace(w, p=replace(w.p, role=1), b=None)
        self.assertEqual(features(w, False, "both")[0][-4:], [0.] * 4)

    def test_training_dates_get_equal_weight(self):
        day = np.array([0, 0, 0, 1, 2])
        y = np.array([1., 1., 1., 0., 0.])
        x = np.ones((5, 1))
        np.testing.assert_allclose(predict(x, y, day), [0., 0., 0., .5, .5])

    def test_held_date_cannot_change_its_own_fit(self):
        day = np.array([0, 0, 1, 1, 2, 2])
        y = np.array([1., 0., 0., 1., 0., 1.])
        x = np.array([3., 1., 2., 3., 4., 5.]).reshape(-1, 1)
        first = predict(x, y, day)[0]
        self.assertAlmostEqual(first, .5 - .1 / 1.05)
        x[1], y[:2] = 1000., 1.
        self.assertAlmostEqual(first, predict(x, y, day)[0])

    def test_rotation_stays_in_recording(self):
        repeat = np.array([1., 0., 0., 1., 1., 0.])
        shifts = list(rotated(repeat, [[0, 1, 2]]))
        self.assertEqual(len(shifts), 199)
        self.assertTrue(any(s[0] == 0 for s in shifts))
        for s in shifts:
            self.assertEqual(s[:3].sum(), 1)
            np.testing.assert_array_equal(s[3:], [1., 1., 0.])
