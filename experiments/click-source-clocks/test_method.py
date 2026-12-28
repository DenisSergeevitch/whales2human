"""Known-answer and boundary checks. No whale files required."""

import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import clocks
import movement
from challenge import pairings
from sensitivity import offsets, phases, residual
from support import indices, separated

import records


class MeasurementTests(unittest.TestCase):
    def test_expanded_training_and_test_intervals(self):
        test = np.array([[17.4, 20.0]])
        train = np.array([[21.0, 23.0], [54.8, 55.0], [54.81, 55.1]])
        # The second block touches the end of the expanded test interval.
        np.testing.assert_array_equal(separated(train, test), train[2:])
        np.testing.assert_array_equal(separated(train, test[:0]), train)

    def test_raw_indices_include_zero_weight_neighbour(self):
        times = np.array([3.0, 4.05])
        for t, j in zip(times, indices(times)):
            self.assertEqual(set(j.ravel()), set(range(int(t * 10) - 3, int(t * 10) + 5)))

    def test_intercept_and_ties(self):
        # A tie at either endpoint gives no forced earlier side.
        r = np.array([-0.009, -0.003, 0.001, 0.007])
        lo, hi, fixed = offsets(r)
        np.testing.assert_allclose([lo, hi], [-0.003, 0.001])
        self.assertEqual(fixed.tolist(), [True, False, False, True])
        for extra in [lo, hi]:
            self.assertLessEqual(max(abs(r - extra)), 0.01 + 1e-12)
        self.assertIsNone(offsets(np.array([-0.011, 0.01])))

    def test_bin_origins_and_dropped_support(self):
        # Two anchors have the same remainder and must cross together.
        t = np.array([3.0, 298.0, 303.0, 715.0])
        expected = {tuple(np.diff((t - h) // 300)) for h in np.arange(0, 300, 0.5)}
        groupings = [tuple(np.diff(g)) for g in phases(t)]
        self.assertEqual(set(groupings), expected)
        self.assertEqual(len(groupings), len(expected))
        p = np.column_stack((t, 2.0 + t * 9e-6))
        self.assertIsNone(residual(p[:2], t[:2] // 300, t, p[:, 1]))
        for bins in phases(t):
            np.testing.assert_allclose(residual(p, bins, t, p[:, 1]), 0, atol=1e-12)
        p[-1, 1] += 1.0
        self.assertIsNone(residual(p, t // 300, t, p[:, 1]))

    def test_planted_clock(self):
        # Three separated pulse trains, unknown offset, 9 ppm clock drift.
        rng = np.random.default_rng(411)
        a = np.arange(1, 4)[:, None] * 900 + np.cumsum(rng.uniform(0.31, 1.3, (3, 8)), axis=1)
        b = a - (113 + a * 9e-6)
        n, xy = clocks.anchors(a, b)
        self.assertEqual(n, 3)
        count, bins = clocks.cluster(xy)
        self.assertEqual(count, 3)
        self.assertEqual(len(bins), 3)
        slope = (bins[-1, 1] - bins[0, 1]) / (bins[-1, 0] - bins[0, 0])
        self.assertAlmostEqual(slope, 9e-6, places=11)
        self.assertAlmostEqual(bins[0, 1] - slope * bins[0, 0], 113)
        self.assertEqual(clocks.anchors(a, b, decoy=True)[0], 0)
        # Repeated gap sequence on another occasion forces abstention.
        self.assertEqual(clocks.anchors(a, np.vstack((b, b[0] + 4000)))[0], 2)

    def test_physical_windows_and_ties(self):
        times = np.arange(100, 111, dtype=float)
        a = np.lib.stride_tricks.sliding_window_view(times, 8)
        self.assertEqual(clocks.anchors(a, a)[0], 0)  # Equally spaced windows all compete.
        unique = np.lib.stride_tricks.sliding_window_view(times + 0.01 * np.arange(11) ** 2, 8)
        n, xy = clocks.anchors(unique, unique + 9)
        self.assertEqual((n, len(xy)), (4, 1))
        count, bins = clocks.cluster(np.array([[50.0, 2], [51, 3], [1200, 4]]))
        self.assertEqual(count, 2)
        self.assertEqual(bins.tolist(), [[50.5, 2.5]])

    def test_wear_exclusion_and_skip(self):
        block = np.arange(100.0, 148.0)
        f = records.windows
        self.assertEqual(f("090a", block, np.array([207.0]), 48).shape, (0, 48))
        self.assertEqual(f("090a", block, np.array([207.01]), 48).shape, (1, 48))
        self.assertFalse(records.support("091a", 6350, 6372))
        self.assertFalse(records.support("091a", 6492, 6510))
        self.assertAlmostEqual(records.continuous("091a", 7000.0), 7011.23)
        self.assertAlmostEqual(records.continuous("091b", 7000.0), 7000.0)
        # Discard the first block after cutting. Do not start anew one mark later.
        kept = f("090a", np.arange(100.0, 198.0), np.array([41.0]), 48)
        self.assertEqual(kept[:, 0].tolist(), [148.0])

    def test_mutual_onsets(self):
        left, right = {2: 1, 3: 2, 4: 2.016, 5: 4}, {6: 1, 7: 2.008, 8: 4, 9: 4.001}
        self.assertEqual(pairings(left, right, np.array([1.01, 2, 2.016, 4]), 0.01), {(2, 6)})

    def test_known_local_pulse(self):
        # A large artificial transient on alternating devices. Only a code test.
        rng = np.random.default_rng(215)
        train = np.arange(40)[:, None] * 90 + 30 + np.arange(48) * 1.3
        t = np.array([3700.0, 3700.3, 3700.5, 3700.7, 3701.0])
        pulses = t + np.arange(32)[:, None] * 4
        scores = []
        for side in range(2):
            x = rng.normal(size=(39000, 3))
            for marks in (train, pulses[side::2]):
                x[np.rint(marks.ravel() * 10).astype(int), side] += 50
            d = np.diff(x, 2, axis=0)
            w = movement.fit(d, train)
            scores.append(movement.features(d, pulses) @ w)
            flipped = d * np.array([-1.0, 1.0, 1.0])
            np.testing.assert_allclose(
                movement.features(flipped, pulses) @ movement.fit(flipped, train),
                scores[-1],
                atol=1e-8,
            )
        self.assertEqual(np.argmax(scores, axis=0).tolist(), (np.arange(32) % 2).tolist())

    def test_zero_and_out_of_bounds(self):
        self.assertFalse(movement.features(np.zeros((40, 3)), np.array([1.0, 2.1])).any())
        with self.assertRaises(ValueError):
            movement.features(np.zeros((40, 3)), np.array([0.0]))


if __name__ == "__main__":
    unittest.main()
