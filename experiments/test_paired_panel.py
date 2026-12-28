"""Synthetic checks for paired-panel-plan.md."""
from pathlib import Path
import runpy
import unittest

import numpy as np

p = runpy.run_path(str(Path(__file__).with_name('paired_panel.py')))


class Panel(unittest.TestCase):
    def test_boundaries(self):
        x = np.arange(200, dtype=float)
        window = p['windows']
        self.assertIsNone(window(x, 148))
        self.assertIsNone(window(x, 150))
        w = window(x, 149)
        np.testing.assert_equal(w.ravel(), np.arange(4.5, 200, 10))
        x[150] = np.nan
        self.assertIsNone(window(x, 149))
        np.testing.assert_equal(window(x, 149, future=False), w[:3])

    def test_spacing_and_ties(self):
        mark = p['q']['swing']['Mark']
        D = p['D']
        calls = {tag: [] for tag in p['ctx']['INTERVALS']}
        for line, t in [(9, 150), (8, 150), (10, 199), (11, 200)]:
            gaps = (D(line)/100,)*4
            start = D(t)/10-1-sum(gaps)
            calls['078c'].append(mark(line, start, None, gaps, 'B', ''))
            calls['078a'].append(mark(line+10, start+D('2466.838'), None, gaps, 'A', ''))
        calls['078c'].append(mark(99, D(0), None, (), 'A', ''))
        rows = p['cohort'](calls, {'078c': np.zeros(251)})
        self.assertEqual([r['id'] for r in rows], [8, 11])
        self.assertFalse(any(rows[0]['flags']))
        self.assertEqual(p['flags']((1, 4, 2, 3)), (True,)*4)

    def test_forecast(self):
        h = np.array([np.arange(5), -np.arange(5), np.zeros(5)])
        v, base, delta = p['forecast'](h, .1)
        np.testing.assert_equal(v, [1, -1, 0])
        np.testing.assert_equal(base[1, 0], [-1, -2, -3, -4, -5])
        np.testing.assert_equal(delta[2], 0)
        np.testing.assert_equal(delta[1, 8], [.05, .1, .05, 0, 0])
        self.assertAlmostEqual(p['mae'](base+delta, base)[0, 0], .06)
        p['plant'](base, delta, np.ones((3, 20), bool), np.array([1, 1, 2]))

    def test_joint(self):
        x = np.arange(20).reshape(5, 4)
        tags = p['groups'](np.array(list('babab')))
        np.testing.assert_equal(p['rotate'](x, tags, [1, 2]), x[[2, 3, 4, 1, 0]])

    def test_weights(self):
        self.assertEqual(p['balanced'](np.array([1, 3, 6]), np.array([1, 1, 2])), 4)

    def test_decisions(self):
        controls = dict(always=0, opposite=0, motion=0, shifted=0, earlier=0)
        args = [[[5, 5]]*3, .01, .05, controls, [.001], .05]
        self.assertEqual(p['verdict'](*args), 'candidate')
        args[-1] = .051
        self.assertEqual(p['verdict'](*args), 'inconclusive')
        controls['motion'] = .01-1e-11
        self.assertEqual(p['verdict'](*args), 'retire')
        args[0] = [[3, 5]]*3
        self.assertEqual(p['verdict'](*args), 'insufficient')


if __name__ == '__main__':
    unittest.main()
