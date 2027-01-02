"""Offline checks for the gap square and reversal table guard."""
from pathlib import Path
import runpy
import unittest

import numpy as np

runner = runpy.run_path(str(Path(__file__).with_name('run.py')))


def features(gaps):
    a, b, c, d = gaps
    total = sum(gaps)
    return [np.log(total), np.log(b/a), np.log(c/b), np.log(d/c),
            np.log((b+c)/(a+d)), np.log((c+d)/(a+b)), np.log((a+c)/(b+d)),
            np.ptp(gaps)/total, np.abs(np.diff(gaps)).sum()/total,
            (abs(a-d)+abs(b-c))/total]


class Halves(unittest.TestCase):
    def test_permutations(self):
        runner['check_permutations'](features)

    def test_fixed_history(self):
        raw = np.array([[1., 2., 4., 9.], [3., 1., 5., 2.]])
        current = np.array(list(map(features, raw)))
        history = current * np.array([[.5], [.25]])
        data = {9: current, 10: current, 16: [5, 10]}
        variants = {'near': current[::-1] - history}
        rev = dict(CALLS=('authentic', 'near'),
                   reverse=lambda x: x[:, [0, 3, 2, 1, 4, 5, 6, 7, 8, 9]]
                   * [1, -1, -1, -1, 1, -1, -1, 1, 1, 1])
        runner['add_variants'](data, variants, features, rev)
        for key, calls in [('authentic', raw), ('near', raw[::-1])]:
            for name, indices in runner['PERMS'].items():
                expected = np.array(list(map(features, calls[:, indices]))) - history
                np.testing.assert_allclose(variants[name+'_'+key], expected, atol=1e-12, rtol=0)
        np.testing.assert_array_equal(variants['near'], current[::-1]-history)

    def test_signed_paths(self):
        average, first, second = runner['effects'](3, 8, -1, 11)
        self.assertEqual(first, (5, 3))
        self.assertEqual(second, (12, -4))
        self.assertEqual(average, (8.5, -.5))

    def test_parent_checks(self):
        row = dict(global_id='6', support='True', actual='7', borrowed='2',
                   omit_actual='1', omit_borrowed='3')
        args = ([6], [True], np.array([[3], [-3]]), np.array([[2], [1]]))
        runner['verify']([row], *args)
        for key in row:
            with self.subTest(key=key), self.assertRaises((ValueError, AssertionError)):
                runner['verify']([{**row, key: '99'}], *args)


if __name__ == '__main__':
    unittest.main()
