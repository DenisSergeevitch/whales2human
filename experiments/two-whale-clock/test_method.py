"""Offline tests of rhythm links and the best one- and two-line fits."""

import sys
import unittest
from itertools import combinations_with_replacement
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run

S, MS = run.S, run.MS


class LinkTests(unittest.TestCase):
    def test_phase_and_cutoff(self):
        a = [i*S for i in range(39)]
        whole, groups = run.windows(a, S, 38*S, 13)
        self.assertEqual((whole, [i for i, _ in groups]), (1, [13]))
        self.assertEqual(run.windows(a[:38], S, 38*S, 13), (whole, groups))
        a[15] = a[14]
        self.assertEqual(run.windows(a, S, 38*S, 13), (1, []))

    def test_tolerance_and_reverse(self):
        a = [(0, (300*MS, 2*S)*6)]
        b = [(55, (305*MS, 2*S)*6)]
        self.assertEqual(run.match(a, b, 5*MS), ([(0, 55)], 1, 1))
        self.assertEqual(run.match(a, b, 5*MS-1)[0], [])
        self.assertEqual(run.match(a, b, 5*MS, reverse=True)[0], [])

    def test_ambiguity_and_reused_marks(self):
        a = [(0, (S,)*12), (13, (2*S,)*12)]
        repeated = a + [(j+26, g) for j, g in a]
        self.assertEqual(run.match(a, repeated, MS), ([], 2, 0))
        self.assertEqual(run.match(repeated, a, MS), ([], 4, 0))
        self.assertEqual(run.match(a, [a[0], (12, a[1][1])], MS), ([], 2, 2))
        self.assertEqual(len(run.match(a, a, MS)[0]), 2)

    def test_support(self):
        self.assertTrue(run.supported(10, 3, 1))
        for sample in ((9, 4, 0), (50, 2, 0), (19, 3, 2)):
            self.assertFalse(run.supported(*sample))
        self.assertEqual(run.target(42), 38)


class FitTests(unittest.TestCase):
    def test_closed_intervals_against_all_placements(self):
        for xs in combinations_with_replacement(range(6), 5):
            sets = [{i for i, x in enumerate(xs) if a <= x <= a+2} for a in xs]
            best = max(len(a | b) for a in sets for b in sets)
            self.assertEqual(run.cover(xs, 2), (max(map(len, sets)), best))

    def test_emitter_switch_with_drift(self):
        rows = [run.Pair(i*1000*S, i*25*MS + (-1)**i*S, 0) for i in range(10)]
        self.assertEqual(run.ceiling(rows, 0, 25), (5, 10))
        self.assertLess(run.ceiling(rows, 0, 24)[1], 10)
        self.assertEqual(run.span(rows, 50), 0)

    def test_free_slope_hits_exact_boundary(self):
        rows = [run.Pair(i*S, i*S + y, 0) for i, y in enumerate((0, 20*MS, 0))]
        self.assertEqual(run.ceiling(rows, 30, None)[0], 3)
        self.assertEqual(run.ceiling(rows, 29, None)[0], 2)
        self.assertEqual(run.ceiling(rows[::-1], 30, None)[0], 3)
        self.assertEqual(run.ceiling(rows, 30, 50)[0], 1)

    def test_length_and_units(self):
        # Three clusters 150 m apart. Two intervals must span a full gap.
        rows = [run.Pair(i*S, (i % 3)*100*MS, 0) for i in range(12)]
        self.assertEqual(run.span(rows, 0), 90)
        self.assertEqual(run.ceiling(rows, 149, 0)[1], 8)
        self.assertEqual(run.ceiling(rows, 150, 0)[1], 12)


if __name__ == "__main__":
    unittest.main()
