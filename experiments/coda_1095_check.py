"""Which opening matches a return after an annotated overlap?"""
import csv
import sys
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from fractions import Fraction as F
from hashlib import file_digest
from itertools import accumulate, combinations, pairwise, product
from math import comb
from pathlib import Path
from statistics import mean

PIN = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
from math import log
from typing import NamedTuple

EARLY = 'sw106a sw114b sw119a sw061b sw078a sw085a sw090a'.split()
LATER = 'sw091a sw097a sw100b sw103a sw115b sw133a sw134a'.split()
path = Path(sys.argv[1])
with path.open('rb') as f:
    if file_digest(f,'sha256').hexdigest()!=PIN:
        raise ValueError('Unexpected S19A version')

def read():
    excerpts = defaultdict(lambda: defaultdict(list))
    dates = defaultdict(set)
    with path.open(newline='') as f:
        raw = csv.reader(f)
        h = next(raw)
        for line,r in enumerate(raw,2):
            def at(name):
                return r[h.index(name)]
            tag = at('Tag')
            if tag not in EARLY+LATER:
                continue
            values = [Decimal(at('TsTo'))]
            for j in range(1,int(at('nClicks'))):
                delta = at('ICI'+str(j)) if j<=40 else '0'
                values.append(values[-1]+Decimal(delta or 0))
            d,m,y = at('Date').split('-')
            m = {'מרץ':'03','מאי':'05'}.get(m,m)
            dates[tag].add(f'{int(y):04d}-{int(m):02d}-{int(d):02d}')
            excerpts[tag][at('REC')].append((values[0],line,at('Whale'),values))
    assert len(set.union(*dates.values()))==14
    for tag in EARLY+LATER:
        d, = dates[tag]
        yield tag,d,[sorted(v) for v in excerpts[tag].values()]


def evaluate(seq,mode):
    def valid(r,n):
        a = r[-1]
        return len(a)>=n and all(x<y for x,y in pairwise(a))
    def ambiguous(r):
        return sum(y[0]==r[0] for y in seq)>1
    def ratio(r):
        a,b,c = r[-1][:3]
        return (c-b)/(b-a)
    byrole = defaultdict(list)
    for r in seq:
        byrole[r[2]].append(r)
    for w in seq:
        t,i,b,marks = w
        before = [q for q in seq if q[0]<t]
        simultaneous = [q for q in seq if t<q[0]<marks[-1]]
        if ambiguous(w):
            yield 'tieW'
        elif not valid(w,4):
            yield 'invalidW'
        elif any(q[-1][-1]>t for q in before if valid(q,2)):
            yield 'active'
        elif mode!='allow' and any(q[0]>=t-10 for q in before if not valid(q,2)):
            yield 'uncertain'
        elif len(simultaneous)!=1:
            yield 'none' if not simultaneous else 'multiple'
        else:
            a, = simultaneous
            starts = [q for q in byrole[b] if q[0]<t]
            if a[2]==b or not valid(a,2):
                yield 'roleOrInvalidA'
                continue
            if marks[2]>=a[0] or any(abs(a[0]-u)*500<1 for u in marks):
                yield 'timing'
                continue
            if not starts:
                yield 'missingP'
                continue
            p = max(starts)
            if ambiguous(p):
                yield 'tieP'
                continue
            pt = p[0] if mode=='start' else p[-1][-1]
            if not valid(p,3) or p[-1][-1]>=t or pt<t-10:
                yield 'invalidOrDistantP'
                continue
            q,r = ratio(p),ratio(w)
            group = 'conflict' if (q<1<r or r<1<q) else 'other'
            following = [v for v in byrole[b] if v[0]>t]
            if not following:
                yield group+'MissingR'
                continue
            z = min(following)
            cutoff = max(marks[-1],a[-1][-1])
            if ambiguous(z):
                yield group+'TieR'
            elif z[0]<=cutoff:
                yield group+'Intervening'
            elif z[0]>cutoff+10:
                yield group+'DistantR'
            elif not valid(z,3):
                yield group+'InvalidR'
            else:
                s = ratio(z)
                estimates = [r,q,Decimal(1),(r*q).sqrt()]
                yield group,(p[1],i,a[1],z[1]),tuple(abs(log(s/x)) for x in estimates)

def fmt(v):
    return ' '.join(f'{x:.8f}' for x in v)


for mode in ['main','start','allow']:
    by = defaultdict(dict)
    flow = defaultdict(Counter)
    for tag,date,segments in read():
        panel = 'dev' if tag in EARLY else 'later'
        local = Counter()
        values = defaultdict(list)
        ties = sum(sum(c for c in Counter(q[0] if type(q)==tuple else q.t for q in s).values()
                       if c>1) for s in segments)
        for s in segments:
            for event in evaluate(s,mode):
                if isinstance(event,str):
                    local[event] += 1
                    continue
                key,lines,errors = event
                local[key+'Scored'] += 1
                values['all'].append(errors)
                if key=='conflict':
                    values['conflict'].append(errors)
                print('case',mode,panel,tag,key,*lines,fmt(errors))
        flow[panel].update(local)
        print('flow',mode,panel,tag,date,len(segments),sum(local.values()),ties,
              *(f'{k}={n}' for k,n in sorted(local.items())))
        for key in ('conflict','all'):
            cases = values[key]
            n = len(cases)
            summary = list(map(mean,zip(*cases)))
            if n:
                by[panel,key][tag] = n,summary
            print('day',mode,panel,tag,date,key,n,fmt(summary) if n else 'NA')
    for panel in ['dev','later']:
        print('total',mode,panel,*(f'{k}={n}' for k,n in sorted(flow[panel].items())))
        for key in ['conflict','all']:
            series = by[panel,key]
            values = [s for n,s in series.values()]
            averages = list(map(mean,zip(*values)))
            print('summary',mode,panel,key,sum(n for n,s in series.values()),len(series),
                  fmt(averages) if averages else 'NA')
            if len(series)>1:
                for tag in series:
                    kept = [s for t,(n,s) in series.items() if t!=tag]
                    x,*others = map(mean,zip(*kept))
                    print('omit',mode,panel,key,tag,fmt([r-x for r in others]))
