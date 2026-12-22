"""Small synthetic checks. Run python3 -IB experiments/test_interference.py."""
from collections import Counter
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import interference as m


def mark(i, t, role=1, gaps=(100, 100, 100, 100)):
    return m.Mark(i, role, Q(t), tuple(map(Q, gaps)))


def pair(i, t, gaps, rec='sw106a001'):
    return m.Pair(rec, mark(2*i, i*1000), mark(2*i+1, 1000*i+t, 2, gaps))


class Checks(unittest.TestCase):
    def test_selection(self):
        def selected(seq, disputed=()):
            return list(m.select('sw106a001', seq, set(disputed), Counter()))
        a, b = mark(2, 0), mark(3, 300, 2)
        self.assertEqual(len(selected([a, b])), 1)
        self.assertFalse(selected([a, mark(3, 400, 2)]))
        self.assertFalse(selected([a, b], {2}))
        self.assertFalse(selected([a, mark(5, 0, 3), b]))
        for prev in [mark(1, -200), mark(1, -50, 3)]:
            self.assertNotIn(b, [p.b for p in selected([prev, a, b])])
        self.assertIn(b, [p.b for p in selected([mark(1, -100, 3), a, b])])

    def test_exact_windows(self):
        a = mark(1, 0)
        for t, flag, zeros in [(100, 1, 2), (110, 1, 0), ('110.0000001', 0, 0)]:
            r = m.record(m.Pair('sw106a001', a, mark(2, t, 2)))
            self.assertEqual((r['flag'], r['zeros']), (flag, zeros))

    def test_boundary_preservation(self):
        a, b = mark(1, 0), mark(2, 100, 2, (2, 3, 5, 2))
        self.assertEqual(m.transplant(b, b), b.clicks)
        self.assertEqual(m.transplant(a, b), (0, Q(200, 3), Q(500, 3), Q(1000, 3), 400))

    def test_exact_equal_date_tail(self):
        v, w = (100, 100, 100, 100), (135, 80, 55, 130)
        pairs = [pair(1, 100, v), pair(2, 61, w), pair(3, 100, v, 'sw114b001'),
                 pair(4, 101, w, 'sw114b001'), pair(5, 130, v, 'sw114b001')]
        blocks = m.groups(pairs)
        counts = [m.rotations(b)[1]['ms10'] for b in blocks]
        def score(coords):
            return sum(Q(n, len(b)) for n, b in zip(coords, blocks))
        observed = score([c[0] for c in counts])
        hits = sum(score(values) <= observed for values in product(*counts))
        result = m.tail(blocks)
        self.assertEqual((result['hits'], result['total']), (hits, 6))
        self.assertEqual(m.tail(blocks[:1])['total'], 2)

    def test_shifts_and_permutations(self):
        v = (100, 100, 100, 100)
        self.assertIsNone(m.jitter(pair(1, 60, v)))
        self.assertIsNone(m.jitter(pair(1, 340, v)))
        self.assertEqual(m.jitter(pair(1, 100, v))['entry'], [0, 0, 0, 1, 0, 0, 0])
        self.assertEqual(m.permute(pair(1, 100, v)), [1]*24)
        self.assertEqual(m.permute(pair(1, 50, v)), [0]*24)

    def test_fragility(self):
        stats = dict(a=dict(n=5, observed=2, expected=Q(3)),
                     b=dict(n=50, observed=10, expected=Q(11)))
        self.assertEqual(m.fragility(stats)['by_day'], {'a': 2})


if __name__ == '__main__':
    unittest.main()
