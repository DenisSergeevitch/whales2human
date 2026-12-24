"""Order of two registered events on a second tag after a detection gap on the first."""
import csv
import hashlib
import math
import sys
from collections import Counter
from decimal import Decimal
from pathlib import Path
from statistics import mean
from typing import NamedTuple

import numpy as np
from scipy.io import loadmat
from scipy.spatial.distance import cdist

S = 10**9
TAGS = {
    'sw14_119a': ('SALLY','1b7cfcc18195c63bcd6e800f76269859ed84606be88e7f3a7a2a66c3b5648f48'),
    'sw14_119b': ('TBB','782295a97a144402a26f8b107704b21247c3b68ade1e96912a7e33f5c5942c4e'),
    'sw15_078b': ('NALGENE','d72d1eebd2433a8ec2594ce3c06d864895f837611302fbe4b8da32d82c13d2ef'),
    'sw15_078c': ('TWEAK','88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704'),
    'sw15_090a': ('PINCHY','3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371'),
    'sw15_090b': ('FORK','277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8')}
CLICKS = '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2'
NAMES = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
PAIRS = {'sw14_119': ('a','b',187017), 'sw15_078': ('b','c',124262), 'sw15_090': ('a','b',144972)}
ORDER = ('gap-turn','turn-gap','only-gap','only-turn','tie','none')


class Case(NamedTuple):
    b: str
    q: int
    cue: bool
    prior: bool
    separated: bool
    gap: int
    turn: int
    kind: str
    y: int
    x: tuple


def verify(p, digest):
    with p.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest() != digest:
            raise ValueError('Source mismatch '+p.name)


def load(clicks, names, motion):
    verify(clicks,CLICKS)
    verify(names,NAMES)
    with names.open() as f:
        rows = list(csv.DictReader(f))
    raw = {k: [] for k in TAGS}
    identifiers = {('"'+k+'"').encode():k for k in raw}
    with clicks.open('rb') as f:
        next(f)
        for line in f:
            _,ts,name,z = line.split()
            if name in identifiers:
                time = round(Decimal(ts.decode())*S)
                raw[identifiers[name]].append((time,float(z) if z != b'NA' else math.nan))
    result = {}
    for tag,(wearer,digest) in TAGS.items():
        assert {r['Name'] for r in rows if r['Tag']=='sw'+tag[5:]} == {wearer}
        mat = motion/(tag+'prh10.mat')
        verify(mat,digest)
        data = loadmat(mat,squeeze_me=True,variable_names=['p','pitch','head','fs'])
        assert data['fs'] == 10
        t,z = map(np.array,zip(*raw[tag]))
        i = t//(S//10)
        ok = (i>=0)&(i<len(data['p']))&np.isfinite(z)
        discrepancy = np.nanmedian(abs(z[ok]-data['p'][i[ok]]))
        print('input',tag,wearer,len(t),len(np.unique(t)),int(ok.sum()),f'{discrepancy:.3f}')
        result[tag] = np.unique(t),data
    return result


def headings(data,anchor,offset,horizon):
    stop = (anchor-offset)//(S//10) + 10*horizon
    start = stop - 10*(11+horizon)
    if start<0 or stop>len(data['p']):
        return
    z,theta,h = [data[k][start:stop].reshape(-1,10) for k in ('p','pitch','head')]
    if not np.isfinite([z,theta,h]).all() or np.max(abs(theta))>np.pi/3:
        return
    values = np.exp(1j*h).mean(axis=1)
    if min(abs(values)) < 0.9:
        return
    return z.mean(axis=1),theta.mean(axis=1),np.angle(values,deg=True)


def wrap(d):
    return (d+180)%360-180


def train(t, at, lim):
    end = t.searchsorted(at,side='right')
    if end < 6 or at-t[end-1]>=lim:
        return
    gaps = np.diff(t[end-6:end])
    if min(gaps)<S//5 or max(gaps)>3*S//2:
        return
    return (np.median(gaps)/S,(at-t[end-1])/S)


def shared(a,b,q):
    x,y = [v[v.searchsorted(q-20*S,side='right'):v.searchsorted(q,side='right')] for v in (a,b)]
    d = (x[:,None]-y).ravel()
    d = np.sort(d[abs(d)<=3*S])
    high = d.searchsorted(d+4000000,side='right')
    n = max(high-np.arange(len(d)),default=0)
    return n>=4 and 5*n>=min(len(x),len(y))


def state(history,pace):
    z,p,h = history
    return (z[-1]/500,(z[-1]-z[-6])/30,(z[-1]-z[-11])/30,p[-1],
            wrap(h[-1]-h[-6])/30,wrap(h[-1]-h[-11])/30,pace)


def first(condition):
    ix = np.flatnonzero(condition)
    return int(ix[0])+1 if len(ix) else 0


