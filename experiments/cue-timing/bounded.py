"""Bounded-slope fits through zero with deterministic interpolation."""

from bisect import bisect_right
from collections import defaultdict
from fractions import Fraction as Q
from itertools import pairwise

import numpy as np
from scipy.ndimage import maximum_filter1d

from curves import HI, LO, scale, value


def choose(a, lower, upper, offset, side):
    """Among maximizers at this knot prefer smaller magnitude, then value."""
    lo = max(0, lower - offset)
    hi = min(len(a), upper - offset + 1)
    s = a[lo:hi]
    cand = np.flatnonzero(s == s.max()) + (lo + offset)
    k = int(np.searchsorted(cand, 0))
    return min(map(int, cand[max(0, k - 1) : k + 1]), key=lambda v: (abs(v), side * v))


def bounded(rows, d, mono=False):
    """Knot values are represented in units of 1/d microseconds.
    Integer optimality follows from the integral difference constraints
    after subdividing by residuals and clipping breakpoints.
    """
    assert d in (1, 2, 4)
    w, den = scale(rows)
    assert (HI - LO) * d * (den // 1000) < 2**53
    knots = {0: 0}
    optimum = 0
    for side in (-1, 1):
        by = defaultdict(list)
        for i, r in enumerate(rows):
            if r.x * side > 0:
                by[abs(r.x)].append(i)
        trace = []
        prior = 0
        a = np.array([0], dtype=np.int64)
        for x, ids in sorted(by.items()):
            diff = x - prior
            if mono:
                # Max of previous at u in [z-diff,z], using nearest padding
                # only when the window touches its corresponding endpoint.
                a = maximum_filter1d(
                    np.pad(a, (0, diff), mode="edge"), diff + 1, origin=diff // 2, mode="nearest"
                )
            else:
                a = maximum_filter1d(np.pad(a, diff, mode="edge"), 2 * diff + 1, mode="nearest")
            low = 0 if mono else -x
            z = np.arange(low, x + 1, dtype=np.int64)
            for i in ids:
                r = rows[i]
                p = np.clip(d * r.base + side * z, d * LO, d * HI)
                a += w[i] * (d * abs(r.r) - np.abs(p - d * r.y))
            trace.append((x, low, a))
            prior = x
        optimum += int(a.max())
        lower, upper = -prior, prior
        for t in range(len(trace) - 1, -1, -1):
            x, off, a = trace[t]
            z = choose(a, lower, upper, off, side)
            knots[side * x] = side * z
            h = x - (trace[t - 1][0] if t else 0)
            lower = z - h
            upper = z if mono else z + h
    xs = sorted(knots)
    for x, t in pairwise(xs):
        assert abs(knots[t] - knots[x]) <= t - x
        assert not mono or knots[x] <= knots[t]

    def lookup(x):
        i = bisect_right(xs, x)
        if i == 0 or i == len(xs) or x == xs[i - 1]:
            return Q(knots[xs[max(0, i - 1)]], d)
        a, b = xs[i - 1 : i + 1]
        return Q(knots[a] * (b - x) + knots[b] * (x - a), d * (b - a))

    assert value(rows, [lookup(r.x) for r in rows]) == Q(optimum, d)
    return lookup
