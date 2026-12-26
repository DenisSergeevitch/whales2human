"""Synthetic boundary tests for the two-track follow-up. No recordings required."""

import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("followup", Path(__file__).with_name("check.py"))
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)


class Timing(unittest.TestCase):
    def test_half_open_and_one_to_one(self):
        self.assertEqual(check.fixed([5, 6, 25], [10, 20], -5, 5), [(5, 10)])
        self.assertEqual(check.fixed([10], [4, 6, 7], -5, 5), [(10, 6)])

    def test_earliest_tied_peak_and_competitor_distance(self):
        self.assertEqual(check.detect([100_000], [0, 100_000], 1), [(100_000, 100_000)])
        self.assertEqual(check.detect([100_001], [0, 100_001], 1), [])

    def test_frozen_lags_and_controls(self):
        q = (0, 2, 1, 3)
        early = ([(200_000, 0)], [(0, 90_000)])
        t = [30_000_000 + i * 1_000_000 for i in range(6)]
        a = ({0: [x + 215_000 for x in t], 1: t}, {})
        b = ({2: t, 3: [x + 105_000 for x in t]}, {})
        # Each link has exactly six hits, on opposite edges of the closed 15 ms band.
        self.assertTrue(check.late(q, early, a, b))
        self.assertFalse(check.late(q, early, a, b, swap=True))
        for shift in (-10, 10):
            self.assertFalse(check.late(q, early, a, b, roll=shift))
        for times in (a[0][0], b[0][3]):
            times[-1] += 1
            self.assertFalse(check.late(q, early, a, b))
            times[-1] -= 1

    def test_fractional_median_is_not_rounded(self):
        early = ([(0, 0), (101, 100)], [(0, 0)])
        t = [31_000_000 + i * 1_000_000 for i in range(6)]
        b = ({2: t, 3: t}, {})
        for offset, expected in (
            (-15_000, False),
            (-14_999, True),
            (15_000, True),
            (15_001, False),
        ):
            a = ({0: [x + offset for x in t], 1: t}, {})
            self.assertEqual(check.late((0, 2, 1, 3), early, a, b), expected)

    def test_contrast_limits(self):
        def score(*deltas):
            left = [[(t + d, t) for t in (100_000, 200_000)] for d in deltas]
            right = [[(t, t) for t in (100_000, 200_000)] for _ in deltas]
            return check.contrast(left, right)

        self.assertIsNone(score(5000, 5000))
        self.assertTrue(score(2000, 5000, 8000))
        self.assertTrue(score(-2000, -5000, -8000))
        self.assertFalse(score(1999, 5000, 8001))
        self.assertFalse(score(4999, 4999, 4999))
        self.assertFalse(score(0, 5000, 5000))


class Features(unittest.TestCase):
    def test_wrap_and_poles(self):
        self.assertEqual(check.angle(179, -179), 2)
        self.assertAlmostEqual(check.halfwidth(0, 5), 5)
        self.assertGreater(check.halfwidth(60, 5), 10)
        for elevation in (-85, 85, None, float("nan")):
            self.assertEqual(check.halfwidth(elevation, 5), 180)

    def test_strict_pulse_limits(self):
        for limit in (30, 50):
            high = 260 + limit
            self.assertTrue(check.pulse(250, 259, high, high + 9, limit))
            self.assertFalse(check.pulse(250, 259, high - 1, high, limit))
            self.assertFalse(check.pulse(250, 260, high + 1, high + 1, limit))
            self.assertFalse(check.pulse(250, 259, high, high + 10, limit))


if __name__ == "__main__":
    unittest.main()
