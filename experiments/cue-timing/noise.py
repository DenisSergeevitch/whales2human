"""Simultaneous row-wise perturbations of derived cues and targets.
The context, neighbour bank and eligible-case list are frozen.
"""

from bisect import bisect_left
from dataclasses import replace
from fractions import Fraction as Q
from itertools import product

import numpy as np

from curves import BAD, HI, LO, scale


def choices(rows, xerr, yerr, anchor):
    """Sufficient list of target endpoint assignments for increasing f.
    For nonnegative corrections take the high target, for negative take
    the low target. Only intervals straddling the base can be ambiguous.
    """
    assert xerr >= 0 and yerr >= 0
    a = [max(LO, r.y - yerr) - r.base for r in rows]
    b = [min(HI, r.y + yerr) - r.base for r in rows]
    default = []
    pending = []
    for i, r in enumerate(rows):
        if a[i] >= 0:
            default.append(b[i])
        elif b[i] <= 0:
            default.append(a[i])
        elif anchor and r.x - xerr >= 0:
            default.append(b[i])
        elif anchor and r.x + xerr <= 0:
            default.append(a[i])
        else:
            pending.append(i)
            default.append(a[i])
    pending.sort(key=lambda i: rows[i].x)
    yield default
    # Before the first high target all choices are low. Beyond its right
    # endpoint no subsequent interval can use a strictly negative adjustment.
    # A zero adjustment gives zero gain for either endpoint.
    for j, i in enumerate(pending):
        m = j + 1
        while m < len(pending) and rows[pending[m]].x - rows[i].x < 2 * xerr:
            m += 1
        for flags in product((0, 1), repeat=m - j - 1):
            v = default.copy()
            for k in pending[j:]:
                v[k] = b[k]
            for k, f in zip(pending[j + 1 : m], flags, strict=True):
                if not f:
                    v[k] = a[k]
            yield v


def endpoint(rows, xerr, targets, anchor, recover=False):
    """Clip the predictions separately, not the input intervals."""
    w, _ = scale(rows)
    events = {0: []} if anchor else {}
    points = {0, *targets}
    for i, r in enumerate(rows):
        events.setdefault(r.x - xerr, []).append((i, 1))
        events.setdefault(r.x + xerr, []).append((i, -1))
        points.update((LO - r.base, HI - r.base))
    grid = np.array(sorted(points), dtype=np.int64)
    scores = np.zeros(len(grid), dtype=np.int64)
    keys = sorted(events)
    hist = []
    for u in keys:
        scores = np.maximum.accumulate(scores)
        for i, sg in events[u]:
            b = rows[i].base
            error = np.clip(grid, LO - b, HI - b) - targets[i]
            scores -= w[i] * np.maximum(sg * error, 0)
        if anchor and u == 0:
            scores[grid != 0] = BAD
        if recover:
            hist.append(scores)
    gain = int(w @ np.abs(targets)) + int(scores.max())
    if recover:
        vals = []
        n = len(grid)
        for v in reversed(hist):
            k = int(v[:n].argmax())
            vals.append(int(grid[k]))
            n = k + 1
        vals.reverse()
        assert vals == sorted(vals)
        verify(rows, xerr, targets, anchor, keys, vals, gain)
    return gain


def verify(rows, xerr, targets, anchor, keys, vals, gain):
    """Give an explicit rational input and check every attained loss."""
    w, _ = scale(rows)
    selected = {Q(0): 0} if anchor else {}
    score = 0
    for i, r in enumerate(rows):
        lo = bisect_left(keys, r.x - xerr)
        hi = bisect_left(keys, r.x + xerr)
        z = min(vals[hi], max(vals[lo], targets[i]))
        j = bisect_left(vals, z, lo, hi + 1)
        if vals[j] == z:
            u = Q(keys[j])
        else:
            assert lo < j <= hi
            u = keys[j - 1] + Q((z - vals[j - 1]) * (keys[j] - keys[j - 1]), vals[j] - vals[j - 1])
        assert abs(u - r.x) <= xerr
        assert selected.setdefault(u, z) == z
        actual = min(HI, max(LO, r.base + z)) - r.base
        score += int(w[i]) * (abs(targets[i]) - abs(actual - targets[i]))
    assert [selected[x] for x in sorted(selected)] == sorted(selected.values())
    assert score == gain


def joint(rows, xerr, yerr, anchor=True):
    # The primary inputs are integer microseconds. For an optional fractional
    # cue use the exact rational coordinate, including the represented float,
    # before adding tolerances or interpolating between knots.
    if any(not isinstance(r.x, int) for r in rows):
        rows = [replace(r, x=Q(r.x)) for r in rows]
    xerr = Q(xerr)
    if not isinstance(yerr, int):
        raise TypeError("Target tolerance must be in integer microseconds.")

    best, count, profile = BAD, 0, None
    for targets in choices(rows, xerr, yerr, anchor):
        raw = endpoint(rows, xerr, targets, anchor)
        count += 1
        if raw > best:
            best, profile = raw, targets
    assert all(
        abs(t - r.r) <= yerr and LO <= t + r.base <= HI for t, r in zip(profile, rows, strict=True)
    )
    assert endpoint(rows, xerr, profile, anchor, True) == best
    return best, count


def sensitivity(rows, anchor):
    den = scale(rows)[1]
    cache = {}

    def run(x, y):
        if (x, y) not in cache:
            cache[x, y] = joint(rows, x, y, anchor)
        return cache[x, y][0]

    samples = {}
    for e in (0, 500, 1000):
        samples[e] = dict(x=run(e, 0) / den, y=run(0, e) / den, both=run(e, e) / den)
    lo, hi = 0, 2000
    assert run(lo, lo) < 2 * den <= run(hi, hi)
    while hi > lo + 1:
        mid = (lo + hi) // 2
        if run(mid, mid) >= 2 * den:
            hi = mid
        else:
            lo = mid
    assert run(lo, lo) < 2 * den <= run(hi, hi)
    return dict(
        samples=samples,
        first_us=hi,
        denominator=den,
        boundary=[
            dict(us=e, raw=run(e, e), gain_ms=run(e, e) / den, profiles=cache[e, e][1])
            for e in (lo, hi)
        ],
    )
