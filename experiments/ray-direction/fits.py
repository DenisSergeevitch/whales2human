"""Construct, round and verify additional one-source fits. No input rows printed."""
from collections import Counter
from itertools import permutations, product
from pathlib import Path
import sys
import numpy as np
from scipy.optimize import least_squares

from evaluate import load
from direction import direction, norm2

SPEED = 1469.1
C, V, MM = 14691, 100, 10000
CODES = list(permutations(range(4), 2))


def ordered(case):
    _, marks, xyz, _, _ = case
    return [entry for i, times in enumerate(marks)
            for entry in sorted(zip(times, (xyz[i], xyz[4+i])), key=lambda a:a[0])]


def station_options(i, pair, w, h, start, end):
    ans = {}
    for codes in CODES:
        paths = {}
        for time, code in zip(sorted(pair), codes):
            lo, hi = time*C-w, time*C+w
            if code >= 2:
                lo -= (C+V)*end
                hi += V*end-C*start
            if code%2 in paths:
                a, b = paths[code%2]
                lo, hi = max(lo,a), min(hi,b)
            paths[code%2] = lo, hi
        if len(paths) == 2:
            l, u = paths[0]
            m, n = paths[1]
            paths = {0:(max(l,m-2*h),min(u,n)), 1:(max(m,l),min(n,u+2*h))}
        if all(l <= u for l,u in paths.values()):
            key = tuple((2*i+j,*paths[j]) for j in sorted(paths))
            ans.setdefault(key, []).append(codes)
    return ans


