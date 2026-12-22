"""T-816. Compare endpoint and interior annotations in S19A excerpts."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import date
from itertools import accumulate, pairwise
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


def problem(seq):
    if any(r.size<3 or len(r.gaps)!=r.size-1 or min(r.gaps)<=0 for r in seq):
        return 'invalid'
    if any(a.start==b.start for a,b in pairwise(seq)):
        return 'tied'
    last = {}
    for r in seq:
        if r.role in last and r.start<last[r.role]:
            return 'overlap'
        last[r.role] = r.end


def collision(seq):
    marks = sorted((t,r.role) for r in seq for t in accumulate(r.gaps,initial=r.start))
    return any(a!=b and t-s<=20000 for (s,a),(t,b) in pairwise(marks))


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
    audit = Counter()
    ready = {}
    for (d,t,rec),calls in sorted(files.items()):
        if chosen[d]!=t:
            continue
        seq = sorted(calls)
        issue = problem(seq)
        if issue:
            audit[issue]+=1
            continue
        close = collision(seq)
        audit['close' if close else 'clear']+=1
        ready[d,rec] = (seq,close)
    print('REC exclusions in order, followed by retained REC',audit)
    return ready


def average(rows):
    return tuple(map(mean,zip(*rows)))


def show(values):
    return ' '.join(f'{v:.7f}' for v in values)


def report(data,label,score):
    summaries = defaultdict(list)
    totals = Counter()
    for (d,rec),(seq,close) in data.items():
        if label=='strict' and close:
            continue
        period = 'early' if d<date(2015,4,1) else 'late'
        totals[period]+=1
        for k,line,vals in score(seq,label):
            summaries[period,k].append((d,rec,line,vals))
    for period in ('early','late'):
        print('REC',label,period,totals[period])
        for k in range(1,7):
            rows = summaries[period,k]
            files = set()
            days = defaultdict(list)
            for d,rec,line,vals in rows:
                days[d].append(vals)
                files.add((d,rec))
            if not days:
                print(label,period,k,'no support')
                continue
            daily = {d:average(v) for d,v in days.items()}
            mu = average(daily.values())
            print(label,period,k,len(rows),len(files),len(days),'means',show(mu))
            if label!='main':
                continue
            print('gain',show(gains(k,mu)))
            if len(days)>1:
                omit = [gains(k,average(v for d,v in daily.items() if d!=day)) for day in daily]
                print('omit date min',show(map(min,zip(*omit))),'max',show(map(max,zip(*omit))))
            if '--dates' in sys.argv:
                for d,v in daily.items():
                    print('date',d,len(days[d]),show(v))
            for j in range(len(mu)-1):
                d,rec,line,vals = min(rows,key=lambda r:gains(k,r[-1])[j])
                print('example',j+1,d,rec,line,show(vals))


def gains(k,values):
    if k==3:
        return tuple(values[0]/v-1 for v in values[1:])
    return tuple(values[0]-v for v in values[1:])


def score(seq,label):
    n = len(seq)
    freq = Counter(c.role for c in seq)
    if n<6 or len(freq)<2:
        return
    last = seq[-1]
    chance = sum(a*(a-1) for a in freq.values())/(n*(n-1))
    switch = [int(a.role!=b.role) for a,b in pairwise(seq)]
    middle = mean(switch[1:-1])
    yield 1,last.line,(int(seq[0].role==last.role),chance,1-middle)
    yield 2,last.line,((switch[0]+switch[-1])/2,middle)
    intervals = [(b.start-a.start)/10_000 for a,b in pairwise(seq)]
    yield 3,last.line,(intervals[-1],intervals[0],median(intervals[1:-1]))
    matches = [c.end-c.start for c in seq if (c.role,c.size)==(last.role,last.size)]
    if len(matches)>=2:
        end_gain = (matches[-1]-mean(matches[:-1]))/10_000
        start_gain = (matches[0]-mean(matches[1:]))/10_000
        yield 4,last.line,(end_gain,0,start_gain)
    # Additional tests after the plan review. Keep H1 through H4 intact.
    yield 5,last.line,(int(last.role==seq[0].role),int(seq[-2].role==seq[0].role))
    if len(matches)>=3:
        first_earlier = (matches[0]-mean(matches[1:-1]))/10_000
        yield 6,last.line,(end_gain,0,first_earlier)


if __name__=='__main__':
    data = excerpts(Path(sys.argv[1]))
    for variant in ('main','strict'):
        report(data,variant,score)
