"""Date/tag sensitivity and aggregation of certified string extrema."""
from collections import defaultdict
from csv import DictReader
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from pathlib import Path
import runpy
import sys
from types import SimpleNamespace


def reader():
    name = Path(__file__).with_name('adjacent_gap_tighten.py')
    digest = 'fe44008daaedf0c08fbcf29284302be7ec5675eed6ac719b650aedda3acb8458'
    if not __debug__ or name.is_symlink() or sha256(name.read_bytes()).hexdigest()!=digest:
        raise ValueError('Check tighter bounds and flags')
    return SimpleNamespace(**runpy.run_path(str(name)))


t = reader()
r = t.r


def pieces(edges,kind,locked):
    v = r.allocate(edges,kind,locked)
    n,s,d = [len(edges),sum(e.same for e in edges),sum(not e.same for e in edges)]
    total = sum(e.gap for e in edges)
    actual = sum(e.gap for e in edges if e.same)
    # A tag with just one kind contributes no residual.
    extra = v[7]*s*d*r.UNIT/n if v else F(0)
    return s,d,total,actual,extra


def share(t):
    s,d,total,actual,extra = t
    raw = actual*d-(total-actual)*s
    if not s*d*raw:
        return None
    return F((s+d)*extra,raw)


def exposure(bouts,kind,locked):
    by_tag = defaultdict(list)
    by_day = defaultdict(list)
    for b in bouts:
        for e in r.transitions([b]):
            by_tag[e.left.rec[:6]].append(e)
            by_day[e.left.date].append(e)
    tags = sorted({b[0].rec[:6] for b in bouts})
    dates = sorted(by_day)
    items = {z:pieces(by_tag[z],kind,locked) for z in tags}
    totals = []
    complete = []
    failed = []
    for panel in product(*[[z for z in tags if z[2:5]==d] for d in dates]):
        vector = [items[z] for z in panel]
        joint = tuple(map(sum,zip(*vector)))
        fractions = [share(joint)] + [share(tuple(g-h for g,h in zip(joint,item))) for item in vector]
        if None in fractions:
            failed.append(panel)
            continue
        totals.append((abs(fractions[0]),max(map(abs,fractions))))
        if all(z[0]+z[1] for z in vector):
            complete.append(totals[-1])
    print('one contributing tag per date',len(complete),'passing pooled and passing all',
          [sum(v<=F(1,4) for v in group) for group in zip(*complete)])
    print(kind,'panels',len(totals),'undefined',len(failed))
    for label,metric in zip(('all dates','worst incl omissions'),zip(*totals)):
        print(label,'pass',sum(v<=F(1,4) for v in metric),'min / max',r.rnd(min(metric)),r.rnd(max(metric)))
    daily = [r.allocate(by_day[d],kind,locked) for d in dates]
    assert all(daily)
    gap,resid = [sum(v[i] for v in daily)/len(daily) for i in (4,7)]
    print(kind,'date-balanced observed, residual, fraction',*[r.rnd(x) for x in (gap,resid,resid/gap)])
    print('positive residual days',sum(v[7]>0 for v in daily))
    all_edges = [e for d in dates for e in by_day[d]]
    omitted = [r.allocate([e for e in all_edges if e.left.date!=d],kind,locked) for d in dates]
    print('omissions min/max fraction',r.rnd(min(v[8] for v in omitted)),r.rnd(max(v[8] for v in omitted)))


def sensitivity(path,bouts):
    locked = {b[0].i for b in bouts if r.collision(b)}
    assert locked=={3508}
    conflict, = [b for b in bouts if b[0].i in locked]
    clump = [c for c in conflict if c.i in (3514,3516,3517)]
    duration = min(c.end for c in clump)-max(c.t for c in clump)
    assert len(clump)==3>len({c.role for c in conflict}) and duration>0
    print('triple overlap',duration/r.UNIT)
    with path.open(encoding='utf-8-sig',newline='') as f:
        lengths = {i:r.ticks(v['Duration']) for i,v in enumerate(DictReader(f),2)}
    alt = [[c._replace(end=c.t+lengths[c.i]) for c in b] for b in bouts]
    print('summed gaps vs recorded duration >2ms',
          [(c.i,(c.end-c.t-lengths[c.i])/r.UNIT) for b in bouts for c in b
           if abs(c.end-c.t-lengths[c.i])>r.UNIT//500])
    for kind in ('rec','bout','role'):
        exposure(bouts,kind,locked)
        r.show(kind+' duration',r.allocate(r.transitions(alt),kind,{b[0].i for b in alt if r.collision(b)}))
        r.show(kind+' adjacent only',r.allocate(r.transitions(bouts),kind,set()))


def sharp(bouts):
    for disjoint in (True,False):
        rows = []
        for b in bouts:
            fixed = r.collision(b)
            edges = r.transitions([b])
            vals = []
            for sign in (1,-1):
                if fixed:
                    price = sum(e.gap for e in edges if e.same)
                else:
                    price,attained,_,done = t.solver.solve(b,disjoint,sign,80000)
                    if not done:
                        tighter,ok = t.tighten(b,disjoint,sign)
                        assert ok and sign*price<=sign*tighter<=sign*attained
                        price = tighter
                vals.append(price)
            rows.append((fixed,b[0].date,(len(edges),sum(e.same for e in edges),
                                         sum(e.gap for e in edges),*vals)))
        for omit in (False,True):
            def extrema(drop=None):
                n,s,u,lo,hi = map(sum,zip(*(v for lock,d,v in rows if not(omit and lock) and d!=drop)))
                return [v*(n-s)/(s*(u-v)) for v in (lo,hi)]
            sub = [extrema(d) for d in sorted({d for _,d,_ in rows})]
            print(disjoint,'omit conflict',omit,'ratio range',extrema(),'omission ranges',
                  [(min(v),max(v)) for v in zip(*sub)])


if __name__=='__main__':
    source = Path(sys.argv[1])
    runs = r.read(source)
    sensitivity(source,runs)
    sharp(runs)
