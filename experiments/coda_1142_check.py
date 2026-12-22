"""T-1142. Exact frequencies, cyclic shifts and binary table feasibility."""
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


def rows(drop):
    p=Path(sys.argv[1])
    if sha256(p.read_bytes()).hexdigest()!=PINS['S782M']:
        raise ValueError(p)
    visits=defaultdict(list)
    seen=defaultdict(list)
    with p.open() as f:
        data=csv.reader(f)
        next(data)
        for r in data:
            if r[4]!='4' or not r[3] or not r[22]:
                continue
            d=datetime.strptime(r[18],'%m/%d/%Y').date()
            iv=tuple(map(F,r[6:9]))
            if min(iv)<=0 or drop and any(max(abs(x-y) for x,y in zip(g,iv))<F(1,500) for g in seen[d]):
                continue
            seen[d].append(iv)
            ident=(1,r[1]) if not r[1].isdigit() else (0,int(r[1]))
            visits[r[3],d,int(r[0]),ident].append(int(r[22]))
    return visits


def partition(prev,now):
    moments=defaultdict(list)
    for seq in prev:
        for t,h in Counter(seq).items():
            moments[t].append(F(h,len(seq)))
    n=len(prev)
    rank={t:sum(x*x for x in v)/n-(sum(v)/n)**2 for t,v in moments.items() if len(v)>1}
    if not rank:
        return
    mid=median(rank.values())
    for mode in ("design","elsewhere","centered","frequency"):
        if mode=="frequency":
            rank={t:sum(moments[t])/n for t in rank}
            mid=median(rank.values())
        classes={True:[],False:[]}
        for t,spread in rank.items():
            losses=defaultdict(list)
            base=mean(F(v.count(t),len(v)) for v in now.values()) if mode=="centered" else F(1)
            days={k[1] for k,v in now.items() if t in v}
            for k,l in combinations(now,2):
                if mode=="elsewhere" and days.issubset({k[1],l[1]}):
                    continue
                m,j=len(now[k]),len(now[l])
                losses[k[1]!=l[1]].append((base-F(now[k].count(t),m))*(base-F(now[l].count(t),j)))
            if len(losses)==2:
                classes[spread>mid].append([mean(losses[j]) for j in [False,True]])
        if all(classes.values()):
            yield mode,[mean(d[j] for d in classes[k]) for k in (True,False) for j in range(2)]


def balance(profile,shift=False):
    from math import lcm
    m=lcm(*map(len,profile))
    types=sorted(set().union(*profile))
    h={t:[m//len(seq)*seq.count(t) for seq in profile] for t in types}
    ranked=sorted(types,key=lambda t:-sum(h[t]))
    lengths=list(map(len,profile))
    def win(i):
        return int(max(types,key=lambda t:sum(x*lengths[j-i] for j,x in enumerate(h[t])))!=ranked[0])
    if not shift:
        return win(0)
    delta=sum(h[ranked[0]])-sum(h[ranked[1]])
    return win(0),F(sum(map(win,range(len(profile)))),len(profile)),0,int(10*delta<=m*len(profile))


def possibilities(records,leaders):
    # A change in triple count is the alternating parity move on the 2x2x2 table.
    # Test nonnegative cell counts first. When needed assign the resulting row
    # patterns, checking residual graphical margins via bipartite majorization.
    counts=Counter(tuple(int(t in row) for t in leaders) for row in records)
    tail=Counter(t for row in records for t in set(row) if t not in leaders)
    capacities=sorted([len(set(v)) for v in records],reverse=True)
    support=[]
    for n in range(len(records)+1):
        delta=n-counts[1,1,1]
        cells={x:counts[x]+delta*(-1)**(3-sum(x)) for x in product([0,1],repeat=3)}
        if min(cells.values())<0:
            continue
        # Assign largest residual requirements to largest rows, minimizing
        # residual majorization among all assignments of the three-column block.
        used=sorted((sum(x) for x,k in cells.items() for _ in range(k)),reverse=True)
        remaining=sorted((i-j for i,j in zip(capacities,used)),reverse=True)
        if min(remaining)>=0 and all(sum(remaining[:r])<=sum(min(r,j) for j in tail.values())
                                   for r in range(1,len(remaining)+1)):
            support.append(n)
    assert support==[counts[1,1,1]],support
    return 0


for flag in [False,True]:
    file=rows(flag)
    reports=defaultdict(list)
    for a,y in sorted(set((k[0],k[1].year) for k in file)):
        past=sorted(k for k in file if k[0]==a and k[1].year<y)
        if len(past)<2:
            continue
        previous=[file[k] for k in past]
        current={k:v for k,v in file.items() if k[0]==a and k[1].year==y}
        for test,v in partition(previous,current):
            reports[test].append((y,v))
        totals=Counter(v for seq in previous for v in seq)
        if len(totals)<2:
            continue
        forecasts=balance(previous,True)
        leaders=sorted(totals,key=lambda t:(-totals[t],t))[:3]
        groups=defaultdict(list)
        for k,v in current.items():
            groups[k[1:3]].append(v)
        for seqs in groups.values():
            if len(seqs)<2:
                continue
            z=balance(seqs)
            loss=[(x-z)**2 for x in forecasts]
            reports['weights'].append((y,loss))
            if all(not k[-1][0] for k in past):
                reports['numeric'].append((y,loss))
            if 4<=len(seqs)<=10 and len(leaders)==3:
                reports['support'].append((y,[possibilities(seqs,leaders)]))
    for name in ['design','elsewhere','centered','frequency','weights','numeric','support','triple']:
        cases=reports[name]
        dates=Counter(k for k,v in cases)
        summary=[sum(F(v[j])/dates[k] for k,v in cases)/len(dates) for j in range(len(cases[0][1]))] if cases else []
        print(name,'cases',len(cases),'years',len(dates),'means',fmt(summary) if summary else 'none')
