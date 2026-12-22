import csv
import sys
import hashlib
from pathlib import Path
from collections import Counter,defaultdict
from itertools import combinations,product
from datetime import date
from statistics import mean,median,variance,quantiles
from math import log,exp
from random import Random

PIN = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"


def read(path,screen):
    if hashlib.sha256(path.read_bytes()).hexdigest()!=PIN:
        raise ValueError('Unexpected S02')
    copies = defaultdict(list)
    skipped = Counter()
    accepted = 0
    with path.open(encoding='utf-8-sig',newline='') as f:
        for r in csv.DictReader(f):
            try:
                d = date.fromisoformat(r['date'])
                if d.year!=int(r['year']):
                    raise ValueError
            except ValueError:
                skipped['date']+=1
                continue
            n = int(r['nclicks'])
            if not 3<=n<=10 or r['clan_name'] in ('','NA','#N/A') or r['coda_type'] in ('','NA','#N/A'):
                skipped['labels or size']+=1
                continue
            gaps = tuple(round(float(r[f'ICI{j}'])*10**9) for j in range(1,n))
            if min(gaps)<=0:
                skipped['interval']+=1
                continue
            prior = copies[d,n]
            if screen and any(all(abs(g-h)<2000000 for g,h in zip(gaps,v)) for v in prior):
                skipped['copy']+=1
                continue
            prior.append(gaps)
            accepted += 1
            yield d,r['loc'],r['clan_name'],n,r['coda_type'],gaps
    print('eligible',accepted,'excluded',dict(skipped))


def average(vectors):
    return tuple(map(mean,zip(*vectors)))


def fmt(x):
    return ' '.join(f'{v:.11f}' for v in x)


def uncertainty(losses):
    gains = [(b-a,c-a) for a,b,c in losses]
    rng = Random(1110)
    draws = [average(rng.choices(gains,k=len(gains))) for _ in range(9999)]
    print('gains',fmt(average(gains)))
    if len(gains)>1:
        omitted = [average(gains[:i]+gains[i+1:]) for i in range(len(gains))]
        print('omission min',fmt(map(min,zip(*omitted))),'max',fmt(map(max,zip(*omitted))))
    for j,q in enumerate(zip(*draws)):
        bounds = quantiles(q,n=40,method='inclusive')
        print('paired bootstrap',j+1,bounds[0],bounds[-1])

def examples(screen):
    weeks = defaultdict(lambda: [[],[]])
    rows = list(read(Path(sys.argv[1]),screen))
    first = {}
    for d,l,c,n,t,gaps in rows:
        key = c,l,d.year
        first[key] = min(d,first.get(key,d))
    for d,l,c,n,t,gaps in rows:
        key = c,l,d.year
        j = (d-first[key]).days//7
        if j in (0,1):
            weeks[key][j].append((d,(n,t)))
    return {k:v for k,v in weeks.items() if min(map(len,v))}


def trial(rows,n,last):
    a,b = [[t for _,t in (week[-n:] if last else week[:n])] for week in rows]
    hist = Counter(Counter(a).values())
    u,v = hist[1],hist[2]
    k = u*(u+1)/(2*(v+1))
    estimate = k*(1-exp(-u/k)) if k else 0.
    return len(set(b)-set(a)),u,v,estimate


def score(weeks,last,strict,omitted=None):
    out = defaultdict(list)
    areas = set()
    for key,rows in sorted(weeks.items()):
        if strict and min(len(set(d for d,_ in week)) for week in rows)<2:
            continue
        training = defaultdict(list)
        for k,v in weeks.items():
            if k[2]!=key[2]:
                training[k[2]].append(v)
        if len(training)<2:
            continue
        cap = sorted(max(min(map(len,p)) for p in v) for v in training.values())[-2]
        n = min(cap,*map(len,rows))
        y,u,v,estimate = trial(rows,n,last)
        baseline = median(median(trial(p,n,last)[0] for p in others if min(map(len,p))>=n)
                          for others in training.values() if any(min(map(len,p))>=n for p in others))
        losses = abs(y-estimate),y,abs(y-baseline)
        if omitted is None:
            print(*key, 'weeks',*map(len,rows),'cap',n,'rare',u,v,'target',y,
                  'prediction and peer',estimate,baseline,'losses',fmt(losses))
        out[key[2]].append(losses)
        areas.add(key[1])
    losses = list(map(average,out.values()))
    print('omitted',omitted,'last',last,'strict',strict,'years',len(losses),'areas',len(areas),'means',fmt(average(losses)))
    if omitted is None:
        uncertainty(losses)


for screen in [True,False]:
    print('filter',screen)
    eligible = examples(screen)
    for last,strict in [(False,False),(True,False),(False,True)]:
        score(eligible,last,strict)

    if screen:
        for y in sorted(set(k[-1] for k in eligible)):
            score({k:v for k,v in eligible.items() if k[-1]!=y},False,False,y)
