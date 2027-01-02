"""Tiny adversarial checks, no field audio or network required."""
from fractions import Fraction
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from groups import select
from score import change, costs, decision, drop_episode, measure, vote


class GroupTests(unittest.TestCase):
    def setUp(self):
        self.rows = [(t, t, i % 2) for i, t in enumerate((5000, 13000, 33000, 41000))]

    def test_bounds_and_reuse(self):
        extra = [(60000, 60000, 0), (75000, 75000, 1)]
        self.assertEqual(select(extra + self.rows)[0], [(5000, 13000, 33000, 41000)])

    def test_ambiguous_tick_removes_both(self):
        for row in ((5000, 88000, 0), (88000, 5000, 1)):
            kept, counts = select(self.rows + [row])
            self.assertEqual((kept, counts[1]), ([], 2))

    def test_reference_order(self):
        self.rows[0] = (53000, 5000, 0)
        self.assertFalse(select(self.rows)[0])

    def test_partial_window(self):
        self.rows[0] = (5000, 3999, 0)
        self.assertEqual(select(self.rows)[1][2], 1)

    def test_plan_examples(self):
        a, b = (0, 0, 0), (8, 10, 2)
        self.assertEqual(costs((a, b, a, b), change), (0, 16))
        self.assertEqual(vote(costs((a, b, b, a), change)), 0)
        self.assertEqual(vote(costs((a,)*4, change)), .5)
        self.assertEqual(vote((1, 5), 4), .5)

    def test_disjoint_level_ranges_tie(self):
        values = list(map(Fraction, (-11.1, -9.2, -8.7, -8.1)))
        self.assertEqual(vote(costs(values, lambda x, y: abs(x-y))), .5)

    def test_signed_delay_and_range(self):
        pulse = np.zeros(8000)
        pulse[4000] = 1
        noise = np.random.default_rng(13).normal(size=(3, 8000)) * .0001
        def example(t):
            return noise + np.stack([pulse, np.roll(pulse, t), np.roll(pulse, -3)])
        self.assertEqual(measure(example(8))[0], (8, -3, -11))
        self.assertEqual(measure(example(29)), "range")
        self.assertEqual(measure(noise), "weak")
        noise[0, 0] = np.nan
        self.assertEqual(measure(noise), "invalid")

    def test_episode_tie(self):
        self.assertEqual(drop_episode([(2, 0), (1, 1)]), (1, 0))
        self.assertEqual(drop_episode([(2, 1)]), (2, None))

    def test_coverage_and_robustness(self):
        self.assertEqual(decision([1.]*4), "inconclusive")
        self.assertEqual(decision([.6]*5), "pass")
        self.assertEqual(decision([1., .75, .75, .25, .25]), "fail")
        self.assertEqual(decision([1., 1., .5, .5, .5]), "fail")


if __name__ == "__main__":
    unittest.main()
