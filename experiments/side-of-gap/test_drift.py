"""Synthetic controls and frozen counts for T-4687."""
import contextlib
import io
from pathlib import Path
from types import SimpleNamespace
import sys
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from calls import flags,silence
from linked import compare,pair
from motion import heading
import score
import score_calls


def vectors(b):
    angle = np.radians(b)
    return np.column_stack((np.cos(angle),np.sin(angle),np.zeros(len(angle))))


class TestDrift(unittest.TestCase):
    def test_tangent_rotates_and_time_reversal_changes_sign(self):
        t = np.arange(10)*.5
        v = vectors(np.linspace(179,181,10))
        g = np.array([-1.,0.,0.])
        b = heading(t,v,g)
        np.testing.assert_allclose(g@b,0.,atol=1e-12)
        np.testing.assert_allclose(heading(t,v[::-1],g), -b,atol=1e-12)
        self.assertLess(b[1,0],-.999)
        self.assertGreater(b[2,1],.999)

    def test_neutral(self):
        t = np.arange(10)*.5
        v = vectors([0.]*len(t))
        np.testing.assert_array_equal(heading(t,v,v[0]),np.zeros((3,2)))

    def test_unique_time_on_both_sides(self):
        self.assertEqual(list(pair(np.array([0.,.006]),np.array([.005]))),[('ambiguous',None)])
        self.assertEqual(list(pair(np.array([0.]),np.array([.005,.006]))),
                         [('ambiguous',None),('ambiguous',None)])
        self.assertEqual(list(pair(np.array([0.]),np.array([.015,1.]))),
                         [('paired',0),('unmatched',None)])

    def test_angles_after_timing(self):
        x = SimpleNamespace(time=np.arange(5.),unit=vectors([0.,3.,-9.,10.,30.]))
        g = x.unit[0]
        basis = np.array([[0,0],[1,0],[0,1]])
        self.assertEqual(compare(x,x.time,g,basis),[5,0,0,1,2,1,1,0,0,0])

    def test_two_halves_can_mask_same_gap(self):
        t = np.array([9.,9.5,11.,11.3,13.,13.2,15.])
        v = vectors([0.,0.,5.,-5.,6.,-6.,0.])
        basis = np.array([[0,0],[1,0],[0,1]])
        got = flags(t,v,10.,10.5,v[0],.5,basis)
        self.assertEqual(got[:4],[1,0,0,0])
        self.assertEqual(got[-2:], [0,0])

    def test_thin_across_boundary(self):
        # The mark at 9.98 is itself lost. It still suppresses 10.07.
        t = np.array([9.4,9.9,9.98,10.07,13.95,15.,17.,19.])
        self.assertEqual(silence(t,10.,11.,.5),1)
        self.assertEqual(silence(np.delete(t,2),10.,11.,.5),0)

    def test_both_released_tables(self):
        for f,name in [(lambda:score.main(ROOT/'linked.csv'),'link-results.txt'),
                       (lambda:score_calls.report(ROOT),'calls-result.txt')]:
            with contextlib.redirect_stdout(io.StringIO()) as s:
                f()
            self.assertEqual(s.getvalue(),(ROOT/name).read_text())


if __name__=='__main__':
    unittest.main()
