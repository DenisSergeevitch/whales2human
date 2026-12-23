"""Exact Brier limits for odds multipliers. Python standard library only."""
from fractions import Fraction as F


def roots(p, K, R):
    h = 1 + (K - 1)*p
    return h, R*(h + 1), h + K


def increasing(p, K, R):
    """Increase p before the unique maximum, including where gain is still zero."""
    h, a, b = roots(p, K, R)
    k = K - 1
    L = (1 - 2*p - k*p*p)/(p*(1 - p)*h)
    A, B = 2*L + k/(h + 1), 2*L + k/(h + K)
    return a <= b or A >= 0 or b*B*B > a*A*A


def exceeds(T, lo, hi, K, R):
    """Does the upper enclosure on [lo,hi] exceed T? Exact when lo == hi."""
    h, a, b = roots(hi, K, R)
    if a <= b or hi == 0 or lo == 1:
        return False
    factor = (K - 1)/(R - 1)*(hi*(1 - lo)/h)**2
    c = a + b - T/factor
    return c > 0 and c*c > 4*a*b


def verify(K, R, lower, upper, grid=None):
    if grid:
        intervals = [(p,p) for p in grid]
    else:
        lo, hi = F(0), F(1)
        for _ in range(60):
            p = (lo + hi)/2
            if increasing(p, K, R):
                lo = p
            else:
                hi = p
        intervals = [(lo,hi)]
    return (any(exceeds(lower, a, a, K, R) for a,b in intervals)
            and not any(exceeds(upper, a, b, K, R) for a,b in intervals))


if __name__ == '__main__':
    p604 = [F(i,27) for i in range(1,27)]
    p2 = [F(2*i + 1, 2*n + 2) for n in range(1,11) for i in range(n + 1)]
    for name, k, limit, grid in [
        ('continuous', '1.5', '.001280500424', None),
        ('continuous', '2', '.003719689085', None),
        ('#604', '2', '.003719355063', p604),
        ('#2', '2', '.003705548185', p2),
    ]:
        K, U = F(k), F(limit)
        assert verify(K, K, U-F('1e-12'), U, grid)
        print(name, k, 'gain in (U-1e-12, U], U =', limit)
    for name, k, T, R0, grid in [
        ('#525', '1.5', '.002', '1.614221', None),
        ('#604', '2', '.005', '2.167714', p604),
        ('#2', '2', '.010', '2.897763', p2),
        ('#2 n=10', '2', '.010', '2.921470', p2[-11:]),
        ('#520', '1.5', '.001', '1.454453', None),
    ]:
        K, U, R = F(k), F(T), F(R0)
        assert verify(K, R, 0, U-F('1e-12'), grid)
        assert verify(K, R+F('1e-6'), U, 1, grid)
        print(name, 'minimum true OR in (R, R+1e-6), R =', R0)
