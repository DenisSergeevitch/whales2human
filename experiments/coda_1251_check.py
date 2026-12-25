"""T-1251 independent check of original IDN contrasts and later support."""
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import csv
import sys

PINS = ('53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45',
        '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')


def records(path, retag):
    if sha256(path.read_bytes()).hexdigest() != PINS[retag]:
        raise ValueError('Wrong file version')
    with path.open(encoding='utf-8-sig') as source:
        for row in csv.DictReader(source):
            raw = row['Date'].replace('מרץ','03').replace('מאי','05').replace('-','/')
            yield datetime.strptime(raw,'%d/%m/%Y').date(),row


def valid(code):
    return code.isdigit() and code not in ('0','9999','59871')


def load(path, retag):
    retained = defaultdict(list)
    tables = [defaultdict(list),defaultdict(list)]
    raw_days = defaultdict(set)
    totals = Counter()
    for day,row in records(path,retag):
        u,k = row['Unit'],row['IDN']
        recent = retag or int(row['codaNUM2018'])>4930
        if retag and valid(k):
            raw_days[u,k].add(day)
            totals['focal' if Decimal(row['Focal'])==1 else 'nonfocal'] += 1
        n = int(row['nClicks'])
        t = row['guy_coda_type' if retag else 'CodaType']
        if not 3<=n<=10 or {t,u}&{'','NA','UNK','unclassified','#N/A'} or 'NOISE' in t:
            continue
        intervals = tuple(Decimal(row['ICI'+str(i)]) for i in range(1,n))
        if min(intervals)<=0:
            continue
        seen = retained[day,n]
        if any(max(abs(a-b) for a,b in zip(intervals,q))<Decimal('.002') for q in seen):
            continue
        seen.append(intervals)
        if not valid(k):
            totals['missing-late' if recent else 'missing-early'] += 1
            continue
        tables[recent][u,k,day,n].append(t)
    if retag:
        pairs = [(a,b) for a,b in combinations(sorted(raw_days),2)
                 if a[0]==b[0] and len(raw_days[a]&raw_days[b])>=2]
        print('raw S19A repeated pairs',len(pairs),pairs)
    print('audit','S19A' if retag else 'S01',dict(totals))
    return tables


def preference(calls,t,s):
    return Fraction(calls.count(t)-calls.count(s),len(calls))


def select(table,u,a,b,day):
    choices = []
    for n in range(3,11):
        x,y = [table.get((u,i,day,n),[]) for i in (a,b)]
        if not x or not y:
            continue
        for t,s in combinations(sorted(set(x+y)),2):
            bias = preference(x,t,s)-preference(y,t,s)
            if bias:
                choices.append((abs(bias),n,t,s,bias))
    return max(choices,default=None)


def evaluate(table,u,a,b,start,last):
    selected = select(table,u,a,b,start)
    if selected is None:
        return None
    _,n,t,s,bias = selected
    x,y,z,w = [table.get((u,i,d,n),[]) for d in (start,last) for i in (a,b)]
    if not z or not w:
        return None
    def pref(v):
        return preference(v,t,s)
    def sign(v):
        return int(v>0)-int(v<0)
    correct = sign(bias*(pref(z)-pref(w)))
    robust = correct==1 and min(len(z),len(w))>1
    if robust:
        for i in range(len(z)):
            robust &= (pref(z[:i]+z[i+1:])-pref(w))*bias>0
        for i in range(len(w)):
            robust &= (pref(z)-pref(w[:i]+w[i+1:]))*bias>0
    opposite = pref(x)*pref(y)<0 and pref(x)*pref(z)>0 and pref(y)*pref(w)>0
    print('pair',u,a,b,start,last,n,t,s,*map(len,(x,y,z,w)),1+correct,int(robust),int(opposite))
    return u,a,b,n,t,s,bias


def check(early,late,retag):
    dates = defaultdict(set)
    for u,k,d,n in early:
        dates[u,k].add(d)
    frozen = []
    for (u,a),(unit,b) in combinations(sorted(dates),2):
        if unit!=u:
            continue
        shared = sorted(dates[u,a]&dates[u,b])
        if len(shared)<2:
            continue
        result = evaluate(early,u,a,b,shared[0],shared[-1])
        if result:
            frozen.append(result)
    for source,table in [('S01',late),('S19A',retag)]:
        for u,a,b,n,t,s,bias in frozen:
            days = sorted({d for v,k,d,m in table if v==u and k in (a,b) and m==n})
            for d in days:
                x,y = [table.get((u,k,d,n),[]) for k in (a,b)]
                if x and y:
                    test = (preference(x,t,s)-preference(y,t,s))*bias
                    print('transfer',source,u,a,b,d,n,t,s,len(x),len(y),1+int(test>0)-int(test<0))


if __name__=='__main__':
    original,paired = map(Path,sys.argv[1:])
    early,late = load(original,False)
    _,reannotated = load(paired,True)
    check(early,late,reannotated)
