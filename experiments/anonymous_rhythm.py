"""Sampling and attribution in historical five-click annotations."""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import islice
from math import comb
from pathlib import Path
from random import Random
from statistics import mean
from typing import NamedTuple

import openpyxl

HASH = 'eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29'
NAMES = ('1+1+3','2+3','5R1','5R2','5R3','NOISE')


class Mark(NamedTuple):
    key: int
    day: str
    rec: str
    name: str
    who: str
    gaps: tuple


def read(path):
    if sha256(path.read_bytes()).hexdigest() != HASH:
        raise ValueError('Expected S82R in SOURCES.md')
    rows = openpyxl.load_workbook(path, read_only=True, data_only=True)['allcodas'].values
    head = next(rows)
    ids, keep = defaultdict(set), []
    flow = Counter()
    for i,z in enumerate(islice(rows,4930),1):
        r = dict(zip(head,z))
        assert i == r['codaNUM2018']
        if r['nClicks'] != 5:
            flow['other count'] += 1
            continue
        gaps = tuple(round(float(r[f'ICI{j}'] or 0)*10**7) for j in range(1,5))
        who = str(r['IDN'])
        day = r['Date'].date().isoformat()
        if min(gaps) <= 0 or not r['ELKI2name']:
            flow['incomplete'] += 1
        elif who != '0' and not (len(who)==4 and who.isdigit()):
            flow['ambiguous'] += 1
        else:
            name = r['ELKI2name'].split()[-1].upper()
            assert name in NAMES
            ids[day,gaps].add(who)
            keep.append(Mark(i,day,r['REC'],name,who,gaps))
    for m in keep:
        if len(ids[m.day,m.gaps]) > 1:
            flow['disputed'] += 1
        else:
            flow['named' if m.who!='0' else 'anon'] += 1
            yield m
    print('flow',dict(flow))


def summary(label,groups):
    if not groups:
        print(label,'empty')
        return
    for drop in [None]+sorted(groups):
        z = [v for day,v in groups.items() if day!=drop]
        if z:
            print(label,'omit',drop,len(z),*(f'{float(mean(a)):.6f}' for a in zip(*z)))


def runs(parts,details):
    data = defaultdict(list)
    for (day,rec),block in sorted(parts.items()):
        y = [int(m.who!='0') for m in block]
        if min(y) != max(y):
            data[day].append(y)
            if details:
                print('H1 group',day,block[0].key,len(y),sum(y),
                      sum(a==b for a,b in zip(y,y[1:])))
    def agree(z):
        return sum(a==b for y in z for a,b in zip(y,y[1:]))
    n = {d:sum(len(y)-1 for y in z) for d,z in data.items()}
    scores = {}
    for d, z in data.items():
        exp = sum(F(k*(k-1),len(y)) for y in z for k in (sum(y),len(y)-sum(y)))
        a = F(agree(z),n[d])
        scores[d] = a,exp/n[d],a-exp/n[d]
        print('H1 date',d,n[d],agree(z),float(exp))
    summary('H1',scores)
    rng = Random(813)
    if scores:
        obs = sum(v[0] for v in scores.values())
        tail = 0
        for _ in range(1999):
            for z in data.values():
                for y in z:
                    rng.shuffle(y)
            tail += sum(F(agree(z),n[d]) for d,z in data.items()) >= obs
        print('H1 tails',tail,(tail+1)/2000)


def rejection(parts,details):
    counts = defaultdict(Counter)
    blocks = []
    for (d,rec),block in sorted(parts.items()):
        bins = defaultdict(list)
        for m in block:
            bins[sum(m.gaps)//2000000].append(m)
        for b, group in sorted(bins.items()):
            a = [m.name=='NOISE' for m in group if m.who=='0']
            n = [m.name=='NOISE' for m in group if m.who!='0']
            w = min(len(a),len(n))
            if w:
                z = counts[d]
                blocks.append((d,len(a),len(n),sum(a)+sum(n),w))
                for key,value in [('w',w),('a',sum(a)),('n',sum(n)),('A',len(a)),('N',len(n)),
                                  ('bins',1),('ra',F(w*sum(a),len(a))),('rn',F(w*sum(n),len(n)))]:
                    z[key] += value
                if details:
                    print('H2 bin',d,block[0].key,b,len(a),sum(a),len(n),sum(n))
    scores = {}
    for d,z in counts.items():
        scores[d] = tuple(v/z['w'] for v in (z['ra'],z['rn'],z['ra']-z['rn']))
        print('H2 date',d,*(z[k] for k in ('bins','w','a','A','n','N')),float(scores[d][-1]))
    summary('H2',scores)
    # Post hoc exact challenge. Condition on each bin's rejection total
    # and number of anonymous marks. Weight as in the primary statistic.
    law = Counter({F(0):1})
    for d,a,n,k,w in blocks:
        if not k:
            continue
        mix = Counter()
        for u in range(max(0,k-n),min(k,a)+1):
            delta = (F(u,a)-F(k-u,n))*w/counts[d]['w']
            ways = comb(a,u)*comb(n,k-u)
            for old,s in law.items():
                mix[old+delta] += s*ways
        law = mix
    obs = sum(v[-1] for v in scores.values())
    den = sum(law.values())
    ge = sum(w for v,w in law.items() if v>=obs)
    print('H2 conditional tail',ge,den,ge/den)


def hist(marks):
    counts = Counter(m.name for m in marks)
    return tuple(F(counts[k],len(marks)) if marks else F(1,6) for k in NAMES)


def reconstruction(rows,details):
    days = defaultdict(list)
    for m in rows:
        days[m.day].append(m)
    prior = []
    scores = {}
    for d,block in sorted(days.items()):
        a = [m for m in block if m.who=='0']
        n = [m for m in block if m.who!='0']
        ids = sorted({m.who for m in n})
        if len(a)>=3 and len(n)>=3 and len(ids)>=2:
            even = tuple(map(mean,zip(*(hist([m for m in n if m.who==i]) for i in ids))))
            costs = [sum(abs(v-u) for v,u in zip(x,hist(a)))/2 for x in (even,hist(n),hist(prior))]
            scores[d] = (*costs,costs[1]-costs[0],costs[2]-costs[0])
            print('H3 date',d,len(a),len(n),len(ids),*(round(float(x),6) for x in costs))
            if details:
                print('H3 targets',d,*(m.key for m in a))
        prior.extend(a)
    summary('H3',scores)


def main(path,details):
    rows = list(read(path))
    parts = defaultdict(list)
    for m in rows:
        parts[m.day,m.rec].append(m)
    print('usable rows day REC',len(rows),len({m.day for m in rows}),len(parts))
    runs(parts,details)
    rejection(parts,details)
    reconstruction(rows,details)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('xlsx',type=Path)
    p.add_argument('--details',action='store_true')
    args = p.parse_args()
    main(args.xlsx,args.details)
