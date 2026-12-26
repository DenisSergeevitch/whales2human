"""Exercise the timing boundaries and the two rivals without any archive data."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score


class ClockTest(unittest.TestCase):
    def test_half_minute(self):
        high = np.arange(500, 60000, 1250)
        self.assertEqual(score.clock(high), (24, 12500, 5000))
        self.assertEqual(score.clock(np.r_[high[:17], 30000])[1], None)
        self.assertEqual(score.clock(high[:18]), (18, 12500, 5000))

    def test_two_phases(self):
        starts = np.arange(0, 30000, 2500)
        t = np.sort(np.r_[starts+1, starts+1122])
        t[0] = 2499  # Same phase across the cycle boundary
        self.assertEqual(score.alternating(t), (24, 1, 1122))
        self.assertLess(score.clock(t)[0], 18)
        self.assertEqual(score.alternating(starts)[0], 0)
        self.assertEqual(score.schedule(700, 1800)[[0, -1]].tolist(), [614000, 1186000])

    def test_edges(self):
        marks = np.array([100, 200])
        centers = np.array([1599, 1600, 2400, 2401, 3599, 3600])
        np.testing.assert_equal(score.windows(marks, centers), [0, 1, 1, 0, 0, 1])

    def test_rivals(self):
        beats = np.arange(31750, 59301, 1250)
        centers = beats[:, None]*20 + [-12500, 0, 12500]
        for marks, expected in [(beats, 1), (beats + 625, -1 + .5/len(beats)),
                                (np.array([]), 0)]:
            self.assertEqual(score.contrast(score.windows(marks, centers)), expected)


if __name__ == '__main__':
    unittest.main()
