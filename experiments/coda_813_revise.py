"""T-813. Additional checks after review, 22 December 2026."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import date
from itertools import combinations, pairwise
from pathlib import Path
from statistics import mean, median
from typing import NamedTuple

PIN = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
SECOND = 10_000_000


class Call(NamedTuple):
    start: int
    line: int
    role: int
    size: int
    gaps: tuple

    @property
    def end(self):
        return self.start + sum(self.gaps)


def day(value):
    d,m,y = value.replace('מרץ','03').replace('מאי','05').split('-')
    return date(int(y),int(m),int(d))


def ticks(seconds):
    return round(float(seconds)*SECOND)


def excerpts(path):
    if hashlib.sha256(path.read_bytes()).hexdigest()!=PIN:
        raise ValueError('Unexpected S19A')
    tags = defaultdict(Counter)
    files = defaultdict(list)
    with path.open(encoding='utf-8',newline='') as f:
        for i,r in enumerate(csv.DictReader(f),2):
            d,tag = day(r['Date']),r['Tag']
            tags[d][tag] += 1
            n = int(r['nClicks'])
            gaps = tuple(ticks(r[f'ICI{j}']) for j in range(1,min(n,41)))
            call = Call(ticks(r['TsTo']),i,int(r['Whale']),n,gaps)
            files[d,tag,r['REC']].append(call)
    chosen = {d:min(c,key=lambda t:(-c[t],t)) for d,c in tags.items()}
    print('source rows',sum(map(len,files.values())),'tags',sum(map(len,tags.values())))
    print('dates',len(chosen),'selected rows',sum(tags[d][t] for d,t in chosen.items()))
    for d in sorted(chosen):
        print('tag',d,chosen[d],tags[d][chosen[d]])
    return {(d,rec):sorted(v) for (d,t,rec),v in files.items() if chosen[d]==t}


def bad_lines(seq):
    invalid = {r.line for r in seq if r.size<3 or len(r.gaps)!=r.size-1 or min(r.gaps)<=0}
    tied = set()
    for r,s in pairwise(seq):
        if r.start==s.start:
            tied.update((r.line,s.line))
    overlap = set()
    for r,s in combinations(seq,2):
        if r.line not in invalid and s.line not in invalid and r.role==s.role and s.start<r.end:
            overlap.update((r.line,s.line))
    return invalid,tied,overlap


def windows(records):
    ledger = Counter()
    for (d,rec),seq in records.items():
        period = 'early' if d<date(2015,4,1) else 'late'
        invalid,tied,overlap = bad_lines(seq)
        bad = invalid | tied | overlap
        ledger[period,'selected'] += len(seq)
        if bad:
            print('flags',d,rec,len(seq),'invalid',sorted(invalid),'ties',sorted(tied),
                  'overlap',sorted(overlap))
        else:
            ledger[period,'whole file'] += len(seq)
        for i,r in enumerate(seq):
            bound = r.start-10*SECOND
            context = [a for a in seq[:i+1] if a.start>=bound]
            if any(a.line in bad for a in context):
                continue
            ledger[period,'local'] += 1
            if rec=='sw061b00':
                ledger[period,'sw061b00 local'] += 1
            sets = defaultdict(list)
            for a in context[:-1]:
                sets[a.role].append(a)
            candidates = {k:v for k,v in sets.items() if all(a.end<=r.start for a in v)}
            if len(candidates)>=2:
                if rec=='sw061b00':
                    ledger[period,'sw061b00 eligible'] += 1
                yield period,d,rec,r,candidates,bool(bad)
    for k,v in sorted(ledger.items()):
        print('windows',*k,v)


def choices(target,free,split,counts):
    def best(name,fn):
        values = {k:fn(v) for k,v in free.items()}
        selected = sorted(k for k,v in values.items() if v==min(values.values()))
        counts['ties '+name] += int(len(selected)>1)
        return selected if split else selected[:1]

    def accuracy(*options):
        return tuple(int(target.role in group)/len(group) for group in options)

    done = best('finish',lambda v:v[-1].end)
    begun = best('begin',lambda v:v[-1].start)
    vals = accuracy(done,begun)
    counts['outside'] += int(target.role not in free)
    counts['two candidates'] += int(len(free)==2)
    yield 1,vals
    if done!=begun:
        yield 5,vals
    if len(free)==2:
        yield 6,vals

    if min(map(len,free.values()))>=2:
        def due(v):
            return 2*v[-1].start-v[-2].start
        nearest = best('near',lambda v:abs(target.start-due(v)))
        yield 2,accuracy(nearest,done,best('earliest',due))
    clicks = best('clicks',lambda v:sum(a.size for a in v))
    calls = best('calls',len)
    yield 3,accuracy(clicks,calls,done)

    def loss(predicted):
        return abs(predicted-target.gaps[0])/10_000

    opening = {k:v[-1].gaps[0] for k,v in free.items()}
    recent = best('recent',lambda v:-v[-1].end)
    yield 4,(mean(loss(opening[k]) for k in done),loss(median(opening.values())),
             mean(loss(opening[k]) for k in recent))


def average(vectors):
    return tuple(map(mean,zip(*vectors)))


def fmt(vals):
    return ' '.join(f'{v:.7f}' for v in vals)


def run(data,period,local,split):
    tag = ('local' if local else 'whole')+('-split' if split else '-small')
    counts = Counter()
    totals = defaultdict(lambda:defaultdict(list))
    for group,d,rec,target,free,bad in data:
        if group!=period or (bad and not local):
            continue
        for k,values in choices(target,free,split,counts):
            totals[k][d].append((rec,target.line,values))
    print('counts',tag,period,dict(counts))
    for k,days in sorted(totals.items()):
        def gains(values):
            return tuple((v-values[0]) if k==4 else (values[0]-v) for v in values[1:])
        means = {d:average(v for _,_,v in seq) for d,seq in days.items()}
        mu = average(means.values())
        cases = [(d,rec,line,v) for d,seq in days.items() for rec,line,v in seq]
        nfiles = len({(d,rec) for d,rec,_,_ in cases})
        print(tag,period,k,len(cases),nfiles,len(days),'means',fmt(mu),'gain',fmt(gains(mu)))
        if k==5:
            print('disagreement floor',len(cases)>=20 and len(days)>=3,
                  'total hits',fmt(sum(v[j] for *_,v in cases) for j in range(2)))
        if len(days)>1:
            leave = [gains(average(v for d,v in means.items() if d!=held)) for held in days]
            print('omit min',fmt(map(min,zip(*leave))),'max',fmt(map(max,zip(*leave))))
        if split:
            for j in range(len(mu)-1):
                d,rec,line,v = min(cases,key=lambda r:gains(r[-1])[j])
                print('example',k,j+1,d,rec,line,fmt(v))
            if '--dates' in sys.argv:
                for d,v in sorted(means.items()):
                    print('date',d,k,len(days[d]),fmt(v))


if __name__=='__main__':
    rows = list(windows(excerpts(Path(sys.argv[1]))))
    for local in (False,True):
        for split in (False,True):
            for period in ('early','late'):
                run(rows,period,local,split)
