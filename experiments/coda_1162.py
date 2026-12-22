"""Return to one of two earlier feeding depths at the first subsequent buzz."""
import csv
import hashlib
import io
import math
import sys
import zipfile
from bisect import bisect_right
from collections import Counter
from datetime import UTC, datetime
from itertools import pairwise
from pathlib import Path
from statistics import mean
from typing import NamedTuple

import rdata

ORIGIN = {'182a': 60953, '182b': 62236, '186a': 61431, '186b': 83338}
WINDOW = {'182': (62236,108052,89640,30), '186': (83338,128792,117120,38)}
PINS = ('6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d',
        '2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5',
        '966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb')


class Event(NamedTuple):
    key: int
    start: int
    end: int
    buzz: bool
    depth: float
    first: float
    last: float
    pitch: float
    lat: float
    lon: float


class Case(NamedTuple):
    b: str
    t: int
    keys: tuple
    old: float
    last: float
    motion: float
    cue: str
    early: bool
    lead: float
    travel: float
    features: tuple
    label: int
    placebo: int


def number(x):
    try:
        return float(x)
    except (ValueError,TypeError):
        return math.nan


def midnight(k):
    return datetime(2017,7,1 if k.startswith('182') else 5,tzinfo=UTC)


def read(paths):
    for path,pin in zip(paths,PINS,strict=True):
        with path.open('rb') as f:
            if hashlib.file_digest(f,'sha256').hexdigest() != pin:
                raise ValueError('Check the input revision')
    regular,archive,minutes = paths
    depths = {}
    with zipfile.ZipFile(archive) as z:
        with z.open('IsojunnoMiller_2018_btab.csv') as buf:
            for r in csv.DictReader(io.TextIOWrapper(buf)):
                k = r['ind'].removeprefix('sw17_')
                if k in ORIGIN:
                    idx = k,round(1000*float(r['sfromtot']))
                    assert idx not in depths
                    depths[idx] = number(r['depth_mean'])
    events = {k:{} for k in ORIGIN}
    with regular.open() as f:
        for r in csv.DictReader(f):
            k = r['ind'].removeprefix('sw17_')
            if k not in events:
                continue
            x = round(1000*float(r['sfromtot']))
            duration = round(1000*float(r['duration']))
            if not duration:
                continue
            t = 1000*ORIGIN[k]+x
            dt = datetime.fromisoformat(r['GMTtime']).replace(tzinfo=UTC)-midnight(k)
            assert 0 <= t-1000*dt.total_seconds() < 1000
            assert duration > 0 and r['label'] in ('RC','BUZZ')
            fields = ('depth_first','depth_last','pitch_first','Lat_whale','Lon_whale')
            mark = Event(int(r['']),t,t+duration,r['label']=='BUZZ',
                         depths.get((k,x),math.nan),*(number(r[f]) for f in fields))
            prev = events[k].setdefault(t,mark)
            assert prev[1:] == mark[1:]
    frame = rdata.read_rda(minutes)['mtab']
    grids = {}
    for k in events:
        events[k] = sorted(events[k].values(),key=lambda m: m.start)
        assert all(x.end<=y.start for x,y in pairwise(events[k]))
        m = frame[frame.Tag_ID == 'sw17_'+k]
        grid = [(round((v.Start_UTC-midnight(k).timestamp())*1000),number(v.depth_first))
                for v in m.itertuples()]
        assert all(y[0]-x[0]==60000 for x,y in pairwise(grid))
        grids[k] = grid
        b = [x for x in events[k] if x.buzz]
        print('input',k,len(events[k]),len(b),sum(math.isfinite(x.depth) for x in b),len(grid))
    return events,grids


def flight(a,b):
    lat1,lat2 = map(math.radians,(a.lat,b.lat))
    q = (math.sin((lat2-lat1)/2)**2 + math.cos(lat1)*math.cos(lat2)
         * math.sin(math.radians(b.lon-a.lon)/2)**2)
    horizontal = 12742000*math.asin(math.sqrt(q))
    return math.hypot(horizontal,a.depth-b.first)/1500


