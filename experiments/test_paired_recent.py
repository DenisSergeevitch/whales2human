"""Synthetic checks for paired_recent.py."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import runpy
import unittest

import numpy as np

r = runpy.run_path(str(Path(__file__).with_name('paired_recent.py')))
D = r['D']
Mark = r['q']['swing']['Mark']


def mark(i, s):
    return Mark(i, D(s), None, (D('.1'),)*4, 'B' if i % 2 else 'A', '')


class Recent(unittest.TestCase):
    def setUp(self):
        output = redirect_stdout(StringIO())
        output.__enter__()
        self.addCleanup(output.__exit__, None, None, None)
        self.p = np.arange(500, dtype=float)**2
        self.pairs = [(mark(2, 22), mark(3, 20)), (mark(4, 27), mark(5, 25))]

    def test_ticks(self):
        a, b = r['freeze'](self.p, self.p, self.pairs[::-1])
        self.assertEqual((a['ja'], a['jb'], a['t']), (211, 191, 214))
        self.assertEqual(a['previous_lines'], (4, 5))
        self.assertEqual(b['prior'], (2, 3))
        self.assertEqual(a['history'], dict(a=80*186.5, b=80*166.5, c=80*189.5,
                                           pre_a=80*113.5, pre_c=80*116.5))
        marks = [mark(i, s) for i, s in enumerate([21.4, 21.41, 26.4, 26.41])]
        errors, later = r['score'](a, self.p, marks, False)
        self.assertEqual(later, [1, 2])
        self.assertEqual((errors['c'], errors['pre_c']), (4000, 4000))
        shifted = r['freeze'](self.p, self.p, self.pairs, dt=5, dj=-5)[0]
        self.assertEqual(shifted['history']['pre_a'], 80*98.5)

    def test_missing(self):
        self.p[215] = np.nan
        # First target and second b both overlap this hole.
        self.assertFalse(r['freeze'](self.p, self.p, self.pairs))
        self.p[215] = 0
        self.p[89] = np.nan
        only, = r['freeze'](self.p, self.p, self.pairs)
        self.assertTrue(only['short'])
        self.assertEqual(only['previous_lines'], only['lines'])

    def test_step(self):
        p = r['forecasts'](1, .17, .2, -1, 0, 0, True, .05)
        self.assertEqual((p['step'], p['short_only'], p['other_only']), (.25, .25, .2))
        self.assertEqual((p['own'], p['pre_step']), (.17, -.05))
        self.assertAlmostEqual(p['zero'], .15)

    def test_dates(self):
        x = dict(c=4, step=1, pre_c=1, pre_step=1)
        _, overall = r['report']({1: [x]*4, 2: [x, dict(x, step=5)]})
        self.assertEqual(overall['step'], 2)

    def test_verdict(self):
        x = dict(c=20, step=19, zero=20, own=20, rotated=21, stale_step=20,
                 pre_c=10, pre_step=10)
        decide = r['verdict']
        n = [5]*3
        self.assertEqual(decide([4, 5, 5], x, [x]), 'insufficient')
        self.assertEqual(decide(n, x, [x]), 'candidate')
        for k in ('zero', 'own', 'c'):
            self.assertEqual(decide(n, dict(x, **{k: 19}), [x]), 'retire')
        for change in (dict(rotated=19), dict(stale_step=19), dict(pre_step=9), dict(step=19.1)):
            self.assertEqual(decide(n, dict(x, **change), [x]), 'inconclusive')
        self.assertEqual(decide(n, x, [x, dict(x, step=20)]), 'inconclusive')


if __name__ == '__main__':
    unittest.main()
