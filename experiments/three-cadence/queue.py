"""Explore order under locally independent start trains."""
from collections import Counter, defaultdict
from pathlib import Path
from runpy import run_path
from statistics import fmean
from random import Random
import sys
import numpy as np

root = Path(sys.argv[1])
exp = Path(__file__).resolve().parents[1]
tag = run_path(str(exp/'onset-order/score.py'))
audit = run_path(str(exp/'half-second/sections.py'))
roles = root/'roles.csv'
data = tag['read'](roles,tag['DEV'],collapse_zeros=True,retagged=True)
meta = audit['rows'](roles,'17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
original = audit['rows'](root/'dialogues.csv','1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2')
keys = audit['crosswalk'](meta,original)
for i,event in data.pop('sw061b00').items():
    data.setdefault('sw061b00_'+keys[i],{})[i] = event
for rec in ('sw061b002_14375','sw085a001_1109','sw085a002_9376'):
    del data[rec]
S = tag['MS']*1000

W = 8*S
trio = (1, 2, 3)
blocks = {rec: sorted((x[0], a, i, x[-1]) for i, (a, x) in block.items())
          for rec, block in sorted(data.items()) if set(trio) <= {a for a, x in block.values()}}


def forecasts(events, rec=None):
    detailed = rec is not None
    last, ends = {}, {}
    n = wins = 0
    prior = -2
    free = 0
    totals = [0]*4
    for j, (s, a, i, e) in enumerate(events):
        last[a] = s
        ends[a] = max(e, ends.get(a, e))
        if j == len(events)-1 or events[j+1][0] == s or (j and events[j-1][0] == s):
            continue
        if any(r not in last for r in trio):
            continue
        t, b, k, _ = events[j+1]
        valid = t-s <= W and b in trio and (j+2 == len(events) or events[j+2][0] != t)
        order = sorted(trio, key=last.get)
        oldest = [r for r in trio if last[r] == last[order[0]]]
        hit = int(b in oldest)/len(oldest)
        recent = last[order[0]] >= s-W
        if valid and len(oldest) == 1:
            if prior == j-1:
                if detailed:
                    print('pair', rec, events[j-1][2], i, k, previous, int(hit), int(recent))
                if recent:
                    totals[2*previous] += 1
                    totals[2*previous+1] += int(hit)
                    if detailed and j-1 >= free:
                        spaced[previous].append(int(hit))
                        free = j+2
                if detailed and not previous:
                    extended.append(int(hit))
            if recent:
                prior, previous = j, int(hit)
        if not recent:
            continue
        if detailed and events[-1][0]-s >= W:
            covered.append((int(valid), hit if valid else 0))
        if not valid:
            continue
        n += 1
        wins += hit
        if detailed:
            def score(values):
                best = [r for r in trio if values[r] == min(values.values())]
                return int(b in best)/len(best)
            freq = Counter(r for u, r, _, _ in events[:j+1] if u >= s-W)
            end = score({r:min(s, ends[r]) for r in trio})
            middle = int(b == order[1]) if len(set(map(last.get,trio))) == 3 else None
            assert middle is not None
            row = (hit, end, middle, int(a != b)/(3-int(a in trio)),
                   score({r:-freq[r] for r in trio}))
            if a in trio and b != a:
                rivals.append(hit)
            finish = [min(s, ends[r]) for r in trio]
            if finish.count(min(finish)) == 1 and min(trio,key=ends.get) != order[0]:
                disagreements.append((hit,end))
            cases.append((rec, row))
            print('case', rec, i, k, b, *row)
    return n, wins, *totals


cases, covered, rivals, disagreements = [], [], [], []
spaced, extended = [[], []], []
observed_rows = [(rec,*forecasts(events, rec)) for rec,events in blocks.items()]


def contrast(rows):
    n0,h0,n1,h1 = map(sum,zip(*(r[3:] for r in rows)))
    delta = h0/n0-h1/n1 if n0 and n1 else None
    return n0,h0,n1,h1,delta


for day in sorted({r[0][2:6] for r in observed_rows} | {'all','omit061b'}):
    subset = [r for r in observed_rows if day in ('all',r[0][2:6])
              or (day=='omit061b' and r[0][2:6]!='061b')]
    print('contrast',day,*contrast(subset))
print('spaced',[(len(x),sum(x)) for x in spaced], 'extended',len(extended),sum(extended))
for key in sorted({r for r,_ in cases} | {r[2:6] for r,_ in cases} | {'all'}):
    rows = [x for r,x in cases if key in (r, r[2:6], 'all')]
    print(key, len(rows), *map(sum,zip(*rows)))
print('rivals',len(rivals),sum(rivals))
print('distinct-end disagreements',len(disagreements),*map(sum,zip(*disagreements)))
print('covered', len(covered), *map(sum,zip(*covered)))
for shift in (-2, 2):
    def moved():
        for events in blocks.values():
            yield forecasts(sorted((s+shift*(S//1000)*{2:1,3:-1}.get(a,0),a,i,e)
                                   for s,a,i,e in events))
    print('shift', shift, *map(sum,zip(*moved())))


def split(events):
    starts = defaultdict(list)
    for s,a,_,_ in events:
        if starts and s-prev > W:
            yield starts
            starts = defaultdict(list)
        starts[a].append(s)
        prev = s
    yield starts


def simulate(bout, mode):
    lo = min(x[0] for x in bout.values())
    span = max(x[-1] for x in bout.values())-lo+1
    events = []
    for a,x in bout.items():
        if mode == 'rotate':
            delta = rng.randrange(span)
            times = [lo+(u-lo+delta)%span for u in x]
        else:
            gaps = [v-u for u,v in zip(x,x[1:])]
            if mode == 'local':
                for j in range(1, len(gaps), 2):
                    if rng.randrange(2):
                        gaps[j-1], gaps[j] = gaps[j], gaps[j-1]
            else:
                rng.shuffle(gaps)
            times = [x[0]]
            for gap in gaps:
                times.append(times[-1]+gap)
        events.extend((t,a,0,t) for t in times)
    return forecasts(sorted(events))


bouts = [(rec,b) for rec,events in blocks.items() for b in split(events) if set(trio)<=b.keys()]
for mode in ('permute','rotate','local'):
    rng = Random(1637)
    rates = defaultdict(list)
    differences, conditional = [], []
    for _ in range(999):
        draws = [(rec,*simulate(b,mode)) for rec,b in bouts]
        n0,h0,n1,h1,diff = contrast(draws)
        if diff is not None:
            differences.append(diff)
            conditional.append((h0/n0,h1/n1))
        for omit in ('none','061b'):
            sub = [(n,w) for r,n,w,*_ in draws if r[2:6]!=omit]
            n,w = map(sum,zip(*sub))
            if n:
                rates[omit].append(w/n)
    print("conditional", mode, *map(fmean,zip(*conditional)))
    print('difference',mode,len(differences),fmean(differences),
          np.quantile(differences,[.025,.975]),
          (1+sum(d>=contrast(observed_rows)[-1] for d in differences))/(1+len(differences)))
    for omit,vals in rates.items():
        observed = fmean(x[0] for r,x in cases if r[2:6]!=omit)
        print(mode,omit,len(vals),observed,fmean(vals),np.quantile(vals,[.025,.975]),
              (1+sum(v>=observed for v in vals))/(1+len(vals)))
