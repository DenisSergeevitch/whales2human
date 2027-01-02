"""Simultaneous first-to-last fit. Distances and clock corrections in metres."""
import csv
import heapq
from fractions import Fraction as F
from hashlib import sha256
from itertools import accumulate, product
from math import floor, hypot, inf, sqrt
from pathlib import Path
import sys
from scipy.io import loadmat

here = Path(__file__).parent
base = Path(sys.argv[1])
files = [base/'S19A/retagged.csv'] + [base/f'S06/sw15_091{x}prh10.mat' for x in 'ab']
assert [sha256(f.read_bytes()).hexdigest() for f in files] == [
    '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
    'f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e',
    'b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853']
p = [loadmat(f, variable_names=['p'])['p'].ravel() for f in files[1:]]
with files[0].open(encoding='utf-8-sig') as f:
    rows = dict(enumerate(csv.DictReader(f), 2))
with (here/'id-bandnull-jointpath-witness.csv').open() as f:
    # Only the public event keys, never estimated distances or reflected paths.
    keys = [(int(r['first_A']), int(r['A']), int(r['B']))
            for r in csv.DictReader(f) if r['roles'] == 'listed']
assert len(set(keys)) == len(keys) == 21
tol = F(3, 2)


def clicks(i):
    row = rows[i]
    assert int(row['nClicks']) == 5
    return list(accumulate([F(row['TsTo'])] + [F(row[f'ICI{k}']) for k in range(1,5)]))


def observations(i, j, reverse):
    owner = int(F(rows[j]['Focal'])) ^ reverse
    s = 1 - 2*owner
    data = []
    for t, u in zip(clicks(i), clicks(j)):
        z = [max(0,F(float(v[floor(10*x)]))) for x,v in zip((t,u),p)]
        data.append((s*1500*(u-t+2000), abs(z[0]-z[1]), 2*z[owner]))
    return s, data


def allowed(s, data, reflect):
    # y = -s * clock correction. Slant length must fall in [y+a,y+b].
    bounds = [(v+reflect*h-tol, v+reflect*h+tol, d) for v,d,h in data]
    lo, hi = max(d-b for _,b,d in bounds), inf
    for (a,_,d),(_,b,e) in product(bounds,repeat=2):
        # If y+a <= 0 the lower constraint is automatic. Otherwise
        # (y+a)^2-d^2 <= (y+b)^2-e^2, linear after cancellation.
        slope, rhs = 2*(a-b), b*b-a*a+d*d-e*e
        if slope > 0:
            hi = min(hi, max(-a, rhs/slope))
        elif slope < 0:
            if lo > -a:
                lo = max(lo, rhs/slope)
            else:
                assert slope*(-a) <= rhs
        elif rhs < 0:
            hi = min(hi, -a)
    if lo > hi:
        return None
    return (lo,hi) if s == -1 else (-hi,-lo)


def verify(s, data, r, offset):
    h2 = max([0]+[max(0,v+r*h-s*offset-tol)**2-d*d for v,d,h in data])
    assert all(h2+d*d <= (v+r*h-s*offset+tol)**2 for v,d,h in data)
    assert max(abs(hypot(sqrt(h2),float(d))-float(v+r*h-s*offset))
               for v,d,h in data) <= 1.500000001



def span_bounds(events, options, domain):
    # Bound horizontal distance from each click, then intersect within
    # each path. Allow a different offset anywhere in the cell for
    # each click in the lower bound. Point cells restore one offset.
    groups = []
    for (s,data), opts in zip(events,options):
        groups.append([(float(x[0]), float(x[1]), s,
                        [(float(v+r*h),float(d)) for v,d,h in data])
                       for r,x in opts if x])

    def cover(l, u):
        sets = []
        for group in groups:
            intervals = []
            for x,y,s,ticks in group:
                a,b = max(x,l),min(y,u)
                if a>b:
                    continue
                low,high = sorted((-s*a,-s*b))
                mn = max(max(0,v+low-1.5)**2-d*d for v,d in ticks)
                mx = min((v+high+1.5)**2-d*d for v,d in ticks)
                assert mx >= max(0,mn)-1e-6
                intervals.append((sqrt(max(0,mn)),sqrt(max(0,mx))))
            if not intervals:
                return inf
            sets.append(intervals)
        # Some chosen interval must set the right edge at its start.
        best = inf
        for edge in {a for xs in sets for a,b in xs}:
            left = min(max((b for a,b in xs if a<=edge),default=-inf) for xs in sets)
            best = min(best,max(0,edge-left))
        return best

    queue = [(0.,float(domain[0]),float(domain[1]))]
    upper = inf
    while queue[0][0] < upper-.002:
        _,a,b = heapq.heappop(queue)
        m = (a+b)/2
        assert a<m<b
        candidate = cover(m,m)
        if candidate < upper:
            upper, chosen = candidate,m
        for l,u in ((a,m),(m,b)):
            heapq.heappush(queue,(cover(l,u),l,u))
    # Reconstruct a point solution at the best offset and recheck all
    # five marks with the unsquared travel-time equation.
    ranges = []
    for group in groups:
        parts = []
        for x,y,s,ticks in group:
            if x <= chosen <= y:
                lo = max(max(0,v-s*chosen-1.5)**2-d*d for v,d in ticks)
                hi = min((v-s*chosen+1.5)**2-d*d for v,d in ticks)
                parts.append((sqrt(max(0,lo)),sqrt(max(0,hi)),s,ticks))
        ranges.append(parts)
    for edge in sorted({b for xs in ranges for a,b,_,_ in xs}):
        picked = []
        for xs in ranges:
            feasible = [(max(a,edge),s,ticks) for a,b,s,ticks in xs
                        if b>=edge and a<=edge+upper+1e-8]
            if not feasible:
                break
            picked.append(feasible[0])
        if len(picked)==len(events):
            assert all(abs(hypot(H,d)-v+s*chosen)<=1.50000001
                       for H,s,ticks in picked for v,d in ticks)
            assert max(x[0] for x in picked)-min(x[0] for x in picked)<=upper+1e-8
            return max(0,queue[0][0]-1e-6),upper+1e-6
    raise AssertionError('No verified upper witness')


out = []
for run in sorted(set(k[0] for k in keys)):
    for reverse in (0,1):
        events = [observations(i,j,reverse) for a,i,j in keys if a==run]
        options = [[(r,allowed(s,data,r)) for r in (0,1)] for s,data in events]
        passes = 0
        domain = [inf,-inf]
        for pattern in product(*options):
            if any(not x for r,x in pattern):
                continue
            left = max(x[0] for r,x in pattern)
            right = min(x[1] for r,x in pattern)
            if left <= right:
                passes += 1
                domain = [min(domain[0],left), max(domain[1],right)]
                for (s,data),(r,_) in zip(events,pattern):
                    verify(s,data,r,(left+right)/2)
        failed = [i for (_,i,j),opts in zip([k for k in keys if k[0]==run],options)
                  if not any(x for _,x in opts)]
        out.append([run,'reversed' if reverse else 'listed',len(events),
                    2**len(events),passes,len(failed),' '.join(map(str,failed)),
                    *span_bounds(events, options, domain)])
with (here/'id-jointpath-all.csv').open('w',newline='') as f:
    writer = csv.writer(f,lineterminator='\n')
    writer.writerow('first_A roles events patterns passing isolated_failures failed_A span_lo_m span_hi_m'.split())
    writer.writerows(out)
