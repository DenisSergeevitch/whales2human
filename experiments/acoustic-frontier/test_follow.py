import sys
import unittest
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import follow as f
from audit import Click


def row(t, tau=500):
    return Click(t, 1, 0, (0, tau, 0, 0))


class Flank(unittest.TestCase):
    def test_interpolation(self):
        seq = [row(0, 0), row(100000, None), row(300000, 1000)]
        self.assertEqual(f.interp(seq, 1, 1), Fraction(1000, 3))
        self.assertIsNone(f.interp(seq, 0, 1))
        seq.insert(2, row(200000, None))
        self.assertIsNone(f.interp(seq, 1, 1))

    def test_bounds(self):
        seq = [row(0), row(500000), row(2500000)]
        self.assertEqual(f.interp(seq, 1, 1), 500)
        seq[-1] = row(2500001)
        self.assertIsNone(f.interp(seq, 1, 1))

    def test_next(self):
        seq = [row(t) for t in [0, 300000, 500000, 900000]]
        self.assertEqual(f.next_error(seq, 3), "end")
        self.assertEqual(f.next_error(seq + [row(2900000)], 3), 1700000)
        self.assertEqual(f.next_error(seq + [row(2900001)], 3), "late")
        self.assertEqual(f.next_error(seq + [row(1150000)], 3), -50000)


if __name__ == "__main__":
    unittest.main()
