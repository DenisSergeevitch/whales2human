"""Small boundary and algebra checks. No recording tables needed."""
from pathlib import Path
import sys
import unittest
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from windows import Case, anchors, clock, disjoint, integrated, tick, valid, week
from run import state, pack, fit, evaluate, weights
from sensitivity import pack as expected, fitted_counts


class TestGrid(unittest.TestCase):
    def test_start(self):
        self.assertTrue(valid(6000,None,30000))
        self.assertTrue(valid(24000,14999,30000))
        self.assertFalse(valid(24000,15000,30000))
        self.assertFalse(valid(24001,None,30000))
        self.assertFalse(valid(5999,None,30000))
        self.assertEqual(clock(tick('60.00'),730),(12,14))
        self.assertEqual(clock(tick('60.01'),730),(12,15))

    def test_week(self):
        self.assertEqual(week('test.19700107T235959Z')[0],0)
        self.assertEqual(week('test.19700108T000000Z')[0],1)

    def test_touch(self):
        self.assertTrue(disjoint(0,20,20,35))
        self.assertFalse(disjoint(0,21,20,35))
        self.assertFalse(disjoint(10,11,7,15))

    def test_anchors(self):
        t,gap=24065,625
        length=53300
        bouts=[(t,27000,gap),(38000,40123,510)]
        times,pair,n=anchors(t,gap,length,bouts,107)
        # Alternative interval test by explicit sets of bins and clipped boundaries.
        j,a=clock(t,gap)
        masks={}
        for k in range(-120,121):
            if not 6000<=t+500*k<=length-6000:
                continue
            cells=set(range(j+k-8,a+k+4))
            if cells.intersection(range(j-8,a+4)):
                continue
            if not any(cells.intersection(range(s//500,-(-(e+3000)//500))) for s,e,_ in bouts):
                masks[j+k]=cells
        self.assertEqual(n,len(masks))
        admissible=[q for q in masks if any(masks[q].isdisjoint(p) for p in masks.values())]
        self.assertEqual(admissible,list(times))
        np.testing.assert_array_equal(pair,[[masks[i].isdisjoint(masks[k]) for k in times] for i in times])

    def test_integral(self):
        w=np.arange(48,dtype=float)**2
        # The clock only jumps at integer hundredths. Average over all midpoints.
        t=np.arange(6000,17300-6000)+.5
        j=(t//500).astype(int)
        a=np.ceil((t+625+270)/500).astype(int)
        truth=np.array([w[j-4].mean(),w[j-8].mean(),w[a].mean()])
        np.testing.assert_allclose(integrated(w,17300,625),truth,rtol=1e-13)

    def test_states(self):
        examples=[(0,0),(2,3),(2,2),(3,2),(8,10),(8,8),(8,4)]
        self.assertEqual(list(map(state,examples)),list(range(7)))

    def test_weights(self):
        control=np.array([[2.,3.,1.],[2.,2.,1.]])
        d=np.array([[1.,0.,.5],[0.,1.,.25],[2.,4.,2.]])
        c=Case(2023,'sample',0,'0',6000,False,np.array([8.,5.,5.]),np.ones(3),
               (5,5),2,control,d)
        x=pack([c])
        v=weights(fit(x[:9].reshape(3,3)))
        np.testing.assert_allclose(-v[0,:2],[.5,.25])
        mse,ratio,rate=evaluate(x,v)
        for k,model in enumerate(v):
            np.testing.assert_allclose(mse[k],np.mean((d@model)**2),atol=1e-12)
            y=expected(c.cue,control,v)[k+1]
            self.assertAlmostEqual(rate[k],(5-y)/20)
            self.assertAlmostEqual(ratio[k],100*(5/y-1))

    def test_negative_zero(self):
        # Reference total seven, minus the excess of ten over three.
        v=weights(np.array([.5,.25]))
        actual=fitted_counts(np.array([[1,1,5]]),np.array([[10,10,7]]),np.array([3]),v)
        np.testing.assert_array_equal(actual[0,1:3],[0.,0.])

    def test_floor_before_summing(self):
        v=weights(np.array([.5,.25]))
        result=expected(np.array([0.,0.,2.]),np.array([[12.,6.,1.]]),v,True)
        np.testing.assert_array_equal(result,[2.,0.,0.,0.,1.])


if __name__=='__main__':
    unittest.main()
