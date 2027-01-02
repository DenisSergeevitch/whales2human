"""Exercise the comparison on fabricated measurement profiles."""
import sys
import unittest
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import Link, block, compare, credit, match, pulses, votes


def link(i, t, x=(0, 2, 3), y=(1, 2, 4)):
    return Link((i, i+1), ('testa', 'testb'), Decimal(t), True, x, y, y, ())


class ProfileTest(unittest.TestCase):
    def test_rank_ties(self):
        self.assertEqual(credit(votes((2, 2, 3), (0, 1, 2))), Fraction(5, 6))
        self.assertEqual(credit(votes((2, 2), (1, 0))), Fraction(1, 2))

    def test_exchange(self):
        a = link(1, '59.9')
        b = link(3, '60.1', (3, 1, 0), (7, 4, 0))
        self.assertEqual(compare((a, b))[:2], (1, 0))
        self.assertEqual(block((b, a))[1], 0)
        self.assertEqual(compare((a, link(5, '51')))[:2], (1, 1))

    def test_greedy_tie_and_length(self):
        a, b, c = link(1, '3'), link(3, '2'), link(5, '1')
        odd = link(7, '2', (0, 2), (0, 1))
        self.assertEqual(match([c, odd, b, a]), [(a, b)])

    def test_quantization(self):
        self.assertEqual(pulses({'IPI1': '3.0125'}, 1), (362,))
        for value in ('65535', 'NaN', '', '2.72'):
            self.assertEqual(pulses({'IPI1': value}, 1), ())


if __name__ == '__main__':
    unittest.main()
