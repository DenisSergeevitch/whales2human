"""T-4666. Pack control spans at arbitrary binary64 starts on the recorder clock."""
from argparse import ArgumentParser
from bisect import bisect_right
from collections import Counter, defaultdict
import csv
from math import log
from pathlib import Path
import struct
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from history import jobs, raw, nearest, measure, screen


def code(t):
    """Positive finite binary64 values in increasing order."""
    return struct.unpack('>q',struct.pack('>d',t))[0]


def time_at(index):
    return struct.unpack('>d',struct.pack('>q',index))[0]


def switch(lo,hi,truth):
    """First true index for a monotone predicate on [lo,hi), or hi."""
    if lo==hi or truth(time_at(lo)):
        return lo
    if not truth(time_at(hi-1)):
        return hi
    while lo<hi:
        mid = (lo+hi)//2
        if truth(time_at(mid)):
            hi = mid
        else:
            lo = mid+1
    return lo


def switches(lo,hi,targets,edge,inclusive=False):
    """Invert edge(a) > each threshold. Use >= for inclusive lower bounds."""
    a = np.full(len(targets),lo,dtype=np.int64)
    b = np.full_like(a,hi)
    cmp = np.greater_equal if inclusive else np.greater
    # Midpoint via difference, avoiding integer overflow.
    for _ in range((hi-lo).bit_length()):
        mid = a + ((b-a)>>1)
        high = cmp(edge(mid.view(np.float64)),targets)
        b[high] = mid[high]
        up = (~high) & (a<b)
        a[up] = mid[up]+1
    if np.any(a!=b):
        raise ArithmeticError('Incomplete binary search')
    return a


def boundaries(task):
    """All changes of window membership, file coverage and coda overlap."""
    lo,hi = code(31.),code(task.seconds)
    t,d = task.times,task.duration
    right = lambda a:(a+d)+16
    left = lambda a:a-31
    starts,ends = zip(*task.codas)
    clear = np.unique(np.concatenate((
        np.array([lo,hi],np.int64),
        switches(lo,hi,[task.seconds,task.f-31,*starts],right),
        switches(lo,hi,ends,left),
        switches(lo,hi,[task.last+16],left,True))))
    middle = np.unique(np.concatenate((clear,
        switches(lo,hi,t,lambda a:a-15),
        switches(lo,hi,t,lambda a:a))))
    outside = np.unique(np.concatenate((
        switches(lo,hi,t,left),
        switches(lo,hi,t,lambda a:(a-31)+15),
        switches(lo,hi,t,lambda a:(a+d)+1),
        switches(lo,hi,t,lambda a:((a+d)+1)+15))))
    return clear.tolist(),middle.tolist(),outside.tolist()


def centres(t,v,caller,bearing,lo,hi):
    """The density order is fixed by B membership. Time gates can still switch."""
    if len(t)<9:
        return
    near = v @ v.T > raw.INNER
    counts = near.sum(axis=1)
    while counts.max()>=9:
        j = counts.argmax()
        g = np.median(v[near[j]],axis=0)
        g = g/np.linalg.norm(g)
        counts[v @ g > raw.OUTER] = 0
        counts[j] = 0
        az = np.rad2deg(np.arctan2(g[1],g[0]))
        if (abs(np.rad2deg(np.arcsin(g[2])))>=70 or g @ caller>raw.SEPARATION
                or abs((az-bearing+180)%360-180)<15-1e-6):
            continue
        q = raw.in_cone(t,v,g)
        m = raw.pace(q)
        if m is None or np.diff(q).max()>=max(4.,3*m):
            continue
        start = switch(lo,hi,lambda a:q[0]-a+15<max(4.,3*m))
        stop = switch(lo,hi,lambda a:a-q[-1]>2*m)
        if start<stop:
            yield start,stop,g,az,log(m)


def active(candidates,i):
    """Apply the azimuth exclusion to the rays accepted at this time, in order."""
    kept = []
    for start,stop,g,az,b in candidates:
        if start<=i<stop and all(abs((az-v+180)%360-180)>=15-1e-6 for v in kept):
            kept.append(az)
            yield g,b


def accept(task,goals,axes,a):
    """Directions qualifying before, and also after, requiring the later readout."""
    before,full = set(),set()
    for g,b in axes:
        near = [x for x in goals if abs(b-x.B)<=.05]
        if not near:
            continue
        old = screen(task,g,a-31)
        if old is None or abs(b-log(old))>.3:
            continue
        slots = {x.slot for x in near if abs(b-log(old)-x.X)<=.05}
        if slots:
            before.update(slots)
            new = screen(task,g,(a+task.duration)+1)
            if new is not None and abs(log(new)-b)<=.3:
                full.update(slots)
    return before,full


