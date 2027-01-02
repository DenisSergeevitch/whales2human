"""Synthetic and direct-product checks. Pass the original S04 folder for recount."""
import csv
from pathlib import Path
import sys
import numpy as np
from noise_core import train, events, LOW, HIGH
from noisy import moving,supplement
from study import BASE


def synthetic(reverse=False):
    # A pulse repeated at 88 ms in each independent second, with noise.
    rng=np.random.default_rng(2027)
    sound=.004*rng.standard_normal(60000*32,dtype=np.float32)
    for i in range(32):
        a=i*60000+18000
        click=.09*rng.standard_normal(90,dtype=np.float32)
        sound[a:a+90]+=click*(1 if (i<16)!=reverse else .3)
        sound[a+5280:a+5370]+=click*(.3 if (i<16)!=reverse else 1)
    return sound


def check():
    x=synthetic()
    r=moving(x)
    assert r['state']=='switch' and r['effect_ms']==88
    assert moving(synthetic(reverse=True))['effect_ms']==-88
    assert moving(x[::-1])['effect_ms']==88
    assert moving(np.zeros(180000,dtype=np.float32))['state']=='insufficient'
    prior=dict(status='step',step_ms=88,reason='both_sides')
    assert supplement(x,x,prior)['step_ms']==88
    prior=dict(status='constant',lag_ms=10,reason='dominant_lag')
    u=supplement(x,x,prior)
    assert u['status']=='echo_unresolved' and u['lag_ms'] is None and u['step_ms'] is None
    with (BASE/'noise-results/final.csv').open() as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==304
    positives=[r for r in rows if float(r['true_effect_ms'])]
    controls=[r for r in rows if not float(r['true_effect_ms'])]
    assert len(positives)==160 and len(controls)==144
    assert not any(r['state']=='switch' for r in controls)
    for r in positives:
        hit=r['state']=='switch' and abs(float(r['true_effect_ms'])-float(r['effect_ms']))<=1
        assert int(r['hit'])==int(hit)
        if hit:
            t=float(r['cut_b_ms'])/1000
            assert int(r['inside'])==int(float(r['last_pre_s'])<=t<=float(r['first_post_end_s']))
    assert sum(int(r['hit']) for r in positives)==154
    print('Synthetic direction, clock preservation and 304-row recount OK')


def verify(root):
    from noise_mix import clips
    from noise_study import dev
    count=0
    for i,pair,lag,a,b in clips(root):
        lo,hi=max(0,-lag),min(len(b)//60,len(a)//60-lag)
        for _,ref,ratio,cut,level,z in dev(i,b,lo,hi):
            r=moving(z)
            assert r['effect_ms']==ref
            lag_samples=int(abs(r['effect_ms'])*60)
            for _,frame,h in list(events(z))[::2]:
                values=train(frame,h)
                for d in (LOW,lag_samples,HIGH):
                    pieces=[frame[HIGH+s:HIGH+s+len(h)] for s in (-d,d)]
                    direct=sum(np.clip(np.dot(h,v-v.mean())/np.dot(h,h),-1.,1.) for v in pieces)
                    assert abs(direct-values[d-LOW])<1e-10
                    count+=1
    print('32 original noisy swaps, direct template products checked',count)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run without -O')
    check()
    if len(sys.argv)>1:
        verify(Path(sys.argv[1]))
