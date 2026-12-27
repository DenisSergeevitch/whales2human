"""Synthetic checks for paired_calibration.py."""
from fractions import Fraction as F
from pathlib import Path
import runpy
from types import SimpleNamespace as NS
import unittest

mod = runpy.run_path(str(Path(__file__).with_name('paired_calibration.py')))
D = mod['D']


class Calibration(unittest.TestCase):
    def test_timing(self):
        ctx = mod['ctx']
        t = ctx['tick'](NS(end=D('13.999')))
        self.assertEqual(t, 149)
        marks = [NS(line=i, start=D(s)) for i, s in enumerate(('14.9', '14.91', '19.9', '19.91'))]
        self.assertEqual(mod['later'](NS(t=t), marks), [(1, '14.91'), (2, '19.9')])
        data = ctx['np'].arange(200, dtype=float)
        data[150:] *= -1
        self.assertEqual(ctx['window'](data[:150], t), 40)
        self.assertEqual(ctx['window'](data, t+50), -40)
        data[170] = float('nan')
        self.assertIsNone(ctx['window'](data, t+50))

    def test_rotation(self):
        def case(start, line, flag):
            return mod['Case']('078a', None, NS(start=start, line=line), 0, flag, (), 0)
        rows = [case(2, 1, True), case(1, 3, True), case(1, 2, False)]
        self.assertEqual([(z.b.line, z.rotated) for z in mod['rotate'](rows)],
                         [(2, True), (3, False), (1, True)])
        self.assertTrue(mod['rotate'](rows[:1])[0].rotated)

    def test_control(self):
        z = NS(history=(1, -.2, .5), y=-.09)
        classify = mod['classify']
        self.assertEqual(classify(z), (True, True))
        self.assertEqual(classify(z, threshold=.1), (True, False))
        self.assertEqual(classify(z, True, .1), (True, True))
        z.history = (1, 1, .5)
        self.assertEqual(classify(z), (False, True))
        self.assertEqual(classify(z, True), (False, False))

    def test_training(self):
        records = [('a', (False, True, True, False)), ('b', (False, False, False, True)),
                   ('c', (False, True, True, True)), ('c', (True, False, True, False))]
        first, empty = mod['fold'](records, 'c', 2)
        self.assertEqual(first, (F(1,2), F(2,3), F(1,2), F(1,10), F(1,5), F(1,3)))
        self.assertEqual(empty[:2], (F(1,2), F(1,2)))
        self.assertEqual(mod['fit']([records[0][1]])(False, False, True)[:2], (F(3,4),)*2)

    def test_weighting(self):
        avg = mod['average']
        zero, one = (F(0),), (F(1),)
        self.assertEqual(avg([avg([zero]*8), one, one]), (F(2,3),))
        self.assertEqual(avg([zero]*8+[one]*2), (F(1,5),))

    def test_verdict(self):
        rows = [NS(date=d, flag=f) for d in mod['DATES'] for f in (True, False)]*7
        score = (F(20,100), F(19,100)) + (F(1),)*4
        tie = (F(1),)*6
        decide = mod['verdict']
        self.assertEqual(decide(rows[:-6], score, tie, [score]), 'insufficient')
        self.assertEqual(decide(rows, score, tie, [score]), 'candidate')
        self.assertEqual(decide(rows, score, tie, [tie]), 'inconclusive')
        self.assertEqual(decide(rows, score, score, [score]), 'inconclusive')
        self.assertEqual(decide(rows, score[:-1]+(score[1],), tie, [score]), 'retire')
        self.assertEqual(decide(rows, tie, tie, []), 'retire')


if __name__ == '__main__':
    unittest.main()
