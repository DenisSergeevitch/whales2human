"""Synthetic decision and boundary checks without archive files."""

from collections import Counter
from fractions import Fraction
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit


class Barriers(unittest.TestCase):
    def check_point(self, point, power, bounds, expected):
        # 20 is the first pick. The final pick at 60 cannot exclude another.
        scores = {20: 10, 60: 5, point: power}
        result = audit.obstacles(point, *bounds, np.array([20, 60]),
                                 lambda k: (scores[k], -k), 100, 10)
        self.assertEqual(result, expected)

    def test_rank_only_and_last_mask(self):
        self.check_point(59, 4, (55, 60), ("rank", False, False))
        self.check_point(30, 4, (30, 33), ("rank", False, False))

    def test_blocked_but_other_centers_available(self):
        self.check_point(29, 7, (27, 32), ("neighbor", False, False))
        self.check_point(29, 4, (27, 32), ("both", False, False))

    def test_earliest_tie_and_impossible_rejection(self):
        self.check_point(21, 5, (21, 27), ("neighbor", True, False))
        with self.assertRaises(ValueError):
            self.check_point(59, 5, (53, 60), None)

    def test_circular_mask(self):
        row = audit.obstacles(96, 93, 99, np.array([2, 60]),
                              {2: 10, 60: 3, 96: 5}.get, 100, 10)
        self.assertEqual(row, ("neighbor", True, True))

    def test_split_weight_and_clock(self):
        def missing(point, radius):
            return point, "rank", False, False

        def maybe(point, radius):
            return None if point == 1192 else missing(point, radius)

        source = ([1000, 12000], [1192, 12192])
        self.assertEqual(list(audit.classify(source, (missing, maybe), 0, 480)), [])
        rows = list(audit.classify(source, (missing, maybe), 48, 480))
        self.assertEqual([r[-1] for r in rows], [2, 1, 1])
        self.assertEqual(audit.counts(rows)["rank_weight"], 4)

    def test_empty_minutes_count_in_deployment_average(self):
        panel = {(9, "a"): Counter(rank_weight=2), (11, "b"): Counter(both_weight=2),
                 (11, "c"): Counter()}
        self.assertEqual(audit.shares(panel), [Fraction(2, 3), 0, Fraction(1, 3)])
        self.assertIsNone(audit.shares({(9, "a"): Counter()}))

    def test_strict_threshold_and_missing_denominators(self):
        self.assertEqual(audit.verdict([Fraction(1, 2)], [1]), "failed")
        self.assertEqual(audit.verdict([1], [None]), "unresolved")
        self.assertEqual(audit.verdict([1], [Fraction(1, 2)]), "unresolved")
        self.assertEqual(audit.verdict([1], [Fraction(2, 3)]), "supported here")


if __name__ == "__main__":
    unittest.main()
