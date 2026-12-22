"""Second S82R calculation. Extract rows by position rather than record dictionaries."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations,product
from math import prod
from pathlib import Path
from statistics import mean
import sys
import openpyxl


def records(path):
    if sha256(path.read_bytes()).hexdigest() != "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29":
        raise ValueError(path)
    f = openpyxl.load_workbook(path,read_only=True,data_only=True)
    rows = f['allcodas'].iter_rows(max_row=4931,values_only=True)
    head = next(rows)
    gap = head.index('ICI1')
    seen = defaultdict(list)
    calls = []
    for line in rows:
        n = line[2]
        iv = tuple(round(t*10**7) for t in line[gap:gap+n-1])
        assert len(iv)==n-1 and min(iv)>0
        date = line[head.index('Date')].date()
        seen[date,iv].append(line[0])
        if n==5:
            tag = line[head.index('ELKI2name')].strip().split()[-1]
            if tag!='NOISE':
                who = str(line[head.index('IDN')])
                calls.append((date,line[head.index('Unit')],line[1],line[0],
                              who if who.isdecimal() and len(who)==4 else '',tag,iv))
    f.close()
    omitted = {i for a in seen.values() if len(a)>1 for i in a}
    return [r for r in calls if r[3] not in omitted],calls


def report(label, outcomes):
    for j,b in enumerate(outcomes,1):
        if not b:
            continue
        days = set(d for d,u in b)
        units = set(u for d,u in b)
        vals = [mean(mean(v[k] for (d,_),v in b.items() if d==date) for date in days)
                for k in range(len(next(iter(b.values()))))]
        print(label,j,len(b),len(days),len(units),'means',*(f'{float(v):.7f}' for v in vals))


def check(data,known,multi,h2=None):
    by_file = defaultdict(list)
    for d,u,rec,i,code,name,gaps in data:
        if code or not known:
            by_file[d,u,rec].append((i,code,name,sum(gaps)))
    results = [defaultdict(list) for _ in range(4)]
    for (day,unit,_),calls in by_file.items():
        key = day,unit
        calls.sort()
        bycode = defaultdict(Counter)
        times = defaultdict(list)
        for _,c,n,t in calls:
            bycode[c][n]+=1
            times[c,n].append(t)

        def ways(codes, labels):
            used = Counter()
            weight = 1
            for c,n in zip(codes,labels):
                weight *= bycode[c][n]-used[c,n]
                used[c,n]+=1
            return weight

        mixed = len({v[2] for v in calls})>=2
        if h2:
            actual_names = set().union(*(x.keys() for x in bycode.values()))
            if not mixed or ((len(actual_names)==2)!=(h2==2)):
                continue
        if mixed:
            for length in ((3,) if h2 else (2,3)):
                for j in range(len(calls)-length+1):
                    part = calls[j:j+length]
                    ids = [v[1] for v in part]
                    actual = [v[2] for v in part]
                    if length==3 and actual[1] in (actual[0],actual[2]):
                        continue
                    total = good = 0
                    for z in product(*(bycode[c] for c in ids)):
                        if length==3 and z[1] in (z[0],z[2]):
                            continue
                        count = ways(ids,z)
                        total += count
                        good += count*(z[0]==z[-1])
                    results[length-2][key].append((1,actual[0]==actual[-1],Fraction(good,total)))
        if not h2 and (mixed or not multi):
            for t in times.values():
                m = len(t)
                if m<4:
                    continue
                delta = sum(abs(x-y) for x,y in zip(t,t[1:]))
                spread = sum(x*(2*i+1-m) for i,x in enumerate(sorted(t)))
                results[2][key].append((m-1,Fraction(delta,10000),Fraction(2*spread,10000*m)))
                shorter = sum(2*(x>y)+(x==y) for i,x in enumerate(t) for y in t[i+1:])
                pairs = m*(m-1)//2
                results[3][key].append((pairs,Fraction(shorter,2),Fraction(pairs,2)))
    return [{k:tuple(sum(q[i] for q in v)/sum(q[0] for q in v) for i in (1,2))
             for k,v in b.items()} for b in results]


kept,full = records(Path(sys.argv[1]))
for tag,panel,codes,both in (('main',kept,False,False),('copies',full,False,False),
                             ('known',kept,True,False),('multiple',kept,False,True),
                             ('known_multiple',kept,True,True)):
    report(tag,check(panel,codes,both))

for label,panel,known in [('main',kept,False),('copies',full,False),('known',kept,True)]:
    for cutoff in (2,3):
        report(f'{label}-H2-{cutoff}',check(panel,known,False,h2=cutoff))
