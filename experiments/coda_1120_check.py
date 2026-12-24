"""Forward enumeration by train, integer times from printed GMT and elapsed fraction."""
import sys
import csv
import hashlib
from collections import defaultdict
from datetime import datetime
from decimal import Decimal
from heapq import nsmallest
from math import isfinite
from pathlib import Path
from statistics import mean
from typing import NamedTuple


CATEGORIES = ('direct', 'other', 'continue')


class Mark(NamedTuple):
    key: int
    begin: int
    stop: int
    rc: bool
    z: float
    theta: float


class Test(NamedTuple):
    b: str
    s: int
    t: int
    arow: int
    brow: int
    cue: bool
    aswitch: bool
    early: bool
    event: str
    gap: str
    features: list


def read(path):
    with path.open('rb') as f:
        digest = hashlib.file_digest(f, 'sha256').hexdigest()
    if digest != '6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d':
        raise ValueError('Input does not match S299R')
    tags = defaultdict(dict)
    origins = {'182a':60953, '182b':62236, '186a':61431, '186b':83338}
    with path.open(encoding='utf-8') as f:
        for row in csv.DictReader(f):
            tag = row['ind'][5:]
            if row['ind'][:5] != 'sw17_' or tag not in origins:
                continue
            length = round(Decimal(row['duration'])*1000)
            if length == 0:
                continue
            elapsed = round(Decimal(row['sfromtot'])*1000)
            day = 1 if tag.startswith('182') else 5
            clock = datetime.fromisoformat(row['GMTtime']) - datetime(2017,7,day)
            x = round(clock.total_seconds())*1000 + elapsed%1000
            assert x-elapsed == origins[tag]*1000
            levels = [float(row[k]) if row[k] not in ('NA','') else float('nan')
                      for k in ['depth_first','pitch_first']]
            mark = Mark(int(row['']), x, x+length, row['label']=='RC', *levels)
            tags[tag].setdefault(x, mark)
    for k,v in tags.items():
        tags[k] = sorted(v.values(), key=lambda m: m.begin)
        assert all(u.stop <= v.begin for u,v in zip(tags[k],tags[k][1:]))
    return tags


def calendar(track, opening, closing, offset):
    """Append only already resolved earlier regular endings to the history."""
    resolved = []
    view = {}
    for i,raw in enumerate(track):
        x, y = raw.begin+offset, raw.stop+offset
        if not raw.rc or x < opening or x >= closing:
            continue
        lag = None
        adjacent = False
        if i+1 < len(track):
            lag = track[i+1].begin - raw.stop
            adjacent = lag <= 1000 and not track[i+1].rc
        prior = [v for when,v in resolved if when <= x][-5:]
        resolved.append((y+1000, int(adjacent)))
        if not all(isfinite(v) for v in (raw.z,raw.theta)):
            continue
        state = [raw.z/500, raw.theta, (1+sum(prior))/(2+len(prior)), len(prior)/5]
        s0 = x + 5000 + (-x-5000)%15000
        for s in range(s0, min(y,closing-14999),15000):
            assert s not in view
            view[s] = raw.key, x, y, lag, adjacent, state
    return view


def joined(tags, day, shift, delay):
    if day == '182':
        start,end,exposure,D = 62236000,108052000,89640000,30000
    else:
        start,end,exposure,D = 83338000,128792000,117120000,38000
    a = calendar(tags[day+'a'], start, end, 0)
    b = calendar(tags[day+'b'], start, end, shift)
    out = []
    for s in sorted(set(a) & set(b)):
        t = s+15000+D+delay
        if t+91000 > end:
            continue
        for A, B, who in ((a[s],b[s],'b'),(b[s],a[s],'a')):
            j,x,w,_,buzz,ha = A
            i,v,y,gap,switch,hb = B
            if y <= t:
                continue
            result, flag = 'continue','-'
            if y-t <= 90000:
                if switch:
                    result = 'direct'
                else:
                    result = 'other'
                    if gap is not None and gap < 10000 and y+gap <= end:
                        flag = 'short'
                    else:
                        flag = 'long' if end-y >= 10000 else 'unknown'
            feats = [min(2.5,(t-v)/120000), *hb, min(2.5,(s-x)/120000),
                     *ha, int(s>=exposure)]
            end_of_search = w-s <= 15000
            out.append(Test(day+who, s,t,j,i,end_of_search,buzz and end_of_search,
                            t+91000 < exposure,result,flag,feats))
    return sorted(out)


def score(row, training):
    single, shared = [], []
    for example in training:
        delta = [abs(x-y) for x,y in zip(row.features,example.features,strict=True)]
        single.append((sum(delta[:5]), example.b, example.s, example.event))
        shared.append((sum(delta), example.b, example.s, example.event))
    def rates(pool):
        kinds = [item[-1] for item in nsmallest(25, pool)]
        assert len(kinds) == 25
        return [(1+kinds.count(k))/28 for k in CATEGORIES]
    p = rates(shared)
    a,b,c = p
    d = int(row.cue)/20
    forward = [a+min(b,d), max(b-d,0), c]
    backward = [max(a-d,0), b+min(a,d), c]
    forecasts = [forward, p, rates(single), backward]
    def loss(v):
        return sum(x*x for x in v)+1-2*v[CATEGORIES.index(row.event)]
    return row, forecasts, [loss(v) for v in forecasts]


def fmt(values):
    return ' '.join(f'{v:.8f}' for v in values)


def summary(mode, day, records):
    def report(label, rows):
        if not rows:
            print('empty', mode, day, label)
            return
        counts = [sum(r.event == k for r,p,e in rows) for k in CATEGORIES]
        distinct = [len({r.brow for r,p,e in rows if r.event == k}) for k in CATEGORIES]
        print('n', mode, day, label, len(rows), len({r.brow for r,p,e in rows}),
              *counts, *distinct, *(sum(r.gap == g for r,p,e in rows)
                                   for g in ('short', 'long', 'unknown')))
        scores = [mean(col) for col in zip(*(e for r,p,e in rows))]
        print('loss', mode, day, label, fmt(scores), fmt([scores[1]-scores[0]]))
    warned = [v for v in records if v[0].cue]
    report('warn', warned)
    report('all', records)
    report('control', [v for v in records if not v[0].cue])
    if mode == 'base':
        first = {}
        for v in warned:
            first.setdefault(v[0].brow, v)
        report('first', list(first.values()))
        report('noAbuzz', [v for v in warned if not v[0].aswitch])
        report('early', [v for v in warned if v[0].early])
        for b in ('a', 'b'):
            report('B'+b, [v for v in warned if v[0].b.endswith(b)])
        for hour in sorted({v[0].t//3600000 for v in warned}):
            gain = [e[1]-e[0] for r,p,e in warned if r.t//3600000 != hour]
            print('omit', day, hour, len(gain), fmt([mean(gain)]))
    if '--cases' in sys.argv:
        for r,p,e in records:
            print('case', mode, day, r.b, r.s, r.t, r.arow, r.brow,
                  int(r.cue), int(r.aswitch), int(r.early), r.event, r.gap,
                  *(fmt(v) for v in p), fmt(e))


if __name__ == '__main__':
    data = read(Path(sys.argv[1]))
    for mode, dt, extra in [('base',0,0),('minus',-2000,0),('plus',2000,0),('late',0,30000)]:
        seq = {k: joined(data,k,dt,extra) for k in ('182','186')}
        for k in seq:
            other = seq['186' if k == '182' else '182']
            summary(mode,k,[score(row,other) for row in seq[k]])
