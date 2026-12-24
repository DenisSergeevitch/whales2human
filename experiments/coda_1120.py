"""Two kinds of annotated search endings in the Norwegian train table."""
import csv
import hashlib
import math
import sys
from bisect import bisect_right
from collections import Counter
from datetime import datetime
from itertools import pairwise
from pathlib import Path
from statistics import mean
from typing import NamedTuple


ORIGINS = {'182a': 60953, '182b': 62236, '186a': 61431, '186b': 83338}
SCHEDULE = {'182': (62236, 108052, 89640, 30), '186': (83338, 128792, 117120, 38)}
CATEGORIES = ('direct', 'other', 'continue')


class Mark(NamedTuple):
    row: int
    start: int
    end: int
    label: str
    depth: float
    pitch: float


class Case(NamedTuple):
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
    x: tuple


def read(path):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != '6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d':
        raise ValueError('Expected S299R revision e454459')
    tracks = {k: {} for k in ORIGINS}
    counts = {k: Counter() for k in ORIGINS}
    with path.open(encoding='utf-8', newline='') as file:
        for r in csv.DictReader(file):
            tag = r['ind'].removeprefix('sw17_')
            if tag not in tracks:
                continue
            c = counts[tag]
            c['rows'] += 1
            width = round(1000 * float(r['duration']))
            if not width:
                c['empty'] += 1
                continue
            assert width > 0 and r['label'] in ('RC', 'BUZZ')
            t = ORIGINS[tag]*1000 + round(1000 * float(r['sfromtot']))
            midnight = datetime(2017, 7, 1 if tag.startswith('182') else 5)
            stamp = (datetime.fromisoformat(r['GMTtime']) - midnight).total_seconds()
            assert 0 <= t-1000*stamp < 1000
            fields = [float(r[k]) if r[k] not in ('', 'NA') else math.nan
                      for k in ('depth_first', 'pitch_first')]
            m = Mark(int(r['']), t, t+width, r['label'], *fields)
            if t in tracks[tag]:
                assert tracks[tag][t][1:] == m[1:]
                c['dup'] += 1
            else:
                tracks[tag][t] = m
                c[m.label] += 1
    for tag in tracks:
        records = sorted(tracks[tag].values(), key=lambda v: v.start)
        assert all(a.end <= b.start for a, b in pairwise(records))
        tracks[tag] = records
        print('input', tag, dict(counts[tag]))
    return tracks


def switch(track, i):
    return (i+1 < len(track) and track[i+1].label == 'BUZZ'
            and track[i+1].start <= track[i].end + 1000)


def history(track, i, moment, lo):
    m = track[i]
    prior = [j for j in range(i) if track[j].start >= lo
             and track[j].label == 'RC' and track[j].end+1000 <= m.start][-5:]
    successes = sum(switch(track, j) for j in prior)
    return (min(moment-m.start, 300000)/120000, m.depth/500, m.pitch,
            (1+successes)/(2+len(prior)), len(prior)/5)


def outcome(track, i, t, limit):
    end = track[i].end
    if end > t+90000:
        return 'continue', '-'
    if switch(track, i):
        return 'direct', '-'
    if i+1 < len(track) and track[i+1].start < end+10000 and track[i+1].start <= limit:
        return 'other', 'short'
    return 'other', 'long' if limit >= end+10000 else 'unknown'


def collect(data, day, shift, extra):
    start, stop, active, delay = SCHEDULE[day]
    lo, hi = start*1000, stop*1000
    tracks = {day+'a': data[day+'a'],
              day+'b': [r._replace(start=r.start+1000*shift, end=r.end+1000*shift)
                        for r in data[day+'b']]}
    cases = []
    flow = Counter()
    for a, b in (tuple(tracks), tuple(reversed(tracks))):
        A, B = tracks[a], tracks[b]
        at, bt = [v.start for v in A], [v.start for v in B]
        for s in range(((lo+14999)//15000)*15000, hi-15000+1, 15000):
            flow['initial'] += 1
            j, i = bisect_right(at, s)-1, bisect_right(bt, s)-1
            if min(i,j) < 0 or any(v.label != 'RC' or v.start < lo
                    or v.start+5000 > s or v.end <= s for v in (A[j], B[i])):
                flow['not_at_risk'] += 1
                continue
            cue = A[j].end <= s+15000
            group = 'cue' if cue else 'control'
            if not all(math.isfinite(z) for v in (A[j], B[i]) for z in (v.depth, v.pitch)):
                flow[group+'_motion'] += 1
                continue
            t = s + 1000*(15+delay+extra)
            if t > hi:
                flow[group+'_outside'] += 1
                continue
            if B[i].end <= t:
                flow[group+'_early'] += 1
                continue
            if t+91000 > hi:
                flow[group+'_censored'] += 1
                continue
            x = history(B,i,t,lo) + history(A,j,s,lo) + (int(s >= active*1000),)
            # Drop later rows and extend active trains before verifying predictors.
            b_prefix = B[:i] + [B[i]._replace(end=t+1)]
            a_prefix = A[:j] + [A[j]._replace(end=min(A[j].end,s+15001))]
            assert (a_prefix[-1].end <= s+15000) == cue
            assert x[:-1] == history(b_prefix,i,t,lo) + history(a_prefix,j,s,lo)
            event, gap = outcome(B,i,t,hi)
            cases.append(Case(b, s, t, A[j].row, B[i].row, cue,
                              cue and switch(A,j), t+91000 < active*1000, event, gap, x))
            flow[group+'_kept'] += 1
    assert sum(flow.values()) == 2*flow['initial']
    print('flow', day, dict(flow))
    return sorted(cases)


def forecast(test, train):
    def distribution(n):
        def distance(r):
            return sum(abs(r.x[k]-test.x[k]) for k in range(n))
        # Train is in B tag and grid order. Python sorting preserves ties.
        neighbors = sorted(train, key=distance)[:25]
        assert len(neighbors) == 25
        freq = Counter(v.event for v in neighbors)
        return tuple((1+freq[k])/28 for k in CATEGORIES)
    solo = distribution(5)
    p = distribution(11)

    def adjust(amount):
        delta = min(p[1], max(-p[0], amount)) if test.cue else 0.0
        return (p[0]+delta, p[1]-delta, p[2])
    return adjust(0.05), p, solo, adjust(-0.05)


def error(case, forecasts):
    return tuple(sum((v-int(case.event == y))**2 for v,y in zip(p,CATEGORIES))
                 for p in forecasts)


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


def run(path):
    tracks = read(path)
    for mode, offset, delay in [('base',0,0), ('minus',-2,0), ('plus',2,0), ('late',0,30)]:
        groups = {day: collect(tracks,day,offset,delay) for day in SCHEDULE}
        for day, other in [('182','186'), ('186','182')]:
            rows = []
            for r in groups[day]:
                p = forecast(r, groups[other])
                rows.append((r,p,error(r,p)))
            summary(mode, day, rows)


if __name__ == '__main__':
    run(Path(sys.argv[1]))
