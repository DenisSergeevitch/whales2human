"""Checks for the issue-time depth split."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))


class SideTest(unittest.TestCase):
    def test_last_boundary_not_interpolation(self):
        import side
        for sign in (1, -1):
            b = 100
            old, new = b + 30 * sign, b - 10 * sign
            for t in (600, 1199):
                self.assertEqual(side.state([old, new, old], 0, t, b), 'behind')
                self.assertEqual(side.state([old, new], 0, t, b), 'behind')
                self.assertEqual(side.state([old, old], 0, t, b), 'ahead')
                self.assertEqual(side.state([old, b], 0, t, b), 'level')
                for depth in ([old], [old, np.nan, new]):
                    self.assertEqual(side.state(depth, 0, t, b), 'unavailable')
            for t in (599, 1200):
                with self.assertRaises(ValueError):
                    side.state([old, new], 0, t, b)

    def test_gating_does_not_drop_or_reweight_rows(self):
        import side
        # C splits equally; F multiplies the conditional odds by 2. Pass stays fixed.
        y = np.array([1, 0, 2, 1])
        c = np.tile([.25, .25, .5], (4, 1))
        f = np.tile([1/6, 1/3, .5], (4, 1))
        scores, derivative = side.compare(y, c, c, f, np.ones(4),
                                          np.array(['ahead', 'behind', 'ahead', 'level']))
        np.testing.assert_allclose(derivative, [.5, -.5, 0, .5])
        np.testing.assert_allclose(scores[3], [np.log2(3), 2, 1, 2])
        np.testing.assert_allclose(scores[1], [2, 2, 1, 2])
        self.assertEqual(scores.shape, (4, 4))

    def test_contributions_use_all_row_weights(self):
        import side
        s = np.array(['ahead', 'behind', 'ahead'])
        w = np.array([.25, .25, .5])
        values = side.split(s, w, np.array([2., -1., -1.]), np.array([0., 0., 1.]))
        self.assertEqual(values['ahead'], (.75, 0., .5))
        self.assertEqual(values['behind'], (.25, -.25, 0.))
        self.assertEqual(values['unavailable'], (0., 0., 0.))


if __name__ == '__main__':
    unittest.main()