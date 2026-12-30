"""Two interleavings. A fixed differential timing bias on each recorder."""
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, pairwise
from pathlib import Path
import runpy
import sys
from types import SimpleNamespace


def reader():
    p = Path(__file__).with_name('braided_retiming.py')
    pin = 'ab00fca7d043d205b66aa80980b2e88f59bf37bdfb0ab06d3451bacd4db033dd'
    if not __debug__ or p.is_symlink() or sha256(p.read_bytes()).hexdigest()!=pin:
        raise ValueError('Check reader')
    return SimpleNamespace(**runpy.run_path(str(p)))


r = reader()
cap = F(8)


def prepare(events,first):
    cross = []
    internal = []
    for e in events:
        assert [x.role for x in e]==['1','2','2','1']
        x,y,u,v = e
        for row,other in ((x.times,y),(u.times,v)):
            assert row[0]+cap<other.times[0]<row[-1]-cap
        assert abs((y.times[0]-x.times[0])-(v.times[0]-u.times[0]))+2*cap<=100
        k = 1 if first else len(x.times)
        xm = [(t,b-t) for t,b in zip(x.times[:k],u.times[:k],strict=True)]
        ym = [(t,b-t) for t,b in zip(y.times[:k],v.times[:k],strict=True)]
        for i,(t,lx) in enumerate(xm,1):
            for j,(s,ly) in enumerate(ym,1):
                cross.append((lx-ly,s-t,(x.i,i,j)))
        for marks in (xm,ym):
            internal += [(abs(la-lb),abs(a-b)) for (a,la),(b,lb) in combinations(marks,2)]
    return cross,internal


def bounds(data,rate,a):
    # A advances Y by a, B advances X by b. s=a+b.
    # c-rate*|dt-a| - 2*err <= s <= c+rate*|dt-a| + 2*err.
    edges,internal = data
    v = rate/1000
    low = max((c-v*abs(dt-a),key) for c,dt,key in edges)
    high = min((c+v*abs(dt-a),key) for c,dt,key in edges)
    same = max([F(0)]+[d-v*t for d,t in internal])
    s = min(a+cap,max(a-cap,(low[0]+high[0])/2))
    err = max(same,low[0]-s,s-high[0])/2
    return err,a,s-a,low,high


def optimize(data,rate):
    # For one A-order region, upper/lower bounds have only two slopes each.
    # The least doubled error is the upper envelope of these lines:
    # internal, (low-high)/2, low-a-cap, a-cap-high and 0.
    edges,internal = data
    v = rate/1000
    cuts = {-cap,cap} | {dt for c,dt,key in edges if abs(dt)<cap}
    same = max([F(0)]+[d-v*t for d,t in internal])
    candidates = set(cuts)
    for left,right in pairwise(sorted(cuts)):
        mid = (left+right)/2
        lower = {}
        negupper = {}
        for c,dt,key in edges:
            m = v if dt>=mid else -v
            for table,intercept in ((lower,c-m*dt),(negupper,-c-m*dt)):
                table[m] = max(table.get(m,intercept),intercept)
        lines = [(F(0),same)]
        for m,q in lower.items():
            lines.append((m-1,q-cap))
            for n,p in negupper.items():
                lines.append(((m+n)/2,(q+p)/2))
        lines += [(n+1,p-cap) for n,p in negupper.items()]
        for (m,q),(n,p) in combinations(lines,2):
            if m!=n and left<=(q-p)/(n-m)<=right:
                candidates.add((q-p)/(n-m))
    return min(bounds(data,rate,a) for a in candidates)


def verify(events,first,rate,best):
    err,a,b,low,high = best
    assert abs(a)<=cap and abs(b)<=cap
    vals = []
    for x,y,u,v in events:
        e = (x,y.advance((a,)*len(y.times)),u.advance((b,)*len(u.times)),v)
        assert r.overlaps(e)
        p = r.marks(e)
        vals.append(r.error([p[0],p[len(x.times)]] if first else p,rate))
    assert max(vals)==err
    print('onsets' if first else 'ranks','speed, error, A, B',
          *[round(float(x),10) for x in (rate,err,a,b)],
          'low',low[1],'high',high[1])


def certificate(events):
    # Independent lower bounds. Choose two cross-train contrasts with a common
    # additive bias. On [-8,8] the sum of their A spacings is constant.
    edges,_ = prepare(events,False)
    points = {k:(d,t) for d,t,k in edges}
    for j in (1,4):
        x,t = points[(2684,5,j)]
        y,u = points[(2675,5,5)]
        assert t < -cap and u > cap
        if j==1:
            v = (x-y-4)*1000/(u-t)
            a = F('6.1')
            err = F(1)
        else:
            v = F(6)
            a = F('7.8')
            err = (x-y-v*(u-t)/1000)/4
        b = x-2*err-v*(a-t)/1000-a
        print('certificate',j,'difference',float(x-y),'time sum',float(u-t),'speed',v)
        verify(events,False,v,(err,a,b,(None,(2684,5,j)),(None,(2675,5,5))))


def perturb(events):
    # Post hoc sensitivity. Pretend starts were rounded to the nearest 0.1 ms.
    assert all((10*t.times[0]).denominator==1 for e in events for t in e)
    threshold = 1-optimize(prepare(events,False),F(6))[0]
    print('critical B-only perturbation, ms',float(threshold))
    for delta in (-F(1,25),threshold,F(1,25)):
        changed = []
        for (x,y,u,v),z in zip(events,(delta,-delta),strict=True):
            shifted = (x,y,u.advance([z]*len(u.times)),v.advance([-z]*len(v.times)))
            assert r.overlaps(shifted)
            changed.append(shifted)
        for rate in map(F,(0,6)):
            best = optimize(prepare(changed,False),rate)
            if rate==6 and delta>0:
                assert best[0]==1-threshold+delta
            print('perturbation',float(delta))
            verify(changed,False,rate,best)


def main(root):
    cases,_ = r.events(list(r.load(root,r.S19)))
    events = [e for e in cases if e[0].day=='2015-04-01']
    assert [e[0].i for e in events]==[2675,2684]
    certificate(events)
    perturb(events)
    data = prepare(events,False)
    shifted = bounds(data,F(6),F('1.14'))
    print('equal corrections')
    err,a,b,low,high = shifted
    example = (max((low[0]-2*a)/2,(2*a-high[0])/2,err),a,a,low,high)
    verify(events,False,F(6),example)
    for first in (True,False):
        data = prepare(events,first)
        for rate in map(F,(0,6,12)):
            verify(events,first,rate,optimize(data,rate))
        low,high = F(0),F(12)
        if optimize(data,low)[0]<=1:
            print('minimum rate 0')
            continue
        assert optimize(data,high)[0]<=1
        for _ in range(34):
            mid = (low+high)/2
            if optimize(data,mid)[0]<=1:
                high = mid
            else:
                low = mid
        print('minimum rate bracket',float(low),float(high))
        verify(events,first,high,optimize(data,high))


if __name__=='__main__':
    main(Path(sys.argv[1]))
