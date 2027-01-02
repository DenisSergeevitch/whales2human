"""Check the placement space, block boundaries and paired comparisons."""

from contextlib import redirect_stdout
from io import StringIO
from itertools import combinations, product
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import groups


class GroupPlacement(unittest.TestCase):
    def test_adjacent_protected_pairs_can_make_one_run(self):
        gaps = np.array([[3, 4, 3, 4, 5, 3, 3]])
        keep = groups.protected(gaps)[0]
        np.testing.assert_array_equal(keep, [1, 1, 1, 1, 0, 1, 1, 1])
        np.testing.assert_array_equal(groups.lengths(keep), [4, 3])

    def test_every_valid_mask_once_for_each_ordered_length_sequence(self):
        for n in range(1, 9):
            by_sizes = {}
            for bits in product((False, True), repeat=n):
                sizes = tuple(len(x) for x in "".join("1" if b else "0" for b in bits).split("0") if x)
                by_sizes.setdefault(sizes, set()).add(bits)
            for sizes, expected in by_sizes.items():
                slots = combinations(range(n-sum(sizes)+1), len(sizes))
                actual = [tuple(groups.place(n, sizes, s)) for s in slots]
                self.assertEqual(len(actual), len(expected))
                self.assertEqual(set(actual), expected)

    def test_unique_placements_and_unequal_runs(self):
        seed = (2, 20, 0, 5, 32)
        for bit in (False, True):
            keep = np.full(49, bit)
            for mask in groups.choose(keep, seed):
                np.testing.assert_array_equal(mask, keep)
        keep = np.array([1, 1, 0, 1, 1, 1, 0, 0], dtype=bool)
        random, grouped, edges = groups.choose(keep, seed)
        np.testing.assert_array_equal(groups.lengths(grouped), [2, 3])
        np.testing.assert_array_equal(edges[[0, -1]], grouped[[0, -1]])
        self.assertEqual((random.sum(), grouped.sum(), edges.sum()), (5, 5, 5))
        order = np.random.default_rng([4699, *seed]).permutation(len(keep))
        np.testing.assert_array_equal(np.flatnonzero(random), np.sort(order[:5]))
        inside = [i for i in order if 0 < i < 7]
        quota = 5 - int(grouped[[0, -1]].sum())
        np.testing.assert_array_equal(np.flatnonzero(edges[1:-1])+1, sorted(inside[:quota]))

    def test_touching_or_overrunning_a_slot_is_invalid(self):
        for slots in ([1, 1], [1, 5]):
            with self.assertRaises(ValueError):
                groups.place(7, [2, 2], slots)

    def test_same_marks_and_mixed_overlap(self):
        at = np.array([[2.125, 5.375, 9.25, 13.75], [2., 6.5, 10.25, 14.75]])
        signals = list(groups.blocks(at, 20, (0, 20, 0), 32))
        self.assertEqual(len(signals), 1 + 3*groups.DRAWS)
        free = signals[0][0]
        np.testing.assert_array_equal(free[0, 2:4], [.4375, .0625])
        np.testing.assert_array_equal(free[0, 9:11], [.125, .375])
        for signal, stats in signals:
            np.testing.assert_array_equal(signal[1], free[1])
            self.assertEqual(stats[1], 2)
            self.assertAlmostEqual(stats[-2], 2 * signal[0, 3] * signal[0, 5])
            self.assertAlmostEqual(stats[-1], (np.diff(signal, n=2)**2).sum())

    def test_invalid_spacing_or_padding(self):
        for row in ([1., 5.], [2., 4.], [2.75, 5.], [3., 9.]):
            with self.assertRaises(ValueError):
                next(groups.blocks(np.array([row]), 12, (0, 20, 0), 0))

    def test_first_late_block_uses_row_32_after_empty_slot(self):
        times = groups.base.schedule(1, 0)
        for rate in (10, 12.5):
            signals = groups.placements(times, rate, 1, 0)
            free, stats = next(signals)
            width = int(120*rate)
            self.assertFalse(free[32*width:33*width].any())
            self.assertEqual([row[0] for row in stats], [32*48, 48*49])
            random, _ = next(signals)
            at = times[1][0]*rate
            i = at.astype(int)
            m = int(groups.protected(np.diff(i)[None, :]).sum())
            order = np.random.default_rng([4699, 1, int(2*rate), 0, 0, 32]).permutation(49)
            expected = np.where(np.isin(np.arange(49), order[:m]), 1-(at-i), at-i)
            np.testing.assert_array_equal(random[i], .5*expected)

    def test_weight_and_failed_control(self):
        votes = np.zeros((32, 4, 99, 3, 3, 10, 2))
        votes[..., 0] = 1
        votes[:, 2, 5, 0, 0, :2, 1] = 1  # two grouped gains, one method and one draw
        votes[:, 3, 8::6, 2, 1] = 1  # only the unrelated edges control fails
        with redirect_stdout(StringIO()) as out:
            groups.compare(votes)
        rows = [line for line in out.getvalue().splitlines() if line.startswith("A ")]
        self.assertEqual([r.split()[-1] for r in rows],
                         ["larger", "inconclusive", "inconclusive", "smaller", "unresolved"])
        self.assertEqual(rows[0].split()[1], "0.15625")

    def test_interval_touching_zero(self):
        self.assertEqual(groups.direction([1, 0, 2], True), "unresolved")
        self.assertEqual(groups.direction([-1, -2, 0], True), "unresolved")


if __name__ == "__main__":
    unittest.main()
