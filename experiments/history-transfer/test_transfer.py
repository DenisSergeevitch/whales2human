"""Synthetic checks for the frozen history transfer comparison."""
from pathlib import Path
import runpy
import unittest

import numpy as np

runner = runpy.run_path(str(Path(__file__).with_name('run.py')))


class TransferTests(unittest.TestCase):
    def setUp(self):
        self.dates = ['078', '078', '090', '091', '091', '091']
        self.common = np.full((4, 6, 1), 3.)
        self.restored = self.common.copy()

    def score(self):
        return runner['contributions'](self.dates, 0, lambda x, y: abs(x-y),
                                       self.common, self.restored)

    def test_weights_and_cancellation(self):
        self.restored[:, 1] = -1
        self.restored[:, 2, 0] = [6, 0, 6, 0]
        self.restored[0, 3] = 15
        result = self.score()
        self.assertEqual(list(result), ['abs078', 'abs090', 'abs091',
                                        'signed078', 'signed090', 'signed091'])
        np.testing.assert_allclose(np.array(list(result.values())).ravel(),
                                   [1/3, 1, 1/3, -1/3, 0, 1/3])

    def test_changed_forecast_even_with_identical_error(self):
        self.restored[2, 0] = -3
        with self.assertRaises(AssertionError):
            self.score()

    def test_nonfinite(self):
        self.restored[1, 2] = np.nan
        with self.assertRaises(ValueError):
            self.score()

    def test_strict_lead_and_support(self):
        held = runner['held']
        row = dict(abs078=0, abs090=1e-10, abs091=0, support=True)
        self.assertFalse(held(row))
        row['abs091'] = 1e-11
        self.assertTrue(held(row))
        row['support'] = False
        self.assertFalse(held(row))


if __name__ == '__main__':
    unittest.main()
