"""Propose locations in floating point. Certify the residuals and travel in integers."""
from itertools import combinations, product
from math import isqrt, sqrt


UNIT = 10**18                  # grid for outward distance intervals in metres
S = UNIT**2                    # integer units per metre for exact decimal inputs
C = 14691*S//10
MICRO = S//10**6
E = C//400                     # 2.5 ms in distance units
GRID = tuple((i,j) for i,j in product(range(-10,11),repeat=2) if i*i+j*j<=100)


def sub(x,y):
    return tuple(a-b for a,b in zip(x,y))


def norm2(x):
    return sum(v*v for v in x)


def lower(distance2):
    return isqrt(distance2//S)*UNIT


def length(x):
    r = lower(norm2(x))
    return r,r+UNIT


def box(buoys):
    mean = [sum(v)//4 for v in zip(*buoys)]
    assert all(sum(v)%4==0 for v in zip(*buoys))
    return tuple((m-25000*S,m+25000*S) for m in mean[:2])+((-600*S,-S),)


def residual2(x,buoys,d):
    r,_ = length(sub(x,buoys[0]))
    e2 = 0
    for p,delta in zip(buoys[1:],d):
        v,_ = length(sub(x,p))
        e2 += (abs(v-r-delta)+UNIT)**2
    return e2


def travel(a,b,reference):
    u,_ = length(sub(a,reference))
    v,_ = length(sub(b,reference))
    w,_ = length(sub(a,b))
    return w+v-u-UNIT,w+v-u+2*UNIT


def roots(a,b,c):
    if not a:
        if b:
            yield -c/b
        return
    disc = b*b-4*a*c
    if disc>=0:
        lead = sqrt(disc)
        yield (-b-lead)/(2*a)
        yield (-b+lead)/(2*a)


def proposals(buoys,d):
    ref = buoys[0]
    vectors = [sub(x,ref) for x in buoys[1:]]
    origin = [v/S for v in ref]
    m = [v/S for v in d]
    for i,j in combinations(range(3),2):
        u,v = vectors[i],vectors[j]
        det = u[0]*v[1]-u[1]*v[0]
        if not det:
            continue
        # The inverse maps a pair of distance equations to x,y.
        ex,ey = v[1]*S/det,-u[1]*S/det
        fx,fy = -v[0]*S/det,u[0]*S/det
        g,h = norm2(u)/S**2,norm2(v)/S**2
        for a,b in GRID:
            da,db = m[i]+a*(1469.1/4000),m[j]+b*(1469.1/4000)
            xr,yr = -ex*da-ey*db,-fx*da-fy*db
            aa = xr*xr+yr*yr-1
            for depth in (1,25,*range(50,601,50)):
                z = -depth-origin[2]
                c1,c2 = (g-da*da)/2-(u[2]/S)*z,(h-db*db)/2-(v[2]/S)*z
                xx,yy = ex*c1+ey*c2,fx*c1+fy*c2
                for r in roots(aa,2*(xx*xr+yy*yr),xx*xx+yy*yy+z*z):
                    if min(r,r+da,r+db)<0:
                        continue
                    yield (round((origin[0]+xx+r*xr)*10**6)*MICRO,
                           round((origin[1]+yy+r*yr)*10**6)*MICRO,-depth*S)


def catalogue(buoys,d):
    bounds = box(buoys)
    out = {}
    seen = set()
    for x in proposals(buoys,d):
        if x in seen or any(t<lo or t>hi for t,(lo,hi) in zip(x,bounds)):
            continue
        seen.add(x)
        cost = residual2(x,buoys,d)
        if cost<=E**2:
            out[x] = cost
    return sorted((res,x) for x,res in out.items())
