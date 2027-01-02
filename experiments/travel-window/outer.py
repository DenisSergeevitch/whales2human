"""Conservative integer interval cover of every summary-compatible position."""
from itertools import combinations
from points import S, C, E, box, length, sub


STEP = 50*S


def minus(x,y):
    return x[0]-y[1],x[1]-y[0]


def meet(x,y):
    return max(x[0],y[0]),min(x[1],y[1])


def scale(a,x):
    return (a*x[0],a*x[1]) if a>=0 else (a*x[1],a*x[0])


def divide(x,d):
    if d<0:
        return divide((-x[1],-x[0]),-d)
    return x[0]//d,-((-x[1])//d)


def squared(bands):
    return (sum(max(0,a,-b)**2 for a,b in bands),
            sum(max(abs(a),abs(b))**2 for a,b in bands))


def cover(buoys,d,e=E):
    ref = buoys[0]
    bounds = tuple((a-c,b-c) for (a,b),c in zip(box(buoys),ref))
    vectors = [sub(p,ref) for p in buoys[1:]]
    active = []
    for i,j in combinations(range(3),2):
        a,b = vectors[i],vectors[j]
        det = a[0]*b[1]-a[1]*b[0]
        if det:
            active.append((i,j,a,b,2*det))
    rhs = []
    for g,t in zip(vectors,d):
        cap = length(g)[1]
        delta = meet((-cap,cap),(t-e,t+e))
        if delta[0]>delta[1]:
            return []
        r2 = sum(v*v for v in g)
        fixed = minus(minus((r2,r2),squared([delta])),scale(2*g[2],bounds[2]))
        rhs.append((fixed,delta))
    # Each equation has been doubled to avoid fractions.
    end2 = squared(bounds)[1]
    result = []
    r = 0
    while r*r<end2:
        top = r+STEP
        bands = []
        for fixed,(l,u) in rhs:
            pulse = (2*min(r*l,top*l),2*max(r*u,top*u))
            bands.append(minus(fixed,pulse))
        x,y,z = bounds
        for i,j,a,b,den in active:
            left,right = bands[i],bands[j]
            x = meet(x,divide(minus(scale(b[1],left),scale(a[1],right)),den))
            y = meet(y,divide(minus(scale(a[0],right),scale(b[0],left)),den))
            if x[0]>x[1] or y[0]>y[1]:
                break
        else:
            coords = (x,y,z)
            m,n = squared(coords)
            if m<=top*top and n>=r*r:
                result.append((r,top,coords))
        r = top
    return result


def enclosed(x,ref,cells):
    p = sub(x,ref)
    r2 = sum(a*a for a in p)
    return any(lo*lo<=r2<=hi*hi and all(a<=v<=b for v,(a,b) in zip(p,ranges))
               for lo,hi,ranges in cells)


def guaranteed(first,second):
    if not first or not second:
        return False
    for _,high,y in reversed(second):
        if 2*high<=4*C:
            break
        for low,_,x in first:
            remaining = 4*C-high+low
            if remaining<0:
                return False
            if squared([minus(a,b) for a,b in zip(x,y)])[1]>remaining*remaining:
                return False
    return True
