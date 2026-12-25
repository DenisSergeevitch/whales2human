"""Retrospective compatibility of roles in one tag view per date."""
import argparse
import csv
from collections import Counter, defaultdict
from datetime import datetime
from fractions import Fraction as F
from hashlib import sha256
from math import dist
from pathlib import Path
from statistics import mean, median
from typing import NamedTuple

HASH = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
TEN = 10**8


class Call(NamedTuple):
    line: int
    role: int
    start: int
    end: int
    shape: tuple
    pulse: object
    labels: tuple


def load(path):
    if sha256(path.read_bytes()).hexdigest() != HASH:
        raise ValueError('Expected S19A as in SOURCES.md')
    days = defaultdict(list)
    with path.open(newline='',encoding='utf-8') as f:
        for i,r in enumerate(csv.DictReader(f),2):
            text = r['Date'].replace('מרץ','03').replace('מאי','05')
            days[datetime.strptime(text,'%d-%m-%Y').date().isoformat()].append((i,r))
    flow = Counter()
    for day, rows in sorted(days.items()):
        counts = Counter(r['Tag'] for i,r in rows)
        tag = min(counts,key=lambda k:(-counts[k],k))
        parts = defaultdict(list)
        for i,r in rows:
            if r['Tag']!=tag:
                flow['other tag'] += 1
                continue
            n = int(r['nClicks'])
            gaps = [round(1e7*float(r.get(f'ICI{k}') or 0)) for k in range(1,n)]
            if n<3 or min(gaps)<=0:
                flow['short or incomplete'] += 1
                continue
            t = round(float(r['TsTo'])*1e7)
            p = [F(r.get(f'IPI{k}') or '0') for k in range(1,n+1)]
            p = [v for v in p if v>0]
            duration = sum(gaps)
            c = Call(i,int(r['Whale']),t,t+duration,tuple(g/duration for g in gaps),
                     median(p) if len(p)>=3 else None,
                     (r['guy_coda_type'],r['decision_tree_coda_type']))
            parts[r['REC']].append(c)
            flow['rows'] += 1
            flow['clicks'] += n
        print('source',day,tag,counts[tag],len(parts))
        for rec, group in sorted(parts.items()):
            yield day, sorted(group,key=lambda x:(x.start,x.line))
    print('source flow', dict(flow))


def overlap(track):
    return any(x.end>y.start for x,y in zip(track,track[1:]))


def capacity(day, group, roles, scores, flow, details):
    if len(roles)<2:
        flow['single role'] += 1
        return
    k = len(roles)
    peak = max(sum(a.start <= b.start < a.end for a in group) for b in group)
    conflict = any(overlap([c for c in group if c.role==r]) for r in roles)
    flow['multiple'] += 1
    flow['same overlap'] += conflict
    scores['H1'][day].append((int(peak==k),int(2==k)))
    if details:
        print('H1',day,group[0].line,k,peak,int(conflict))


def assign(day, group, scores, flow, details):
    history = defaultdict(list)
    times = Counter(c.start for c in group)
    for c in group:
        candidates = {k:v[-1] for k,v in history.items()
                      if c.start-v[-1].start <= TEN and all(u.end<=c.start for u in v)}
        history[c.role].append(c)
        if times[c.start]!=1:
            flow['tie time'] += 1
            continue
        if len(candidates)<2:
            flow['few tracks'] += 1
            continue
        def vote(loss):
            return min(candidates,key=lambda k:(loss(candidates[k]),k))
        idle = vote(lambda x:x.end)
        recent = vote(lambda x:-x.end)
        scores['H2'][day].append((int(idle==c.role),int(recent==c.role)))
        frequency = min(candidates,key=lambda k:(
            -sum(c.start-TEN<=u.start<c.start for u in history[k]),k))
        scores['frequency'][day].append((int(idle==c.role),int(frequency==c.role)))
        flow['choices'] += 1
        flow['outside'] += c.role not in candidates
        if details:
            print('H2',day,c.line,c.role,idle,recent,frequency,*(u.line for k,u in sorted(candidates.items())))
        if c.pulse is None or any(x.pulse is None for x in candidates.values()):
            flow['pulse unavailable'] += 1
            continue
        voice = vote(lambda u:abs(c.pulse-u.pulse))
        length = vote(lambda u:abs((c.end-c.start)-(u.end-u.start)))
        scores['H3'][day].append(tuple(int(x==c.role) for x in (voice,idle,recent,length)))
        if details:
            print('H3',day,c.line,c.role,voice,idle,recent,length)


