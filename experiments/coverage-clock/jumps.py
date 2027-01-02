"""Clock-step count and total variation with an unanchored target file."""
from collections import Counter
from fractions import Fraction as Q
from itertools import product
from math import inf
from clockmath import DRIFT, P, Point, propagate


def side(points, t, p):
    lo, hi = -inf, inf
    for hit in points:
        radius = p + DRIFT*abs(t-hit.time)
        lo = max(lo, hit.offset-radius)
        hi = min(hi, hit.offset+radius)
    return lo, hi


def variation(points, t, run, a, b, p):
    """[a,b] is the interval for D that guarantees closure for any mark error."""
    assert all(v.run!=run for v in points) and propagate(points,0,p)
    left = side([v for v in points if v.run<run], t, p)
    right = side([v for v in points if v.run>run], t, p)
    early = [c[0]-a for c in (left,right)]
    late = [b-c[1] for c in (left,right)]
    cost = tuple(sum(max(0,x) for x in margins) for margins in (early, late))
    count = min(sum(x>=0 for x in margins) for margins in (early, late))
    upward = early[0]<0 or late[1]<0
    downward = early[1]<0 or late[0]<0
    return count, upward, downward, cost


def direct(points, t, run, p, jumps):
    """Reachable D interval by propagation allowing selected directed steps."""
    def from_side(stream, direction):
        lo, hi = -inf, inf
        prev = None
        for obs in stream+[Point(t,None,run)]:
            if prev:
                delta = DRIFT*abs(prev.time-obs.time)
                lo -= delta
                hi += delta
                first = min(prev.run,obs.run)
                last = max(prev.run,obs.run)
                allowed = {direction*d for i in range(first,last) for d in jumps.get(i,())}
                if 1 in allowed:
                    hi = inf
                if -1 in allowed:
                    lo = -inf
            if obs.offset is not None:
                lo = max(lo,obs.offset-p)
                hi = min(hi,obs.offset+p)
                assert lo<=hi
            prev = obs
        return lo, hi

    early = from_side([v for v in points if v.run<run],1)
    late = from_side([v for v in reversed(points) if v.run>run],-1)
    return max(early[0], late[0]), min(early[1], late[1])


def explicit(points, t, run, u, p):
    """Actual jumps before and after the target, verified as a continuous fit."""
    def project_to_value(stream):
        if not stream:
            return u
        lo, hi = propagate(stream,0,p,(t,run))
        return min(max(u,lo-t+p),hi-t-p)

    before = project_to_value([v for v in points if v.run<run])
    after = project_to_value([v for v in points if v.run>run])
    first,second = u-before, after-u
    # Subtract both cumulative steps. Pin the target offset exactly
    # using two auxiliary observations touching at the desired offset.
    adjusted = [v if v.run<run else v._replace(offset=v.offset-first-second) for v in points]
    adjusted.extend(Point(t,u-first+sign*p,run) for sign in (-1,1))
    assert propagate(adjusted,0,p)
    return first, second


def verified(points, t, run, a, b, p):
    count,up,down,cost = variation(points,t,run,a,b,p)
    lo_run = min([run]+[v.run for v in points])
    hi_run = max([run]+[v.run for v in points])
    cuts = range(lo_run,hi_run)

    def can_fail(jumps):
        lo,hi = direct(points,t,run,p,jumps)
        return lo<a or hi>b

    none = can_fail({})
    single = [can_fail({cut:(-1,1)}) for cut in cuts]
    assert count == (0 if none else 1 if any(single) else 2)
    assert up==can_fail({c:(1,) for c in cuts})
    assert down==can_fail({c:(-1,) for c in cuts})
    witnesses = []
    eps = Q(1,10**6)
    for u,c in zip((a-eps,b+eps),cost):
        steps = explicit(points,t,run,u,p)
        actual = sum(map(abs,steps))
        assert c <= actual <= c+2*eps
        witnesses.append(steps)
    return count,up,down,cost,witnesses


def artificial():
    # Compare one or two steps, strictness at zero cost and missing sides.
    pair = [Point(0,0,0),Point(20,0,2)]
    crit = 10*DRIFT
    assert verified(pair,10,1,-1,1,0)[:3] == (2,False,False)
    assert verified(pair,10,1,-crit,crit,0)[:4] == (2,False,False,(0,0))
    assert verified(pair,10,1,-crit/2,crit/2,0)[0] == 0
    # An offset range supported from only one side can move either way.
    assert verified(pair[:1],10,1,-1,1,0)[:3] == (1,True,True)
    assert verified(pair[1:],10,1,-1,1,0)[:3] == (1,True,True)
    one_sign = [Point(0,0,0),Point(20,2*P,2)]
    assert verified(one_sign,10,1,0,1,P)[:3] == (1,True,False)
    n = 0
    for x,y,z in product((-P,0,P),repeat=3):
        data = [Point(0,x,0),Point(5,y,1),Point(25,z,4)]
        verified(data,10,2,-P,P,P)
        n += 1
    print('Synthetic signed-step grid',n)


def run(pairs,case):
    artificial()
    ix,(mark,x,y,_,_) = case
    points = pairs[ix].anchors
    t,run = mark.time,mark.run
    for p in (P,2*P):
        a,b = y-10-t+p,x+10-t-p
        count,up,down,cost,witnesses = verified(points,t,run,a,b,p)
        print(f'Steps at p={float(p):g}', 'least count',count,
              'possible solely up',up,'solely down',down)
        for label,c,steps in zip(('early','late'),cost,witnesses):
            print(' ',label,'total infimum',f'{float(c):.9f}',
                  'steps for failure by 1 microsecond',
                  *(f'{float(v):+.9f}' for v in steps))
        dropped = [verified(points[:i]+points[i+1:],t,run,a,b,p) for i in range(len(points))]
        print('  drop one anchor, count and sign verdicts',dict(Counter(v[:3] for v in dropped)))
        for j,label in enumerate(('early','late')):
            vals = [v[3][j] for v in dropped]
            print(' ',label,'infimum range',*(f'{float(v):.9f}' for v in (min(vals),max(vals))))
