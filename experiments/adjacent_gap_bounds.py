"""What fixes the adjacent start-gap ratio? Use integer 0.1 microsecond units."""
from collections import Counter, defaultdict
from csv import DictReader
from fractions import Fraction as F
from hashlib import sha256
from io import StringIO
from itertools import groupby, pairwise
from pathlib import Path
import sys
from typing import NamedTuple


PIN = '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'
UNIT = 10**7
CAP = 30*UNIT


class Call(NamedTuple):
    i: int
    rec: str
    role: int
    t: int
    end: int

    @property
    def date(self):
        return self.rec[2:5]


def ticks(x):
    y = F(x)*UNIT
    assert y.denominator==1
    return int(y)


def read(path,by_role=True):
    if not __debug__ or path.is_symlink() or path.stat().st_size>3_000_000:
        raise ValueError('Check input and flags')
    buf = path.read_bytes()
    if sha256(buf).hexdigest()!=PIN:
        raise ValueError('Use the pinned S01 dialogue table')
    rows = []
    for i,r in enumerate(DictReader(StringIO(buf.decode('utf-8-sig')),strict=True),2):
        t = ticks(r['TsTo'])
        g = [ticks(r['ICI'+str(j)]) for j in range(1,int(r['nClicks']))]
        assert int(r['nClicks'])>=1 and all(v>0 for v in g)
        rows.append(Call(i,r['REC'],int(r['Whale']),t,t+sum(g)))
    assert len(rows)==3840
    rows.sort(key=lambda r:(r.rec,r.t,r.role if by_role else 0,r.i))
    runs = []
    for r in rows:
        if not runs or runs[-1][-1].rec!=r.rec or r.t-runs[-1][-1].t>CAP:
            runs.append([])
        runs[-1].append(r)
    return runs


def collision(b,margin=0):
    hold = {}
    for c in b:
        if hold.get(c.role,c.t)>c.t:
            return True
        hold[c.role] = c.end+margin
    return False


def inventory(runs):
    print('dates, recordings, bouts',len({b[0].date for b in runs}),len({b[0].rec for b in runs}),len(runs))
    print('bouts by voice count',Counter(len({c.role for c in b}) for b in runs))
    print('maximum n by role count',[(k,max(len(b) for b in runs if len({c.role for c in b})==k))
                                 for k in sorted({len({c.role for c in b}) for b in runs})])
    print('overlap conflict bouts / calls',sum(collision(b) for b in runs),sum(len(b) for b in runs if collision(b)))
    print('same, ties',Counter((a.role==c.role,c.t==a.t) for b in runs for a,c in pairwise(b)))
    print('large groups',sorted([(len(b),b[0].i,sorted(Counter(c.role for c in b).values()),collision(b))
                                   for b in runs],reverse=True)[:12])

class Edge(NamedTuple):
    bout: int
    left: Call
    right: Call
    pos: int
    size: int
    return_kind: str

    @property
    def gap(self):
        return self.right.t-self.left.t

    @property
    def same(self):
        return self.left.role==self.right.role

    def forced(self,margin):
        return self.right.t<self.left.end+margin


def transitions(bouts):
    all_edges = []
    for b in bouts:
        for i,(x,y) in enumerate(pairwise(b)):
            if x.t==y.t:
                continue
            later = next((v for v in b[i+1:] if v.role==x.role),None)
            status = ('last' if later is None else 'over 30' if later.t-x.t>CAP else 'returns')
            all_edges.append(Edge(b[0].i,x,y,i,len(b),status))
    return all_edges


def strata(e,kind):
    if kind=='rec':
        return e.left.rec
    if kind=='bout':
        return e.bout
    if kind=='role':
        return e.bout,e.left.role
    raise ValueError(kind)


