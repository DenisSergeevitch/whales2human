"""Test temporal concentration without changing the saved packet decisions."""
from pathlib import Path
from collections import Counter
import sys
import numpy as np
from packets import scan,CONT,COPY
from pulse import classify,NONE
from gate import diff
from contrast import diagnose
from trials import make,T
from challenge import harder
from replay import write,read,FIELD


def tone(i):
    _,ds,p = make(i,'internal')
    raw = np.random.default_rng(30620+i).normal(0,.0015,(2,24000))
    for t,x,d in zip(T,raw,ds):
        j = np.arange(-p,d+3*p+1)
        x[t+j] += .25*np.sin(2*np.pi*j/p)
    xs = [diff(x) for x in raw]
    result = classify(raw,xs,T,ds)
    state = result['state']
    if state==NONE:
        return state,False
    item = dict(centres=T,delays=ds,periods=[result[k]['period'] for k in ('a','b')],state=state)
    return state,diagnose(raw,xs,item)['distinct']


def main(folder,dest):
    rows = []
    for a,b,ms in FIELD:
        report = scan([read(folder,'a',a),read(folder,'b',b)],ms*60)
        for i,r in enumerate(report['links'],1):
            rows.append(dict(a=a,b=b,ordinal=i,state=r['state'],**r['contrast']))
    write(dest/'contrast.csv',rows)
    print('arm N C R distinct_C distinct_R')
    for arm in ['internal','different_index','echo','off_grid','weak','noisy','missing','repeat',
                'new_internal','new_off_grid','tone']:
        counts = Counter()
        for i in range(48):
            if arm=='tone':
                state,passed = tone(i)
            else:
                if arm.startswith('new_'):
                    waves,_ = harder(i,arm[4:])
                else:
                    waves,_,_ = make(i,arm)
                events = scan(waves,0)['links']
                assert len(events)<=1
                if not events:
                    continue
                state = events[0]['state']
                passed = events[0]['contrast']['distinct']
            counts[state] += 1
            if passed:
                counts['distinct_'+state] += 1
        print(arm,48,counts[CONT],counts[COPY],counts['distinct_'+CONT],counts['distinct_'+COPY])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run without -O')
    main(*map(Path,sys.argv[1:]))
