"""T-1130. Gap-length scaling of observed within-type variance in S01."""
import csv
import sys
from hashlib import sha256
from datetime import datetime
from itertools import combinations
from pathlib import Path
from statistics import mean,median,quantiles,variance
from collections import Counter,defaultdict
from random import Random
from math import comb, dist, log


def records(screen, minimum):
    path = Path(sys.argv[1])
    if sha256(path.read_bytes()).hexdigest()!='53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45':
        raise ValueError('Wrong S01')
    seen = defaultdict(list)
    excluded = Counter()
    with path.open(encoding='utf-8-sig') as stream:
        for r in csv.DictReader(stream):
            if not 1<=int(r['codaNUM2018'])<=4930:
                continue
            n,t = int(r['nClicks']),r['CodaType']
            k = r['Unit'],r['IDN']
            if not (minimum<=n<=10 and t and 'NOISE' not in t and k[0] and len(k[1])==4
                    and k[1].isdigit() and int(k[1])):
                excluded['metadata']+=1
                continue
            d = datetime.strptime(r['Date'],'%d/%m/%Y').date()
            g = tuple(round(float(r[f'ICI{i}'])*1e9) for i in range(1,n))
            if min(g)<=0:
                excluded['nonpositive']+=1
                continue
            other = seen[d,n,k]
            if screen and any(max(abs(x-y) for x,y in zip(g,v))<2_000_000 for v in other):
                excluded['copy']+=1
                continue
            other.append(g)
            yield k,d,(n,t),tuple(x/1e6 for x in g)
    print('excluded',dict(excluded),'retained',4930-sum(excluded.values()))


def uncertainty(xs):
    if len(xs)<2:
        print('no independent omissions')
        return
    rng=Random(1110)
    bounds=quantiles((mean(rng.choices(xs,k=len(xs))) for _ in range(9999)),n=40,method='inclusive')
    omitted=[mean(xs[:i]+xs[i+1:]) for i in range(len(xs))]
    print('omission min/max',min(omitted),max(omitted),'bootstrap 95%',bounds[0],bounds[-1])


def moments(rows,target):
    su=sum(target)
    scaled=[[x*su/sum(g) for x in g] for g in rows]
    return tuple(map(variance,zip(*scaled)))


def cells(screen):
    by=defaultdict(lambda:defaultdict(list))
    for k,d,t,g in records(screen,4):
        by[k,t][d].append(g)
    for (k,t),days in sorted(by.items()):
        good=sorted(d for d,v in days.items() if len(v)>=3)
        if len(good)<2:
            continue
        first,last=good[0],good[-1]
        m=tuple(map(median,zip(*days[first])))
        yield k,t,first,last,m,moments(days[first],m),moments(days[last],m)


def score(pool,noise,subset,equal=0):
    cases=[v for v in pool if not subset or v[1]==(5,'1+1+3')]
    result=defaultdict(list)
    train_sizes=[]
    for k,t,d,e,m,ref,test in cases:
        train=defaultdict(list)
        for caller,typ,early,late,target,a,b in cases:
            if caller[1]!=k[1] and early!=e:
                train[caller].append((mean(x/(y*y) for x,y in zip(a,target)),mean(a)))
        if len(train)<3:
            continue
        train_sizes.append(len(train))
        scales=[tuple(map(mean,zip(*cells))) for cells in train.values()]
        slope,flat=map(mean,zip(*scales))
        if equal==1:
            slope=flat/mean(y*y for y in m)
        if equal==2:
            flat=slope*mean(y*y for y in m)
        if equal and min(flat,slope*min(m)**2)<1:
            raise ValueError("Variance floor would break equal totals")
        def loss(q,v):
            q=max(q,1.)+noise
            return (log(q)+v/q)/2
        scores=[(loss(slope*y*y,x),loss(flat,x)) for x,y in zip(test,m)]
        result[k].append(tuple(map(mean,zip(*scores))))
        if not subset and not noise and not equal:
            print('cell',k,t,d,e,'training',len(train),'losses',result[k][-1])
    values=[]
    for k,rows in sorted(result.items()):
        a,b=map(mean,zip(*rows))
        values.append((a,b))
        if not subset and not noise and not equal:
            print('IDN',k,len(rows),a,b,b-a)
    x,y=map(mean,zip(*values))
    print('same total',equal,'noise',noise,'subset',subset,'trained',min(train_sizes),max(train_sizes),
          'cells',len(train_sizes),'dates',len({r[3] for r in cases}),
          'codes',len(values),'units',len(set(u for u,k in result)),'means',
          f'{x:.10f} {y:.10f} {y-x:.10f}')
    uncertainty([b-a for a,b in values])


for screen in [True,False]:
    print('copy screen',screen)
    rows=list(cells(screen))
    score(rows,0,False)
    score(rows,4,False)
    score(rows,0,True)
    # Added after the planned results, remove the total variance advantage.
    score(rows,0,False,1)
    score(rows,0,False,2)
