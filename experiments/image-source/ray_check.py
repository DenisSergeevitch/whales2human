"""Synthetic geometry only. Run with python3 -IB ray_check.py."""
from math import cos, dist, hypot, sqrt


def dot(u, v):
    return sum(a*b for a, b in zip(u, v))


def add(u, v, scale=1):
    return tuple(a + scale*b for a, b in zip(u, v))


def unit(u):
    return tuple(a / hypot(*u) for a in u)


def check(k, r=0.006):
    # Distances in travel-time units, c=1, M=1. Smooth, nonparallel lags.
    J = 20*k
    radii = [J, J+1.01, J+2.13][:k]
    foci = [tuple(v if i == j else 0 for j in range(k))
            for i, v in enumerate(radii)]
    zero = (0,)*k
    q = 2*k/J
    vmax = sqrt(k)*r / ((2-r)*(1-q))
    normal = tuple(1/a for a in radii)
    walls = [None] + [(add(s, foci[0], -1), (a*a - J*J)/2)
                      for s, a in zip(foci[1:], radii[1:])]
    tol = 1e-10

    def lag(p, m):
        return cos(r*m/(p+1) + p*2.3)

    def deviation(p, t, sign):
        lo, hi = t-.5, t+.5
        for _ in range(60):
            a = (lo+hi)/2
            if a + sign*lag(p, a)/2 <= t:
                lo = a
            else:
                hi = a
        return sign*lag(p, lo)/2

    def receiver(t, sign):
        y = tuple(deviation(p, t, sign) for p in range(k))
        x = zero
        for _ in range(16):
            x = add(x, tuple(dist(x, s) - a - dy
                             for s, a, dy in zip(foci, radii, y)))
        # Independent solution. Squaring the distance equations gives
        # x = w*|x|^2 - z. Use the smaller root of the resulting quadratic.
        w = tuple(1/(2*a) for a in radii)
        z = tuple(d + b*d*d for b, d in zip(w, y))
        beta = 1 + 2*dot(w, z)
        lam = 2*dot(z, z)/(beta+sqrt(beta**2-4*dot(w, w)*dot(z, z)))
        assert dist(x, tuple(lam*b-d for b, d in zip(w, z))) < tol
        assert hypot(*x) <= sqrt(k)
        if sign == 1:
            x = add(x, normal, 2*(1-dot(x, normal))/dot(normal, normal))
        assert all(abs(dist(x, s)-a-dy) < tol for s, a, dy in zip(foci, radii, y))
        assert all(dot(x, n) < b for n, b in walls[1:])
        return x

    count = 0
    for sign in (-1, 1):
        last = None
        for u in range(-1050, 1051, 7):
            for p, a in enumerate(radii):
                m = u+a
                t = m + sign*lag(p, m)/2
                x = receiver(t, sign)
                if last is not None:
                    t0, x0 = last
                    assert t > t0 and dist(x, x0) <= vmax*(t-t0)+tol
                last = t, x
                length = dist(x, foci[0])
                if p:
                    n, b = walls[p]
                    ray = add(foci[p], x, -1)
                    alpha = (b-dot(x, n))/dot(ray, n)
                    assert 0 < alpha < 1
                    hit = add(x, ray, alpha)
                    for j in range(1, k):
                        wall, cut = walls[j]
                        assert abs(dot(wall, hit)-cut) < tol if j == p else dot(wall, hit) < cut
                    incoming = unit(add(hit, foci[0], -1))
                    outgoing = unit(add(x, hit, -1))
                    ref = add(incoming, n, -2*dot(incoming, n)/dot(n, n))
                    assert dist(ref, outgoing) < tol
                    length = dist(foci[0], hit) + dist(hit, x)
                assert abs(t-length-u) < tol
                count += 1
    print(k, 'paths,', count, 'synthetic arrivals verified')


if __name__ == '__main__':
    check(2)
    check(3)
