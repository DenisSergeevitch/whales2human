"""Closed conditional sets for rates in (W,C) order. No data or solver imports."""
from math import atan2, expm1, fsum, hypot, pi


def turn(a,b,c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])


def hull(points):
    pts=sorted(set(points))
    if len(pts)<2:
        return pts
    def chain(ordered):
        out=[]
        for p in ordered:
            while len(out)>1 and turn(out[-2],out[-1],p)<=0:
                out.pop()
            out.append(p)
        return out[:-1]
    return chain(pts)+chain(reversed(pts))


def crossing(r):
    # The chance p on the higher-rate side when the sum first reaches 1.
    lo,hi=.5,1.
    for _ in range(62):
        m=(lo+hi)*.5
        if m<(1-m)**r:
            lo=m
        else:
            hi=m
    return (lo+hi)*.5


def region(w,c,model='shared'):
    assert min(w,c)>=0 and max(w,c)>0
    if min(w,c)==0:
        return [(float(w>0),float(c>0))]
    if model=='fixed':
        a,b=-expm1(-w),-expm1(-c)
        return hull((a/d,b/d) for d in [max(a,b),min(1.,a+b)])
    if model=='separate':
        return [(0.,1.),(1.,0.),(1.,1.)]
    assert model=='shared'
    r=min(w,c)/max(w,c)
    x=crossing(r)
    patch=[(1/(1+r),r/(1+r)),(1.,r),(1.,1.),(x,1-x)]
    return hull(patch if w>=c else [(v,u) for u,v in patch])


def varying(rates):
    # Order by normalized W contribution so exact zeros need no division.
    pts=sorted(((a/(a+b),a,b) for a,b in rates if a+b>0))
    extremes=region(*pts[0][1:])+region(*pts[-1][1:])
    # The positive pieces need not coincide. With disjoint supports the
    # endpoint sets alone miss the corner approached by simultaneous scaling.
    if pts[-1][1]>0 and pts[0][2]>0:
        extremes.append((1.,1.))
    return hull(extremes)


def boundary(polygons):
    """Minkowski sum by merging the counterclockwise directed edges."""
    origins=[]
    steps=[]
    for poly in polygons:
        assert poly
        i=min(range(len(poly)),key=lambda j:(poly[j][1],poly[j][0]))
        origins.append(poly[i])
        for a,b in zip(poly,poly[1:]+poly[:1]):
            x,y=b[0]-a[0],b[1]-a[1]
            if x or y:
                theta=atan2(y,x)
                steps.append((theta if theta>=0 else theta+2*pi,x,y))
    x,y=(fsum(v) for v in zip(*origins))
    out=[(x,y)]
    for _,dx,dy in sorted(steps):
        x+=dx
        y+=dy
        out.append((x,y))
    assert hypot(x-out[0][0],y-out[0][1])<1e-8
    return out[:-1] or out


def dot(v,p):
    return v[0]*p[0]+v[1]*p[1]


def separation(polygons,lo,hi):
    """Exact supporting directions for the infinity-norm distance to a box."""
    # Difference set of attainable forecasts minus admissible observations.
    opp=hull((-x,-y) for x in (lo[0],hi[0]) for y in (lo[1],hi[1]))
    path=boundary(polygons+[opp])
    sides=list(zip(path,path[1:]+path[:1]))
    candidates=[(0.,(0.,0.))]
    for v in [(1.,0.),(-1.,0.),(0.,1.),(0.,-1.)]:
        candidates.append((min(dot(v,p) for p in path),v))
    ub=min(max(abs(x),abs(y)) for x,y in path)
    for (a,b),(x,y) in sides:
        dx,dy=x-a,y-b
        d=abs(dx)+abs(dy)
        if d<1e-12:
            continue
        v=(-dy/d,dx/d)
        candidates.append((dot(v,(a,b)),v))
        # Along a segment the maximum of two absolute coordinates is
        # minimized at an endpoint, x=y, x=-y or on a constant piece.
        for s in (-1,1):
            if dx!=s*dy:
                q=(s*b-a)/(dx-s*dy)
                if 0<=q<=1:
                    ub=min(ub,max(abs(a+q*dx),abs(b+q*dy)))
    distance,n=max(candidates)
    # The origin belongs to the polygon if it satisfies every side.
    if distance<1e-9:
        ub=distance
    # Independently evaluate the selected contrast on the original sets.
    floor=fsum(min(dot(n,p) for p in poly) for poly in polygons)
    top=-min(dot(n,p) for p in opp)
    assert abs(floor-top-distance)<1e-7 and abs(ub-distance)<1e-7
    bounds=[]
    for i in range(2):
        low=fsum(min(p[i] for p in poly) for poly in polygons)
        high=fsum(max(p[i] for p in poly) for poly in polygons)
        assert max(low-hi[i],lo[i]-high)<=distance+1e-7
        bounds.extend([low,high])
    # Return a point in each set at this distance. The closest intersection
    # can be found on the forecast boundary or at a corner of the grown box.
    pt=intersect(boundary(polygons),[v-distance for v in lo],[v+distance for v in hi])
    obs=tuple(min(max(x,a),b) for x,a,b in zip(pt,lo,hi))
    assert abs(max(abs(a-b) for a,b in zip(pt,obs))-distance)<1e-7
    return (distance,*bounds,*n,floor,top,*pt,*obs)


def intersect(path,lo,hi):
    eps=1e-8
    for p,q in zip(path,path[1:]+path[:1]):
        left,right=0.,1.
        for a,b,x,y in zip(p,q,lo,hi):
            if abs(b-a)<1e-13:
                if not x-eps<=a<=y+eps:
                    right=-1
                continue
            u,v=sorted(((x-eps-a)/(b-a),(y+eps-a)/(b-a)))
            left,right=max(left,u),min(right,v)
        if left<=right:
            return tuple(a+(b-a)*left for a,b in zip(p,q))
    # No boundary enters the box. It must lie inside the polygon.
    assert len(path)>=3
    assert all(turn(p,q,lo)>=-1e-7 for p,q in zip(path,path[1:]+path[:1]))
    return tuple(lo)
