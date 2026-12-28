"""Check the delayed activation time independently of the planting score."""
from pathlib import Path
from runpy import run_path
from types import SimpleNamespace
import sys
import unittest
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from published import delayed, fitted, Clock, Delayed, reader, position


class Waiting(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.h=SimpleNamespace(**run_path(str(reader().checked_parent())))

    def compare(self,t):
        a=self.h.Whale(t,np.zeros(len(t)),[])
        k=fitted(a,'kept')
        d=delayed(self.h,a,k)
        keep,steps=self.h.follow(t)
        for u in np.r_[t,t+.125,np.nextafter(t,-np.inf)]:
            expected=k.phase(u)
            if expected is not None:
                j=len(keep)-1
                while t[keep[j]]>u:
                    j-=1
                while steps[j]!=0:
                    j-=1
                if np.count_nonzero(t[keep[j]:]<=u)<4:
                    expected=None
            self.assertEqual(d.phase(u),expected)
        return k,d

    def test_numpy_position_matrix(self):
        b=np.full(30,37.,dtype='f4')
        a=np.angle(np.exp(1j*np.radians(b)).mean())
        row=(3,1234.56,200.)
        p=np.asarray([row],float)[0]
        expected=[p[1]*np.cos(a),p[1]*np.sin(a),p[2]]
        np.testing.assert_array_equal(position(row,a,True),expected)
        self.assertGreater(np.linalg.norm(position(row,a,False)-expected),1e-6)

    def test_first_four(self):
        k,d=self.compare(np.array([0,.5,1,1.5,2.]))
        self.assertIsNotNone(k.phase(1.1))
        self.assertIsNone(d.phase(1.1))
        self.assertEqual(d.phase(1.5),0.)
        self.assertIsNone(d.phase(2.5))

    def test_short(self):
        k,d=self.compare(np.array([0.,1.,2.]))
        self.assertIsNone(d.phase(2.))

    def test_no_fallback(self):
        x=np.array([0.,.5,.75])
        k=Clock(x,x,np.array([np.nan,.5,.25]))
        d=Delayed(k,np.array([0.,0.,1.5]))
        self.assertIsNotNone(d.phase(.7))
        self.assertIsNone(d.phase(.8))

    def test_gaps_and_run_restarts(self):
        rng=np.random.default_rng(381727)
        for _ in range(32):
            self.compare(np.cumsum(rng.choice([.1,.45,.5,.55,.75,1.,1.5,4.],50)))


if __name__=='__main__':
    unittest.main()
