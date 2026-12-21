"""Small synthetic checks. Run python3 -IB experiments/test_count_order.py."""
from collections import Counter
from decimal import Decimal
from itertools import pairwise, permutations, product
from math import log2
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import count_order as co


def mark(i, t, x=0):
    return co.Mark(i, Decimal(t), (Decimal('.1'),)*(3+x))


def block(day, seq):
    return co.Block(day, day+'001', tuple(mark(i, i, x) for i, x in enumerate(seq, 1)))


class Checks(unittest.TestCase):
    def test_boundaries(self):
        times = [0, 1, 11, 12, 12, 13, 14, 15, 16, 17, 18, 19, '19.3', 20, 21, 32, 33]
        seq = [mark(i, t) for i, t in enumerate(times)]
        audit = Counter()
        kept = list(co.split(seq, {8}, audit))
        self.assertEqual([[m.row for m in g] for g in kept],
                         [[0, 1, 2], [5, 6, 7], [9, 10, 11], [12, 13, 14]])
        self.assertEqual((audit['late'], audit['overlap'], audit['short_marks']), (1, 1, 2))
        self.assertEqual(audit['excluded_union'], 3)

    def test_partition_and_runs(self):
        seq = [mark(i, i) for i in range(23)]
        self.assertEqual(list(map(len, co.split(seq, set(), Counter()))), [10, 10, 3])
        self.assertEqual(block('A', [0, 0, 1, 2, 2, 3, 5]).collapse().seq, (0, 1, 2, 3))

    def test_enumeration(self):
        for seq in product(range(3), repeat=5):
            ref = sorted({(seq[0],) + p + (seq[-1],) for p in permutations(seq[1:-1])})
            expected = [s for s in ref if Counter(pairwise(s)) == Counter(pairwise(seq))]
            self.assertEqual(co.alternatives(seq), expected)

    def test_smoothing(self):
        train = co.tensors([block('A', [0, 1, 2])])['A']
        prior, model = co.losses(train, 2)
        p0 = 1.5/5
        p1 = (1 + 4*p0)/5
        p2 = (1 + 4*p1)/5
        self.assertAlmostEqual(prior[0, 6], -log2(p1))
        self.assertAlmostEqual(model[0, 6], -log2(p2))
        self.assertAlmostEqual(model[0, 22], -log2(p1))
        np.testing.assert_allclose(np.exp2(-model).reshape(-1, 4).sum(axis=1), 1.)

    def test_folds_and_fixed_training(self):
        a, b = block('A', [0, 1, 2]), block('B', [0, 1, 2, 0])
        main = co.observed([a, b])['second']
        transfer = co.observed([b], co.tensors([a])['A'])['second']
        self.assertEqual(main['days']['B'], transfer['days']['B'])
        self.assertEqual(main['n'], 3)
        self.assertAlmostEqual(main['equal_date']['gain'],
                               sum(v['gain'] for v in main['days'].values())/2)

    def test_null_counts(self):
        blocks = [block('A', [0, 0, 1, 0]), block('A', [3, 3, 3])]
        ref = co.tensors(blocks)['A']
        weak = co.tensors(blocks, 17, 1)['A']
        strong = co.tensors(blocks, 18, 2)['A']
        self.assertTrue(np.all(weak[:, :4] == ref[:, :4]))
        self.assertTrue(np.all(strong[:, :20] == ref[:, :20]))
        self.assertTrue(np.all(strong[:, 20:].sum(axis=1) == 3))
        self.assertEqual(len(np.unique(strong, axis=0)), 2)


if __name__ == '__main__':
    unittest.main()
