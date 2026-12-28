"""A three-way decision from independent calibration means and fresh checks."""
from fractions import Fraction as F
from math import isqrt
from typing import NamedTuple


def radius(k, n):
    """Round sqrt(k/n) upwards to multiples of 1e-12."""
    scale = 10**12
    a = isqrt(k*scale**2 // n)
    return F(a + int(a*a*n < k*scale**2), scale)


class Interval(NamedTuple):
    lo: F
    hi: F

    def __add__(a, b):
        return Interval(a.lo+b.lo, a.hi+b.hi)

    def __sub__(a, b):
        return Interval(a.lo-b.hi, a.hi-b.lo)

    def __mul__(a, b):
        values = [x*y for x in a for y in b]
        return Interval(min(values), max(values))

    def square(a):
        return Interval(0 if a.lo <= 0 <= a.hi else min(x*x for x in a),
                        max(x*x for x in a))


def around(x, half):
    return Interval(max(-1, x-half), min(1, x+half))


def polynomial(means, rho, margin=0, coin_margin=0):
    """Interval for twice lambda times squared covariance. Zero means abstain."""
    u, v, s1, s2 = (around(x, margin) for x in means)
    r = around(rho, coin_margin)
    g = s1-u*v
    h = Interval(1, 1) - u.square() - v.square() + u*v*s1
    if g.lo <= 0 <= g.hi or h.lo <= 0 or h.lo > 4:
        return None
    h = Interval(h.lo, min(4, h.hi))
    return Interval(2, 2)*g.square() - (s1-s2)*(g+h*r)


def sign(box):
    if box is None:
        return 0
    return int(box.lo > 0) - int(box.hi < 0)


def select(calibration_sums, m):
    """Choose from rows of four signed sums before opening any audit block."""
    if not isinstance(m, int) or m < 1 or len(calibration_sums) not in (1, 4):
        return None
    strengths = []
    for row in calibration_sums:
        if len(row) != 4 or any(not isinstance(z, int) or abs(z) > m or (m-z) % 2
                                for z in row):
            return None
        x, y, xy, _ = row
        # The four reconstructed X0,Y1 counts must be nonnegative integers.
        cells = [m+a*x+b*y+a*b*xy for a in (-1, 1) for b in (-1, 1)]
        if min(cells) < 0 or any(c % 4 for c in cells):
            return None
        strengths.append(abs(m*xy-x*y))
    return strengths.index(max(strengths))


def eligible(x, y, ref_x, ref_y):
    """Use two different independent reference units for every candidate."""
    if any(v not in (-1, 1) for v in (x, y, ref_x, ref_y)):
        raise ValueError("screen only complete blocks with signed features")
    return x != ref_x and y != ref_y


def decide(calibration_sums, m, selected, n, screened, verified, positive):
    """Return +1, -1 or 0 (abstention) from counts at the fixed audit target.

    Each acceptance must be verified. Abort at the first uncertain answer.
    Count a positive when X0*Y1*(2*A-1) = +1. Never skip or replace a query.
    Sampling, contrast registration and truthful counts are external assumptions.
    """
    if selected is None or selected != select(calibration_sums, m):
        return 0
    if any(not isinstance(a, int) for a in (selected, n, screened, verified, positive)):
        return 0
    if not (1 <= n == verified <= screened <= 8*n and 0 <= positive <= n):
        return 0
    means = tuple(F(a, m) for a in calibration_sums[selected])
    return sign(polynomial(means, F(2*positive-n, n),
                           radius({1: 12, 4: 15}[len(calibration_sums)], m), radius(9, n)))
