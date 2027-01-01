"""Synthetic contrasts, boundaries and isolation. No external data."""
from dataclasses import replace
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import forecasts, grouped, pairs
from clockdata import Tick, context, features


class Tests(unittest.TestCase):
    def test_order(self):
        a = Tick('Xa', 3100, (0,)*16, 1, True, False)
        b = Tick('Xa', 3400, (0,)*14+(1, 0), 0, True, False)
        p = np.array([[.4, .4, .4, .4], [.5, .3, .4, .5]])
        np.testing.assert_equal(grouped(pairs([a,b], p, 'main'))['X'], [0, 1, .5, 0])
        p[0] = .7
        np.testing.assert_equal(grouped(pairs([a,b], p, 'main'))['X'], [1, 1, 1, 1])
        for c in (replace(b, i=3300), replace(b, tag='Xb'),
                  replace(b, x=a.x), replace(b, side=1)):
            self.assertFalse(grouped(pairs([a,c], p, 'main')))

    def test_cutoff(self):
        marks = [(10, 11, 1, 1), (319, 320, 2, 0)]
        self.assertTrue(context(marks, 320)[0][-2])
        self.assertEqual(context(marks, 320), context(marks+[(319, 320.01, 3, 1)], 320))
        z = np.full(3501, 20.)
        a = np.zeros((3501, 3))
        before = features(z, a, 3200)
        z[3201:], a[3201:] = 18, 42
        self.assertEqual(before, features(z, a, 3200))

    def test_mask(self):
        rows = [Tick(t+'a', i, (0,)*14+(i, 0), i, True, False)
                for t in 'XYZ' for i in (0, 1)]
        p = forecasts(rows)
        self.assertGreater(p[1, 1], p[0, 1])
        self.assertEqual(p[1, 3], p[0, 1])
        rows[1] = replace(rows[1], side=0)
        np.testing.assert_equal(p[:2], forecasts(rows)[:2])


if __name__ == '__main__':
    unittest.main()
