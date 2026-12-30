"""One-sided propagation bounds. All angles are integer hundredths of degrees."""

from fractions import Fraction as Q
from functools import lru_cache
from math import factorial, isqrt
import math


def atan_box(n):
    terms = [Q((-1) ** i, (2 * i + 1) * n ** (2 * i + 1)) for i in range(18)]
    return sum(terms), sum(terms[:-1])


p, q = atan_box(5)
s, t = atan_box(239)
# Machin identity. The first omitted term bounds the alternating error.
PI0 = 16 * p - 4 * t
PI1 = 16 * q - 4 * s
assert Q("3.14159265358979") < PI0 < PI1 < Q("3.14159265358980")


def series(x, odd):
    assert 0 < x < 1
    z = [Q((-1) ** j, factorial(2 * j + odd)) * x ** (2 * j + odd) for j in range(12)]
    return sum(z), sum(z[:-1])


def trig(deg, odd):
    box = [series(v * Q(deg) / 180, odd) for v in (PI0, PI1)]
    return (box[0][0], box[1][1]) if odd else (box[1][0], box[0][1])


M = Q(29, 31)
GRID = 10**9


def sqrt_low(v):
    return Q(isqrt(v.numerator * GRID**2 // v.denominator), GRID)


def sqrt_high(v):
    return sqrt_low(v) + Q(1, GRID)


@lru_cache(None)
def cosine(h):
    """Outward rounded cos bounds, angle in hundredths of a degree."""
    assert 0 <= h <= 18000
    if h in (0, 9000, 18000):
        value = Q(1 - h // 9000)
        return value, value
    if h > 9000:
        a, b = cosine(18000 - h)
        return -b, -a
    z = h if h <= 4500 else 9000 - h
    a, b = trig(Q(z, 100), int(h > 4500))
    return Q((GRID * a) // 1, GRID), Q(-((-GRID * b) // 1), GRID)


def azimuth_penalty(height, error):
    """Upper bound on azimuth displacement of a spherical error cone."""
    if height + error >= 9000:
        raise ValueError("cone contains a pole")
    threshold = cosine(9000 - error)[1] / cosine(height)[0]
    lo, hi = 0, 9000
    while hi - lo > 1:
        middle = (lo + hi) // 2
        if cosine(9000 - middle)[0] >= threshold:
            hi = middle
        else:
            lo = middle
    assert cosine(9000 - hi)[0] >= threshold
    return hi


def slope(cap, ratio):
    p = cosine(cap)[0] * ratio
    assert 0 < p <= 1
    return sqrt_high(1 / (p * p) - 1)


def inputs(A, B, E, Z, error, ratio):
    if max(A, B, E) + error >= 9000:
        return None
    lower = max(0, Z - azimuth_penalty(A, error) - azimuth_penalty(B, error))
    k = -cosine(lower)[1]
    C = min(Q(1), slope(A + error, M) / 2)
    direct = slope(B + error, ratio)
    j = (direct + slope(E + error, ratio)) / 2
    return j, min(j, direct), k, C * j, lower


def at(c, w):
    j, eta, k, loss, _ = c
    if k + w < 0:
        return Q(-10)
    short = 2 * M - loss - w * (1 - M * k)
    rise = min(M * M * (k + w), sqrt_low(loss * loss + M * M * (1 + w * w + 2 * k * w)) - loss)
    long = rise + M * sqrt_low(1 + eta * eta) - sqrt_high(w * w + eta * eta)
    return min(short, long)


@lru_cache(None)
def envelope(A, B, E, Z, error, ratio):
    c = inputs(A, B, E, Z, error, ratio)
    if not c:
        return 0, 0, Q(0), 0
    # No floating-point choice enters the value of the winning certificate.
    value, iw = max((at(c, Q(i, 60)), i) for i in range(61))
    return iw, c[-1], max(value, Q(0)) / c[0], c[0]


def evaluate(box, height, *, error=500, ratio=M, allow=20, budget_ms=52, advance_ms=0):
    A, B, E, Z = (int(box[k]) for k in ("A100", "B100", "E100", "Z100"))
    iw, lower, factor, j = envelope(A, B, E, Z, error, ratio)
    ms = ((factor * height - allow) * 1000) // 1450
    target = int(box["delay_ceiling_ms"]) + budget_ms + advance_ms
    return dict(
        az_min100=lower,
        w60=iw,
        range_lower_m=(height // j if j else 0),
        floor_ms=max(ms, 0),
        margin_ms=max(ms, 0) - target,
        excluded=int(ms > target),
    )


@lru_cache(None)
def coeffs(A, B, Z, i, e, error):
    if max(A, B, i, e) + error >= 9000:
        return None
    az = max(0, Z - azimuth_penalty(A, error) - azimuth_penalty(B, error))
    k = -cosine(az)[1]
    C = min(Q(1), slope(A + error, M) / 2)
    target = slope(B + error, M)
    j = (slope(i + error, M) + slope(e + error, M)) / 2
    return k, C, target, j


def choose(k, loss, eta):
    # Float arithmetic only proposes an index. Any feasible w is valid.
    m = float(M)
    k, loss, eta = map(float, (k, loss, eta))

    def score(i):
        w = i / 60
        if k + w < 0:
            return -math.inf
        short = 2 * m - loss - w * (1 - m * k)
        rise = min(
            m * m * (k + w), math.sqrt(max(0, loss**2 + m * m * (1 + w * w + 2 * w * k))) - loss
        )
        long = rise + m * math.hypot(1, eta) - math.hypot(w, eta)
        return min(short, long)

    return max(range(61), key=score)


@lru_cache(None)
def bound(A, B, Z, old, echo, ms, height, V=20, error=500, unit=20, body=20, late=False):
    terms = coeffs(A, B, Z, old, echo, error)
    if terms is None:
        return (0, 0, 0)
    k, C, target, j = terms
    G = Q(ms + (100 if error == 800 else 52), 1000)
    D = (V * G + unit) * 1450 / (1450 - V)
    mult = 1 / j - D / height
    if mult <= 0:
        return (0, 0, 0)
    effective = 1 / mult
    eta = effective if late else min(target, effective)
    loss = C * effective
    index = choose(k, loss, eta)
    # A proposal on the wrong side of an exact comparison is not accepted.
    if k + Q(index, 60) < 0:
        index = 60
    value = at((effective, eta, k, loss, None), Q(index, 60))
    minimum = (value * height * mult - body) / 1450
    return max(0, (minimum * 1000) // 1), (height * mult) // 1, index
