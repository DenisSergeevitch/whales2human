"""Synthetic checks for the side-channel prediction and the outcome rules."""
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from detect import FS, SPEED, XYZ, pair_delays, peaks, detect
from predict import trains, pick, possible, step, align
from outcomes import evaluate
from score import hit, unique, gain


def detectors(delay, skip=-1, extra=()):
    """Three histories on buoys at different positions. t4 identical across sites."""
    keys = 'ABCD'
    t = np.arange(4)*10000+146001
    marks = {}
    for i,b in enumerate(keys):
        seconds = list(t)
        if delay[i] is not None and i!=skip:
            seconds.append(t[-1]+delay[i])
        if b=='B':
            seconds.extend(extra)
        if b=='D':
            seconds = []
        tt=np.array(sorted(seconds))
        marks[b] = np.column_stack([tt,np.zeros((len(tt),2))])
    lists = {b:trains(b,v) for b,v in marks.items()}
    positions = {b:np.tile([i*40.,0.,-10.], (240,1)) for i,b in enumerate(keys)}
    return lists['A'][0],lists,positions,marks


class TestBuoys(unittest.TestCase):
    def test_known_signature(self):
        u=np.array([.20,.31,np.sqrt(1-.2**2-.31**2)])
        shift = -FS/SPEED*(XYZ@u)
        t=np.arange(96)[None]-48.-shift[:,None]
        wave = np.exp(-t*t/20)*np.cos(2*np.pi*.18*t)
        for n in [3,4]:
            sig,ok=pair_delays(wave[None,:n,:])
            self.assertTrue(ok[0])
            np.testing.assert_allclose(sig[0],u[:2],atol=.025)

    def test_previous_noise_and_chronological_spacing(self):
        raw = np.ones(3*FS)
        raw[FS+70] = 200
        raw[FS+135] = 500
        raw[FS+240] = 1000
        # A flat maximum ends at sample +4; the rule requires > the next power.
        self.assertEqual(list(peaks(raw)),[FS+74,FS+244])
        self.assertEqual(len(peaks(np.zeros(3*FS))),0)

    def test_suffix_cannot_change_earlier_picks(self):
        rng=np.random.default_rng(577)
        y=rng.normal(0,1e-5,size=(3,3*FS))
        for sample in [21000,31000]:
            tt=np.arange(-15,16)
            pulse=.012*np.exp(-tt**2/20)*np.cos(.37*np.pi*tt)
            y[:,sample-15:sample+16]+=pulse
        first=detect(y)
        self.assertGreaterEqual(len(first),2)
        y[:,2*FS:]=rng.normal(0,.12,size=(3,FS))
        second=detect(y)
        np.testing.assert_array_equal(first[first[:,0]<2*FS-72],second[second[:,0]<2*FS-72])

    def test_veto_and_alias(self):
        target,seq,tracks,_ = detectors([10000]*4)
        self.assertTrue(possible('A',target.end,'B',target.end+600,tracks))
        self.assertFalse(possible('A',target.end,'B',target.end+900,tracks))
        seq['B'].append(seq['B'][0]._replace(t=tuple(x+1 for x in seq['B'][0].t)))
        available,counts=align(target,seq,tracks)
        self.assertIsNone(available)
        self.assertEqual(counts[-1],1)

    def test_offer_bounds(self):
        t,seq,pos,marks = detectors([10000,9000,9051,None])
        r=pick(t,seq,pos,marks)
        self.assertEqual((r['w1'],r['w2']),('B','C'))
        self.assertEqual(r['policy'],'agree')
        self.assertEqual(r['both'],round(t.end+9025.5))
        t,seq,pos,marks=detectors([10000,9000,9400,None])
        r=pick(t,seq,pos,marks)
        self.assertEqual((r['policy'],r['both']),('conflict',r['median']))

    def test_skip_nothing_and_no_later_target_flank(self):
        t,seq,pos,marks = detectors([10000,9000,9051,None],extra=[176001+3000])
        self.assertIsNone(step(seq['B'][0],marks))
        r=pick(t,seq,pos,marks)
        self.assertEqual(r['policy'],'second')
        marks['A']=np.vstack([marks['A'][:4],[t.end+6447,0.,0.]])
        seq['A']=trains('A',marks['A'])
        self.assertEqual(r,pick(t,seq,pos,marks))

    def test_no_shortcut_past_early_target(self):
        q=dict(file_date='synthetic',target='C',anchor=10000,u='0.',v='0.')
        data = np.array([[12600,0.,0.],[19000,0.,0.]])
        self.assertEqual(evaluate(data,q)['state'],'early')
        data[0,1]=.4
        self.assertEqual(evaluate(data,q)['detected'],19000)
        self.assertEqual(evaluate(data[:1],q)['state'],'missing')

    def test_same_event_and_threshold(self):
        r = dict(file_date='d',target='B',anchor='10000',observed=19000,both=19064)
        self.assertEqual(hit(r,'both'),1)
        self.assertEqual(hit(dict(r,both=18935),'both'),0)
        rows=[r,dict(r,anchor='11000'),dict(r,observed=None),dict(r,target='D')]
        self.assertEqual(len(list(unique(rows))),3)
        self.assertAlmostEqual(gain(np.array([.7,.4,.5,.6,.3,.8])),.1)


if __name__=='__main__':
    unittest.main()
