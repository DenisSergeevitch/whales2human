"""Small exact checks for failure modes in the grouped detector audit."""
import contextlib
import io
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
from itertools import combinations
sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit as a
import design
import numpy as np


class TestAudit(unittest.TestCase):
    def test_splits(self):
        with contextlib.redirect_stdout(io.StringIO()):
            design.inventory()
        self.assertEqual(len(design.keys('train')), 4000)
        self.assertEqual(len(design.keys('check')), 4000)

    def test_ties_negative(self):
        key = design.keys('cal')
        fake = np.zeros((2000, 2, 4, 5))
        fake[:4, 0] = .8
        fake[3, 0, 0, 0] = .9
        fake[:, 1] = 1
        with patch.object(a, 'load', return_value=(fake, None, key)), (
                contextlib.redirect_stdout(io.StringIO())):
            cut = a.calibrate(None)
        self.assertTrue((cut == .8).all())
        self.assertEqual(int((fake[:, 0] > cut).sum()), 1)

    def test_review(self):
        for n in range(1, 13):
            for t in range(n + 1):
                expected = '-'
                for k in range(1, n + 1):
                    good = [any(i < t for i in c) for c in combinations(range(n), k)]
                    if 20 * sum(good) >= 19 * len(good):
                        expected = str(k)
                        break
                self.assertEqual(a.budget(n, t)[-1], expected)
        self.assertEqual(a.budget(0, 0)[2:], ('-',) * 5)
        with self.assertRaises(ValueError):
            a.budget(5, 6)

    def test_opposite_and_copied(self):
        z = np.eye(2, dtype=bool)
        self.assertEqual(a.excess(z)[2], -.25)
        self.assertEqual(a.excess(z[:, [0, 0]])[2], .25)

    def test_group_variation(self):
        x = np.zeros((4, 5, 20), bool)
        x[:, :2, :] = True
        lo, hi = a.interval(x)
        self.assertLess(lo, hi)
        self.assertTrue(0 <= lo < hi <= 1)
        self.assertEqual(tuple(a.interval(~np.ones_like(x))), (0, 0))


if __name__ == '__main__':
    unittest.main()