def take(task,kept,lo,hi):
    """Take up to three earliest disjoint positions from a feasible interval."""
    while len(kept)<3 and lo<hi:
        if kept:
            finish = task.edges(kept[-1])[1]
            lo = switch(lo,hi,lambda a:a-31>=finish)
        if lo==hi:
            break
        kept.append(time_at(lo))


def verify(task,target,slots,mode):
    if len(slots)>3:
        raise ValueError('Too many controls')
    previous = -1.
    for a in slots:
        if not task.clean(a) or task.edges(a)[0]<previous:
            raise ValueError('Control not disjoint')
        if mode!='clear' and not nearest(target,measure(task,a),mode=='full'):
            raise ValueError(('Unusable witness',task.line,target.slot,mode,a.hex()))
        previous = task.edges(a)[1]


def sweep(task,goals):
    clear,middle,outer = boundaries(task)
    caller = raw.arrows(task.b,task.h)
    free = []
    for lo,hi in zip(clear,clear[1:]):
        if task.clean(time_at(lo)):
            take(task,free,lo,hi)
    verify(task,None,free,'clear')
    found = {x.slot:{'past':[],'full':[]} for x in goals}
    for lo,hi in zip(middle,middle[1:]):
        needed = [x for x in goals if any(len(s)<3 for s in found[x.slot].values())]
        if not needed:
            break
        a = time_at(lo)
        if not task.clean(a):
            continue
        i,j = task.times.searchsorted([a-15,a])
        rays = list(centres(task.times[i:j],task.vectors[i:j],caller,task.b,lo,hi))
        if not rays or not any(abs(b-x.B)<=.05 for _,_,_,_,b in rays for x in needed):
            continue
        points = {lo,hi,*outer[bisect_right(outer,lo):bisect_right(outer,hi-1)]}
        points.update(j for start,stop,*_ in rays for j in (start,stop))
        points = sorted(points)
        for x,y in zip(points,points[1:]):
            earlier,later = accept(task,needed,active(rays,x),time_at(x))
            for s in earlier:
                take(task,found[s]['past'],x,y)
            for s in later:
                take(task,found[s]['full'],x,y)
    for goal in goals:
        choice = found[goal.slot]
        choice['clear'] = free
        for mode,starts in choice.items():
            verify(task,goal,starts,mode)
        if not len(choice['full'])<=len(choice['past'])<=len(free):
            raise ValueError('Check nested feasibility')
    return found

MODES = ('full','past','clear')


def summary(file):
    data = raw.records(file)
    sites = {int(r['line']):r['file_number'] for r in data}
    days = {int(r['line']):r['group'] for r in data}
    grid = {(r['line'],r['slot']):r for r in raw.records(file.with_name('grid.csv'))}
    if len(grid)!=68 or len(data)!=68 or len(sites)!=53 or len(days)!=53:
        raise ValueError('Incomplete support')
    sets = defaultdict(dict)
    for row in data:
        key = row['line'],row['slot']
        sample = grid.pop(key)
        count = lambda k:len(row[k].split())
        if not (int(sample['earliest'])<=count('full')<=count('past')<=count('clear')<=3):
            raise ValueError(('Capacity',key))
        sets[int(key[0])][key[1]] = [int(sample['earliest']),*(count(k) for k in MODES)]
    if grid:
        raise ValueError('Grid roster')
    base = set()
    print('mode, capacities 0 to 3, starts, recordings, groups, extra lines vs grid')
    for i,k in enumerate(('grid',*MODES)):
        n = Counter(row[i] for d in sets.values() for row in d.values())
        lines = {j for j,d in sets.items() if all(u[i]==3 for u in d.values())}
        if i==0:
            base = lines
        found = {days[j] for j in lines}
        print(k,[n[j] for j in range(4)],len(lines),len({sites[j] for j in lines}),
              len(found),sorted(lines-base))
        if k=='full':
            print('minimum 27 on eight groups reached', len(lines)>=27 and len(found)>=8)
            print('by group',sorted(Counter(days[j] for j in lines).items()))


def run(tables,study,path):
    seen = {}
    with path.open('w',newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(['line','slot','file_number','group',*MODES])
        for task,targets in jobs(tables,study):
            goals = [x for x in targets if x.Y is not None]
            if not goals:
                continue
            found = sweep(task,goals)
            rec = seen.setdefault(task.name,len(seen)+1)
            for j,choices in sorted(found.items()):
                w.writerow([task.line,j,rec,task.day,
                            *(' '.join(t.hex() for t in choices[k]) for k in MODES)])
            f.flush()
            print('checked inventory line',task.line,file=sys.stderr,flush=True)
    summary(path)


if __name__=='__main__':
    p = ArgumentParser(description=__doc__)
    p.add_argument('tables',type=Path)
    p.add_argument('study',type=Path)
    p.add_argument('output',type=Path,help='new CSV in the same directory as grid.csv')
    args = p.parse_args()
    run(args.tables,args.study,args.output)
