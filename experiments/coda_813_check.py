"""T-813. Independent calculation in integer click positions."""
import csv
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from hashlib import sha256
from itertools import combinations
from statistics import mean, median


def read(local=False):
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
                clicks = clicks[:1] if local else []
            data[a[14]].append((int(a[65]),clicks))
        for rec,calls in data.items():
            if any(not t for _,t in calls):
                continue
            calls.sort(key=lambda c:c[1][0])
            if local:
                # A single timestamp marks an invalid onset in this reader.
                bad = {t[0] for _,t in calls if len(t)==1}
                for (i,t),(j,s) in combinations(calls,2):
                    if t[0]==s[0] or (i==j and len(t)>1 and len(s)>1 and t[-1]>s[0]):
                        bad.update((t[0],s[0]))
                yield d,rec,[(i,t[:1] if t[0] in bad else t) for i,t in calls],False
                continue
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
    history = defaultdict(list)
    until = None
    for role,marks in calls:
        t = marks[0]
        if len(marks)==1:
            until = t+100_000_000
            continue
        if until is not None and t<=until:
            history[role].append(marks)
            continue
        keys = []
        for k in sorted(history):
            past = [v for v in history[k] if v[0]>=t-100_000_000]
            if not past or any(v[-1]>t for v in past):
                continue
            last = past[-1]
            when = last[0]+(last[0]-past[-2][0]) if len(past)>1 else None
            keys.append((last[-1],past[0 if label=='first' else -1][0],when,
                         sum(map(len,past)),len(past),last[1]-last[0],k))
        history[role].append(marks)
        if len(keys)<2:
            continue
        done = min(keys,key=lambda k:k[0])
        begin = min(keys,key=lambda k:k[1])
        recent = max(keys,key=lambda k:k[0])

        def hit(*choices):
            return [int(c[-1]==role) for c in choices]

        if '-' in label:
            # Verify a tie can change only H3 for these pinned excerpts.
            for action in (lambda u:u[0],lambda u:-u[0],lambda u:u[1]):
                assert sum(action(k)==min(map(action,keys)) for k in keys)==1
            if all(x[2] is not None for x in keys):
                for action in (lambda u:abs(u[2]-t),lambda u:u[2]):
                    assert sum(action(k)==min(map(action,keys)) for k in keys)==1
            if done!=begin:
                yield 5,hit(done,begin)
            if len(keys)==2:
                yield 6,hit(done,begin)
        yield 1,hit(done,begin)
        if all(x[2] is not None for x in keys):
            yield 2,hit(min(keys,key=lambda k:abs(k[2]-t)),done,min(keys,key=lambda k:k[2]))
        if label.endswith('-split'):
            credit = []
            for col in (3,4):
                best = min(r[col] for r in keys)
                winners = [v[-1] for v in keys if v[col]==best]
                credit.append(winners.count(role)/len(winners))
            yield 3,credit+hit(done)
        else:
            yield 3,hit(min(keys,key=lambda k:k[3]),min(keys,key=lambda k:k[4]),done)
        errs = [done[5],median(x[5] for x in keys),recent[5]]
        yield 4,[abs(marks[1]-t-u)*.0001 for u in errs]


table = list(read())
for panel in ('main','strict','first'):
    replay(table,panel)


for subset,records in [('whole',table),('local',list(read(local=True)))]:
    for tie in ('small','split'):
        replay(records,subset+'-'+tie)
