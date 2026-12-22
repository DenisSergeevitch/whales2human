"""T-816. Independent replay with explicit unordered role pairs."""
import csv
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from hashlib import sha256
from itertools import combinations
from statistics import mean, median


def read():
    with open(sys.argv[1],'rb') as handle:
        if sha256(handle.read()).hexdigest()!='17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856':
            raise ValueError('Wrong retagged table')
    with open(sys.argv[1],encoding='utf-8',newline='') as f:
        lines = csv.reader(f)
        next(lines)
        byday = defaultdict(lambda:defaultdict(list))
        for a in lines:
            d,m,y = a[61].split('-')
            month = {'מרץ':'03','מאי':'05'}.get(m,m)
            byday[y+month+d][a[0]].append(a)

    def clock(s):
        return int(round(Decimal(s)*10**7))

    for d,recordings in byday.items():
        tag = max(sorted(recordings),key=lambda t:len(recordings[t]))
        data = defaultdict(list)
        for a in recordings[tag]:
            clicks = [clock(a[1])]
            for val in a[16:16+min(40,int(a[15])-1)]:
                clicks.append(clicks[-1]+clock(val))
            if len(clicks)!=int(a[15]) or len(clicks)<3 or any(x>=y for x,y in zip(clicks,clicks[1:])):
                clicks = []
            data[a[14]].append((int(a[65]),clicks))
        for rec,calls in data.items():
            if any(not t for _,t in calls):
                continue
            calls.sort(key=lambda c:c[1][0])
            if any(t[0]==s[0] or (i==j and t[-1]>s[0]) for (i,t),(j,s) in combinations(calls,2)):
                continue
            close = any(abs(x-y)<=20_000 for (i,t),(j,s) in combinations(calls,2)
                        if i!=j and s[0]<=t[-1]+20_000 for x in t for y in s)
            yield d,rec,calls,close


def replay(data,label):
    for p in ['early','late']:
        measures = defaultdict(lambda:defaultdict(list))
        recs = defaultdict(set)
        for d,rec,calls,collision in data:
            if (d<'20150401')!=(p=='early') or (label=='strict' and collision):
                continue
            for k,v in compare(calls,label):
                measures[k][d].append(v)
                recs[k].add((d,rec))
        for k in sorted(measures):
            z = measures[k]
            count = sum(len(a) for a in z.values())
            vals = [mean(mean(a[col] for a in day) for day in z.values())
                    for col in range(len(next(iter(z.values()))[0]))]
            print(label,p,k,count,len(recs[k]),len(z),'means',*(f'{v:.7f}' for v in vals))


def compare(calls,label):
    who,positions = zip(*calls)
    if len(who)<=5 or len(set(who))==1:
        return
    same = mean(int(i==j) for i,j in combinations(who,2))
    inner = mean(int(i==j) for i,j in zip(who[1:-2],who[2:-1]))
    yield 1,[int(who[0]==who[-1]),same,inner]
    yield 2,[.5*(int(who[0]!=who[1])+int(who[-2]!=who[-1])),1-inner]
    starts = [lst[0] for lst in positions]
    mid = median(y-x for x,y in zip(starts[1:-2],starts[2:-1]))
    yield 3,[(starts[-1]-starts[-2])*.0001,(starts[1]-starts[0])*.0001,mid*.0001]
    durations = []
    for i,x in calls:
        if i==who[-1] and len(x)==len(positions[-1]):
            durations.append(x[-1]-x[0])
    m = len(durations)
    if m>1:
        dev = [(m*x-sum(durations))/((m-1)*10_000) for x in durations]
        yield 4,[dev[-1],0,dev[0]]
    yield 5,[int(who[0]==i) for i in reversed(who[-2:])]
    if m>2:
        earlier = durations[:-1]
        control = ((m-1)*durations[0]-sum(earlier))/((m-2)*10_000)
        yield 6,[dev[-1],0,control]


table = list(read())
for panel in ('main','strict'):
    replay(table,panel)
