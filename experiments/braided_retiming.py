"""Reconstruct T-759. Keep matched marks and test a different pulse convention."""
from collections import Counter, defaultdict
from csv import DictReader
from datetime import datetime
from decimal import Decimal
from fractions import Fraction as F
from hashlib import sha256
from io import StringIO
from itertools import accumulate, combinations, pairwise
from pathlib import Path
from statistics import median
import sys
from typing import NamedTuple


S19 = 'S19A/retagged.csv'
S01 = 'S01/sperm-whale-dialogues.csv'
PINS = {S19:'17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
        S01:'1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'}
NAMES = ['AX', 'AY', 'BX', 'BY']
BAND = (F('2.75'), F('2.94'))


class Train(NamedTuple):
    i: int
    tag: str
    day: str
    rec: str
    times: tuple
    ipi: tuple
    role: str

    def gaps(self):
        return tuple(v-u for u, v in pairwise(self.times))

    def center(self):
        ok = [v for v in self.ipi if v is not None]
        return median(ok) if len(ok)>=3 else None

    def advance(self, offsets):
        return self._replace(times=tuple(x-z for x,z in zip(self.times, offsets, strict=True)))


def load(root, key, all_tags=False):
    path = root/key
    if not __debug__ or path.is_symlink() or path.stat().st_size>5_000_000:
        raise ValueError('Check versions and flags')
    data = path.read_bytes()
    if sha256(data).hexdigest()!=PINS[key]:
        raise ValueError('Check input')
    rows = DictReader(StringIO(data.decode('utf-8-sig'), newline=''), strict=True)
    for i, r in enumerate(rows, 2):
        tag = r['REC'][:6] if key==S01 else r['Tag']
        if key==S01 and not all_tags and tag not in ('sw091a', 'sw091b'):
            continue
        year = r['Date'][-4:] if key==S19 else (
            '2014' if tag[2:5] in {'106','114','119'} else
            '2016' if tag[2:5] in {'115','133','134'} else '2015')
        day = datetime.strptime(year+tag[2:5], '%Y%j').date().isoformat()
        n = int(r['nClicks'])
        limit = 41 if key==S19 else 29
        if not 1 <= n <= limit:
            yield Train(i,tag,day,r['REC'],(),(),r['Whale'])
            continue
        start = F(r['TsTo'])*1000
        g = tuple(F(r['ICI'+str(j)] or '0')*1000 for j in range(1,n))
        times = tuple(accumulate(g, initial=start)) if g and min(g)>0 else ()
        pulses = [Decimal(r.get('IPI'+str(j)) or '0') for j in range(1,n+1)]
        ipi = tuple(F(x) if x.is_finite() and x>0 and x!=65535 else None for x in pulses)
        yield Train(i,tag,day,r['REC'],times,ipi,r['Whale'])


def compatible(a,b,tol):
    return len(a)==len(b) and all(abs(x-y)<=tol for x,y in zip(a,b))


def links(a,b,s01=False):
    index = defaultdict(list)
    for x in b:
        index[len(x.times)].append((x,x.gaps()))
    pairs = []
    for x in a:
        if len(x.times)<4:
            continue
        g = x.gaps()
        for y,h in index[len(x.times)]:
            if (max(abs(u-v) for u,v in zip(g,h))<1 if s01 else compatible(g,h,2)):
                pairs.append((x,y))
    if s01:
        offsets = Counter(round((y.times[0]-x.times[0])/1000) for x,y in pairs)
        if not offsets:
            return []
        (center,n), = offsets.most_common(1)
        if n<5:
            return []
        pairs = [(x,y) for x,y in pairs if abs(y.times[0]-x.times[0]-center*1000)<=1500]
    deg = Counter(t.i for pair in pairs for t in pair)
    return [(x,y) for x,y in pairs if deg[x.i]==deg[y.i]==1]


def overlaps(ev):
    x,y,u,v = [r.times for r in ev]
    return (x[0]<y[0]<x[-1] and u[0]<v[0]<u[-1] and
            abs((y[0]-x[0])-(v[0]-u[0]))<=100 and len(set(x+y))==len(x+y))


def events(all_rows):
    by = defaultdict(list)
    for r in all_rows:
        by[r.tag].append(r)
    count = 0
    cases = []
    for ta,tb in combinations(sorted(by),2):
        if by[ta][0].day!=by[tb][0].day:
            continue
        pairs = links(by[ta],by[tb])
        count += len(pairs)
        for (x,u),(y,v) in combinations(sorted(pairs,key=lambda p:p[0].times[0]),2):
            if overlaps((x,y,u,v)):
                cases.append((x,y,u,v))
    assert len(all_rows)==3933 and count==308 and len(cases)==26
    print('links',count,'events',Counter(t[0].day for t in cases))
    return cases,by


def marks(e):
    return [(u,v-u) for k in (0,1) for u,v in zip(e[k].times,e[k+2].times,strict=True)]


