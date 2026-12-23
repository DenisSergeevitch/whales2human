"""Boundary cases for the optional arrival audit."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audio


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


if __name__ == "__main__":
    unittest.main()
