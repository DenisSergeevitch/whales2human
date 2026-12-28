"""Synthetic cases for the sound overlap audit."""

import sys
import unittest
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sound


class SoundOverlap(unittest.TestCase):
    def test_duplicates_nested_marks_and_touching_edges(self):
        raw = [(6, 9), (2, 6), (3, 5), (2, 6), (12, 14)]
        gaps = np.array([[-2, 2], [3, 6], [7, 13], [14, 18]])
        mask = sound.union(raw)
        np.testing.assert_array_equal(mask, [[2, 9], [12, 14]])
        seconds = sound.overlap(gaps, mask)
        np.testing.assert_array_equal(seconds, [0, 3, 3, 0])
        self.assertEqual(sound.sweep(gaps, raw), seconds.sum())

    def test_point_marks(self):
        rows = [(t, t + 100, d, b"BUZZ?") for t, d in enumerate([0, -1, np.nan, np.inf])]
        self.assertEqual(sound.marks(rows, 100), [(-1, 1), (0, 2), (1, 3), (2, 4)])
        self.assertEqual(sound.marks(rows, 100, padding=0), [])

    def test_empty_masks_and_gaps(self):
        raw, masks = sound.masks_for([], 0)
        gaps = np.array([[0, 4], [5, 11]])
        np.testing.assert_array_equal(sound.leg(gaps, 20, masks, raw, Counter()), [0.5] * 7)
        np.testing.assert_array_equal(sound.leg(gaps[:0], 20, masks, raw, Counter()), np.zeros(7))

    def test_shifts_and_residuals(self):
        rows = [(31, 131, 4, b"RC"), (37, 137, 2, b"OTHER")]
        raw, masks = sound.masks_for(rows, 100)
        gaps = np.array([[1, 5], [31, 40], [60, 63.5], [66, 70]])
        counts = Counter()
        fractions = sound.leg(gaps, 100, masks, raw, counts)
        self.assertEqual((counts["minus30"], counts["plus30"]), (4, 3.5))
        self.assertEqual(counts["touched"], 1)
        np.testing.assert_allclose(fractions * 100, [20.5, 15.5, 16.5, 11.5, 16.5, 17, 11.5])

    def test_clock_mismatch_and_invalid_times(self):
        for start, utc in [(10, 110.11), (10, 109.89), (np.nan, 110), (10, np.inf)]:
            with self.assertRaisesRegex(ValueError, "clock"):
                sound.marks([(start, utc, 1, b"CODA")], 100)


if __name__ == "__main__":
    unittest.main()
