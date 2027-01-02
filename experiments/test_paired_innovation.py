"""Synthetic checks for the paired innovation replay."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import runpy
import unittest
from unittest.mock import patch

import numpy as np

p = runpy.run_path(str(Path(__file__).with_name('paired_innovation.py')))
D = p['D']


def pair(line, a, b, gap='.25'):
    mark = p['q']['swing']['Mark']
    return tuple(mark(line+i, D(start), None, (D(gap),)*4, role, '')
                 for i, (start, role) in enumerate(((a, 'A'), (b, 'B'))))


class Replay(unittest.TestCase):
    def test_clocks(self):
        a, b = pair(100, 101, 201)
        choose = p['reference']
        for row in [pair(1, 40, 200), pair(2, 100, 140)]:
            self.assertEqual(choose(a, b, [row], 60), row)
            self.assertIsNone(choose(a, b, [row], 30))
        for row in [pair(1, '39.999', 200), pair(2, 100, '139.999'),
                    pair(3, '100.001', 200), pair(4, 100, '200.001')]:
            self.assertIsNone(choose(a, b, [row], 60))
        winner = pair(6, 70, 180)
        pool = [pair(8, 100, 180), pair(4, 100, 179), winner]
        self.assertEqual(choose(a, b, pool, 30), winner)

    def test_pool(self):
        # First lacks coverage, third loses spacing but supplies fourth.
        links = [pair(i, t, t) for i, t in enumerate([5, 30, 32, 35])]
        calls = dict(zip(('078a', '078c'), zip(*links)))
        data = {k: np.arange(500.) for k in calls}
        out = StringIO()
        with patch.dict(p['q'], PAIRS=[('078a', '078c', 0)], links=lambda *args: links):
            with redirect_stdout(out):
                rows = p['cohort'](calls, data, 'test')
        self.assertEqual(len(rows), 2)
        self.assertIn('"reference_key":"078a:2/078c:3"', out.getvalue())
        self.assertEqual(p['windows'](data['078a'], 49, 1)[0, 0], 4.5)
        self.assertIsNone(p['windows'](data['078a'], 48, 1))

    def test_projection_and_score(self):
        n = np.arange(5.)[None]
        np.testing.assert_allclose(p['projection'](n, n*0), [[5.2, 6.6, 8.2, 10, 12]])
        y = p['travel'](n, np.array([[2, 5, 4, 4, 6]]))
        np.testing.assert_array_equal(y[:, 4::5], [[5, 3, 8, 2]])
        dates = np.array(list('abbc'))
        target = np.repeat(np.array([0., 2., 2., -4.])[:, None], 20, 1)
        z = np.ones((4, 1))
        def forecast():
            return p['fit'](dates, z, np.zeros_like(target), target)
        pred, mean, _ = forecast()
        self.assertEqual(mean[0, 0], -1)
        self.assertEqual(pred[0, 14], 0)
        self.assertAlmostEqual(pred[0, 15], -.8)
        target[0] += 1000
        np.testing.assert_array_equal(pred[0], forecast()[0][0])
        self.assertAlmostEqual(p['balanced'](target[:, 0], dates), 998/3)

    def test_joint_shift(self):
        x = np.arange(12).reshape(6, 2)
        tags = np.array(list('bababa'))
        np.testing.assert_array_equal(p['roll'](x, tags)[0], x[[4, 5, 0, 1, 2, 3]])
        shifted, offsets = p['roll'](x, tags, np.random.default_rng(3520))
        for tag, idx in p['groups'](tags).items():
            np.testing.assert_array_equal(shifted[idx], np.roll(x[idx], offsets[tag], axis=0))

    def test_verdict(self):
        decide = p['verdict']
        self.assertEqual(decide(True, .1, 1, [0], [0], [1], .01), 'insufficient')
        self.assertEqual(decide(False, .1, 1, [.1], [0], [1], .01), 'retire')
        self.assertEqual(decide(False, .1, 1, [0], [.1], [1], .01), 'inconclusive')
        self.assertEqual(decide(False, .05, 1, [0], [0], [1], .05), 'candidate')


if __name__ == '__main__':
    unittest.main()
