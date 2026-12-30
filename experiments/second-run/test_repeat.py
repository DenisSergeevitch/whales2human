"""Synthetic boundaries for the second shared train."""

from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import repeat


class SecondRun(unittest.TestCase):
    def test_slices_in_hit_order(self):
        self.assertEqual(repeat.sections(np.array([3, 55, 1, 47, 52, 1])),
                         [slice(3, 58), slice(106, 158)])
        for lengths in ([52, 55], [55], [55, 48, 52], [55, 52, 52]):
            with self.assertRaises(ValueError):
                repeat.sections(np.array(lengths))

    def test_intervening_original_mark(self):
        boat = repeat.match.train([0, .5, .61, 1, 1.5])
        tag = repeat.match.train([0, .5, 1, 1.5])
        ticks = repeat.match.ticks(tag[0])
        for a, b in ((boat, tag), (tag, boat)):
            _, _, lengths = repeat.first.longest(a, b, ticks, ticks, 4)
            np.testing.assert_array_equal(lengths, [2, 2])

    def test_all_full_windows(self):
        for n in (48, 52, 55):
            t = np.arange(n)
            windows = list(repeat.windows((t, t + .1)))
            self.assertEqual(len(windows), n - 47)
            for i, (a, b) in enumerate(windows):
                np.testing.assert_array_equal(a, np.arange(i, i + 48))
                np.testing.assert_array_equal(b, a + .1)
        for m, n in ((47, 47), (52, 51)):
            with self.assertRaises(ValueError):
                list(repeat.windows((np.arange(m), np.arange(n))))

    def test_sample_rows_include_zero_weight(self):
        self.assertEqual(repeat.samples(np.array([1., 1.09])), set(range(7, 15)))
        self.assertEqual(repeat.samples(np.array([1.1])), set(range(8, 16)))
        t = np.arange(48) * .5 + 20
        # Uniform intervals give the same train under both rearrangements.
        self.assertEqual(repeat.footprint((t, t)), set(range(27, 610)))

    def test_joint_win_and_specific_change(self):
        win = [2, 1, 1, 3, 3, 1, 3]
        loss = [2, 1, 1, 1, 1, 3, 1]
        tie = [2, 1, 1, 1, 1, 2, 1]
        shift = [2, 2, 1, 1, 1, 1, 1]
        self.assertEqual(repeat.summarize([(loss, loss), (win, win)]), ([2], True))
        self.assertEqual(repeat.summarize([(loss, tie), (win, win)]), ([2], False))
        self.assertEqual(repeat.summarize([(loss, loss), (win, shift)]), ([], False))
        self.assertEqual(repeat.summarize([(win, win), (loss, loss)]), ([1], False))

    def test_one_second_coverage_gap(self):
        t = np.arange(52) * .5 + 100
        def bout(x, y):
            return dict(start_s=x, end_s=y, tag=repeat.TAG, tag_position="ok", phase_b="descent")
        self.assertTrue(repeat.first.coverage(t, t, [bout(82, 143)])[0])
        self.assertFalse(repeat.first.coverage(t, t, [bout(82, 142)])[0])

    def test_pulse_distance_limits(self):
        candidate = repeat.first.candidate
        self.assertEqual(candidate(20, .4, [(.05, "x"), (.1, "y")]), "x")
        self.assertEqual(candidate(20, .4, [(.051, "x"), (.1, "y")]), "abstain")
        self.assertEqual(candidate(20, .4, [(.05, "x"), (.099, "y")]), "abstain")


if __name__ == "__main__":
    unittest.main()
