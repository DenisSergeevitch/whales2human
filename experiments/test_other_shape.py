"""Synthetic checks. Run python3 -IB experiments/test_other_shape.py."""
from decimal import Decimal
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import other_shape as s


def mark(i, t, role=2, gaps=('0.1', '0.2')):
    return s.oc.Mark(i, role, Decimal(t), tuple(map(Decimal, gaps)))


def extract(seq):
    return s.extract([('sw106a001', seq, set())])[0]


class Checks(unittest.TestCase):
    def setUp(self):
        self.past = [mark(2, 0), mark(3, 5, 1), mark(4, 6, gaps=(1, 1)), mark(5, 9, 1)]
        self.later = [mark(6, '19.3'), mark(7, '49.3')]

    def test_scale_shift_and_position(self):
        u, v = mark(1, 4), mark(2, 1, gaps=(3, 6))
        self.assertEqual(s.distance(u, v), 0.)
        self.assertAlmostEqual(s.distance(u, mark(2, 0, gaps=(2, 1))), 1/3)
        self.assertAlmostEqual(s.distance(mark(1, 0, gaps=(1, 1, 2)),
                                          mark(2, 0, gaps=(2, 1, 1))), .25)

    def test_forecast_does_not_require_future(self):
        r = extract(self.past)[0]
        self.assertIsNone(r['future_x'])
        self.assertEqual((r['y'], r['gap'], r['activity']), (0, 1., 2))
        matched = extract(self.past + self.later)[0]
        self.assertEqual(matched['future_x'], 0.)
        for k in s.F:
            self.assertEqual(r[k], matched[k])
        self.assertFalse(extract(self.past[1:]))
        self.assertFalse(extract([mark(2, 0, gaps=(1, 1, 1))] + self.past[1:]))

    def test_future_cannot_skip_marks(self):
        for early in [mark(8, '9.3'), mark(8, 10, gaps=(1,)), mark(8, '19.3', role=3)]:
            row = extract(self.past + [early] + self.later)[0]
            self.assertIsNone(row['future_x'])
        for second in ['19.6', '49.31']:
            self.assertIsNone(extract(self.past + [self.later[0], mark(7, second)])[0]['future_x'])

    def test_weights_and_split(self):
        row = extract(self.past)[0]
        rows = [dict(row, day='a', y=1)]*3 + [dict(row, day='b'), dict(row, day=s.oc.EXTRA)]
        predictions, fits = s.forecast(rows)
        self.assertAlmostEqual(fits[s.oc.EXTRA]['constant'], .5)
        for r in predictions:
            self.assertAlmostEqual(r['F'], r['constant'])
            if r['day'] == 'a':
                self.assertAlmostEqual(r['H'], .25)

    def test_frozen_swap(self):
        row = extract(self.past + self.later)[0]
        rows = [dict(row, day=str(i), y=i % 2, x=i/5, future_x=0.) for i in range(4)]
        predictions, fits = s.forecast(rows)
        plain, refits = s.forecast([dict(r, future_x=None) for r in rows])
        self.assertEqual(fits, refits)
        for r, original in zip(predictions, plain):
            self.assertEqual(r['F'], original['F'])
            self.assertEqual(r['placebo'], s.predict(dict(r, x=0.), fits[r['day']]['F']))

    def test_support(self):
        sample = dict(n=40, changes=10, days={i: dict(n=n) for i, n in enumerate((5, 5, 30))})
        self.assertTrue(s.support(sample, True))
        self.assertFalse(s.support(sample, False))
        self.assertFalse(s.support(dict(sample, changes=9), True))


if __name__ == '__main__':
    unittest.main()
