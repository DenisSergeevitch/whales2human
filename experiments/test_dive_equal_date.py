"""Synthetic checks for the exploratory equal-date W02 replay.

Run python3 -IB experiments/test_dive_equal_date.py.
"""
from fractions import Fraction
from itertools import combinations
from math import comb
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dive_equal_date as d


def event(date, tag, fast, away, descending=0, row=1):
    return {"date": date, "tag": tag, "dialogue_row": str(row),
            "fast": fast, "descending": descending, "away": away}


class Checks(unittest.TestCase):
    def test_tag_null_matches_enumeration(self):
        # Four events, two fast labels and two away outcomes.  The six
        # possible fast-label placements give correct counts 0, 2, 4 with
        # multiplicities 1, 4, 1, hence expectation 2.
        away = [1, 1, 0, 0]
        group = [event("day", "tag", fast, outcome, row=i)
                 for i, (fast, outcome) in enumerate(zip([1, 1, 0, 0], away))]
        enumerated = Fraction(0)
        for fast_positions in combinations(range(4), 2):
            fast = [int(i in fast_positions) for i in range(4)]
            correct = sum(f == a for f, a in zip(fast, away))
            enumerated += Fraction(correct, comb(4, 2))
        self.assertEqual(enumerated, Fraction(2))
        self.assertEqual(d.tag_null(group), enumerated)

    def test_equal_dates_are_not_pooled_events(self):
        # Early: 4/4 sound correct versus exact null 2/4, movement 0/4.
        # Late: 0/2 sound correct versus exact null 1/2, movement 2/2.
        # Equal-date sound gain is (1/2 + -1/2)/2 = 0; pooled gain is 1/6.
        rows = [
            event("early", "a", 1, 1, 0, 1),
            event("early", "a", 1, 1, 0, 2),
            event("early", "a", 0, 0, 1, 3),
            event("early", "a", 0, 0, 1, 4),
            event("late", "b", 1, 0, 0, 5),
            event("late", "b", 0, 1, 1, 6),
        ]
        result = d.analyze(rows)
        self.assertEqual(result["observed"], Fraction(1, 2))
        self.assertEqual(result["expected"], Fraction(1, 2))
        self.assertEqual(result["gain"], Fraction(0))
        self.assertEqual(result["movement"], Fraction(1, 2))
        self.assertEqual(result["sound_minus_movement"], Fraction(0))
        self.assertNotEqual(result["gain"], Fraction(1, 6))
        self.assertEqual(result["sign_flip_tail"], Fraction(3, 4))
        self.assertEqual(result["sign_flip_count"], 3)
        self.assertEqual(result["sign_flip_total"], 4)
        self.assertEqual(result["leave_one_out"]["early"], Fraction(-1, 2))
        self.assertEqual(result["leave_one_out"]["late"], Fraction(1, 2))

    def test_tag_exchange_spans_dates(self):
        # One tag with two events: exchanging its single fast label gives
        # expected correct 1/2 on each date, not a separate null per date.
        rows = [
            event("early", "shared", 1, 1, 0, 1),
            event("late", "shared", 0, 0, 0, 2),
        ]
        result = d.analyze(rows)
        self.assertEqual([day["expected_count"] for day in result["days"]],
                         [Fraction(1, 2), Fraction(1, 2)])
        self.assertEqual(result["expected"], Fraction(1, 2))
        self.assertEqual(result["gain"], Fraction(1, 2))


if __name__ == "__main__":
    unittest.main()
