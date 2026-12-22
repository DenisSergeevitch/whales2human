"""Can short types select a long repertoire in an area's first survey year?"""
import csv
import sys
from collections import Counter, defaultdict
from datetime import date
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
from random import Random
from statistics import mean, quantiles


PIN = '96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf'


def read(path, remove):
    if sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError('Expected Pacific S02 v2')
    cuts = Counter()
    seen = defaultdict(list)
    rows = defaultdict(lambda: defaultdict(Counter))
    for_dates = defaultdict(set)
    with path.open(encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            try:
                day = date.fromisoformat(r['date'])
                if str(day.year) != r['year']:
                    raise ValueError()
            except ValueError:
                cuts['date'] += 1
                continue
            a, c, t = r['loc'], r['clan_name'], r['coda_type']
            n = int(r['nclicks'])
            if set((a,c,t)) & {'','NA','#N/A'} or 'NOISE' in t or not 3 <= n <= 10:
                cuts['labels/count'] += 1
                continue
            gaps = tuple(round(float(r[f'ICI{i}'])*1e9) for i in range(1,n))
            if min(gaps) <= 0:
                cuts['gap'] += 1
                continue
            previous = seen[day,n]
            if remove and any(max(abs(x-y) for x,y in zip(gaps,g)) < 2000000 for g in previous):
                cuts['copy'] += 1
                continue
            previous.append(gaps)
            rows[(day.year,a,c),n >= 6][day][n,t] += 1
            for_dates[day.year,a].add(day)
            cuts['used long' if n >= 6 else 'used short'] += 1
    print('counts',dict(cuts))
    for (year,a), days in sorted(for_dates.items()):
        print('dates',year,a,*map(str,sorted(days)))
    for (cell,long),days in sorted(rows.items()):
        print('support',*cell,'long' if long else 'short',len(days),
              sum(v.total() for v in days.values()))
    return {key:average([proportions(day) for day in dates.values()])
            for key,dates in rows.items()}


def proportions(counts):
    return {k:F(v,counts.total()) for k,v in counts.items()}


def average(profiles):
    out = Counter()
    for p in profiles:
        out.update(p)
    return {k:v/len(profiles) for k,v in out.items()}


def tv(p,q):
    return sum(abs(p.get(k,0)-q.get(k,0)) for k in p.keys() | q.keys())/2


def avg(rows):
    return tuple(mean(v) for v in zip(*rows))


def fmt(v):
    return ' '.join(f'{float(x):.9f}' for x in v)


def run(path, remove):
    print('remove copies',remove)
    data = read(path,remove)
    first = {}
    cells = sorted({k for k,_ in data})
    complete = [k for k in cells if (k,True) in data and (k,False) in data]
    print('cells',len(cells),'complete',len(complete))
    scores = defaultdict(list)
    for target in cells:
        year,area,clan = target
        if year != first.setdefault(area,year):
            continue
        donors = sorted([k for k in complete if k[0] < year and k[1] != area],
                        key=lambda k:(-k[0],k[1],k[2]))
        same = [k for k in donors if k[2] == clan]
        if target not in complete or len(donors) < 2 or not same:
            print('skip',*target,'short/long',(target,False) in data,(target,True) in data,
                  'donors',len(donors),len(same))
            continue
        def distance(k):
            return tv(data[target,False],data[k,False])
        chosen = min(donors,key=distance)
        own = min(same,key=distance)
        hidden = data[target,True]
        losses = {k:tv(hidden,data[k,True]) for k in donors}
        result = (losses[chosen],tv(hidden,average([data[k,True] for k in same])),
                  tv(hidden,average([data[k,True] for k in donors])),losses[donors[0]],
                  mean(losses.values()),losses[own])
        print('case',*target,len(donors),len(same),*chosen,*own,fmt(result))
        scores[area].append(result)
    by_area = [avg(v) for v in scores.values()]
    for a,values in scores.items():
        print('area',a,len(values),fmt(avg(values)))
    print('total',sum(map(len,scores.values())),len(by_area),fmt(avg(by_area)))
    for i in range(1,5):
        rng = Random(1187)
        gains = [float(v[i]-v[0]) for v in by_area]
        omit = [(sum(gains)-g)/(len(gains)-1) for g in gains]
        samples = [sum(rng.choices(gains,k=len(gains)))/len(gains) for _ in range(4999)]
        q = quantiles(samples,n=40,method='inclusive')
        print('gain',i,fmt([mean(gains),min(omit),max(omit),q[0],q[-1]]))


if __name__ == '__main__':
    for remove in (True,False):
        run(Path(sys.argv[1]),remove)
