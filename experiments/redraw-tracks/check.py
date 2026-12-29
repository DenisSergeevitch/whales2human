"""Small checks without the recordings. Use the same environment as refit.py."""
from itertools import combinations, product
from pathlib import Path
import sys
import unittest
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from screen import Marks, thin, gap, vote, qualify, directions, measurement, sample
from result import upper, changed
from files import capacity_bound
from refit import partition, marked


class Checks(unittest.TestCase):
    def test_thin(self):
        np.testing.assert_array_equal(thin(np.array([0.,.12,.21,.34])),[0.,.34])

    def test_gap(self):
        self.assertEqual(gap(np.array([9.,10.,15.,17.]),10.,1.),1)
        self.assertEqual(gap(np.array([9.,12.,15.,19.]),10.,1.),1)
        self.assertEqual(gap(np.array([9.,12.,15.1,19.1]),10.,1.),0)

    def test_assignment(self):
        self.assertEqual(vote(np.array([-1,-1,2,1])),(1,1))
        self.assertEqual(vote(np.array([-1,-1])),(-1,0))
        self.assertTrue(partition(np.array([0,0,-1,3]),np.array([1,1,-1,2])))
        self.assertFalse(partition(np.array([0,0,3]),np.array([1,2,3])))
        self.assertFalse(partition(np.array([0,-1,2]),np.array([0,1,2])))
        self.assertFalse(partition(np.array([-1,2]),np.array([-2,2])))

    def test_candidates_are_necessary(self):
        # Vary all six before and after flags and the new T flag independently.
        for b0,t0,w0,b,t,w,new in product((0,1),repeat=7):
            h,candidate,lost=qualify((b0,t0,w0),(b,t,w))
            if h:
                first=f'{b0}{t0}{w0}'
                fixed=changed(first,f'{b}{t}{w}')
                self.assertEqual(fixed,lost)
                if fixed!=changed(first,f'{b}{new}{w}'):
                    self.assertTrue(candidate)

    def test_open_end(self):
        self.assertEqual(gap(np.array([19.,22.,25.]),20.,1.),1)
        self.assertEqual(gap(np.array([19.,22.,25.001]),20.,1.),0)

    def test_two_directions(self):
        b=np.arange(0,33)+.25
        c=b+.5
        t=np.sort(np.r_[b,c])
        az=np.radians(np.tile([0.,4.],len(b)))
        u=np.column_stack((np.cos(az),np.sin(az),np.zeros(len(t))))
        x=Marks(t,u,np.tile([0,1],len(b)))
        (g,m),=directions(x,15)
        self.assertEqual(measurement(x,15,g,m)[0],(0,0,0))
        self.assertEqual(measurement(x,15,g,m,True)[0],(1,1,0))
        merged=x._replace(label=np.zeros(len(t),int))
        self.assertEqual(measurement(merged,15,g,m,True)[0],(1,0,0))
        self.assertEqual(len(measurement(x,15,g,m,True)[3]),5)

    def test_match(self):
        d=np.array([[.25],[1.25],[2.25],[3.25]],dtype='f4')
        codes=np.array([0,-1,1,0])
        np.testing.assert_array_equal(marked(d,codes,[.25,2.25]),[0,1])
        with self.assertRaises(AssertionError):
            marked(d,codes,[.2])

    def test_draw(self):
        self.assertEqual(sample([]),[])
        fake=[dict(station='A',recording='r',start=90,index=k,candidate=1) for k in range(100)]
        a=sample(fake)
        self.assertEqual(a,sample(fake[::-1]))
        self.assertEqual(len({r['index'] for r in a}),48)

    def test_capacity(self):
        files=[(1,1),(2,0),(3,2),(3,2),(6,6),(9,4)]
        from collections import Counter
        for cost in range(25):
            exact=max(sum(l for m,l in choice) for n in range(7)
                      for choice in combinations(files,n) if sum(m for m,l in choice)<=cost)
            self.assertEqual(capacity_bound(Counter(files),cost),exact)

    def test_upper_bound(self):
        for size in range(1,10):
            for n in range(size+1):
                draws=list(combinations(range(size),n))
                for r in range(n+1):
                    largest=max(k for k in range(size+1)
                                if 20*sum(sum(i<k for i in draw)<=r for draw in draws)>=len(draws))
                    self.assertEqual(upper(size,n,r),largest)
        self.assertEqual([upper(1890,48,r) for r in [0,1,2]],[112,177,235])
        self.assertEqual(upper(0,0,0),0)
        with self.assertRaises(ValueError):
            upper(3,4,2)


if __name__=='__main__':
    unittest.main()
