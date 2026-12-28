"""Boundary cases for the one-second reference windows. No archive needed."""
from pathlib import Path
import sys
import unittest
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from direction import C3, Window, retained, typical, vectors, windows
from toy import evaluate, signal


def flat(t, angle=0., height=0.):
    return vectors(np.full(len(t), angle), np.full(len(t), height))


class Screens(unittest.TestCase):
    def test_close_to_last_raw_mark(self):
        t = np.array([0., .12, .21, .34])
        # Compare with the previous raw mark in the direction, even when dropped.
        self.assertEqual(list(retained(t, np.ones(4, bool))), [0, 3])
        self.assertEqual(list(retained(t, [True, False, True, True])), [0, 2, 3])

    def test_wait_at_left_edge(self):
        q = np.arange(8., 20.)
        self.assertEqual(typical(q, 20.), 1.)
        self.assertIsNone(typical(q[1:], 20.))  # first mark exactly four seconds late
        self.assertIsNone(typical(np.arange(8., 20., 1.5), 20.))  # seven gaps
        self.assertIsNone(typical(np.arange(5., 18.), 20.))  # last mark too early
        self.assertEqual(typical(np.arange(5., 19.), 20.), 1.)

    def test_wait_is_measured_from_start(self):
        q = np.arange(12., 20., .625)
        self.assertIsNone(typical(q, 20.))  # seven seconds unobserved at the left

    def test_regular(self):
        self.assertIsNone(typical(np.r_[6., 7.875 + np.arange(8)*1.5], 20.))
        self.assertEqual(typical(np.r_[6., 7.87 + np.arange(8)*1.5], 20.), 1.5)

    def test_angles(self):
        q = np.arange(5., 20.)
        def passes(angle=0., height=0.):
            return next(windows(q, flat(q, angle, height), 20., caller=True), None) is not None
        self.assertTrue(passes(75.))
        self.assertFalse(passes(75.1))
        self.assertFalse(passes(91., 45.))  # azimuth, despite 3D distance
        self.assertFalse(passes(0., -71.))
        self.assertTrue(passes(0., 69.))
        self.assertFalse(np.cos(np.radians(3.)) > C3)

    def test_edges_and_open_end(self):
        q = np.arange(4., 39.)
        w = next(windows(q, flat(q), 20.))
        self.assertEqual((w.t[0], w.t[-1]), (5., 37.))
        self.assertIsNone(w.gap('fixed'))
        for length, flag in [(3.99, None), (4., 5.)]:
            times = np.r_[np.arange(5., 26.), 25.+length+np.arange(8.)]
            self.assertEqual(next(windows(times, flat(times), 20.)).gap('fixed'), flag)
        for end, flag in [(25., 5.), (26., None)]:
            t = q[q <= end]
            self.assertEqual(next(windows(t, flat(t), 20.)).gap('fixed'), flag)

    def test_following_a_track(self):
        t = np.arange(5., 38.)
        u = flat(t)
        u[t >= 20] = flat(t[t >= 20], 3.)
        w = Window(t, u, np.array([1., 0., 0.]), 1., 20.)
        self.assertEqual(w.gap('fixed'), -1.)
        self.assertEqual(w.gap('moving'), -1.)
        self.assertIsNone(w.gap('all'))
        self.assertTrue(w.continuous())
        with self.assertRaises(ValueError):
            w.gap('other')

    def test_crossing(self):
        t, b = signal(450., .25)
        self.assertLess(np.diff(t).max(), .5)
        self.assertEqual(evaluate(t,b), [(1,1,1)]+3*[(1,0,1)])
        self.assertEqual(evaluate(t,b*0), 4*[(1,0,1)])


if __name__ == '__main__':
    unittest.main()
