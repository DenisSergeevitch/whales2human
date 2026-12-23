"""Synthetic checks for T-119. No source files or network required."""
import sys
import unittest
from collections import Counter
from dataclasses import replace
from itertools import pairwise, product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from buzz_recount import Bin, exclude, falls, measure, peaks


class RecountTests(unittest.TestCase):
    def test_pause_in_a_decline(self):
        # A flat top is one peak. A second flat stretch below it is not another.
        x = [4, 10, 10, 6, 6, 2]
        self.assertEqual((peaks(x), falls(x)), (1, 2))
        self.assertEqual((peaks(x[::-1]), falls(x[::-1])), (1, 1))
        self.assertEqual((peaks([8, 4, 4, 2]), falls([8, 4, 4, 2])), (0, 1))

    def test_three_levels(self):
        # Independent definitions via runs of slope signs, including all ties.
        for x in product((0, 2, 4), repeat=7):
            trend = "".join("+" if a < b else "-" if a > b else "=" for a, b in pairwise(x))
            self.assertEqual(peaks(x), trend.replace("=", "").count("+-"))
            self.assertEqual(falls(x), trend.replace("=", "+").count("+-"))

    def setUp(self):
        self.row = {"sfromtot": "0", "duration": "2", "repChange": "1",
                    "rMax": "100", "filtBool1": "TRUE"}
        self.bins = [Bin(1, 0, .01, 100, True)]
        self.bins += [Bin(i+2, .01 + .5*i, .5, x, True)
                      for i, x in enumerate([6, 6, 4, 2])]
        self.uses = Counter(b.row for b in self.bins)

    def test_leading_bin(self):
        # One short bin dominates the rate. A fall from the initial plateau
        # has no preceding lower full bin.
        row = self.row
        self.assertIsNone(exclude(row, self.bins, self.uses))
        m = measure(row, self.bins, Counter())
        self.assertTrue(m.one_click)
        self.assertEqual((m.maximum, m.peaks, m.edge, m.steps), (6, 0, 1, 0))

    def test_coverage(self):
        row, bins, uses = self.row, self.bins, self.uses
        self.assertEqual(exclude(row, [], uses), "absent")
        self.assertEqual(exclude(row, bins[1:], uses), "incomplete")
        self.assertEqual(exclude(row, bins[:2]+bins[3:], uses), "incomplete")
        self.assertEqual(exclude(dict(row, duration="1"), bins[:3], uses), "short")
        self.assertEqual(exclude(dict(row, repChange="NA"), bins, uses), "missing")
        self.assertEqual(exclude(row, bins, uses + Counter([2])), "ambiguous")
        rounded = [*bins[:-1], replace(bins[-1], start=bins[-1].start+1e-10)]
        self.assertIsNone(exclude(row, rounded, uses))


if __name__ == "__main__":
    unittest.main()
