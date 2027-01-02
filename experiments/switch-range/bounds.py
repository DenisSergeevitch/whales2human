"""Sharp stationary switch bounds from rational Q, x, optional class floors.

All 2 by 2 matrices are flat tuples in 00,01,10,11 order.
Rates and witnesses use exact fractions or a single quadratic radical.
"""
from fractions import Fraction as F
from functools import total_ordering
from math import isqrt

HALF = F(1, 2)
I = (F(1), F(0), F(0), F(1))


def scale(a, c):
    return tuple(x*c for x in a)


def sub(a, b):
    return tuple(x-y for x, y in zip(a, b))


def add(a, b):
    return tuple(x+y for x, y in zip(a, b))


def mul(a, b):
    return tuple(a[i]*b[j]+a[i+1]*b[j+2] for i in (0, 2) for j in (0, 1))


def det(a):
    return a[0]*a[3]-a[1]*a[2]


def inv(a):
    return scale((a[3], -a[1], -a[2], a[0]), F(1)/det(a))


def rows(a):
    return (a[0]+a[1], a[2]+a[3])


def chain(a, b):
    return (1-a, a, b, 1-b)


@total_ordering
class Quadratic:
    """x + y sqrt(d), for a single nonsquare positive rational d."""
    def __init__(self, x, y, d):
        self.x, self.y, self.d = x, y, d

    def combine(self, x, y):
        return Quadratic(x, y, self.d) if y else x

    def parts(self, t):
        if isinstance(t, Quadratic):
            assert t.d == self.d
            return t.x, t.y
        return F(t), F(0)

    def __add__(self, t):
        a,b = self.parts(t)
        return self.combine(self.x+a,self.y+b)

    __radd__ = __add__

    def __neg__(self):
        return self.combine(-self.x,-self.y)

    def __sub__(self, t):
        return self + (-t)

    def __rsub__(self, t):
        return t + (-self)

    def __mul__(self, t):
        a,b = self.parts(t)
        return self.combine(self.x*a+self.y*b*self.d, self.y*a+self.x*b)

    __rmul__ = __mul__

    def __truediv__(self, t):
        a,b = self.parts(t)
        u = a*a-b*b*self.d
        return self * self.combine(a/u, -b/u)

    def __rtruediv__(self, t):
        u = self.x**2-self.y**2*self.d
        return t * self.combine(self.x/u, -self.y/u)

    def __eq__(self, t):
        if isinstance(t, Quadratic) and t.d != self.d:
            return not (self < t or t < self)
        a,b = self.parts(t)
        return self.x == a and self.y == b

    def __lt__(self, t):
        if isinstance(t, Quadratic) and t.d != self.d:
            left = self - t.x
            if (left < 0) != (t.y < 0):
                return left < 0
            right2 = t.y*t.y*t.d
            return left*left > right2 if left < 0 else left*left < right2
        a,b = self.parts(t)
        x,y = self.x-a,self.y-b
        if not y:
            return x < 0
        if x*y >= 0:
            return y < 0
        return (x < 0) == (x*x > y*y*self.d)

    def __float__(self):
        return float(self.x) + float(self.y)*float(self.d)**0.5

    def __str__(self):
        return f"({self.x} + ({self.y}) sqrt({self.d}))"


def root(d):
    a, b = isqrt(d.numerator), isqrt(d.denominator)
    return F(a,b) if F(a*a,b*b)==d else Quadratic(F(0),F(1),d)


def data(q,x):
    c = tuple(a*b for a,b in zip(q,x,strict=True))
    e = sub(I,mul(c,inv(q)))
    return c, e, e[0]+e[3], det(e)


def stationary(q):
    return q[2]/(q[1]+q[2])


def retained(q,r):
    a = stationary(q)
    z = a*r[0]+(1-a)*r[2]
    return a*r[0]/z,(1-a)*r[3]/(1-z)


def realize(q,x,r):
    """Return the hidden mechanism, or None for an incompatible R."""
    if min(r)<0 or rows(r)!=(1,1) or det(r)==0:
        return None
    c,e,_,_ = data(q,x)
    f = mul(inv(r),mul(e,r))
    b = mul(inv(r),c)
    if min(f+b)<0:
        return None
    emit = tuple(tuple(b[i+j]*r[2*j+k] for i in (0,2) for k in (0,1))
                 for j in (0,1))
    return f,*emit


def directions(c, e, t, d):
    """Smallest and largest admissible posterior cones."""
    h = max(F(0), (t-root(t*t-4*d))/2)
    g = sub(e, scale(I, h))
    ends = [v[i]/(v[i]+v[i+2]) for v in (c, mul(g,c))
            for i in (0,1) if v[i]+v[i+2] > 0]
    lo, hi = F(0), F(1)
    for u,v in (g[:2],g[2:]):
        if u > v:
            lo = max(lo,-v/(u-v))
        elif u < v:
            hi = min(hi,-v/(u-v))
        else:
            assert u >= 0
    lower, upper = min(ends), max(ends)
    assert lo <= lower < HALF < upper <= hi
    return lo, lower, upper, hi


