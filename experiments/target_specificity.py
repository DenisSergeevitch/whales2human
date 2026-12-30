"""What can the fixed switch record tell us about the preceding outside role?"""
from collections import Counter, defaultdict
from csv import DictReader
from fractions import Fraction as F
from hashlib import sha256
from io import StringIO
from itertools import combinations, pairwise
from pathlib import Path
import sys
from typing import NamedTuple


PIN = '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'
UNIT = 10**7


class Mark(NamedTuple):
    rec: str
    time: int
    role: int
    row: int
    gaps: tuple

    @property
    def end(self):
        return self.time+sum(self.gaps)

    @property
    def tag(self):
        return self.rec[:6]

    @property
    def date(self):
        return self.rec[2:5]


def ticks(text):
    value = F(text)*UNIT
    assert value.denominator==1
    return int(value)


def read(path):
    if not __debug__ or path.is_symlink() or path.stat().st_size>2_000_000:
        raise ValueError('Check file and interpreter')
    raw = path.read_bytes()
    if sha256(raw).hexdigest()!=PIN:
        raise ValueError('Use the pinned S01 dialogue file')
    calls = []
    for line,row in enumerate(DictReader(StringIO(raw.decode('ascii')),strict=True),2):
        gaps = tuple(ticks(row['ICI'+str(i)]) for i in range(1,int(row['nClicks'])))
        assert all(g>0 for g in gaps)
        calls.append(Mark(row['REC'],ticks(row['TsTo']),int(row['Whale']),line,gaps))
    groups = []
    for x in sorted(calls):
        if not groups or groups[-1][-1].rec!=x.rec or x.time-groups[-1][-1].time>30*UNIT:
            groups.append([])
        groups[-1].append(x)
    edges = [x.role==y.role for g in groups for x,y in pairwise(g) if y.time>x.time]
    assert len(calls)==3840 and len(groups)==229 and (sum(edges),len(edges)-sum(edges))==(1379,2225)
    conflicts = [(g[0].row,x.row,y.row) for g in groups for x,y in combinations(g,2)
                 if x.role==y.role and x.end>y.time]
    assert conflicts==[(3508,3514,3516)]
    return groups


def positions(g):
    count = Counter(x.time for x in g)
    return [i for i in range(1,len(g)-1) if g[i].role==1 and g[i-1].role!=1 and
            g[i+1].role!=1 and all(count[x.time]==1 for x in g[i-1:i+2])]


def multiple(g):
    return len(set(x.role for x in g)-{1})>=2


def inventory(groups):
    for g in groups:
        pos = positions(g)
        if pos:
            print(g[0].row,g[0].tag,len(g),len(pos),sum(g[i-1].role==g[i+1].role for i in pos),
                  sorted(Counter(x.role for x in g if x.role!=1).values()),sum(
                      (x.role==y.role) for x,y in pairwise(g) if x.role!=1 and y.role!=1))


def cases(groups):
    return [g[i-1:i+2] for g in groups for i in positions(g)]


def contrast(n,h,total,part):
    return ((total-part)/(n-h)-part/h)/UNIT if 0<h<n else float('nan')


def estimate(triples):
    n = len(triples)
    h = sum(x.role==y.role for x,_,y in triples)
    gaps = [(z.time-x.time,y.time-z.time,x.role==y.role) for x,z,y in triples]
    before = contrast(n,h,sum(i for i,j,k in gaps),sum(i for i,j,k in gaps if k))
    after = contrast(n,h,sum(j for i,j,k in gaps),sum(j for i,j,k in gaps if k))
    return n,h,after,before,after-before


def report(label,triples):
    n,h,*metrics = estimate(triples)
    print(label,n,h,*[f'{x:.7f}' for x in metrics])


def local_controls(groups):
    by_date = defaultdict(Counter)
    for g in groups:
        remain = positions(g)
        while remain:
            a = remain.pop(0)
            b = next((i for i in remain if i-a>=3),None)
            if b is None or g[b].time-g[a].time>30*UNIT:
                continue
            remain = [i for i in remain if i-b>=3]
            x,y = g[a-1].role,g[a+1].role
            u,v = g[b-1].role,g[b+1].role
            by_date[g[0].date][(x==y)+(u==v),(u==y)+(x==v)] += 1
    total = sum(by_date.values(),Counter())
    for d,c in sorted(by_date.items())+[('total',total)]:
        print('observed vs exchanged',d,sum(c.values()),sum(a*n for (a,b),n in c.items()),
              sum(b*n for (a,b),n in c.items()),dict(sorted(c.items())))


