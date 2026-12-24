"""Synthetic tests. No recordings or network required."""
import contextlib
import io
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent.resolve()))
import score as s


class TestSearch(unittest.TestCase):
    def test_windows_and_copies(self):
        x = np.arange(5)*s.NS//2
        self.assertTrue(s.copies(x, x+5*s.NS//2))
        self.assertTrue(s.copies(x, x+[0, 0, 0, 0, 2_000_000]))
        self.assertFalse(s.copies(x, x+[0, 0, 0, 0, 2_000_001]))
        self.assertFalse(s.copies(x, x[:4]))
        self.assertEqual(s.regular(np.array([0, 1, 7, 14])*s.NS//4).tolist(), [.25, 1.5])
        self.assertEqual(s.Tag(None, None, x, None, None).window(2*s.NS, 1), slice(3, 5))

    def test_sustained_crossing(self):
        p = np.ones(1901)
        p[1:100] = 30
        p[100] = 20
        p[1800:] = 30
        self.assertEqual(s.departure(p, 0), 1800)
        p[1900] = 20
        self.assertEqual(s.departure(p, 0), 0)

    def test_prefix(self):
        times = np.arange(5800, 5951, 5)*100_000_000
        a = s.Tag(np.full(8000, 50.), np.zeros(8000), times,
                  np.arange(len(times)), np.full(len(times), 50.))
        b = s.Tag(np.ones(8000), np.zeros(8000), np.array([], dtype=int), None, None)

        def sample():
            with contextlib.redirect_stdout(io.StringIO()):
                return s.opportunities({"x": a, "y": b}, ("x", "y", 0))

        before, = sample()
        b.p[6001:] = 40
        a.pitch[5951:] = -30
        after, = sample()
        self.assertEqual(before.features, after.features)
        self.assertEqual(before.median, .5)
        self.assertEqual((before.crossing, after.crossing), (0, 6001))
        b.pitch[5741:5751] = -6
        self.assertFalse(sample())
        b.pitch[:] = 0
        b.t = a.t.copy()
        self.assertFalse(sample())

    def test_folds(self):
        cases = [s.Case(a, b, 600, 2, 10, 8, .4, (0.,)*11, 0., 0)
                 for u, v, _ in s.DEV + [s.APRIL] for a, b in [(u, v), (v, u)]]
        w = s.weights(cases, [0, 8], False)
        self.assertEqual(w[0].tolist(), [0, 0]+[1]*6+[0, 0])
        self.assertEqual(w[1].tolist(), [1]*8+[0, 0])
        blocked = s.weights(cases, [4, 8], False, block=True)
        self.assertEqual(blocked[0].tolist(), [1]*4+[0]*6)
        self.assertEqual(blocked[1].tolist(), [0]*2+[1]*6+[0]*2)
        f = s.update(.25, .3, np.array([1, 0]))
        self.assertAlmostEqual((f[0]/(1-f[0])) / (f[1]/(1-f[1])), 2.)


if __name__ == "__main__":
    unittest.main()
