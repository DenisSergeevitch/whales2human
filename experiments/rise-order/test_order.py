"""Isolated checks for the net-rise order diagnostic."""
from pathlib import Path
import runpy
import unittest

import numpy as np

api = runpy.run_path(str(Path(__file__).with_name('run.py')))


def features(gaps):
    a, b, c, d = gaps
    total = sum(gaps)
    return np.array([np.log(total), np.log(b/a), np.log(c/b), np.log(d/c),
                     np.log((b+c)/(a+d)), np.log((c+d)/(a+b)), np.log((a+c)/(b+d)),
                     np.ptp(gaps)/total, abs(np.diff(gaps)).sum()/total,
                     (abs(a-d)+abs(b-c))/total])


class OrderTests(unittest.TestCase):
    def test_current_only(self):
        calls = [(1, 4, 3, 7), (2, 5, 1, 4), (3, 3, 7, 2)]
        previous = features((5, 2, 1, 3))[None, :]
        data = {9: features(calls[0])[None, :], 10: previous, 16: [5]}
        history = previous / 2
        variants = dict(near=features(calls[1])-history, far=features(calls[2])-history)
        original = {k: v.copy() for k, v in variants.items()}
        api['add_reversals'](data, variants)
        for key, gaps in zip(('authentic', 'near', 'far'), calls):
            np.testing.assert_allclose(variants['rev_'+key], features(gaps[::-1])-history,
                                       atol=1e-14, rtol=0)
        for key in original:
            np.testing.assert_array_equal(variants[key], original[key])

    def test_loss_before_donor_average(self):
        paths = dict(authentic=3, rev_authentic=0, near=0, far=6, rev_near=2, rev_far=4)
        self.assertEqual(api['gains'](paths, 3), (3, -2))

    def test_joint_rule(self):
        row = dict(actual=2, borrowed=1, omit_actual=1, omit_borrowed=-1, support=True)
        self.assertTrue(api['passes'](row))
        for change in [dict(support=False), dict(omit_borrowed=1), dict(borrowed=3),
                       dict(omit_actual=1e-10), dict(actual=-1, borrowed=-2)]:
            self.assertFalse(api['passes'](row | change))

    def test_parent_checks(self):
        row = dict(motion=1, borrowed=2, omit_motion=3, omit_borrowed=4, support='True')
        records = [dict(row, global_id=i) for i in range(500)]
        args = (range(500), [True]*500, np.repeat([[1], [3]], 500, axis=1),
                np.repeat([[2], [4]], 500, axis=1))
        api['verify'](records, *args)
        for key in row:
            records[-1][key] = '0'
            with self.assertRaises((ValueError, AssertionError)):
                api['verify'](records, *args)
            records[-1][key] = row[key]


if __name__ == '__main__':
    unittest.main()
