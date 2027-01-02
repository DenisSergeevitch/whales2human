"""Synthetic end-to-end checks, baseline agreement and direct dot products."""
from collections import Counter
import csv
from pathlib import Path
import sys
from hashlib import sha256
import numpy as np
from detector import detect_audio
from echo import correlations, dominance, review
from echo_demo import example

BASE = Path(__file__).parent


def smoke():
    for name,status,expected in [('switch','echo_switch',None),('steady','constant',None),
                                 ('jump','step',67),('both','step_with_echo',67)]:
        a,b = example(name)
        r = detect_audio(a,b)
        assert r['status']==status and r['step_ms']==expected, (name,r)
        if name=='switch':
            assert r['echo_b']['shift_samples']==4020
            assert r['time_a_ms'] is None
            reverse = detect_audio(b,a)
            assert reverse['status']=='echo_switch' and reverse['echo_effect_ms']==-67
    blank = np.zeros(2100000, dtype=np.float32)
    assert detect_audio(blank,blank)['status']=='insufficient'
    fit = dict(status='step',reason='both_sides',trial_cut_ms=13000,
               trial_left_ms=0,trial_right_ms=-67,lag_change_b_ms=67,
               step_ms=67,time_a_ms=13000)
    assert review(blank[:300000],blank,fit)['status']=='ambiguous'
    rng = np.random.default_rng(550)
    x = rng.normal(size=59999)
    ac = correlations(x)
    for lag in (1080,3300,4020,9300,12000):
        direct = np.sum(x[:-lag]*x[lag:])/np.sum(x**2)
        assert abs(ac[lag-1080]-direct)<1e-12
        assert abs(dominance(x,lag,1)+dominance(x[::-1],lag,1))<1e-12
    print("Synthetic checks passed")


def read(path):
    with (BASE/path).open() as f:
        return list(csv.DictReader(f))


def archived():
    pilot = read('../echo-pilot/pilot.csv')
    old = read('results/transition.csv')
    first = read('echo-results/grid.csv')
    edges = read('echo-results/edges.csv')
    assert len(first)==len(edges)==206
    sub = [r for r in edges if r['kind'].startswith('pilot') or r['kind']=='original']
    assert len(pilot)==len(sub)==34
    for p,r in zip(pilot,sub):
        assert (r['pair'],r['baseline'])==(p['pair'],p['status'])
        if p['status']=='step':
            assert p['step_ms']==r['apparent_ms']
    sub = [r for r in edges if r['kind'] in ('plain_step','mute')]
    ref = [r for r in old if r['kind'] in ('insert','delete','mute')]
    assert len(sub)==len(ref)==36
    for p,r in zip(ref,sub):
        assert (r['pair'],r['edit_ms'],r['baseline'])==(p['pair'],p['edit_ms'],p['status'])
        if p['status']=='step':
            assert (p['step_ms'],p['time_a_ms'])==(r['step_ms'],r['time_a_ms'])
    for p,r in zip(first,edges):
        assert p['baseline']==r['baseline']
        if r['baseline'] in ('step','ambiguous'):
            assert p==r
    print("Prior detector agreement on 34 pilot cases and 36 sample cases")
    return edges


def totals(rows):
    for kind in sorted(set(r['kind'] for r in rows)):
        sub = [r for r in rows if r['kind']==kind]
        print(kind,len(sub),dict(Counter(r['status'] for r in sub)))
        for r in sub:
            if r['status'] in {'step','step_with_echo'}:
                assert r['baseline']=='step'
                if r['edit_ms']!='0':
                    assert int(r['new_size'])==int(abs(float(r['edit_ms'])-float(r['step_ms']))<=12)
            if r['status']=='echo_switch':
                assert not r['step_ms'] and not r['time_a_ms']
                assert abs(float(r['residual_ms']))<=12
            if r['status']=='echo_unresolved':
                assert not r['step_ms'] and not r['time_a_ms']


def direct_recount(root):
    """Independently mix a pilot swap and reconstruct its odd-frame statistics."""
    import soundfile as sf
    originals = []
    for name in ("sw140a_Coda_15.flac", "sw140b_Coda_19.flac"):
        path = root/name
        digest = sha256(path.read_bytes()).hexdigest()
        assert [digest,name] in [line.split() for line in (BASE/'audio.sha256').read_text().splitlines()]
        originals.append(sf.read(path, dtype="float32")[0])
    a,b = originals
    # Change gain in B at 85.720 s. The detector receives no cut or delay.
    w = np.clip((np.arange(len(b))-84.720*60000)/120000,0,1)
    gain = (1-.7*w)/1.3
    lag = 2400
    signal = (gain*b+(1-gain)*np.pad(b[:-lag],(lag,0))).astype(np.float32)
    result = detect_audio(a,signal)
    assert result['status']=='echo_switch' and result['lag_change_b_ms']==42
    assert result['echo_b']['candidate_samples']==lag and result['residual_ms']==2
    for side,key in enumerate(('trial_left_ms','trial_right_ms')):
        split = (result['trial_cut_ms']-result[key])*60
        ratios,values = [],[]
        for n in range(1,12,2):
            start = split + (4+n if side else -5-n)*60000
            z = np.diff(signal[start:start+60000].astype(float))
            x,y = z[:-lag],z[lag:]
            values.append(np.sum(x*y)/np.sum(z**2))
            ratios.append((np.sum(x**3*y)-np.sum(y**3*x)) /
                          np.sum(np.abs(x**3*y)+np.abs(y**3*x)))
        assert abs(np.median(ratios)-result['echo_b']['dominance'][side])<1e-10
        assert abs(np.mean(values)-result['echo_b']['test_corr'][side])<1e-10
    print("Alternative mix and 12 direct held-out frame checks passed")


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError("Run without -O")
    smoke()
    if '--smoke' not in sys.argv:
        totals(archived())
        totals(read('echo-results/challenge.csv'))
        rows = read('echo-results/final.csv')
        assert len(rows)==270
        totals(rows)
        switches = [r for r in rows if r['kind']=='switch_B' and r['baseline']=='step']
        clocks = [r for r in rows if r['kind']=='equal_step' and r['old_size']=='1']
        assert len(switches)==10 and all(r['status']=='echo_switch' for r in switches)
        assert len(clocks)==11 and all(r['new_size']=='1' for r in clocks)
        both = [r for r in rows if r['status']=='step_with_echo']
        assert len(both)==26 and all(r['new_size']=='1' for r in both)
        for r in both:
            assert abs(float(r['residual_ms'])+float(r['echo_effect_ms'])-float(r['apparent_ms']))<1e-10
            assert round(float(r['residual_ms']))==int(r['step_ms'])
        if len(sys.argv)>1:
            direct_recount(Path(sys.argv[1]))
