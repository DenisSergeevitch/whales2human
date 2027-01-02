"""Offline checks for the one-whale clock forecast."""

import sys
import unittest
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run

S = run.S
MS = run.MS


class ClockTests(unittest.TestCase):
    def test_bounds_and_phase(self):
        times = [i*S for i in range(39)]
        groups = list(run.windows(times, run.starts(times, S, 38*S, 13)))
        self.assertEqual([i for i, _ in groups], [13])
        self.assertEqual(len(run.starts(times, 0, 13*S, 1)), 1)
        times[2] = times[1]
        self.assertFalse(list(run.windows(times, run.starts(times, 0, 13*S, 1))))

    def test_inclusive_limits_and_decoy(self):
        a = tuple([300*MS, 2*S] * 6)
        b = tuple([305*MS, 2*S] * 6)
        self.assertEqual(run.match([(0, a)], [(0, b)], 5*MS)[0], [(0, 0)])
        self.assertFalse(run.match([(0, a)], [(0, b)], 5*MS-1)[0])
        self.assertFalse(run.match([(0, a)], [(0, b)], 5*MS, reverse=True)[0])

    def test_unique_both_ways(self):
        gaps = (S,) * 12
        two = [(0, gaps), (13, gaps)]
        self.assertEqual(run.match(two, two[:1], 0), ([], (2, 0, 0)))
        self.assertEqual(run.match(two[:1], two, 0), ([], (1, 0, 0)))

    def test_overlap_chain_and_adjacent(self):
        a = [(i*13, (S+i*MS,)*12) for i in range(5)]
        b = [(j, g) for j, (_, g) in zip([0, 12, 24, 37, 50], a)]
        self.assertEqual(run.match(a, b, 0), ([(39, 37), (52, 50)], (5, 5, 2)))

    def test_cutoff(self):
        a = [i*S for i in range(13)]
        first = run.segment(a, a, 0, 0, 13*S, 0, False)
        future = [i*S for i in range(13, 26)]
        self.assertEqual(first[0], [(0, 0)])
        self.assertEqual(run.segment(a, a+future, 0, 0, 13*S, 0, False), first)

    def test_anchor_count_and_ties(self):
        data = [(i, j, 10) for i in range(3) for j in range(i+4)]
        self.assertEqual(run.anchors(data), {2: (2, 10), 3: (Fraction(5, 2), 10)})
        rows = [(1, 1, 10*MS, 10*MS), (1, 2, 100*MS, 100*MS)]
        self.assertEqual(run.summary(rows, 2), "55.000 100.000 100.000 1 2")
        self.assertEqual(run.gain(rows), 0)

    def test_hourly_threshold_and_sparse_band(self):
        rows = [(1, i, 10*MS, 100*MS) for i in range(9)]
        self.assertEqual(run.accuracy(rows, 2, 10), "?")
        rows.append((1, 10, 11*MS, 100*MS))
        self.assertEqual(run.accuracy(rows, 2, 10), "Y")
        self.assertEqual(run.accuracy(rows, 3, 10), "N")
        self.assertEqual(run.accuracy(rows, 3, 100), "Y")

    def test_outlier_and_extrapolation(self):
        training = []
        for i in range(6):
            for j in range(5):
                x = (i*1800+j)*S
                y = 500*S + x//100000 + (S if i == 2 else 0)
                training.append((i, x, y))
        points = run.anchors(training)
        x = 8*run.HOUR
        rate, rows = run.score(points, [(6, x, 500*S+x//100000)])
        self.assertEqual(rate, Fraction(1, 100000))
        self.assertEqual(rows[0][2], 0)
        self.assertEqual(rows[0][3], (x-points[6][0])/100000)


if __name__ == "__main__":
    unittest.main()
