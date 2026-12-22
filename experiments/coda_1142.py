"""T-1142. Same-day sampling, weighting and exact triple support."""
import csv
import sys
from collections import Counter, defaultdict
from datetime import datetime, date
from hashlib import sha256
from itertools import combinations, product, permutations
from math import log, dist
from pathlib import Path
from random import Random
from statistics import median, mean, quantiles
from fractions import Fraction as F


PINS = {
    'S01':'53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45',
    'S02':'96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf',
    'S782M':'67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71',
}


def vector(values):
    return tuple(map(mean,zip(*values)))


def fmt(values):
    return ' '.join(f'{float(x):.9f}' for x in values)


def limits(gains):
    if len(gains)<2:
        print('no stable omissions')
        return
    n=len(gains)
    rng=Random(1135)
    omitted=[(sum(gains)-x)/(n-1) for x in gains]
    samples=[sum(rng.choices(gains,k=n))/n for _ in range(4999)]
    q=quantiles(samples,n=40,method='inclusive')
    print('omission',fmt([min(omitted),max(omitted)]),'paired bootstrap 95%',fmt([q[0],q[-1]]))
from statistics import pvariance
from functools import lru_cache


def file_key(name):
    # Some catalogue file IDs are names. Numeric order where defined, otherwise text.
    return (0,int(name)) if name.isdigit() else (1,name)


