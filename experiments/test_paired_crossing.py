"""Synthetic checks for paired_crossing.py."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import runpy
import unittest
from unittest.mock import patch

import numpy as np

m = runpy.run_path(str(Path(__file__).with_name('paired_crossing.py')))
D, q, Row = m['D'], m['q'], m['Row']


class Crossing(unittest.TestCase):
    def test_windows_and_rotation(self):
        def pair(line, start, last):
            gaps = (D('.1'),)*3 + (D(last),)
            return tuple(q['swing']['Mark'](line+i, D(start), None, gaps, role, '')
                         for i, role in enumerate('AB'))
        first = pair(2, '18.599', '.1')
        second = pair(4, '18.6', '.2')
        disputed = pair(6, '19', '.101')[0], pair(6, '19', '.1')[1]
        self.assertEqual(m['ctx']['tick'](first[1]), 199)
        data = {'y': np.r_[np.arange(200.), -np.arange(60.)]}
        calls = {'x': [], 'y': [pair(i, s, '.1')[1] for i, s in
                                 [(8, '19.9'), (10, '24.9'), (12, '24.901')]]}
        out = StringIO()
        with patch.dict(q, PAIRS=[('x', 'y', 0)], links=lambda *args: [second, disputed, first]), redirect_stdout(out):
            issues = m['freeze'](calls, data)
            rows = m['score'](issues, calls, data)
        self.assertEqual([v[5:7] for v in issues.values()], [(False, True), (True, False)])
        self.assertEqual(next(iter(issues.values()))[4], (40, 40, 40))
        r = next(iter(rows.values()))
        self.assertTrue(r.event and not r.early)
        self.assertEqual(r.errors[0], D('.81'))
        self.assertIn("[(11, '24.9')]", out.getvalue())

    def test_rules(self):
        self.assertEqual(tuple(map(float, m['forecast'](0, 1, .5, True, False, 5)[:5])),
                         (.1, .15, .15, .1, .1))
        self.assertEqual(m['forecast'](1, -1, 1, False, True, 10)[0], D('.4'))
        self.assertFalse(m['reversal'](1, 0, 0))
        self.assertFalse(m['reversal'](1, -.099, .1))
        self.assertTrue(m['reversal'](1, -.1, .1))

    def test_weight(self):
        rows = [Row(d, True, True, False, (0,)*10, (D(v),)*10)
                for d, v in [('a', 0), ('a', 0), ('b', 1)]]
        with redirect_stdout(StringIO()):
            e, _ = m['report'](rows)
        self.assertEqual(e[0], D('.5'))

    def test_verdict(self):
        rows = [Row(str(i%3), bool(i%2), False, False, (), ()) for i in range(40)]
        e = (100, 95, 96, 97, 98, 100, 96)
        verdict = m['verdict']
        self.assertEqual(verdict(rows[:-1], e, [1]), 'insufficient')
        self.assertEqual(verdict(rows, e, [1]), 'candidate')
        self.assertEqual(verdict(rows, e, [1, 0]), 'inconclusive')
        self.assertEqual(verdict(rows, (100, 95, 95, 97), [1]), 'retire')
        self.assertEqual(verdict(rows, (100, 100, 101, 101), [1]), 'retire')


if __name__ == '__main__':
    unittest.main()
