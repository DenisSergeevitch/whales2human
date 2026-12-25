"""Synthetic checks for paired_coast.py."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import runpy
import unittest

import numpy as np

coast = runpy.run_path(str(Path(__file__).with_name('paired_coast.py')))
D = coast['D']
Mark = coast['q']['swing']['Mark']


def mark(start, line=2):
    return Mark(line, D(start), None, (D('.1'),)*4, '?', '')


class Coast(unittest.TestCase):
    def setUp(self):
        self.data = {'A': np.zeros(1700), 'B': np.zeros(1700)}
        self.calls = {'A': [], 'B': []}

    def match(self, **opts):
        with redirect_stdout(StringIO()):
            return coast['match'](('A', 2, 'B', 3), mark(145), mark('150.099'),
                                  self.data, self.calls, **opts)

    def test_clocks_and_screen(self):
        self.calls['A'] = [mark(109)]  # 145-30-6
        self.calls['B'] = [mark('96.499')]  # 150.099-60+.4+6
        shift, call, earlier = self.match(agree=True)
        self.assertEqual(shift, 90)
        self.assertEqual(call[:3], (1441, 1492, 1514))
        self.assertEqual(earlier[:3], (541, 592, 614))
        self.assertEqual(self.match(offsets=(120, 90))[0], 120)
        starts = [mark(s) for s in ('151.4', '151.401', '156.4', '156.401')]
        self.assertEqual(coast['later'](starts, call.t), [(2, '151.401'), (2, '156.4')])

    def test_history_and_followup(self):
        B = self.data['B']
        B[1505:1515] = -1
        shift, call, _ = self.match()
        self.assertEqual((shift, call.c, call.b, call.flag), (30, 1, 0, True))
        self.assertEqual(call.pred, (1, .9, .9, .9))
        self.assertEqual(self.match(dt=5)[1].c, .5)
        self.assertIsNone(self.match(agree=True))
        B[1264] = np.nan
        self.assertEqual(self.match()[0], 60)
        B[1564] = np.nan
        self.assertIsNone(self.match())

    def test_brakes(self):
        self.data['A'][1432:1442] = -.97
        self.data['B'][1443:1453] = 2
        self.data['B'][1505:1515] = 1
        self.assertEqual(self.match()[1].pred, (1, .97, .9, 1))

    def test_date_weighting(self):
        score = coast['Score']
        rows = {}
        for d, values in zip(coast['DATES'], ([0, 2, 1], [2]*3, [6]*4)):
            for i, v in enumerate(values):
                rows[d, i] = (30, score(True, (v, 0, 0, 0)), score(True, (1, 0, 0, 0)))
        with redirect_stdout(StringIO()) as out:
            supported, errors, gains = coast['report'](rows)
        self.assertTrue(supported)
        self.assertEqual(gains, [0, 1, 5])
        self.assertEqual(coast['contrast'](errors), 2)
        self.assertIn('sign flips 2 / 8', out.getvalue())

    def test_verdict(self):
        decide = coast['verdict']
        e = (20, 19, 21, 21, 10, 10, 10, 10)
        self.assertEqual(decide(False, (), [], []), 'insufficient')
        self.assertEqual(decide(True, e, [1]*3, [1]*7), 'candidate')
        self.assertEqual(decide(True, e, [1]*3, [0]), 'inconclusive')
        self.assertEqual(decide(True, e, [0, 1, 2], [1]), 'inconclusive')
        for bad in [(20, 19, 19, 21), (20, 19, 21, 19), (20, 20, 21, 21)]:
            self.assertEqual(decide(True, bad+e[4:], [1], [1]), 'retire')
        self.assertEqual(decide(True, e[:4]+(11, 10, 10, 10), [1], [1]), 'retire')


if __name__ == '__main__':
    unittest.main()
