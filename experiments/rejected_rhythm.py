"""Nearest historical five-click rhythms for later NOISE class entries."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, islice
from math import lcm
from pathlib import Path
from random import Random
from typing import NamedTuple

import openpyxl

HASH = 'eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29'


class Call(NamedTuple):
    key: int
    day: str
    unit: str
    gaps: tuple
    span: int
    rejected: int


def read(path):
    if sha256(path.read_bytes()).hexdigest() != HASH:
        raise ValueError('Expected S82R as in SOURCES.md')
    it = openpyxl.load_workbook(path, read_only=True, data_only=True)['allcodas'].values
    head = next(it)
    flow = Counter()
    for key, data in enumerate(islice(it,4930),1):
        r = dict(zip(head,data))
        assert r['codaNUM2018'] == key
        if r['nClicks'] != 5:
            flow['other count'] += 1
            continue
        gaps = tuple(round(float(r[f'ICI{k}'] or 0)*10**7) for k in range(1,5))
        if min(gaps) <= 0 or not r['ELKI2name']:
            flow['incomplete'] += 1
            continue
        flag = int(r['ELKI2name'].strip().upper().endswith('NOISE'))
        flow['eligible'] += 1
        yield Call(key, r['Date'].date().isoformat(), r['Unit'], gaps, sum(gaps), flag)
    print('flow',dict(flow))


def neighbours(target, pool, other):
    shape = span = None
    best = None
    for c in pool:
        if other and (not target.unit or not c.unit or c.unit == target.unit):
            continue
        if 10*abs(c.span-target.span) > target.span:
            continue
        # Compare exact squared distances, cancelling the fixed target denominator.
        v = sum((a*target.span-b*c.span)**2 for a,b in zip(c.gaps,target.gaps))
        if shape is None or v*shape.span**2 < best*c.span**2:
            shape, best = c,v
        if span is None or abs(c.span-target.span) < abs(span.span-target.span):
            span = c
    return shape,span


def compare(label, targets, pool, other=False, details=False):
    links = []
    for t in targets:
        a,b = neighbours(t,pool,other)
        if details:
            print('case',t.day,t.key,a.key if a else None,b.key if b else None,
                  a.rejected if a else None,b.rejected if b else None)
        if a:
            links.append((t,a,b))
    if not links:
        print(label,'no matches')
        return []
    dates = sorted({t.day for t,a,b in links})
    groups = {d:[(a.rejected,b.rejected) for t,a,b in links if t.day==d] for d in dates}
    for which in [None]+(dates if label=='primary' else []):
        z = [s for d,s in groups.items() if d!=which]
        if not z:
            continue
        A,B = [sum(sum(p[k] for p in s)/len(s) for s in z)/len(z) for k in (0,1)]
        print(label,'omit',which,'cases dates shape span gap',sum(map(len,z)),len(z),
              f'{A:.6f}',f'{B:.6f}',f'{A-B:.6f}')
    if label == 'primary':
        for day, z in groups.items():
            print('date',day,len(z),sum(a for a,b in z),sum(b for a,b in z))
        for j in (1,2):
            freq = Counter(row[j].key for row in links)
            print('distinct and most reused',j,len(freq),freq.most_common(3))
        print('joint',dict(sorted(Counter((a.rejected,b.rejected) for t,a,b in links).items())))
    return links


def shuffle(links, pool):
    sizes = Counter(t.day for t,a,b in links)
    scale = lcm(*sizes.values())
    weights = Counter()
    for t,a,b in links:
        weights[a.key] += scale//sizes[t.day]
        weights[b.key] -= scale//sizes[t.day]
    blocks = defaultdict(list)
    for c in pool:
        blocks[c.day,c.span//10**6].append(c)
    z = []
    for _, rows in sorted(blocks.items()):
        w = [weights[c.key] for c in rows]
        y = [c.rejected for c in rows]
        if any(w):
            z.append((w,y))
    def score():
        return sum(a*b for w,y in z for a,b in zip(w,y))
    observed = score()
    # Additional exact recount of the same null. In each used block
    # at most one label is in the minority in this version.
    distribution = Counter({0:1})
    for w,y in z:
        counts = Counter(map(sum, combinations(w, sum(y))))
        combined = Counter()
        for gap, n in distribution.items():
            for step, m in counts.items():
                combined[gap+step] += n*m
        distribution = combined
    ge = sum(n for gap,n in distribution.items() if gap >= observed)
    den = sum(distribution.values())
    print('exact tail',ge,den,round(ge/den,6))
    rng = Random(817)
    exceed = 0
    values = []
    for _ in range(1999):
        for w,y in z:
            rng.shuffle(y)
        v = score()
        exceed += v >= observed
        values.append(v)
    print('used blocks, mixed',len(z),sum(len(set(y))>1 for w,y in z))
    print('mean gap, exceed, p',round(sum(values)/(len(values)*scale*len(sizes)),6),
          exceed,(exceed+1)/2000)


def main(path,details):
    rows = list(read(path))
    gallery = [x for x in rows if x.day<'2010']
    later = [x for x in rows if x.day>='2010']
    for group in (gallery,later):
        print('rows dates rejected units',len(group),len({x.day for x in group}),
              sum(x.rejected for x in group),dict(Counter(x.unit for x in group)))
    test = [x for x in later if x.rejected]
    links = compare('primary',test,gallery,details=details)
    if links:
        shuffle(links,gallery)
    for year in sorted({x.day[:4] for x in gallery}):
        compare('without '+year,test,[x for x in gallery if x.day[:4]!=year])
    compare('different unit',test,gallery,other=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('xlsx',type=Path)
    p.add_argument('--details',action='store_true')
    args = p.parse_args()
    main(args.xlsx,args.details)
