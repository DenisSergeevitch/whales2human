"""Independent check of the reported all-position guarantees on finer cells."""
from fractions import Fraction as Q
from itertools import combinations
from math import isqrt, ceil
from points import S


def cell_list(stations,medians):
    """Eliminate vertical motion in a combined equation before evaluating bounds."""
    ref = stations[0]
    offset = [tuple(Q(v-w,S) for v,w in zip(x,ref)) for x in stations]
    base = offset[1:]
    midpoint = [sum(col)/4 for col in zip(*offset)]
    bounds = [(x-25000,x+25000) for x in midpoint[:2]]
    depth = -600-Q(ref[2],S),-1-Q(ref[2],S)
    upper = isqrt(ceil(sum(max(abs(l),abs(u))**2 for l,u in bounds+[depth])))+1
    delta = []
    for v,m in zip(base,medians):
        norm = sum(x*x for x in v)
        cap = Q(isqrt(int(norm*10**36))+1,10**18)
        t = Q(m,S)
        e = Q(14691,4000)
        delta.append((norm,max(t-e,-cap),min(t+e,cap)))
    coords = [[],[]]
    for i,j in combinations(range(3),2):
        x,y,z = base[i]
        p,q,r = base[j]
        det = 2*(x*q-y*p)
        if det:
            for a,b,axis in ((q,-y,0),(-p,x,1)):
                coords[axis].append((i,j,a/det,b/det,-2*(a*z+b*r)/det))
    for lo in range(0,upper,25):
        hi = lo+25
        bands = []
        for n,l,u in delta:
            # At either range endpoint, the quadratic peaks at -R.
            levels = [n-t*t-2*r*t for r in (lo,hi) for t in (l,u,min(u,max(l,-r)))]
            bands.append((min(levels),max(levels)))
        rect = []
        for axis,options in enumerate(coords):
            lower,higher = bounds[axis]
            for i,j,a,b,w in options:
                terms = [(scale*l,scale*u) for scale,(l,u) in
                         ((a,bands[i]),(b,bands[j]),(w,depth))]
                lower = max(lower,sum(map(min,terms)))
                higher = min(higher,sum(map(max,terms)))
            rect.append((lower,higher))
        rect.append(depth)
        if any(l>u for l,u in rect):
            continue
        if sum(max(0,l,-u)**2 for l,u in rect)>hi*hi:
            continue
        if sum(max(abs(l),abs(u))**2 for l,u in rect)<lo*lo:
            continue
        yield lo,hi,rect


def confirm(buoys,d,e):
    limit = Q(4*14691,10)
    recipient = list(cell_list(buoys,e))
    assert recipient
    if all(2*b<=limit for _,b,_ in recipient):
        return
    initiator = list(cell_list(buoys,d))
    assert initiator
    for _,b,y in recipient:
        if 2*b>limit:
            for a,_,x in initiator:
                assert a+limit>=b
                far2 = sum(max(abs(q-r),abs(p-s))**2 for (p,q),(r,s) in zip(x,y))
                assert far2<=(a+limit-b)**2
