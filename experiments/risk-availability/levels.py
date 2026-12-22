"""Certified layer relaxation for permutation plus clipped monotone Brier adjustment."""

from fractions import Fraction as Q
from itertools import groupby

import numpy as np
from scipy.optimize import linear_sum_assignment

from curves import clip, excess, mass
from samples import gain, groups


def envelope(lines):
    """Integral of the exact pointwise upper envelope of lines a+bt over [0,1]."""
    candidates = {}
    for a, b in lines:
        if b not in candidates or a > candidates[b]:
            candidates[b] = a
    hull = []
    for b, a in sorted(candidates.items()):
        while hull:
            c, d, h = hull[-1]
            start = Q(c - a, b - d)
            if h is None or start > h:
                break
            hull.pop()
        hull.append((a, b, start if hull else None))
    ans = Q(0)
    for i, (a, b, h) in enumerate(hull):
        lo = max(0, h or 0)
        hi = min(1, hull[i + 1][2] if i + 1 < len(hull) else 1)
        if lo < hi:
            ans += (hi - lo) * (a + Q(b, 2) * (hi + lo))
    return ans


def components(rows, lead, clock):
    """Split at closed prefixes of time-ordered targets."""
    for g in groups(rows):
        if lead is None:
            yield g
            continue
        assert all(getattr(rows[j].q, clock) <= rows[j].q.now for j in g)
        start = 0
        for h, i in enumerate(g):
            if all(getattr(rows[j].q, clock) > rows[i].q.now + lead for j in g[h + 1 :]):
                yield g[start : h + 1]
                start = h + 1


def trans_cost(vals, release):
    """Maximum sum on targets assigned high donors from each prefix of the cue order."""
    layers, n = vals.shape
    if release is None or max(release) == 0:
        return np.sort(vals, axis=1)[:, ::-1]
    if sorted(release) == list(range(n)):
        return vals[:, release]
    dp = np.zeros((layers, n + 1, 1), dtype=np.int64)
    assert n < 1000
    for j in range(n):
        ready = release <= j
        cap1 = np.r_[0, ready.cumsum()][:, None]
        cap0 = int(ready.sum()) - cap1
        h = np.arange(j + 2)
        allow = (h <= cap1) & (j + 1 - h <= cap0)
        nxt = np.full((layers, n + 1, j + 2), -(10**9), dtype=np.int64)
        nxt[:, :, :-1] = dp
        nxt[:, :, 1:] = np.maximum(nxt[:, :, 1:], dp + vals[:, j, None, None])
        nxt[:, ~allow] = -(10**9)
        dp = nxt
    f = dp[:, np.arange(n + 1), np.arange(n + 1)]
    assert (f[:, 0] == 0).all() and (f[:, -1] == vals.sum(axis=1)).all()
    return np.diff(f, axis=1)


def layers(rows, signal=excess, lead=None, clock="now", direction=1):
    """Endpoint maxima, one-sided at the clipping boundaries. On each unit
    interval the straight chord majorizes the maximum of affine functions.
    """
    w, den = mass(rows)
    assert max(w) * len(rows) * 15**2 * 10 < 2**62
    n = len(rows)
    order = sorted(range(n), key=lambda i: direction * signal(rows[i]))
    h = np.arange(-15, 15)[:, None]
    out = np.zeros((30, 2, n), dtype=np.int64)
    for g in components(rows, lead, clock):
        d = sorted(g, key=lambda j: direction * signal(rows[j]), reverse=True)
        p = np.array([int(15 * rows[j].p) for j in g])
        r = np.array([15 * rows[j].y for j in g]) - p
        active = (h + p >= 0) & (h + p < 15)
        coeff = np.stack([2 * (r - h) * active, 2 * (r - h - 1) * active], axis=1)
        release = None
        if lead is not None:
            release = np.searchsorted(
                [rows[j].q.now + lead for j in g], [getattr(rows[j].q, clock) for j in d]
            )
        marg = trans_cost(coeff.reshape(60, len(g)), release)
        out[:, :, d] = marg.reshape(30, 2, len(g)) * w[g[0]]
    keys = []
    vals = []
    for k, ii in groupby(order, key=lambda i: direction * signal(rows[i])):
        keys.append(k)
        vals.append(out[:, :, list(ii)].sum(axis=2))
    mat = np.stack(vals, axis=2)
    return keys, mat, den


def screening(data, anchor=True):
    keys, mat, den = data
    total = 0
    for i, (l, r) in enumerate(mat):
        sl = np.r_[0, l[::-1].cumsum()]
        sr = np.r_[0, r[::-1].cumsum()]
        if i < 15:
            sl -= sl[-1]
            sr -= sr[-1]
        take = slice(None)
        if anchor:
            take = (
                slice(sum(x >= 0 for x in keys), None)
                if i < 15
                else slice(0, sum(x > 0 for x in keys) + 1)
            )
        total += envelope(zip(map(int, sl[take]), map(int, (sr - sl)[take]), strict=True))
    return total / den


