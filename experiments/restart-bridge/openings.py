"""Event-level agreement outside the four original Norwegian deployment dates."""
from bisect import bisect_left
from collections import defaultdict
import csv
from decimal import Decimal
import gzip
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from inputs import ROOT, PINS, verify
from score import spans
from check import segments

EXCLUDED = ('sw17_182','sw17_186','sw19_241','sw19_259','sw19_243a')
SHORT = set('sw05_199a sw05_199b sw05_199c sw08_152a sw09_141a sw10_147a sw10_149a '
            'sw17_186a sw19_241b sw19_243a sw19_245a sw19_248a sw19_259b'.split())


def inputs(folder):
    annotations = defaultdict(list)
    invalid = []
    with gzip.open(ROOT/'experiments/dc-blackfish-audit/extract/s2648r_audit_rc_buzz.csv.gz',
                   'rt') as f:
        for i, row in enumerate(csv.DictReader(f),2):
            if row['label'] != 'RC':
                continue
            start, length = map(Decimal, (row['sfromtot'],row['duration']))
            assert start.is_finite() and length.is_finite()
            if length<0:
                invalid.append((i,row['ind'],round(length*1000)))
                continue
            annotations[row['ind']].append((round(start*1000),round((start+length)*1000)))
    assert invalid == [(4922,'sw10_147a',-936135)]
    print('Original full-panel STOP: invalid duration in ms',invalid)
    clicks = defaultdict(set)
    path = folder/'clall.txt'
    verify(path,PINS['clall.txt'])
    with path.open() as f:
        next(f)
        for line in f:
            _, s, k, _ = line.split()
            tag = k.strip('"')
            if tag in annotations and not tag.startswith(EXCLUDED):
                ms = round(Decimal(s)*1000)
                if ms>=0:
                    clicks[tag].add(ms)
    print('RC tags',len(annotations),'excluded',sum(k.startswith(EXCLUDED) for k in annotations),
          'no list',sorted(k for k in annotations if not k.startswith(EXCLUDED) and k not in clicks))
    return {k:(sorted(annotations[k]), sorted(v)) for k,v in clicks.items()}


def union(intervals):
    out = []
    for a,b in intervals:
        if out and a<=out[-1][1]:
            out[-1] = (out[-1][0],max(out[-1][1],b))
        else:
            out.append((a,b))
    # Alternative event sweep, opening before closing at equal times.
    depth, check = 0, []
    for time,close in sorted((t,j) for row in intervals for j,t in enumerate(row)):
        if not depth:
            start = time
        depth += -1 if close else 1
        if not depth:
            check.append((start,time))
    assert check==out
    return out


def events(runs, lo, hi):
    return [a for (_,end),(a,_) in zip(runs,runs[1:]) if lo<=a<=hi and 20000<=a-end<=120000]


def hits(marks, candidates, tol=2000):
    def found(t):
        j = bisect_left(candidates,t-tol)
        return j<len(candidates) and candidates[j]<=t+tol
    n = sum(map(found,marks))
    # Independent moving pointer. The raw-click check can have many witnesses.
    j = count = 0
    for t in marks:
        while j<len(candidates) and candidates[j]<t-tol:
            j+=1
        count += j<len(candidates) and abs(candidates[j]-t)<=tol
    assert count==n
    return n


def tally(rc, ts, minimum):
    merged = union(rc)
    lo = max(ts[0],merged[0][0])+120000
    hi = min(ts[-1],merged[-1][1])-120000
    marked = events(merged,lo,hi)
    runs = [(s.start,s.end) for s in spans(ts) if s.last_row-s.first_row>=minimum]
    assert runs == [(a,b) for a,b,i in segments(ts)
                    if i+minimum<len(ts) and ts[i+minimum]<=b]
    predicted = events(runs,lo,hi)
    # Verify both restart filters via arrays of all start and end times.
    for pairs, expected in ((merged, marked), (runs,predicted)):
        if pairs:
            a,b = np.array(pairs).T
            g = a[1:]-b[:-1]
            assert a[1:][(g>=20000)&(g<=120000)&(a[1:]>=lo)&(a[1:]<=hi)].tolist()==expected
    raw, started = hits(marked,ts),hits(marked,[a for a,_ in runs])
    n1,n2,n5 = [hits(marked,predicted,w) for w in (1000,2000,5000)]
    shifted = hits(marked,[t+10000 for t in predicted])
    assert n1<=n2<=started<=raw<=len(marked) and n2<=n5<=len(predicted)
    assert n2==hits(predicted,marked)
    return np.array([1,int(lo>hi),len(marked),len(predicted),raw,started,n1,n2,n5,shifted])


def report(label, rows):
    days = sorted({k[:-1] for k,v in rows.items() if v[2]})
    total = sum(rows.values())
    _, _, ref, auto, _, _, _, n, _, shifted = map(int,total)
    print(label,*total,'dates',len(days),'recall',f'{n/ref:.4f}' if ref else 'NA',
          'precision',f'{n/auto:.4f}' if auto else 'NA')
    return min(ref,auto)>0 and 5*n>=4*max(ref,auto) and n>shifted, len(days)


def trial(data):
    dates = sorted({k[:-1] for k in data})
    for minimum in [4,10]:
        counts = {k:tally(*v,minimum) for k,v in data.items()}
        print('min gaps',minimum,'tags empty_clock RC list any_click any_run hit1 hit2 hit5 shift10')
        for d in dates:
            print(d,*sum(v for k,v in counts.items() if k[:-1]==d))
        ok, support = report('pooled',counts)
        short, _ = report('drop short',{k:v for k,v in counts.items() if k not in SHORT})
        passes = []
        for d in dates:
            keep = {k:v for k,v in counts.items() if k[:-1]!=d}
            passes.append(report('omit '+d,keep)[0])
        print('candidate',ok and short and all(passes) and support>=10)


if __name__ == '__main__':
    data = inputs(Path(sys.argv[1]))
    print('Restricted: omit tag')
    trial({k:v for k,v in data.items() if k!='sw10_147a'})
    print('Sensitivity: omit one row')
    trial(data)
