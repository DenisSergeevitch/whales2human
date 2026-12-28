"""Synthetic boundaries and link checks. No external observations."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rise
from check import continuing

U = rise.U


class Boundaries(unittest.TestCase):
    def test_original_cutoff_and_copies(self):
        rise.end.test()

    def test_future_pressure_does_not_change_history(self):
        t = 401*U
        time = np.arange(0, 1002*U, U//10)
        p = np.linspace(300., 600., len(time))
        old = rise.features(rise.window((time, p), t, -360, 0))
        p[time >= t] = 0.
        self.assertEqual(old, rise.features(rise.window((time, p), t, -360, 0)))
        self.assertTrue(rise.risen(old[0], rise.window((time, p), t, 0, 600)))
        # A sensor sample outside the right edge cannot change the verdict.
        p[time >= t+600*U] = 600.
        self.assertTrue(rise.risen(old[0], rise.window((time, p), t, 0, 600)))

    def test_full_coverage(self):
        t = np.arange(0, 1001*U, U//10)
        cutoff = 400*U+4321
        self.assertEqual(len(rise.window((t, t), cutoff, 0, 600)), 6000)
        gap = t[t != 500*U]
        self.assertIsNone(rise.window((gap, gap), cutoff, 0, 600))
        skip = t + (t >= 300*U)*11230000
        self.assertIsNone(rise.window((skip, t), cutoff, -360, 0))
        self.assertEqual(len(rise.window((skip, t), cutoff, 0, 600)), 6000)

    def test_both_half_minutes(self):
        p = np.full(6000, 500.)
        p[-600:] = 400.
        self.assertEqual(rise.risen(500, p), 1)
        for start in [5400, 5700]:
            v = p.copy()
            v[start:start+151] += .1
            self.assertEqual(rise.risen(500, v), 0)

    def test_witness_does_not_bridge_edges(self):
        marks = np.r_[np.arange(540, 551), np.arange(590, 601)]*U
        self.assertEqual(continuing(0, marks), (1, 0))
        self.assertEqual(continuing(0, marks-U), (1, 0))
        self.assertEqual(continuing(0, np.r_[marks[:-11], 589*U, marks[-11:]]), (2, 0))
        self.assertEqual(continuing(0, np.array([539, 600])*U), (0, 1))

    def test_loss_identity(self):
        for e in (0, 1):
            for r in (0, 1):
                both, recent = .4, .6
                def gain(y):
                    return (both-y)**2 - (recent-y)**2
                self.assertAlmostEqual(gain(r)-gain(e), 2*(recent-both)*(r-e))


if __name__ == '__main__':
    unittest.main()
