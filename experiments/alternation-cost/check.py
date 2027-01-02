"""Independent interval propagation, plus small complete searches. Python 3.12."""
import csv
import hashlib
import itertools
from decimal import Decimal as D
from collections import defaultdict
from pathlib import Path
import sys

# Work in integer ticks. At scale S the recorders' time unit is 1/S s,
# midpoint time unit 1/(2S) s and lag unit 1/(2S) ms.
S = 10**18


def read(root):
    def load(name, digest):
        f = root / name
        if hashlib.sha256(f.read_bytes()).hexdigest() != digest:
            raise ValueError(name)
        with f.open(encoding='utf-8-sig', newline='') as g:
            it = csv.reader(g)
            return next(it), list(it)
    h, table = load('s.csv', '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    _, pairs = load('pairs.csv', '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')
    buckets = defaultdict(list)
    for src, a, i, b, j, *_ in pairs:
        if src == 'S19A':
            buckets[frozenset((a,b))].append((int(i), int(j)))
    groups = defaultdict(list)
    for pairs in buckets.values():
        all_ids = sum((list(pair) for pair in pairs), [])
        for i, j in pairs:
            if all_ids.count(i) != 1 or all_ids.count(j) != 1:
                continue
            u, v = table[i-2], table[j-2]
            k = tuple(x[h.index(f)] for x in (u,v) for f in ('Tag','REC','Bout'))
            a,b = [D(x[h.index('TsTo')])*S for x in (u,v)]
            assert int(a) == a and int(b) == b
            groups[k].append((int(a+b), 2000*int(b-a), i, j))
    return [sorted(g, key=lambda x: (x[0], x[2:])) for _,g in sorted(groups.items())]


def walk(points, v, e):
    """Propagate two intervals as time passes. Newest path first."""
    states = {(None, None): 0}
    for i,(t,y,*_) in enumerate(points):
        step = v*(t-points[i-1][0]) if i else 0
        assert step >= 0
        def widen(x):
            return (x[0]-step, x[1]+step) if x else None
        new = {}
        for (last, other), k in states.items():
            last,other = widen(last),widen(other)
            for chosen,left,cost in [(other,last,k),(last,other,k+1)]:
                l,h = y-e, y+e
                if chosen:
                    l,h = max(l,chosen[0]), min(h,chosen[1])
                if l <= h:
                    key = ((l,h), left)
                    new[key] = min(cost, new.get(key, cost))
        states = new
    return min(states.values(), default=None)


def possible(pts, e=2*S, v=6):
    """Independent one-path check without constructing pair edges."""
    lo,hi = None,None
    for t,y,*_ in sorted(pts):
        if lo is None:
            lo, hi = y-e, y+e
        else:
            lo, hi = max(y-e, lo-v*(t-prev)), min(y+e, hi+v*(t-prev))
        if lo>hi:
            return False
        prev = t
    return True


def phases(pts):
    return all(possible([p for p in pts[b::2] if p]) for b in (0,1))


def cost_brute(pts,v,e):
    best = None
    for mask in itertools.product((0,1), repeat=len(pts)):
        if all(possible([p for j,p in enumerate(pts) if mask[j]==b], e, v) for b in (0,1)):
            cost = sum(a==b for a,b in zip(mask,mask[1:]))
            best = cost if best is None else min(cost, best)
    return best


def first_true(upper, pred):
    lo,hi = -1,upper
    assert pred(hi)
    while hi > lo+1:
        mid = (hi+lo)//2
        if pred(mid):
            hi=mid
        else:
            lo=mid
    return hi


def report(root):
    rows = read(root)
    print('groups', len(rows), 'rows', sum(map(len, rows)))
    # Every three-level history of length six. Check exact coincidences
    # and near-adjacent times by repeating each time twice.
    count=0
    for values in itertools.product((0,3,8), repeat=6):
        pts=[(i//2,y) for i,y in enumerate(values)]
        for v,e in [(1,1),(2,2)]:
            assert walk(pts,v,e)==cost_brute(pts,v,e)
            count+=1
    print('exhaustive', count)
    print('id one two strict K drop remove mask one_after_drop')
    for n,pts in enumerate(rows,1):
        upper = max(y for t,y,*_ in pts)-min(y for t,y,*_ in pts)
        one=first_true(upper,lambda e:possible(pts,e))
        strict=first_true(one,lambda e:all(possible(pts[j::2],e) for j in (0,1)))
        two=first_true(strict,lambda e:walk(pts,6,e) is not None)
        ks=[walk(pts,v,e*S) for v,e in [(6,2),(6,0),(6,1),(6,4),(6,8),(3,2),(12,2)]]
        drop,rm,mask,only=[],[],[],[]
        if ks[0]!=0:
            for i,(_,_,a,b) in enumerate(pts):
                key=f'{a}/{b}'
                q=pts[:i]+pts[i+1:]
                k=walk(q,6,2*S)
                if k is not None:drop.append(k)
                if phases(q): rm.append(key)
                if phases(pts[:i]+[None]+pts[i+1:]):mask.append(key)
                if possible(q): only.append(key)
        print(n,*(f'{z/(2*S):.6f}' for z in (one,two,strict)),
              ','.join('X' if k is None else str(k) for k in ks),
              min(drop,default='-'),*(','.join(a) or '-' for a in (rm,mask,only)))


if __name__ == '__main__':
    report(Path(sys.argv[1]))
