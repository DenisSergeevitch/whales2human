"""Synthetic tests for the window-codas replay."""
from decimal import Decimal as D
from pathlib import Path
import runpy
import unittest

import numpy as np

api = runpy.run_path(str(Path(__file__).with_name('run.py')))


class TestWindows(unittest.TestCase):
    def test_current_and_open_endpoints(self):
        rows = [(2, D('0'), D('10')), (3, D('0.9'), D('0.2')),
                (4, D('5.1'), D('1'))]
        self.assertEqual(api['marked'](rows, 2, 11), [False] * 4 + [True])
        rows.append((5, D('0.9'), D('0.20000000000000001')))
        self.assertEqual(api['marked'](rows, 2, 11), [True] * 5)

    def test_date_weights_and_horizon_specific_pooling(self):
        scores = np.array([1., 3., 8., 10., 20.])[:, None, None, None]
        scores = np.broadcast_to(scores, (5, 2, 2, 2)).copy()
        scores[:, 1] *= 2
        scores[..., 1] *= -1
        mask = np.array([[0, 0], [0, 1], [1, 1], [0, 0], [1, 1]], dtype=bool)
        counts, daily, pooled = api['summarize'](scores, mask, {'a': [0, 1, 2], 'b': [3, 4]})
        np.testing.assert_array_equal(counts[0], [[2, 1], [1, 2]])
        np.testing.assert_allclose(daily.mean(0)[0, :, :, 0], [[6, 14], [5.5, 12.75]])
        np.testing.assert_allclose(pooled[:, :, 1], [[-9.5, -9.5], [-19, -19]])
        with self.assertRaises(ValueError):
            api['summarize'](scores, mask, {'a': [0, 1], 'b': [2, 3, 4]})

    def test_parent_mismatch(self):
        row = dict(global_id='6', support='True', motion='1', borrowed='2')
        args = ([6], [True], np.array([1., 2.]), 1e-10)
        api['verify']([row], *args)
        for key in row:
            with self.subTest(key=key), self.assertRaises((ValueError, AssertionError)):
                api['verify']([{**row, key: '0'}], *args)


if __name__ == '__main__':
    unittest.main()
