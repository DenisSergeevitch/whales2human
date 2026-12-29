"""A necessary test of two emissions on calibrated clocks.

Integer lengths in tenths of a micrometre. Spacings in microseconds.
Return 'open' even for a single surviving relaxed assignment.
"""
from itertools import combinations, permutations, product
from math import isqrt

MM, C, V = 10_000, 14_691, 100
ASSIGNMENTS = tuple(permutations(range(4),2))


def ceil_sqrt(x):
    n = isqrt(x)
    return n + (n*n < x)


def minus(a,b):
    return tuple(x-y for x,y in zip(a,b))


def norm2(a):
    return sum(x*x for x in a)


def area(a,b,c):
    x,y,_ = minus(b,a)
    u,v,_ = minus(c,a)
    return x*v-y*u


def routes(i, a, b, p, q, w, h):
    """Distinct path assignments at buoy i, in a spacing bin [p,q]."""
    options = set()
    def ranges(t):
        t *= C
        return ((t-w,t+w), (t-C*q-w-V*q, t-C*p+w+V*q))
    x,y = ranges(a),ranges(b)
    for j,k in ASSIGNMENTS:
        l,u = x[j//2]
        m,n = y[k//2]
        if j%2 == k%2:
            lo,hi = max(l,m),min(u,n)
            if lo <= hi:
                options.add(((2*i+j%2,lo,hi),))
        else:
            if j%2:
                l,u,m,n = m,n,l,u
            # m..n is the image range. It must exceed direct by 0..2h.
            if l <= n and m <= u+2*h:
                options.add(((2*i,max(l,m-2*h),min(u,n)),
                             (2*i+1,max(m,l),min(n,u+2*h))))
    return sorted(options)


def possible(rows):
    """Exact feasibility of a R + b Z + c <= 0 via elimination of Z."""
    lo, hi = [], []
    along = []
    for a,b,c in rows:
        if b > 0:
            hi.append((a,b,c))
        elif b < 0:
            lo.append((a,-b,c))
        else:
            along.append((a,c))

    def eliminate():
        yield from along
        for a,b,c in lo:
            for u,v,w in hi:
                yield a*v+u*b, c*v+w*b
    # Begin with R >= 0, no upper limit.
    x,y = 0,1
    s,t = 1,0
    for a,c in eliminate():
        if a > 0:
            if -c*t < a*s:
                s,t = -c,a
        elif a < 0:
            if c*y > -a*x:
                x,y = c,-a
        elif c > 0:
            return False
        if x*t > s*y:
            return False
    return True


class Test:
    def __init__(self, xyz_mm):
        stations = [tuple(q*MM for q in point) for point in xyz_mm]
        self.rays = [(x,y,s*h) for x,y,h in stations for s in (1,-1)]
        self.norms = [norm2(point) for point in self.rays]
        self.w = tuple((-1)**i * area(*[s for j,s in enumerate(stations) if j!=i])
                       for i in range(4))
        assert sum(self.w) == 0
        for axis in list(zip(*stations))[:2]:
            assert sum(v*w for v,w in zip(axis,self.w)) == 0
        self.distances = {}
        for i,j in combinations(range(8),2):
            sq = norm2(minus(self.rays[i],self.rays[j]))
            self.distances[i,j] = isqrt(sq),ceil_sqrt(sq)
        self.farthest = max(d[1] for d in self.distances.values())

    def joint(self, group):
        """Eliminate horizontal coordinates by an affine dependence."""
        base = min(b for buoy in group for _,_,b in buoy)
        rows = [(0,-1,0)]  # Z >= 0
        seen, local = [], []
        twice_floor = 0
        for buoy in group:
            lowers,uppers = [],[]
            for i,left,right in buoy:
                a,b = left-base,right-base
                h,nn = self.rays[i][2],self.norms[i]
                for j,u,v in seen:
                    low,high = self.distances[j,i]
                    if a-v > high or u-b > high:
                        return False
                    twice_floor = max(twice_floor,low-b-v)
                seen.append((i,a,b))
                rows.extend([(-1,1,-h-b),(-1,-1,h-b)])
                lowers.append((2*a,2*h,max(0,a)**2-nn))
                uppers.append((2*b,2*h,b*b-nn))
            for l,u in product(lowers,uppers):
                rows.append(minus(l,u))
            local.append((lowers,uppers))
        rows.append((-2,0,twice_floor))
        for sign in (1,-1):
            pool = []
            for (low,up),weight in zip(local,self.w):
                m = sign*weight
                pool.append([(m*a,m*b,m*c) for a,b,c in (low if m>0 else up)])
            for terms in product(*pool):
                rows.append(tuple(map(sum,zip(*terms))))
        return possible(rows)

    def solve(self, marks, delta_mm=(0,0,0,0), radius_mm=2000, error_us=1000,
              clock_us=1, single=False):
        """marks holds (first row, second row) in µs per buoy."""
        budget = [(radius_mm+d+1)*MM + (error_us+clock_us)*C for d in delta_mm]
        marks = [tuple(sorted(m)) for m in marks]
        span = max(b for a,b in marks)-min(a for a,b in marks)
        top = C*span + self.farthest + 2*max(budget)
        bottom = 0
        for i,(a,b) in enumerate(marks):
            gap = C*(b-a)
            allowance = 2*(self.rays[2*i][2]+budget[i])
            if gap > allowance:
                bottom = max(bottom,gap-allowance)
                top = min(top,gap+allowance)
        if bottom*(C-V) > top*(C+V):
            return "duration"
        start,end = bottom//(C+V), -(-top//(C-V))
        if single:
            start = end = 0
        p = start
        while p <= end:
            q = min((p//1000+1)*1000,end)
            options = []
            for i,(a,b) in enumerate(marks):
                paths = routes(i,a,b,p,q,budget[i],self.rays[2*i][2])
                options.append([r for r in paths if len(r)==2] if single else paths)
                if not options[-1]:
                    break
            if len(options) == 4 and any(self.joint(paths) for paths in product(*options)):
                return "open"
            if q == end:
                break
            p = q
        return "geometry"