def allocate(edges,kind,locked,margin=0,detail=False):
    # The common denominator and sum of observed gaps are invariant.
    cells = defaultdict(list)
    for e in edges:
        cells[strata(e,kind)].append(e)
    n = len(edges)
    ns = sum(e.same for e in edges)
    nd = n-ns
    if ns*nd==0:
        return None
    tot = sum(e.gap for e in edges)
    actual = sum(e.gap for e in edges if e.same)
    comp = eligible = F(0)
    low = high = 0
    types = Counter()
    for cell in cells.values():
        sc = sum(e.same for e in cell)
        comp += F(sc*sum(e.gap for e in cell),len(cell))
        # For REC cells remove locked bouts before redistributing.
        fixed = [e for e in cell if e.bout in locked]
        free = [e for e in cell if e.bout not in locked]
        t0 = sum(e.gap for e in fixed if e.same)
        k = sum(e.same for e in free)
        g = sorted(e.gap for e in free if not e.forced(margin))
        assert k<=len(g)
        eligible += t0+(F(k*sum(g),len(g)) if k else F(0))
        low += t0+sum(g[:k])
        high += t0+sum(g[len(g)-k:])
        types['locked'] += len(fixed)
        if k in (0,len(free)):
            types['one kind'] += len(free)
        elif k==len(g):
            types['forced'] += len(free)
        else:
            types['mixed'] += len(free)
            types['allocatable'] += len(g)
    def ratio(s):
        return F(s*nd,ns*(tot-s))
    def diff(s):
        return (F(s,ns)-F(tot-s,nd))/UNIT
    observed = diff(actual)
    parts = diff(comp),diff(eligible)-diff(comp),observed-diff(eligible)
    assert sum(parts)==observed and low<=actual<=high
    assert sum(types[k] for k in ('one kind','mixed','locked','forced'))==n
    if detail:
        print(kind,'cells',len(cells),'edges',dict(types))
        print('seconds same other',rnd(F(actual,ns*UNIT)),rnd(F(tot-actual,nd*UNIT)))
        print('contributions to ratio excess',[rnd(t*UNIT*nd/(tot-actual)) for t in parts])
    return (n,ns,nd,ratio(actual),observed,*parts,parts[-1]/observed if observed else None,
            ratio(low),ratio(eligible),ratio(high))


def rnd(x):
    return round(float(x),7) if x is not None else None


def show(label,values):
    print(label,list(values[:3])+[rnd(v) for v in values[3:]] if values else 'undefined')


def run(bouts):
    edges = transitions(bouts)
    assert len(edges)==3604 and sum(e.same for e in edges)==1379
    days = sorted({e.left.date for e in edges})
    assert len(days)==13
    locked = {b[0].i for b in bouts if collision(b)}
    print('locked lines',sorted(locked))
    print('overlap',Counter((e.forced(0),e.same) for e in edges))
    print('switch return',Counter(e.return_kind for e in edges if not e.same))
    print('N S D R difference composition overlap residual share-Rest low ratio-at-mean high')
    for kind in ('rec','bout','role'):
        show('pooled '+kind,allocate(edges,kind,locked,detail=True))
        if kind=='rec':
            continue
        for label,subset in [('omit locked',[e for e in edges if e.bout not in locked]),
                             ('interior',[e for e in edges if 0<e.pos<e.size-2]),
                             ('starts',[e for e in edges if e.pos==0]),
                             ('ends',[e for e in edges if e.pos==e.size-2]),
                             ('return within 30',[e for e in edges if e.return_kind=='returns']),
                             ('exclude single clicks',[e for e in edges if e.left.end!=e.left.t
                                                        and e.right.end!=e.right.t])]:
            show(kind+' '+label,allocate(subset,kind,locked))
        for margin in (-2,100,500):
            v = margin*(UNIT//1000)
            fixed = {b[0].i for b in bouts if collision(b,v)}
            n = sum(e.bout in fixed for e in edges)
            show(f'{kind} margin {margin} locked {len(fixed)} bouts {n} edges',allocate(edges,kind,fixed,v))
        for f in (min,max):
            tags = {d:f(b[0].rec[:6] for b in bouts if b[0].date==d) for d in days}
            show(kind+' '+f.__name__,allocate([e for e in edges if e.left.rec[:6]==tags[e.left.date]],kind,locked))
        for d in days:
            show(kind+' date '+d,allocate([e for e in edges if e.left.date==d],kind,locked))
            show(kind+' omit '+d,allocate([e for e in edges if e.left.date!=d],kind,locked))


if __name__=='__main__':
    source = Path(sys.argv[1])
    roster = read(source)
    inventory(roster)
    run(roster)
    alt = read(source,False)
    show('input order',allocate(transitions(alt),'bout',{b[0].i for b in alt if collision(b)}))
