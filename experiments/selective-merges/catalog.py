"""Finite catalogues of deliberate mergers. Integer times in units of 100 ns."""
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate,combinations
from math import inf,log
from pathlib import Path
from typing import NamedTuple
import csv
import sys
from importlib.util import module_from_spec,spec_from_file_location


spec = spec_from_file_location('coverage',Path(__file__).with_name('coverage.py'))
coverage = module_from_spec(spec)
spec.loader.exec_module(coverage)


DATES = coverage.dates
AFFECTED = coverage.affected
MS = 10000
DIGESTS = ('1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2',
           '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
           '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')


class Series(NamedTuple):
    day: int
    rec: str
    time: int
    gaps: tuple
    keys: tuple
    line: int
    role: str
    split: int

    def eligible(self):
        g = self.gaps
        return len(g)>=3 and min(g[:2])>=220*MS and 15*MS<=g[2]<160*MS

    def sharp(self):
        return self.eligible() and self.gaps[2]*6<sum(self.gaps[:2])

    def material(self):
        return len(self.gaps)<6 or not self.eligible()


def verify(paths):
    for name,digest in zip(paths,DIGESTS,strict=True):
        if sha256(Path(name).read_bytes()).hexdigest()!=digest:
            raise SystemExit('input checksum mismatch')


def stream(path):
    with open(path,encoding='utf-8-sig',newline='') as h:
        for i,r in enumerate(csv.DictReader(h),2):
            yield i,{k:v.strip() for k,v in r.items()}


def load(path,pairs,name,floating=False):
    key,drop = {},set()
    def root(a):
        if a not in key:
            key[a]=a
        while key[a]!=a:
            a = key[a]
        return a
    for _,r in stream(pairs):
        if r['table']==name:
            a,b = int(r['line']),int(r['other_line'])
            key[root(a)] = root(b)
            drop.add(int(r['click_twice'] or max(a,b)))

    def ticks(s):
        return round(Decimal(s)*MS*1000)
    out = []
    for line,r in stream(path):
        rec = r['REC']
        day = int(rec[2:5])
        if day not in DATES:
            continue
        n = int(Decimal(r['nClicks']))
        vals = [r.get('ICI'+str(i),'') for i in range(1,n)]
        if n<2 or any(x in ('','NA','#N/A') for x in vals+[r['TsTo']]):
            continue
        if floating:
            start = float(r['TsTo'])*1000
            gaps = tuple(round(float(x)*1000,4) for x in vals)
        else:
            start = ticks(r['TsTo'])
            gaps = tuple(map(ticks,vals))
        if min(gaps)>0:
            out.append(Series(day,rec,start,gaps,(root(line),),line,r['Whale'],0))
    return out,drop


def near(g,h):
    return all(abs(a-b)<2*MS for a,b in zip(g,h))


def observed(rows,drop=None):
    seen = defaultdict(list)
    targets = []
    for x in rows:
        key = x.day,len(x.gaps)
        if len(x.gaps)<3:
            continue
        if drop is None:
            if any(y.rec[:6]!=x.rec[:6] and near(x.gaps,y.gaps) for y in seen[key]):
                continue
            seen[key].append(x)
        elif x.line in drop:
            continue
        if x.eligible():
            targets.append(x)
    return targets


def pool(rows):
    groups = defaultdict(list)
    for row in rows:
        if row.material():
            groups[row.rec].append(row)
    retained,all_mergers = [],[]
    for calls in groups.values():
        calls.sort(key=lambda r:(r.time,r.line))
        for i,a in enumerate(calls):
            for b in calls[i+1:]:
                offset = b.time-a.time
                if offset-sum(a.gaps)>=300*MS:
                    break
                if not a.role or not b.role or a.role==b.role:
                    continue
                times = sorted([(t,0) for t in accumulate(a.gaps,initial=0)]+
                               [(t,1) for t in accumulate(b.gaps,initial=offset)])
                gaps = tuple(v[0]-u[0] for u,v in zip(times,times[1:]))
                if len(gaps)<6 or min(gaps[:6])<15*MS:
                    continue
                count = sum(k for t,k in times[:7])
                m = Series(a.day,a.rec,a.time,gaps,a.keys+b.keys,a.line,str(b.line),count)
                if m.sharp():
                    all_mergers.append(m)
                    if not any(x.day==m.day and near(m.gaps,x.gaps) for x in retained):
                        retained.append(m)
    return retained,all_mergers


