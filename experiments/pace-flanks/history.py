"""T-4666 review. Reproduce the matching and bound support on the original 999 times."""
from argparse import ArgumentParser
from bisect import bisect_right
from collections import Counter, defaultdict
from datetime import datetime
from math import log, inf
from pathlib import Path
from statistics import mean
import sys
from typing import NamedTuple

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import rebuild as raw

REFS = {'support.csv':'84e5957bd8b1e93a98304e4d983c2cd14b2d91e67bcd716681b8b9c73003672b',
        'controls.csv':'28b371fab4ea4035bb34b8355d1efc6d9d13e1c0d5e31b6a5b2d916503acca12'}


class Point(NamedTuple):
    slot: int
    B: float
    X: float
    Y: float | None


class Option(NamedTuple):
    move: int
    left: float
    right: float
    distance: float
    mark: Point


class Task(NamedTuple):
    line: int
    name: str
    day: str
    f: float
    last: float
    seconds: float
    b: float
    h: float
    codas: list
    offsets: np.ndarray
    times: np.ndarray
    vectors: np.ndarray

    @property
    def duration(self):
        return self.last-self.f

    def edges(self,a):
        return a-31, (a+self.duration)+16

    def clean(self,a):
        l,r = self.edges(a)
        return (l>=0 and r<=self.seconds and (r<=self.f-31 or l>=self.last+16)
                and not any(s<r and t>=l for s,t in self.codas))


def jobs(tables,study):
    for file,h in REFS.items():
        raw.verify(HERE/file,h)
    groups,keys,signals,_ = raw.read(tables,study)
    audit = {(int(r['row_line']),int(r['direction'])):r for r in raw.records(HERE/'support.csv')
             if r['earlier']=='ok'}
    wanted = {j for j,d in audit}
    rng = np.random.default_rng(raw.FIRST)
    previous = None
    for k in keys:
        date = datetime.strptime(k[1][:8],'%Y%m%d').toordinal()
        if previous is None or date-previous>2:
            day = k[1][:8]
        previous = date
        records = groups[k]
        length = float(records[0][1]['seconds'])
        offsets = rng.uniform(0,length,raw.MOVES)
        codas = [(float(r['first']),float(r['last'])) for j,r in records]
        for j,r in records:
            if j not in wanted:
                continue
            task = Task(j,k[1],day,float(r['first']),float(r['last']),length,
                        float(r['bearing']),float(r['height']),codas,offsets,*signals[k])
            targets = measure(task,task.f)
            for x in targets:
                observed = audit.pop((j,x.slot))
                if (day!=observed['encounter'] or abs(x.X-float(observed['X']))>1e-9
                        or (x.Y is None)!=(observed['later']!='ok')
                        or x.Y is not None and abs(x.Y-float(observed['Y']))>1e-9):
                    raise ValueError(('Actual comparison',j,x.slot))
            yield task,targets
    if audit:
        raise ValueError('Unrecovered directions')


def screen(task,g,start):
    left,right = task.times.searchsorted([start,start+15])
    return raw.pace(raw.in_cone(task.times[left:right],task.vectors[left:right],g))


def measure(task,a):
    i,j = task.times.searchsorted([a-15,a])
    result = []
    candidates = raw.directions(task.times[i:j],task.vectors[i:j],a,task.b,task.h)
    for slot,(g,m,_,_) in enumerate(candidates,1):
        old = screen(task,g,a-31)
        if old is None or abs(log(m)-log(old))>.3:
            continue
        new = screen(task,g,(a+task.duration)+1)
        y = log(new)-log(m) if new is not None else None
        result.append(Point(slot,log(m),log(m)-log(old),
                            y if y is not None and abs(y)<=.3 else None))
    return result


def distance(target,x):
    u,v = target.B-x.B, target.X-x.X
    if max(abs(u),abs(v))<=.05:
        return u*u+v*v
    return inf


def nearest(target,options,complete):
    good = [(distance(target,x),x.slot,x) for x in options if not complete or x.Y is not None]
    if good:
        d,_,x = min(good)
        if d!=inf:
            return d,x
    return None


def pack(options,closest):
    order = (lambda q:(q.distance,q.move,q.mark.slot)) if closest else (lambda q:(q.right,q.move))
    kept = []
    for q in sorted(options,key=order):
        if all(q.right<=r.left or r.right<=q.left for r in kept):
            kept.append(q)
            if len(kept)==3:
                break
    return kept