def ray_of_mark(alpha, w):
    """Ray giving conditional probability w of mark zero."""
    return w*(1-alpha)/(w*(1-alpha)+(1-w)*alpha)


def posterior(a, b):
    u = (1-2*b)/(a-b)
    v = (2*a-1)/(a-b)
    return (a*u,b*v,(1-a)*u,(1-b)*v)


def evaluate(curve, a):
    p,q,r,s = curve
    return (p*a+q)/(r*a+s)


def level(y):
    return F(0), y, F(0), F(1)


def edges(e, d, lo, b0, a0, hi):
    """Parametrize all nonvertical boundaries by left, right, b(a)."""
    if d >= 0:
        yield a0, hi, level(lo)
        yield a0, hi, level(b0)
        return
    m,n,u,v = e
    phi = (m-n, n, m+u-n-v, n+v)
    p,q,r,s = phi
    psi = (s, -q, -r, p)
    left = max(a0, evaluate(phi,b0))
    # Lower boundary. The inverse applies while a < phi(lo).
    cut = min(hi, max(left, evaluate(phi,lo)))
    if cut > left:
        yield left, cut, psi
    if cut < hi or left == hi:
        yield cut, hi, level(lo)
    # Upper boundary. Use the constant while b0 <= phi(a).
    if b0 <= evaluate(phi,hi):
        yield left, hi, level(b0)
    elif b0 >= evaluate(phi,left):
        yield left, hi, phi
    else:
        cut = evaluate(psi,b0)
        yield left, cut, level(b0)
        yield cut, hi, phi


def roots(a,b,c):
    """Exact real roots. Rational coefficients when a != 0."""
    if a:
        d = b*b-4*a*c
        if d >= 0:
            h = root(d)
            yield (-b-h)/(2*a)
            if h:
                yield (-b+h)/(2*a)
    elif b:
        yield -c/b


def candidates(e, d, bounds, rho):
    """Extreme shares, plus possible half shares, on the boundary."""
    endpoints = []
    for left,right,curve in edges(e,d,*bounds):
        p,q,r,s = curve
        k,m = 1-rho, 2*rho-1
        f,g = r-2*p, s-2*q
        # z(a) = (u*a^2+v*a+w) / (i*a^2+j*a+l)
        u,v,w = m*f, m*g+k*f, k*g
        i,j,l = r, s-p, -q
        for a in (left,right):
            b = evaluate(curve,a)
            endpoints.append((a,b))
            yield a,b
        for a in roots(u*j-v*i, 2*(u*l-w*i), v*l-w*j):
            if left < a < right:
                yield a,evaluate(curve,a)
        for a in roots(2*u-i, 2*v-j, 2*w-l):
            if left < a < right:
                yield a,evaluate(curve,a)

    # Vertical edges. Their share varies strictly monotonically with b.
    for a in (min(t[0] for t in endpoints), max(t[0] for t in endpoints)):
        ys = [y for x,y in endpoints if x == a]
        w = 1-rho+(2*rho-1)*a
        if 4*w != 1:
            b = (2*w-a)/(4*w-1)
            if min(ys) < b < max(ys):
                yield a,b


def range_of_rates(q, x, floors=None):
    """Return ((min rate, R), (max rate, R)) or None if incompatible.

    Supply exact integers or fractions for Q, x and both floor values.
    The two witnesses realize the requested endpoints. Call
    realize(q, x, R) for their three miss and mark matrices.
    """
    if len(q) != 4 or len(x) != 4:
        raise ValueError("use 00,01,10,11 order")
    q, x = tuple(map(F,q)), tuple(map(F,x))
    if min(q) <= 0 or rows(q) != (1,1) or not det(q) or not 0 <= min(x) <= max(x) <= 1:
        raise ValueError("require a positive invertible kernel and four probabilities")
    if floors is not None:
        k0,k1 = map(F,floors)
        if min(k0,k1) < HALF or max(k0,k1) > 1:
            raise ValueError("each accuracy floor must be in [1/2,1]")
    c,e,t,d = data(q,x)
    ec = mul(e,c)
    r = min([t/2]+[y/z for y,z in zip(ec,c) if z])
    if not (0 <= t < 2 and d > t-1 and r >= 0 and r*(t-r) >= d
            and min(sub(ec,scale(c,r))) >= 0):
        return None
    lo,b0,a0,hi = directions(c,e,t,d)
    if floors is not None:
        a0 = max(a0, ray_of_mark(stationary(q),k0))
        b0 = min(b0, ray_of_mark(stationary(q),1-k1))
        if hi < a0 or b0 < lo:
            return None
    w = add(e,c)
    rho = stationary(w)
    values = []
    for a,b in candidates(e,d,(lo,b0,a0,hi),rho):
        r = posterior(a,b)
        z = rho*r[0]+(1-rho)*r[2]
        values.append((2*(1-det(w))*z*(1-z),r))
    return min(values, key=lambda v:v[0]), max(values, key=lambda v:v[0])