def classify(future,old,last):
    if future is None:
        return 3,0
    z = future.depth
    if not math.isfinite(z):
        return 4,0
    fake = old+math.copysign(50,old-last)
    return (0 if abs(z-old)<=20 else 1 if abs(z-last)<=20 else 2),int(abs(z-fake)<=20)


def select(data,pair,shift,delay):
    events,grids = data
    lo,hi,active,d = (1000*x for x in WINDOW[pair])
    times = {pair+'a':0,pair+'b':shift*1000}
    flow = Counter()
    cases = []
    screen = []
    for b in times:
        a = pair+('b' if b.endswith('a') else 'a')
        seq = events[b]
        prior = []
        grid = grids[a]
        gt = [t+times[a] for t,z in grid]
        source = [r for r in events[a] if r.buzz]
        ends = [r.end+times[a] for r in source]
        for i,mark in enumerate(seq):
            t = mark.start+times[b]
            if mark.buzz:
                if t>=lo:
                    prior.append(mark)
                continue
            if t<lo or t+180000>hi or len(prior)<2 or not seq[i-1].buzz:
                continue
            old,last = prior[-2:]
            if not math.isfinite(old.depth+last.depth) or abs(old.depth-last.depth)<50:
                continue
            flow['histories'] += 1
            # Post-score coverage audit only. Recreate the original availability
            # screen without the motion checks. Never use this to fit or score.
            if shift==delay==0:
                seen = [m for m in source if t-180000<=m.end<=t-d]
                known = [m for m in seen if math.isfinite(m.depth)]
                if known:
                    future = next((x for x in seq[i+1:] if x.buzz and x.start<=t+180000),None)
                    label,_ = classify(future,old.depth,last.depth)
                    screen.append((known[-1].depth>=500,known[-1]!=seen[-1],label,
                                   not math.isfinite(mark.first),not math.isfinite(mark.pitch),
                                   not math.isfinite(last.last)))
            if not math.isfinite(mark.first+mark.pitch+last.last):
                flow['motion'] += 1
                continue
            cutoff = t-d-1000*delay
            j = bisect_right(gt,cutoff)-1
            if j<1 or cutoff-gt[j]>=60000 or not math.isfinite(grid[j][1]+grid[j-1][1]):
                flow['grid'] += 1
                continue
            z = grid[j][1]
            elapsed = (mark.start-last.end)/1000
            v = (old.depth/500,last.depth/500,math.copysign(1,last.depth-old.depth),
                 mark.first/500,mark.pitch,min(180,elapsed)/180,
                 (mark.first-last.last)/max(1,elapsed),
                 z/500,(z-grid[j-1][1])/100,int(t>=active))
            u = bisect_right(ends,cutoff)-1
            lead = travel = math.nan
            cue,key = 'none',0
            if u>=0 and ends[u]>=t-180000:
                m = source[u]
                key = m.key
                cue = ('unknown' if not math.isfinite(m.depth) else
                       'deep' if m.depth>=500 else 'shallow')
                lead = (t-ends[u])/1000
                travel = flight(m,mark)
            flow[cue] += 1
            future = next((x for x in seq[i+1:] if x.buzz and x.start-mark.start<=180000),None)
            label,false = classify(future,old.depth,last.depth)
            keys = (old.key,last.key,mark.key,key,0 if future is None else future.key)
            cases.append(Case(b,t,keys,old.depth,last.depth,z,cue,t+180000<active,
                              lead,travel,v,label,false))
    if screen:
        print('screen',pair,len(screen),sum(r[0] for r in screen),sum(r[1] for r in screen),
              *(sum(r[2]==i for r in screen) for i in range(5)),
              *(sum(r[j] for r in screen) for j in (3,4,5)))
    print('flow',pair,shift,delay,dict(flow))
    return cases


def distance(case,x,dim=10):
    return sum(abs(u-v) for u,v in zip(case.features[:dim],x.features)),x.b,x.t