def bounds(options):
    """Smallest and largest mean Y for exactly three disjoint spans."""
    ordered = sorted(options,key=lambda q:q.right)
    ends = [o.right for o in ordered]
    best = [[(0.,0.)]+[(inf,-inf)]*3]
    for i,q in enumerate(ordered):
        h = bisect_right(ends,q.left,0,i)
        values = [(0.,0.)]
        for n in range(1,4):
            lo,hi = best[-1][n]
            a,b = best[h][n-1]
            values.append((min(lo,a+q.mark.Y),max(hi,b+q.mark.Y)))
        best.append(values)
    return tuple(t/3 for t in best[-1][3])


def grouped(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[row[0]].append(row)
    return groups


def counts(rows):
    return (len(rows),len(grouped(rows)),len({r[1] for r in rows}),len({r[2] for r in rows}))


def average(rows,k):
    return mean(mean(v[k] for v in g) for g in grouped(rows).values())


def search(task,targets):
    moments = []
    for j,a in enumerate((task.f+task.offsets)%task.seconds,1):
        a = float(a)
        if not task.clean(a):
            continue
        options = measure(task,a)
        if options:
            moments.append((j,*task.edges(a),options))
    reference = [mean(y) for _,_,_,xs in moments if (y:=[z.Y for z in xs if z.Y is not None])]
    before,complete,limits = [],[],[]
    key = (task.line,task.name,task.day)
    for target in targets:
        def choices(future):
            return [Option(j,l,r,*sel) for j,l,r,xs in moments
                    if (sel:=nearest(target,xs,future))]
        past = pack(choices(False),True)
        if len(past)==3:
            before.append((*key,int(target.Y is not None),
                           mean(q.mark.Y is not None for q in past)))
        if target.Y is None:
            continue
        possible = choices(True)
        primary = pack(possible,True)
        early = pack(possible,False)
        limits.append((*key,target.slot,len(primary),len(early)))
        if len(primary)==3:
            lo,hi = bounds(possible)
            c = mean(q.mark.Y for q in primary)
            if not lo-1e-12<=c<=hi+1e-12:
                raise ValueError('Check dynamic program')
            complete.append((*key,target.Y-c,target.Y-mean(reference),target.Y-hi,target.Y-lo))
    return before, complete if len(complete)==len(limits) else [], limits


def report(before,primary,limits):
    print('counts in directions, starts, files and groups')
    print('all',*counts(limits))
    print('matched with earlier information',*counts(before))
    rates = [average(before,k) for k in (3,4)]
    print('later measurable actual / moved',*(f'{x:.8f}' for x in rates))
    print('nearest first, every direction',*counts(primary))
    omit = [r for r in primary if r[2]!='20190826']
    estimates = [average(primary,3),average(primary,4),average(omit,3)]
    print('Y, matched / clean / matched omitting 20190826',*(f'{x:+.8f}' for x in estimates))
    if (counts(limits)!=(68,53,40,13) or counts(primary)!=(28,22,18,9)
            or counts(before)!=(51,39,29,11)
            or max(abs(a-b) for a,b in zip(rates+estimates,
                    [.76068376,.64387464,.01873241,.02912366,-.00733574],strict=True))>1e-7):
        raise ValueError('Review match failed')
    print('bounds on the same starts',*(f'{average(primary,k):+.8f}' for k in (5,6)))
    print('bounds without 20190826',*(f'{average(omit,k):+.8f}' for k in (5,6)))
    by = grouped(limits)
    allowed = [r for r in limits if all(z[5]==3 for z in by[r[0]])]
    print('earliest finish, every direction',*counts(allowed))
    print('new lines',sorted(set(grouped(allowed))-set(grouped(primary))))
    print('capacity up to three',sorted(Counter(r[5] for r in limits).items()))
    return limits


if __name__=='__main__':
    p = ArgumentParser(description=__doc__)
    p.add_argument('tables',type=Path)
    p.add_argument('study',type=Path)
    p.add_argument('out',type=Path)
    a=p.parse_args()
    data = [search(task,targets) for task,targets in jobs(a.tables,a.study)]
    result = report(*[sum(parts,[]) for parts in zip(*data,strict=True)])
    a.out.write_text('line,slot,closest,earliest\n'+''.join(
        f'{i},{d},{c},{e}\n' for i,_,_,d,c,e in sorted(result)))
