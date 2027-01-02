"""Synthetic checks for the frozen recorder switches."""
from pathlib import Path
import runpy
import unittest

import numpy as np

audit = runpy.run_path(str(Path(__file__).with_name('run.py')))
effects = audit['effects']


class ViewTests(unittest.TestCase):
    def test_null_switches(self):
        self.assertEqual(effects(1, 1, 1, 1), dict(gaps=0, history=0, interaction=0))
        self.assertEqual(effects(1, 1, -2, -2), dict(gaps=0, history=3, interaction=0))
        self.assertEqual(effects(1, -2, 1, -2), dict(gaps=3, history=0, interaction=0))

    def test_opposing_edges(self):
        result = effects(0, 4, 3, 1)
        self.assertEqual(result, dict(gaps=3, history=3, interaction=6))

    def test_absolute_before_averaging(self):
        x = np.array([-2., 2.])
        result = effects(0, x, 0, x)
        self.assertEqual(result['gaps'].mean(), 2)
        np.testing.assert_array_equal(result['history'], 0)

    def test_crossed_features_and_row_weights(self):
        a, b = [None]*17, [None]*17
        a[9], a[10], a[16] = np.array([[9, 8], [7, 6]]), np.full((2, 2), 4), np.array([10, 0])
        b[9], b[10], b[16] = np.full((2, 2), 5), np.full((2, 2), 2), np.array([0, 5])
        np.testing.assert_array_equal(audit['timing'](a, b), [[5, 4], [5, 4]])
        np.testing.assert_array_equal(audit['timing'](b, a), [[4.5, 4.5], [3, 3]])


if __name__ == '__main__':
    unittest.main()
