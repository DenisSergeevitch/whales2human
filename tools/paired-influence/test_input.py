import csv
from fractions import Fraction
from io import StringIO
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from audit import audit, number, pair, read_csv


class Inputs(unittest.TestCase):
    def test_same_scores_different_errors(self):
        with (HERE / 'example.csv').open(newline='') as f:
            rows = read_csv(f, 'hits')
        data = audit(rows)
        self.assertEqual([data[k] for k in ('better', 'worse', 'tied')], [2, 2, 2])
        self.assertEqual(data['per_case']['gain'], 0)
        self.assertEqual(data['per_group']['gain'], Fraction(1, 2))
        self.assertEqual(data['per_group']['erase'], ['b', 'c'])
        self.assertEqual(audit(rows[::-1]), data)

    def test_loss_is_lower_better(self):
        left = pair('key1', 'first', '0.15', '.05', 'loss')
        right = pair('key2', 'second', '0.45', '.35', 'loss')
        self.assertEqual(audit([left, right])['per_case']['gain'], Fraction(1, 10))
        self.assertEqual(audit([left, right], number('.1'))['per_group']['erase'], [])

    def test_decimal_contract(self):
        for x in ['', '0 ', '-1', '1/3', 'NaN', 'inf', '2e10', '9'*25, '3.', '0.1\n']:
            with self.subTest(value=x), self.assertRaises(ValueError):
                number(x)

    def test_support(self):
        for body in ['a,g,1,1\n', 'a,g,1,1\na,h,1,0\n', 'q,,1,1\nb,h,0,1\n',
                     'a,g,2,0\nb,h,1,0\n', 'a,g,1,\nb,h,1,0\n', ' a,g,1,1\nb,h,0,0\n']:
            with self.subTest(body=body), self.assertRaises(ValueError):
                read_csv(StringIO('case,group,reference,candidate\n'+body), 'hits')

    def test_layout(self):
        for x in ['a,b,c,d\n', 'case,group,reference,candidate\n1,2\n',
                  'case,group,reference,candidate\n"bad']:
            with self.subTest(x=x), self.assertRaises((ValueError, csv.Error)):
                read_csv(StringIO(x), 'hits')


if __name__ == '__main__':
    unittest.main()
