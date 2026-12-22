"""T-813. Recover the local Whale role and opening gap from earlier calls."""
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
    votes = Counter()
    summaries = defaultdict(list)
    totals = Counter()
    for (d,rec),(seq,close) in data.items():
        if label=='strict' and close:
            continue
        period = 'early' if d<date(2015,4,1) else 'late'
        totals[period]+=1
        for k,line,vals in score(seq,label,period,votes):
            summaries[period,k].append((d,rec,line,vals))
    for period in ('early','late'):
        print('votes',label,period,'different',votes[period,'different'],'outside',votes[period,'outside'])
        print('REC',label,period,totals[period])
        for k in range(1,5):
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
            if label!='main' and (label!='first' or k!=1):
                continue
            print('gain',show(gains(k,mu)))
            if k==4:
                print('relative reductions',show(1-mu[0]/v for v in mu[1:]))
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
    if k==4:
        return tuple(v-values[0] for v in values[1:])
    return tuple(values[0]-v for v in values[1:])


def score(seq,label,period,votes):
    for i,r in enumerate(seq):
        prior = defaultdict(list)
        for a in reversed(seq[:i]):
            if r.start-a.start>10*SECOND:
                break
            prior[a.role].append(a)
        available = {k:v for k,v in prior.items() if v[0].end<=r.start}
        if len(available)<2:
            continue

        def pick(key):
            return min(available,key=lambda k:(key(available[k]),k))

        def correct(*choices):
            return tuple(int(r.role==x) for x in choices)

        def first_gap(x):
            return available[x][0].gaps[0]

        oldest = pick(lambda a:a[0].end)
        recent = pick(lambda a:-a[0].end)
        onset = pick(lambda a:a[-1 if label=='first' else 0].start)
        votes[period,'different']+=int(oldest!=onset)
        votes[period,'outside']+=int(r.role not in available)
        yield 1,r.line,correct(oldest,onset)
        if all(len(v)>=2 for v in available.values()):
            def projected(a):
                return 2*a[0].start-a[1].start
            close = pick(lambda a:abs(r.start-projected(a)))
            yield 2,r.line,correct(close,oldest,pick(projected))
        few = pick(lambda a:sum(q.size for q in a))
        yield 3,r.line,correct(few,pick(len),oldest)
        predictions = first_gap(oldest),median(map(first_gap,available)),first_gap(recent)
        yield 4,r.line,tuple(abs(r.gaps[0]-x)/10_000 for x in predictions)


if __name__=='__main__':
    data = excerpts(Path(sys.argv[1]))
    for variant in ('main','strict','first'):
        report(data,variant,score)
