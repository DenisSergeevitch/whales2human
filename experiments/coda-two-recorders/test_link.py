"""Boundary and leakage checks. No sound files or external tables needed."""
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import link
import score


def beam(times, bearing):
    t = np.array(times,dtype=float)
    return link.Marks(t, link.unit(np.full(len(t),bearing), np.zeros(len(t))))


class TestLink(unittest.TestCase):
    def test_closed_tolerance_and_half_open_training(self):
        self.assertEqual(list(link.pairs([0.],[.015],-.015,.015,True)),[(0,0)])
        self.assertEqual(list(link.pairs([0.],[.030],0,.030)),[])
        self.assertEqual(list(link.pairs([0.],[.003,.006],-.015,.015,True)),[(0,0)])

    def test_repeated_clock_has_a_rival(self):
        x = np.arange(0,10,.5)
        self.assertEqual(link.lock(x,x+.07)[0], 'rival')

    def test_minimum_span(self):
        x = np.array([0,.73,1.17,1.69,2.50,2.86,3.21,4.34])
        self.assertEqual(link.lock(x,x+.117)[0], 'span')
        x[-1]=5.
        state,(d,n,rival) = link.lock(x,x+.117)
        self.assertEqual((state,n),('linked',8))
        self.assertAlmostEqual(d,.117)
        self.assertLessEqual(rival,4)

    def test_five_hits_need_four_seconds(self):
        g = link.unit(0.,0.)
        for end, expect in [(3.999,0), (4.,1)]:
            x = beam([0.,1.,2.,3.,end,15.,16.],0.)
            self.assertEqual(link.test(x,x,0,g,g,0.),(5,end,expect))

    def test_repeats_and_angles(self):
        x = link.Marks(np.array([0.,.1,.21,.8,1.3]),
                       link.unit(np.array([0.,0.,0.,2.99,3.]),np.zeros(5)))
        np.testing.assert_array_equal(x.cone(link.unit(0.,0.)),[0.,.8])

    def test_later_clicks_cannot_change_a_link(self):
        rng = np.random.default_rng(55)
        u = np.cumsum(rng.uniform(.46,.63,27))
        x = beam(u,40.)
        y = beam(u+.14,100.)
        before = link.fit(x,y,15.,(0.,0.))
        self.assertEqual(len(before),1)
        self.assertEqual(before[0][2],'linked')
        changed = link.fit(beam(np.r_[u,16.,19.,22.],40.),
                           beam(np.r_[u[u<12.86]+.14,13.,13.4,14.,19.],100.),15.,(0.,0.))
        self.assertEqual(len(changed),1)
        for left,right in zip(before[0][-1],changed[0][-1]):
            np.testing.assert_array_equal(left,right)

    def test_gap_with_no_later_mark(self):
        x = beam(np.arange(0.,15.,.5),0.)
        g = link.unit(0.,0.)
        self.assertEqual(link.gap(x,15.,16.,g,.5),14.5)
        self.assertEqual(link.inside_gap(beam([14.52,15.,15.5,16.],0.),14.5,g,0.,.5),(3,1))

    def test_panel(self):
        data = score.load(Path(__file__).with_name('links.csv'))
        for kind, expected in [('coda',(19,7,5)),('minute',(545,223,178))]:
            rows = [r for r in data if r['panel']==kind and r['echoes']=='0' and int(r['slot'])]
            self.assertEqual(tuple(score.rates(rows)[0][:3]),expected)


if __name__=='__main__':
    unittest.main()
