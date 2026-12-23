"""T-1121. Primary S02 comparison by date and group."""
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
    if len(losses)<2:
        print('gains',fmt(average(gains)))
        print('one area only, no area interval or omission')
        return
    rng = Random(1110)
    draws = [average(rng.choices(gains,k=len(gains))) for _ in range(9999)]
    print('gains',fmt(average(gains)))
    if len(gains)>1:
        omitted = [average(gains[:i]+gains[i+1:]) for i in range(len(gains))]
        print('omission min',fmt(map(min,zip(*omitted))),'max',fmt(map(max,zip(*omitted))))
    for j,q in enumerate(zip(*draws)):
        bounds = quantiles(q,n=40,method='inclusive')
        print('paired bootstrap',j+1,bounds[0],bounds[-1])


def estimate(vals):
    a,b,c,xy,xx = average(vals)
    return a,b,c,xy/xx if xx else float('nan')


def run(label):
    data = defaultdict(lambda:defaultdict(list))
    for d,l,c,n,t,g in read(Path(sys.argv[1]),label=='main'):
        data[l,c,n][d].append((t,log(sum(g)/1e9)))
    eligible = defaultdict(list)
    for (l,c,n),days in data.items():
        for year in sorted({d.year for d in days}):
            early = [rows for d,rows in days.items() if d.year<year]
            names = {t for rows in early for t,_ in rows}
            if len(names)<2:
                continue
            freq = {t:mean(sum(a==t for a,v in rows)/len(rows) for rows in early) for t in names}
            for t in sorted(names):
                in_type,other = [],[]
                for d,rows in days.items():
                    if d.year!=year:
                        continue
                    for test,dest in [(True,in_type),(False,other)]:
                        z = [v for a,v in rows if (a==t)==test]
                        if z:
                            dest.append(median(z))
                if len(in_type)>=2 and other:
                    eligible[l,year,n,t].append((c,mean(in_type)-mean(other),freq))
    results = defaultdict(lambda:defaultdict(list))
    examples = []
    for key,items in sorted(eligible.items()):
        l,year,n,t = key
        for (a,va,fa),(b,vb,fb) in combinations(sorted(items),2):
            x = fa[t]-fb[t]
            y = va-vb
            alt = mean(abs(y+.10*(fa[i]-fb[j])) for i,j in product(sorted(fa),sorted(fb))
                       if i!=t and j!=t)
            outcome = (abs(y+.10*x),abs(y),alt,x*y,x*x)
            results[l,year][n,t].append(outcome)
            examples.append((outcome[0]-outcome[1],key,a,b,x,y,outcome[:3]))
    by_area = defaultdict(list)
    for (l,year),types in sorted(results.items()):
        by_area[l].append(average(average(pairs) for pairs in types.values()))
        if '--dates' in sys.argv:
            print('year',l,year,len(types),fmt(by_area[l][-1][:3]))
    groups = {k:average(v) for k,v in by_area.items()}
    print(label,'pairs',len(examples),'types by area-year',sum(map(len,results.values())),
          'area-years',len(results),'areas',len(groups),'means',fmt(estimate(groups.values())))
    for area,v in groups.items():
        print('area',area,fmt(estimate([v])))
        if len(groups)>1:
            print('omitting',area,fmt(estimate(z for k,z in groups.items() if k!=area)))
    uncertainty([v[:3] for v in groups.values()])
    if len(groups)==1:
        years = next(iter(by_area.values()))
        for j in range(len(years)):
            print('extra year omission',j+1,fmt(estimate(years[:j]+years[j+1:])))
    print('counterexample',max(examples))


if __name__=='__main__':
    for name in ('main','all'):
        run(name)
