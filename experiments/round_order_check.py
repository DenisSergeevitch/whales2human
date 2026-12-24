"""Re-read positions, compare order statistics and integrate by a second clock."""
from collections import Counter, defaultdict
from contextlib import redirect_stdout
import csv
from datetime import date
from decimal import Decimal as D
from fractions import Fraction as F
import io
from itertools import pairwise
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import round_order as main


def read(path,pacific):
    rows,dates = [],set()
    with path.open(encoding='utf-8-sig',newline='') as f:
        table = csv.reader(f)
        next(table)
        for n,r in enumerate(table,2):
            try:
                if pacific:
                    d = date.fromisoformat(r[6])
                    fields = r[12:18]
                else:
                    d = date(*reversed(list(map(int,r[1].replace('/','-').split('-')))))
                    fields = r[4:10]
                dates.add(d)
                if int(r[10 if pacific else 2])<7:
                    continue
                ms = tuple(D(t)*1000 for t in fields)
                if min(ms)>=1:
                    rows.append((d,n,ms))
            except (ValueError,ArithmeticError):
                continue
    count = Counter(d for d,n,g in rows)
    return {(d,n):g for d,n,g in rows if count[d]>1},dates


def features(v):
    # Encode all tied positions by a bit mask.
    def extremes(x):
        return tuple(sum(2**i for i,v in enumerate(x) if v==op(x)) for op in (max,min))
    steps = [abs(v[i+1]-v[i]) for i in range(5)]
    bends = [abs(v[i]+v[i+2]-2*v[i+1]) for i in range(4)]
    maxima = [i for i in range(1,5) if v[i-1]<v[i]>v[i+1]]
    minima = [i for i in range(1,5) if v[i-1]>v[i]<v[i+1]]
    def span(x):
        best = run = 1
        for i in range(1,6):
            run = run+1 if x[i]>x[i-1] else 1
            best = max(best,run)
        return best
    def compare(a,b):
        return 1 if a>b else -1 if a<b else 0
    a,b = [sorted(t) for t in (v[:3],v[3:])]
    contrast = sum((j-i)*(v[j]-v[i]) for j in range(1,6) for i in range(j))
    return (*extremes(v),*extremes(steps),len(maxima),len(minima),span(v),span(v[::-1]),
            sum(x<y for j,x in enumerate(v) for y in v[:j]),sum(2**i for i in maxima+minima),
            compare(sum(b),sum(a)),compare(b[1],a[1]),compare(b[2]+a[0],a[2]+b[0]),
            compare(v[0]+v[2]+v[4],v[1]+v[3]+v[5]),
            sum(x<y for x,y in zip(v,v[3:])),extremes(bends)[0],compare(contrast,0))


def changes(g):
    original = features(g)
    direct = features([int(z+D('.5')) for z in g])
    # Moving from rounding to flooring shifts the uniform offset by half
    # a period. Integrate the floor-clock cells at their Decimal midpoints.
    stamps = [sum(g[:k],D(0)) for k in range(7)]
    cuts = sorted({D(0),D(1),*(1-v%1 for v in stamps)})
    widths = [D(0)]*17
    for lo,hi in pairwise(cuts):
        u = (lo+hi)/2
        t = [int(x+u) for x in stamps]
        res = features([b-a for a,b in pairwise(t)])
        for j in range(17):
            if res[j]!=original[j]:
                widths[j]+=hi-lo
    return [(int(a!=b),F(w)) for a,b,w in zip(original,direct,widths)]


def verify(paths):
    own = [read(path,i) for i,path in enumerate(paths)]
    for i,(name,rows) in enumerate(main.panels(*paths)):
        raw = {k:v for k,v in own[i][0].items() if k[0] not in own[1-i][1]}
        assert raw.keys()=={(d,n) for d,n,g in rows} and len(raw)==len(rows)
        dates = defaultdict(list)
        for d,n,g in rows:
            pairs = changes(raw[d,n])
            assert pairs==main.measure(g),(name,n)
            dates[d].append(pairs)
        daily = np.asarray([np.asarray(dates[d],float).mean(0) for d in sorted(dates)])
        size = len(dates)
        rates = daily.mean(0)
        leave = np.array([np.delete(daily,k,axis=0).mean(0) for k in range(size)])
        draw = np.random.default_rng(45962).choice(size,(9999,size))
        limits = np.quantile(np.vstack([daily[x].mean(1) for x in np.array_split(draw,100)]),
                             [.025,.975],axis=0)
        expected = np.hstack([rates,*limits,leave.min(0),leave.max(0)])
        buf = io.StringIO()
        with redirect_stdout(buf):
            main.summarize(name,rows,False)
        observed = np.array([s.split()[5:-1] for s in buf.getvalue().splitlines()
                             if s.startswith('summary ')],float)
        error = abs(expected-observed).max()
        assert error<1e-12
        print('verified',name,len(raw),size,len(raw)*17,'comparisons, max rate error',error)


if __name__=='__main__':
    verify(list(map(Path,sys.argv[1:])))
