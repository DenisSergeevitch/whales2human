"""Recenter sparse timing residuals and compare second-receiver pulses."""
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np
import soundfile as sf


@lru_cache(maxsize=1)
def audio(path,digest):
    assert sha256(path.read_bytes()).hexdigest() == digest
    x,fs = sf.read(path,dtype='float32')
    assert fs == 16000
    return x[:,1].copy()


def measure(base,r,p,seeds,lags,t,start):
    values = np.zeros((len(seeds),8))
    for j,k in enumerate(seeds):
        if k not in lags:
            continue
        d = lags[k]
        pick = p[np.argmin(abs(p-(t+d)))]
        if abs(pick-(t+d)) > .0100000001:
            continue
        predicted = seeds[k]+d
        early = p[np.argmin(abs(p[:,None]-predicted),axis=0)]
        use = abs(early-predicted) <= .0025000001
        assert use.sum() >= 4
        values[j,0] = 1000*abs(pick-(t+d)-np.median((early-predicted)[use]))
        values[j,7] = 1
        raw = audio(base/r['second'],r['second_sha256'])
        for q,offset in [(1,0),(4,.05)]:
            times = np.r_[early[use],pick]+start-offset
            pulse = wave.pulses(raw,times)
            similarity = wave.correlation(pulse)[-1,:-1]
            values[j,q:q+3] = np.median(similarity),similarity.max(),similarity[-1]
    return values


def run(x,y,names,split,masked,ok,local):
    extra = np.zeros((*ok.shape,8))
    for i,(part,name,mask,key,v) in zip(range(len(y)),first.examples(root,ble,lag,measure),strict=True):
        assert (part,name,mask,key) == (split[i],names[i],masked[i],y[i])
        extra[i,ok[i]] = v
    assert np.array_equal(extra[:,:,7],x[:,:,2])
    np.save(out,extra[:,:,:7])
    scorer.score(x,ok,y,masked,names,split,local,extra=extra[:,:,:7],receiver=True)


if __name__ == '__main__':
    anchor,src,ble,lag,mono,root,cache,out = map(Path,sys.argv[1:])
    sys.path[:0] = [str(d.resolve()) for d in (Path(__file__).parent,anchor,src,ble,lag,mono)]
    import id_delayfusion as first
    import id_delayfusion_wave as wave
    import id_delayfusion_score as scorer
    import id_oneanchor as one
    import id_crossmono_repeat
    import id_longgap as model
    import id_lagtag as tag
    import id_lagtag_gate as gate
    first.one,first.gate,first.tag = one,gate,tag
    one.repeat = id_crossmono_repeat
    scorer.model = model
    with np.load(cache) as data:
        run(**data)
