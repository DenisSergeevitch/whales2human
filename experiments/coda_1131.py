"""T-1131. Catalogue breadth and later pairwise spread, historical S01."""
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


# Older age facts in T-27, from S27G and S27K. No names required.
strata={
    ('F','younger'): ['5703','5727'],
    ('F','adult'): ['5722','5560','5561','5130','5563'],
    ('J','younger'): ['5978'],
    ('J','adult'): ['5987','5979','5981'],
    ('U','younger'): ['6035','6058'],
    ('U','adult'): ['5151','5562'],
    ('A','adult'): ['5586','5720','5712'],
}
ages={(u,i):a for (u,a),ids in strata.items() for i in ids}


def r5(types):
    n=len(types)
    if n<5:
        return None
    return sum(1-comb(n-h,5)/comb(n,5) for h in Counter(types).values())


def examples(data,minimum,peerpool,crossyear):
    for k,days in sorted(data.items()):
        if len({d.year for d in days})<2:
            continue
        mid=len(days)//2
        early=[d for d in sorted(days)[:mid] if len(days[d])>=5][:minimum]
        if len(early)<minimum:
            continue
        for d in sorted(days)[mid:]:
            target=[[x/sum(g) for x in g] for t,g in days[d] if t==(5,'1+1+3')]
            if len(target)>=2:
                break
        else:
            continue
        if crossyear and early[-1].year==d.year:
            continue
        spread=mean(dist(x,y) for x,y in combinations(target,2))
        own=mean(r5([t for t,g in days[day]]) for day in early)
        peers=[r5([t for p,hist in peerpool.items() if p[0]==k[0] and p!=k
                   for date,v in hist.items() if date<=day for t,g in v]) for day in early]
        peers=[x for x in peers if x is not None]
        print('candidate',k,ages[k],early,d,len(target),'own',own,'peers',peers,'spread',spread)
        yield k,(own,mean(peers) if peers else None,spread,early[-1],d)


def compare(candidates,minimum,all_ids,crossyear):
    def accuracy(a,b,y,z):
        if a is None or b is None or abs(a-b)<1e-12 or abs(y-z)<1e-12:
            return .5
        return int((a>b)==(y>z))
    groups=defaultdict(list)
    for (u,i),(v,j) in combinations(candidates,2):
        if u!=v or ages[u,i]!=ages[v,j]:
            continue
        a,b,y,t1,t2=candidates[u,i]
        c,d,z,t3,t4=candidates[v,j]
        assert max(t1,t3)<min(t2,t4)
        scores=(accuracy(a,c,y,z),accuracy(b,d,y,z))
        print('pair',u,i,j,scores)
        groups[u].append(scores)
    units=[tuple(map(mean,zip(*v))) for v in groups.values()]
    summary='unavailable'
    if units:
        a,b=map(mean,zip(*units))
        summary=f'{a:.9f} {b:.9f}'
        uncertainty([x-.5 for x,y in units])
        uncertainty([x-y for x,y in units])
    print('all IDs',all_ids,'crossyear',crossyear,'early',minimum,'candidates',len(candidates),'matched pairs',sum(map(len,groups.values())),
          'units',len(units),'means',summary)


for flag in [True,False]:
    print('copy screen',flag)
    pool=defaultdict(lambda:defaultdict(list))
    for k,d,t,g in records(flag,3):
        pool[k][d].append((t,g))
    data={k:v for k,v in pool.items() if k in ages}
    print('known classes',len(data),'years repeated',sum(len(set(d.year for d in v))>1 for v in data.values()))
    # Last two panels added after the planned scores.
    for n,all_ids,crossyear in [(1,False,False),(2,False,False),(1,True,False),(1,False,True)]:
        compare(dict(examples(data,n,pool if all_ids else data,crossyear)),n,all_ids,crossyear)
