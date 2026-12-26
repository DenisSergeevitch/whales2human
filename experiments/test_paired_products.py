"""Synthetic checks for paired_products.py, runnable with python3 -I."""
from pathlib import Path
import runpy
from types import SimpleNamespace
import unittest

import numpy as np

p = runpy.run_path(str(Path(__file__).with_name('paired_products.py')))


class Products(unittest.TestCase):
    def test_boundaries(self):
        for end, expected in [('13.999', 149), ('14.000', 150)]:
            mark = SimpleNamespace(end=p['D'](end))
            self.assertEqual(p['ctx']['tick'](mark), expected)
        data = np.arange(201.)
        window = p['windows']
        self.assertIsNone(window(data, 198, 4))
        self.assertIsNone(window(data, 201, 4))
        data[200] = np.nan
        w = window(data, 199, 4)
        np.testing.assert_array_equal(w[:3], window(data[:150], 149, 3))
        self.assertEqual(w[-1, -1], 194.5)
        self.assertIsNone(window(data, 200, 4))

    def test_paths_and_score(self):
        j = np.arange(1, 6)
        m, forecast, target = p['paths'](np.array([[j, -2*j, -10-j]]))
        np.testing.assert_array_equal(m, [[1, -1, -2, -3]])
        np.testing.assert_array_equal(forecast, [-2*j])
        np.testing.assert_array_equal(target, [-j])
        self.assertEqual(p['errors'](forecast[:, None], target).item(), 3)
        np.testing.assert_allclose(p['features']([1, 2, 4, 3]),
                                   [np.log(10), np.log(2), np.log(.75), np.log(1.5), .3])

    def test_date_weights_and_controls(self):
        dates = np.array([0, 0, 1, 2])
        x = np.array([[1.], [1.], [3.], [4.]])
        m = np.ones_like(x)
        y = np.repeat([[2.], [2.], [4.], [100.]], 5, axis=1)
        self.assertEqual(p['balanced'](y, dates)[0], 106/3)

        def held(**opts):
            return p['fit'](dates, x, m, y*0, y, **opts)[0][-1, 0]

        np.testing.assert_allclose(held(), .8*4*7/5)
        np.testing.assert_allclose(held(centered=True), .8*2)
        np.testing.assert_allclose(held(intercept=True), 3+.8*2)
        pred, insufficient = p['fit'](dates, x, m*0, y*0, y)
        self.assertTrue(insufficient.all())
        self.assertFalse(pred.any())

    def test_joint_rotation(self):
        x = np.arange(30).reshape(6, 5)
        tags = np.array(list('bababa'))
        shifted, _ = p['roll'](x, tags)
        np.testing.assert_array_equal(shifted, x[[4, 5, 0, 1, 2, 3]])
        rotated, steps = p['roll'](x, tags, np.random.default_rng(3492))
        rng = np.random.default_rng(3492)
        for tag in 'ab':
            step = rng.integers(3)
            self.assertEqual(steps[tag], step)
            idx = tags == tag
            np.testing.assert_array_equal(rotated[idx], np.roll(x[idx], step, axis=0))

    def test_verdict(self):
        decide = p['verdict']
        self.assertEqual(decide(True, 0, 1, [0], [0], [0], 1), 'insufficient')
        self.assertEqual(decide(False, .05, 1, [.05-1e-11], [0], [1], .05), 'retire')
        self.assertEqual(decide(False, .05, 1, [0], [.05], [1], .05), 'inconclusive')
        self.assertEqual(decide(False, .05, 1, [0], [0], [1], .05), 'candidate')


if __name__ == '__main__':
    unittest.main()
