"""Synthetic checks for the paired boundary panel."""
from pathlib import Path
import runpy
from types import SimpleNamespace
import unittest

import numpy as np

p = runpy.run_path(str(Path(__file__).with_name('paired_boundary.py')))
equal = np.testing.assert_array_equal


class Boundary(unittest.TestCase):
    def test_cutoffs(self):
        for end, tick in [('3.99999', 49), ('4', 50)]:
            self.assertEqual(p['ctx']['tick'](SimpleNamespace(end=p['D'](end))), tick)
        data = np.arange(251, dtype=float)
        data[250] = np.nan
        windows = p['windows']
        equal(windows(data, 249, 5).ravel(), np.arange(25)*10+4.5)
        self.assertIsNone(windows(data, 248, 5))
        self.assertIsNone(windows(data, 250, 5))
        self.assertIsNone(windows(data[:249], 249, 5))

    def test_strict_events(self):
        u = np.array([[0, 1, 2, 3, 4], [2]*5, [0, 4, 2, 0, 2]])
        v = np.tile([4, 0, 2, 5, -1], (3, 1))
        e = p['events'](u, v).reshape(3, 4, 5)
        equal(e[0], [[0,0,0,1,0], [0,0,0,0,1], [0,0,0,1,1], [0,1,0,0,1]])
        equal(e[1:, 3], 0)

    def test_projection(self):
        u = np.array([[0, 6, 2, 3, 4], [4, 1, 2, 3, 0]])
        v = p['projection'](u)
        equal(v, [[5,6,7,8,9], [-1,-2,-3,-4,-5]])
        equal(p['events'](u, v)[0, :5], [0,0,1,1,1])

    def test_weighted_forecast(self):
        dates = np.array([0, 1, 1, 2])
        z = np.array([[1.], [1.], [1.], [2.]])
        y = np.array([[0.], [0.], [0.], [1.]])
        h, j = np.zeros_like(y), np.zeros_like(y)
        h[0] = j[0] = 1
        pred, mean, _ = p['fit'](dates, z, h, j, y)
        self.assertEqual(mean[0, 0], .5)
        # Training residuals -.125 and .875, equal weight on each date.
        beta = .8*(-.125+2*.875)/(1+4)
        self.assertAlmostEqual(pred[0, 0], min(1, .875+beta))
        z[0] = -5
        self.assertEqual(p['fit'](dates, z, h, j, y)[0][0, 0], 0)
        z[0] = 1
        j[0] = 0
        self.assertAlmostEqual(p['fit'](dates, z, h, j, y)[0][0, 0], .375+beta)
        self.assertAlmostEqual(p['balanced'](y, dates)[0], 1/3)
        equal(p['brier'](np.full((4, 40), .25), np.tile(y, (1, 20))),
              np.tile([[.0625], [.0625], [.0625], [.5625]], (1, 40)))

    def test_joint_roll(self):
        x = np.arange(50).reshape(5, 10)
        tags = np.array(list('babab'))
        equal(p['roll'](x, tags)[0], x[[4,3,0,1,2]])
        out, steps = p['roll'](x, tags, np.random.default_rng(3501))
        rng = np.random.default_rng(3501)
        for tag, idx in [('a', [1,3]), ('b', [0,2,4])]:
            step = rng.integers(len(idx))
            self.assertEqual(steps[tag], step)
            equal(out[idx], x[np.roll(idx, step)])

    def test_verdict(self):
        decide = p['verdict']
        args = [.05, 1, [.01], [.02], [.03], .05]
        self.assertEqual(decide(False, *args), 'candidate')
        self.assertEqual(decide(True, *args), 'insufficient')
        self.assertEqual(decide(False, .05, 0, [], [], [], 1), 'insufficient')
        args[-1] = .051
        self.assertEqual(decide(False, *args), 'inconclusive')
        args[2] = [.05-1e-11]
        self.assertEqual(decide(False, *args), 'retire')


if __name__ == '__main__':
    unittest.main()
