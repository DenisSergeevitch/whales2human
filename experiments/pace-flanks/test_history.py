"""Synthetic checks for time support and choice of comparison."""
from itertools import combinations
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from history import Option, Point, Task, bounds, measure, nearest, pack, raw
from capacity import active, centres, code, sweep, switch, switches, time_at


def fake(f=151.):
    marks = np.arange(320)+.25
    vectors = np.tile(raw.arrows(0.,0.),(len(marks),1))
    return Task(1,'demo','set',f,f+1,320.,90.,0.,[(f,f+1)],np.array([]),marks,vectors)


def options(starts):
    return [Option(j,t,t+10,abs(5-t),Point(1,0.,0.,(j%7-3)/10))
            for j,t in enumerate(starts)]


class TestHistory(unittest.TestCase):
    def test_greedy_by_distance_can_block_the_middle(self):
        choices = options([0,5,10,20])
        self.assertEqual(len(pack(choices,True)),2)
        self.assertEqual([q.left for q in pack(choices,False)],[0,10,20])

    def test_bounds_by_enumeration(self):
        rng = np.random.default_rng(714)
        for _ in range(20):
            choices = options(rng.integers(0,80,19))
            triples = [sum(v.mark.Y for v in part)/3 for part in combinations(choices,3)
                       if all(x.right<=y.left or y.right<=x.left for x,y in combinations(part,2))]
            np.testing.assert_allclose(bounds(choices),(min(triples),max(triples)),atol=1e-12)

    def test_only_history_selects_without_later_readout(self):
        target = Point(1,0.,0.,.1)
        a = Point(1,.05,.05,.05)
        b = Point(2,.051,0.,.02)
        c = Point(3,0.,0.,None)
        self.assertEqual(nearest(target,[a,b,c],True)[1],a)
        for y in [None,-.1,.2]:
            self.assertEqual(nearest(target,[a,b,c._replace(Y=y)],False)[1].slot,3)

    def test_contact_and_exact_coda_end(self):
        task = fake(200.)
        self.assertTrue(task.clean(152.))
        self.assertFalse(task.clean(np.nextafter(152.,np.inf)))
        self.assertTrue(task.clean(248.))
        task.codas.append((216.,217.))
        self.assertFalse(task.clean(248.))
        self.assertTrue(task.clean(np.nextafter(248.,np.inf)))

    def test_switches(self):
        t = fake().times
        lo,hi = code(31.),code(320.)
        for edge in [lambda a:a-31,lambda a:((a+.9234)+1)+15]:
            for equality in [True,False]:
                test = np.greater_equal if equality else np.greater
                for j,x in zip(switches(lo,hi,t,edge,equality),t):
                    if j>lo:
                        self.assertFalse(test(edge(time_at(j-1)),x))
                    if j<hi:
                        self.assertTrue(test(edge(time_at(j)),x))
                    self.assertEqual(j,switch(lo,hi,lambda a:test(edge(a),x)))

    def test_gate_inside_fixed_middle(self):
        t = np.arange(90.,101.)
        v = fake().vectors[:len(t)]
        rays = list(centres(t,v,raw.arrows(90.,0.),90.,code(100.5),code(104.)))
        self.assertEqual(len(rays),1)
        self.assertEqual(rays[0][:2],(code(101.)+1,code(102.)+1))
        for a in [101.,time_at(code(101.)+1),102.,time_at(code(102.)+1)]:
            self.assertEqual(len(list(active(rays,code(a)))),
                             len(list(raw.directions(t,v,a,90.,0.))))

    def test_azimuth_suppression_can_end(self):
        rays = [(0,5,'a',0.,0.),(0,8,'b',12.,0.),(0,8,'c',26.,0.)]
        self.assertEqual([g for g,b in active(rays,4)],['a','c'])
        self.assertEqual([g for g,b in active(rays,5)],['b'])

    def test_entire_regular_train(self):
        task = fake()
        picks = sweep(task,measure(task,task.f))
        for mode in ('full','past','clear'):
            self.assertEqual(picks[1][mode],[31.,79.,199.])


if __name__=='__main__':
    unittest.main()
