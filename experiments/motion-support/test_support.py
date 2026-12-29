"""Synthetic checks for the frozen motion audit."""
from pathlib import Path
import runpy
import unittest

import numpy as np

audit = runpy.run_path(str(Path(__file__).with_name('run.py')))


class SupportTests(unittest.TestCase):
    def test_disjoint_ranges(self):
        donors = np.repeat([[0.], [1.], [5.], [6.]], 4, axis=1)
        dates = np.array([0, 0, 1, 1])
        # Free mixtures bridge the gap at 2. Balanced mixtures start at 2.5.
        for fixed, expected in [(False, 0.), (True, .5)]:
            self.assertAlmostEqual(audit['slack']([2.]*4, donors, dates, fixed),
                                   expected, places=9)

    def test_mixtures(self):
        donors = np.eye(4)
        dates = np.array([0, 0, 1, 1])
        for target, balanced, free in [
            ([.1, .4, .2, .3], 0, 0),
            ([.4, .4, .1, .1], .15, 0),
            ([.5]*4, .25, .25),  # Inside each range, outside the simplex.
            ([3]*4, 2.75, 2.75),
        ]:
            for fixed, expected in [(True, balanced), (False, free)]:
                with self.subTest(target=target, fixed=fixed):
                    self.assertAlmostEqual(audit['slack'](target, donors, dates, fixed),
                                           expected, places=9)

    def test_date_weights_and_omission(self):
        groups = {'078': np.arange(3), '090': np.array([3]), '091': np.arange(4, 6)}
        masks = np.eye(3, dtype=bool)[[0, 0, 1, 1, 0, 0]]
        scores = np.array([1., 3., 9., -2., 2., 4.])[:, None]
        for omit, expected in [(False, [13/9, 1/3, 0]), (True, [5/3, -2/3, 0])]:
            parts = audit['contributions'](scores, masks, groups, omit)
            np.testing.assert_allclose(parts[:, 0], expected)

    def test_boundaries(self):
        verdict = audit['verdict']
        self.assertEqual(verdict(1e-10, 1, 1), 'holds')
        self.assertEqual(verdict(2e-10, 1, 1), 'reject')
        self.assertEqual(verdict(-1, 0, 1), 'reject')
        self.assertEqual(verdict(0, 1, 0), 'no overlap')


if __name__ == '__main__':
    unittest.main()
