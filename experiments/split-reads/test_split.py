"""Check placement, pairing and guard behavior on small artificial arrays."""

from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import split as s


class SplitReads(unittest.TestCase):
    def test_split_and_matched_at_each_mark(self):
        # At 10 Hz the four phases are 0, .25, .50 and .75.
        times = (np.array([[1., 1.625]]), np.array([[2.25, 2.875]]))
        noise = np.zeros((40, 3))
        records = iter([noise] + [noise.copy() for _ in range(4)])
        with patch.object(s.readout, "records", return_value=records), \
                patch.object(s.base, "schedule", return_value=times):
            arms, stats = s.records(0, 10, times)
        indices = np.array([10, 16, 22, 28])
        pair = indices[:, None] + np.arange(2)
        expected = np.array([[.5, 0], [.375, .125], [.25, .25], [.125, .375]])
        energy = (expected**2).sum(axis=1)
        for split, matched in ((5, 7), (6, 8)):
            np.testing.assert_array_equal(arms[split][pair, 0], expected)
            np.testing.assert_allclose((arms[matched][pair, 0]**2).sum(axis=1), energy)
            np.testing.assert_array_equal(np.flatnonzero(arms[matched][:, 0]), [10, 16, 23, 29])
            self.assertEqual(np.count_nonzero(arms[split]), 7)
            self.assertEqual(np.count_nonzero(arms[matched]), 4)
        np.testing.assert_allclose(stats[0], [energy.mean(), expected.max(axis=1).mean()])
        np.testing.assert_allclose(stats[3], [energy.mean(), np.sqrt(energy).mean()])
        self.assertFalse(noise.any())

    def test_records_use_one_noise_draw_and_two_schedules(self):
        listed, other = (s.base.schedule(1, stream) for stream in (0, 1))
        arms, _ = s.records(1, 12.5, listed)
        self.assertEqual(len(arms), 9)
        for record in arms[1:]:
            np.testing.assert_array_equal(record[:, 1:], arms[0][:, 1:])
        for i, times in enumerate((listed, other)):
            np.testing.assert_array_equal(arms[5 + i], s.base.plant(arms[0], times, 12.5))
            sites, _, _ = s.pulse_levels(times, 12.5)
            np.testing.assert_array_equal(np.flatnonzero(arms[7 + i][:, 0] != arms[0][:, 0]), sites)

    def test_center_and_shift_axes(self):
        counts = np.array([[70, 30, 40], [50, 0, 0], [60, 0, 0]])
        self.assertEqual(s.measures(counts), {"center": 70, "shifted": 55, "D": 15, "E": 35})

    def test_gap_is_late_minus_training_within_run(self):
        y = np.array([[0, 8, 15, 2], [1, 10, 4, 8]])
        np.testing.assert_array_equal(s.gap(y), [7, -6])

    def test_interval_must_exclude_zero(self):
        self.assertEqual(s.placement([-1, -2, 0], True), "unresolved")
        self.assertEqual(s.placement([1, 0, 2], True), "unresolved")
        self.assertEqual(s.placement([1, .2, 2], True), "larger")
        self.assertEqual(s.placement([-1, -2, -.2], True), "smaller")

    def test_only_affected_placement_blocked_by_bad_control(self):
        votes = np.zeros((32, 4, 9, 3, 3, 10, 2))
        votes[..., 0] = 1
        votes[:, 2, 5, 1:, 0, :2, 0] = 0
        votes[:, 3, 4, 2, 1] = 1
        with redirect_stdout(StringIO()) as out:
            s.compare(votes)
        self.assertEqual([line for line in out.getvalue().splitlines() if line.startswith("gap ")],
                         ["gap larger", "gap inconclusive", "gap larger"])

    def test_changed_split_baseline_stops_replay(self):
        with self.assertRaises(AssertionError):
            s.replay(10, np.zeros((32, 4, 9, 2, 3, 3, 48, 2)))


if __name__ == "__main__":
    unittest.main()
