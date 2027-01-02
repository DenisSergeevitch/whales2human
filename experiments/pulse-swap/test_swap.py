"""Checks for fixed reads, overlapping pulses and paired comparisons."""

from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import swap


class PulseSwap(unittest.TestCase):
    def test_integer_midpoint_and_two_sides(self):
        signals, _ = swap.pulses(np.array([[2., 6.5, 10.25, 14.75]]), 20)
        cols = [2, 3, 6, 7, 10, 11, 14, 15]
        original, swapped, block, free = signals[:, 0]
        np.testing.assert_array_equal(original[cols], [.5, 0, .25, .25, .375, .125, .125, .375])
        np.testing.assert_array_equal(swapped[cols], [0, .5, .25, .25, .125, .375, .375, .125])
        np.testing.assert_array_equal(block, swapped)
        np.testing.assert_array_equal(free, swapped)

    def test_touching_chain_and_independent_scales(self):
        times = np.array([[2., 5.25, 8.5, 12.25], [2., 6.25, 10.5, 14.25]])
        (original, swapped, block, free), _ = swap.pulses(times, 20)
        np.testing.assert_array_equal(free[0, :12], original[0, :12])
        np.testing.assert_array_equal(free[0, 12:], swapped[0, 12:])
        np.testing.assert_array_equal(free[1], swapped[1])
        np.testing.assert_array_equal(block[1], swapped[1])

        def energy(s):
            return (np.diff(s[0], n=2)**2).sum()

        self.assertAlmostEqual(energy(swapped) - energy(original), .25)
        self.assertAlmostEqual(energy(block), energy(original))
        self.assertAlmostEqual(energy(free), energy(original))
        np.testing.assert_allclose(block[0], swapped[0] * np.sqrt(energy(original) / energy(swapped)))

    def test_zero_cross_term_still_protects_both_marks(self):
        (original, swapped, _, free), _ = swap.pulses(np.array([[2., 5.75]]), 10)
        np.testing.assert_array_equal(free, original)
        self.assertFalse(np.array_equal(free, swapped))

    def test_padding_and_spacing(self):
        for row in ([1., 5.], [2., 4.], [2.75, 5.], [3., 9.]):
            with self.assertRaises(ValueError):
                swap.pulses(np.array([row]), 12)

    def test_schedule_includes_final_mark_and_empty_slot(self):
        for rate in (10, 12.5):
            times = swap.base.schedule(3, 0)
            signals, stats = swap.schedule_signals(times, rate)
            zeros = np.zeros((signals.shape[-1], 3))
            expected = swap.base.plant(zeros, times, rate)
            np.testing.assert_array_equal(signals[0], expected[:, 0])
            width = int(120 * rate)
            self.assertFalse(signals[:, 32 * width:33 * width].any())
            np.testing.assert_array_equal(stats[:, 0], [32 * 48, 48 * 49])
            last = times[1][-1, -1] * rate
            i = int(last)
            np.testing.assert_array_equal(signals[1, i:i+2], [.5 * (last-i), .5 * (1-(last-i))])

    def test_interval_and_control_guards(self):
        self.assertEqual(swap.direction([-1, -2, 0], True), "unresolved")
        self.assertEqual(swap.direction([1, .5, 2], True), "larger")
        self.assertEqual(swap.direction([-1, -2, -.5], True), "smaller")
        self.assertEqual(swap.direction([-1, -2, -.5], False), "inconclusive")

    def test_pair_order_and_scope_of_failed_control(self):
        votes = np.zeros((32, 4, 9, 3, 3, 10, 2))
        votes[..., 0] = 1
        votes[:, 2, 3, 1:, 0, :2, 0] = 0  # LN loses two shifted wins after swapping
        votes[:, 3, 8, 2, 1] = 1  # unrelated free control fails
        with redirect_stdout(StringIO()) as out:
            swap.compare(votes)
        rows = [line for line in out.getvalue().splitlines() if line.startswith("D H ")]
        self.assertEqual([r.split()[-1] for r in rows],
                         ["larger", "unresolved", "smaller", "inconclusive"])
        self.assertIn("10.00000", rows[0])


if __name__ == "__main__":
    unittest.main()
