"""Cross-date waveform comparisons on #1538 catalogue folds."""
from collections import Counter
import contextlib
import io
from pathlib import Path
import runpy
import sys
import numpy as np


def pulses(g,p,i):
    marks = list(p['peaks'](i))
    groups = []
    for offset in (0,round(.025*44100)):
        samples = np.array(marks)[:,None]-offset+np.arange(-176,176)
        assert samples.min() >= 0 and samples.max() < len(g['audio'][i])
        x = g['audio'][i][samples].astype(float)
        x = (x-x.mean(1,keepdims=True))*np.hanning(352)
        groups.append(x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12))
    return np.stack(groups)


def build(o,v,transfer):
    p,g = o['pulse'],o['g']
    idx,queries = transfer['external'](o,v)
    x = np.vstack([v['features'](p),queries])
    banks = [pulses(g,p,i) for i in g['idx']]
    for c in (0,1):
        for i in idx:
            g['links'][i] = o['linked'][i],o['times'][i,c]
            g['audio'][i] = o['resample_poly'](o['audio'][i,c].astype(float),147,320)
            banks.append(pulses(g,p,i))
            del g['links'][i],g['audio'][i]
    assert len(banks)==len(x)==257
    limits = np.r_[0,np.cumsum([v.shape[1] for v in banks])]
    all_marks = np.concatenate(banks,axis=1)
    pairs = [abs(x[:,None]-x[None,:])]
    for mode in ('wave','magnitude','early'):
        samples = all_marks[int(mode=='early')]
        if mode=='magnitude':
            mag = abs(np.fft.fft(samples,axis=1,norm='ortho'))
            sims = mag @ mag.T
        else:
            sims = np.full((len(samples),len(samples)),-np.inf)
            for lag in range(45):
                scores = samples[:,lag:]@samples[:,:352-lag].T
                np.maximum(sims,scores,out=sims)
            sims = np.maximum(sims,sims.T)
            # Direct linear correlation check on spread-out pairs.
            for i in range(0,len(samples),37):
                j = len(samples)-i-1
                expected = np.correlate(samples[i],samples[j],'full')[307:396].max()
                assert np.isclose(sims[i,j],expected,atol=1e-10)
        out = np.zeros((len(x),len(x),3))
        for i in range(len(x)):
            for j in range(i):
                vals = sims[limits[i]:limits[i+1],limits[j]:limits[j+1]]
                out[i,j] = out[j,i] = np.median(vals),np.percentile(vals,90),np.max(vals)
        pairs.append(out)
    return dict(pairs=np.concatenate(pairs,axis=2),days=p['days'].astype(str),
                labels=p['y'].astype(str),keep=p['keep'],idx=idx,
                dates=np.array(g['score_days']).astype(str),clips=g['idx'])


if __name__ == '__main__':
    root,src,other,out = map(Path,sys.argv[1:])
    sys.argv = [str(other),str(root)]
    transfer = runpy.run_path(str(src/'id_verifier_transfer.py'))
    v = transfer['pinned'](src/'id_verifier.py','a021b6990da0841a23bf7d816a0a99763d2c95fda47bf0b2db42ed551073049d')
    with contextlib.redirect_stdout(io.StringIO()):
        o = transfer['pinned'](other,'ffd3b22b8e0c073406b1209c2e9c515b286d6e762a2b129bd68e7c3f988a924f')
    np.savez(out,**build(o,v,transfer))
