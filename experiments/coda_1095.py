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

class Row(NamedTuple):
    line: int
    role: int
    t: F
    n: int
    gaps: tuple

    def valid(self,minimum):
        return self.n>=minimum and all(g>0 for g in self.gaps)

    @property
    def end(self):
        return self.t+sum(self.gaps)

    @property
    def z(self):
        return log(self.gaps[1]/self.gaps[0])


def read():
    tags = defaultdict(lambda: defaultdict(list))
    dates = {}
    with path.open(newline='') as f:
        for i,r in enumerate(csv.DictReader(f),2):
            tag = r['Tag']
            if tag not in EARLY+LATER:
                continue
            d = datetime.strptime(r['Date'].replace('מרץ','03').replace('מאי','05'),
                                  '%d-%m-%Y').date().isoformat()
            assert dates.setdefault(tag,d)==d
            n = int(r['nClicks'])
            g = tuple(F(r.get('ICI'+str(j)) or 0) for j in range(1,n))
            tags[tag][r['REC']].append(Row(i,int(r['Whale']),F(r['TsTo']),n,g))
    assert len(tags)==len(set(dates.values()))==14
    for tag in EARLY+LATER:
        yield tag,dates[tag],[sorted(v,key=lambda r:(r.t,r.line)) for v in tags[tag].values()]


def evaluate(seq,mode):
    freq = Counter(r.t for r in seq)
    for j,w in enumerate(seq):
        if freq[w.t]!=1:
            yield 'tieW'
            continue
        if not w.valid(4):
            yield 'invalidW'
            continue
        if any(r.valid(2) and r.end>w.t for r in seq[:j]):
            yield 'active'
            continue
        if mode!='allow' and any(not r.valid(2) and w.t-r.t<=10 for r in seq[:j]):
            yield 'uncertain'
            continue
        inside = [r for r in seq[j+1:] if r.t<w.end]
        if len(inside)!=1:
            yield 'multiple' if inside else 'none'
            continue
        a = inside[0]
        if a.role==w.role or not a.valid(2):
            yield 'roleOrInvalidA'
            continue
        times = list(accumulate(w.gaps,initial=w.t))
        if a.t<=times[2] or min(abs(t-a.t) for t in times)<F(1,500):
            yield 'timing'
            continue
        p = next((r for r in reversed(seq[:j]) if r.role==w.role),None)
        if p is None:
            yield 'missingP'
            continue
        if freq[p.t]!=1:
            yield 'tieP'
            continue
        if not p.valid(3) or p.end>=w.t or w.t-(p.t if mode=='start' else p.end)>10:
            yield 'invalidOrDistantP'
            continue
        conflict = (w.gaps[1]-w.gaps[0])*(p.gaps[1]-p.gaps[0])<0
        tag = 'conflict' if conflict else 'other'
        landmark = max(a.end,w.end)
        r = next((r for r in seq[j+1:] if r.role==w.role),None)
        if r is None:
            yield tag+'MissingR'
        elif freq[r.t]!=1:
            yield tag+'TieR'
        elif r.t<=landmark:
            yield tag+'Intervening'
        elif r.t-landmark>10:
            yield tag+'DistantR'
        elif not r.valid(3):
            yield tag+'InvalidR'
        else:
            errors = tuple(abs(r.z-est) for est in [w.z,p.z,0,(w.z+p.z)/2])
            yield tag,(p.line,w.line,a.line,r.line),errors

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