def assignments(clocks, case):
    _, marks, _, nom, motion = case
    w = [(2001+d)*MM+1001*C for d in motion]
    test = clocks.Test(nom)
    h = [test.rays[2*i][2] for i in range(4)]
    span = max(map(max,marks))-min(map(min,marks))
    lo, hi = 0, C*span+test.farthest+2*max(w)
    for i, (a,b) in enumerate(marks):
        g, size = abs(b-a)*C, 2*(h[i]+w[i])
        if g > size:
            lo, hi = max(lo,g-size), min(hi,g+size)
    p, stop = lo//(C+V), -(-hi//(C-V))
    old, passed, seen = 0, 0, set()
    while p <= stop:
        q = min(stop,(p//1000+1)*1000)
        opts = [station_options(i, marks[i], w[i], h[i], p, q) for i in range(4)]
        for group in product(*(sorted(d) for d in opts)):
            if not test.joint(group):
                continue
            old += 1
            if direction(test.rays,group):
                passed += 1
                for item in product(*(d[g] for d,g in zip(opts,group))):
                    codes = sum(item, ())
                    if codes not in seen:
                        seen.add(codes)
                        yield codes, max(0.002, SPEED*(p+q)/2e6)
                        if len(seen) == 32:
                            return
            if passed == 64 or old == 1000:
                return
        if q == stop:
            return
        p = q


def starts(points, delays, index, spacing):
    l = delays-index*spacing
    pivot = np.argmin(l)
    d, a = points-points[pivot], l-l[pivot]
    mat = 2*np.column_stack((d,a))
    rhs = np.sum(d*d,axis=1)-a*a
    q = points[pivot]+np.linalg.lstsq(mat,rhs,rcond=None)[0][:3]
    q[2] = np.clip(q[2],1,10000)
    for source in (q, np.array([*np.mean(points[:,:2],axis=0), 500.])):
        time = np.mean(l-np.linalg.norm(source-points,axis=1))
        yield np.array([*source,time,spacing])


def optimize(start, points, signs, delays, index, stage):
    """Metres. Piecewise linear penalties, analytic Jacobian where smooth."""
    size = (0,5,5,17,20)[stage]
    initial = np.zeros(size)
    initial[:len(start)] = start
    low = np.full(size, -np.inf)
    low[2], low[4] = 0, 0.0015
    count = 8+12*(stage>=3)+2*(stage>=4)

    def evaluate(x, derivative):
        out = np.zeros(count)
        J = np.zeros((count,size))
        diff = x[:3]-points
        if stage >= 3:
            delta = x[5:17].reshape(4,3)
            diff -= np.repeat(delta,2,axis=0)*signs
        if stage >= 4:
            diff += index[:,None]*x[17:20]
        r = np.linalg.norm(diff,axis=1)
        u = diff/np.maximum(r[:,None],1e-12)
        raw = r+x[3]+x[4]*index-delays
        J[:8,:3], J[:8,3], J[:8,4] = u, 1, index
        if stage >= 3:
            for i,shift in enumerate(delta):
                k = slice(5+3*i,8+3*i)
                pair = slice(2*i,2*i+2)
                J[pair,k] = -u[pair]*signs[pair]
                length = np.linalg.norm(shift)
                if length > 1.995:
                    out[8+i] = length-1.995
                    J[8+i,k] = shift/length
                for j in (2*i,2*i+1):
                    depth = points[j,2]*signs[j,2]+shift[2]
                    if depth < 0.005:
                        out[12+j], J[12+j,7+3*i] = 0.005-depth, -1
        if stage >= 4:
            d = x[17:20]
            norm = np.linalg.norm(d)
            if x[2]+d[2] < 0.005:
                out[20], J[20,2], J[20,19] = 0.005-x[2]-d[2], -1, -1
            if norm > 9.95*x[4]/SPEED:
                out[21] = norm-9.95*x[4]/SPEED
                J[21,17:20], J[21,4] = d/norm, -9.95/SPEED
        out[:8] = raw
        if stage > 1:
            out[:8] = np.sign(raw)*np.maximum(0,np.abs(raw)-1.44)
            J[:8][np.abs(raw)<=1.44] = 0
        return J if derivative else out

    return least_squares(lambda x:evaluate(x,False), initial,
                         jac=lambda x:evaluate(x,True), bounds=(low,np.inf),
                         method='trf', x_scale=1, max_nfev=120).x



def quantize(x, minimum):
    mm = lambda v: tuple(round(1000*float(a)) for a in v)
    position = mm(x[:3])
    shifts = [mm(x[5+3*i:8+3*i]) for i in range(4)] if len(x)>=17 else [(0,0,0)]*4
    moved = mm(x[17:20]) if len(x)==20 else (0,0,0)
    emissions = tuple(minimum+round(1e6*float(t)/SPEED) for t in (x[3],x[3]+x[4]))
    return position, shifts, moved, emissions


def accept(entries, codes, fit):
    position, shifts, moved, emissions = fit
    dt = emissions[1]-emissions[0]
    if dt <= 0 or norm2(moved)*10**6 > 100*dt*dt:
        return False
    if min(position[2], position[2]+moved[2]) < 0:
        return False
    if any(norm2(shift) > 2000**2 for shift in shifts):
        return False
    if len(codes) != 8 or any(tuple(codes[i:i+2]) not in CODES for i in range(0,8,2)):
        return False
    for i, ((stamp, receiver), code) in enumerate(zip(entries, codes, strict=True)):
        k, mirror = divmod(code,2)
        point = [a+b for a,b in zip(receiver,shifts[i//2])]
        if point[2] <= 0:
            return False
        if mirror:
            point[2] *= -1
        travel = stamp-emissions[k]
        length = MM**2*norm2(a+k*b-q for a,b,q in zip(position,moved,point))
        if travel < -1000 or not (C*max(0,travel-1000))**2 <= length <= (C*(travel+1000))**2:
            return False
    return True


def recheck(case, codes, fit):
    """Independent decimal time prediction in seconds, original row order."""
    from decimal import Decimal as D, localcontext
    _, marks, xyz, _, _ = case
    p, shifts, moved, (first, second) = fit
    with localcontext() as ctx:
        ctx.prec = 70
        def length(a):
            return sum(D(x)**2 for x in a).sqrt()/1000
        assert first < second and length(moved) <= D(second-first)/100000
        for station, (a,b) in enumerate(marks):
            pair = codes[2*station:2*station+2]
            if b < a:
                pair = pair[::-1]
            assert len(set(pair)) == 2 and length(shifts[station]) <= 2
            for row, code in enumerate(pair):
                point = [m+n for m,n in zip(xyz[station+4*row], shifts[station])]
                assert point[2] > 0
                source = [x+(y if code >= 2 else 0) for x,y in zip(p,moved)]
                assert source[2] >= 0
                if code in (1,3):
                    source[2] = -source[2]  # Reflect the source this time.
                travel = length(x-y for x,y in zip(point,source))/D('1469.1')
                stamp = (a,b)[row]
                time = first if code < 2 else second
                assert abs(travel-D(stamp-time)/10**6) <= D('0.001')


def search(clocks, case):
    entries = ordered(case)
    minimum = min(t for t,_ in entries)
    delays = np.array([t-minimum for t,_ in entries])*1e-6*SPEED
    stations = np.array([p for _,p in entries])/1000.
    for codes, spacing in assignments(clocks,case):
        index = np.array([code//2 for code in codes])
        signs = np.ones((8,3))
        signs[:,2] = [1-2*(code%2) for code in codes]
        points = stations*signs
        for x in starts(points,delays,index,spacing):
            for stage in range(1,5):
                x = optimize(x,points,signs,delays,index,stage)
                fit = quantize(x, minimum)
                if accept(entries,codes,fit):
                    recheck(case,codes,fit)
                    return stage, fit
    return 0, None


def cases(clocks, pairs):
    from evaluate import method
    Test = method(clocks)
    for case, before in pairs:
        _, marks, _, nom, motion = case
        if before['stationary'] != '-' or before['test'] != 'open':
            continue
        if Test(nom).solve(marks,motion) == 'open':
            yield case, before


def run(old, run, extra=None):
    clocks, pairs = load(old,run)
    counts, stages = {}, Counter()
    for case, before in cases(clocks, pairs):
        day = counts.setdefault(case[0].group[2], Counter())
        day['attempted'] += 1
        stage, fit = search(clocks,case)
        if fit is not None and extra is not None:
            extra(clocks, case, before, fit)
        stages[stage] += 1
        if fit is not None:
            _, shifts, moved, _ = fit
            day['accepted'] += 1
            day['corrected'] += any(norm2(s) for s in shifts)
            day['moving'] += any(moved)
            day['two-sites'] += before['distinct'] != '-'
    total = sum(counts.values(),Counter())
    assert total['attempted'] == 58
    for name, row in [*sorted(counts.items()), ('all',total)]:
        print(name, *(key+'='+str(row[key]) for key in
                      ('attempted','accepted','corrected','moving','two-sites')))
    print('stages (0 = unresolved)', sorted(stages.items()))


if __name__ == '__main__':
    run(Path(sys.argv[1]), Path(sys.argv[2]))
