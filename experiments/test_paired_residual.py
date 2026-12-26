"""Synthetic checks for the paired depth residual panel."""
from pathlib import Path
import runpy
import unittest

import numpy as np

r = runpy.run_path(str(Path(__file__).with_name('paired_residual.py')))


class Panel(unittest.TestCase):
    def test_boundaries(self):
        mark = r['q']['swing']['Mark']
        D = r['D']
        for start, expected in [('13.499999', 148), ('13.5', 149)]:
            b = mark(2, D(start), None, (D('.1'),)*4, 'B', '')
            self.assertEqual(r['ctx']['tick'](b), expected)
        windows = r['windows']
        data = np.arange(200.)
        self.assertIsNone(windows(data, 198, 4))
        self.assertIsNone(windows(data, 200, 4))
        full = windows(data, 199, 4)
        np.testing.assert_array_equal(full.ravel(), np.arange(4.5, 200, 10))
        data[150] = np.nan
        self.assertIsNone(windows(data, 199, 4))
        np.testing.assert_array_equal(windows(data, 149, 3), full[:3])

    def test_forecast(self):
        w = np.array([[[0, 1, 2, 3, 4], [5, 7, 9, 11, 13], [15, 17, 19, 21, 28]]])
        m, p, target = r['paths'](w)
        np.testing.assert_array_equal(m, [[1, 1, 2, 1]])
        np.testing.assert_array_equal(p, [[2, 4, 6, 8, 10]])
        np.testing.assert_array_equal(r['errors'](p[:, None], target), [[1]])

    def test_weights_and_clipping(self):
        dates = np.array([0, 0, 1, 1, 1, 1, 2, 2])
        x = np.array([0., 0., 2., 2., 2., 2., 100., -100.])[:, None]
        y = np.tile(x, (1, 5))
        pred, base, _ = r['fit'](dates, x, np.ones((8, 4)), y*0, y)
        np.testing.assert_allclose(base[-2:], 1)
        np.testing.assert_allclose(pred[-2:, 0, 0], [3.4, -1.4])
        np.testing.assert_allclose(r['balanced'](x, dates), [2/3])
        pred, base, constant = r['fit'](dates, x*0, np.ones((8, 4)), y*0, y)
        self.assertTrue(constant.all())
        np.testing.assert_array_equal(pred[:, 0], base)

    def test_joint_rotation(self):
        x = np.arange(25).reshape(5, 5)
        tags = np.array(list('babab'))
        np.testing.assert_array_equal(r['roll'](x, tags)[0], x[[4, 3, 0, 1, 2]])
        rng = np.random.default_rng(3488)
        expected = [rng.integers(2), rng.integers(3)]
        shifted, offsets = r['roll'](x, tags, np.random.default_rng(3488))
        self.assertEqual(list(offsets.values()), expected)
        for tag, n in offsets.items():
            idx = tags == tag
            np.testing.assert_array_equal(shifted[idx], np.roll(x[idx], n, axis=0))

    def test_leakage_and_recovery(self):
        self.assertAlmostEqual(r['planted'](), 3.6)

    def test_decisions(self):
        decide = r['verdict']
        args = [False, .05, 1, [.01, .02, .03], .04, .01, [.01], .05]
        self.assertEqual(decide(*args), 'candidate')
        for i, value, expected in [(0, True, 'insufficient'), (1, .03000000001, 'retire'),
                                   (4, .05, 'inconclusive'), (5, .06, 'inconclusive'),
                                   (6, [0], 'inconclusive'), (7, .052, 'inconclusive')]:
            changed = args.copy()
            changed[i] = value
            self.assertEqual(decide(*changed), expected)


if __name__ == '__main__':
    unittest.main()
