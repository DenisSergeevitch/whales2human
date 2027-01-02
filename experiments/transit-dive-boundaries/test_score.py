"""Synthetic cases for the T-2960 boundary audit."""

import sys
import unittest
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import depth
import score


class MatchedDepth(unittest.TestCase):
    def test_cells_and_reversal(self):
        t = np.array([0, 2.5, 8.5, 11, 11, 15, 16])
        z = np.array([-50, -50, 100, 100, 100, 0, 200])
        edges = np.arange(-50, 251, 50)
        expected = [[4.5, 4, 4, 2.5, 0, 0], [2, 4, 4, 0, 0, 0]]
        np.testing.assert_allclose(depth.cells(t, z, edges), expected)
        np.testing.assert_allclose(depth.cells(t[-1] - t[::-1], z[::-1], edges), expected)
        np.testing.assert_allclose(
            depth.cells(t, z, edges, start_only=True),
            [[8.5, 0, 0, 6.5, 0, 0], [6, 0, 0, 4, 0, 0]],
        )

    def test_disjoint_cells_and_shift(self):
        t = np.array([0, 60, 61, 62, 122])
        z = np.array([25, 25, 200, 50, 50])
        self.assertIsNone(depth.compare(t, z))
        self.assertIsNone(depth.recount(t, z))
        np.testing.assert_allclose(depth.compare(t, z, offset=25), [60, 1, 1])

    def test_shared_time_floor_and_recount(self):
        t = np.r_[0, 60, 61, 62 + np.arange(25) * 2.5]
        z = np.r_[0, 100, 200, np.linspace(100, 0, 25)]
        for calculate in (depth.compare, depth.recount):
            np.testing.assert_allclose(calculate(t, z), [60, 1, 0])
            np.testing.assert_allclose(calculate(t[-1] - t[::-1], z[::-1]), [60, 0, 1])
            self.assertIsNone(calculate(t - (t == t[-1]) * 0.01, z))

    def test_smaller_cell_time_weights_both_legs(self):
        down = np.array([[90, 20], [45, 20]])
        up = np.array([[40, 100], [20, 0]])
        np.testing.assert_allclose(depth.match(down, up), [60, 2 / 3, 1 / 3])


class Boundaries(unittest.TestCase):
    def test_splits_and_edges(self):
        t = np.array([0, 600, 1201, 1202, 1203])
        dives = np.array([[0, 600], [601, 602], [1201, 1203]])
        np.testing.assert_array_equal(score.windows(t), [[0, 2], [2, 5]])
        np.testing.assert_array_equal(score.windows(t, dives), [[0, 1], [2, 2], [2, 4]])
        np.testing.assert_array_equal(score.partition(t, dives), [0, -1, 2, 2, -1])

    def test_eligibility_limits(self):
        t = np.arange(41) * 3.0
        t[[0, -1]] += [-3, 3]
        z = np.full(41, 150)
        z[20] = 200
        self.assertEqual([span for span, _ in score.segment(t, z)], [60, 60])
        self.assertEqual(score.segment(t[1:], z[1:]), "marks")
        self.assertEqual(score.segment(t, z - 1), "depth")
        self.assertEqual(score.segment(t[:0], z[:0]), "empty")
        t[0] += 0.01
        self.assertEqual(score.segment(t, z), "exposure")

    def test_disconnected_band_does_not_create_a_gap(self):
        t = np.arange(53) * 2.5
        z = np.full(53, 150)
        z[12], z[27] = 180, 200
        for span, gaps in score.segment(t, z):
            self.assertEqual(span, 60)
            self.assertEqual(len(gaps), 0)

    def test_shallow_gap_between_two_dives(self):
        t = np.arange(51) * 2.5
        z = np.full(51, 150)
        z[25] = 200
        records = np.column_stack((np.r_[t, t + 425], np.tile(z, 2)))
        dives = np.array([[0, 126], [425, 551]])
        times = records[:, 0]
        audit = score.partition(times, dives), np.array([[240, 2]])
        rows, counts, gaps = score.evaluate(records, score.windows(times), audit)
        self.assertEqual(counts["positive"], 1)
        self.assertEqual(gaps, [(1, 1, "different", "shallow", 300)])
        np.testing.assert_allclose(rows, [[0, 300 / 480, 0, 0, 300 / 480, 0]])
        rows, counts, gaps = score.evaluate(records, score.windows(times, dives), audit)
        self.assertEqual(counts["tied"], 2)
        self.assertFalse(rows.any())
        self.assertFalse(gaps)

    def test_open_gap_and_finite_depth(self):
        marks = np.array([[0, 1], [1, np.nan], [2, 20], [3, 5]])
        self.assertEqual(score.witness(0, 2, marks), "unknown")
        self.assertEqual(score.witness(0, 3, marks), "other")
        self.assertEqual(score.witness(1, 4, marks), "shallow")

    def test_shallow_stress_keeps_the_full_denominator(self):
        dt = np.full(50, 2.5)
        dt[26:36:2] = 5
        t = np.r_[0, dt.cumsum()]
        z = np.full(51, 150)
        z[25] = 200
        # Five gaps: travel tie, shallow endpoint, excess speed, shallow minute, speed tie.
        z[26:36] = [30, 30, 20, 40, 50, 71, 100, 100, 100, 120]
        marks = np.array([[t[28] + 1, 5], [t[32] + 1, 19], [t[34], 5], [t[34] + 1, 20]])
        counts = Counter()
        kept = score.shallow_stress(np.column_stack((t, z)), score.windows(t), marks, counts)
        self.assertAlmostEqual(kept, 5 / 72.5)
        self.assertEqual(counts["ascent gaps"], 5)
        self.assertEqual(counts["shallow minute"], 2)
        self.assertEqual(counts["flagged"], 4)
        self.assertEqual(counts["seconds removed"], 20)

    def test_clock_tie_and_radius(self):
        t, z = np.array([0, 2]), np.array([10, 40])
        minutes = np.array([[1, 10], [3, 40], [3.01, 100], [2, np.nan]])
        self.assertEqual(score.clock(t, z, minutes), (2, 0, 0))

    def test_clock_exclusions(self):
        t = np.arange(100) * 60
        records = np.column_stack((t, np.zeros(100)))
        dives = np.array([[0, 6000, 1000, 7000]])
        minutes = np.column_stack((t, np.ones(100), t + 1000))
        minutes[:11, 1] = 3
        self.assertIsNone(score.screen("tag", records, dives, minutes))
        self.assertEqual(score.screen("tag", records, dives, minutes[1:]), "depth agreement")
        self.assertEqual(score.screen("tag", records, dives + [[0, 0, 0, 1]], minutes), "UTC")
        minutes[:11, 1] = 4
        self.assertEqual(score.screen("tag", records, dives, minutes), "depth agreement")
        minutes[:, 1] = 2
        self.assertEqual(score.screen("tag", records, dives, minutes), "depth agreement")


if __name__ == "__main__":
    unittest.main()
