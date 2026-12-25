"""Cross-check by anchoring grids on click runs, averaging scalar headings and using trees."""
import csv
import hashlib
import math
import sys
from bisect import bisect_right
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
from statistics import mean,median
from typing import NamedTuple

import numpy as np
from scipy.io import loadmat
from scipy.spatial import cKDTree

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


def fetch(clacks,identifiers,mats):
    def verify(path,expected):
        h = hashlib.sha256()
        with path.open('rb') as f:
            for chunk in iter(lambda: f.read(1<<20), b''):
                h.update(chunk)
        if h.hexdigest()!=expected:
            raise ValueError('Input mismatch')
    verify(identifiers,NAMES)
    verify(clacks,CLICKS)
    tracks = {}
    with identifiers.open() as f:
        names = defaultdict(set)
        for row in csv.DictReader(f):
            names[row['Tag'][2:]].add(row['Name'])
    for tag,(name,digest) in TAGS.items():
        assert names[tag[-4:]] == {name}
        path = mats/(tag+'prh10.mat')
        verify(path,digest)
        mat = loadmat(path,squeeze_me=True,variable_names=['p','pitch','head','fs'])
        assert mat['fs']==10
        tracks[tag] = (set(),mat)
    with clacks.open() as f:
        next(f)
        for line in f:
            fields = line.split()
            tag = fields[2].strip('"')
            if tag in tracks:
                tracks[tag][0].add(round(float(fields[1])*S))
    return {k:(sorted(v),d) for k,(v,d) in tracks.items()}


def anchors(times,lead,age):
    """Enumerate the 5 s ticks following a qualifying run of six marks."""
    good = 0
    out = {}
    for i in range(1,len(times)):
        separation = times[i]-times[i-1]
        good = good+1 if 200000000<=separation<=1500000000 else 0
        if good<5:
            continue
        end = times[i]
        cutoff = min(times[i+1],end+age) if i+1<len(times) else end+age
        first = end+(-end)%(5*S)
        for target in range(first,cutoff,5*S):
            pace = median([times[j]-times[j-1] for j in range(i-4,i+1)])/S
            out[target-lead] = (pace,(target-end)/S)
    return out


def ambiguous(times,other,q):
    first = times[bisect_right(times,q-20*S):bisect_right(times,q)]
    second = other[bisect_right(other,q-20*S):bisect_right(other,q)]
    waits = sorted(abs_diff for x in first for y in second
                   if abs(abs_diff:=x-y)<=3000000000)
    required = max(4,math.ceil(min(len(first),len(second))/5))
    return any(b-a <= 4000000 for a,b in zip(waits,waits[required-1:]))


def observer(mat,offset):
    z,p,h = [mat[name] for name in ('p','pitch','head')]

    @lru_cache(maxsize=50000)
    def one(sec):
        end = (sec-offset)//100000000
        if end<10 or end>len(z):
            return
        chunk = slice(end-10,end)
        headings = h[chunk]
        if any(abs(x)>math.radians(60) for x in p[chunk]):
            return
        x = sum(math.cos(v) for v in headings)
        y = sum(math.sin(v) for v in headings)
        if math.hypot(x,y) < 9:
            return
        values = sum(z[chunk])/10, sum(p[chunk])/10, math.degrees(math.atan2(y,x))
        if all(map(math.isfinite,values)):
            return values
    return one


def angle(a,b):
    return math.remainder(a-b,360)


