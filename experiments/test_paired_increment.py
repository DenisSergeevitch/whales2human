"""Synthetic checks for paired_increment.py."""
from contextlib import redirect_stdout
from fractions import Fraction
from pathlib import Path
from types import SimpleNamespace
import runpy
import unittest

import numpy as np

p = runpy.run_path(str(Path(__file__).with_name('paired_increment.py')))
Case, D = p['Case'], p['D']


class Increment(unittest.TestCase):
    def test_timing(self):
        def mark(i, t):
            return SimpleNamespace(start=D(t), end=D(t)+D('.49'), line=i,
                                   gaps=(1, 1, 1, 1))
        a, b, c = [mark(i, t) for i, t in enumerate((20, 30, 40.1))]
        with redirect_stdout(None):
            cases = list(p['cohort']('B', [(m, m) for m in (c, a, b)], np.arange(600.)))
        self.assertEqual(cases, [Case(1, 314, False, False, 40, 40, 40)])
        self.assertEqual(p['later_lines']([mark(i, t) for i, t in
                         enumerate((31.4, 31.401, 36.4, 36.401))], 314), [1, 2])
        self.assertEqual(p['proximity']((a, b), (b, b), 10), 'overlap')

    def test_windows(self):
        depth = np.arange(201.)**2
        window = p['window']
        self.assertEqual(window(depth, 149), 144.5**2-104.5**2)
        depth[150] = np.nan
        self.assertEqual(window(depth, 149), window(depth[:150], 149))
        self.assertIsNone(window(depth, 199))
        self.assertIsNotNone(window(depth, 200))

    def test_orders(self):
        x = Case(1, 100, True, False, -1, -1, 0)
        y = Case(2, 150, False, True, -1.1, -1, -1)
        with redirect_stdout(None):
            pairs = dict(p['comparisons']('tag', [x, y]))
            self.assertFalse(dict(p['comparisons']('tag', [x, y], 51)))
            scores, changed = dict(p['score'](pairs, D('.1')))['tag', 1, 2]
        self.assertTrue(changed)
        self.assertEqual(scores, (.5, 0, 0, 0, 1))
        self.assertEqual(p['accuracy'](-1, 0), .5)

    def test_weighting(self):
        rows = {(tag, i, 9): ((Fraction(i == 0), Fraction(0)), True)
                for i, tag in enumerate(('078a', '090a', '090b', '090b'))}
        with redirect_stdout(None):
            overall, _ = p['report'](rows, ['078a', '090a', '090b'])
            drops = list(p['deletions'](rows))
        self.assertEqual(overall, (.5, 0))
        self.assertEqual(drops, [0, .5, .5, .5, None])

    def test_verdict(self):
        rows = {(tag, i, j): ((), i == 0) for tag in ('078a', '090b')
                for i in range(2) for j in range(2, 7)}
        scores = (Fraction(52, 100), Fraction(1, 2), .45, .51, .49)
        dates = dict.fromkeys(('078', '090'), scores)
        def decide(s=scores, groups=dates, drops=(.01,)):
            return p['verdict'](rows, s, dates, [(scores, groups)], drops)
        self.assertEqual(decide(), 'candidate')
        self.assertEqual(decide(groups={}), 'inconclusive')
        self.assertEqual(decide(drops=[0]), 'inconclusive')
        self.assertEqual(decide((.52, .5, .52, .51, .49)), 'retire')
        self.assertEqual(decide((.5, .5, .48, .49, .49)), 'retire')
        for k in rows:
            rows[k] = ((), False)
        self.assertEqual(decide(), 'insufficient')
        for k in rows:
            rows[k] = ((), True)
        rows.popitem()
        self.assertEqual(decide(), 'insufficient')


if __name__ == '__main__':
    unittest.main()
