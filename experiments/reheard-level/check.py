"""Toy lists and boundaries, without field inputs."""
from pathlib import Path
import sys
import unittest
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from sound import B, FS, PAD, Peaks, combine, envelope, match
from run import select, steady, level, contrast


def made(t, db):
    n=len(t)
    return Peaks(np.rint(np.array(t)*FS).astype(int),np.tile([1.,0.,0.],(n,1)),
                 np.broadcast_to(np.asarray(db,dtype=float),(n,)),1.)


G=np.array([1.,0.,0.])


def example():
    # A 10 s post window has 19 potential arrivals. Nine are above threshold.
    times=np.arange(.5,10.,.5)
    db=np.where(np.arange(19)%2, 25., 11.)
    all_marks=made(times,db)
    detected=all_marks.subset(db>11.8)
    raised=made(times,db+10.)
    listed=select(detected,G,0,10,10.)
    # With no hidden arrivals, the same detected list gives a different result.
    no_hidden=made(detected.t/FS,detected.db+10)
    return [level(p.db) for p in [detected,listed,no_hidden,raised]]


class Test(unittest.TestCase):
    def test_identical_lists(self):
        self.assertEqual(example(),[25.,35.,35.,21.])
        self.assertIsNone(level([30.,35.,40.]))

    def test_taper(self):
        centre=PAD*FS
        gate=envelope(np.array([0]))
        np.testing.assert_allclose(gate[centre+np.array([-64,-48,-32,0,96,112,128])],
                                   [0,.5,1,1,1,.5,0], atol=1e-14)
        self.assertEqual(envelope(np.array([0,32])).max(),1.)
        np.testing.assert_array_equal(np.roll(gate,1280),envelope(np.array([0]),1280))

    def test_gain(self):
        pieces=np.ones((4,16))*.25
        host=np.full_like(pieces,.1)
        def x(c):
            return combine(host,pieces,.9,.5,c)-combine(host,pieces,.9,.5,0.)
        np.testing.assert_allclose(20*np.log10(x(B)/x(1.)),10.,atol=2e-5)
        np.testing.assert_allclose(20*np.log10(x(1/B)/x(1.)),-10.,atol=2e-5)

    def test_edges(self):
        p=made([0.,.12,.21,.34,1.],[16.,16.,16.,20.,25.])
        self.assertEqual(list(select(p,G,0,1).t),[0,5440])
        self.assertEqual(list(select(p,G,.12,1).t),[1920,5440])
        self.assertEqual(list(select(p,G,0,1,-10).t),[])

    def test_floor_before_thinning(self):
        p=made([0.,.1,.3,2.],[26.,28.,25.,18.])
        self.assertEqual(list(select(p,G,0,1,-10).t),[1600])
        self.assertEqual(list(select(p,G,0,1,-10).db),[18.])

    def test_pace(self):
        t=np.arange(3,15)*FS
        self.assertTrue(steady(t,15))
        self.assertFalse(steady(t[1:],15))
        self.assertFalse(steady(t[:-2],15))

    def test_nearest(self):
        x=made([1.,2.,3.],20.)
        y=made([.999,1.001,2.002,3.],20.)
        i,j=match(x,y)
        self.assertEqual(list(i),[0,2])
        self.assertEqual(list(j),[0,3])
        with self.assertRaises(ValueError):
            match(made([1.,1.0005],20.),made([1.],20.))

    def test_detections(self):
        post=made([1.,2.,3.,4.],20.)
        changed=made([1.,1.5,2.,3.,4.],[30.,18.,30.,30.,30.])
        out=contrast(post,select(post,G,0,5,10),changed,changed)
        self.assertEqual(out,[4,20.,4,30.,5,30.,4,20.,30.,1,1])


if __name__=='__main__':
    print('pre, list up, sound up without / with hidden clicks',*example())
    unittest.main()
