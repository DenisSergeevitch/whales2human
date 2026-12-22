"""Historical social units and five-click repertoires in S82R."""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import islice
from math import lcm
from pathlib import Path
from random import Random
from statistics import mean, median
from typing import NamedTuple

import openpyxl

HASH = 'eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29'


class Row(NamedTuple):
    key: int
    rec: str
    name: str
    who: str
    left: int
    right: int

    @property
    def ratio(self):
        return F(self.left,self.left+self.right)


def read(path):
    if sha256(path.read_bytes()).hexdigest() != HASH:
        raise ValueError('Expected S82R in SOURCES.md')
    stream = openpyxl.load_workbook(path,read_only=True,data_only=True)['allcodas'].values
    fields = next(stream)
    groups = defaultdict(list)
    flow = Counter()
    for i,row in enumerate(islice(stream,4930),1):
        r = dict(zip(fields,row))
        assert r['codaNUM2018']==i
        if r['nClicks']!=5:
            flow['count'] += 1
            continue
        gaps = [round(1e7*float(r[f'ICI{j}'] or 0)) for j in range(1,5)]
        if min(gaps)<=0 or not r['Unit'] or not r['REC'] or not r['ELKI2name']:
            flow['missing'] += 1
            continue
        name = r['ELKI2name'].split()[-1]
        if name.upper()=='NOISE':
            flow['noise'] += 1
            continue
        flow['used'] += 1
        groups[r['Date'].date(),r['Unit']].append(
            Row(i,r['REC'],name,str(r['IDN']),gaps[1],gaps[2]))
    print('read',dict(flow))
    return dict(sorted(groups.items()))


def tv(a,b):
    ca,cb = (Counter(x.name for x in z) for z in (a,b))
    return sum(abs(F(ca[k],len(a))-F(cb[k],len(b))) for k in ca.keys()|cb.keys())/2


def equal_pairs(v):
    return sum(n*(n-1)//2 for n in Counter(v).values())


def permutation(blocks):
    per_day = Counter(d for d,u in blocks)
    den = {k:sum(n*(n-1)//2 for n in lens)*per_day[k[0]] for k,(_,lens) in blocks.items()}
    multiplier = lcm(*den.values())
    def score():
        total = 0
        for k,(y,sizes) in blocks.items():
            i = 0
            for n in sizes:
                total += equal_pairs(y[i:i+n])*(multiplier//den[k])
                i += n
        return total
    rng = Random(204)
    obs = score()
    tail = 0
    for _ in range(1999):
        for y,sizes in blocks.values():
            rng.shuffle(y)
        tail += score() >= obs
    print('H3 tail',tail,(tail+1)/2000)


def summary(h,results):
    if not results:
        print('empty',h)
        return
    dates = defaultdict(list)
    units = defaultdict(list)
    for (d,u),v in results.items():
        dates[d].append(v)
        units[u].append(v)
    agg = {d:tuple(map(mean,zip(*rows))) for d,rows in dates.items()}
    for u,rows in sorted(units.items()):
        print('unit',h,u,len(rows),*(round(float(mean(v)),6) for v in zip(*rows)))
    for drop in [None]+list(agg):
        keep = [v for d,v in agg.items() if d!=drop]
        if keep:
            print('omit',h,drop,len(keep),*(round(float(mean(v)),7) for v in zip(*keep)))


def run(groups,details):
    scores = {h:{} for h in ('H1','H2','H3')}
    blocks, donors = {}, Counter()
    f = Counter()
    print('groups dates rows',len(groups),len({d for d,u in groups}),sum(map(len,groups.values())))
    for key,rows in groups.items():
        d,u = key
        past = [k for k in groups if k[0]<d]
        pool = [v for k in past for v in groups[k]]
        home = [k for k in past if k[1]==u and len(groups[k])>=5]
        if len(rows)<5:
            f['H1 few'] += 1
        elif not home:
            f['H1 no donor'] += 1
        else:
            first = home[-1]
            rivals = [k for k in past if k[1]!=u and len(groups[k])>=5
                      and abs((k[0]-first[0]).days)<=30]
            if not rivals:
                f['H1 no rival'] += 1
            else:
                other = min(rivals,key=lambda k:(abs((k[0]-first[0]).days),
                            abs(len(groups[k])-len(groups[first])),-k[0].toordinal(),k[1]))
                donors[first] += 1
                f['H1 marks'] += len(rows)
                out = tuple(tv(rows,g) for g in (groups[first],groups[other],pool))
                scores['H1'][key] = out
                if details:
                    print('H1',d,u,len(rows),*first,*other,*(round(float(v),8) for v in out))

        targets = [v for v in rows if v.name=='1+1+3']
        earlier = [v.ratio for k in past if k[1]==u for v in groups[k] if v.name=='1+1+3']
        if len(earlier)>=5 and targets:
            refs = (median(earlier), F(1,2), median(v.ratio for v in pool if v.name=='1+1+3'))
            losses = []
            for v in targets:
                e = tuple(abs(t*(v.left+v.right)-v.left)/10000 for t in refs)
                losses.append(e)
                if details:
                    print('H2',d,u,v.key,len(earlier),*(round(float(x),8) for x in e))
            scores['H2'][key] = tuple(map(mean,zip(*losses)))
            f['H2 marks'] += len(targets)
        else:
            f['H2 short history'] += len(targets)

        rec = defaultdict(list)
        for x in rows:
            rec[x.rec].append(x.name)
        nums = [len(z) for z in rec.values()]
        labels = [v for z in rec.values() for v in z]
        pairs = sum(n*(n-1)//2 for n in nums)
        if len(nums)<2 or len(set(labels))<2 or not pairs:
            f['H3 ineligible'] += 1
        else:
            hits = sum(equal_pairs(z) for z in rec.values())
            ref = F(2*equal_pairs(labels),len(rows)*(len(rows)-1))
            blocks[key] = (labels,nums)
            scores['H3'][key] = (F(hits,pairs),ref)
            f['H3 marks'] += len(rows)
            f['H3 pairs'] += pairs
            f['H3 hits'] += hits
            if details:
                print('H3',d,u,len(nums),len(rows),hits,pairs,round(float(ref),8))
    print('flow',dict(f))
    print('donors',len(donors),'max visits',max(donors.values(),default=0))
    for h,s in scores.items():
        summary(h,s)
    if blocks:
        permutation(blocks)


def main(path,details):
    groups = read(path)
    print('all rows')
    run(groups,details)
    print('first mark of each plain ID')
    seen = set()
    thinned = defaultdict(list)
    for k,z in groups.items():
        for x in z:
            if x.who.isdigit() and len(x.who)==4:
                if x.who in seen:
                    continue
                seen.add(x.who)
            thinned[k].append(x)
    run(thinned,False)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('xlsx',type=Path)
    p.add_argument('--details',action='store_true')
    args = p.parse_args()
    main(args.xlsx,args.details)