def sample(tags,day,shift):
    left,right,cs = PAIRS[day]
    offsets = {day+left:0, day+right:cs*(S//100)+shift*S}
    data = {k:tags[k][0]+dt for k,dt in offsets.items()}
    lo = max(v[0] for v in data.values())+20*S
    hi = min(v[-1] for v in data.values())-55*S
    results = []
    flow = Counter()
    for b in sorted(data):
        a, = set(data)-{b}
        A,B = data[a],data[b]
        for q in range(int((lo+5*S-1)//(5*S))*5*S,int(hi)+1,5*S):
            t = q+5*S
            ra = train(A,q,7*S)
            if not ra:
                flow['A_unavailable'] += 1
                continue
            cue = ra[1]>=2
            label = 'cue_' if cue else 'control_'
            rb = train(B,t,3*S//2)
            if not rb:
                flow[label+'B_unavailable'] += 1
                continue
            if shared(A,B,q):
                flow[label+'shared'] += 1
                continue
            ah = headings(tags[a][1],q,offsets[a],0)
            bh = headings(tags[b][1],t,offsets[b],0)
            if ah is None or bh is None or min(ah[0][-1],bh[0][-1])<100:
                flow[label+'history'] += 1
                continue
            x = (*state(bh,rb[0]),rb[1],*state(ah,ra[0]))
            prior = max(abs(wrap(bh[2][:-1]-bh[2][-1]))) >= 15
            separation = abs(bh[0][-1]-ah[0][-1])>=30
            future = headings(tags[b][1],t,offsets[b],20)
            if future is None:
                flow[label+'followup'] += 1
                continue
            at = t+np.arange(1,21)*S
            age = at-B[B.searchsorted(at,side='right')-1]
            gap = first(age>=2*S)
            turn = first(abs(wrap(future[2][11:]-bh[2][-1]))>=15)
            if gap == turn:
                kind,y = ('tie' if gap else 'none'),2
            elif not turn or (gap and gap<turn):
                kind,y = ('gap-turn' if turn else 'only-gap'),0
            else:
                kind,y = ('turn-gap' if gap else 'only-turn'),1
            results.append(Case(b,q//S,cue,prior,separation,gap,turn,kind,y,x))
            flow[label+'kept'] += 1
    print('flow',day,shift,sum(flow.values()),dict(flow))
    return results


def separation(inputs,groups):
    """Post-score assignment check only, aligned one-second depths ending at q."""
    for day,(first_tag,second_tag,delay) in PAIRS.items():
        x,y = [inputs[day+k][1]['p'] for k in (first_tag,second_tag)]
        values = []
        for case in groups[day]:
            if not case.cue:
                continue
            i = case.q*10
            differences = []
            for change in (-1,0,1):
                j = ((case.q-change)*100-delay)//10
                differences.append(abs(x[i-10:i].mean()-y[j-10:j].mean()))
            values.append(differences)
        v = np.asarray(values)
        print('pressure',day,len(v),int(np.isfinite(v).all(1).sum()),
              int((v[:,1]>=30).sum()),int((v.min(axis=1)>=30).sum()))


def predict(groups,day):
    test = groups[day]
    u = np.array([r.x for r in test])
    forecasts = []
    for size in (15,8):
        counts = np.ones((len(test),3))
        for other,training in groups.items():
            if day == other:
                continue
            v = np.array([r.x for r in training])
            labels = np.eye(3)[[r.y for r in training]]
            for i in range(0,len(test),96):
                d = cdist(u[i:i+96,:size],v[:,:size],'cityblock')
                take = np.argsort(d,axis=1,kind='stable')[:,:20]
                counts[i:i+len(d)] += labels[take].sum(axis=1)
        assert np.all(counts.sum(axis=1)==43)
        forecasts.append(counts/43)
    context,solo = forecasts
    def adjust(d):
        p = context.copy()
        diff = np.clip(d,-p[:,0],p[:,1])*np.array([r.cue for r in test])
        p[:,0] += diff
        p[:,1] -= diff
        return p
    all_p = np.stack((adjust(0.05),context,solo,adjust(-0.05)),axis=1)
    y = np.eye(3)[[r.y for r in test]]
    errors = ((all_p-y[:,None,:])**2).sum(axis=2)
    return list(zip(test,all_p,errors))


def fmt(values):
    return ' '.join(f'{v:.8f}' for v in values)


def report(offset,all_records):
    losses = {}
    for day,rows in all_records.items():
        warned = [v for v in rows if v[0].cue]
        groups = {'warn':warned, 'control':[v for v in rows if not v[0].cue], 'all':rows}
        if offset == 0:
            times = {}
            spaced = []
            for v in warned:
                x = v[0]
                if x.q-times.get(x.b,-100)>=25:
                    times[x.b] = x.q
                    spaced.append(v)
            groups['spaced'] = spaced
            groups['steady'] = [v for v in warned if not v[0].prior]
            groups['separated'] = [v for v in warned if v[0].separated]
            for b in sorted({v[0].b for v in rows}):
                groups[b] = [v for v in warned if v[0].b == b]
        for name,cases in groups.items():
            if not cases:
                print('empty',offset,day,name)
                continue
            counts = [sum(r.kind==k for r,p,e in cases) for k in ORDER]
            scores = [mean(col) for col in zip(*(e for r,p,e in cases))]
            print('n',offset,day,name,len(cases),*counts)
            print('loss',offset,day,name,fmt(scores),fmt([scores[1]-scores[0]]))
            if name == 'warn':
                losses[day] = scores
        if '--cases' in sys.argv:
            for r,p,e in rows:
                print('case',offset,r.b,r.q,int(r.cue),int(r.prior),int(r.separated),
                      r.gap,r.turn,r.kind,*(fmt(v) for v in p),fmt(e))
    for omit in ('none',*losses):
        pooled = [mean(v) for v in zip(*(p for k,p in losses.items() if k!=omit))]
        print('omit',offset,omit,fmt(pooled),fmt([v-pooled[0] for v in pooled[1:]]))


if __name__ == '__main__':
    inputs = load(*map(Path,sys.argv[1:4]))
    for shift in (0,-1,1):
        groups = {d:sample(inputs,d,shift) for d in PAIRS}
        if shift == 0:
            separation(inputs,groups)
        report(shift,{d:predict(groups,d) for d in PAIRS})
