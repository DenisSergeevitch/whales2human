"""T-1122. Within-clan ordering of unit durations across named types."""
import csv
import sys
from hashlib import sha256
from datetime import datetime
from itertools import combinations
from pathlib import Path
from statistics import mean,median,quantiles
from collections import Counter,defaultdict
from random import Random


def extract(file,screen=True):
    if sha256(file.read_bytes()).hexdigest()!='53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45':
        raise ValueError('Wrong S01')
    seen = defaultdict(list)
    data = defaultdict(lambda:defaultdict(list))
    counts = Counter()
    with file.open(encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            if not 1<=int(r['codaNUM2018'])<=4930:
                continue
            d = datetime.strptime(r['Date'].replace('-','/'),'%d/%m/%Y').date()
            if not (2005<=d.year<=2012 and r['Unit'] and r['Clan'] and r['CodaType'] and 'NOISE' not in r['CodaType']):
                counts['ineligible']+=1
                continue
            n = int(r['nClicks'])
            g = tuple(round(float(r[f'ICI{i}'])*1e9) for i in range(1,n))
            if min(g)<=0:
                counts['interval']+=1
                continue
            other = seen[d,n]
            if screen and any(max(abs(x-y) for x,y in zip(g,v))<2_000_000 for v in other):
                counts['copy']+=1
                continue
            other.append(g)
            counts['retained']+=1
            data[r['Clan'],r['Unit'],r['CodaType']][d].append(sum(g))
    print('selected',dict(counts))
    return data


def sign(x):
    return (x>0)-(x<0)


def average(records):
    by_pair = defaultdict(list)
    for pair,a,b,x,y,ctrl in records:
        by_pair[pair].append(((1+x*y)/2,.5,(1+ctrl*y)/2))
    return tuple(mean(mean(v[i] for v in rows) for rows in by_pair.values()) for i in range(3))


def gains(rows):
    a,b,c = average(rows)
    return a-b,a-c


def fmt(values):
    return ' '.join(f'{v:.9f}' for v in values)


def run(data,first):
    periods = defaultdict(dict)
    days = defaultdict(set)
    for (clan,unit,t),dates in data.items():
        for late in [False,True]:
            v = [z[0] if first else median(z) for d,z in dates.items() if (d.year>=2010)==late]
            if len(v)>=2:
                periods[clan,unit,late][t] = median(v)
                days[late].update(d for d in dates if (d.year>=2010)==late)
    print('dates by panel',[(min(v),max(v),len(v)) for v in days.values()])
    records = []
    for clan in sorted({c for c,u,k in data}):
        for p,q in combinations(sorted({u for c,u,k in data if c==clan}),2):
            maps = []
            for late in (False,True):
                l,r = periods[clan,p,late],periods[clan,q,late]
                maps.append({t:sign(l[t]-r[t]) for t in sorted(l.keys()&r.keys())})
            early,late = maps
            for a,x in early.items():
                for b,y in late.items():
                    voters = [v for k,v in early.items() if k not in (a,b)]
                    if a!=b and voters:
                        records.append(((p,q),a,b,x,y,sign(sum(voters))))
    use = set()
    for pair,a,b,x,y,z in records:
        for u in pair:
            use.add((u,b,True))
        region = next(c for c,u,t in data if u==pair[0])
        sources = set(periods[region,pair[0],False])&set(periods[region,pair[1],False])
        for u in pair:
            for t in sources-{b}:
                use.add((u,t,False))
    for late in (False,True):
        selected = [(d,(1 if first else len(values))) for (c,u,t),dates in data.items()
                    for d,values in dates.items() if (d.year>=2010)==late and (u,t,late) in use]
        dates = sorted({d for d,n in selected})
        print('actual split',late,len(dates),sum(n for d,n in selected),dates[0],dates[-1])
        if '--dates' in sys.argv:
            print('calendar',*dates)
    pairs = sorted({row[0] for row in records})
    units = sorted({u for pair in pairs for u in pair})
    targets = sorted({row[2] for row in records})
    label = 'first' if first else 'main'
    print(label,'comparisons',len(records),'pairs',len(pairs),'units',len(units),'targets',len(targets),'means',fmt(average(records)))
    print('gains',fmt(gains(records)))
    for u in units:
        print('omit unit',u,fmt(gains([r for r in records if u not in r[0]])))
    for t in targets:
        print('omit target',t,fmt(gains([r for r in records if t!=r[2]])))
    for p in pairs:
        rows = [r for r in records if r[0]==p]
        print('pair',p,len(rows),fmt(average(rows)))
    rng = Random(1122)
    pair_gains = [gains([r for r in records if r[0]==p]) for p in pairs]
    draws = [tuple(map(mean,zip(*rng.choices(pair_gains,k=len(pairs))))) for _ in range(9999)]
    for v in zip(*draws):
        q = quantiles(v,n=40,method='inclusive')
        print('paired 95%',q[0],q[-1])
    print('hits, ties, misses',Counter(x*y for p,a,b,x,y,v in records))
    print('example',next((r for r in records if r[3]*r[4]<0 and r[4]*r[5]>0),None))


if __name__=='__main__':
    panel = extract(Path(sys.argv[1]),screen='--no-screen' not in sys.argv[2:])
    run(panel,False)
    run(panel,True)
