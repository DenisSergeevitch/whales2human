"""Recount via exact interval sums and signed cycles, without graph relaxation."""
from bisect import bisect_right
from collections import defaultdict
from decimal import Decimal as D, getcontext
from fractions import Fraction as F
from itertools import product
from math import inf
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score

getcontext().prec = 60


def reconstruct():
    # Share only the pinned file reader. Sort by reference seconds and
    # difference the two delays directly in decimal milliseconds.
    out = {}
    for prefix in ("", "zero-"):
        groups, arrays = defaultdict(list), defaultdict(list)
        def key(row):
            return tuple(row[field] for field in "wave date file seg_start ref".split())
        for r in score.rows(prefix+"buoys"):
            arrays[key(r)].append(r)
        for line, r in enumerate(score.rows(prefix+"clicks"),2):
            if r["is_3of4"] == "0" and all(r[f"tau_{s}_ms"] for s in "ABCD"):
                assert D(r[f"tau_{r['ref']}_ms"]) == 0
                groups[key(r)].append((D(r["t_rel_s"]), line, r))
        for k in arrays.keys() & groups.keys():
            records = sorted(groups[k])
            starts = [t for t,_,_ in records]
            for t,i,r in records:
                a = bisect_right(starts, t)
                b = bisect_right(starts, t + D(".040"))
                pos = min(arrays[k],key=lambda u:abs(t-D(u["t0_rel"])))
                for end,j,q in records[a:b]:
                    delays = {}
                    for s in "ABCD":
                        field = f"tau_{s}_ms"
                        ms = (end - t)*1000 + D(q[field])-D(r[field])
                        delays[s] = F(ms)/1000
                    xyz = {s:(F(pos[s+"_x"]),F(pos[s+"_y"]),abs(F(pos[s+"_z"])))
                           for s in "ABCD"}
                    out[prefix or "ordinary",i,j] = delays,xyz
    return out


def line_count(windows):
    """Solve the one-dimensional problem for up to four positive distances."""
    needed = [(lo,hi) for lo,hi in windows if lo > 0]
    if not needed:
        return 1
    if max(x for x,_ in needed) <= min(y for _,y in needed):
        return 2
    # Every positive distance is one step p, one step q, or p+q.
    for labels in product(range(3),repeat=len(needed)):
        left, right = [0]*3, [inf]*3
        for (lo,hi),j in zip(needed,labels):
            left[j], right[j] = max(left[j],lo), min(right[j],hi)
        if all(l<=h for l,h in zip(left,right)):
            if left[0]+left[1] <= right[2] and right[0]+right[1] >= left[2]:
                return 3
    if len(needed)<4:
        return 4
    # A graph on four vertices with four edges must have a cycle.
    # Parallel edges make a two-cycle. A zero signed sum constructs one.
    for signs in product((-1,0,1), repeat=4):
        if 1 in signs and -1 in signs:
            low = sum(a if s==1 else -b for (a,b),s in zip(needed,signs) if s)
            high = sum(b if s==1 else -a for (a,b),s in zip(needed,signs) if s)
            if low <= 0 <= high:
                return 4
    return 5


def decimal(q):
    return D(q.numerator)/D(q.denominator)


def one(gaps, positions, error, radius):
    # Independently recompute slopes and all inequalities in decimal arithmetic.
    a,b,cap = {},{},{}
    floor, ceiling = D(0),D("Infinity")
    for i,g in gaps.items():
        z = decimal(positions[i][2])
        u = (decimal(abs(g))+2*decimal(error))*D("1.4691e3")
        l = max(0,(decimal(abs(g))-2*decimal(error))*D("1.4691e3"))
        floor = max(floor,l/2)
        a[i] = ((4*(z+radius)**2-l*l).sqrt()/l) if l else D("Infinity")
        b[i] = max(D(0),4*max(0,z-radius)**2-u*u).sqrt()/u
        cap[i] = u/2
    for i,j in product(gaps,repeat=2):
        if i == j:
            continue
        x,y,_ = positions[i]
        v,w,_ = positions[j]
        d = decimal((x-v)**2+(y-w)**2).sqrt()
        if a[i]+a[j]:
            floor = max(floor,(d-2*radius)/(a[i]+a[j]))
        elif d > 2*radius:
            return False
        if b[j]>a[i]:
            ceiling = min(ceiling,(d+2*radius+b[j]*cap[j])/(b[j]-a[i]))
    return floor <= ceiling


def alternative(gaps, pos, error=F(1,1000), radius=0, speed=10):
    limits = []
    for i,g in gaps.items():
        ray = F(20,14691)*(pos[i][2]+radius) + 2*error
        beta = F(speed*10,14691)
        limits.append(((abs(g)-ray)/(1+beta), (abs(g)+ray)/(1-beta)))
    m = line_count(limits)
    return 2 if m==1 and not one(gaps,pos,error,radius) else m


def run():
    alt = reconstruct()
    pairs,_,_ = score.inputs()
    assert len(alt) == len(pairs) == 336
    n = 0
    for p in pairs:
        g,xyz = alt[p.group[0],*p.lines]
        assert g == p.gaps and xyz == p.positions
        for opt in score.SETTINGS.values():
            m, limits, times, _ = score.count(g,xyz,**opt)
            assert m == alternative(g,xyz,**opt)
            assert all(any(lo <= t-s <= hi for t in times for s in times)
                       for lo,hi in limits.values())
            n += 1
        for skip in g:
            subset = {k:v for k,v in g.items() if k!=skip}
            assert score.count(subset,xyz)[0] == alternative(subset,xyz)
            n += 1
    print("matching cases",len(alt),"matched bounds",n)


if __name__ == "__main__":
    run()
