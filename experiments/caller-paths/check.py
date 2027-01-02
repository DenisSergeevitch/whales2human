"""Cross-check stereo timing, data guards, replay counts and WAV round trip."""
from pathlib import Path
import tempfile
import csv
import numpy as np
from attribute import audio, review, earlier
from cases import draw,CONFIG
from stress import observations

HERE=Path(__file__).parent
VERIFIED=dict(CONFIG,wearers_verified=True,direct_paths_verified=True,
              other_sources_excluded=True,calibration_verified=True)


def main():
    if not __debug__:
        raise RuntimeError('Run without -O')
    for kind in ('A','B'):
        a,b,m=draw(kind,0)
        r=review(a,b,m,VERIFIED)
        assert r['caller']==kind
        for key in ['wearers_verified','direct_paths_verified','other_sources_excluded',
                    'history_complete','calibration_verified','b_to_a_samples','clock_bound_samples']:
            missing={k:v for k,v in VERIFIED.items() if k!=key}
            assert review(a,b,m,missing)['caller'] is None
        assert review(a,b,m,dict(VERIFIED,clock_bound_samples=61))['reason']=='uncertain_clock'
        assert review(a,b,m,dict(VERIFIED,b_to_a_samples=25))['reason']=='no_site'
        duplicate=dict(VERIFIED,mouths_m=[CONFIG['mouths_m']['AB'.index(kind)]]*2)
        assert review(a,b,m,duplicate)['reason']=='multiple_sites'
        assert review(a[:,:1],b,m,VERIFIED)['reason']=='requires_two_stereo_tags'
        assert review(a,b,[10,m[1]],VERIFIED)['reason']=='short_window'
        bad=a.copy()
        bad[m[0],0]=1.
        assert review(bad,b,m,VERIFIED)['reason']=='clipping'
        bad[m[0],0]=np.nan
        assert review(bad,b,m,VERIFIED)['reason']=='invalid_audio'
        assert review(a[:m[0]+51],b[:m[1]+51],m,VERIFIED)==r
        swapped=dict(VERIFIED,mouths_m=CONFIG['mouths_m'][::-1],
                     receivers_m=CONFIG['receivers_m'][2:]+CONFIG['receivers_m'][:2])
        assert review(b,a,m[::-1],swapped)['caller']==('B' if kind=='A' else 'A')
        # B starts 73 samples earlier than the first tag, so subtract 73.
        b2=np.pad(b,((73,0),(0,0)))
        shifted=dict(VERIFIED,b_to_a_samples=-73,marks=[m[0],m[1]+73])
        with tempfile.TemporaryDirectory() as out:
            import soundfile as sf
            paths=[Path(out)/'a.wav',Path(out)/'b.wav']
            for f,x in zip(paths,[a,b2]):
                sf.write(f,x,60000,subtype='PCM_16')
            assert audio(paths,dict(shifted,b_to_a_samples=None))['caller'] is None
            test=audio(paths,shifted)
            assert test['caller']==kind and test['measured_samples']==r['measured_samples']
    for i in range(24):
        for one,two in [('true_repeat_B','replay_B'),('different_B','B')]:
            assert all(np.array_equal(v,w) for v,w in zip(draw(one,i),draw(two,i)))
    for kind in ['replay_B','inverted_B','true_repeat_B','delayed_A']:
        a,b,m=draw(kind,0)
        r=review(a,b,m,VERIFIED)
        assert r['reason']=='possible_copy' and r['caller'] is None
        for x,t,(lag,value) in zip([a,b],m,r['previous']):
            d=x[t-30:t+31,0]
            prev=x[t-lag-30:t-lag+31,0]
            assert abs(abs(np.corrcoef(d,prev)[0,1])-value)<1e-10
    for lag in (1080,12000):
        x=np.zeros(15000)
        h=np.random.default_rng(lag).normal(size=61)
        x[14500-lag-30:14500-lag+31]=-h
        j,r=earlier(x,14500,h)
        assert j==lag and r>.999999
    for file,n in [('synthetic',288),('shapes',96),('degraded',768),('marks',96)]:
        with (HERE/'results'/(file+'.csv')).open() as f:
            rows=list(csv.DictReader(f))
        assert len(rows)==n
        if file=='degraded':
            for k,expected in [('exact',[0,0,26,47]),('smooth',[0,2,28,47]),
                               ('smear',[11,17,40,46]),('distinct',[36,38,43,46])]:
                assert [sum(x['after']=='B' for x in rows if x['kind']==k and x['gain']==g)
                        for g in ('1','0.3','0.1','0.03')]==expected
        if file=='synthetic':
            assert sum(r['delay']=='B' for r in rows if r['kind']=='wall')==24
            assert not any(r['screened'] for r in rows if r['kind'] in
                           ('wall','inverted_B','replay_B','true_repeat_B','third_mirror'))
    print('Direction, swapped tags, clock, time cutoff, identical observations, echo boundaries, file input and archived counts OK')


if __name__=='__main__':
    main()
