"""Small synthetic checks. Run python3 -IB experiments/test_other_count.py."""
from decimal import Decimal
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import other_count as oc


def mark(i, role, start, duration='0.5'):
    return oc.Mark(i, role, Decimal(start), (Decimal(duration),))


def turns(seq, disputed=(), window=10):
    return oc.extract([('sw106a001', seq, set(disputed))], window)[0]


class Checks(unittest.TestCase):
    def setUp(self):
        self.p = mark(2, 1, 21)
        self.a = mark(3, 2, 30)
        self.b = mark(4, 1, 31)

    def test_windows_and_overlap(self):
        self.assertEqual(len(turns([self.p, self.a, self.b])), 1)
        self.assertFalse(turns([mark(2, 1, 20), self.a, self.b]))
        row = turns([mark(2, 1, 1), self.a, self.b], window=30)[0]
        self.assertEqual(row['p_lag'], 30.)
        self.assertFalse(turns([self.p, mark(3, 2, 30, 1), self.b]))
        row = turns([mark(2, 1, 21, '9.9'), self.a, self.b])[0]
        self.assertTrue(row['margin'] and row['adjacent'] and row['two_roles'])
        self.assertFalse(row['separate'])

    def test_no_skipping(self):
        self.assertFalse(turns([self.p, mark(5, 1, 24), self.a, self.b], {5}))
        self.assertFalse(turns([self.p, self.a, mark(5, 3, '30.9'), self.b]))
        self.assertFalse(turns([self.p, self.a, mark(5, 3, 30), self.b]))
        self.assertFalse(turns([self.p, self.a, self.b], {4}))

    def test_older_role_and_activity(self):
        seq = [mark(1, 2, 0), self.p, self.a, self.b]
        row = turns(seq)[0]
        self.assertEqual((row['d'], row['activity']), (1, 2))
        for earlier in ([mark(5, 2, 29, 1)], [mark(5, 2, 28), mark(6, 3, 28)]):
            row = turns(seq[:2] + earlier + seq[2:])[-1]
            self.assertIsNone(row['d'])
            self.assertFalse(row['adjacent'])

    def test_standardization_and_ridge(self):
        # Each training date gets weight 2. Standardized x takes values -1, 1.
        low = dict(day='a', p_count=5, b_count=5, x=10)
        high = dict(day='b', p_count=5, b_count=7, x=30)
        pred, coeff = oc.fit([low]*3+[high], [low, high], ['x', 'p_count'])
        self.assertAlmostEqual(coeff['x'], (4/14)/10)
        self.assertAlmostEqual(coeff['p_count'], 0.)
        np.testing.assert_allclose(pred, [6-4/14, 6+4/14])

    def test_split_and_raw_units(self):
        row = turns([self.p, self.a, self.b])[0]
        rows = [dict(row, day=day, b_count=target) for day, target in
                [('a', 2), ('b', 5), (oc.EXTRA, 300)]]
        predictions, params, _ = oc.forecast(rows, 'main')
        by_day = {r['day']: r for r in predictions}
        self.assertAlmostEqual(by_day['a']['H'], 5)
        self.assertAlmostEqual(by_day['b']['F'], 2)
        self.assertAlmostEqual(by_day[oc.EXTRA]['F'], 3.5)
        self.assertEqual(params[oc.EXTRA]['n_train'], 2)

    def test_alternative_models(self):
        row = turns([mark(1, 2, 2), self.p, self.a, self.b])[0]
        rows = [dict(row, day=d) for d in ['a', 'b']]
        preds, params, models = oc.forecast(rows, 'older')
        self.assertEqual(set(params['a']['D']) - set(params['a']['C']), {'d_count'})
        self.assertIn('a_duration', params['a']['D'])
        report = oc.report(preds, params, models)
        self.assertEqual(report['ties'], 2)
        self.assertEqual(report['flips']['hits'], 4)
        _, params, _ = oc.forecast(rows, 'no_duration')
        for model in ['C', 'F']:
            self.assertNotIn('a_duration', params['b'][model])


if __name__ == '__main__':
    unittest.main()
