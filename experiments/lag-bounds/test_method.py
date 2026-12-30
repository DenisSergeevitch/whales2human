"""Exact boundary and motion tests. No recording files required."""

import sys
import unittest
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bounds import Start, allowed, check, closest


def point(x, ms, z):
    return Start(1, Q(x), Q(ms, 1000), Q(z))


class BoundTests(unittest.TestCase):
    def test_budget_boundary_and_negative_tie(self):
        lower, _, d, r, decision, sharp = check([point(10000, 0, 195)])
        self.assertEqual((lower, d, r), (Q(11, 100), Q(-11, 100), Q(-11, 10**6)))
        self.assertEqual((decision, sharp), ("pass", True))
        self.assertEqual(check([point(10000, 0, 196)])[4], "fail")

    def test_touching_open_exclusions_keep_single_point(self):
        rows = [point(100, -500, 780), point(110, 500, 780)]
        self.assertEqual(check(rows)[2], 0)
        self.assertIsNone(check([point(100, 0, 1531)])[2])

    def test_opposite_emitters_can_give_equal_separation(self):
        rows = [point(10000, 200, 0), point(30000, 600, 0)]
        lower, pair, d, rate, _, _ = check(rows, h=0, v=0)
        self.assertEqual((lower, pair, d, rate), (Q(1, 5), (0, 1), Q(2, 5), Q(20, 10**6)))
        self.assertEqual(check(rows, h=0, motion=False)[2], 0)

    def test_propagate_depth_to_other_starts(self):
        rows = [point(2000, 0, 0), point(2010, 40, 90)]
        # Both nominal ranges can fit within 30 m of 30 m, but depth requires 90 m.
        self.assertEqual(check(rows, v=0)[0], Q(40, 1000))
        self.assertEqual(check(rows, motion=False)[0], 0)

    def test_two_allowances_in_motion_constraint(self):
        rows = [point(1000, 40, 0), point(1010, 0, 0)]
        self.assertEqual(check(rows, v=0)[2], 0)
        self.assertNotEqual(check(rows, v=0, h=29)[2], 0)

    def test_interval_membership_against_direct_inequalities(self):
        rows = [point(10000, 130, 22), point(15000, -210, 60), point(18000, 85, 15)]
        steps = [(i, j, Q(155)) for i, j in combinations(range(3), 2)]
        for rate, unit in ((True, 10**6), (False, 100)):
            intervals = allowed(rows, [p.z for p in rows], steps, 1500, 15, rate)
            self.assertIsNotNone(closest(intervals))
            for k in (Q(n, unit) for n in range(-50, 51)):
                r = [1500*abs(p.y-k*(p.x if rate else 1)) for p in rows]
                ok = (all(u+15 >= p.z for u, p in zip(r, rows)) and
                      all(abs(r[i]-r[j]) <= v+30 for i, j, v in steps))
                self.assertEqual(any(a <= k <= b for a, b in intervals), ok)


if __name__ == "__main__":
    unittest.main()
