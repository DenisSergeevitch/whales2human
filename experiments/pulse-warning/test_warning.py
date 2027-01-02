"""Artificial histories exercise the issue deadline and target vetoes."""
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from fixed import load
from warn import choose, offer, prediction, possible
from open_top import check
from score import hit, difference
from prefix import resampling


def train(station,end):
    return p.Train(station,tuple(end-k for k in (30000,20000,10000,0)),np.zeros(2),10000)


def marks(*samples):
    return np.array([[i,0.,0.] for i in samples]).reshape(-1,3)


class TestWarning(unittest.TestCase):
    def setUp(self):
        self.t = train('C',200000)
        self.w = train('A',199040)
        self.sites = {'C':[self.t],'A':[self.w]}

    def test_sixty_ms_boundary(self):
        w,c = choose(self.t,self.sites,None)
        self.assertIs(w,self.w)
        self.assertEqual(c,(1,0,0))
        self.sites['A']=[train('A',199041)]
        self.assertIsNone(choose(self.t,self.sites,None)[0])

    def test_earliest_and_ties(self):
        self.sites['B']=[train('B',195000)]
        self.assertEqual(choose(self.t,self.sites,None)[0].station,'B')
        self.sites['D']=[train('D',195000)]
        self.assertEqual(choose(self.t,self.sites,None)[0].station,'B')
        self.sites['B'].append(train('B',190000))
        self.assertEqual(choose(self.t,self.sites,None)[0].station,'D')
        self.assertEqual(choose(self.t,self.sites,None)[1][-1],1)

    def test_no_future_position(self):
        x = {b:np.zeros((20,3)) for b in self.sites}
        self.assertFalse(possible(self.t,self.w,x))
        x['A'][:,0]=80.
        self.assertTrue(possible(self.t,self.w,x))
        x['A'][11]=0
        self.assertFalse(possible(self.t,self.w,x))
        x['A'][11,0]=80.
        for v in x.values():
            v[13:] = 1e10
        self.assertTrue(possible(self.t,self.w,x))

    def test_offer_and_exact_lead(self):
        r = prediction('test',self.t,self.sites,None,{'A':marks(209040)},p)
        self.assertEqual((r['issue'],r['forecast']),(209200,210000))
        self.assertEqual(hit(dict(r,top=210000)),1)
        self.assertEqual(hit(dict(r,top=209999)),0)
        self.assertEqual(hit(dict(r,top=210064)),1)
        self.assertEqual(hit(dict(r,top=210065)),0)
        self.assertEqual(hit(dict(r,top=210000),latency=161),0)

    def test_too_early_blocks_next(self):
        for prefix,label in [((), 'absent'),((3000,10000),'short'),
                             ((7900,10000),'irregular'),((8000,),'issued')]:
            m = marks(*(self.w.end+x for x in prefix))
            self.assertEqual(offer(self.t,self.w,m,p)['state'],label)

    def test_no_favouring_a_later_candidate(self):
        self.sites['B']=[train('B',195000)]
        r = prediction('test',self.t,self.sites,None,{'B':marks(),'A':marks(209040)},p)
        self.assertEqual((r['station'],r['state']),('B','absent'))
        self.assertFalse(hit(dict(r,top=210000)))
        self.assertTrue(hit(dict(r,top=210000),'median'))

    def test_pending_anchor_if_witness_already_heard(self):
        w = train('B',188000)
        r = offer(self.t,w,marks(198000),p)
        self.assertEqual(r['issue'],self.t.end+160)

    def test_outcome_needs_first_and_top(self):
        x = dict(day='test',target='C',anchor=200000,x='0',y='0')
        top = np.array([210000])
        self.assertEqual(check(x,marks(203000,210000),top,p)['state'],'early')
        self.assertEqual(check(x,marks(209983,210000),top,p)['state'],'unconfirmed')
        self.assertEqual(check(x,marks(209984),top,p)['state'],'confirmed')
        self.assertEqual(check(x,marks(),top,p)['state'],'missing')

    def test_comparator_reselected(self):
        test = np.array([[.7,.6,.1,.4,.8],[.45,.10,.25,.48,.0]])
        np.testing.assert_allclose(difference(test),[.1,-.03])
        self.assertAlmostEqual(difference(test.mean(axis=0)),.135)

    def test_resampling(self):
        resampling()


if __name__=='__main__':
    d,p = load(Path(sys.argv.pop(1)),['detect','predict'])
    unittest.main()
