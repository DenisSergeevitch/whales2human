"""Whole versus half multiples of B’s previous detection period after A’s break."""
import hashlib
import sys
from collections import Counter
from decimal import Decimal
from pathlib import Path
from statistics import mean
from typing import NamedTuple

import numpy as np
S = 10**9
PIN = '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2'
PAIRS = {
    'sw14_119': ('ab',187017),
    'sw15_078': ('bc',124262),
    'sw15_090': ('ab',144972),
    'sw15_061': ('bc',383384),
    'sw18_140': ('ab',209346),
    'sw19_241': ('ab',423011),
    'sw21_215': ('ab',1357005),
}
REFERENCE = tuple(PAIRS)[:3]
TEST = tuple(PAIRS)[3:]
BEFORE,AFTER,PREV = 20,35,8


class Trial(NamedTuple):
    tag: str
    q: int
    cue: bool
    key: int
    period2: int
    features: tuple
    starts: tuple


def load(path):
    with path.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest() != PIN:
            raise ValueError('Wrong clall.txt revision')
    tags = {k+l: {} for k,(ab,d) in PAIRS.items() for l in ab}
    names = {('"'+k+'"').encode():k for k in tags}
    totals = Counter()
    with path.open('rb') as f:
        next(f)
        for line in f:
            key,sec,tag,z = line.split()
            if tag not in names:
                continue
            k = names[tag]
            totals[k] += 1
            ns = int(round(Decimal(sec.decode())*S))
            tags[k].setdefault(ns, (float(z) if z != b'NA' else np.nan,int(key.strip(b'"'))))
    for k,d in tags.items():
        ts,z,key = zip(*((t,*v) for t,v in sorted(d.items())))
        tags[k] = np.array(ts),np.array(z),np.array(key)
        print('input',k,totals[k],len(ts),ts[0],ts[-1])
    return tags


def copies(left,right,q,m,f):
    x,y = [t[t.searchsorted(q-20*S,'right'):t.searchsorted(q,'right')] for t in (left,right)]
    d = (x[:,None]-y).ravel()
    d = np.sort(d[abs(d)<=3*S])
    k = max(d.searchsorted(d+4000000,side='right')-np.arange(len(d)),default=0)
    return k>=m and f*k>=min(len(x),len(y))


def run_at(t,q,n,limit):
    end = t.searchsorted(q,'right')
    if end <= n or q-t[end-1] >= limit:
        return None
    gaps = np.diff(t[end-1-n:end])
    if min(gaps)<S//5 or max(gaps)>3*S//2:
        return None
    return end-1,gaps