def survey(screen):
    path=Path(sys.argv[1])
    if sha256(path.read_bytes()).hexdigest()!=PINS['S782M']:
        raise ValueError(path)
    files=defaultdict(Counter)
    seen=defaultdict(list)
    with path.open(encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            if int(r['nclicks'])!=4 or r['codatype'] in ('','NA') or not r['loc']:
                continue
            d=date(*(int(r[k]) for k in ('year','month','day')))
            g=tuple(round(float(r[f'ICI{j}'])*1e9) for j in range(1,4))
            if min(g)<=0 or screen and any(all(abs(x-y)<2000000 for x,y in zip(g,h)) for h in seen[d]):
                continue
            seen[d].append(g)
            files[r['loc'],d,int(r['grpvar']),file_key(r["file"])][int(r['codatype'])]+=1
    print('screen',screen,'calls',sum(v.total() for v in files.values()),
          'files',len(files),'days',len(seen))
    print('named files',sum(k[-1][0] for k in files))
    return files


def shares(v,t):
    return F(v[t],v.total())


def design(sample,past,mode):
    labels=[t for t in set().union(*past) if sum(t in v for v in past)>=2]
    var={t:pvariance(shares(v,t) for v in past) for t in labels}
    if mode=='frequency':
        var={t:mean(shares(v,t) for v in past) for t in labels}
    if not var:
        return
    mid=median(var.values())
    scores=[[],[]]
    # Centering and ranking by frequency are post-score diagnostics.
    for t in labels:
        observed={d for d,v in sample if t in v}
        offset=mean(shares(v,t) for d,v in sample) if mode=='centered' else 1
        loss=[[],[]]
        for (d,a),(e,b) in combinations(sample,2):
            if mode=='elsewhere' and not observed-{d,e}:
                continue
            loss[d!=e].append((offset-shares(a,t))*(offset-shares(b,t)))
        if all(loss):
            scores[var[t]>mid].append(tuple(map(mean,loss)))
    if not all(scores):
        return
    low,high=map(vector,scores)
    return high+low


def estimate(past):
    types=sorted(set().union(*past))
    columns={t:[shares(v,t) for v in past] for t in types}
    equal={t:mean(v) for t,v in columns.items()}
    first,second=sorted(types,key=lambda t:-equal[t])[:2]
    sizes=[v.total() for v in past]
    changes=[]
    for i in range(len(past)):
        weights=sizes[i:]+sizes[:i]
        leader=max(types,key=lambda t:sum(x*y for x,y in zip(columns[t],weights)))
        changes.append(int(leader!=first))
    return changes[0],mean(changes),0,int(equal[first]-equal[second]<=F(1,10))


def disagreement(sample):
    types=sorted(set().union(*sample))
    equal=max(types,key=lambda t:sum(shares(v,t) for v in sample))
    pooled=max(types,key=lambda t:sum(v[t] for v in sample))
    return int(equal!=pooled)


def triples(sample,labels):
    # Count binary tables column by column. Remaining labels are exchangeable across
    # file rows, so continuation counts use sorted residual row sums as cache keys.
    dims=tuple(len(v) for v in sample)
    marks=[{j for j,v in enumerate(sample) if t in v} for t in labels]
    (a,b,c),obs=marks,len(set.intersection(*marks))
    ab,bc,ca=len(a&b),len(b&c),len(c&a)
    tail=sorted((sum(t in v for v in sample) for t in set().union(*sample)-set(labels)),reverse=True)
    @lru_cache(None)
    def count(i,remain):
        if not any(remain):
            return int(i==len(tail))
        if max(remain)>len(tail)-i:
            return 0
        return sum(count(i+1,tuple(sorted(x-(j in taken) for j,x in enumerate(remain))))
                   for taken in combinations([j for j,x in enumerate(remain) if x],tail[i]))
    results=Counter()
    for x in combinations(range(len(sample)),len(a)):
        for y in combinations(range(len(sample)),len(b)):
            if len(set(x)&set(y))!=ab:
                continue
            for z in combinations(range(len(sample)),len(c)):
                if len(set(y)&set(z))!=bc or len(set(z)&set(x))!=ca:
                    continue
                remain=tuple(sorted(v-(j in x)-(j in y)-(j in z) for j,v in enumerate(dims)))
                if min(remain)>=0:
                    results[len(set(x)&set(y)&set(z))]+=count(0,remain)
    assert results[obs]>0
    return obs,results


def report(label,items):
    by_year=defaultdict(list)
    for key,scores in items:
        by_year[key[1].year].append(scores)
    years=[]
    for y,vs in sorted(by_year.items()):
        years.append(vector(vs))
        print(label,y,len(vs),fmt(years[-1]))
    print(label,'cases',len(items),'years',len(years),'means',fmt(vector(years)) if years else 'none')
    if len(years)>1 and label!='support':
        if label in ('design','elsewhere','centered','frequency'):
            limits([float(a-b) for a,b,c,d in years])
            limits([float(a-b-c+d) for a,b,c,d in years])
        elif label in ('weights','numeric'):
            for j in (1,2,3):
                limits([float(v[j]-v[0]) for v in years])
        else:
            limits([float(a-b) for a,b in years])


def run(files):
    tests=defaultdict(list)
    for area,y in sorted({(a,d.year) for a,d,g,i in files}):
        prior=[files[k] for k in sorted(files) if k[0]==area and k[1].year<y]
        offered=[k for k in sorted(files) if k[0]==area and k[1].year==y]
        if len(prior)<2:
            continue
        sample=[(k[1],files[k]) for k in offered]
        for name in ('design','elsewhere','centered','frequency'):
            result=design(sample,prior,name)
            if result:
                tests[name].append(((area,sample[0][0]),result))
                print('site',area,y,name,fmt(result))
        counts=sum(prior,Counter())
        if len(counts)<2:
            continue
        pred=estimate(prior)
        numeric=[files[k] for k in sorted(files) if k[0]==area and k[1].year<y and not k[-1][0]]
        strict=estimate(numeric) if len(numeric)==len(prior) else None
        top=sorted(counts,key=lambda t:(-counts[t],t))[:3]
        for d,g in sorted(set(k[1:3] for k in offered)):
            rows=[files[k] for k in offered if k[1:3]==(d,g)]
            if len(rows)<2:
                continue
            outcome=disagreement(rows)
            print('pool',area,d,g,len(rows),'changed',outcome,'forecast',fmt(pred))
            tests['weights'].append(((area,d,g),tuple((z-outcome)**2 for z in pred)))
            if strict is not None:
                tests['numeric'].append(((area,d,g),tuple((z-outcome)**2 for z in strict)))
            if len(top)==3 and 4<=len(rows)<=10:
                observed,frequency=triples(rows,top)
                print('overlap',area,d,g,observed,dict(+frequency))
                tests['support'].append(((area,d,g),(int(len(+frequency)>1),)))
                if len(+frequency)>1:
                    expectation=F(sum(x*k for x,k in frequency.items()),frequency.total())
                    tests['triple'].append(((area,d,g),(observed,expectation)))
    frequency=dict(tests['frequency'])
    excess=defaultdict(list)
    for k,z in tests['design']:
        if k in frequency:
            diff=lambda values: values[0]-values[1]-values[2]+values[3]
            excess[k[1].year].append(float(diff(z)-diff(frequency[k])))
    print('post-score excess vs frequency',mean(map(mean,excess.values())))
    limits(list(map(mean,excess.values())))
    for label in ('design','elsewhere','centered','frequency','weights','numeric','support','triple'):
        report(label,tests[label])


for flag in [False,True]:
    run(survey(flag))
