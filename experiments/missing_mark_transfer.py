"""Exact later-date test of two extensions of the zero-error archive rule."""
from collections import defaultdict
from contextlib import redirect_stdout
from fractions import Fraction as F
from hashlib import sha256
from io import StringIO
from itertools import chain, pairwise
from pathlib import Path
from types import SimpleNamespace
import runpy
import sys


def load(module, pin):
    p = Path(__file__).with_name('missing_mark_'+module+'.py')
    if (not __debug__ or p.is_symlink() or not p.is_file() or p.stat().st_size>100_000
            or sha256(p.read_bytes()).hexdigest()!=pin):
        raise ValueError('Check modules and enable assertions')
    return SimpleNamespace(**runpy.run_path(str(p)))


h = load('graph', '6c6d012fda4ed3acdacfec236f0859ed3222289b3cc92818d6496ab52cf6d378')
f = load('field', 'bcf7621bca4a55205c8d9caee1af1fa4c0060a92a3f4e215e1322529defe391a')


def points(g, dimensions):
    # Units of one radius, so each uncertainty box has half-width one.
    span = 50*sum(map(F,g))
    return {tuple((F(200*x,t),F(200*y,t),span)[i] for i in dimensions)
            for x,y,t in f.views(g)}


class Boxes:
    """Closed union, with one bit per distinct center."""
    def __init__(self, blocks):
        self.centers = sorted(set(chain.from_iterable(blocks)))
        self.axes = [h.Index(axis) for axis in zip(*self.centers)]
        self.all = (1 << len(self.centers))-1

    def near(self, point, width=2):
        bits = self.all
        for axis,x in zip(self.axes,point):
            bits &= axis.near(x,width)
        return bits

    def covers(self, point):
        if not self.near(point,1):
            return False
        bits = self.near(point)
        if not bits:
            return False
        return covered(point, [self.centers[i] for i in h.bits(bits)])


def covered(point, centers):
    """Cover the entire query box. Finite closed unions contain all slab limits."""
    if not centers:
        return False
    if len(point)==1:
        reach = point[0]-1
        for (c,) in sorted(centers):
            if c-1 > reach:
                return False
            reach = max(reach,c+1)
            if reach >= point[0]+1:
                return True
        return False
    if point in centers:
        return True
    lo,hi = point[-1]-1,point[-1]+1
    cuts = {lo,hi}
    for c in centers:
        cuts.update(x for x in (c[-1]-1,c[-1]+1) if lo<x<hi)
    for a,b in pairwise(sorted(cuts)):
        sections = [c[:-1] for c in centers if c[-1]-1<=a and c[-1]+1>=b]
        if not covered(point[:-1],sections):
            return False
    return True


def test():
    square = Boxes([[(-1,-1),(1,-1),(-1,1),(1,1)]])
    assert square.covers((0,0))
    assert square.near((3,1)) and not square.covers((3,1))
    hole = Boxes([[(-1,-1),(1,-1),(-1,1),(1,F(1001,1000))]])
    assert not hole.covers((0,0))
    cube = Boxes([[(x,y,z) for x in (-1,1) for y in (-1,1) for z in (-1,1)]])
    assert cube.covers((0,0,0)) and not cube.covers((0,0,F(1001,1000)))
    assert not Boxes([[(0,),(F(2001,1000),)]]).covers((1,))
    assert not Boxes([]).covers((0,))
    assert compatible([F(70,100),F(20,100),F(20,100)])
    assert compatible([F(35,100),F(55,100),F(20,100)])
    assert compatible([F(35,100),F(35,100),F(40,100)])
    assert not compatible([F(1,100),F(1,100),F(1,100)])
    print("Coverage checks passed")


def result(accepted, rivals, block, target):
    if target:
        # All views and every point must work.
        return (all(accepted.covers(p) for p in block),
                all(accepted.near(p,1) for p in block),
                all(not rivals.near(p) for p in block),
                all(not rivals.near(p,1) for p in block))
    # One view and one point suffice for a possible false alarm.
    return (any(accepted.near(p) for p in block),
            any(accepted.near(p,1) for p in block),
            any(not rivals.covers(p) for p in block),
            any(not rivals.near(p,1) for p in block))


def compatible(g):
    """Can this recorded four be H with one interior mark missing?"""
    x,y,z = map(F,g)
    m = F(1,100)
    for gaps in ((x/2,x/2,y,z), (x,y-m,m,z), (x,y,z/2,z/2)):
        if min(gaps)>=m and f.shape(gaps):
            return True
    return False