def grid(data,day,shift,strict=False):
    names,delay = PAIRS[day]
    offset = (0,delay*(S//100)+shift*S)
    streams = {}
    for tag,d in zip(names,offset):
        name = day+tag
        v,z,keys = data[name]
        streams[name] = v+d,z,keys
    start = max(r[0][0] for r in streams.values()) + BEFORE*S
    stop = min(r[0][-1] for r in streams.values()) - AFTER*S
    flow = Counter()
    windows = []
    for b in sorted(streams):
        a, = set(streams)-{b}
        A,za,aa = streams[a]
        B,zb,bb = streams[b]
        for q in range(int((start+5*S-1)//(5*S))*5*S,int(stop)+1,5*S):
            t = q+5*S
            ra = run_at(A,q,5,7*S)
            if ra is None:
                flow['A'] += 1
                continue
            i,ga = ra
            cue = q-A[i]>=2*S
            label = 'cue_' if cue else 'control_'
            rb = run_at(B,t,PREV,3*S//2)
            if rb is None:
                flow[label+'B'] += 1
                continue
            j,gb = rb
            if not np.isfinite((za[i],za[i-5],zb[j],zb[j-PREV])).all():
                flow[label+'depth'] += 1
                continue
            if copies(A,B,q,3 if strict else 4,10 if strict else 5):
                flow[label+'copies'] += 1
                continue
            row = record(a,b,q,t,i,j,streams,ga,gb,bool(cue))
            windows.append(row)
            flow[label+'kept'] += 1
    print('flow',day,shift,strict,sum(flow.values()),dict(flow))
    return windows


def record(a,b,q,t,i,j,streams,ga,gb,cue):
    A,za,aa = streams[a]
    B,zb,bb = streams[b]
    p = np.median(gb)
    count = sum(np.diff(B[B.searchsorted(t-20*S,'right'):j+1])>=2*S)
    x = (p/(S/5),np.median(abs(gb-p))/(S/20),(t-B[j])/(1.5*S),count,
         zb[j]/200,(zb[j]-zb[j-PREV])/10,np.median(ga)/(S/5),za[i]/200,
         (za[i]-za[i-5])/10)
    next_end = B.searchsorted(t+20*S,'right')
    events = tuple((int(bb[h]),int(B[h+1]-B[h])) for h in range(j+1,next_end))
    return Trial(b,q//S,cue,int(bb[j]),int(2*p),x,events)


def endpoint(row,period2):
    for key,width in row.starts:
        if width < period2:
            continue
        if 2*width > 5*period2:
            return 'above',key,0.0
        phase = (2*width)%period2
        distance = min(phase,period2-phase)
        return 'band',key,0.5-2*distance/period2
    return 'none',0,0.0


def contrast(rows):
    result = []
    for tag in sorted({r.tag for r in rows}):
        w = [r for r in rows if r.tag==tag and r.cue]
        c = [r for r in rows if r.tag==tag and not r.cue]
        if len(c)<5:
            continue
        X = np.array([v.features for v in c])
        clock = np.array([v.q for v in c])
        regular = [endpoint(v,v.period2)[2] for v in c]
        rotated = [endpoint(v,c[(i+1)%len(c)].period2)[2] for i,v in enumerate(c)]
        for j,r in enumerate(w):
            d = abs(X-r.features).sum(1)
            d[abs(clock-r.q)<60] = np.inf
            indices = np.argsort(d,kind='stable')[:5]
            if not np.isfinite(d[indices[-1]]):
                continue
            status,key,value = endpoint(r,r.period2)
            alternative = endpoint(r,w[(j+1)%len(w)].period2)[2]
            means = tuple(mean(v[i] for i in indices) for v in (regular,rotated))
            result.append((r,status,key,value,means[0],alternative,means[1],tuple(clock[indices])))
    return result


def f(v):
    return ' '.join(f'{x:.8f}' for x in v)


def display(mode,out):
    means = {}
    for day,records in out.items():
        kinds = [item[1] for item in records]
        distinct = {item[2] for item in records if item[1]=='band'}
        print('support',mode,day,len(records),len(distinct),
              *(kinds.count(k) for k in ('band','above','none')),
              sum(x[3]>0 for x in records),sum(x[3]<0 for x in records))
        means[day] = [mean(col) for col in zip(*(r[3:7] for r in records))]
        m,c,r,s = means[day]
        print('values',mode,day,f([m,c,m-c,r,s,r-s]))
        if '--cases' in sys.argv and mode!='spaced':
            for x,kind,key,y,z,v,w,clock in records:
                print('case',mode,x.tag,x.q,x.key,x.period2,kind,key,f([y,z,v,w]),*clock)
    for panel,dates in [('reference',REFERENCE),('comparison',TEST)]:
        for omit in ['none',*dates]:
            m,c,r,s = [mean(v) for v in zip(*(means[d] for d in dates if d!=omit))]
            print('panel',mode,panel,omit,f([m,c,m-c,r,s,r-s]))


def run(path):
    data = load(path)
    for mode,shift,strict in [('base',0,False),('minus',-1,False),('plus',1,False),('strict',0,True)]:
        results = {}
        for day in PAIRS:
            rows = grid(data,day,shift,strict)
            results[day] = contrast(rows)
            print('unmatched',mode,day,sum(r.cue for r in rows)-len(results[day]))
        display(mode,results)
        if mode=='base':
            thinned = {}
            for d,items in results.items():
                kept = []
                times = {}
                for item in items:
                    r = item[0]
                    if r.q-times.get(r.tag,-100)>=25:
                        kept.append(item)
                        times[r.tag] = r.q
                thinned[d] = kept
            display('spaced',thinned)


if __name__ == '__main__':
    run(Path(sys.argv[1]))
