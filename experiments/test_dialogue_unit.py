"""Run with python3 -IB experiments/test_dialogue_unit.py."""
from dataclasses import replace
from decimal import Decimal as D
from itertools import product
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dialogue_unit as du
import dialogue_audit as audit


R = 'sw061b_demo'


def call(j, role, t, gaps=('.1', '.2', '.1', '.1')):
    return du.Call(j, R, role, D(t), tuple(map(D, gaps)))


def trials(rows, bad=None):
    return du.select({R: rows}, bad or {})[0]


def case(a,b,y):
    return du.Turn(R,(1,2,3),1,D(1),(0.,0.,0.),a,b,y)


class TestDialogue(unittest.TestCase):
    def setUp(self):
        self.a = call(1,1,0)
        self.b = call(2,2,4)
        self.c = call(3,1,'8.5')

    def test_half_second_prefix(self):
        self.assertEqual(self.a.bin(), 2)
        self.assertEqual(call(1,1,0,('.25','.25')).bin(),1)
        self.assertEqual(call(1,1,0,('.25','.250001')).bin(),0)
        self.assertEqual(call(1,1,0,('.1','.2','.1','.100001')).bin(),1)

    def test_open_and_closed_endpoints(self):
        a,b,c = self.a,self.b,self.c
        self.assertEqual(trials([a,b,c])[0].y,1)
        self.assertFalse(trials([a,call(2,2,'4.000001'),c]))
        self.assertFalse(trials([a,b,call(3,1,'8.500001')]))
        self.assertFalse(trials([a,b,call(3,1,'4.5')]))
        self.assertEqual(trials([a,b,call(3,2,'4.500001')])[0].y,0)

    def test_do_not_skip(self):
        self.assertFalse(trials([self.a,self.b,call(3,3,6)]))
        self.assertFalse(trials([self.a,self.b,self.c],{('sw061b',2):'credit'}))
        self.assertFalse(trials([self.a,self.b,call(4,2,'4.4'),self.c]))

    def test_history(self):
        # Exactly -8 included, earlier not, tied/flagged history removed.
        history = [call(7,1,'-8.01'),call(8,2,'-8'),call(9,3,'-7'),call(10,1,'-6')]
        t = trials(history+[self.a,self.b,self.c],{('sw061b',10):'tie'})[-1]
        self.assertEqual(t.history,(0,.25,.25))

    def test_forecast_not_future_clicks(self):
        t = trials([self.a,self.b,self.c])[0]
        u = trials([self.a, replace(self.b,gaps=self.b.gaps+(D('1'),)),
                    call(3,2,6,('.25',))])[0]
        for model,x in du.designs([t,u]).items():
            np.testing.assert_equal(x[0],x[1],err_msg=model)
        self.assertNotEqual(t.y,u.y)

    def test_disjoint(self):
        t = case(0,0,1)
        ts = [replace(t,lines=(i,i+1,i+2)) for i in range(1,5)]
        self.assertEqual(du.disjoint(ts),[ts[0],ts[3]])

    def test_rotate_only_product_within_stratum(self):
        t,u,v = case(0,1,0),case(2,2,1),replace(case(1,2,1),order=0)
        d = du.designs([t,u,v])
        k = d['separate'].shape[1]
        np.testing.assert_equal(d['decoy'][:,:k],d['separate'])
        np.testing.assert_equal(d['decoy'][2],d['joint'][2])
        self.assertFalse(np.array_equal(d['decoy'][0],d['joint'][0]))

    def test_balanced_xor(self):
        rows = [case(a,b,int(a!=b)) for a,b in product((0,2),repeat=2)]*30
        x = du.designs(rows)
        y = np.array([t.y for t in rows])
        np.testing.assert_allclose(du.fit(x['separate'],y),0,atol=1e-10)
        z = x['joint']@du.fit(x['joint'],y)
        self.assertTrue(np.all(z*(2*y-1)>1))
        self.assertEqual(du.support(rows)['flexible'],1)

    def test_balanced_main_effect(self):
        rows = [case(a,b,int(a==2)) for a,b in product((0,1,2),repeat=2)]*10
        x = du.designs(rows)
        y = np.array([t.y for t in rows])
        logits = [x[k]@du.fit(x[k],y) for k in ('joint','separate')]
        np.testing.assert_allclose(*logits,atol=1e-10)
        self.assertEqual(du.support(rows)['flexible'],0)

    def test_six_cell_cycle(self):
        y = np.eye(3,dtype=int)
        m = y+np.roll(y,1,axis=0)
        self.assertTrue(audit.alternate_cycle(m,y))
        self.assertEqual(len(list(audit.feasible(m,y))),2)
        self.assertFalse(audit.alternate_cycle(y,y))
        self.assertEqual(len(list(audit.feasible(y,y))),1)

    def test_exact_extrema(self):
        ts = [case(1,2,0),case(1,2,1)]
        p = {'separate':np.array([.5,.5]),'joint':np.array([.75,.25])}
        r = audit.bounds(ts,p)
        self.assertEqual(r['flexible'],0)
        np.testing.assert_allclose(r['exact_interval'],[-1,np.log2(1.5)])

    def test_no_training_on_later_panel(self):
        dev = [case(a,b,int(a==b)) for a,b in product((0,1,2),repeat=2)]
        later = [replace(t,rec='sw103a_x') for t in dev]
        _,p = du.predict(dev+later,du.DEV,du.LATER)
        _,q = du.predict(dev+[replace(t,y=1-t.y) for t in later],du.DEV,du.LATER)
        for name in p:
            np.testing.assert_allclose(p[name],q[name])


if __name__ == '__main__':
    unittest.main()