def tradeoff(kept, panel):
    """Post hoc. Require zero false alarms on all older rivals."""
    dims = (0,1,2)
    for omit_ec2 in (False,True):
        later = [c.g for c in panel.values()
                 if not (omit_ec2 and c.when.isoformat()=='2016-04-12')]
        fours = [g for g in later if len(g)==3]
        other = [g for g in later if len(g)==4 and not f.shape(g)]
        assert len(fours)//20==1
        # One box per recorded four, even when coordinates repeat.
        centers = [next(iter(points(g,dims))) for g in fours]
        conflicts = [sum(1<<j for j,p in enumerate(centers)
                         if any(all(abs(a-b)<=2 for a,b in zip(p,q)) for q in block))
                     for block in kept]
        exposed = h.union(conflicts)
        only = [conflicts.count(1<<j) for j in range(len(fours))]
        best = max(only)
        count = conflicts.count(0)+best
        # Try all later four permissions attaining the upper bound.
        witnesses = []
        for j,k in enumerate(only):
            if k!=best:
                continue
            accepted = Boxes(block for block,mask in zip(kept,conflicts)
                             if not mask & ~(1<<j))
            errors = sum(any(accepted.near(p) for p in points(g,dims)) for g in other)
            if errors*20<=len(other):
                witnesses.append(errors)
        assert witnesses
        print("Omit EC2",omit_ec2,"four edges, touched, most unique, retained, other errors",
              sum(m.bit_count() for m in conflicts),len(kept)-conflicts.count(0),
              best,count,min(witnesses))
        n,e = len(fours),exposed.bit_count()
        can = sum(compatible(fours[j]) for j in h.bits(exposed))
        total = sum(map(compatible,fours))
        # Split the last observed gap in half, even at adverse times.
        def last(g):
            (x,y), = points(g,(0,1))
            span = sum(map(F,g))-F(1,50)
            shortest = min(x-1,y-x-2,(199-y)/2)
            return (span*shortest>=2 and 2*x+y>203 and 3*y-2*x>205
                    and 12*(y-1)>=1400)
        stable = sum(last(fours[j]) for j in h.bits(exposed))
        print("All compatible, remaining false alarms and total",total,e-can,n-total)
        print("Robust equal final split among exposed, others",stable,sum(map(last,fours))-stable)
        need = next(k for k in range(e+1) if n>k and (e-k)*20<=n-k)
        print("Recorded fours, exposed, H compatible among exposed, removals needed",
              n,e,can,need)


def compare(library, panel, dimensions, expected):
    rivals = Boxes(points(g,dimensions) for g in library if not f.shape(g))
    positives = [points(g,dimensions) for g in library if f.shape(g)]
    kept = [block for block in positives if not any(rivals.near(p) for p in block)]
    assert len(kept)==expected
    if dimensions==(0,1,2):
        tradeoff(kept,panel)
    accepted = Boxes(kept)
    print("Dimensions",dimensions,"older H retained",len(kept))
    table = defaultdict(list)
    for call in panel.values():
        label = f.classify(call.g)
        values = result(accepted,rivals,points(call.g,dimensions),label=='H')
        a,b,c,d = values
        assert a<=c and b<=d and ((a<=b and c<=d) if label=='H' else (a>=b and c>=d))
        table[call.when,label].append(values)
    dates = sorted({c.when for c in panel.values()})
    print("Date then H, 4, other 5. Each group: n, union worst, union nominal, maximal worst, maximal nominal")
    for mode,date in [('all',None)]+[(s,t) for t in dates for s in ('only','omit')]:
        cells = []
        for label in ('H','4','5'):
            rows = [r for t in dates if date is None or (t==date)==(mode=='only')
                    for r in table[t,label]]
            cells.append((len(rows),*(sum(row[j] for row in rows) for j in range(4))))
        print(mode,date,*cells)


def main(root):
    with redirect_stdout(StringIO()):
        panel,pre,_ = f.audit(root)
        library = f.donors(root,pre)
    assert (len(panel),len(library))==(859,3263)
    bad = [(c.when,x,y) for c in panel.values() for x,y in points(c.g,(0,1))
           if x<1 or y>199 or x+2>y]
    print("Later shape boxes outside triangle",len(bad))
    for dimensions,expected in [((0,1),8), ((2,),249), ((0,1,2),1015)]:
        compare(library,panel,dimensions,expected)


if __name__ == '__main__':
    test()
    if len(sys.argv)>1:
        main(Path(sys.argv[1]))
