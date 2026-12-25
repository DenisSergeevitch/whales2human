"""Layer certificates. Exact integers throughout the objective and the bounds."""

from dataclasses import dataclass

import numpy as np
from scipy.optimize import linear_sum_assignment

from curves import (
    BAD,
    HI,
    LO,
    check_perm,
    check_shape,
    groups,
    levels,
    scale,
    value,
)


def slopes(rows, targets, a, clip):
    t = a[:, None]
    v = np.array([rows[i].r for i in targets])
    w = np.where(t < v, 1, -1)
    if clip:
        p = t + np.array([rows[i].base for i in targets])
        w[(p < LO) | (p >= HI)] = 0
    return w


def local_changes(rows, targets, a, clip, release=None):
    """Columns ordered by decreasing signed cue. Compute changes in F(k),
    the best total slope at a level if exactly k high donors are active.
    Allowed sets of donors are nested over chronological targets. 'release'
    is the vector of first chronological positions at which donors can enter.
    """
    n = len(targets)
    if n == 1:
        return slopes(rows, targets, a, clip)
    if release is None or max(release) == 0:
        return np.sort(slopes(rows, targets, a, clip), axis=1)[:, ::-1]
    assert len(release) == n
    if sorted(release) == list(range(n)):
        return slopes(rows, [targets[h] for h in release], a, clip)
    # Only local breakpoints affect this block.
    shifts = levels([rows[i] for i in targets], clip)
    loc = np.unique(np.append(shifts, a[0]))
    v = slopes(rows, targets, loc, clip)
    # For each k, a state holds the best sum after h high assignments to
    # the first i targets. The supply of both types constrains h.
    bad = -10000
    assert n < 1000
    dp = np.zeros((len(loc), n + 1, 1), dtype=np.int32)
    for i in range(n):
        status = np.array(release) <= i
        high = np.r_[0, status.cumsum()][:, None]
        low = int(status.sum()) - high
        assert int(status.sum()) >= i + 1
        h = np.arange(i + 2)
        avail = (h <= high) & (i + 1 - h <= low)
        new = np.full((len(loc), n + 1, i + 2), bad, dtype=np.int32)
        new[:, :, :-1] = dp
        new[:, :, 1:] = np.maximum(new[:, :, 1:], dp + v[:, i, None, None])
        new[:, ~avail] = bad
        dp = new
    f = dp[:, np.arange(n + 1), np.arange(n + 1)]
    assert np.all(f[:, 0] == 0) and np.all(f[:, -1] == v.sum(axis=1))
    return np.diff(f, axis=1)[np.searchsorted(loc, a, "right") - 1]


def split(rows, gs, lead, clock, fixed):
    """Each component is (time-sorted targets, donors), possibly after
    fixing edges. No target in the left component can take a donor to the right.
    """
    for g in gs:
        t = [i for i in g if i not in fixed]
        d = [i for i in g if i not in fixed.values()]
        assert len(t) == len(d)
        for i in g:
            if i in fixed:
                assert fixed[i] in g
                if lead is not None and getattr(rows[fixed[i]], clock) > rows[i].now + lead:
                    raise Impossible
                yield [i], [fixed[i]]
        if not t:
            continue
        if lead is None:
            yield t, d
            continue
        d = sorted(d, key=lambda j: getattr(rows[j], clock))
        lo = 0
        for a, i in enumerate(t, 1):
            limit = rows[i].now + lead
            if getattr(rows[d[a - 1]], clock) > limit:
                raise Impossible
            if a == len(t) or getattr(rows[d[a]], clock) > limit:
                yield t[lo:a], d[lo:a]
                lo = a


class Impossible(Exception):
    pass


