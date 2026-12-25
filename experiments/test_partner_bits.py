"""Small synthetic checks. Run python3 -IB experiments/test_partner_bits.py."""
from collections import Counter
from dataclasses import replace
from math import exp
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import partner_bits as p


def mark(i, role, start, *gaps, tag='sw106a'):
    return p.Mark(i, tag+'001', role, p.D(start), tuple(map(p.D, gaps)))


class Checks(unittest.TestCase):
    def setUp(self):
        self.a = mark(2, 2, 10, '0.2', '0.3', 1)
        self.b = mark(3, 1, '10.6', '0.4', '0.3', '0.1')
        self.u = p.select([self.b, self.a], 'sw106a')[0][0]

    def test_strict_onsets(self):
        for other in (replace(self.b, t=p.D('10.5')), replace(self.b, t=p.D('20.01'))):
            self.assertFalse(p.select([self.a, other], 'sw106a')[0])
        for extra in (mark(5, 2, '10.4', '0.3'), mark(5, 2, 10), mark(5, 2, '10.6')):
            self.assertFalse(p.select([self.a, self.b, extra], 'sw106a')[0])
        self.assertEqual(self.u.guards(), dict(early=True, two_roles=True, ended=False))

    def test_disputed_and_history(self):
        prior = mark(4, 1, 8, 1, '1.6', 1)
        marks = [self.a, self.b, mark(5, 1, 3, 2), prior]
        self.assertEqual(p.select(marks, 'sw106a')[0][-1].prior, 2)
        for gap, expected in [('1.0019', 0), ('1.002', 2)]:
            other = mark(6, 1, 1, gap, '1.6', 1, tag='sw106b')
            self.assertEqual(p.select(marks+[other], 'sw106a')[0][-1].prior, expected)

    def test_no_future_features(self):
        u = replace(self.u, a=replace(self.a, gaps=self.a.gaps[:2]),
                    b=replace(self.b, gaps=self.b.gaps[:1]))
        self.assertEqual(p.features(self.u, 2, 'F'), p.features(u, 2, 'F'))

    def test_rotation(self):
        turns = [replace(self.u, a=replace(self.a, row=i), b=replace(self.b, t=p.D(i)))
                 for i in [3, 1, 2]]
        single = replace(self.u, a=replace(self.a, role=3))
        mapping = p.rotate(turns+[single])
        self.assertNotIn(single, mapping)
        self.assertEqual([mapping[u].row for u in turns], [1, 2, 3])

    def test_fit_and_empty(self):
        # Equal weighting of two dates despite a 3:1 imbalance.
        other = replace(self.u, day='other', b=replace(self.b, gaps=self.b.gaps[:1]))
        z = p.predict([self.u]*3 + [other], [self.u], 2, 'I', None, Counter())
        self.assertAlmostEqual(z[0], 0.)
        z = p.predict([self.u]*3, [self.u], 2, 'H', None, Counter())
        self.assertAlmostEqual(1/(1+exp(-z[0])), 3.5/4.)
        self.assertEqual(p.predict([], [self.u], 2, 'F', None, Counter())[0], 0.)

    def test_censoring_and_transfer_split(self):
        long = replace(self.u, b=replace(self.b, gaps=(p.D('.3'),)*10))
        rows = p.score([long, replace(long, day=p.EXTRA)], None, Counter())
        self.assertEqual([r['n_train'] for r in rows], [0]*6 + [1]*6)
        self.assertTrue(all(r['y'] == 1 for r in rows))
        self.assertEqual(p.report(rows, 'IHF')['ties'], 2)


if __name__ == '__main__':
    unittest.main()
