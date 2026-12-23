"""T-1221. Fixed-budget recovery of catalogue labels on later years."""
import csv
import sys
from collections import Counter, defaultdict
from datetime import datetime
from itertools import permutations
from math import lcm
from pathlib import Path
from hashlib import sha256
from statistics import mean, pvariance

PINS = {
    'S02':'96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf',
    'S782M':'67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71',
}


def load(path, source, screen):
    if sha256(path.read_bytes()).hexdigest()!=PINS[source]:
        raise ValueError('Unexpected version of '+source)
    counts, previous = Counter(), defaultdict(list)
    with path.open(encoding='utf-8-sig') as f:
        for line,r in enumerate(csv.DictReader(f),2):
            try:
                d = datetime.strptime(r['date'],'%Y-%m-%d' if source=='S02' else '%m/%d/%Y').date()
                if str(d.year)!=r['year']:
                    raise ValueError()
            except ValueError:
                counts['date'] += 1
                continue
            n = int(r['nclicks'])
            t = r['coda_type' if source=='S02' else 'codatype']
            if n not in (4,5,6) or {t,r['loc'],r.get('clan_name','ok')} & {'','NA','#N/A'} or 'NOISE' in t:
                counts['metadata'] += 1
                continue
            g = tuple(round(float(r['ICI'+str(i)])*1e9) for i in range(1,n))
            if min(g)<=0:
                counts['gap'] += 1
                continue
            seen = previous[n,d]
            if screen and any(all(abs(x-y)<2000000 for x,y in zip(g,z)) for z in seen):
                counts['copy'] += 1
                continue
            seen.append(g)
            counts['kept'] += 1
            yield d,n,t,g,line
    print('rows',source,screen,dict(counts))


def choose(values):
    order = sorted(range(len(values)),key=lambda i:-values[i])
    return order[0],order[-1]


def rules(profiles):
    means = [tuple(map(mean,zip(*rows))) for rows in profiles]
    spread = [tuple(map(pvariance,zip(*rows))) for rows in profiles]
    ratio = [pvariance(x)/(mean(v)+1e12) for x,v in zip(zip(*means),zip(*spread))]
    pooled = [pvariance(x) for x in zip(*(g for rows in profiles for g in rows))]
    return choose(ratio),choose(pooled)


def codes(m):
    for plus,minus in permutations(range(m),2):
        bits = [4]*m
        bits[plus],bits[minus] = 5,3
        yield (plus,minus),bits


def decode(x,b):
    step = 640000000//(1<<b)
    return min((1<<b)-1,x//step)*step+step//2


def classify(train):
    # Exact squared distance comparisons. The squared norm of the test
    # point cancels across forms. All coordinates use integer ns.
    scale = lcm(*map(len,train.values()))
    weights = []
    for t,v in train.items():
        p = tuple(sum(x)*(scale//len(v)) for x in zip(*v))
        weights.append((t,sum(z*z for z in p),tuple(-2*scale*z for z in p)))
    def nearest(q):
        scores = [(b+sum(x*y for x,y in zip(w,q)),t) for t,b,w in weights]
        best = min(scores)[0]
        return {k for s,k in scores if s==best}
    return nearest


def avg(rows):
    return tuple(map(mean,zip(*rows)))


def fmt(values):
    return ' '.join(f'{x:.9f}' for x in values)


def aggregate(data,rare,omit=None):
    per_length = defaultdict(list)
    for key,days in data.items():
        if rare is not None and key not in rare:
            continue
        retained = [v for d,v in days.items() if d.year!=omit]
        if retained:
            per_length[key[0]].append(avg(retained))
    return avg([avg(v) for v in per_length.values()])


def run(path,s,split,screen):
    rows = list(load(path,s,screen))
    train = defaultdict(lambda:defaultdict(list))
    dates = defaultdict(set)
    tests = []
    for d,n,t,g,line in rows:
        if d.year<=split:
            train[n][t].append(g)
            dates[n,t].add(d)
        else:
            tests.append((d,n,t,g,line))
    for year in sorted({r[0].year for r in rows}):
        print('dates',s,'train' if year<=split else 'test',
              *sorted({d for d,*_ in rows if d.year==year}))
    data,rare = {},set()
    early = len(rows)-len(tests)
    held,overflow = 0,0
    for n in (4,5,6):
        keep = {t:v for t,v in train[n].items() if len(v)>=5 and len(dates[n,t])>=2}
        targets = [r for r in tests if r[1]==n]
        if len(keep)<3:
            print('skip length',s,n,len(keep),len(targets))
            continue
        m = n-1
        informative,variable = rules(list(keep.values()))
        rare.update((n,t) for t in sorted(keep,key=lambda t:(len(keep[t]),t))[:len(keep)//2])
        print('scheme',s,screen,n,len(keep),*informative,*variable,
              'bits',2+4*m,'header',(m*(m-1)).bit_length())
        lookup = classify(keep)
        scores = defaultdict(lambda:defaultdict(list))
        shown = set()
        for d,_,t,g,line in targets:
            if t not in keep:
                continue
            held += 1
            overflow += int(max(g)>=640000000)
            def credit(point):
                winner = lookup(point)
                return int(t in winner)/len(winner)
            v = {key:credit(tuple(decode(x,b) for x,b in zip(g,bits)))
                 for key,bits in codes(m)}
            values = (v[informative],credit(tuple(decode(x,4) for x in g)),
                      v[variable],mean(v.values()),credit(g))
            scores[t][d].append(values)
            direction = (values[0]>values[1])-(values[0]<values[1])
            if direction and direction not in shown:
                shown.add(direction)
                print('example',s,n,t,d,'line',line,fmt(values))
        print('coverage',s,n,'train calls',sum(map(len,keep.values())),
              'scored labels',len(scores),'test',sum(t in keep for _,_,t,g,i in targets),len(targets))
        for t,days in sorted(scores.items()):
            data[n,t] = {d:avg(v) for d,v in days.items()}
            for d,v in sorted(data[n,t].items()):
                print('day',s,screen,n,t,d,len(days[d]),fmt(v))
            print('type',s,n,t,(n,t) in rare,fmt(avg(data[n,t].values())))
    held_dates = sorted({d for days in data.values() for d in days})
    print('counts',s,screen,early,len(tests),held,len(data),len(held_dates),overflow)
    for subset,select in [('all',None),('rare',rare)]:
        print('summary',s,screen,subset,fmt(aggregate(data,select)))
    gains = []
    for year in sorted({d.year for d in held_dates}):
        x = aggregate(data,None,year)
        delta = [x[0]-v for v in x[1:4]]
        gains.append(delta)
        print('omit',s,year,fmt(delta))
    print('range',s,fmt(map(min,zip(*gains))),fmt(map(max,zip(*gains))))


if __name__=='__main__':
    for s,year,path in zip(PINS,(1999,2009),sys.argv[1:]):
        for screen in (True,False):
            run(Path(path),s,year,screen)
