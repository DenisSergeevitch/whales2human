"""Synthetic checks for paired_previous.py."""
from contextlib import redirect_stdout
from fractions import Fraction as F
from io import StringIO
from pathlib import Path
import runpy
import unittest

p = runpy.run_path(str(Path(__file__).with_name('paired_previous.py')))
Mark = p['q']['swing']['Mark']
D = p['D']


def mark(start, line=1):
    return Mark(line, D(start), None, (D('.25'),)*4, 'B', '')


def case(a, b, line=1):
    return p['Case']('078a', mark(a), mark(b, line), 100, (1, -.5, -.5, 1), line == 2)


class TestPrevious(unittest.TestCase):
    def test_order(self):
        rows = [case(0, 0), case(10, 10, 2), case(11, 10, 3), case(11.9, 12),
                case(22, 21), case(23, 31), case(24, 41.01)]
        with redirect_stdout(StringIO()):
            out = list(p['ordered'](reversed(rows), 10))
        self.assertEqual([r.kind for r in out],
                         ['wrap', 'local', 'overlap', 'overlap', 'distant', 'local', 'distant'])
        self.assertEqual([r.previous for r in out], [False, False, True]+[False]*4)

    def test_timing(self):
        self.assertEqual(p['ctx']['tick'](mark('8.099')), 100)
        self.assertEqual(p['later'](case(0, 0), [mark(t) for t in (10, 10.01, 15, 15.01)]),
                         [(1, '10.01'), (1, '15')])
        r = case(0, 0)
        for earlier in (False, True):
            self.assertEqual(p['features'](r, earlier)[0], earlier)
            self.assertEqual(p['event'](r, earlier), not earlier)
            prefix = r.h[:2 if earlier else 3]
            self.assertEqual(p['features'](r, earlier), p['features'](r._replace(h=prefix), earlier))

    def test_cells(self):
        key = (False, True, False, True)
        train = [(key, 1), ((False, True, True, True), 0),
                 ((False, False, False, False), 0), ((True, True, False, True), 1)]
        pred, cells = p['predict'](train, key, 2)
        self.assertEqual(cells, [(1, 3), (1, 2), (1, 2), (1, 2), (1, 2), (1, 1)])
        self.assertEqual(pred, [F(3, 8)]+[F(7, 16)]*4+[F(7, 12)])
        self.assertEqual(p['predict'](train, key[:3]+(False,), 2)[0][3:], [F(3, 8)]*3)

    def test_weighting(self):
        avg = p['average']
        self.assertEqual(avg([avg([(0,), (1,), (0,)]), avg([(1,)])]), (F(2, 3),))

    def test_verdict(self):
        r = case(0, 0)._replace(kind='local')
        rows = [r]*25+[r._replace(tag='090a', previous=True)]*5
        scores = (F(20), 21, 0, 20, 20, 19)
        dates = dict.fromkeys(('078', '090'), scores)
        decide = p['verdict']
        self.assertEqual(decide(rows, scores, dates, 0, [1]), 'candidate')
        self.assertEqual(decide(rows[:-1], scores, dates, 0, [1]), 'insufficient')
        self.assertEqual(decide(rows, scores, dates, 1, [1]), 'inconclusive')
        self.assertEqual(decide(rows, scores, dates, 0, [0]), 'inconclusive')
        self.assertEqual(decide(rows, scores[:4]+(19, 19), dates, 0, [1]), 'retire')


if __name__ == '__main__':
    unittest.main()
