"""Small cases where occupation and attribution come apart."""
import itertools
import sys
import unittest
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import Case, at, extrema, shifts, weights


class Tests(unittest.TestCase):
    def test_credit_or_just_calling(self):
        a, b, c = keys = [('Xa', k) for k in range(3)]
        data = {i: Case(a, i != a, True, int(i == a), F(1, 2), F(1, 2)) for i in keys}
        o = {i: int(i == a) for i in keys}
        r, k, mixed = shifts(keys, data, o, o)
        self.assertEqual(k, o)
        self.assertFalse(mixed)
        self.assertEqual(r[a], F(1, 3))
        u = {i: int(i != c) for i in keys}
        _, k, mixed = shifts(keys, data, u, o)
        self.assertEqual((k[a], k[b], k[c]), (F(1, 2), F(1, 2), 0))
        self.assertEqual(len(mixed), 1)
        for sign in (-1, 1):
            # Mark on the nonrise helps, reversing outcomes hurts.
            y = {a: int(sign < 0), b: int(sign > 0), c: 0}
            gain = sum((k[i]-o[i])*((.4-y[i])**2-(.5-y[i])**2) for i in keys)
            self.assertGreater(sign*gain, 0)

    def test_time_cutoff_and_loss_of_coverage(self):
        by = {'sw090a': [(i, time, 0) for i, time in enumerate([90., 100., 100.001])]}
        self.assertEqual(at(by, ('sw15_090a', 10)), {1: 0})
        self.assertEqual(at(by, ('sw15_090a', 10), -1), {1: 0, 2: 0})
        self.assertFalse(at(by, ('sw15_090a', 10), skip={1}))

    def test_tag_and_date_weights(self):
        q = weights([('Xa', 1), ('Xa', 2), ('Xb', 2), ('Ya', 4)])
        self.assertEqual(list(q.values()), [F(1, 8), F(1, 8), F(1, 4), F(1, 2)])

    def test_fixed_wearer_only_cannot_change(self):
        a, b, c = ('Xa', 120), ('Xb', 121), ('Xa', 122)
        ans = list(extrema({a: 5, b: -2, c: -1}, set(), {a, b}))
        self.assertEqual(ans, [(2, [a, c, b]), (3, [a, b])])

    def test_linked_both_self_impossible(self):
        a, b, c = ('Xa', 1), ('Xb', 1), ('Xa', 2)
        for g in itertools.product((-3, 0, 2), repeat=3):
            d = dict(zip((a, b, c), g))
            # Each pair may credit the left, right, or neither wearer.
            vals = [x*g[0] + y*v*g[1] + u*g[2] for (x, y), (u, v) in
                    itertools.product(((1, 0), (0, 1), (0, 0)), repeat=2)]
            answers = list(extrema(d, {(a, b), (c, b)}))
            self.assertEqual([s for s, use in answers], [min(vals), max(vals)])
            for s, use in answers:
                self.assertFalse(b in use and (a in use or c in use))


if __name__ == '__main__':
    unittest.main()
