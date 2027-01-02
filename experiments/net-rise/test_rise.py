"""Synthetic checks for the net-rise replay."""
from pathlib import Path
import runpy
import unittest

import numpy as np

rise = runpy.run_path(str(Path(__file__).with_name('run.py')))


class TestRise(unittest.TestCase):
    def test_reversal_and_signed_check(self):
        down = np.array([0, 1, 2, 3, 3])
        up = np.array([2, 2, 2, 2, 4])
        path = np.concatenate([down, up, down + up, down - up])
        paths = np.tile(path, (2, 2))
        gross, net = rise['targets'](paths)
        np.testing.assert_array_equal(gross, np.tile(up, (2, 2, 1)))
        np.testing.assert_array_equal(net, np.tile([2, 1, 0, 0, 1], (2, 2, 1)))
        paths[1, -1] = 1
        with self.assertRaises(AssertionError):
            rise['targets'](paths)

    def test_score_before_averaging(self):
        motion, borrowed = rise['contrasts'](2, 0, np.array([3, 5]), 0, 4)
        np.testing.assert_array_equal(motion, [1, -1])
        np.testing.assert_array_equal(borrowed, [1, -1])

    def test_equal_dates_and_third_score_only(self):
        groups = dict(zip(rise['DAYS'], [[0, 2, 4], [1, 3], [5]]))
        full, omit, daily = rise['summarize'](np.array([1., 6., 3., 4., 8., 0.]), groups)
        np.testing.assert_array_equal(daily, [4, 5, 0])
        self.assertEqual(full, 3)
        self.assertAlmostEqual(omit, 7 / 3)

    def test_parent_checks(self):
        records = [None] * 2000
        records[728] = dict(global_id='2729', support='True', L='1', omit_L='2')
        args = records, np.array([2729]), [True], (np.array([1]), np.array([2]))
        rise['verify'](*args)
        for key, error in [('L', AssertionError), ('omit_L', AssertionError),
                           ('support', ValueError), ('global_id', ValueError)]:
            with self.subTest(key=key), self.assertRaises(error):
                original = records[728][key]
                records[728][key] = '0'
                try:
                    rise['verify'](*args)
                finally:
                    records[728][key] = original


if __name__ == '__main__':
    unittest.main()
