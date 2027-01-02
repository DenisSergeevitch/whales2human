"""Classify pulse morphology, never assign a source or a reflector."""
import argparse
import json
from pathlib import Path
import numpy as np
import soundfile as sf
from gate import FS, LOW, HIGH, links, corr

CONT = 'continuation'
COPY = 'restart'
NONE = 'unresolved'


def curve(raw,x,t,end):
    segment = raw[t-30:t+end+31]
    scores = corr(x[t-30:t+end+31],x[t-30:t+31])
    saturated = np.cumsum(np.r_[0,abs(segment)>=.999])
    scores[saturated[61:]-saturated[:-61]>0] = 0.
    return scores


def period(scores):
    lags = np.arange(120,481)
    quality = np.minimum(scores[lags],scores[2*lags])
    threshold = max(.65, .95*float(quality.max()))
    valid = np.flatnonzero(quality>=threshold)
    if not len(valid):
        return None
    k = int(valid[0])
    left = max(0,k-6)
    return int(lags[left+quality[left:k+7].argmax()])


def local(raw,x,t,d):
    result = dict(state=NONE,period=None,multiple=False)
    if not LOW<=d<=HIGH or t<30 or t+d+996>=len(x):
        return dict(result,reason='coverage')
    if any(max(abs(raw[k-30:k+31]))>=.999 for k in (t,t+d)):
        return dict(result,reason='clipped')
    scores = curve(raw,x,t,d+966)
    result['match'] = round(float(scores[d]),6)
    if scores[d]<.75:
        return dict(result,reason='weak_match')
    p = period(scores)
    if p is None:
        return dict(result,reason='no_period')
    def hit(lag):
        return bool(scores[lag-6:lag+7].max()>=.65)
    k = round(d/p)
    multiple = 3<=k<=12 and abs(d-k*p)<=6
    bridge = multiple and all(hit(j*p) for j in range(1,k))
    tails = [hit(d+p),hit(d+2*p)]
    preceding = [hit(d-p),hit(d-2*p)]
    reset = d>=5*p and all(tails) and not any(preceding)
    state = CONT if bridge and not reset else COPY if reset and not bridge else NONE
    return dict(result,state=state,period=p,multiple=multiple,index=k,
                preceding=preceding,tail=tails,reason=state if state!=NONE else 'incomplete_pattern')


def classify(raw,signals,centres,delays):
    a,b = [local(v,x,t,d) for v,x,t,d in zip(raw,signals,centres,delays,strict=True)]
    aligned = (a['period'] is not None and b['period'] is not None
               and abs(a['period']-b['period'])<=6)
    state = a['state'] if aligned and a['state']==b['state'] else NONE
    return dict(state=state,integer_veto=aligned and a['multiple'] and b['multiple'],a=a,b=b)


def scan(a,b,offset):
    raw = []
    for path in (a,b):
        data,rate = sf.read(path)
        if rate!=FS or data.ndim!=1:
            raise ValueError('Expected two mono 60 kHz recordings')
        raw.append(data)
    signals,selected,counts = links(raw,offset)
    reports = [dict(centres_samples=t,delays_samples=d,**classify(raw,signals,t,d))
               for t,d in selected]
    return dict(counts=counts,candidates=reports)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('a',type=Path)
    parser.add_argument('b',type=Path)
    parser.add_argument('--offset-ms',type=float,required=True,help='Time added to B to map to A')
    args = parser.parse_args()
    print(json.dumps(scan(args.a,args.b,60*args.offset_ms),indent=2,allow_nan=False))
