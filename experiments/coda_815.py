"""T-815. Archive order with code positions held fixed."""
import hashlib
import re
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import islice, combinations, pairwise
from pathlib import Path
from statistics import mean
from typing import NamedTuple

import openpyxl

PIN = "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29"


class Row(NamedTuple):
    key: int
    date: object
    unit: str
    rec: str
    code: str
    name: str
    gaps: tuple


def read(p):
    if hashlib.sha256(p.read_bytes()).hexdigest() != PIN:
        raise ValueError("Unexpected S82R")
    book = openpyxl.load_workbook(p, read_only=True, data_only=True)
    records = book["allcodas"].values
    names = next(records)
    out = []
    for i,t in enumerate(islice(records,4930),1):
        r = dict(zip(names,t))
        assert r['codaNUM2018'] == i and r['REC'] and r['Unit']
        g = tuple(round(r[f'ICI{j}']*10**7) for j in range(1,r['nClicks']))
        if not g or min(g) <= 0:
            continue
        c = str(r["IDN"])
        label = str(r["ELKI2name"] or "").split()
        name = label[-1] if len(g)==4 and label and label[-1]!="NOISE" else ""
        out.append(Row(i,r['Date'].date(),r['Unit'],r['REC'],
                       c if re.fullmatch('[0-9]{4}',c) else '',name,g))
    book.close()
    assert len(out)==4930
    counts = Counter((v.date,v.gaps) for v in out)
    primary = [v for v in out if counts[v.date,v.gaps]==1]
    return [[r for r in rows if r.name] for rows in (primary,out)]


def group(rows, key):
    groups = defaultdict(list)
    for v in rows:
        groups[key(v)].append(v)
    return groups


def vector(rows):
    return tuple(map(mean,zip(*rows)))


def fmt(values):
    return ' '.join(f'{float(x):.7f}' for x in values)


def summary(label, hypothesis, scores, direction):
    def by_date(without=None):
        dates = defaultdict(list)
        for (date,unit),values in scores.items():
            if unit != without:
                dates[date].append(values)
        return {d:vector(v) for d,v in dates.items()}

    def advantages(vals):
        return tuple(direction*(vals[0]-v) for v in vals[1:])

    x = by_date()
    units = sorted({u for d,u in scores})
    mu = vector(x.values())
    print(label,hypothesis,len(scores),len(x),len(units),'means',fmt(mu))
    dates = [advantages(vector(v for day,v in x.items() if day!=d)) for d in x]
    groups = [advantages(vector(by_date(u).values())) for u in units]
    print('gain',fmt(advantages(mu)))
    for title,values in [('date',dates),('unit',groups)]:
        print('omit',title,'min',fmt(map(min,zip(*values))),'max',fmt(map(max,zip(*values))))
    if '--dates' in sys.argv:
        for d in sorted(x):
            print('date',d,fmt(x[d]))
        for u,g in zip(units,groups):
            print('omit unit',u,fmt(g))
            local = [v for (day,who),v in scores.items() if who==u]
            print('unit average by day',u,len(local),fmt(vector(local)))

def falling(n,k):
    out = 1
    for i in range(k):
        out *= n-i
    return out


def score(rows,label,known=False,multiple=False,h2=None):
    if known:
        rows = [r for r in rows if r.code]
    files = group(rows,lambda r:(r.date,r.unit,r.rec))
    buckets = [defaultdict(list) for _ in range(4)]
    groups = fixed = 0
    for (day,unit,rec),g in files.items():
        key = day,unit
        names = {v.name for v in g}
        assert g == sorted(g)
        if h2 and (len(names)<2 or min(len(names),3)!=h2):
            continue
        codes = group(g,lambda r:r.code)
        freq = {k:Counter(r.name for r in v) for k,v in codes.items()}

        def same(*calls):
            need = Counter(r.code for r in calls)
            total = 0
            for name in names:
                mass = F(1)
                for c,n in need.items():
                    mass *= F(falling(freq[c][name],n),falling(len(codes[c]),n))
                total += mass
            return total

        if len(names)>=2:
            for a,b in ([] if h2 else pairwise(g)):
                buckets[0][key].append((int(a.name==b.name),same(a,b)))
            for a,b,c in zip(g,g[1:],g[2:]):
                if a.name==b.name or b.name==c.name:
                    continue
                all_three = same(a,b,c)
                double = 1-same(a,b)-same(b,c)+all_three
                assert double>0
                null = (same(a,c)-all_three)/double
                fixed += int(null in (0,1))
                buckets[1][key].append((int(a.name==c.name),null))
        if h2 or (multiple and len(names)<2):
            continue
        for v in group(g,lambda r:(r.code,r.name)).values():
            if len(v)<4:
                continue
            groups += 1
            times = [sum(r.gaps) for r in v]
            pairs = list(combinations(times,2))
            baseline = F(sum(abs(x-y) for x,y in pairs),10000*len(pairs))
            for x,y in pairwise(times):
                buckets[2][key].append((F(abs(x-y),10000),baseline))
            for x,y in pairs:
                buckets[3][key].append((F((x>y)+(x>=y),2),F(1,2)))
    print(label, 'rows',len(rows),'files',len(files),'groups',groups,
          'fixed H2',fixed,'support',*[sum(map(len,b.values())) for b in buckets])
    for i,bag in enumerate(buckets,1):
        if not bag:
            continue
        scores = {k:vector(v) for k,v in bag.items()}
        if h2:
            for (day,unit),v in sorted(bag.items()):
                print('triples',day,unit,len(v),sum(z[0] for z in v),fmt(scores[day,unit]))
        direction = -1 if i==3 else 1
        summary(label,i,scores,direction)
        if label=='main' or h2:
            worst = min(scores,key=lambda k:direction*(scores[k][0]-scores[k][1]))
            print('example',i,worst[0],worst[1],fmt(scores[worst]))


if __name__=='__main__':
    kept,full = read(Path(sys.argv[1]))
    score(kept,'main')
    score(full,'copies')
    score(kept,'known',known=True)
    score(kept,'multiple',multiple=True)
    score(kept,'known_multiple',known=True,multiple=True)

    # Dated review amendment, after all original panels.
    for label,panel,known in [('main',kept,False),('copies',full,False),('known',kept,True)]:
        for cutoff in (2,3):
            score(panel,f'{label}-H2-{cutoff}',known=known,h2=cutoff)
