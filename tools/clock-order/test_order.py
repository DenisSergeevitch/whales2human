"""Boundaries for the timing engine, including lower-dimensional fits."""
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from anchors import constrain
from joint import evaluate
from records import Query, Anchor, Trial, parse
from region import box


def query(lag, name='one'):
    return Query(name, Q(0), Q(lag), (Q(0), Q(0)), Q(0), Q(1))


def check(*queries, offset=(0, 0), drift=(0, 0), anchors=()):
    return evaluate(Trial(offset, drift, anchors, queries))


class Timing(unittest.TestCase):
    def test_exact_order(self):
        for x, label in [('0', 'too_early'), ('1/60000', 'guaranteed'),
                         ('1', 'guaranteed'), ('60001/60000', 'too_late')]:
            self.assertEqual(check(query(x))['cases'][0]['status'], label)

    def test_closed_upper_point(self):
        trial = check(query(1), offset=(0, 1))
        self.assertEqual(trial['joint'], 'possible')
        self.assertEqual(trial['witness']['offset_s'], '0')

    def test_cannot_use_zero(self):
        r = check(query(0), query(1, 'two'), offset=(-1, 1))
        self.assertEqual([q['status'] for q in r['cases']], ['possible'] * 2)
        self.assertEqual(r['joint'], 'impossible')

    def test_corner_survives(self):
        p = box((0, 1), (0, 1))
        q = query(1_000_000)
        self.assertEqual(constrain(p, q, (1000002, 1000002)), [(1, 1)])

    def test_clock_link(self):
        a = Anchor('A', 1000000, 1000000, (0, 0))
        b = Anchor('B', 0, 0, (0, 0))
        z = check(query(1), anchors=(a, b), offset=(-1, 1), drift=(-1, 1))
        self.assertEqual(z['joint'], 'guaranteed')
        self.assertEqual(z['witness']['drift_ppm'], '0')

    def test_degenerate(self):
        for d in [(0, 0), (-1, 1)]:
            a = Anchor('A', 0, 0, (0, 0))
            z = check(query('1/3'), anchors=(a,), offset=(-1, 1), drift=d)
            self.assertEqual(z['joint'], 'guaranteed')

    def test_inconsistent(self):
        a = Anchor('impossible', 0, 0, (1, 2))
        self.assertEqual(check(query('1/2'), anchors=(a,)),
                         {'joint': 'inconsistent_anchors', 'empty_at': a.name, 'cases': []})

    def test_error_and_travel(self):
        x = Query('x', 0, 1, (Q('1/4'), Q('1/2')), Q('1/3'), 1)
        self.assertEqual(check(x)['cases'][0]['lo_s'], '1/6')
        self.assertEqual(check(x)['cases'][0]['hi_s'], '13/12')

    def test_examples(self):
        for file, result in [('conflict', 'impossible'), ('compatible', 'possible')]:
            obj = parse((HERE / (file + '.json')).read_text())
            self.assertEqual(evaluate(obj)['joint'], result)


if __name__ == '__main__':
    unittest.main()
