"""Run with python -I experiments/test_paired_travel.py."""
from pathlib import Path
import runpy
import unittest

import numpy as np
from numpy.testing import assert_allclose, assert_array_equal

p = runpy.run_path(str(Path(__file__).with_name('paired_travel.py')))


class TravelTests(unittest.TestCase):
    def test_boundaries(self):
        w = p['windows']
        data = np.arange(251, dtype=float)
        self.assertIsNone(w(data, 248, 5))
        self.assertIsNone(w(data, 251, 5))
        data[250] = np.nan
        assert_array_equal(w(data, 249, 5).ravel(), np.arange(4.5, 250, 10))
        self.assertIsNone(w(data, 250, 5))
        data[0] = np.nan
        self.assertIsNone(w(data, 249, 5))

    def test_cancellation_direction_and_horizons(self):
        y = p['travel'](np.full((1, 5), 10.), np.array([[12, 9, 10, 10, 8]]))
        assert_array_equal(y.reshape(4, 5), [[2, 2, 3, 3, 3], [0, 3, 3, 3, 5],
                                            [2, 5, 6, 6, 8], [2, -1, 0, 0, -2]])

    def test_acceleration_and_earlier(self):
        w = np.arange(5.)[:, None]*np.arange(5.)
        rows = {'a': ('078c', np.arange(10.), w, w[:2])}
        _, _, _, m, h, j, k, y = p['inputs'](rows)
        assert_array_equal(j[0, 15:], [3, 6, 9, 12, 15])
        assert_allclose(k[0, 15:], [3.2, 6.6, 10.2, 14, 18])
        assert_array_equal(m[0], [1, 0, 1, 3, 2, 1, 2, 2, 0, 8])
        _, _, _, old, _, _, earlier_k, target = p['inputs'](rows, True)
        assert_array_equal(target, h)
        assert_array_equal(old[0, 3:6], [2, 1, 1])
        self.assertEqual(old[0, -1], 4)
        assert_allclose(earlier_k[0, -1], 13)

    def test_weighting_clipping_and_score(self):
        dates = np.array(list('abbc'))
        y = np.repeat(np.array([[3.], [1.], [1.], [-5.]]), 20, axis=1)
        j = np.ones_like(y)
        pred, mean, _ = p['fit'](dates, np.ones((4, 1)), j, y)
        assert_allclose(mean[0], -2)
        assert_allclose(pred[0, :15], 0)
        assert_allclose(pred[0, 15:], -1.4)
        assert_allclose(pred[3], 1.8)
        assert_allclose(p['balanced'](p['mae'](j, y), dates), 8/3)
        assert_allclose(p['relative'](np.array([1., 2.]), np.array([0., 4.])), [0, .5])

    def test_joint_rotation(self):
        tags = np.array(list('babab'))
        x = np.arange(50).reshape(5, 10)
        assert_array_equal(p['roll'](x, tags)[0], x[[4, 3, 0, 1, 2]])
        rng = np.random.default_rng(3505)
        out, offsets = p['roll'](x, tags, np.random.default_rng(3505))
        for tag in 'ab':
            idx = tags == tag
            step = rng.integers(idx.sum())
            self.assertEqual(offsets[tag], step)
            assert_array_equal(out[idx], np.roll(x[idx], step, axis=0))

    def test_verdict(self):
        decide = p['verdict']
        self.assertEqual(decide(False, .05, 1, [.01], [.02], [.03], .05), 'candidate')
        self.assertEqual(decide(False, .05, 1, [.01], [.05], [.03], .05), 'inconclusive')
        self.assertEqual(decide(False, .05, 1, [.05-1e-11], [], [], 1), 'retire')
        self.assertEqual(decide(True, .05, 1, [], [], [], 1), 'insufficient')


if __name__ == '__main__':
    unittest.main()
