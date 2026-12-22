"""Sharp near/far bounds from one common set of real-valued onset times."""
from bisect import bisect_left, bisect_right
from collections import defaultdict
from fractions import Fraction as F
from itertools import chain
from math import lcm
from pathlib import Path
from random import Random
import json
import runpy
import sys


def solve(points,windows,direction):
    # Points are strictly increasing. Windows are ordered by both endpoints.
    # A virtual point 0 precedes the available points, indexed from 1.
    # Require every window with no near alternative. Last point is virtual.
    n = len(points)
    begins,ends = [[] for _ in range(n+2)],[[] for _ in range(n+2)]
    removed = [[] for _ in range(n+2)]
    for lo,hi,weight,need in windows:
        left = bisect_right(points,lo)+1
        right = bisect_right(points,hi)
        if left<=right:
            begins[left].append((left,direction*weight))
            removed[right+1].append((left,direction*weight))
            if need:
                ends[right+1].append(left)
        else:
            assert not need
    # Active weights indexed by leftmost possible point.
    # best[i] optimizes the score through point i when i is chosen last.
    best,parent = [0],[-1]
    cost = [0]*(n+2)
    floor = 0
    for j in range(1,n+2):
        # No mandatory interval ending before j may start after
        # the previous selected point. Earlier gaps were already checked.
        floor = max([floor]+ends[j])
        for k,w in removed[j]:
            cost[k]-=w
        for k,w in begins[j]:
            cost[k]+=w
        # For predecessor i only active windows beginning after i are new.
        # This includes windows beginning exactly at j, even with a loss.
        val = best[j-1]+cost[j]
        previous = j-1
        extra = 0
        for i in range(j-1,floor-1,-1):
            extra+=cost[i+1]
            if best[i]+extra>val:
                previous,val = i,best[i]+extra
        best.append(val)
        parent.append(previous)
    selected = []
    i = parent[-1]
    while i:
        selected.append(points[i-1])
        i = parent[i]
    return direction*best[-1],selected[::-1]


def contains(xs,lo,hi):
    return bisect_right(xs,lo)<bisect_right(xs,hi)


def feasible(earlier,a,b,s):
    # Double all times. Every endpoint is even. Each open cell, if needed,
    # can be represented exactly by an odd integer after its left endpoint.
    assert s%2==0
    aa = [2*x for x in a]
    bb = [2*x for x in b]
    def near(x):
        return bisect_left(bb,x-s)<bisect_right(bb,x+s)
    scale = lcm(*(w.denominator for w in earlier.values()))
    windows = [(2*t+s,2*t+2*s,int(w*scale)) for t,w in sorted(earlier.items())]
    positive = [(l,h,w) for l,h,w in windows if contains(aa,l,h)]
    if not positive:
        return (F(0),)*5
    # A candidate belongs to a negative interval iff its latest strictly
    # preceding negative left endpoint has right endpoint at least x.
    neg = [l for l,h,w in windows if not contains(aa,l,h)]
    pos = [l for l,h,w in positive]
    def covers(left,x):
        j = bisect_left(left,x)-1
        return j>=0 and x<=left[j]+s
    ends = sorted({u for l,h,w in windows for u in (l,h)} |
                  {u for v in bb for u in (v-s,v+s)})
    close,far = [],[]
    for x in chain.from_iterable((t,t+1) for t in ends):
        if not covers(neg,x) and covers(pos,x):
            (close if near(x) else far).append(x)
    required = [(l,h,w,not contains(close,l,h)) for l,h,w in positive]
    # Negative windows constrain placements even before imposing
    # compatibility among the positive windows.
    relaxed_low = relaxed_high = 0
    for l,h,w,need in required:
        can = not need
        forced = not contains(far,l,h)
        assert not forced or can
        relaxed_low+=min(w*can,w*forced)
        relaxed_high+=max(w*can,w*forced)
    def check(f):
        for l,h,w in windows:
            assert (contains(close,l,h) or contains(f,l,h))==contains(aa,l,h)
        return sum(w for l,h,w in positive if not contains(f,l,h))
    nominal = check([x for x in aa if not near(x)])
    total = sum(w for l,h,w in positive)
    found = []
    for side in (1,-1):
        value,tape = solve(far,required,side)
        assert value==total-check(tape)
        found.append(total-value)
    assert relaxed_low<=found[0]<=nominal<=found[1]<=relaxed_high
    return tuple(F(x,scale) for x in (*found,nominal,relaxed_low,relaxed_high))


