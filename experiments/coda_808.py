"""T-808. Catalogue histories for named five-click rows."""
import hashlib
import re
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import islice, combinations, pairwise
from math import comb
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
    if label != 'main':
        return
    dates = [advantages(vector(v for day,v in x.items() if day!=d)) for d in x]
    groups = [advantages(vector(by_date(u).values())) for u in units]
    print('gain',fmt(advantages(mu)))
    for title,values in [('date',dates),('unit',groups)]:
        print('omit',title,'min',fmt(map(min,zip(*values))),'max',fmt(map(max,zip(*values))))
    if '--dates' in sys.argv:
        for d in sorted(x):
            print('date',d,fmt(x[d]))
        if hypothesis=='H1-review':
            for d,g in sorted(zip(x,dates)):
                print('omit date',d,fmt(g))
        for u,g in zip(units,groups):
            print('omit unit',u,fmt(g))

NAMES = ("1+1+3","2+3","5R1","5R2","5R3")


def stats(rows):
    counts = Counter(r.name for r in rows)
    assert counts.keys() <= set(NAMES)
    n = len(rows)
    share = tuple(F(counts[k],n) for k in NAMES)
    appears = tuple(1-F(comb(n-counts[k],5),comb(n,5)) for k in NAMES)
    same = F(sum(comb(m,2) for m in counts.values()),comb(n,2))
    return share,appears,same


def coverage(p, actual):
    return mean(a for a,v in zip(actual,p) if v==max(p))


def leaders(p):
    return {k for k,x in zip(NAMES,p) if x==max(p)}


def score(rows, label, rule):
    bags = group(rows,lambda r:(r.date,r.unit))
    days = {k:v for k,v in bags.items() if len(v)>=5}
    table = {k:stats(v) for k,v in days.items()}
    h1,h2,h3,h4 = [dict() for _ in range(4)]
    total = candidates = 0
    review = label == 'main' and '--review' in sys.argv
    extra, membership = {}, {}
    matched_peer = matched_last = shared_last = row_hits = 0
    for key in sorted(days):
        d,u = key
        past = sorted(k for k in days if k[1]==u and k[0]<d)
        peer = [k for k in days if k[1]!=u and k[0]<d]
        if len(past)<3 or not peer:
            continue
        older = past[:-1]
        excluded = (older if rule=='O' else past) if rule else []
        codes = {r.code for k in excluded for r in days[k] if r.code}
        target = [r for r in days[key] if r.code not in codes]
        if len(target)<5:
            continue
        total += len(target)
        y,draw,equality = stats(target)
        last,_,last_eq = table[past[-1]]
        old = vector([table[k][0] for k in older])
        global_mean = vector([table[k][0] for k in peer])
        h1[key] = tuple(coverage(p,y) for p in (old,global_mean,last))
        if review:
            # Post hoc H1 comparisons. One vote per earlier eligible unit-day.
            pool = vector([table[k][0] for k in past+peer])
            extra[key] = h1[key][0], coverage(pool,y), y[NAMES.index("1+1+3")]
            a, b = leaders(old), leaders(last)
            matched_peer += bool(a & leaders(global_mean))
            matched_last += a == b
            shared_last += bool(a & b)
            if a != b:
                membership[key] = 'partial' if a & b else 'disjoint'
                if '--dates' in sys.argv:
                    print('different leaders',d,u,sorted(a),sorted(b),h1[key][0],h1[key][2])
            row_hits += h1[key][0]*len(target)
        changes = [abs(a-b) for a,b in zip(old,last)]
        j = changes.index(max(changes))
        if changes[j]>=F(1,10):
            h2[key] = tuple(abs(y[j]-v) for v in ((old[j]+last[j])/2,old[j],last[j]))
        lost = []
        for j,(a,b) in enumerate(zip(old,last)):
            if not a or b:
                continue
            appearance = mean(table[k][1][j] for k in older)
            lost.append(tuple(draw[j]*(1-p)**2+(1-draw[j])*p**2
                              for p in (appearance,1-(1-a)**5,0)))
        if lost:
            candidates += len(lost)
            h3[key] = vector(lost)
        h4[key] = tuple(abs(equality-p) for p in
                        (mean(table[k][2] for k in older),sum(x*x for x in old),last_eq))
    print(label,'named',len(rows),'eligible days',len(days),'target rows',total,'missing types',candidates)
    for i,scores in enumerate((h1,h2,h3,h4),1):
        direction = 1 if i==1 else -1
        summary(label,i,scores,direction)
        if label=='main':
            worst = min(scores,key=lambda k:direction*(scores[k][0]-scores[k][1]))
            print('example',i,worst[0],worst[1],fmt(scores[worst]))

    if review:
        print('post hoc H1: older, pooled history, constant 1+1+3')
        summary('main','H1-review',extra,1)
        print('older shares a leader with peer, latest, exact latest match, out of',
              matched_peer, shared_last, matched_last, len(extra))
        print('older row coverage',row_hits,'of',total,fmt([row_hits/total]))
        by_day = Counter(d for d,u in extra)
        for kind in ('disjoint', 'partial'):
            contribution = sum((h1[k][0]-h1[k][2])/by_day[k[0]]
                               for k,v in membership.items() if v==kind)
            print(kind,'older minus latest contribution',fmt([contribution/len(by_day)]))


if __name__=='__main__':
    kept,full = read(Path(sys.argv[1]))
    for label,panel,rule in [('main',kept,''),('copies',full,''),
                             ('strict_O',kept,'O'),('strict_OL',kept,'OL')]:
        score(panel,label,rule)
