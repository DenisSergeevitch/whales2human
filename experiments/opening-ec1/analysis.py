"""Attribute a dated Spearman correlation to count, a rhythm contrast and residuals."""
from collections import Counter, defaultdict
import csv
from datetime import datetime
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from math import comb
from pathlib import Path
import sys

import numpy as np

PIN = '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'
PAIRS = '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b'


def read(path, pin):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest()!=pin:
        raise ValueError(path)
    return csv.DictReader(raw.decode('utf-8-sig').splitlines())


def panels(path):
    second = {int(r['click_twice'] or max(int(r['line']),int(r['other_line'])))
              for r in read('tools/coda-pairs.csv',PAIRS) if r['table']=='DominicaCodas'}
    parent, clean, strict = [defaultdict(list) for _ in range(3)]
    loss = Counter()
    for line,r in enumerate(read(path,PIN),2):
        n = int(r['nClicks'])
        if r['Clan']!='EC1' or not 4<=n<=10:
            loss['clan or count'] += 1
            continue
        day = datetime.strptime(r['Date'].replace('/','-'),'%d-%m-%Y').date().isoformat()
        g = [Decimal(r[f'ICI{i}']) for i in range(1,n)]
        if min(g)<=0:
            loss['nonpositive'] += 1
            continue
        label = n==5 and r['CodaType']=='1+1+3'
        total = np.array(list(map(float,g))).sum()
        parent[day].append((float(g[0])/total,total,n,label))
        if line in second:
            loss['second view'] += 1
            continue
        if r['codaNUM2018'] in ('5734','6574','6754') or min(g)<Decimal('.015'):
            loss['schema or short'] += 1
            continue
        row = Fraction(g[0])/Fraction(sum(g)),sum(g),n,label
        clean[day].append(row)
        if n<10 and 'NOISE' not in r['CodaType']:
            strict[day].append(row)
    print('Sequential losses to cleaned',dict(loss))
    return parent,clean,strict


def centered(values):
    freq = Counter(values)
    rank, i = {},0
    for x, size in sorted(freq.items()):
        rank[x] = i+size/2-len(values)/2
        i += size
    return np.array([rank[x] for x in values])


def between(x,y,groups):
    # Unscaled. Check via within-group residual products.
    b,w = 0.,0.
    for g in set(groups):
        a,c = x[groups==g],y[groups==g]
        b += len(a)*a.mean()*c.mean()
        w += (a-a.mean())@(c-c.mean())
    assert np.isclose(b+w,x@y,atol=1.e-8)
    return b


def actual(x,y,n,t):
    a = between(x,y,n)
    b = between(x,y,t)
    ab = between(x,y,2*n+t)
    return np.array([a,b,ab,.5*(b+ab-a)])


def expected(x,y,n,k):
    if not k:
        return 0.
    a,b = x[n==5],y[n==5]
    m = len(a)
    if k==m:
        return .5*between(x,y,n==5)
    # Product of the two sums of ranks for a random k-subset of the m fives.
    sum_xy = (k/m)*(a@b)+k*(k-1)/(m*(m-1))*(a.sum()*b.sum()-a@b)
    # Binary split about the day's grand means of zero.
    bt = (1/k+1/(len(n)-k))*sum_xy
    # Splitting the fives in the count partition uses within-five centering.
    extra = (a-a.mean())@(b-b.mean())/(m-1)
    return .5*(bt+extra)


def exhaustive(x,y,n,k):
    result = []
    for c in combinations(np.flatnonzero(n==5),k):
        t = np.zeros(len(n),dtype=bool)
        t[list(c)] = True
        result.append(actual(x,y,n,t)[-1])
    return np.mean(result)


def test():
    x = centered([1,2,2,2,3,7,8,9,10])
    y = centered([0,4,1,2,3,4,3,1,0])
    n = np.array([4,5,5,5,5,5,5,8,7])
    for k in range(7):
        assert np.isclose(expected(x,y,n,k),exhaustive(x,y,n,k))


def score(data, details=False):
    daily, counts = {}, Counter()
    for day, rows in sorted(data.items()):
        if len(rows)<8:
            counts['small days'] += 1
            counts['small rows'] += len(rows)
            continue
        u,v,n,t = zip(*rows)
        x,y = centered(u),centered(v)
        norm = np.linalg.norm(x)*np.linalg.norm(y)
        if norm==0:
            counts['constant days'] += 1
            counts['constant rows'] += len(rows)
            continue
        n,t = np.array(n),np.array(t)
        k,m = int(t.sum()),int(sum(n==5))
        counts['fives'] += m
        counts['1+1+3'] += k
        counts['rows'] += len(rows)
        e = expected(x,y,n,k)
        if comb(m,k)<=500:
            assert np.isclose(e,exhaustive(x,y,n,k),atol=1e-8)
            counts['exhaustive'] += 1
            counts['nontrivial exhaustive'] += int(0<k<m)
        b,l,j,h = actual(x,y,n,t)
        daily[day] = np.array([x@y,b,l,j,h,e,h-e,x@y-j])/norm
        if details:
            print(day,len(rows),m,k,show(daily[day]))
    print('Days',len(daily),dict(counts))
    return daily


def show(scores):
    return ' '.join('%.6f'%x for x in scores)


def majority(s):
    return bool(s[0]>0 and s[6]>=s[0]/2)


def report(name,days):
    s = np.mean(list(days.values()),0)
    print(name,len(days),show(s),'passes',majority(s))
    return s


def main():
    test()
    parent,clean,strict = panels(sys.argv[1])
    print('Columns D B(N) B(T) B(NT) H E[H] H-E[H] within')
    print('Parent D',np.mean([s[0] for s in score(parent).values()]))
    print('Day rows fives 1+1+3 then same columns')
    d = score(clean,True)
    pooled = report('cleaned',d)
    print('Daily passes',sum(map(majority,d.values())),len(d))
    early = report('early',{k:v for k,v in d.items() if '2005'<=k[:4]<='2012'})
    late = report('late',{k:v for k,v in d.items() if '2014'<=k[:4]<='2016'})
    omitted = [np.mean([v for k,v in d.items() if k!=drop],0) for drop in d]
    print('Omissions minima',show(np.min(omitted,0)))
    print('Omissions maxima',show(np.max(omitted,0)))
    print('Failed drops',[day for day,s in zip(d,omitted) if not majority(s)])
    narrow = report('strict',score(strict))
    print('Stable majority',all(map(majority,omitted+[pooled,early,late,narrow])))
    no = score({day:[r for r in v if not r[-1]] for day,v in clean.items()})
    print('Reranked without 1+1+3, D',np.mean([v[0] for v in no.values()]))
    print('Original D on those dates',np.mean([d[day][0] for day in no]))


if __name__=='__main__':
    main()
