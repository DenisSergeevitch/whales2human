"""Exact continuous clock and distance sets. No external libraries or grid search."""

from dataclasses import dataclass
from fractions import Fraction
from math import lcm


@dataclass(frozen=True)
class Limits:
    c: int = 1500
    h: int = 30
    v: int | None = 3
    ppm: int = 50
    centre: int = 43200
    offset: int = 1


def tight(rect):
    """Compute the tight projections on x, y, p=x+y, m=x−y by elimination.

    All diagonal bounds are even in our units. Horizontal and vertical extrema
    can be half the original diagonal unit. Never round a cut inwards.
    """
    x, X, y, Y, p, P, m, M = rect
    if x > X or y > Y or p > P or m > M:
        return None
    if (p | P | m | M) & 1:
        raise ValueError("odd diagonal")
    a = max(x, p - Y, m + y, (p + m) // 2)
    b = min(X, P - y, M + Y, (P + M) // 2)
    if a > b:
        return None
    c = max(y, p - X, x - M, (p - M) // 2)
    d = min(Y, P - x, X - m, (P - m) // 2)
    e = max(p, x + y, 2 * x - M, 2 * y + m)
    f = min(P, X + Y, 2 * X - m, 2 * Y + M)
    g = max(m, x - Y, 2 * x - P, p - 2 * Y)
    h = min(M, X - y, 2 * X - p, P - 2 * y)
    if c > d or e > f or g > h:
        return None
    return a, b, c, d, e, f, g, h


def intersect(a, b):
    return tight(
        (
            max(a[0], b[0]),
            min(a[1], b[1]),
            max(a[2], b[2]),
            min(a[3], b[3]),
            max(a[4], b[4]),
            min(a[5], b[5]),
            max(a[6], b[6]),
            min(a[7], b[7]),
        )
    )


def expand(region, dx, dy):
    """Minkowski sum with a rectangle on both coordinate axes."""
    x, X, y, Y, p, P, m, M = region
    d = dx + dy
    return x - dx, X + dx, y - dy, Y + dy, p - d, P + d, m - d, M + d


def contains(a, b):
    return (
        a[0] <= b[0]
        and a[1] >= b[1]
        and a[2] <= b[2]
        and a[3] >= b[3]
        and a[4] <= b[4]
        and a[5] >= b[5]
        and a[6] <= b[6]
        and a[7] >= b[7]
    )


def trim(states, path):
    # One candidate per equal reward and retained role mask. A missed containment
    # costs work, while an actual containment is safe regardless of next actions.
    if len(states) < 5:
        return states
    candidates = {}
    keep = {}
    for region, values in states.items():
        key = values[0] if path else values
        old = candidates.get(key)
        if old is not None:
            if contains(old, region):
                continue
            if contains(region, old):
                del keep[old]
        candidates[key] = region
        keep[region] = values
    return keep


def prepare(events, limits):
    """Scale so that all input facets and all rectangle widths are even."""
    q = limits
    rate = Fraction(q.ppm, 10**6)
    unit = 1
    records = []
    prev = None
    for e in events:
        bound = q.c * (q.offset + rate * abs(e.b - q.centre))
        dx = dy = Fraction(0)
        if prev:
            if e.a <= prev.a or e.b <= prev.b:
                raise ValueError("inconsistent time order")
            dx = rate * q.c * (e.b - prev.b)
            if q.v is not None:
                dy = q.v * ((e.a - prev.a) + (1 + rate) * (e.b - prev.b))
        values = (bound, -q.c * e.delay, e.gap, dx, dy)
        unit = lcm(unit, *(v.denominator for v in values))
        records.append((e.key, values))
        prev = e
    unit *= 2
    out = []
    for key, values in records:
        bias, z, depth, dx, dy = (int(v * unit) for v in values)
        h = q.h * unit
        maximum = abs(z) + bias + h
        loose = maximum + bias
        box = (-bias, bias, depth, maximum)
        # a -> x−y near -c*d, b -> x+y near -c*d
        shapes = (
            tight((*box, -loose, loose, z - h, z + h)),
            tight((*box, z - h, z + h, -loose, loose)),
        )
        out.append((key, shapes, dx, None if q.v is None else dy))
    return out, unit


def lift(region, shape, dx, dy):
    if shape is None:
        return None
    if region is None:
        return shape
    if dy is None:
        # With no speed limit only the projection onto the clock survives.
        return tight((max(shape[0], region[0] - dx), min(shape[1], region[1] + dx), *shape[2:]))
    return intersect(expand(region, dx, dy), shape)


def extrema(
    events, objectives, limits=Limits(), include_roles=True, fixed=None, positive_only=False
):
    """All extrema in parallel. Component optima may use different witnesses."""
    data, unit = prepare(events, limits)
    keys = list(objectives)
    size = len(keys)
    # For each reached region keep negative minima and maxima, plus role bits.
    zero = (0,) * (2 * size)
    states = {None: (zero, 0, 0)}
    for j, (k, shapes, dx, dy) in enumerate(data):
        new = {}
        for sign, shape in enumerate(shapes):
            if fixed and k in fixed and fixed[k] != 1 - 2 * sign:
                continue
            if shape is None:
                continue
            weights = tuple(objectives[name].get(k, (0, 0))[sign] for name in keys)
            step = tuple(-x for x in weights) + weights
            for old, (ranges, a, b) in states.items():
                r = lift(old, shape, dx, dy)
                if r is None:
                    continue
                bounds = tuple(x + y for x, y in zip(ranges, step, strict=True))
                bit = (1 << j) if include_roles and (k > 0 or not positive_only) else 0
                seen_a = a | bit if sign == 0 else a
                seen_b = b | bit if sign == 1 else b
                if r in new:
                    prev, u, v = new[r]
                    bounds = tuple(map(max, bounds, prev))
                    seen_a |= u
                    seen_b |= v
                new[r] = (bounds, seen_a, seen_b)
        if not new:
            return None
        states = trim(new, False)
    lohi = tuple(map(max, zip(*(v[0] for v in states.values()))))
    ans = {name: [-lohi[i], lohi[i + size]] for i, name in enumerate(keys)}
    if include_roles:
        a = b = 0
        for _, i, j in states.values():
            a |= i
            b |= j
        ans["role"] = {
            e.key: int(bool(a & (1 << i))) - int(bool(b & (1 << i)))
            for i, e in enumerate(events)
            if e.key > 0 or not positive_only
        }
    return ans


def backtrack(events, objective, sense, limits=Limits(), fixed=None):
    """Return signs and a rational correction attaining one extreme."""
    if sense not in (-1, 1):
        raise ValueError("sense")
    data, unit = prepare(events, limits)
    memo = []
    values = {None: 0}
    for key, shapes, dx, dy in data:
        choices = {}
        for i, shape in enumerate(shapes):
            if fixed and key in fixed and fixed[key] != 1-2*i:
                continue
            if shape is None:
                continue
            for old, value in values.items():
                r = lift(old, shape, dx, dy)
                if r is None:
                    continue
                score = value + sense * objective.get(key, (0, 0))[i]
                if r not in choices or choices[r][0] < score:
                    choices[r] = score, old, 1 - 2 * i
        if not choices:
            return None
        choices = trim(choices, True)
        values = {k: w[0] for k, w in choices.items()}
        memo.append(choices)
    s = max(values, key=values.get)
    best = sense * values[s]
    nx = ny = None
    rx, ry = 0, None
    roles = {}
    shifts = {}
    for (key, _, dx, dy), cache in zip(reversed(data), reversed(memo), strict=True):
        value, old, sign = cache[s]
        roles[key] = sign
        a, b, c, d, e, f, g, h = s
        if nx is not None:
            a, b = max(a, nx - rx), min(b, nx + rx)
            if ry is not None:
                c, d = max(c, ny - ry), min(d, ny + ry)
        a = max(a, e - d, g + c, (e + g) // 2)
        b = min(b, f - c, h + d, (f + h) // 2)
        if a > b:
            raise ValueError("backtracking lost x")
        nx = (a + b) // 2
        c, d = max(c, e - nx, nx - h), min(d, f - nx, nx - g)
        if c > d:
            raise ValueError("backtracking lost y")
        ny = (c + d) // 2
        shifts[key] = Fraction(nx, unit * limits.c)
        rx, ry = dx, dy
        s = old
    return best, roles, shifts