def optimize(rows, order, grid, changes, sign, anchor):
    """Best relaxed *nested* cut path. k is the number of active donor cues."""
    n = len(rows)
    x = np.array([sign * rows[j].x for j in order])
    total = np.empty((len(grid) - 1, n + 1), dtype=np.int64)
    total[:, 0] = 0
    total[:, 1:] = changes[:, order].cumsum(axis=1)
    total[grid[:-1] < 0] -= total[grid[:-1] < 0, -1, None]
    total *= np.diff(grid)[:, None]
    allow = np.broadcast_to(np.r_[True, x[:-1] != x[1:], True], total.shape).copy()
    if anchor:
        allow[grid[:-1] < 0, : int((x >= 0).sum())] = False
        allow[grid[:-1] >= 0, int((x > 0).sum()) + 1 :] = False
    # The empty interval case is possible in an unclipped all-zero example.
    best = np.zeros(n + 1, dtype=np.int64)
    choices = []
    relaxed = 0
    for a, use in zip(total, allow, strict=True):
        relaxed += int(a[use].max())
        prev = np.maximum.accumulate(best[::-1])[::-1]
        best = np.where(use & (prev != BAD), a + prev, BAD)
        choices.append(best)
    bound = int(best.max())
    assert 0 <= bound <= relaxed
    k = 0
    cuts = []
    for v in reversed(choices):
        k = k + int(v[k:].argmax())
        cuts.append(k)
    correction = np.zeros(n, dtype=np.int64)
    correction[order] = grid[
        np.searchsorted(cuts, np.arange(1, n + 1), side="left") * -1 + len(cuts)
    ]
    z = list(map(int, correction))
    check_shape(rows, z, sign, anchor)
    return bound, z, relaxed


@dataclass
class Limit:
    bound: int
    witness: int
    perm: list
    curve: list
    gaps: list
    relaxed: int


def layer(rows, sign=1, anchor=True, clip=True, lead=None, clock="now", fixed=None, gs=None):
    """An interval, with one concrete curve and matching attaining its lower end."""
    if fixed is None:
        fixed = {}
    if gs is None:
        gs = groups(rows)
    assert len(set(fixed.values())) == len(fixed)
    n = len(rows)
    w, _ = scale(rows)
    grid = levels(rows, clip)
    order = sorted(range(n), key=lambda j: sign * rows[j].x, reverse=True)
    delta = np.zeros((len(grid) - 1, n), dtype=np.int64)
    components = []
    for t, d in split(rows, gs, lead, clock, fixed):
        ds = sorted(d, key=lambda j: sign * rows[j].x, reverse=True)
        release = None
        if lead is not None and len(t) > 1:
            times = [rows[i].now + lead for i in t]
            release = np.searchsorted(times, [getattr(rows[j], clock) for j in ds])
        assert all(w[i] == w[t[0]] for i in t)
        delta[:, ds] = w[t[0]] * local_changes(rows, t, grid[:-1], clip, release)
        components.append((t, ds, release))
    bound, z, relaxed = optimize(rows, order, grid, delta, sign, anchor)
    perm = [None] * n
    gains = np.zeros(n, dtype=np.int64)
    for j, step in enumerate(z):
        lo, hi = sorted([int(np.searchsorted(grid, step)), int(np.searchsorted(grid, 0))])
        gains[j] = (1 if step >= 0 else -1) * (delta[lo:hi, j] @ np.diff(grid[lo : hi + 1]))
    assert int(gains.sum()) == bound
    gaps = []
    for t, ds, release in components:
        if len(t) == 1:
            perm[t[0]] = ds[0]
        else:
            cost = np.array([[rows[i].loss(z[j], clip) for j in ds] for i in t], dtype=np.int64)
            if release is not None:
                cost[np.arange(len(t))[:, None] < release] = 10**11
            a, b = linear_sum_assignment(cost)
            for u, v in zip(a, b, strict=True):
                perm[t[u]] = ds[v]
        actual = sum(int(w[i]) * (abs(rows[i].r) - rows[i].loss(z[perm[i]], clip)) for i in t)
        gap = int(gains[ds].sum()) - actual
        assert gap >= 0
        if gap:
            gaps.append((gap, t, ds))
    check_perm(rows, perm, lead=lead, clock=clock)
    assert all(perm[i] == j for i, j in fixed.items())
    witness = value(rows, [z[j] for j in perm], clip)
    assert witness + sum(g[0] for g in gaps) == bound
    return Limit(bound, witness, perm, z, sorted(gaps, reverse=True), relaxed)
