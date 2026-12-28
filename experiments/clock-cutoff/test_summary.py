"""Check the simulated survey reader and planned decisions without any data."""
from io import StringIO
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from summary import COLUMNS, schedule, load, decision, upper, interval


def fixture():
    yield ','.join(COLUMNS)
    for who,size,seeds,modes in schedule():
        for seed in seeds:
            for m in modes:
                n = 10 if m != 'prefix' else 9
                both = n if not size else 8
                yield f'{seed},{who},{m},{size},12,0.2,{n},0.3,1,0.5,{both},0.3,7,0.3'


def read(lines):
    return load(StringIO('\n'.join(lines)))


class Survey(unittest.TestCase):
    def setUp(self):
        self.rows = list(fixture())

    def test_complete(self):
        self.assertEqual(len(read(self.rows)),896)
        for broken in [self.rows[:-1],self.rows+[self.rows[1]],self.rows[:1]+self.rows[2:]]:
            with self.assertRaises(ValueError):
                read(broken)

    def test_checks(self):
        base = self.rows[1]
        for broken in [base.replace('0.2,','nan,'),base.replace(',8,',',7,'),
                       base.replace(',10,',',13,'),base.replace('all','other'),
                       base.replace('0.3,1,','0.343000500,1,')]:
            with self.assertRaises(ValueError):
                read([self.rows[0],broken]+self.rows[2:])

    def test_display(self):
        self.rows[1] = self.rows[1].replace('0.3,1,','0.343000499,1,')
        self.rows[2] = self.rows[2].replace('0.3,1,','0.343000501,1,')
        data = read(self.rows)
        self.assertTrue(data[381200,'all',2.2,'kept']['low'])
        self.assertFalse(data[381200,'all',2.2,'prefix']['low'])

    def test_decision(self):
        self.assertEqual(interval([-.1]*128),(-.1,-.1,-.1))
        self.assertEqual(decision(-.1,-.06,-.05,-.02),'material loss')
        self.assertEqual(decision(-.04,.04,.01,.04),'small mean change')
        for args in [(-.1,-.05,-.05,-.02),(-.1,-.06,0.,-.02),(-.1,-.06,-.1,0.),
                     (-.01,.05,0.,0.),(-.05,.01,0.,0.),(-.01,.02,0.,-.05)]:
            self.assertEqual(decision(*args),'unresolved')

    def test_upper(self):
        for n in [64,128]:
            self.assertAlmostEqual(upper(0,n),1-.05**(1/n),places=14)
            self.assertEqual(upper(n,n),1.)
        self.assertAlmostEqual(upper(3,64),.116717,places=6)
        self.assertLess(upper(2,128),.05)
        self.assertGreater(upper(3,128),.05)


if __name__ == '__main__':
    unittest.main()
