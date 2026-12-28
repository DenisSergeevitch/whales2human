"""Exact interval clocks with per-boundary allowances. All units in seconds."""
from fractions import Fraction as Q
from itertools import combinations
from math import inf
from typing import NamedTuple


P = Q(1, 5)
DRIFT = Q(1, 50000)


class Point(NamedTuple):
    time: Q        # B time
    offset: Q | None   # A minus B or the unobserved offset in a sweep
    run: int       # ordinal of B recording run


def required(points, p=P):
    """Least p with zero and with arbitrary jumps, least jump at given p."""
    stable = free = jump = Q(0)
    for x, y in combinations(points, 2):
        residual = abs(x.offset-y.offset) - DRIFT*abs(x.time-y.time)
        stable = max(stable, residual/2)
        cuts = abs(x.run-y.run)
        if cuts:
            jump = max(jump, (residual-2*p)/cuts)
        else:
            free = max(free, residual/2)
    return stable, free, jump if free <= p else inf


def project(points, time, run, jump=0, p=P):
    """Projection on A time. Requires a feasible anchor set."""
    bottom, top = -inf, inf
    for hit in points:
        cuts = abs(run-hit.run)
        if jump == inf and cuts:
            continue
        allowance = 2*p + DRIFT*abs(time-hit.time) + (cuts*jump if cuts else 0)
        bottom = max(bottom, time+hit.offset-allowance)
        top = min(top, time+hit.offset+allowance)
    assert bottom <= top
    return bottom, top


def step_limit(points, time, run, x, y, p=P):
    """Greatest jump preserving both inequalities before feasibility screening."""
    lower = upper = -inf
    for hit in points:
        cuts = abs(run-hit.run)
        start = time+hit.offset
        radius = 2*p+DRIFT*abs(time-hit.time)
        a = start-radius-(y-10)
        b = x+10-(start+radius)
        if cuts:
            lower = max(lower, a/cuts)
            upper = max(upper, b/cuts)
        else:
            if a >= 0:
                lower = inf
            if b >= 0:
                upper = inf
    return min(lower, upper)


def propagate(points, jump=0, p=P, target=None):
    """Independent adjacent feasibility sweep, optionally from both ends."""
    ordered = sorted(points, key=lambda x:(x.time, x.run))
    assert all(x.run <= y.run for x,y in zip(ordered, ordered[1:]))

    def sweep(stream):
        begin, end, last = -inf, inf, None
        for obs in stream:
            if last:
                k = abs(last.run-obs.run)
                extent = DRIFT*abs(last.time-obs.time)+(k*jump if k else 0)
                begin -= extent
                end += extent
            if obs.offset is not None:
                begin = max(begin, obs.offset-p)
                end = min(end, obs.offset+p)
                if begin > end:
                    return None
            last = obs
        return begin, end

    if target is None:
        return sweep(ordered) is not None
    t, run = target
    marker = Point(t, None, run)
    left = [x for x in ordered if x.time <= t]
    right = [x for x in reversed(ordered) if x.time > t]
    a = sweep(left+[marker])
    b = sweep(right+[marker])
    if a is None or b is None or max(a[0], b[0]) > min(a[1], b[1]):
        return None
    return t+max(a[0], b[0])-p, t+min(a[1], b[1])+p


def checked(points, time, run, jump=0, p=P):
    span = project(points, time, run, jump, p)
    assert span == propagate(points, jump, p, (time, run))
    return span
