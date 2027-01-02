"""Synthetic checks for the paired scores and the frozen seven-case roster."""
from pathlib import Path
import sys
import unittest

import numpy as np
from scipy.signal import butter

sys.path.insert(0, str(Path(__file__).resolve().parent))
import compare as c

FILTER = butter(4, (4000, 20000), fs=100000, btype="bandpass", output="sos")


class Compare(unittest.TestCase):
    def test_controls(self):
        self.assertEqual(len(c.roster()), 7)
        self.assertEqual(len(c.SWAPS), 9)
        self.assertFalse(np.any(c.SWAPS == c.ORDER))

    def test_gain_and_sign(self):
        for r in (600, 1200):
            x = np.random.default_rng(31).normal(size=2*r)
            a, db = c.features(x, r, FILTER)
            b, louder = c.features(-2*x, r, FILTER)
            self.assertEqual(len(a), 91)
            np.testing.assert_allclose(a, b)
            self.assertAlmostEqual(louder - db, 20*np.log10(2))

    def test_invalid(self):
        for x in (np.zeros(1200), np.ones(1199), np.full(1200, np.nan)):
            with self.assertRaises(ValueError):
                c.features(x, 600, FILTER)

    def test_level_offset(self):
        b = list(zip(np.eye(4), range(4)))
        other = [(v, db + 23) for v, db in b]
        np.testing.assert_allclose(c.matrices(b, other), c.matrices(b, b))

    def test_all_off_diagonal_pairs_equal_weight(self):
        x, y = np.random.default_rng(8).normal(size=(2, 2, 4, 4))
        m = c.scores(x, y)
        off = (x - y)[:, ~np.eye(4, dtype=bool)].mean(axis=1)
        np.testing.assert_allclose(m[:, 3], off)
        np.testing.assert_allclose(m[:, 4], m[:, 2] - off)
        np.testing.assert_allclose(c.scores(y, x)[:, 2:], -m[:, 2:])

    def test_train_preference_without_position_information(self):
        x = np.ones((2, 4, 4))
        m = c.scores(x, .5*x)
        np.testing.assert_allclose(m[:, 2], .5)
        np.testing.assert_allclose(m[:, 4], 0)

    def test_reuse_in_either_partner(self):
        pairs = [c.Pair("C", 1, (30,), (4,), (6,)),
                 c.Pair("C", 1, (10,), (3,), (4,)),
                 c.Pair("D", 1, (20,), (3,), (4,)),
                 c.Pair("D", 1, (10,), (8,), (9,))]
        self.assertEqual(list(c.disjoint(pairs)), [1, 2])


if __name__ == "__main__":
    unittest.main()
