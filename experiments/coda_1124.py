"""T-1124. Primary S02 comparison by date and group."""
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


def datum(rows):
    return average(rows),sum(variance(z) for z in zip(*rows))/len(rows)


def records(screen):
    groups = defaultdict(lambda:defaultdict(list))
    for d,l,c,n,t,g in read(Path(sys.argv[1]),screen):
        groups[c,l,n,t][d].append(tuple(x/sum(g) for x in g))
    out = defaultdict(list)
    for key,calendar in groups.items():
        valid = {d:datum(v) for d,v in calendar.items() if len(v)>=2}
        for d,e in combinations(sorted(valid),2):
            v,s = valid[d]
            w,r = valid[e]
            raw = sum((x-y)**2 for x,y in zip(v,w))
            out[key].append((d,e,raw-s-r,raw))
    return out


def fit(train,j):
    avg = average(average((v[j],v[3],v[j]**2,v[j]*v[3]) for v in vs) for vs in train.values())
    x,y,x2,xy = avg
    b = max(0,(xy-x*y)/(x2-x*x)) if x2>x*x else 0
    return y-b*x,b


def run(data,label):
    use_raw = label=='raw'
    groups = []
    years = set()
    num_pairs = num_cells = negative = 0
    for clan in sorted({k[0] for k in data}):
        train = defaultdict(list)
        tests = defaultdict(list)
        for key,rows in data.items():
            for d,e,adjusted,raw in rows:
                x = (e-d).days/365
                line = 1-exp(-x),0,x,raw if use_raw else adjusted,d,e
                if key[0]!=clan and e.year<2010:
                    train[key].append(line)
                elif key[0]==clan and e.year>=2010:
                    tests[key].append(line)
        if not tests or len(train)<3 or len({z[2] for v in train.values() for z in v})<2:
            print('abstain',clan,len(train),len(tests))
            continue
        fitlines = [fit(train,i) for i in range(3)]
        errors = defaultdict(list)
        examples = []
        for key,rows in tests.items():
            for z in rows:
                y = z[3]
                negative += int(y<0)
                years.add(z[5])
                preds = [a+b*z[j] for j,(a,b) in enumerate(fitlines)]
                loss = [(y-t)**2 for t in preds]
                errors[key].append(loss)
                examples.append((loss[0]-loss[1],key,z[4],z[5],y,preds))
        mu = average(average(vs) for vs in errors.values())
        groups.append(mu)
        num_pairs += len(examples)
        num_cells += len(tests)
        print('clan',label,clan,'fit cells',len(train),'test',len(tests),len(examples),'mse',fmt(mu))
        print('coefficients',fitlines)
        print('example',max(examples))
        if '--dates' in sys.argv:
            for key,values in sorted(errors.items()):
                print('cell',key,len(values),fmt(average(values)))
    print(label,'clans',len(groups),'cells',num_cells,'date-pairs',num_pairs,'negative',negative,
          'means',fmt(average(groups)))
    print('target dates',len(years),min(years),max(years))
    uncertainty(groups)


if __name__=='__main__':
    screened = records(True)
    run(screened,'main')
    run(records(False),'all')
    run(screened,'raw')
