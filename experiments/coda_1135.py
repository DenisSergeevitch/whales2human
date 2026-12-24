"""T-1135. Compare templates after a missing season and an artificial omission."""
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



def index(screen):
    seasons=defaultdict(set)
    rows=defaultdict(lambda:defaultdict(lambda:defaultdict(list)))
    for d,l,c,n,t,g in read(Path(sys.argv[1]),screen):
        seasons[c,l,d.year].add(d)
        rows[c,l,(n,t)][d.year][d].append(g)
    return seasons,rows


def template(days,tempo):
    dates=[]
    for rows in days.values():
        shapes=[]
        for g in rows:
            z=sum(g)
            if tempo and 10*max(tempo,z)>11*min(tempo,z):
                continue
            shapes.append(tuple(x/z for x in g))
        if shapes:
            dates.append(tuple(map(median,zip(*shapes))))
    if dates:
        return tuple(map(median,zip(*dates)))


def distance(x,y):
    return sum((a-b)**2 for a,b in zip(x,y))**.5


def assess(seasons,rows,match):
    groups=defaultdict(lambda:defaultdict(list))
    recent=[]
    eligible=Counter()
    support=Counter()
    for (c,l,year),days in sorted(seasons.items()):
        if len(days)<2:
            continue
        for (caller,loc,t),series in rows.items():
            if caller!=c or loc!=l:
                continue
            prior=sorted(y for y in series if y<year)[-2:]
            later=sorted(y for y in series if y>year)
            if len(prior)<2 or not later:
                continue
            neighbors=[v[year] for (k,a,s),v in rows.items() if k!=c and a==l and s==t and year in v]
            if not neighbors:
                continue
            hide=year in series
            eligible[hide]+=1
            back=series[later[0]]
            target=template(back,None)
            tempo=median(sum(g) for v in back.values() for g in v) if match else None
            before=[template(series[y],tempo) for y in prior]
            local=[x for v in neighbors if (x:=template(v,tempo))]
            if not hide:
                support[all(before),bool(local)]+=1
                print("availability",c,l,year,t,"own seasons",sum(map(bool,before)),"neighbors",len(local))
            if not all(before) or not local:
                continue
            own=distance(target,average(before))
            other=distance(target,average(local))
            groups[c,l,year][hide].append((own,other))
            now=template(series[year],tempo) if hide else None
            if now:
                recent.append((c,l,year,own,other,distance(target,now)))
            if not hide:
                print('absence',c,l,year,t,prior,later[0],'errors',own,other)
    print('eligible before time matching, observed gap and artificial',eligible[False],eligible[True])
    print('support [both, own only, others only, neither]',
          *(support[i,j] for i in [True,False] for j in [True,False]))
    pair=[]
    keys=set()
    for k,v in sorted(groups.items()):
        print('year',k,'counts',len(v[False]),len(v[True]),'matched local years',len(v[False])>0 and len(v[True])>0)
        if not v[False] or not v[True]:
            continue
        cell=average(v[False])+average(v[True])
        print('paired year',k,fmt(cell))
        pair.append(cell)
        keys.add(k)
    for hide in [False,True]:
        panels=[average(v[hide]) for v in groups.values() if v[hide]]
        print('artificial',hide,'unpaired and paired years',len(panels),'means',fmt(average(panels)) if panels else 'none')
    restricted=defaultdict(list)
    for c,l,y,x,z,w in recent:
        if (c,l,y) in keys:
            restricted[c,l,y].append((x,z,w))
    print('recent reference',len(restricted),sum(map(len,restricted.values())),'means',
          fmt(average([average(v) for v in restricted.values()])) if restricted else 'none')
    print('paired',len(pair),'areas',len({k[1] for k in keys}),'means',fmt(average(pair)) if pair else 'none')
    if len(pair)>1:
        gains=[(0.,b-a,b-a-d+c) for a,b,c,d in pair]
        uncertainty(gains)


for screen in (True,False):
    print('copy screen',screen)
    seasons,rows=index(screen)
    for match in (True,False):
        print('tempo matching',match)
        assess(seasons,rows,match)
