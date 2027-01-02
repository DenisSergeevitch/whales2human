"""Synthetic contrasts for the eligibility gate and the optional score."""
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import block, costs, gate, pair, rate, scores


class BroadcastTests(unittest.TestCase):
    def setUp(self):
        self.x = np.random.default_rng(901).normal(size=100000)
        self.first = (1200, 1200, 1200, 1200)
        self.second = (1350, 1350, 1358, 1360)

    def channels(self, extra=0):
        return [np.roll(self.x, a) - .8*np.roll(self.x, b+extra)
                for a, b in zip(self.first, self.second)]

    def test_correlations(self):
        y = self.channels()[0]
        grid = scores(self.x, y, 5000, 1100, 1400)
        for shift in (1100, 1200, 1350, 1400):
            ref = abs(np.corrcoef(self.x[5000:7000], y[5000+shift:7000+shift])[0, 1])
            self.assertAlmostEqual(grid[shift-1100], ref)
        self.assertFalse(scores(self.x, np.zeros_like(y), 5000, 1100, 1400).any())

    def test_two_paths_one_input(self):
        reason, blocks = pair(self.x, self.channels(), 1200)
        self.assertEqual(reason, "complete")
        self.assertEqual(blocks[0], [(0, 0, 0), (8, 10, 2)])
        self.assertEqual(costs(blocks), (0, 16))
        self.assertEqual(costs([blocks[0], blocks[1][::-1]]), (16, 0))
        self.assertEqual(costs([[(0, 0, 0)]*2]*2), (0, 0))

    def test_wrong_time_and_signal(self):
        channels = self.channels()
        self.assertEqual(pair(self.x, channels, 14900), ("peaks", None))
        other = np.random.default_rng(77).normal(size=100000)
        self.assertEqual(pair(other, channels, 1200), ("peaks", None))

    def test_gap_and_side_requirements(self):
        self.assertEqual(block(self.x, self.channels(101), 5000, 1200)[0], "gap")
        channels = self.channels()
        channels[2] *= 0
        self.assertEqual(block(self.x, channels, 5000, 1200)[0], "side")

    def test_incompatible_array(self):
        channels = self.channels()
        channels[1] = np.roll(channels[1], -25)
        channels[2] = np.roll(channels[2], 19)
        self.assertEqual(block(self.x, channels, 5000, 1200)[0], "spread")

    def test_repeated_drive(self):
        period = np.random.default_rng(55).normal(size=150)
        source = np.resize(period, 100000)
        signals = [np.roll(source, 1200)] * 4
        self.assertEqual(block(source, signals, 5000, 1200)[0], "drive")

    def test_count_transmissions_and_veto_controls(self):
        views = {(0, i, b): None for i in range(7) for b in "ABCD"}
        data = {"listed": views, "shift": {}, "next": {}}
        self.assertEqual(gate(data)[1:], (False, True))
        views.update({(1, i, "A"): None for i in range(3)})
        self.assertEqual(gate(data)[1:], (True, True))
        data["next"][(1, 0, "A")] = None
        self.assertEqual(gate(data)[1:], (True, False))

    def test_same_start_not_four_votes(self):
        rows = {(0, 0, b): (0, 4) for b in "ABCD"}
        rows[(1, 0, "A")] = (12, 0)
        self.assertEqual(rate(rows), .5)
        self.assertEqual(rate(rows, 4), .25)


if __name__ == "__main__":
    unittest.main()
