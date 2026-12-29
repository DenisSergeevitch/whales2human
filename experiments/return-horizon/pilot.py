"""Account for the failed known-time comparison that motivated this study."""

import runpy
from fractions import Fraction as F
from math import prod

from roster import ORDER, ROOT, TEST

DEN = 10**12


def linear(poly, a, b):
    return [a * poly[0]] + [a * x + b * y for x, y in zip(poly[1:], poly)] + [b * poly[-1]]


def compare(factors, level):
    """Return coefficients of numerator − level × denominator, up to scale."""
    p, q = [level.denominator], [level.numerator]
    m = 0
    for a, b, c, d, y in factors:
        p = linear(p, a, b)
        q = linear(q, c, d)
        m += y
    out = [0] * (2 * len(factors) + 1)
    out[::2] = p
    for i, v in enumerate(q):
        out[i + m] -= v
    return out


def shifted(poly):
    """Coefficients of f(1+t), exact Pascal transform."""
    v = poly[:]
    deg = len(v) - 1
    for k in range(deg):
        for i in range(deg - 1, k - 1, -1):
            v[i] += v[i + 1]
    return v


def scale(poly, point):
    # d^degree * f(t*n/d)
    if not 0 < point:
        raise ValueError("positive finite rational scale required")
    n, d = point.numerator, point.denominator
    u, v = 1, d ** (len(poly) - 1)
    out = []
    for c in poly:
        out.append(u * v * c)
        u *= n
        v //= d
    return out


def witness(factors, point):
    t, h = (point.numerator, point.denominator)
    n = len(factors)
    m = sum(v[-1] for v in factors)
    u = prod(a * h * h + b * t * t for a, b, _, _, _ in factors)
    v = t**m * h ** (n - m) * prod(c * h + d * t for _, _, c, d, _ in factors)
    if v == 0:
        raise ValueError("invalid upper witness")
    return u, v


def prove(events, proof):
    # (a+b x²) / [x^y (c+d x)] is the probability ratio on this outcome.
    factors = []
    for m, p in events:
        b = round(p * DEN)
        a = DEN - b
        assert a > 0 and b > 0
        v = 1 + m.join
        z = 1 if m.y else v
        factors.append((z * a, z * b, v * a, b, m.y))
    x, lo, hi = [F(proof[k]) for k in ("x", "lower", "upper")]
    assert 0 < lo <= hi and hi - lo <= F(1, 10**8)
    num, den = witness(factors, x)
    assert den > 0 and F(num, den) <= hi
    q = scale(compare(factors, lo), x)
    assert min(shifted(q)) >= 0 and min(shifted(q[::-1])) >= 0
    assert lo > 1 or hi < 1
    return lo, hi


def check(folder, weights):
    exp = ROOT / "experiments"
    api = runpy.run_path(str(exp / "mark-odds" / "replay.py"))
    earlier, days = api["dates"](folder, exp / "after-overlap" / "score.py")
    results = {}
    for regime in ("isolated", "all"):
        prev, keys, bounds = [], [], []
        assert len(weights[regime]) == len(TEST)
        for day in ORDER:
            rows, anchors, events, _ = days[day]
            if day in TEST:
                curves = earlier.Clocks(prev, keys, clean=regime == "isolated")
                marks, _ = api["detail"]([(m, curves) for m in events])
                bounds.append(prove(marks, weights[regime][len(bounds)]))
            prev.extend(rows)
            keys.extend(anchors)
        results[regime] = dict(
            lower=float(prod(a for a, b in bounds)),
            upper=float(prod(b for a, b in bounds)),
            dates_above_one=sum(a > 1 for a, b in bounds),
        )
    return results
