"""Integer outer bounds on directions and on the time available for a reply."""
from dataclasses import dataclass
from itertools import product
from math import isqrt


BINS = 32


@dataclass(frozen=True)
class Scenario:
    low: int = 14691       # tenths of a metre per second
    high: int = 14691
    position: int = 2000   # millimetres
    pick: int = 1000       # microseconds
    surface: bool = False
    combinations: bool = True


SETTINGS = {
    'direct': Scenario(),
    'slow': Scenario(14500,14500),
    'fast': Scenario(15000,15000),
    'interval': Scenario(14500,15000),
    'wide': Scenario(position=5000,pick=3000),
    'surface': Scenario(surface=True),
    'single': Scenario(combinations=False),
}


def norm2(x):
    return sum(t*t for t in x)


def ceilroot(n):
    k = isqrt(n)
    return k+int(k*k<n)


def bases(stations,pivot,keep,combined):
    vectors = [tuple(x-y for x,y in zip(stations[i],stations[pivot])) for i in keep if i!=pivot]
    rays = []
    for weights in product((1,0,-1),repeat=len(vectors)):
        if next((v for v in weights if v),0)!=1:
            continue
        if not combined and sum(abs(v) for v in weights)>1:
            continue
        d = tuple(sum(w*x for w,x in zip(weights,col)) for col in zip(*vectors))
        r = norm2(d)
        if r:
            rays.append((weights,r,ceilroot(r)))
    return [norm2(v) for v in vectors],rays


def directions(squares,rays,ranges):
    # q = 1/range. A bin has endpoints 2*k/d and 2*(k+1)/d.
    # Projection endpoints are integers after multiplication by d.
    radius = 0
    slabs = []
    for length,(a,b) in zip(squares,ranges):
        cap = ceilroot(length)
        lo,hi = max(-cap,a),min(cap,b)
        if lo>hi:
            return False
        radius = max(radius,isqrt(length)-hi)
        least = max(0,lo,-hi)
        slabs.append((-hi,max(0,length-max(lo*lo,hi*hi)),-lo,length-least*least))
    if not radius:
        return None
    d = BINS*radius
    bins = []
    for k in range(BINS):
        base = [(a*d+k*b,c*d+(k+1)*e) for a,b,c,e in slabs]
        projected = []
        for weights,_,limit in rays:
            lower = upper = 0
            for w,(x,y) in zip(weights,base):
                if w>0:
                    lower+=x
                    upper+=y
                elif w<0:
                    lower-=y
                    upper-=x
            lower = max(lower,-limit*d)
            upper = min(upper,limit*d)
            if lower>upper:
                break
            projected.append((lower,upper))
        else:
            bins.append((k,projected))
    return (d,bins) if bins else False


def excluded(first,second,rays,lag):
    """Does this pivot rule out every admissible pair of range bins?"""
    dx,bx = first
    dy,by = second
    denominator = dx*dy
    for i,x in bx:
        for j,y in by:
            # The squared bound increases in q_Y, then is affine in q_X.
            v = j+1
            right = min(4*lag*v*dx,
                        4*lag*(v*dx+max(i*(lag*v-dy),(i+1)*(lag*v-dy))))
            if right<0:
                continue
            for (p,q),(r,s),(_,length,_) in zip(x,y,rays):
                separation = max(0,p*dy-s*dx,r*dx-q*dy)
                if separation**2>length*right*denominator:
                    break
            else:
                return False
    return True


def evaluate(stations,motion,arrivals,config,keep=(0,1,2,3)):
    """Two directions, reason or unresolved, strict common order on all buoys."""
    uncertainty = [v+1+config.position+(config.high*(config.pick+1)+9999)//10000 for v in motion]
    depth = [2*x[2] if config.surface else 0 for x in stations]

    def distance(dt,i,j):
        a,b = sorted((dt*config.low,dt*config.high))
        w = uncertainty[i]+uncertainty[j]
        return a//10000-w-depth[i], (b+9999)//10000+w+depth[j]

    lags = {i:distance(arrivals[1][i]-arrivals[0][i],i,i) for i in keep}
    status = ['order' if any(u<0 for l,u in lags.values()) else 'open',
              'order' if any(l>0 for l,u in lags.values()) else 'open']
    common = all(l>0 for l,u in lags.values())
    for pivot in keep:
        squares,rays = bases(stations,pivot,keep,config.combinations)
        bundles = [directions(squares,rays,[distance(row[i]-row[pivot],i,pivot)
                                            for i in keep if i!=pivot])
                   for row in arrivals]
        if False in bundles:
            return ('inconsistent','inconsistent'),common
        if None in bundles:
            continue
        for direction,delta in enumerate((lags[pivot][1],-lags[pivot][0])):
            if status[direction]=='open' and excluded(
                    bundles[direction],bundles[1-direction],rays,delta):
                status[direction] = f'direction-{pivot}'
    return tuple(status),common