def error(points,rate=6):
    return max([F(0)]+[(abs(x-y)-F(rate,1000)*abs(t-s))/2
                       for (t,x),(s,y) in combinations(points,2)])


def intervals(e,k,rate,tol):
    """Intersection of lag constraints in advance d. Split when A marks cross."""
    pieces = []
    for j in [0,1]:
        for u,v in zip(e[j].times,e[j+2].times,strict=True):
            pieces.append((u,-int(k==j),v-u,int(k==j)-int(k==j+2)))
    clauses = [tuple(x-y for x,y in zip(a,b)) for a,b in combinations(pieces,2)]
    splits = {F(0),F(8)}
    for t,b,_,_ in clauses:
        if b and 0 < -t/b < 8:
            splits.add(-t/b)
    out = []
    for lo,hi in pairwise(sorted(splits)):
        mid = (lo+hi)/2
        for t,b,y,c in clauses:
            v = F(rate,1000)*(1 if t+b*mid>=0 else -1)
            for sign in (-1,1):
                # (sign*c - v*b)*d <= 2*tol + v*t - sign*y
                a = sign*c-v*b
                z = 2*tol+v*t-sign*y
                if a<0:
                    lo = max(lo,z/a)
                elif a>0:
                    hi = min(hi,z/a)
                elif z<0:
                    lo = hi+1
            if lo>hi:
                break
        if lo<=hi:
            if out and out[-1][1]==lo:
                lo = out.pop()[0]
            out.append((lo,hi))
    return out


def adjust(e, views, mode):
    result = list(e)
    for j in views:
        row = e[j]
        p,q = row.center(), e[j^2].center()
        if p is None or q is None or (mode!='wide' and abs(p-q)>F(1,10)):
            return None
        z = row.ipi if mode=='individual' else (p,)*len(row.times)
        if None in z:
            return None
        result[j] = row.advance(z)
    return tuple(result)


def retained(e,by):
    if not overlaps(e) or any(min(t.gaps())<=0 for t in e):
        return False
    # Compare each linked endpoint against every candidate on the other recorder.
    changed = {t.i:t for t in e}
    for j,x in enumerate(e):
        y = e[j^2]
        g = x.gaps()
        hits = [t.i for t in by[y.tag] if len(t.times)==len(x.times)
                and compatible(g,changed.get(t.i,t).gaps(),2)]
        if hits!=[y.i]:
            return False
    return True


def test(e, by, summary):
    raw = error(marks(e))
    exc = raw>1
    if exc:
        print('exception',e[0].day,[t.i for t in e],float(raw))
        for j in range(4):
            for rate in [0,6,12]:
                for tol in (F(1),F(1,2)):
                    sol = intervals(e,j,rate,tol)
                    for left,right in sol:
                        for d in (left,right,(left+right)/2):
                            z = list(e)
                            z[j] = z[j].advance([d]*len(z[j].times))
                            assert error(marks(z),rate)<=tol
                    if sol:
                        print('range',NAMES[j],rate,float(tol),
                              [(round(float(x),8),round(float(y),8)) for x,y in sol],
                              'whole band',any(x<=BAND[0] and y>=BAND[1] for x,y in sol))
    for mode in ('strict','individual','wide'):
        for views in [(0,),(1,),(2,),(3,)]+([(0,1),(2,3)] if mode=='strict' else []):
            z = adjust(e,views,mode)
            label = (mode,'+'.join(NAMES[j] for j in views))
            key = 'exception' if exc else 'original pass'
            if z is None:
                summary[label,key]['unsupported']+=1
                continue
            ok = mode!='individual' and overlaps(z) or retained(z,by)
            err = error(marks(z))
            outcome = 'lost link' if not ok else 'pass' if err<=1 else 'fail'
            summary[label,key][outcome]+=1
            if exc:
                margins = [float(z[i+1].times[0]-z[i].times[1]) for i in [0,2]]
                print('case',e[0].day,*label,outcome,round(float(err),9),'margins',margins)
    return exc


def match(source,by):
    hits = [t for t in by[source.tag] if t.rec==source.rec and len(source.times)==len(t.times)
            and abs(t.times[0]-source.times[0])<=1 and compatible(source.gaps(),t.gaps(),1)]
    return hits[0] if len(hits)==1 else None


def main(root):
    summary = defaultdict(Counter)
    cases,by = events(list(load(root,S19)))
    assert sum(test(e,by,summary) for e in cases)==3
    for label,totals in sorted(summary.items()):
        print('summary',label,dict(totals))
    s = list(load(root,S01))
    mapped = {r.i:match(r,by) for r in s if r.i in (2720,2721,2790,2791)}
    assert [mapped[k].i for k in (2720,2721,2790,2791)]==[2684,2685,2754,2755]
    print('April crosswalk verified')


if __name__=='__main__':
    main(Path(sys.argv[1]))
