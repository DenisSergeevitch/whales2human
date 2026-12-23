"""T-1151. Rational squared distances and overlap-based total variation."""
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


def index(p,key,screen):
    if sha256(p.read_bytes()).hexdigest()!=PINS[key]:
        raise ValueError(p)
    table=defaultdict(list)
    prior=defaultdict(list)
    with p.open(encoding='utf-8-sig') as stream:
        raw=csv.reader(stream)
        next(raw)
        for row in raw:
            if key=='S01':
                if int(row[0])>4930:
                    break
                unit=row[15]
                d=date(*map(int,row[1].split('/')[::-1]))
                n=int(row[2])
                label=row[13]
                pos=4
            else:
                unit=row[19]
                if row[3]!='HEL' or unit in ['Zakpylos','PylosVeneti'] or 'UNK' in unit:
                    continue
                d=datetime.strptime(row[18],'%m/%d/%Y').date()
                n=int(row[4])
                label=row[22]
                pos=6
            if unit and n in range(3,11):
                g=tuple(F(x) for x in row[pos:pos+n-1])
                if min(g)<=0:
                    continue
                if screen and any(max(abs(x-y) for x,y in zip(g,v))<F(1,500) for v in prior[d,n]):
                    continue
                prior[d,n].append(g)
                table[unit,d].append((label,g))
    return table


def projection(a,b,x):
    squared=lambda u,v:sum((p-q)**2 for p,q in zip(u,v))
    denominator=squared(a,b)
    if not denominator:
        return F(1,2)
    estimate=F(1,2)+(squared(x,a)-squared(x,b))/(2*denominator)
    return min(F(1),max(F(),estimate))


def proportions(table,n,option):
    dates=defaultdict(set)
    sample={}
    for (u,d),calls in table.items():
        dates[u].add(d)
        v=[g for t,g in calls if len(g)==n-1]
        if len(v)>=6:
            sample[u,d]=v
    profiles={}
    def centre(rows):
        return vector([[x/sum(g) for x in g] for g in rows]),[mean(sum(g) for g in rows)]
    for a,b in combinations(sorted(dates),2):
        left=sorted((d,sample[a,d]) for d in dates[a]-dates[b] if (a,d) in sample)
        right=sorted((d,sample[b,d]) for d in dates[b]-dates[a] if (b,d) in sample)
        if min(len(left),len(right))<2 or left[0][0]>=right[-1][0] or right[0][0]>=left[-1][0]:
            continue
        A,B=[centre(x[0][1][:6]) for x in [left,right]]
        if A[0]==B[0]:
            continue
        errors=[]
        x,y=left[-1][1],right[-1][1]
        if option=='reverse-six':
            x,y=x[:6],y[:6]
        if option!='first':
            x,y=x[::-1],y[::-1]
        for i in [6,4,3,2,0]:
            z=centre(x[:i]+y[:6-i])
            q=F(6-i,6)
            errors.append((abs(projection(A[0],B[0],z[0])-q),abs(F(1,2)-q),abs(projection(A[1],B[1],z[1])-q)))
        # Reversing pair orientation exchanges target fractions. Each pair mean is symmetric.
        profiles[a,b]=profiles[b,a]=vector(errors)+(mean([errors[0][0],errors[-1][0]]),)
    degree=Counter(a for a,b in profiles)
    result=[sum(row[j]/degree[a] for (a,b),row in profiles.items())/len(degree) for j in range(4)]
    print('mix',option,'ordered',len(profiles),'groups',len(degree),'means',fmt(result))


def challenge(table):
    chosen={}
    for (u,d),calls in sorted(table.items()):
        missing=Counter(len(g)+1 for t,g in calls if 'NOISE' in t)
        labels=[(len(g)+1,t) for t,g in calls if 'NOISE' not in t]
        if missing and len(labels)>=10:
            chosen[u]=(d,labels,missing)
    eligible={u:v for u,v in chosen.items() if not (v[2]-Counter(n for n,t in v[1])) and len(v[1])>v[2].total()}
    def distances(vectors):
        nearest={}
        gaps=[]
        for u,v in vectors.items():
            pool=[]
            for i,z in vectors.items():
                if eligible[i][0]==eligible[u][0]:
                    continue
                tv=1-sum(min(F(v[t],v.total()),F(z[t],z.total())) for t in v.keys()&z.keys())
                pool.append((tv,i))
                gaps.append(tv)
            nearest[u]=min(pool)[1]
        return nearest,mean(gaps)
    def switches(a,b):
        return F(sum(a[k]!=b[k] for k in a),len(a))
    named={u:Counter(t for n,t in v) for u,(d,v,m) in eligible.items()}
    pooled={u:named[u]+Counter({'X':m.total()}) for u,(d,v,m) in eligible.items()}
    split={u:named[u]+Counter(m) for u,(d,v,m) in eligible.items()}
    a,x=distances(named)
    b,y=distances(pooled)
    c,z=distances(split)
    rng=Random(49)
    hits=[]
    for _ in range(499):
        changed={}
        unknown={}
        for u,(d,v,m) in sorted(eligible.items()):
            mark=Counter()
            for n,count in sorted(m.items()):
                source=[t for i,t in v if i==n]
                mark.update(source[i] for i in rng.sample(range(len(source)),count))
            changed[u]=named[u]-mark
            unknown[u]=changed[u]+Counter({'X':m.total()})
        hits.append(switches(distances(changed)[0],distances(unknown)[0]))
    shrink=mean(F(named[u].total(),pooled[u].total()) for u in eligible)
    print('noise','units',len(eligible),'means',fmt([switches(a,b),mean(hits),switches(a,c),x,y,z,shrink*x]))


for path,source,n in zip(sys.argv[1:],['S01','S782M'],[5,4],strict=True):
    for screen in (True,False):
        data=index(Path(path),source,screen)
        for option in ['first','last','reverse-six']:
            proportions(data,n,option)
        if source=='S01':
            challenge(data)