def exchange(day,group,scores,flow,details):
    used = {'disjoint':set(),'same':set(),'both':set()}
    for i,(a,b) in enumerate(zip(group,group[1:])):
        if (len(a.shape)!=4 or len(b.shape)!=4 or a.role==b.role
                or b.start-a.start>TEN or a.end>b.start):
            flow['pair ineligible'] += 1
            continue
        tracks = (a.role,b.role)
        def members(role,swap):
            return [c for j,c in enumerate(group)
                    if (tracks[1-j+i] if swap and i<=j<=i+1 else c.role)==role]
        if any(overlap(members(r,s)) for r in tracks for s in (False,True)):
            flow['conflict'] += 1
            continue
        before = [[u for u in group[:i] if len(u.shape)==4 and u.role==r] for r in tracks]
        after = [[u for u in group[i+2:] if len(u.shape)==4 and u.role==r] for r in tracks]
        if not all(before+after):
            flow['missing flank'] += 1
            continue
        def cost(x,y):
            return sum(dist(prior[-1].shape,u.shape)+dist(u.shape,later[0].shape)
                       for prior,u,later in zip(before,(x,y),after))
        old,new = cost(a,b),cost(b,a)
        win = (old<new) if old!=new else 0.5
        flow['exchange'] += 1
        scores['H4'][day].append((float(win),0.5))
        context = [a,b]+[z[-1] for z in before]+[z[0] for z in after]
        names_agree = len({v.labels for v in context})==1
        loc = {v.line for v in context}
        checks = []
        for label, busy in used.items():
            if (label!='disjoint' and not names_agree) or (label!='same' and busy & loc):
                continue
            busy.update(loc)
            checks.append(label)
            scores[label][day].append((float(win),0.5))
        if details:
            print('H4',day,a.line,b.line,*(z[-1].line for z in before),
                  *(z[0].line for z in after),round(old,9),round(new,9),*checks)


def summary(scores):
    for k,dates in scores.items():
        stats = {}
        for d,rows in dates.items():
            stats[d] = tuple(map(mean,zip(*rows)))
            print('hits',k,d,len(rows),*map(sum,zip(*rows)))
        for label, subset in [('all',list(dates)),('early',[d for d in dates if d<='2015-03-31']),
                              ('later',[d for d in dates if d>'2015-03-31'])]:
            if subset:
                print(label,k,len(subset),sum(len(dates[d]) for d in subset),
                      *(round(mean(x),6) for x in zip(*(stats[d] for d in subset))))
        if len(dates)>1:
            for d in dates:
                print('omit',k,d,*(round(mean(x),6) for x in zip(*(stats[s] for s in stats if s!=d))))


def main(path,details):
    scores = {f'H{i}':defaultdict(list) for i in range(1,5)}
    scores.update({s:defaultdict(list) for s in ('frequency','disjoint','same','both')})
    flow = Counter()
    for day,group in load(path):
        capacity(day,group,{u.role for u in group},scores,flow,details)
        assign(day,group,scores,flow,details)
        exchange(day,group,scores,flow,details)
    print('comparisons',dict(flow))
    summary(scores)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('csv',type=Path)
    p.add_argument('--details',action='store_true')
    args = p.parse_args()
    main(args.csv,args.details)
