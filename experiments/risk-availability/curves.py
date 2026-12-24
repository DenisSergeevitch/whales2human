"""Exact monotone adjustment with probability clipping. All fits use training rows only."""

from bisect import bisect_right
from collections import Counter, defaultdict
from fractions import Fraction as Q
from math import lcm

from samples import gain, groups
from transport import clip, fit_weights, step


def mass(rows):
    n = Counter(r.day for r in rows)
    d = lcm(*n.values())
    return [d // n[r.day] for r in rows], d * len(n) * 225


def charge(a, b, h):
    """Max over s in [h,h+1] of 2*a*s-b*s^2."""
    if not b:
        return 0
    if a <= b * h:
        return (2 * a - b * h) * h
    if a >= b * (h + 1):
        return (2 * a - b * (h + 1)) * (h + 1)
    return Q(a * a, b)


def replay(stats, h):
    # The minimal monotone optimum on one unit interval in shift units of 1/15.
    stack = []
    for i, (linear, curvature, _) in enumerate(stats):
        a, b = linear, curvature
        if b == 0:
            continue
        s = i
        while stack and a * stack[-1][2] < b * stack[-1][1]:
            s, t, u = stack.pop()
            a += t
            b += u
        stack.append((s, a, b))
    out = []
    for i, (start, a, b) in enumerate(stack):
        stop = stack[i + 1][0] if i + 1 < len(stack) else len(stats)
        out.extend([Q(h)] * (start - len(out)))
        out.extend([max(Q(h), min(Q(h + 1), Q(a, b)))] * (stop - start))
    return out + [Q(h)] * (len(stats) - len(out))


def layer_stats(g, h):
    a = b = c = 0
    for cap, u, w in g:
        if cap > h:
            a += u * w
            b += w
        else:
            c += (2 * u - cap) * cap * w
    return a, b, c


def solve(bins):
    """Each level may fall in one of 15 closed unit intervals.
    For each interval append a contiguous block of cue knots. For fixed
    block all unclipped terms are concave quadratics, others constant.
    Keep longer prefixes below h on ties to recover the minimal optimum.
    """
    n = len(bins)
    if not n:
        return 0, []
    # At h=0 a whole prefix can have shift zero.
    prev = [0] * (n + 1)
    traceback = []
    depth = max(c for g in bins for c, _, _ in g)
    for h in range(depth):
        stats = [layer_stats(g, h) for g in bins]
        best = prev.copy()
        cut = list(range(n + 1))
        for start in range(n - 1, -1, -1):
            val = prev[start]
            stack = []
            for i in range(start, n):
                a, b, c = stats[i]
                val += c
                if b:
                    while stack and a * stack[-1][1] < b * stack[-1][0]:
                        u, v, price = stack.pop()
                        a += u
                        b += v
                        val -= price
                    price = charge(a, b, h)
                    stack.append((a, b, price))
                    val += price
                if val > best[i + 1]:
                    best[i + 1] = val
                    cut[i + 1] = start
        traceback.append((h, cut, stats))
        prev = best
    z = [Q(0)] * n
    end = n
    for h, cut, stats in reversed(traceback):
        start = cut[end]
        z[start:end] = replay(stats[start:end], h)
        end = start
    assert z == sorted(z)
    check = sum(
        w * (2 * u - min(s, c)) * min(s, c) for s, g in zip(z, bins, strict=True) for c, u, w in g
    )
    assert check == prev[n]
    return Q(prev[n]), z


def excess(r):
    return r.x


def shift(r):
    return r.adjust(r.z)


def flag(r):
    return r.z


def zero(_r):
    return 0


def assigned(rows, signal, rank):
    x = [signal(r) for r in rows]
    if rank:
        for g in groups(rows):
            keys = sorted(g, key=lambda i: rows[i].e)
            for i, v in zip(keys, sorted(x[i] for i in g), strict=True):
                x[i] = v
    return x


def monotone(rows, signal=excess, rank=False):
    xs = assigned(rows, signal, rank)
    w, den = mass(rows)
    knots = {0: Q(0)}
    total = Q(0)
    for side in (1, -1):
        pool = defaultdict(list)
        for i, (r, x) in enumerate(zip(rows, xs, strict=True)):
            k = int(r.p * 15)
            assert Q(k, 15) == r.p
            if x * side > 0:
                pool[abs(x)].append((15 - k if side == 1 else k, side * (15 * r.y - k), w[i]))
        keys = sorted(pool)
        val, opt = solve([pool[u] for u in keys])
        total += val
        for x, s in zip(keys, opt, strict=True):
            knots[side * x] = side * s / 15
    abscissa = {sign: sorted(abs(x) for x in knots if sign * x >= 0) for sign in (1, -1)}

    def predict(r, x):
        seg = 1 if x >= 0 else -1
        keys = abscissa[seg]
        z = knots[seg * keys[bisect_right(keys, abs(x)) - 1]]
        return clip(r.p + z) - r.p

    assert total / den == gain(rows, [predict(r, x) for r, x in zip(rows, xs, strict=True)])
    return predict, total / den


def offsets(rows, signal=flag):
    """Independent scalar clipped additive adjustments. Prefer smallest magnitude."""
    w, _ = mass(rows)
    shifts = {}
    keys = sorted({signal(r) for r in rows})
    for key in keys:
        choices = [(0, Q(0))]
        for side in (-1, 1):
            data = []
            for r, m in zip(rows, w, strict=True):
                if signal(r) != key:
                    continue
                k = int(15 * r.p)
                data.append((15 - k if side == 1 else k, side * (15 * r.y - k), m))
            value, z = solve([data])
            choices.append((value, side * z[0] / 15))
        shifts[key] = max(choices, key=lambda p: (p[0], -abs(p[1]), -p[1]))[1]

    def predict(r, x):
        return clip(r.p + shifts.get(x, 0)) - r.p

    return predict, shifts


def calibration(rows):
    by = defaultdict(list)
    w, _ = mass(rows)
    for r, m in zip(rows, w, strict=True):
        by[r.p].append((m * r.y, m))
    ps = sorted(by)
    stats = [(sum(e for e, _ in by[p]), sum(t for _, t in by[p]), 0) for p in ps]
    ys = replay(stats, 0)

    def f(r, p):
        return ys[max(0, bisect_right(ps, p) - 1)] - r.p

    return f


def learned(rows, mode):
    if mode == "plain":
        return flag, lambda r, x: step(r, x)
    if mode == "weights":
        w = fit_weights(rows)[1]
        return flag, lambda r, x: step(r, x, w)
    if mode in ("offset", "flag_offset"):
        x = flag if mode == "flag_offset" else zero
        return x, offsets(rows, x)[0]
    if mode not in ("excess", "shift", "rank_excess", "rank_shift"):
        raise KeyError(mode)
    signal = excess if mode.endswith("excess") else shift
    return signal, monotone(rows, signal, mode.startswith("rank_"))[0]


def relative(r):
    # x=|a|−MAD by construction. Both terms are in whole microseconds.
    mad = abs(r.a) - r.x
    if mad <= 0:
        raise ValueError("Nonpositive training scale")
    return Q(r.x, mad)


def single_step(rows, signal=excess):
    """Exact single step, on either side of zero, in units of 1/15."""
    from itertools import groupby

    w, den = mass(rows)
    best = (Q(0), 0, 0, 1)
    for side in (1, -1):

        def key(i, s=side):
            return s * signal(rows[i])

        order = sorted((i for i in range(len(rows)) if key(i) > 0), key=key, reverse=True)
        a = [0] * 15
        b = [0] * 15
        c = [0] * 15
        for threshold, indices in groupby(order, key):
            for i in indices:
                r = rows[i]
                k = int(15 * r.p)
                cap = 15 - k if side == 1 else k
                u = side * (15 * r.y - k)
                for h in range(15):
                    if cap > h:
                        a[h] += w[i] * u
                        b[h] += w[i]
                    else:
                        c[h] += w[i] * (2 * u - cap) * cap
            for h in range(15):
                s = min(Q(h + 1), max(Q(h), Q(a[h], b[h]))) if b[h] else Q(h)
                value = c[h] + (2 * a[h] - b[h] * s) * s
                best = max(best, (value, -s, threshold, side))
    value, negative, threshold, side = best
    delta = Q(-side * negative, 15)

    def predict(r, x):
        return clip(r.p + delta) - r.p if side * x >= threshold else Q(0)

    assert Q(value, den) == gain(rows, [predict(r, signal(r)) for r in rows])
    return predict, (Q(value, den), threshold, delta)