def comparable(a,b):
    if a.day!=b.day:
        return True
    return a.rec[:6]==b.rec[:6] and abs(a.time-b.time)>=300000*MS


def ratio(a,b):
    return max(Fraction(max(x,y),min(x,y)) for x,y in zip(a.gaps[3:6],b.gaps[3:6]))


def distance(rows,free,exclusive=False):
    n = len(rows)
    d = [[inf]*n for _ in range(n)]
    for i,j in combinations(range(n),2):
        a,b = rows[i],rows[j]
        if (free or comparable(a,b)) and (not exclusive or set(a.keys).isdisjoint(b.keys)):
            d[i][j] = d[j][i] = ratio(a,b)
    return d


def center(values):
    ranks = sorted(values)
    n = len(ranks)
    return ranks[(n-1)//2]*ranks[n//2]


def score(d,chosen):
    return center(min(d[i][j] for j in chosen) for i in chosen)


def free_opt(d,k,exclusive=None):
    n = len(d)
    if n<k or k<2:
        return inf
    nearest = [min(row) for row in d]
    a,b = min(combinations(range(n),2),key=lambda ij:d[ij[0]][ij[1]])
    order = [a,b]+sorted((i for i in range(n) if i not in (a,b)),key=lambda i:nearest[i])
    lower = center([nearest[i] for i in order[:k]])
    needed = order[:k//2+1]
    chosen = set(needed)
    for i in needed[2:]:
        chosen.add(d[i].index(nearest[i]))
    if exclusive is not None:
        # This is a sufficient certificate. A conflict would need
        # a further search, so stop instead of declaring optimality.
        used = {u for i in chosen for u in exclusive[i].keys}
        assert len(used)==2*len(chosen)
    for i in order:
        if len(chosen)<k and exclusive is None:
            chosen.add(i)
    if exclusive is not None:
        for i,r in enumerate(exclusive):
            if len(chosen)<k and not used.intersection(r.keys):
                chosen.add(i)
                used.update(r.keys)
        assert len(used)==2*k
        assert score(distance(exclusive,False),chosen)==lower
    assert len(chosen)==k and score(d,chosen)==lower
    return lower


def fmt(z):
    return f'{log(z)/2:.8f}' if z!=inf else 'infinity'


def inputs(paths):
    global MS
    verify(paths)
    for path,name in zip(paths,('dialogues','S19A')):
        rows,drop = load(path,paths[2],name)
        base = observed(rows)
        merged,all_rows = pool(rows)
        print(name,'positive / candidates / pre-filter',len(rows),len(merged),len(all_rows))
        if name=='dialogues':
            MS=1
            old,_ = load(path,paths[2],name,True)
            f = observed(old)
            g,h = pool(old)
            printed = [(r.line,r.sharp()) for r in f]
            MS=10000
            assert printed==[(r.line,r.sharp()) for r in base]
            for a,b in [(g,merged),(h,all_rows)]:
                assert [(r.line,r.role) for r in a]==[(r.line,r.role) for r in b]
            print('published membership agrees using floating arithmetic')
            sharp = [r for r in base if r.sharp()]
            mild = [r for r in base if not r.sharp()]
            counts = (sum(len(t.gaps)>=6 for t in sharp),len(sharp),
                      sum(len(t.gaps)>=6 for t in mild),len(mild))
            print('baseline',counts)
            assert counts==(30,63,18,368) and len(merged)==66
            yield 'original',rows,base,merged,all_rows
        yield name,rows,observed(rows,drop),merged,all_rows
