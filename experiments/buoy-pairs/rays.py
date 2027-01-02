"""Two emissions on a moving trajectory, and exact verification of positions."""
from itertools import combinations, product
from math import dist, sqrt

from bound import C, F, depth, interval

E = F(1,1000)
BETA = 10/C
PHONES = "ABCD"


def merge(pieces):
    result = []
    for lo,hi in sorted(pieces):
        if lo > hi:
            continue
        if result and result[-1][1] >= lo:
            result[-1] = (result[-1][0],max(hi,result[-1][1]))
        else:
            result.append((lo,hi))
    return result


def excess(g, h, p, q):
    """Possible first-pulse surface excesses (m) at one buoy for a time bin."""
    drift = q*BETA
    w = 2*E + drift
    if p-w <= g <= q+w:
        return [(F(0),2*h)]
    bands = [(g-w-drift,g+w+drift), (g-q-w,g-p+w),
             (p-g-w,q-g+w), (p+g-w,q+g+w)]
    return merge((max(F(0),C*a),min(2*h,C*b)) for a,b in bands)


def veto(gaps, xyz):
    """True only if no spacing in the entire allowable interval survives."""
    bounds = [interval(g,xyz[i][2]) for i,g in gaps.items()]
    required = [(a,b) for a,b in bounds if a>0]
    if not required:
        return False
    p = max(a for a,b in required)
    end = min(b for a,b in required)
    while p <= end:
        q = min(p+E,end)
        options = [excess(abs(gaps[i]),xyz[i][2],p,q) for i in PHONES]
        for pattern in product(*options):
            lo,hi,_,_ = depth(dict(zip(PHONES,pattern)),xyz)
            if lo <= hi:
                return False
        if q == end:
            break
        p = q
    return True


def fits(point_mm, station, recorded_us, sent_us, clock_ns=0, image=False):
    """Squared ranges and rational time limits. A positive clock reads late."""
    x,y,z = (F(q,1000) for q in point_mm)
    if z <= 0:
        return False
    u,v,h = station
    d2 = (x-u)**2 + (y-v)**2 + ((-z if image else z)-h)**2
    seconds = F(recorded_us-sent_us,10**6) - F(clock_ns,10**9)
    return (seconds+E >= 0 and
            (C*max(0,seconds-E))**2 <= d2 <= (C*(seconds+E))**2)


def dot(x,y):
    return sum(a*b for a,b in zip(x,y))


def cross(x,y):
    return (x[1]*y[2]-x[2]*y[1], x[2]*y[0]-x[0]*y[2], x[0]*y[1]-x[1]*y[0])


def search_direct(p, row, offsets=(0,-450,450,-900,900), proposal=False):
    """Propose direct sources on the supplied clocks by four-range inversion."""
    ref = p.group[-1]
    other = [s for s in PHONES if s != ref]
    origin = p.positions[ref]
    vectors = [tuple(float(a-b) for a,b in zip(p.positions[i],origin)) for i in other]
    norms = [dot(x,x) for x in vectors]
    a,b,c = vectors
    det = dot(a,cross(b,c))
    if not det:
        return
    rows = [tuple(v/det for v in col)
            for col in zip(cross(b,c),cross(c,a),cross(a,b))]
    centre = [sum(float(v) for v in axis)/4 for axis in zip(*p.positions.values())]
    recorded = p.arrivals_us[row]
    for adjust in product(offsets, repeat=4):
        ts = {i:recorded[i]+dt for i,dt in zip(PHONES,adjust)}
        delta = [(ts[i]-ts[ref])*float(C)/10**6 for i in other]
        squared = [(s-d*d)/2 for s,d in zip(norms,delta)]
        x = [dot(u,squared) for u in rows]
        y = [-dot(u,delta) for u in rows]
        a2,b2,c2 = dot(y,y)-1,2*dot(x,y),dot(x,x)
        disc = b2*b2-4*a2*c2
        if disc < 0 or a2 == b2 == 0:
            continue
        roots = (sorted([(-b2+k*sqrt(disc))/(2*a2) for k in (-1,1)]) if a2
                 else [-c2/b2])
        for r in roots:
            if r < 0 or any(r+d < 0 for d in delta):
                continue
            pos = [float(o)+a0+b0*r for o,a0,b0 in zip(origin,x,y)]
            if not 1 <= pos[2] <= 2000 or any(abs(pos[j]-centre[j])>25000 for j in (0,1)):
                continue
            mm = tuple(round(1000*v) for v in pos)
            us = round(ts[ref]-r*10**6/float(C))
            if proposal or all(fits(mm,p.positions[i],recorded[i],us) for i in PHONES):
                yield mm,us