def compute(root,may,guard,extra=None):
    m = runpy.run_path(str(Path(__file__).with_name("mirror_continuous.py")))
    s,streams,groups,days = m["source"](root,may,extra)
    result = defaultdict(lambda:[F(0)]*6)
    for k,spans in groups.items():
        w = m["weights"](spans,s,guard)
        if not w:
            continue
        by = defaultdict(dict)
        for (sheet,t),(o,e) in w.items():
            by[sheet][t] = o-e
        for sheet,times in by.items():
            a,b = streams[sheet]
            d = sum(v for t,v in times.items() if contains(a,t+s//2,t+s))
            lo,hi,actual,p,q = feasible(times,a,b,s)
            for key in ["all",days[k],k]+(["omission"] if k!=("sw140b" if may else "sw061b") else []):
                result[key] = [x+y for x,y in zip(result[key],(lo,hi,actual,d,p,q))]
    for key,(lo,hi,actual,d,p,q) in sorted(result.items()):
        yield dict(key=key,may=may,guard=guard,actual=float(actual),total=float(d),
                   relaxed=[float(p),float(q)],near=[float(lo),float(hi)],far=[float(d-hi),float(d-lo)])


def test():
    # Exhaust all tapes on the half-tick lattice for short integer fixtures.
    # It includes the endpoints and representatives of all possible open cells.
    # Two positive windows. The second cannot be far without
    # making the first far. Units are eighths of a second.
    pair = {0:F(1,2),2:F(-1,2)}
    assert feasible(pair,[8],[0,11],8)==(F(-1,2),0,0,F(-1,2),F(1,2))
    rand = Random(865)
    for _ in range(200):
        a,b = (sorted(rand.sample(range(7),rand.randrange(6))) for _ in range(2))
        t = {i:F(rand.randrange(-6,7),7) for i in range(3)}
        s = 4
        low,high,actual,_,_ = feasible(t,a,b,s)
        possible = []
        for mask in range(1<<8):
            marks = [5+j for j in range(8) if mask>>j&1]
            flags = [any(2*i+4<x<=2*i+8 for x in marks) for i in t]
            if flags!=[any(i+2<x<=i+4 for x in a) for i in t]:
                continue
            possible.append(sum(w for i,w in t.items() if flags[i] and
                                all(any(abs(x-2*v)<=4 for v in b if v>i)
                                    for x in marks if 2*i+4<x<=2*i+8)))
        assert min(possible)==low<=actual<=high==max(possible)
    print("Sharp bounds agree with full enumeration on 200 examples")


if __name__=="__main__":
    if not __debug__ or len(sys.argv) not in (2,3):
        raise SystemExit("Require assertions and DATA or --test")
    if len(sys.argv)==3:
        root,extra = map(Path,sys.argv[1:])
        m = runpy.run_path(str(Path(__file__).with_name("mirror_continuous.py")))
        for guard in (False,True):
            check = m["collect"](root,True,guard,extra)
            for record in compute(root,True,guard,extra):
                item = check[record["key"]]
                record.update(views=30,events=item["events"],late=item["bands"][5],
                              local=item["bounds"])
                print(json.dumps(record,allow_nan=False),flush=True)
    elif sys.argv[1]=="--test":
        test()
    else:
        for may in (True,False):
            for guard in (False,True):
                for record in compute(Path(sys.argv[1]),may,guard):
                    print(json.dumps(record,allow_nan=False),flush=True)