def grid(inputs,d,shift):
    x,y,delta = PAIRS[d]
    a,b = d+x,d+y
    adjust = {a:0,b:delta*10000000+shift*S}
    streams = {k:[t+adjust[k] for t in inputs[k][0]] for k in (a,b)}
    sensor = {k:observer(inputs[k][1],adjust[k]) for k in (a,b)}
    records = []
    for A,B in [(a,b),(b,a)]:
        left,right = streams[A],streams[B]
        prev = anchors(left,0,7000000000)
        now = anchors(right,5*S,1500000000)
        for q in sorted(prev.keys() & now.keys()):
            if q-20*S < max(left[0],right[0]) or q+55*S > min(left[-1],right[-1]):
                continue
            if ambiguous(left,right,q):
                continue
            t = q+5*S
            aa = [sensor[A](q-i*S) for i in range(11)]
            bb = [sensor[B](t-i*S) for i in range(11)]
            after = [sensor[B](t+i*S) for i in range(1,21)]
            if None in aa+bb+after or aa[0][0]<100 or bb[0][0]<100:
                continue
            gap = turn = 0
            for j,reading in enumerate(after,1):
                time = t+j*S
                if not gap and right[bisect_right(right,time)-1] <= time-2*S:
                    gap = j
                if not turn and abs(angle(reading[2],bb[0][2]))>=15:
                    turn = j
            if turn and gap:
                kind = 'gap-turn' if gap<turn else 'turn-gap' if gap>turn else 'tie'
            elif gap:
                kind = 'only-gap'
            else:
                kind = 'only-turn' if turn else 'none'
            label = (0,1,0,1,2,2)[ORDER.index(kind)]
            def features(points):
                z,p,h = points[0]
                return (z/500,(z-points[5][0])/30,(z-points[10][0])/30,p,
                        angle(h,points[5][2])/30,angle(h,points[10][2])/30)
            values = features(bb)+now[q]+features(aa)+(prev[q][0],)
            prior = any(abs(angle(r[2],bb[0][2]))>=15 for r in bb)
            far = abs(aa[0][0]-bb[0][0])>=30
            records.append(Case(B,q//S,prev[q][1]>=2,prior,far,gap,turn,kind,label,values))
    return sorted(records)


def separation(data,samples):
    for key,cases in samples.items():
        k,h,lag = PAIRS[key]
        def depth(tag,ms):
            last = ms//100
            return sum(data[key+tag][1]['p'][last-10:last])/10
        n = ok = far = stable = 0
        for rec in cases:
            if rec.cue:
                n += 1
                ms = rec.q*1000
                left = depth(k,ms)
                diff = [abs(left-depth(h,ms-lag*10+v)) for v in [0,1000,-1000]]
                ok += int(all(map(math.isfinite,diff)))
                far += int(diff[0]>=30)
                stable += int(all(d>=30 for d in diff))
        print('pressure',key,n,ok,far,stable)


def score(groups,day):
    cases = groups[day]
    def estimate(n):
        matrix = np.array([r.x[:n] for r in cases])
        values = np.ones((len(cases),3))
        for k,source in groups.items():
            if k==day:
                continue
            prior = np.array([r.x[:n] for r in source])
            tree = cKDTree(prior)
            distances,order = tree.query(matrix,k=21,p=1)
            for i,ix in enumerate(order):
                if abs(distances[i,-1]-distances[i,-2]) < 1e-10:
                    ix = sorted(range(len(source)),key=lambda j:sum(abs(prior[j]-matrix[i])))
                for j in ix[:20]:
                    values[i,source[j].y] += 1
        return values/43
    single,shared = estimate(8),estimate(15)
    out = []
    for i,row in enumerate(cases):
        g,h,r = shared[i]
        change = int(row.cue)/20
        yes = (g+min(change,h),max(h-change,0),r)
        no = (max(g-change,0),h+min(change,g),r)
        forecasts = [yes,shared[i],single[i],no]
        losses = [1+sum(v*v for v in p)-2*p[row.y] for p in forecasts]
        out.append((row,forecasts,losses))
    return out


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
    inputs = fetch(*map(Path,sys.argv[1:4]))
    for shift in [0,-1,1]:
        groups = {d:grid(inputs,d,shift) for d in PAIRS}
        if shift == 0:
            separation(inputs,groups)
        report(shift,{d:score(groups,d) for d in PAIRS})
