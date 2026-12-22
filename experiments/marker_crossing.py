"""A within-coda audit of pulse spacing near competing click marks."""
import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import date
from fractions import Fraction as Q
from hashlib import sha256
from itertools import product
from pathlib import Path
from statistics import median

S19 = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
S01 = '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'
BAND = Q(1,10)


def rows(path, digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path.name)
    with path.open(newline='', encoding='utf-8-sig') as f:
        yield from csv.DictReader(f)


@dataclass
class Call:
    line: int
    wearer: bool
    t: list
    ipi: list
    complete: bool


def read(data):
    dates, votes, calls = {}, defaultdict(Counter), defaultdict(list)
    for r in rows(data/'S01/DominicaCodas.csv',S01):
        d,m,y = map(int,r['Date'].replace('/','-').split('-'))
        dates[r['codaNUM2018']] = date(y,m,d).isoformat()
    outside, known, total, missing_role, undeclared, trailing = (0,)*6
    for line,r in enumerate(rows(data/'S19A/retag.csv',S19),2):
        tag = r['Tag']
        if day := dates.get(r['codaNUM2018']):
            votes[tag][day] += 1
        if not r['Focal'].strip():
            missing_role += 1
            continue
        role = Q(r['Focal'].strip())
        if role not in (0,1):
            raise ValueError('Unknown role')
        n = int(r['nClicks'])
        stamps = [1000*Q(r['TsTo'])]
        for j in range(1,min(n,40)):
            dt = 1000*Q(r[f'ICI{j}'].strip() or 0)
            if dt<=0:
                break
            stamps.append(stamps[-1]+dt)
        pulse = []
        for j in range(1,41):
            p = Q(r[f'IPI{j}'].strip() or 0)
            pulse.append(p if p>0 and p!=65535 else None)
        undeclared += sum(p is not None for p in pulse[n:])
        if n==len(stamps):
            trailing += sum(p is not None for p in pulse[n:])
        outside += sum(p is not None for p in pulse[len(stamps):])
        known += sum(p is not None for p in pulse[:len(stamps)])
        total += len(stamps)
        calls[tag].append(Call(line,bool(role),stamps,pulse,len(stamps)==n))
    print('recovered marks, valid indexed IPIs, valid beyond recovered prefix',total,known,outside)
    days = {}
    for tag in calls:
        top = votes[tag].most_common(2)
        if not top or len(top)>1 and top[0][1]==top[1][1]:
            raise ValueError('Ambiguous date')
        days[tag] = top[0][0]
    print('valid beyond declared count, subset in complete rows',undeclared,trailing)
    print('unassigned role',missing_role)
    print('assigned calls, tags, modal dates',sum(map(len,calls.values())),len(calls),len(set(days.values())))
    return calls,days


def marks(calls,who,shift=0):
    return sorted(t+shift for c in calls if c.wearer==who for t in c.t)


def gap(t,others):
    i = bisect_left(others,t)
    return min((abs(t-x) for x in others[max(0,i-1):i+1]),default=float('inf'))


def reference(calls):
    other = marks(calls,False)
    pool = []
    for c in calls:
        if not c.wearer or not c.complete or min(gap(t,other) for t in c.t)<30:
            continue
        usable = [p for p in c.ipi[:len(c.t)] if p is not None]
        if len(usable)>=2:
            pool.append(median(usable))
    return median(pool) if len(pool)>=10 else None


@dataclass
class Pair:
    day: str
    tag: str
    line: int
    i: int
    j: int
    gap: Q
    ref: Q
    close: Q | None
    isolated: Q | None

    @property
    def delta(self):
        return abs(self.isolated-self.ref)-abs(self.close-self.ref)


def select(calls,days,refs,shift):
    reasons, pairs = Counter(), []
    for tag,group in calls.items():
        w = marks(group,True,shift)
        for c in group:
            if c.wearer:
                continue
            if not c.complete:
                reasons['truncated'] += 1
                continue
            if refs[tag] is None:
                reasons['no reference'] += 1
                continue
            offsets = [gap(t,w) for t in c.t]
            if min(offsets)<=2:
                reasons['coincident'] += 1
                continue
            if min(offsets)>10:
                reasons['no close'] += 1
                continue
            if max(offsets)<30:
                reasons['no isolated'] += 1
                continue
            i = offsets.index(min(offsets))
            _,j = min((abs(c.t[k]-c.t[i]),k) for k,v in enumerate(offsets) if v>=30)
            pairs.append(Pair(days[tag],tag,c.line,i+1,j+1,offsets[i],refs[tag],c.ipi[i],c.ipi[j]))
    print('sequential exclusions',dict(reasons))
    return pairs


def mean(v):
    return sum(v)/len(v)


