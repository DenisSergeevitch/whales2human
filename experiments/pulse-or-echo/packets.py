"""Look for within-tag pulse trains before requiring a unique paired event."""
import argparse
from bisect import bisect_left,bisect_right
from collections import Counter
import json
import math
from pathlib import Path
import numpy as np
import soundfile as sf
from gate import FS,LOW,HIGH,compare,diff,peaks,corr
from contrast import diagnose
from pulse import CONT,COPY,curve,period,local


def packets(raw,x):
    out = []
    for t in peaks(raw,x):
        end = min(HIGH,len(x)-1-t-996)
        if t<516 or end<LOW:
            continue
        p = period(curve(raw,x,t,960))
        if p is None:
            continue
        pos = t-p
        before = corr(x[pos-36:pos+37],x[t-30:t+31])
        if any(s>=.65 and max(abs(raw[m-30:m+31]))<.999
               for m,s in enumerate(before,pos-6)):
            continue
        search = curve(raw,x,t,end)[LOW:].copy()
        restarts,continuations = [],[]
        for _ in range(16):
            k = int(search.argmax())
            if search[k]<.75:
                break
            search[max(0,k-30):k+31] = 0.
            d = LOW+k
            kind = local(raw,x,t,d)['state']
            if kind==COPY:
                restarts.append(d)
            elif kind==CONT:
                continuations.append(d)
        if len(restarts)==1:
            out.append((t,restarts[0],p,COPY))
        elif not restarts and continuations:
            out.append((t,max(continuations),p,CONT))
    return out


def matching(x,t,y,u,offset):
    shift,r = compare(x,t,y,u)
    return r>=.70 and abs(u+shift+offset-t)<=1200


def scan(raw,offset):
    if not math.isfinite(offset):
        raise ValueError('Invalid offset')
    x,y = (diff(v) for v in raw)
    aa,bb = packets(raw[0],x),packets(raw[1],y)
    report = join(x,y,aa,bb,offset)
    for link in report['links']:
        link['contrast'] = diagnose(raw,(x,y),link)
    return report


def join(x,y,aa,bb,offset):
    times = [entry[0] for entry in bb]
    pairs = []
    for t,d,p,kind in aa:
        for j in range(bisect_left(times,t-offset-1208),bisect_right(times,t-offset+1208)):
            u,e,q,state = bb[j]
            if kind!=state or abs(p-q)>6:
                continue
            if matching(x,t,y,u,offset) and matching(x,t+d,y,u+e,offset):
                pairs.append(dict(centres=[t,u],delays=[d,e],periods=[p,q],state=kind))
    ca,cb = (Counter(r['centres'][i] for r in pairs) for i in (0,1))
    kept = [r for r in pairs if ca[r['centres'][0]]==cb[r['centres'][1]]==1]
    return dict(packets_a=len(aa),packets_b=len(bb),possible=len(pairs),links=kept)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('a',type=Path)
    parser.add_argument('b',type=Path)
    parser.add_argument('--offset-ms',type=float,required=True,help='Time added to B to map to A')
    args = parser.parse_args()
    waves = []
    for path in (args.a,args.b):
        samples,rate = sf.read(path)
        if rate!=FS or samples.ndim!=1:
            parser.error('Expected 60 kHz mono')
        waves.append(samples)
    print(json.dumps(scan(waves,args.offset_ms*60),indent=2,allow_nan=False))