def views(groups,triples):
    # All matches use interval patterns before inspecting any role labels.
    index = defaultdict(list)
    by_row = {}
    for g in groups:
        for i,m in enumerate(g):
            if len(m.gaps)>=3:
                index[m.date,len(m.gaps)].append(m)
            by_row[m.row] = (g[0].row,i)
    hits = defaultdict(list)
    for candidates in index.values():
        for a,b in combinations(candidates,2):
            if a.tag!=b.tag and max(abs(i-j) for i,j in zip(a.gaps,b.gaps))<=UNIT//500:
                hits[a.row,b.tag].append(b)
                hits[b.row,a.tag].append(a)

    def match(a,t):
        pool = hits[a.row,t]
        if len(pool)==1 and hits[pool[0].row,a.tag]==[a]:
            return pool[0]

    tags = defaultdict(set)
    for g in groups:
        tags[g[0].date].add(g[0].tag)
    opposite = []
    stages = Counter()
    seen = set()
    for x,z,y in triples:
        passed = set()
        for tag in sorted(tags[z.date]-{z.tag}):
            passed.add('another tag')
            p = match(z,tag)
            if not p:
                continue
            passed.add('middle')
            l,r = match(x,tag),match(y,tag)
            if not (l and r):
                continue
            passed.add('three')
            group,i = by_row[p.row]
            if by_row[l.row]!=(group,i-1) or by_row[r.row]!=(group,i+1):
                continue
            passed.add('adjacent')
            if max(abs(x.time-z.time-l.time+p.time),abs(y.time-z.time-r.time+p.time))>UNIT//10:
                continue
            passed.add('timed')
            return_agrees = (x.role==y.role)==(l.role==r.role)
            complementary = p.role!=1 and l.role==r.role==1
            if return_agrees:
                passed.add('agrees')
            if complementary:
                passed.add('opposite')
                calls = tuple(tuple(sorted((a.row,b.row))) for a,b in zip((x,z,y),(l,p,r)))
                opposite.append((z.date,z.row,calls))
            seen.add(tuple(sorted((z.row,p.row))))
            print('other view',z.date,z.row,p.row,x.role==y.role,l.role==r.role,complementary)
        stages.update(passed)
    if opposite:
        assert {d for d,_,_ in opposite}=={'091'}
        windows = [w for _,_,w in opposite]
        calls = set().union(*windows)
        centers = {w[1] for w in windows}
        disjoint = max(k for k in range(len(windows)+1)
                          for chosen in combinations(windows,k)
                          if len(set().union(*chosen))==3*k)
        print('opposite matched triples',sorted(windows))
        print('unique middle links, all links, max disjoint',len(centers),len(calls),disjoint)
        assert len(windows)==len(centers)==9 and len(calls)==13 and disjoint==4
        assert sum(mid==w[1][0] for _,mid,w in opposite)==5
    print('views',len(triples),sorted(stages.items()),'distinct timed middle links',len(seen))


def describe(groups):
    clean = [g for g in groups if g[0].row!=3508]
    main = [g for g in clean if multiple(g) and positions(g)]
    pool = cases(main)
    print('cases returns outgoing incoming difference, seconds')
    report('all with conflict',cases(groups))
    report('all',cases(clean))
    report('one outside',cases([g for g in clean if not multiple(g)]))
    report('multiple',pool)
    report('finished',[(a,b,c) for a,b,c in pool if a.end<=b.time and b.end<=c.time])
    for g in main:
        report('bout '+str(g[0].row),cases([g]))
    for tag in sorted({g[0].tag for g in main}):
        report('tag '+tag,[p for p in pool if p[0].tag==tag])
    tags = defaultdict(set)
    for x,_,_ in pool:
        tags[x.date].add(x.tag)
    days = []
    for day in sorted(tags):
        trials = [p for p in pool if p[0].date==day]
        days.append(estimate(trials))
        report('date '+day,trials)
        report('omit '+day,[p for p in pool if p[0].date!=day])
    defined = [x for x in days if 0<x[1]<x[0]]
    print('equal date',len(defined),*[sum(x[j] for x in defined)/len(defined) for j in (2,3,4)])
    for fn in (min,max):
        report(fn.__name__+' tag',[p for p in pool if p[0].tag==fn(tags[p[0].date])])
    timing = Counter()
    for x,z,y in pool:
        group = ('single' if not z.gaps else 'before second' if y.time<z.time+z.gaps[0]
                 else 'before last' if y.time<z.end else 'after')
        timing[group,x.role==y.role] += 1
    print('timing',dict(sorted(timing.items())))
    local_controls(main)
    print('multiple outside roles')
    views(groups,pool)
    print('all roles')
    views(groups,cases(clean))


if __name__=='__main__':
    data = read(Path(sys.argv[1]))
    inventory(data)
    describe(data)