def score(pairs,shift,writer):
    kept = [p for p in pairs if p.close is not None and p.isolated is not None]
    print('timed, measured, tags',len(pairs),len(kept),len({p.tag for p in kept}),
          'missing close, isolated, both',sum(p.close is None for p in pairs),
          sum(p.isolated is None for p in pairs),sum(p.close is None and p.isolated is None for p in pairs))
    if writer:
        for p in pairs:
            writer.writerow([shift,p.day,p.tag,p.line,p.i,p.j,float(p.gap),float(p.ref),
                             float(p.close) if p.close else '',float(p.isolated) if p.isolated else ''])
    if not kept:
        return
    by = defaultdict(list)
    for p in kept:
        by[p.day].append(p.delta)
    effects = []
    for day in sorted(by):
        effects.append(mean(by[day]))
        if not shift:
            print(day,len(by[day]),'mean, positive',float(effects[-1]),sum(v>0 for v in by[day]))
    n = len(effects)
    tail = sum(sum(s*v for s,v in zip(signs,effects))>=sum(effects) for signs in product((-1,1),repeat=n))
    print('dates, equal-date ms, pooled ms, median ms, sign tail',
          n,float(mean(effects)),float(mean([p.delta for p in kept])),
          float(median(p.delta for p in kept)),tail,'of',2**n)
    if n>1:
        drops = [(sum(effects)-v)/(n-1) for v in effects]
        print('omit date min, max',float(min(drops)),float(max(drops)))
    if shift:
        return
    print('positive, negative, tied',*(sum(test(p.delta) for p in kept)
                                        for test in (lambda x:x>0,lambda x:x<0,lambda x:x==0)))
    for choose in (min,max):
        p = choose(kept,key=lambda p:p.delta)
        print('extreme S19A line, marks, gap, ref, close, isolated, delta',
              p.line,p.i,p.j,*map(float,[p.gap,p.ref,p.close,p.isolated,p.delta]))
    for earlier in (True,False):
        v = [p.delta for p in kept if (p.j<p.i)==earlier]
        print('isolated earlier',earlier,len(v),'mean ms',float(mean(v)) if v else 'NA')
    def near(value,ref,missing=False):
        return missing if value is None else abs(value-ref)<=BAND
    print('paired within .10 ms of reference, close, isolated',
          sum(near(p.close,p.ref) for p in kept),sum(near(p.isolated,p.ref) for p in kept))
    bounds = [sum(near(p.close,p.ref,upper)-near(p.isolated,p.ref,not upper) for p in pairs)
              for upper in (False,True)]
    print('bounds on count difference',*bounds,'of',len(pairs))
    print('within .10 ms of competing gap',sum(near(p.close,p.gap) for p in pairs),
          'of',sum(p.close is not None for p in pairs))


def diagnostics(pairs,calls,shift):
    """Post hoc checks specified after the initial 17 gap matches."""
    gap_hits = [p for p in pairs if p.close is not None and abs(p.close-p.gap)<=BAND]
    print('gap hits, all measured close positions',len(gap_hits),sum(bool(p.close) for p in pairs))
    if shift:
        return
    lookup = {c.line:c for group in calls.values() for c in group}
    sample = [p for p in pairs if p.close and p.isolated]
    print('pairs with extra valid fields after last declared mark',
          sum(any(lookup[p.line].ipi[len(lookup[p.line].t):]) for p in pairs))
    side = defaultdict(list)
    interior = []
    for p in pairs:
        c = lookup[p.line]
        if not c.complete or max(p.i,p.j)>len(c.t):
            raise ValueError('Position beyond recovered coda')
        row = []
        for offset in (-1,0,1):
            pos = p.i+offset-1
            if 0<=pos<len(c.t) and c.ipi[pos]:
                match = abs(c.ipi[pos]-p.gap)<=BAND
                side[offset].append(match)
                row.append(match)
        if len(row)==3:
            interior.append(row)
    print('offset, matches, available',[(k,sum(side[k]),len(side[k])) for k in sorted(side)])
    print('complete interiors',len(interior),'hits at -1,0,+1',*map(sum,zip(*interior)))
    for key in ['gap','ref']:
        cells = Counter((int(abs(p.close-getattr(p,key))<=BAND),
                         int(abs(p.isolated-getattr(p,key))<=BAND)) for p in sample)
        print(key,'close, isolated cells',sorted(cells.items()))
    for match in (True,False):
        by = defaultdict(list)
        for p in sample:
            if (p in gap_hits)==match:
                by[p.day].append(p.delta)
        effects = [mean(v) for v in by.values()]
        drops = [(sum(effects)-v)/(len(effects)-1) for v in effects]
        print('gap match',match,'pairs, dates, date mean, deletion range',
              sum(map(len,by.values())),len(by),float(mean(effects)),float(min(drops)),float(max(drops)))
    import random
    rng = random.Random(628)
    draws = [0]*9999
    observed = sum(p in gap_hits for p in sample)
    solo, fixed = 0,0
    for tag in sorted({p.tag for p in sample}):
        rows = sorted((p for p in sample if p.tag==tag),key=lambda p:p.line)
        n = len(rows)
        score = [sum(abs(p.close-rows[(j-d)%n].gap)<=BAND for j,p in enumerate(rows))
                 for d in range(n)]
        if n==1:
            solo += 1
            fixed += score[0]
        draws = [v+rng.choice(score) for v in draws]
    print('within-tag gap rotations, observed, mean, inclusive tail of 10000, singleton matches of',
          observed,mean(draws),1+sum(x>=observed for x in draws),fixed,solo)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('--details',type=Path,help='new local TSV')
    args = parser.parse_args()
    calls,days = read(args.root)
    refs = {t:reference(group) for t,group in calls.items()}
    print('reference tags',sum(r is not None for r in refs.values()))
    out = args.details.open('x',newline='') if args.details else None
    try:
        writer = csv.writer(out,delimiter='\t',lineterminator='\n') if out else None
        if writer:
            writer.writerow('shift day tag line close_index isolated_index gap_ms reference close isolated'.split())
        for shift in (0,-50,50):
            print('wearer shift ms',shift)
            pairs = select(calls,days,refs,shift)
            score(pairs,shift,writer)
            diagnostics(pairs,calls,shift)
    finally:
        if out:
            out.close()
