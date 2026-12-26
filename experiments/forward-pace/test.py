"""Invented tracks only. Boundary rules and exact assignment checks."""
import sys
import unittest
from dataclasses import replace
from datetime import datetime, timedelta
from decimal import Decimal as D
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tracks import Track, Issue, choose, clear, distinct, issue, match
from score import summary

T = datetime(2024, 1, 7, 23, 51)


def track(k, x, angle=0, pace=-.5):
    p = (D(x), D(20))
    return Track(k, k, 30, 90, D(angle), pace, pace, 0, (p,), p)


B, A = track(1, '5'), track(2, '6', 15, -.2)
I = Issue('2022', T, B, A, -.5, None)


def span(*items):
    return {T+timedelta(seconds=s):v for s,v in items}


class Tests(unittest.TestCase):
    def test_clearance(self):
        self.assertIsNone(clear(()))
        self.assertIsNone(clear(((D('4.3'),20),(D('9'),20))))
        self.assertEqual(clear(((D(5),12),(D(6),6))), (5,12))
        self.assertIsNone(clear(((D(5),12),(D(6),7))))

    def test_trace(self):
        self.assertFalse(distinct(A,track(3,'5.700')))
        self.assertTrue(distinct(A,track(3,'5.699')))
        self.assertTrue(distinct(A,replace(B,peaks=B.peaks+((D('5.88'),4),))))
        self.assertFalse(distinct(A,replace(B,peaks=B.peaks+((D('5.881'),4),))))

    def test_pair(self):
        self.assertEqual(choose(B,[B,A],D('.3')),A)
        self.assertEqual(choose(B,[B,replace(A,bearing=D('345.1'))],D('.3')),'bearing')
        self.assertEqual(choose(B,[B,replace(A,start=31)],D('.3')),'overlap')
        self.assertEqual(choose(B,[B,A,track(9,'5.099')],D('.3')),'collision')
        self.assertEqual(choose(B,[B,replace(A,num=4),A],D('.3')),A)

    def test_past(self):
        self.assertFalse(issue('2022',span((-600,[A]),(0,[B,A])))[0])
        t = issue('2022',span((-601,[A]),(0,[B,A]),(900,[A])))[0]
        self.assertEqual(t[0].c,A.log)
        self.assertEqual(t[0].week,'2024-01-01')
        self.assertIsNone(t[0].donor)

    def test_displacement(self):
        t = issue('2022',span((-601,[A]),(0,[A,B]),(86400,[A,B])))[0]
        self.assertEqual(t[2].donor,(B.best[0],0))

    def test_first(self):
        x = span((720,[B]),(1200,[A]),(5300,[track(4,'5.100')]),(5400,[B]))
        self.assertEqual(match(I,x)[0],'no_match')
        self.assertEqual(match(I,x,shift=60),('unique',B))
        self.assertEqual(match(I,span((-900,[B])),direction=-1),('unique',B))
        self.assertEqual(match(I,span((900,[B,track(4,'4.901')]),(1800,[B])))[0],'ambiguous')

    def test_losses_and_identification(self):
        j=replace(I,b=replace(B,line=3))
        self.assertEqual(match(I,{}),('no_rows',None))
        self.assertEqual(match(I,span((800,[replace(B,best=None)])))[0],'no_clear')
        h,q,*_ = I.forecasts()
        for y,sgn in [(h,-1),(q,1)]:
            r=summary([I,j],{I.key:('unique',replace(B,log=y)),j.key:('no_rows',None)})
            self.assertAlmostEqual(r['gain'],sgn*6)
            self.assertEqual(r['replace'],1)
            self.assertAlmostEqual(sum(r['bounds']),sgn*6)


class AssignmentTests(unittest.TestCase):
    def test_one_target_cannot_help_twice(self):
        import numpy as np
        from relink import solve
        from audit import optimal
        # Independently each would take column zero. The best legal sum is 12, not 17.
        costs = np.array([[9.,2.,1.],[8.,3.,-2.]])
        edges = {i:{j:(v,0,1) for j,v in enumerate(row)} for i,row in enumerate(costs)}
        lo,hi,choice,number = optimal(edges)
        self.assertEqual((lo,hi,number),(0.,12.,6))
        self.assertEqual(choice,{0:0,1:1})
        self.assertAlmostEqual(solve(costs)[0],lo)
        self.assertAlmostEqual(solve(-costs)[0],-hi)

    def test_ties_and_blocked_columns(self):
        import numpy as np
        from relink import first_minimum
        costs = np.array([[1.,1.,1.],[1.,np.inf,np.inf]])
        self.assertEqual(list(first_minimum(costs)),[1,0])

    def test_tiny_graphs(self):
        import itertools
        import numpy as np
        from audit import optimal
        from relink import first_minimum
        from weights import components
        for flags in itertools.product([0,1],repeat=6):
            include = np.eye(3,dtype=bool)
            include[~include] = flags
            vals = np.arange(9).reshape((3,3))%5
            feasible = [v for v in itertools.permutations(range(3))
                        if all(include[i,j] for i,j in enumerate(v))]
            solutions = [(sum(vals[i,j] for i,j in enumerate(v)),v) for v in feasible]
            edges = {i:{j:(vals[i,j],vals[i,j],1) for j in range(3) if include[i,j]}
                     for i in range(3)}
            lo,hi,choice,num = optimal(edges)
            self.assertEqual((lo,hi,num),(min(solutions)[0],max(solutions)[0],len(feasible)))
            self.assertEqual(np.prod(list(components(edges))),num)
            self.assertEqual(tuple(choice.values()),min(solutions)[1])
            self.assertEqual(tuple(first_minimum(np.where(include,vals,np.inf))),min(solutions)[1])


if __name__ == '__main__':
    unittest.main()
