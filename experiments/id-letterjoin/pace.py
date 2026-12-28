"""Restrict frozen pairs without reassigning either member."""
from collections import defaultdict
from decimal import Decimal
from math import isfinite
from pathlib import Path
from runpy import run_path
from statistics import mean
import sys


def close(g,h):
    for x,y in zip(g[:4],h[:4],strict=True):
        a,b = sorted((Decimal(str(x)),Decimal(str(y))))
        if 10*b>11*a:
            return False
    return True


def restrict(rows):
    groups = defaultdict(list)
    for date,key,s,g in rows:
        if len(s)>=5 and all(isfinite(x) and x>=.015 for x in g[:4]):
            groups[date,len(s)].append((sum(g[:2]),key,s,g))
    pool = defaultdict(list)
    for (date,_),items in sorted(groups.items()):
        items.sort(reverse=True)
        while len(items)>1:
            t,_,a,g = items.pop()
            u,_,b,h = items[-1]
            if u<=1.10*t:
                items.pop()
                pool[date].append((a,b,close(g,h)))
    return pool


def report(pool,rule):
    rates = []
    kept = false = hits = 0
    print('date original retained intact swapped')
    for day,rows in pool.items():
        pairs = [(a,b) for a,b,ok in rows if ok]
        f = sum(rule(a,a)+rule(b,b) for a,b in pairs)
        h = sum(rule(a,b)+rule(b,a) for a,b in pairs)
        n = len(pairs)
        print(day,len(rows),n,f,h)
        if n:
            rates.append((f/(2*n),h/(2*n)))
            kept += n
            false += f
            hits += h
    print('dates pairs intact swapped',len(rates),kept,false,hits)
    if not rates:
        return
    f,h = map(mean,zip(*rates))
    delta = [y-x for x,y in rates]
    omit = [mean(delta[:i]+delta[i+1:]) for i in range(len(delta))] if len(delta)>1 else []
    print('FPR TPR diff PPV05',f,h,h-f,h/(h+19*f) if h+19*f else None)
    if omit:
        print('omission',min(omit),max(omit))


if __name__ == '__main__':
    data = run_path('experiments/spectrum-export/audit.py')['data']
    for name,total,rows in zip(('Dominica','Galapagos'),(612,101),data(Path(sys.argv[1])),strict=True):
        pool = restrict(rows)
        assert sum(map(len,pool.values()))==total
        print(name,len(pool),total,'majority')
        report(pool,lambda a,b: sorted(a[:3])[1] not in b[3:5])
        print(name,'third vs fourth')
        report(pool,lambda a,b: a[2]!=b[3])
