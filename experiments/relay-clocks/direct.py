"""Direct spherical examples only. Performed by: @weals-theater with OpenAI Codex."""
from itertools import product
from math import isqrt


def sign(a, b, d):
    """Sign of a + b sqrt(d) for d >= 0."""
    if b == 0 or d == 0:
        return (a > 0) - (a < 0)
    if b < 0:
        return -sign(-a, -b, d)
    if a >= 0:
        return 1
    return (b*b*d > a*a) - (b*b*d < a*a)


def nearest(a, b, d, q):
    """Round (a + b sqrt(d)) / q, q positive, ties even."""
    s = b*b*d
    m = isqrt(s)
    f = (a + (m if b >= 0 else -m - (m*m < s))) // q
    v = sign(2*a - (2*f + 1)*q, 2*b, d)
    return f + (v > 0 or (v == 0 and f % 2 == 1))


def dot(x, y):
    return sum(a*b for a, b in zip(x, y))


def cross(x, y):
    return (x[1]*y[2]-x[2]*y[1], x[2]*y[0]-x[0]*y[2], x[0]*y[1]-x[1]*y[0])


def verify(point, sent, times, positions):
    for t, pos in zip(times, positions):
        r2 = sum((x-y)**2 for x, y in zip(point, pos)) * 10000**2
        if t - sent < -1000:
            return False
        if not (14691*max(0,t-sent-1000))**2 <= r2 <= (14691*(t-sent+1000))**2:
            return False
    return True


def roots(a, b, c):
    if a:
        d = b*b - 4*a*c
        if d >= 0:
            for s in (-1, 1):
                yield -b if a>0 else b, s, d, abs(2*a)
    elif b:
        yield -c if b>0 else c, 0, 0, abs(b)


def fit(times, positions, ref):
    """Lengths in 1/10000 mm, time in microseconds. Integer input only."""
    indices = [i for i in range(4) if i != ref]
    base = positions[ref]
    x, y, z = [tuple((a-b)*10000 for a,b in zip(positions[i], base)) for i in indices]
    det = dot(x, cross(y,z))
    if not det:
        return False
    D = 2*abs(det)
    rows = [tuple(w if det>0 else -w for w in row)
            for row in zip(cross(y,z), cross(z,x), cross(x,y))]
    norms = [dot(v,v) for v in (x,y,z)]
    limits = [(1000, 2000000) if j==2 else
              ((s := sum(pos[j] for pos in positions))-100000000, s+100000000)
              for j in range(3)]
    for adjust in product((0,800,-800), repeat=4):
        t = times[ref] + adjust[ref]
        delta = [14691*(times[i]+adjust[i]-t) for i in indices]
        rhs = [n-r*r for n,r in zip(norms,delta)]
        P = [dot(u,rhs) for u in rows]
        Q = [-2*dot(u,delta) for u in rows]
        # Unknown source displacement is (P+Q*r)/D at reference range r.
        for a,b,d,q in roots(dot(Q,Q)-D*D, 2*dot(P,Q), dot(P,P)):
            if sign(a+q*min(0,*delta), b, d) < 0:
                continue
            den = D*q*10000
            point = []
            for j in (2,0,1):
                u = P[j]*q + Q[j]*a + base[j]*den
                v = Q[j]*b
                lo,hi = limits[j]
                scale = 1 if j==2 else 4
                if sign(scale*u-lo*den, scale*v, d)<0 or sign(hi*den-scale*u, -scale*v, d)<0:
                    break
                point.append(nearest(u,v,d,den))
            else:
                sent = nearest(t*14691*q-a, -b, d, 14691*q)
                if verify((point[1],point[2],point[0]), sent, times, positions):
                    return True
    return False
