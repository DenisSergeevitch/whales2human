"""Small synthetic checks. Run python3 -IB experiments/test_reciprocity.py."""
from collections import Counter
from decimal import Decimal
from fractions import Fraction
from itertools import product
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reciprocity as r


def mark(i, t, role=2):
    return r.Mark(i, role, Decimal(t), (Decimal('.25'),)*4)


def sample(i, day='one', role=2):
    def shape(x):
        return (x/100, (25+x)/100, (50+x)/100)
    return dict(day=day, rec=day+'001', role=role, t=i, b=i,
                D=shape(5+i), A=shape(15-i), P=shape(35-i), B=shape(30+i))


class Checks(unittest.TestCase):
    def test_selection(self):
        seq = [mark(1, 0), mark(2, 20, 1), mark(3, 21), mark(4, 30, 1)]
        def selected(marks, disputed=()):
            return list(r.select('sw106a001', marks, set(disputed), Counter()))
        row, = selected(seq)
        self.assertTrue(row['margin'])
        self.assertFalse(row['strict'])
        self.assertEqual(row['D'], (.25, .5, .75))
        self.assertFalse(selected(seq, {2}))
        self.assertFalse(selected(seq[:2]+[mark(5, '20.5')]+seq[2:]))
        self.assertFalse(selected(seq[:1]+[mark(5, 0, 3)]+seq[1:]))
        self.assertFalse(selected(seq[:3]+[mark(5, 29)]+seq[3:]))

    def test_directions(self):
        row = sample(0)
        s = r.score(row, row)
        self.assertAlmostEqual(s['u'], .1)
        self.assertAlmostEqual(s['v'], .05)
        self.assertEqual(s['pp'], 1)
        self.assertAlmostEqual(s['direct'], -1)
        self.assertAlmostEqual(s['mirror'], 1)
        self.assertEqual(r.cosine((0, 0, 0), (1, 1, 1)), 0.)
        x, y = (1, 0, 0), (0, 0, -1)
        self.assertEqual(r.cosine(x, y), 0.)
        self.assertEqual(r.cosine(tuple(-z for z in reversed(x)), y), 1.)

    def test_ties(self):
        self.assertEqual(r.signs(1e-12, 1)['twice'], 1)
        self.assertEqual(r.signs(-1, -1)['mm'], 1)
        self.assertEqual(r.signs(1, -1)['pm'], 1)
        self.assertEqual(r.signs(-1, 1)['mp'], 1)

    def test_blocks_and_filter(self):
        rows = [sample(0), sample(5), sample(3, role=3)]
        g, = r.blocks(rows)
        self.assertEqual(g['n'], 2)
        swap = [r.score(rows[1], rows[0]), r.score(rows[0], rows[1])]
        self.assertEqual(g['offsets'][1], r.totals(swap))
        ref = r.filtered([g])['reference']
        self.assertEqual(ref['denominator'], sum(o['large'] for o in g['offsets'])/2)

    def test_exact_convolution(self):
        groups = r.blocks([sample(i) for i in [0, 3]] + [sample(i, 'two') for i in [0, 1, 5]])
        sets = [[Fraction(t['twice'], 2*b['n']) for t in b['offsets']] for b in groups]
        observed = sum(values[0] for values in sets)
        hits = sum(sum(values) >= observed for values in product(*sets))
        check = r.tests(groups)['concordance']
        self.assertEqual((check['hits'], check['total']), (hits, 6))
        self.assertAlmostEqual(float(observed/2),
                               r.describe(groups)['equal_date']['observed']['concordance'])


if __name__ == '__main__':
    unittest.main()