def two_locations(p, second_row=None):
    # Retain the inner list for reuse if the first outer position fails.
    candidates = search_direct(second_row or p,1)
    seen = []
    for a,t in search_direct(p,0):
        def valid(b,u):
            return sum((x-y)**2 for x,y in zip(a,b))*10**6 > 100*(t-u)**2
        for b,u in seen:
            if valid(b,u):
                return a,t,b,u
        for b,u in candidates:
            seen.append((b,u))
            if valid(b,u):
                return a,t,b,u
        if not seen:
            break
    return None


def fixed_fit(p, mm, rays, step):
    paths, clocks = {}, {}
    for s in PHONES:
        d,m = rays[s]
        four = (d,m,d+step/1e6,m+step/1e6)
        gap = abs(float(p.gaps[s]))
        i,j = min(combinations(range(4),2), key=lambda ij:abs(
            abs(four[ij[1]]-four[ij[0]]) - gap))
        if (four[j] < four[i]) != (p.gaps[s] < 0):
            i,j = j,i
        paths[s] = (i,j)
        residuals = [row[s]/1e6-four[k] for row,k in zip(p.arrivals_us,(i,j))]
        clocks[s] = round(sum(residuals)*5e8)
        if not all(fits(mm,p.positions[s],row[s],step*(k//2),clocks[s],k%2)
                   for row,k in zip(p.arrivals_us,(i,j))):
            return None
    return mm,step,paths,clocks


def grid(xyz):
    for a,b,_ in xyz.values():
        yield round(a*1000),round(b*1000)
    x,y,_ = [sum(axis)/4 for axis in zip(*xyz.values())]
    for dx,dy in product(range(-600,601,50),repeat=2):
        yield round(1000*(x+dx)),round(1000*(y+dy))


def stationary(p):
    """Offer witnesses only. Search failure has no physical interpretation."""
    depths = (1,2,5,10,15,20,25,30,40,50,60,80,100,125,160,200,250,300,400,500,
              650,800,1000,1250,1500,2000)
    points = {s:tuple(map(float,q)) for s,q in p.positions.items()}
    k = 1/float(C)
    gaps = {s:abs(float(g)) for s,g in p.gaps.items()}
    for x,y in grid(p.positions):
        horizontal = {s:(x/1000-a)**2+(y/1000-b)**2 for s,(a,b,_) in points.items()}
        for z in depths:
            allowed = [(.000001,2.)]
            rays = {}
            for s in PHONES:
                h = points[s][2]
                direct = sqrt(horizontal[s]+(z-h)**2)*k
                reflected = sqrt(horizontal[s]+(z+h)**2)*k
                rays[s] = (direct,reflected)
                delta = reflected-direct
                g = gaps[s]
                if abs(delta-g) <= .002:
                    continue
                allowed = merge((max(a,t-.002),min(b,t+.002)) for a,b in allowed
                                for t in (g,g+delta,abs(g-delta)))
                if not allowed:
                    break
            for a,b in allowed:
                fit = fixed_fit(p,(x,y,z*1000),rays,round((a+b)*5e5))
                if fit:
                    return fit
    return None
