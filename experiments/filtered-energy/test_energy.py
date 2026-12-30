"""Filtered pulse energy, overlap and paired contrasts without field data."""

from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import energy as e


def squared_norm(signal):
    return np.square(np.diff(signal, n=2, axis=-1)).sum(axis=-1)


class FilteredEnergy(unittest.TestCase):
    def test_integer_marks_need_no_adjustment(self):
        signals, stats = e.pulses(np.array([[4., 7., 10.]]), 16)
        for arm in signals:
            np.testing.assert_array_equal(arm, signals[0])
        self.assertEqual(stats[2], 0)
        self.assertEqual(stats[-1], 1)
        np.testing.assert_allclose(squared_norm(signals), 4.5)

    def test_midpoint_pulse_keeps_filtered_energy_and_rounds_later(self):
        signals, _ = e.pulses(np.array([[4.5, 12.25]]), 18)
        split, raw, isolated, block = signals[:, 0, :9]
        np.testing.assert_allclose(split[4:6], [.25, .25])
        np.testing.assert_array_equal(np.flatnonzero(isolated), [5])
        self.assertAlmostEqual(squared_norm(split), .25)
        self.assertAlmostEqual(squared_norm(raw), .75)
        self.assertAlmostEqual(squared_norm(isolated), .25)
        np.testing.assert_array_equal(block, isolated)

    def test_only_touching_block_is_rescaled(self):
        signals, stats = e.pulses(np.array([[4.5, 7.75], [4.5, 8.75]]), 16)
        split, raw, isolated, block = squared_norm(signals)
        np.testing.assert_allclose(isolated, [.8125, .8125])
        np.testing.assert_allclose(split - isolated, [.0625, 0], atol=1e-14)
        np.testing.assert_allclose(block, split)
        np.testing.assert_allclose(raw, [1.6875, 1.6875])
        np.testing.assert_array_equal(signals[2, 1], signals[3, 1])
        self.assertAlmostEqual(stats[-1], np.sqrt(.875 / .8125))
        np.testing.assert_allclose(stats[:6], [4, 2, 1, 2, 1, .0625])

    def test_consecutive_contacts_and_final_mark(self):
        signals, stats = e.pulses(np.array([[4.5, 7.5, 10.5]]), 16)
        self.assertEqual(stats[2], 2)
        np.testing.assert_allclose(squared_norm(signals)[:, 0], [1, 2.25, .75, 1])
        np.testing.assert_array_equal(np.flatnonzero(signals[3, 0]), [5, 8, 11])

    def test_bad_spacing_or_padding_stops(self):
        for row in ([4., 6.], [4.75, 7.25], [1., 7.], [4., 13.]):
            with self.assertRaises(ValueError):
                e.pulses(np.array([row]), 16)

    def test_split_record_agrees_with_previous_placement(self):
        for rate in (10, 12.5):
            times = e.base.schedule(3, 0)
            signals, stats = e.schedule_signals(times, rate)
            zeros = np.zeros((signals.shape[-1], 3))
            expected = e.base.plant(zeros, times, rate)
            np.testing.assert_array_equal(signals[0], expected[:, 0])
            np.testing.assert_allclose(squared_norm(signals), stats[:, 6:10].sum(axis=0))
            width = int(120 * rate)
            self.assertFalse(signals[:, 32 * width:33 * width].any())
            np.testing.assert_array_equal(stats[:, 0], [32 * 48, 48 * 49])
            self.assertEqual(np.count_nonzero(signals[3]), 32 * 48 + 48 * 49)

    def test_interval_and_control_guards(self):
        self.assertEqual(e.direction([-1, -2, 0], True), "unresolved")
        self.assertEqual(e.direction([1, .5, 2], True), "larger")
        self.assertEqual(e.direction([-1, -2, -.5], True), "smaller")
        self.assertEqual(e.direction([-1, -2, -.5], False), "inconclusive")

    def test_pair_order_and_scope_of_failed_control(self):
        votes = np.zeros((32, 4, 9, 3, 3, 10, 2))
        votes[..., 0] = 1
        votes[:, 2, 5, 1:, 0, :2, 0] = 0
        votes[:, 3, 8, 2, 1] = 1
        with redirect_stdout(StringIO()) as out:
            e.compare(votes)
        rows = [line for line in out.getvalue().splitlines() if line.startswith("D H ")]
        self.assertEqual([r.split()[-1] for r in rows],
                         ["smaller", "inconclusive", "larger", "inconclusive", "unresolved"])
        self.assertIn("-10.00000", rows[0])


if __name__ == "__main__":
    unittest.main()
