"""Placement, fractional readout and pairing checks without field data."""

from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import compare as c


class NearestPulse(unittest.TestCase):
    def test_even_and_odd_midpoints_round_later(self):
        for rate in c.RATES:
            times = (np.array([[2.49, 2.5]]) / rate, np.array([[2.51, 3.5]]) / rate)
            indices, u = c.locations(times, rate)
            np.testing.assert_array_equal(indices, [2, 3, 3, 4])
            np.testing.assert_allclose(u, [.49, .5, .51, .5])

    def test_single_axis_and_repeated_index(self):
        noise = np.arange(36.).reshape(12, 3)
        saved = noise.copy()
        raw = c.plant(noise, np.array([2, 5, 5]), .5)
        expected = np.zeros_like(noise)
        expected[[2, 5], 0] = [.5, 1.]
        np.testing.assert_array_equal(raw - saved, expected)
        np.testing.assert_array_equal(noise, saved)

    def test_sum_and_energy_are_different_constraints(self):
        times = (np.array([[.25]]), np.array([[.8]]))
        zero = np.zeros((16, 3))
        split = c.base.plant(zero, times, 10)
        idx, _ = c.locations(times, 10)
        nearest = c.plant(zero, idx, c.LEVELS[0])
        self.assertEqual(nearest.sum(), split.sum())
        self.assertGreater(np.sum(nearest**2), np.sum(split**2))
        self.assertAlmostEqual(c.LEVELS[1]**2, 1 / 6)

    def test_both_arms_read_the_original_fractional_times(self):
        listed = c.base.schedule(1, 0)
        with patch.object(c.base, "grid", return_value=0.) as grid:
            c.additional(1, 12.5)
        self.assertEqual(grid.call_count, 8)
        for call in grid.call_args_list:
            _, rate, early, late = call.args
            self.assertEqual(rate, 12.5)
            np.testing.assert_array_equal(early, listed[0])
            np.testing.assert_array_equal(late, listed[1])
        # Listed and unrelated use different pulse locations on the same noise.
        first, unrelated = [grid.call_args_list[j].args[0] for j in (1, 3)]
        self.assertFalse(np.array_equal(first[:, 0], unrelated[:, 0]))
        np.testing.assert_array_equal(first[:, 1:], unrelated[:, 1:])

    def test_contrasts_use_the_stated_directions(self):
        votes = np.zeros((4, 3, 3, 3, 1, 1))
        votes[:, 0, 1, 2] = 1
        votes[:, 1, 2, 1] = 1
        votes[:, 1, 0, 0] = 1
        with patch.object(c, "contrast") as record, redirect_stdout(StringIO()):
            c.compare(votes)
        expected = [1, 0, -1, 1, -1, 1]
        self.assertEqual(record.call_count, len(expected))
        for call, value in zip(record.call_args_list, expected, strict=True):
            np.testing.assert_array_equal(call.args[1], np.full(4, value))

    def test_stop_if_parent_is_wrong(self):
        fake = np.zeros((3, 2, 3, 3, 1, 1, 2))
        with patch.object(c.base, "simulate", return_value=fake):
            with self.assertRaises(AssertionError):
                c.replay(10)


if __name__ == "__main__":
    unittest.main()
