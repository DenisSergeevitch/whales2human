"""Boundary tests, independent of the input files."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit as a


def row(t, side=0, tid=1, line=2, other=0):
    return a.Click(t, tid, line, (0, side, other, 0))


class Audit(unittest.TestCase):
    def test_freeze_and_eligibility(self):
        rows = [row(50000 * i, 500 * i) for i in range(3)] + [
            row(150000, None),
            row(200000, 99000),
        ]
        pred = a.histories(rows)
        self.assertEqual(pred[:3], [None] * 3)
        self.assertEqual([v[1] for v in pred[3:]], [500, 500])
        prefix = rows[:3]
        self.assertIsNotNone(a.histories(prefix + [row(12100000)])[-1])
        self.assertIsNone(a.histories(prefix + [row(12100001)])[-1])
        self.assertIsNone(
            a.histories(
                prefix
                + [row(150000 + 50000 * i, None) for i in range(4)]
                + [row(900000)]
            )[-1]
        )

    def test_last_seven_available(self):
        rows = [row(i * 50000, i * 500) for i in range(9)] + [
            row(470000, None),
            row(520000),
        ]
        self.assertEqual(a.histories(rows)[-1][1], 2500)
        self.assertEqual(a.histories(rows[:5])[4][1], 750)

    def case(self, pred=-75000, actual=-75000, off=-20000, seen=-108000, dt=75000):
        return a.classify(
            0, row(0), row(dt, actual, 2, 3, seen), (0, 0, 0, 0), (0, pred, off, 0)
        )

    def test_screen(self):
        self.assertIsNone(self.case(dt=74999))
        self.assertIsNone(self.case(dt=1200001, pred=-1200001))
        self.assertIsNone(self.case(off=-20001))
        self.assertIsNone(self.case(pred=-68999))
        self.assertEqual(self.case(pred=-69000).shift, 0)
        self.assertTrue(self.case().reverse)
        self.assertFalse(self.case(seen=-107002).reverse)

    def test_shift_both_clocks(self):
        self.assertTrue(self.case(pred=-45000, actual=-45000).tie)
        self.assertEqual(self.case(pred=-45000).shift, -30000)
        self.assertFalse(self.case(pred=-45000).near)
        self.assertTrue(self.case(pred=-105000, actual=-104000).near)
        self.assertFalse(self.case(actual=-76001).near)

    def test_missing_is_not_tie(self):
        x = self.case(actual=None)
        self.assertTrue(x.miss)
        self.assertFalse(x.tie or x.near or x.other)
        y = self.case(seen=None)
        self.assertTrue(y.other and not y.reverse)

    def test_packing(self):
        self.assertEqual(a.drops([25000, 0], 0), 0)
        self.assertEqual(a.drops([0, 24500, 49000, 73500], 500), 1)
        self.assertEqual(a.drops([0, 0, 0, 50000], 6000), 2)
        self.assertEqual(a.drops([0, 23000], 1000), 0)


if __name__ == "__main__":
    unittest.main()
