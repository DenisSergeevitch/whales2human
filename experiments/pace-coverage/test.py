"""Boundary, rejection and arithmetic checks on constructed inputs."""
import sys
import unittest
from datetime import datetime, timedelta
from decimal import Decimal as D
from itertools import product
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coverage as cp


T = datetime(2024, 1, 1)


def pulse(s, line=1, tick=900, bearing=0, end=100):
    return cp.Second(T+timedelta(seconds=tick), line, D(s), D(bearing), 40, end, '', '1')


def case(n, delta, checked=False):
    i = SimpleNamespace(t=T, name='2022', key=('2022', n), donor=None,
                        a=SimpleNamespace(best=(D(6),)), b=SimpleNamespace(best=(D(5),)),
                        forecasts=lambda: (0, delta, 0, 0, None))
    y = SimpleNamespace(log=0, best=(D(5),)) if checked else None
    return cp.Case(i, 'unique' if checked else 'no_match', y, T+timedelta(seconds=900))


class TestSearch(unittest.TestCase):
    def test_rounding(self):
        for s, expected in [('5.0944', 'unique'), ('4.9055', 'rounding'),
                            ('5.1054', 'rounding'), ('5.1055', 'none')]:
            self.assertEqual(cp.one([pulse(s)], D(5))[0], expected)

    def test_first_only_and_strict_clock(self):
        first, last = T+timedelta(seconds=720), T+timedelta(seconds=5400)
        data = {first: [pulse('5', tick=720)], last: [pulse('5', 2, tick=5400)]}
        self.assertEqual(cp.search(data, T, 5)[0], 'none')
        self.assertEqual(cp.search(data, T, 5, 60)[1].line, 1)
        self.assertEqual(cp.search(data, T, 5, -60)[1].line, 2)
        data[first].append(pulse('5.10', 3, 720))
        data = {first: data[first], T+timedelta(seconds=900): [pulse('5')]}
        self.assertEqual(cp.search(data, T, 5, 60), ('multiple', None))
        data[first].pop(0)
        self.assertEqual(cp.search(data, T, 5, 60), ('rounding', None))

    def test_index_guard(self):
        i = case(1, 1).i
        for angle, end, reason in [(345, 100, 'pair'), (346, 100, 'index_bearing'),
                                    (15, 99, 'index_overlap')]:
            group = [pulse('5'), pulse('6', 2, 0, angle, end)]
            self.assertEqual(cp.check_pair(i, group), reason)

    def test_collision_and_original_guard(self):
        a, b = case(1, 1), case(2, 1, True)
        w = pulse('5')
        data = {'2022': {T: [pulse('5', 2, 0), pulse('6', 3, 0, 50)], w.t: [w]}}
        cp.assign([a, b], data)
        self.assertEqual(a.guard, 'reused')
        b.i.b.best = (D(7),)
        cp.assign([a, b], data)
        self.assertEqual(a.guard, 'old_target')
        a.status = 'ambiguous'
        cp.assign([a], data)
        self.assertEqual(a.guard, 'ambiguous_parent')


class TestLimits(unittest.TestCase):
    def test_exact_ceiling(self):
        rows = [case(1, -.5, True), case(2, 1, True), case(3, 1.5), case(4, .25)]
        rows[-1].stage = 'rounding'
        for mode in ('original', 'generous'):
            chosen = rows[:2] + cp.extras(rows, mode)
            missing = rows[2:4 if mode == 'original' else 3]
            for fixed in [True, False]:
                values = [[c.gain(c.old.log)] if fixed and c.old else
                           [c.gain(y) for y in c.i.forecasts()[:2]] for c in chosen]
                worst = min(sum(c.gain(y) for c, y in zip(missing, ys))
                            for ys in product(*(c.i.forecasts()[:2] for c in missing)))
                expected = (max(map(sum, product(*values))) + worst)/len(rows)
                self.assertAlmostEqual(cp.gate(rows, mode)['fixed' if fixed else 'perfect'],
                                       expected)

    def test_zero_does_not_pass(self):
        rows = [case(1, 1), case(2, 1)]
        answer = cp.needed(rows, 'original')['issues']['perfect']
        self.assertEqual(answer, dict(units=2, cases=2, before=0, after=100))
        rows[0].i.t += timedelta(days=1)
        self.assertEqual(cp.gate(rows, equal_day=True)['perfect'], -100)


if __name__ == '__main__':
    unittest.main()
