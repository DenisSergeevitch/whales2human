"""Targeted regression cases for turn boundaries, holdout and conditional forecasts."""
import sys
import unittest
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyze as a
import screen as s


def mark(i, kind='5R1', day='1', **kw):
    m = s.Mark(i,day,'tag','rec','1',i,'A','w',kind,True,'1',3,i*2*s.S,
               s.S,(s.S//2,s.S//2),3.,i)
    return replace(m, **kw)


def forecasts(runs, pooled=False):
    priors, blocks, _ = a.arrange(runs,{})
    events = a.events(blocks, [[m.kind for m in r] for r in blocks])
    return a.score(events, priors, ['1+1+3','5R1','5R2'], pooled, True)


class Tests(unittest.TestCase):
    def test_pause_and_boundaries(self):
        for dt, ok in [(0,False),(1,True),(3*s.S,True),(3*s.S+1,False)]:
            self.assertEqual(not s.boundary(mark(0),mark(1,t=s.S+dt),{}),ok)
        for kw in (dict(rec='r2'),dict(day='2'),dict(tag='t2'),dict(who='B'),
                   dict(bout='9'),dict(ipi=3.11),dict(index01=2)):
            self.assertTrue(s.boundary(mark(0),mark(1,**kw),{}))
        run, _ = s.segments([mark(0),mark(1,reason='unknown'),mark(2,index01=1)],{},False)
        self.assertEqual(list(map(len, run)),[1,1])
        self.assertFalse(s.boundary(mark(0),mark(1),{(0,1,'w'):[s.S]},True))
        self.assertTrue(s.boundary(mark(0),mark(1),{},True))

    def test_disputed(self):
        self.assertEqual(s.overlaps([mark(0),mark(1,t=0),mark(2)]),{0,1})
        self.assertEqual(s.conflicts([mark(0),mark(1,tag='other'),mark(2,day='3')]),[(0,1)])
        self.assertEqual(s.overlaps([mark(0,gaps=()),mark(4),mark(6)]),{0,4})

    def test_forward(self):
        train = [mark(0),mark(1,'5R2')]
        test = [mark(i,kind,'2') for i,kind in enumerate(['5R1','5R2','5R1','5R2'],10)]
        future = [mark(i,'5R2','3') for i in range(30,36)]
        other = [mark(i,'5R1','1',who='B',tag='other') for i in range(3,7)]
        pred = forecasts([train,test])
        self.assertEqual(pred,forecasts([train,other,test,future])[:3])
        self.assertEqual(pred[0],forecasts([train,test[:2]])[0])
        self.assertEqual(pred[0]['B'], pred[2]['B'])
        self.assertEqual(pred[1]['A'], pred[1]['B'])
        self.assertEqual(pred[0]['n'],2)
        self.assertAlmostEqual(2**-pred[0]['conditional_A'], .75)
        self.assertEqual(pred[2]['P'], pred[2]['G'])
        self.assertNotEqual(forecasts([train,other,test],True)[0]['B'],pred[0]['B'])

    def test_position_discriminates_if_supported(self):
        train = [mark(0),mark(1),mark(2,'5R2')]
        test = [mark(3,day='2'),mark(4,day='2'),mark(5,'5R2','2')]
        rows = forecasts([train,test])
        self.assertTrue(all(r['different'] and r['both'] and r['P'] < r['M'] for r in rows))
        self.assertEqual(rows[0]['prior_position'],1)
        self.assertEqual(rows[0]['prior_gap'],2)

    def test_unsupported_errors_are_missing(self):
        groups = list(a.summaries(forecasts([[mark(0),mark(1)],
                                          [mark(2,day='2'),mark(3,day='2')],
                                          [mark(4,day='3'),mark(5,'5R2','3')]])))
        for r in groups:
            for m in a.MODELS:
                absent = r['sample'] == 'conditional' or r['n'] == 0
                self.assertEqual(r['miss_'+m] is None, absent)

    def test_uniform_orders(self):
        size, seq = a.permutations([['a','a','b'],['x','y'],['h']])
        vals = list(seq)
        self.assertEqual(size,6)
        self.assertEqual(len(set(vals)),size)
        self.assertTrue(all(sorted(x[0])==['a','a','b'] for x in vals))
        self.assertIsNone(a.contrasts([])['destination'])


if __name__ == '__main__':
    unittest.main()
