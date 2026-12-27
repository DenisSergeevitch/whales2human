"""Run with python -I experiments/test_paired_departures.py."""
from pathlib import Path
import runpy
import unittest

import numpy as np

p = runpy.run_path(str(Path(__file__).with_name('paired_departures.py')))


class Tests(unittest.TestCase):
    def test_boundaries(self):
        data = np.arange(251, dtype=float)
        win = p['windows']
        self.assertIsNone(win(data, 248, 5))
        self.assertIsNone(win(data, 251, 5))
        data[250] = np.nan
        self.assertEqual(win(data, 249, 5)[-1, -1], 244.5)
        self.assertIsNone(win(data, 250, 5))
        data[0] = np.nan
        self.assertIsNone(win(data, 249, 5))
        mark = p['q']['swing']['Mark']
        for start, tick in [('1.59999', 29), ('1.6', 30)]:
            m = mark(1, p['D'](start), None, (p['D']('.1'),)*4, 'B', '')
            self.assertEqual(p['ctx']['tick'](m), tick)

    def test_departures(self):
        u = np.arange(5)[None, :]
        v = np.array([[2, 10, 7, 6, 10]])
        a = p['departures'](u, v)[0]
        np.testing.assert_equal(a[:10], [4,4,2,2,4,3,0,0,1,0])
        self.assertAlmostEqual(a[10], np.sqrt(12.5))
        self.assertEqual(a[-1], 2)

    def test_weighting_and_forecast(self):
        dates = np.array(list('abbc'))
        y = np.array([[2.], [4.], [8.], [0.]])
        self.assertEqual(p['balanced'](y, dates)[0], 8/3)
        z = np.array([[1.], [1.], [1.], [-10.]])
        pred, mean, _ = p['fit'](dates, z, y*0, y)
        self.assertEqual(mean[-1, 0], 4)
        self.assertEqual(pred[-1, 0], 0)
        z[-1] = 1
        pred, _, _ = p['fit'](dates, z, y*0, y)
        self.assertAlmostEqual(pred[-1, 0], 3.6)
        self.assertAlmostEqual(abs(y[-1, 0]-2)-abs(pred[-1, 0]), -1.6)
        self.assertTrue(p['fit'](dates, z*0, y, y)[2].all())
        np.testing.assert_equal(p['relative'](np.array([1., 1.]), np.array([2., 0.])), [.5, 0])

    def test_joint(self):
        x = np.arange(10).reshape(5, 2)
        tags = np.array(list('babaa'))
        shifted, _ = p['roll'](x, tags)
        np.testing.assert_equal(shifted, x[[2,4,0,1,3]])
        rotated, steps = p['roll'](x, tags, np.random.default_rng(3497))
        for tag, ids in p['groups'](tags).items():
            np.testing.assert_equal(rotated[ids], x[np.roll(ids, steps[tag])])

    def test_verdict(self):
        decide = p['verdict']
        args = [False, .05, 1., [.01], [.02], [.03], .05]
        self.assertEqual(decide(*args), 'candidate')
        for i, value, expected in [(0, True, 'insufficient'), (2, 0., 'insufficient'),
                                   (3, [.05-1e-11], 'retire'), (4, [.05], 'inconclusive'),
                                   (5, [0], 'inconclusive'), (6, .051, 'inconclusive')]:
            other = args.copy()
            other[i] = value
            self.assertEqual(decide(*other), expected)


if __name__ == '__main__':
    unittest.main()
