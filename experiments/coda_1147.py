"""Forecast how a full minute of B detection gaps is divided."""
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
BEFORE,AFTER,PREV = 62,95,5


class Trial(NamedTuple):
    tag: str
    q: int
    cue: bool
    key: int
    outcome: tuple
    features: tuple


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


def loss_time(times,t):
    """Time at age above two seconds, clipped to the minute ending at t."""
    i = times.searchsorted(t-60*S,'right')-1
    j = times.searchsorted(t,'right')
    widths = np.maximum(0,np.minimum(times[i+1:j+1],t)-np.maximum(times[i:j]+2*S,t-60*S))
    duration = int(widths.sum())
    count = min(6,int(np.count_nonzero(widths)))
    share = int(widths.max())/duration if duration else 0.
    return (duration,count,share)


def record(a,b,q,t,i,j,streams,ga,gb,cue):
    def history(tag,anchor,idx,gaps):
        ticks,z,ids = streams[tag]
        w,k,h = loss_time(ticks,anchor)
        n = idx+1-ticks.searchsorted(anchor-60*S,'right')
        return (w/(60*S),k/6,h,n/100,np.median(gaps)/S,z[idx]/500,(z[idx]-z[idx-5])/20)
    B,_,keys = streams[b]
    x = (*history(b,t,j,gb),(t-B[j])/(1.5*S),*history(a,q,i,ga))
    return Trial(b,q//S,cue,int(keys[j]),loss_time(B,t+60*S),x)


def neighbors(cases,training,n):
    from scipy.spatial import cKDTree
    query = np.array([r.features[:n] for r in cases])
    pool = np.array([r.features[:n] for r in training])
    d,ix = cKDTree(pool).query(query,p=1,k=16)
    for i in np.flatnonzero(d[:,15]-d[:,14]<1e-10):
        ix[i] = np.argsort(abs(query[i]-pool).sum(axis=1),kind='stable')[:16]
    return ix[:,:15]


def predict(rows,training):
    # Order by training tag then q. Ties in the W diagnostic use date, B, q.
    ordered = sorted(training)
    def gather(n):
        return np.concatenate([np.array([v.outcome for v in training[d]])[
            neighbors(rows,training[d],n)] for d in ordered],axis=1)
    shared = gather(15)
    b = gather(8)
    actual = np.array([r.outcome for r in rows])
    order = np.argsort(abs(shared[:,:,0]-actual[:,None,0]),axis=1,kind='stable')
    same = np.take_along_axis(shared,order[:,:10,None],axis=1)
    cue = np.array([r.cue for r in rows])[:,None]
    change = cue*np.array([-.05,.05])
    def avg(matrix):
        return matrix[:,:,1:].mean(1)/np.array([6,1])
    context,individual,conditional = map(avg,(shared,b,same))
    forecasts = np.stack([np.clip(context+change,0,1),context,individual,
                          np.clip(context-change,0,1),np.clip(conditional+change,0,1),
                          conditional],axis=1)
    errors = (forecasts-actual[:,None,1:]/np.array([6,1]))**2
    return list(zip(rows,forecasts,errors))


def fmt(v):
    return ' '.join(f'{c:.8f}' for c in v)


def display(mode,by_day):
    metrics = {}
    for day,records in by_day.items():
        warnings = [v for v in records if v[0].cue]
        groups = {'warn':warnings,'all':records}
        if mode=='base':
            spaced = []
            last = {}
            for v in warnings:
                r = v[0]
                if r.q-last.get(r.tag,-1000)>=60:
                    last[r.tag] = r.q
                    spaced.append(v)
            groups['spaced'] = spaced
        for name,items in groups.items():
            n = len(items)
            counts = [sum(v[0].outcome[1]==k for v in items) for k in range(7)]
            print('n',mode,day,name,n,*counts)
            lost = np.asarray([v[2] for v in items]).mean(axis=0)
            joint = lost.sum(axis=1)
            print('loss',mode,day,name,fmt(joint),fmt([joint[1]-joint[0],joint[5]-joint[4]]))
            print('components',mode,day,name,fmt(lost[:2].ravel()))
            metrics.setdefault(name,{})[day] = joint
        if '--cases' in sys.argv:
            for r,p,e in records:
                w,k,h = r.outcome
                print('case',mode,r.tag,r.q,r.key,int(r.cue),w,k,fmt([h]),
                      *(fmt(v) for v in p),fmt(np.asarray(e).sum(axis=1)))
    for name,vals in metrics.items():
        for omit in ['none',*TEST]:
            joint = np.mean([v for k,v in vals.items() if k!=omit],axis=0)
            print('panel',mode,name,omit,fmt(joint),
                  fmt([joint[1]-joint[0],joint[2]-joint[0],joint[3]-joint[0],joint[5]-joint[4]]))


def run(path):
    data = load(path)
    for mode,shift in [('base',0),('minus',-1),('plus',1)]:
        training = {day:grid(data,day,shift) for day in REFERENCE}
        for day,rows in training.items():
            print('train',mode,day,len(rows),sum(r.cue for r in rows))
        display(mode,{d:predict(grid(data,d,shift),training) for d in TEST})


if __name__ == '__main__':
    run(Path(sys.argv[1]))
