"""Synthetic checks for the photo clock. No field records required."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run


class ClockTest(unittest.TestCase):
    def test_camera_and_burst_cannot_double_count(self):
        groups = run.episodes([20153, 20000, 20002, 20150, 20002])
        self.assertEqual(groups, [[20000, 20150]])
        n, spans = run.clock_sets(groups, [1000, 1150], 150)[0]
        self.assertEqual(n, 1)
        self.assertEqual(len(spans), 4)

    def test_closed_boundary(self):
        best = run.clock_sets([[20100], [21110]], [100, 1100], 0)[0]
        self.assertEqual(best, (2, [(20005, 20005)]))

    def test_tied_clocks_have_a_gap(self):
        n, spans = run.clock_sets([[20100]], [100], 148)[0]
        self.assertEqual(n, 1)
        self.assertEqual(spans, [(19995, 20005), (20143, 20153)])
        self.assertFalse(run.inside(spans, 2007400))
        self.assertEqual(run.merge([(1, 2), (3, 4)]), [(1, 2), (3, 4)])

    def test_lost_dive_can_change_the_decision(self):
        x = run.clock_sets([[20100], [21110], [23105]], [100, 1100, 3100], 0)
        y = run.clock_sets([[22100], [23110], [25105]], [100, 1100, 3100], 0)
        sets = run.paired(x, y)
        self.assertEqual(len(sets), 7)
        self.assertEqual(sets[0], [(2000, 2000)])
        self.assertEqual(run.decision(sets[:1], 200000), "pass")
        self.assertEqual(run.decision(sets, 200000), "alternative retained")
        self.assertEqual(run.decision(sets, 200001), "reference lost")

    def test_insufficient_anchors(self):
        x = run.clock_sets([[20100], [21110]], [100, 1100], 0)
        self.assertEqual(run.decision(run.paired(x, x), 0), "abstain")

    def test_relative_clock_sign_and_width(self):
        self.assertEqual(run.differences([(10, 12)], [(3, 7)]), [(-9, -3)])

    def test_pressure_gap_and_wear(self):
        p = np.repeat([2., 6., 100., 3., 120., 2., 100., 2., 101.], 10)
        p[30:35] = np.nan
        p[60:64] = 1500
        self.assertEqual(run.dives(p, 0, 8), [1, 6])
        self.assertEqual(run.dives(p, 1, 8), [6])


if __name__ == "__main__":
    unittest.main()
