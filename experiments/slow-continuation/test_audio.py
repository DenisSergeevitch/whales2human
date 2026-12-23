"""Boundary cases for the optional arrival audit."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audio
import partition
import score


class Timing(unittest.TestCase):
    def test_closed_guard(self):
        for times, answer in [([88, 93], 1), ([98.38], 0), ([87, 98.38], 0),
                              ([87, 100.02], 0), ([87, 100.03], 1), ([], 0),
                              ([84], 0), ([85], 1)]:
            self.assertEqual(audio.overdue(np.array(times), 100, 20), answer)

    def test_half_open_bins_and_skipped_bin(self):
        times = np.array([85, 86, 95, 97, 100, 100.1, 105, 109, 119, 120])
        self.assertEqual(audio.activity(times, 20), "101100")

    def test_thinning_and_wrap(self):
        np.testing.assert_allclose(audio.thin(np.array([0, .1, .25, .4, .49, .5])),
                                   [0, .25, .5])
        self.assertEqual(audio.angle_gap(-179, 178), 3)

    def test_matched_failure_accounting(self):
        a = score.Bout(7, 15050, 18000, -90, 7, .04)
        # Two active pre-bins and three inactive post-bins at j=12 and k=30.
        b = score.Sector(9, 20, "0"*9+"110"+"0"*15+"110"+"0"*30)
        r = score.Case("2022", "sample.20220719", a, b, 30, 0, ((12, 0), (20, 1)))
        # 59 s lies within 1.6 s of the shifted control at 60.5 s.
        times = np.array([46, 48, 51, 53, 59, 136, 138, 141, 143, 150, 150.5])
        angles = np.array([20]*9+[28, -90])
        labels = partition.split(r, [a], times, angles)
        self.assertEqual(labels[30], ("overdue", "other", "overdue"))
        self.assertEqual(labels[12], ("other",)*3)
        self.assertEqual(partition.compare(r, labels, 0, "overdue"), (1, 0))
        self.assertEqual(partition.compare(r, labels, 0, "other"), (0, .5))
        missing = partition.split(r, [a], times[1:-1], angles[1:-1])
        self.assertEqual(missing, {30: ("unknown",)*3, 12: ("unknown",)*3})
        self.assertEqual(partition.compare(r, missing, 0, "unknown"), (1, .5))

    def test_successful_case_in_denominator(self):
        a = score.Bout(1, 15000, 18000, 0, 8, .04)
        b = score.Sector(2, 30, "1"*60)
        r = score.Case("2022", "sample.20220719", a, b, 30, 1, ((12, 1), (20, 0)))
        labels = {20: ("overdue",)*3}
        self.assertEqual(partition.compare(r, labels, 1, "overdue"), (0, .5))
        for screen in range(3):
            total = sum(y-p for y, p in (partition.compare(r, labels, screen, kind)
                                         for kind in partition.PARTS))
            self.assertEqual(total, -r.delta)


if __name__ == "__main__":
    unittest.main()