def pava_dp(stats):
    """Max sum of integrals of marginal slopes up to m ordered knots.
    stats has one list of concave quadratic coefficients per unit interval.
    The value at the left endpoint of the first interval is allowed.
    """
    from curves import charge, replay

    h0, g0 = stats[0]
    n = len(g0)
    prev = [0]
    for a, b, c in g0:
        prev.append(prev[-1] + c + 2 * a * h0 - b * h0 * h0)
    points = []
    for h, g in stats:
        assert all(b >= 0 and (b or not a) for a, b, _ in g)
        best = prev.copy()
        cut = list(range(n + 1))
        for start in reversed(range(n)):
            val = prev[start]
            stack = []
            for j in range(start, n):
                a, b, c = g[j]
                val += c
                if b:
                    while stack and a * stack[-1][1] < b * stack[-1][0]:
                        u, t, w = stack.pop()
                        val -= w
                        a += u
                        b += t
                    price = charge(a, b, h)
                    stack.append((a, b, price))
                    val += price
                if val > best[j + 1]:
                    best[j + 1] = val
                    cut[j + 1] = start
        points.append((h, cut, g))
        prev = best
    z = [Q(h0)] * n
    end = n
    for h, cut, g in reversed(points):
        start = cut[end]
        if start != end:
            z[start:end] = replay(g[start:end], h)
        end = start
    assert z == sorted(z)
    return Q(prev[n]), z


def optimize(data, anchor=True):
    keys, mat, den = data
    total = Q(0)
    result = {}
    for side in (1, -1) if anchor else (1,):
        if anchor:
            if side == 1:
                sel = [i for i, k in enumerate(keys) if k > 0]
                m = mat[15:, :, :][:, :, sel]
            else:
                sel = [i for i, k in reversed(list(enumerate(keys))) if k < 0]
                m = -mat[:15, :, :][::-1, ::-1, :][:, :, sel]
            left = 0
        else:
            m = mat
            sel = list(range(len(keys)))
            left = -15
        # Integral at 0 is zero. At negative levels subtract the total up to 0.
        value0 = (
            -(m[:-left].sum(axis=(0, 1)) // 2) if left < 0 else np.zeros(len(sel), dtype=np.int64)
        )
        assert np.all(m % 2 == 0)
        stats = []
        for h, (l, r) in enumerate(m, left):
            b = (l - r) // 2
            a = l // 2 + h * b
            c = value0 - (2 * a - b * h) * h
            stats.append((h, list(zip(a.tolist(), b.tolist(), c.tolist(), strict=True))))
            value0 = value0 + (l + r) // 2
        value, z = pava_dp(stats)
        total += value
        for j, u in zip(sel, z, strict=True):
            result[keys[j]] = side * u / 15
    if anchor:
        result[0] = Q(0)
    assert [result[x] for x in keys] == sorted(result[x] for x in keys)
    upper = total / den
    assert upper <= screening(data, anchor)
    return upper, result


def attain(rows, signal, curve, direction, lead, clock):
    """Find a feasible assignment, then verify exact loss and deadlines.
    The numerical solver is *only* used to find a witness, never a bound.
    """
    perm = list(range(len(rows)))
    steps = [curve[direction * signal(r)] for r in rows]
    for bs in components(rows, lead, clock):
        if len(bs) == 1:
            continue
        mat = [
            [
                float((rows[i].y - clip(rows[i].p + steps[j])) ** 2)
                if lead is None or getattr(rows[j].q, clock) <= rows[i].q.now + lead
                else 2 * len(bs) + 1
                for j in bs
            ]
            for i in bs
        ]
        a, b = linear_sum_assignment(mat)
        for i, j in zip(a, b, strict=True):
            perm[bs[i]] = bs[j]
    assert sorted(perm) == list(range(len(rows)))
    for i, j in enumerate(perm):
        assert (rows[i].day, rows[i].key) == (rows[j].day, rows[j].key)
        assert lead is None or getattr(rows[j].q, clock) <= rows[i].q.now + lead
    return gain(rows, [clip(r.p + steps[j]) - r.p for r, j in zip(rows, perm, strict=True)]), perm


def certificate(rows, signal=excess, lead=None, clock="now", direction=1, anchor=True):
    data = layers(rows, signal, lead, clock, direction)
    upper, curve = optimize(data, anchor)
    lower, p = attain(rows, signal, curve, direction, lead, clock)
    assert lower <= upper
    if lead == 0:
        assert lower == upper
    return lower, upper, p, curve