def predictions(case,train):
    def estimate(dim):
        sample = sorted(train,key=lambda x:distance(case,x,dim))[:10]
        n = Counter(x.label for x in sample)
        return [(1+n[i])/15 for i in range(5)]
    b,shared = estimate(7),estimate(10)
    def adjust(p):
        return [shared[0]+p,shared[1]-p,*shared[2:]]
    return adjust(.05),shared,b,adjust(-.05)


def loss(p,y):
    return sum((value-(j==y))**2 for j,value in enumerate(p))


def select_match(x,controls,width,include_a):
    possible = (c for c in controls if x.features[2]==c.features[2]
                and abs(x.old-c.old)<=width and abs(x.last-c.last)<=width
                and (not include_a or abs(x.motion-c.motion)<=100))
    return min(possible,key=lambda c:distance(x,c),default=None)


def fmt(v):
    return f'{v:.8f}'


def evaluate(mode,pair,test,train):
    assert len(train)>=10
    controls = [x for x in test if x.cue=='none']
    alerts = [x for x in test if x.cue in ('deep','shallow')]
    print('support',mode,pair,len(train),len(test),len(alerts),len(controls),len(test)-len(alerts)-len(controls))
    base_labels = Counter(x.label for x in controls)
    print('controls',mode,pair,*(base_labels[j] for j in range(5)))
    total_labels = Counter(x.label for x in test)
    print('pooled',mode,pair,*(total_labels[j] for j in range(5)))
    forecasts = {x:predictions(x,train) for x in alerts}
    if '--cases' in sys.argv:
        for x in alerts:
            c = select_match(x,controls,25,True)
            print('case',mode,pair,x.b,x.t,*x.keys,x.cue,x.label,x.placebo,
                  fmt(x.lead),fmt(x.travel),c.keys[2] if c else 0,
                  *(fmt(p) for vector in forecasts[x] for p in vector))
    gains = []
    for subset in ('deep','all'):
        cases = [x for x in alerts if subset=='all' or x.cue=='deep']
        print('travel',mode,pair,subset,len(cases),sum(x.lead>=x.travel for x in cases),
              sum(not math.isfinite(x.travel) for x in cases))
        for width in (25,50,100):
            passed = sum(select_match(x,controls,width,False) is not None for x in cases)
            matched = [(x,y) for x in cases if (y:=select_match(x,controls,width,True))]
            contrast = sum((x.label==0)-(y.label==0) for x,y in matched)
            placebo = sum(x.placebo-y.placebo for x,y in matched)
            print('match',mode,pair,subset,width,passed,len(matched),
                  len({y.keys[2] for x,y in matched}),
                  fmt(contrast/len(matched)) if matched else '-',
                  fmt(placebo/len(matched)) if matched else '-')
        spaced = []
        last = {}
        for x in cases:
            if x.t-last.get(x.b,-180000)>=180000:
                spaced.append(x)
                last[x.b] = x.t
        for name,items in [('full',cases),('before',[x for x in cases if x.early]),('spaced',spaced)]:
            if not items:
                print('loss',mode,pair,subset,name,0)
                if name=='full':
                    gains.append(None)
                continue
            values = [mean(loss(forecasts[x][i],x.label) for x in items) for i in range(4)]
            labels = Counter(x.label for x in items)
            gain = values[1]-values[0]
            print('loss',mode,pair,subset,name,len(items),*(labels[k] for k in range(5)),
                  *map(fmt,values),fmt(gain))
            if name=='full':
                gains.append(gain)
    return gains


def main():
    data = read([Path(x) for x in sys.argv[1:4]])
    for mode,shift,delay in [('base',0,0),('minus',-2,0),('plus',2,0),('late',0,30)]:
        first,second = [select(data,pair,shift,delay) for pair in WINDOW]
        x = evaluate(mode,'182',first,second)
        y = evaluate(mode,'186',second,first)
        print('pair-mean',mode,*(fmt((a+b)/2) if None not in (a,b) else '-'
                                 for a,b in zip(x,y)))


if __name__=='__main__':
    main()
