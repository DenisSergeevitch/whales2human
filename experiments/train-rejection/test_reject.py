"""Known timing, reuse and operating point counterexamples. No audio needed."""
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import panel
from reject import operating_point

STILL = dict(x=[0.0], y=[0.0], z=[0.0])


def eight(step=50000, gap=0, delay=1000):
    seq = [n*step + (gap if n >= 4 else 0) for n in range(8)]
    return [(t, t + delay) for t in seq]


class Timing(unittest.TestCase):
    def test_crossed_gap_is_strict(self):
        self.assertFalse(panel.allowed(eight(25000, delay=0), STILL, STILL))
        self.assertTrue(panel.allowed(eight(25000, gap=1, delay=0), STILL, STILL))

    def test_original_allowance_inclusive(self):
        self.assertTrue(panel.allowed(eight(delay=10000), STILL, STILL))
        self.assertFalse(panel.allowed(eight(delay=10001), STILL, STILL))

    def test_missing_navigation(self):
        self.assertFalse(panel.allowed(eight(), STILL, dict(STILL, z=[np.nan])))

    def test_no_internal_gap_over_limit(self):
        self.assertTrue(panel.allowed(eight(gap=500000), STILL, STILL))
        self.assertFalse(panel.allowed(eight(step=250001), STILL, STILL))

    def test_no_double_use_of_partner(self):
        first = eight()
        second = [(t + 20, z) for t, z in first]
        _, n, keep = panel.choose({4: second, 5: first}, (STILL, STILL), "C")
        self.assertEqual(n, 2)
        self.assertEqual([t for t, _ in keep], [5])


class Retention(unittest.TestCase):
    def test_exact_rank(self):
        cut, prob, _, _, mass, rejected = operating_point(range(10), [1]*5 + [2]*5)
        self.assertEqual((cut, prob, mass, rejected), (2, 1, 8, .5))

    def test_tie_in_both_arms(self):
        cut, prob, _, _, mass, rejected = operating_point([1, 1, 2, 2, 2], [1]*5)
        self.assertEqual((cut, prob, mass, rejected), (1, .5, 4, .5))

    def test_fractional_target(self):
        for n in (12, 14, 18):
            _, _, _, _, mass, rejected = operating_point(range(n), range(n))
            self.assertAlmostEqual(mass, .8*n)
            self.assertAlmostEqual(rejected, .2)

    def test_invalid_stop(self):
        for a, b in (([], []), ([1], [1, 2]), ([1], [np.nan])):
            with self.assertRaises(ValueError):
                operating_point(a, b)


if __name__ == "__main__":
    unittest.main()
