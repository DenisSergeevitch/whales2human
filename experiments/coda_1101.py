"""Can two old local fours reconstruct a newly catalogued seven?"""
import csv
import sys
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from hashlib import file_digest
from itertools import permutations
from math import comb, log
from pathlib import Path
from statistics import fmean

PIN = '96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf'


def read(path,screen):
    with path.open('rb') as f:
        if file_digest(f,'sha256').hexdigest()!=PIN:
            raise ValueError('Unexpected version of S02')
    first = {}
    seen = defaultdict(list)
    counts = Counter()
    rows = []
    with path.open(encoding='utf-8-sig',newline='') as f:
        for line,r in enumerate(csv.DictReader(f),2):
            counts['rows'] += 1
            try:
                d = date.fromisoformat(r['date'])
            except ValueError:
                counts['undated'] += 1
                continue
            if d.year!=int(r['year']):
                counts['wrong_year'] += 1
                continue
            clan,typ,n = r['clan_name'],r['coda_type'],int(r['nclicks'])
            if clan in {'','NA','#N/A'}:
                counts['unnamed'] += 1
                continue
            if n not in (4,7):
                continue
            if n==7:
                first[clan,typ] = min(first.get((clan,typ),d.year),d.year)
            counts['before'+str(n)] += 1
            gaps = tuple(Decimal(r[f'ICI{j}'] or 0) for j in range(1,n))
            if min(gaps)<Decimal('.015'):
                counts['invalid'+str(n)] += 1
                continue
            pool = seen[d,n]
            if screen and any(max(abs(a-b) for a,b in zip(gaps,g))<Decimal('.002') for g in pool):
                counts['copy'+str(n)] += 1
                continue
            pool.append(gaps)
            rows.append((d,clan,typ,n,line,tuple(map(log,gaps))))
    print('flow',screen,dict(counts))
    return first,rows


def avg(rows):
    return tuple(map(fmean,zip(*rows)))


def history(rows,year):
    groups = defaultdict(lambda:defaultdict(list))
    for d,c,t,n,i,v in rows:
        if d.year<year:
            groups[c,n,t][d].append(v)
    profiles = defaultdict(list)
    for (c,n,t),days in groups.items():
        profiles[c,n].append(avg(avg(v) for v in days.values()))
    pieces = {c:[u+v for u,v in permutations(profiles[c,4],2)]
              for c,n in profiles if n==4 and len(profiles[c,n])>=2}
    libs = {}
    for c,local in pieces.items():
        old = profiles[c,7]
        peers = [p for z,p in sorted(pieces.items()) if c!=z]
        if old and peers:
            books = [local,old,*peers]
            libs[c] = min(map(len,books)),books
    return libs


def loss(q,v,match):
    # Alpha and beta force exact agreement in mean log tempo and signed join.
    scale = fmean(q)-fmean(v)
    gap = ((q[3]-q[2])-(v[3]-v[2]))/2 if match else 0
    a,b = scale-gap,scale+gap
    return fmean(abs(y-x-(a if i<3 else b)) for i,(x,y) in enumerate(zip(v,q)))


def expected(q,book,k,match):
    values = sorted(loss(q,v,match) for v in book)
    n = len(values)
    return sum(values[i]*comb(n-i-1,k-1) for i in range(n-k+1))/comb(n,k)


def evaluate(first,rows,match):
    pools = {}
    out = {}
    for d,c,t,n,line,q in rows:
        if n!=7 or d.year!=first[c,t]:
            continue
        if d.year not in pools:
            pools[d.year] = history(rows,d.year)
        if c not in pools[d.year]:
            continue
        k,books = pools[d.year][c]
        local,whole,*foreign = [expected(q,b,k,match) for b in books]
        out[c,d,t,line,k] = local,whole,fmean(foreign)
    return out


def summarize(records):
    if not records:
        return ()
    days = defaultdict(lambda:defaultdict(lambda:defaultdict(list)))
    for (c,d,t,i,k),v in records.items():
        days[c,d.year][t][d].append(v)
    return avg(avg(avg(avg(v) for v in dates.values()) for dates in labels.values())
               for labels in days.values())

def fmt(values):
    return ' '.join(f'{x:.8f}' for x in values)


def report(name,data,detail=False):
    dates = {d for c,d,t,i,k in data}
    cells = {(c,d.year) for c,d,t,i,k in data}
    entries = {(c,t) for c,d,t,i,k in data}
    years = {d.year for d in dates}
    clans = {c for c,y in cells}
    scores = summarize(data)
    print('summary',name,len(data),len(dates),len(entries),len(cells),len(years),
          len(clans),fmt(scores) or 'NA')
    if not detail:
        return
    for c,y in sorted(cells):
        subset = {key:v for key,v in data.items() if key[0]==c and key[1].year==y}
        widths = {key[-1] for key in subset}
        k, = widths
        print('season',c,y,k,len(subset),len({r[2] for r in subset}),fmt(summarize(subset)))
    for key,v in sorted(data.items()):
        print('row',*key,fmt(v))
    for mode,values,get in [('date',dates,lambda r:r[1]),('year',years,lambda r:r[1].year),
                            ('clan',clans,lambda r:r[0])]:
        for u in sorted(values):
            kept = {key:v for key,v in data.items() if get(key)!=u}
            a,b,c = summarize(kept)
            print('omit',mode,u,fmt([b-a,c-a]))


if __name__ == '__main__':
    first,rows = read(Path(sys.argv[1]),True)
    result = evaluate(first,rows,True)
    report('main',result,True)
    report('tempo',evaluate(first,rows,False))
    report('K2',{k:v for k,v in result.items() if k[-1]>=2})
    days = defaultdict(set)
    for c,d,t,i,k in result:
        days[c,t].add(d)
    report('repeated',{r:v for r,v in result.items() if len(days[r[0],r[2]])>=2})
    first,rows = read(Path(sys.argv[1]),False)
    report('no_screen',evaluate(first,rows,True))
