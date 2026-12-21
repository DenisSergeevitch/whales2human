"""Synthetic timing and isolation checks for partner_shape.py."""
from dataclasses import replace
from decimal import Decimal as D
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import partner_shape as p


def mark(i, voice, t, n=5):
    return p.Mark(i, "sw106a_1", voice, D(t), (D('.25'),)*(n-1))


class ShapeTests(unittest.TestCase):
    def setUp(self):
        self.base = [mark(1, 1, 0), mark(2, 2, 1), mark(3, 1, 2),
                     mark(4, 2, 4), mark(5, 1, 6)]

    def rows(self, seq, bad=()):
        return p.select(seq, set(bad))[0]

    def test_scale_and_unused_suffix(self):
        a = replace(self.base[3], gaps=tuple(map(D, ('0.2', '0.1', '0.1', '0.05'))))
        b = replace(a, gaps=tuple(2*g for g in a.gaps)+(D(8),))
        self.assertAlmostEqual(a.shape, b.shape)
        self.assertAlmostEqual(a.shape, p.log(.5))

    def test_timing_boundaries(self):
        def at(t):
            return self.rows(self.base[:-1]+[mark(5, 1, t)])
        self.assertFalse(at(5))
        self.assertEqual(len(at(15)), 1)
        self.assertFalse(at('15.001'))
        self.assertFalse(self.rows(self.base+[mark(6, 3, 6)]))

    def test_no_skipping(self):
        self.assertFalse(self.rows(self.base+[mark(6, 1, '5.1', n=3)]))
        self.assertFalse(self.rows(self.base+[mark(6, 2, '3.1', n=4)]))
        self.assertFalse(self.rows(self.base+[mark(6, 3, '4.9')]))

    def test_disputed_history(self):
        self.assertFalse(self.rows(self.base, [3]))
        self.assertFalse(self.rows(self.base, [5]))
        self.assertIsNone(self.rows(self.base, [1])[0]["b1"])
        a = self.base[0]
        other = replace(a, row=9, rec="sw106b_2")
        self.assertEqual(p.disputed([a, other]), {1, 9})
        boundary = replace(other, gaps=(D(".252"),)+other.gaps[1:])
        self.assertEqual(p.disputed([a, boundary]), set())

    def test_response_not_in_features(self):
        a = self.rows(self.base)[0]
        new = replace(self.base[-1], gaps=(D(".11"),)+self.base[-1].gaps[1:])
        b = self.rows(self.base[:-1]+[new])[0]
        self.assertEqual(a["f"], b["f"])
        self.assertNotEqual(a["y"], b["y"])

    def test_no_test_label_leakage(self):
        rows = [dict(day=d, f=[v]*10, y=v/3) for d in ("a", "b", "c") for v in (1, 2)]
        before = p.forecast(rows)
        rows[0]["y"] = -1000.
        after = p.forecast(rows)
        for i in (0, 1):
            self.assertEqual(before[i]["pred"], after[i]["pred"])

    def test_equal_day_weights(self):
        rows = [dict(day="a", f=[1.], y=0.)]*9 + [dict(day="b", f=[1.], y=2.)]
        self.assertAlmostEqual(p.estimate(rows, [rows[0]], [0])[0], 1.)

    def test_rotation_stays_local(self):
        rows = [dict(rec=rec, role=role, f=[v]) for rec, role, v in
                [('a', 2, 1), ('b', 2, 2), ('a', 3, 3), ('a', 2, 4)]]
        self.assertEqual([r["rotated"] for r in p.rotate(rows)], [4, 1])


if __name__ == "__main__":
    unittest.main()
