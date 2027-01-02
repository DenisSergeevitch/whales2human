"""Checks for overlaps, conditional sampling, block scales and paired votes."""

from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import masks


class PulseMasks(unittest.TestCase):
    def test_shared_endpoints_count_once(self):
        flags = masks.protected(np.array([[3, 3, 4, 4, 3], [5, 5, 5, 5, 5]]))
        np.testing.assert_array_equal(flags, [[1, 1, 1, 0, 1, 1], [0, 0, 0, 0, 0, 0]])

    def test_priorities_and_quarter_counts(self):
        keep = np.array([[1, 1, 0, 0, 0, 0]], dtype=bool)
        quarter = np.array([[0, 1, 1, 2, 0, 3]])
        random, phase = masks.choose(keep, quarter, np.array([[3, 2, 1, 4, 5, 0]]))
        np.testing.assert_array_equal(random, [[0, 0, 1, 1, 0, 0]])
        np.testing.assert_array_equal(phase, [[0, 0, 1, 0, 1, 0]])

    def test_empty_and_complete_keep_sets(self):
        keep = np.array([[0, 0, 0], [1, 1, 1]], dtype=bool)
        for mask in masks.choose(keep, np.array([[0, 1, 2], [2, 2, 2]]),
                                 np.array([[2, 1, 0], [1, 2, 0]])):
            np.testing.assert_array_equal(mask, keep)

    def test_mixed_pair_and_restored_block_energy(self):
        at = np.array([[2.125, 5.375, 9.25, 13.75], [2., 6.5, 10.25, 14.75]])
        signals = list(masks.blocks(at, 20, (0, 20, 0), 32))
        self.assertEqual(len(signals), 2 + 3*masks.DRAWS)
        (full, _), (free, _) = signals[:2]
        np.testing.assert_array_equal(full[1, 2:4], [0, .5])
        np.testing.assert_array_equal(free[0, 2:4], [.4375, .0625])
        np.testing.assert_array_equal(free[0, 9:11], [.125, .375])
        mixed = 0
        for draw in range(masks.DRAWS):
            (random, stats), (scaled, _), (phase, _) = signals[2+3*draw:5+3*draw]
            mixed += stats[5]
            for row in (random, scaled, phase):
                np.testing.assert_array_equal(row[1], full[1])
            np.testing.assert_allclose((np.diff(scaled, n=2)**2).sum(axis=1),
                                       (np.diff(free, n=2)**2).sum(axis=1))
            np.testing.assert_allclose(stats[7], 2 * random[0, 3] * random[0, 5])
            order = np.random.default_rng([4699, 0, 20, 0, draw, 32]).permutation(4)
            i = at[0].astype(int)
            u = at[0] - i
            np.testing.assert_array_equal(random[0, i], .5*np.where(np.isin(range(4), order[:2]), 1-u, u))
        self.assertGreater(mixed, 0)

    def test_invalid_spacing_or_padding(self):
        for row in ([1., 5.], [2., 4.], [2.75, 5.], [3., 9.]):
            with self.assertRaises(ValueError):
                next(masks.blocks(np.array([row]), 12, (0, 20, 0), 0))

    def test_empty_slot_and_last_late_mark(self):
        times = masks.base.schedule(1, 0)
        for rate in (10, 12.5):
            signal, stats = next(masks.placements(times, rate, 1, 0))
            width = int(120*rate)
            self.assertFalse(signal[32*width:33*width].any())
            self.assertEqual([row[0] for row in stats], [32*48, 48*49])
            at = times[1][-1, -1]*rate
            i = int(at)
            np.testing.assert_array_equal(signal[i:i+2], [.5*(at-i), .5*(1-(at-i))])

    def test_one_draw_has_one_sixteenth_weight_and_controls_stay_local(self):
        votes = np.zeros((32, 4, 101, 3, 3, 10, 2))
        votes[..., 0] = 1
        votes[:, 2, 5, 1:, 0, :2, 0] = 0  # two LN losses in the first random draw
        votes[:, 3, 8::6, 2, 1] = 1  # break only the scaled unrelated control
        with redirect_stdout(StringIO()) as out:
            masks.compare(votes)
        rows = [line for line in out.getvalue().splitlines() if line.startswith("D H ")]
        self.assertEqual([r.split()[-1] for r in rows],
                         ["larger", "smaller", "unresolved", "inconclusive", "inconclusive",
                          "unresolved", "smaller"])
        self.assertEqual(rows[0].split()[2], "0.62500")

    def test_interval_touching_zero(self):
        self.assertEqual(masks.direction([1, 0, 2], True), "unresolved")
        self.assertEqual(masks.direction([-1, -2, 0], True), "unresolved")

    def test_opposite_draws_cancel_without_tied_choices(self):
        votes = np.zeros((32, 4, 101, 3, 3, 10, 2))
        votes[..., 0] = 1
        votes[:, 2, 5, 1:, 0, :2, 0] = 0
        votes[:, 1, 11, 1:, 0, :2, 0] = 0
        with redirect_stdout(StringIO()) as out:
            masks.compare(votes)
        self.assertIn("positive zero negative 0 32 0", out.getvalue())
        self.assertIn("D H by draw 10.00000 -10.00000", out.getvalue())


if __name__ == "__main__":
    unittest.main()
