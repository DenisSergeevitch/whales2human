"""Integer data model, local checks and exact one-dimensional L1 optimization."""

from __future__ import annotations

from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from itertools import combinations, groupby
from math import lcm

import numpy as np

LO, HI = 15000, 600000
BAD = -(1 << 59)


@dataclass(frozen=True)
class Case:
    day: str
    block: tuple
    now: int
    raw: int
    x: int
    base: int
    y: int
    repeat: int
    clear: bool = True

    @property
    def r(self):
        return self.y - self.base

    def loss(self, step, clip=True):
        pred = self.base + step
        if clip:
            pred = min(HI, max(LO, pred))
        return abs(self.y - pred)


def groups(rows):
    ix = defaultdict(list)
    for i, r in enumerate(rows):
        ix[r.day, r.block].append(i)
    return [sorted(g, key=lambda i: rows[i].now) for g in ix.values()]


def scale(rows):
    dates = Counter(r.day for r in rows)
    m = lcm(*dates.values())
    d = len(dates) * m * 1000
    if 4 * d * (HI - LO) // 1000 >= -BAD:
        raise OverflowError("Unsafe int64 objective")
    return np.array([m // dates[r.day] for r in rows], dtype=np.int64), d


def value(rows, steps, clip=True):
    w, _ = scale(rows)
    return sum(
        int(a) * (abs(r.r) - r.loss(s, clip)) for a, r, s in zip(w, rows, steps, strict=True)
    )


def levels(rows, clip):
    grid = {0, *(r.r for r in rows)}
    if clip:
        grid.update(e - r.base for r in rows for e in (LO, HI))
    return np.array(sorted(grid), dtype=np.int64)


def match(rows, direction=1):
    """Rank witness, optimal for L1 before clipping."""
    perm = list(range(len(rows)))
    for g in groups(rows):
        targets = sorted(g, key=lambda i: rows[i].r)
        donors = sorted(g, key=lambda i: direction * rows[i].x)
        for i, j in zip(targets, donors, strict=True):
            perm[i] = j
    return perm


def transform(rows, perm):
    return [replace(r, x=rows[j].x) for r, j in zip(rows, perm, strict=True)]


def history(rows):
    perm = list(range(len(rows)))
    for g in groups(rows):
        for h, i in enumerate(g):
            perm[i] = sorted(g[: h + 1], key=lambda j: rows[j].x)[h // 2]
    return perm


def check_perm(rows, perm, reuse=False, lead=None, clock="now"):
    assert len(perm) == len(rows)
    for g in groups(rows):
        if reuse:
            assert {perm[i] for i in g} <= set(g)
        else:
            assert sorted(perm[i] for i in g) == sorted(g)
        if lead is not None:
            assert all(getattr(rows[perm[i]], clock) <= rows[i].now + lead for i in g)


def timing(rows, perm):
    gaps = [rows[j].now - r.now for r, j in zip(rows, perm, strict=True)]
    raw = [rows[j].raw - r.now for r, j in zip(rows, perm, strict=True)]
    changed = [rows[j].x != r.x for r, j in zip(rows, perm, strict=True)]
    return dict(
        moved=sum(i != j for i, j in enumerate(perm)),
        changed=sum(changed),
        future=sum(d > 0 for d in gaps),
        future_raw=sum(d > 0 for d in raw),
        max_lead_us=max(0, max(gaps)),
        max_raw_lead_us=max(0, max(raw)),
    )


def audit(rows):
    gs = groups(rows)
    pairs = [(i, j) for g in gs for i, j in combinations(g, 2)]
    assert all(r.raw <= r.now and LO <= r.y <= HI and LO <= r.base <= HI for r in rows)
    t = [rows[j].now - rows[i].now for i, j in pairs]
    a = [rows[j].raw - rows[i].now for i, j in pairs]
    assert min(t) > 0 and min(a) > 0
    return dict(
        n=len(rows),
        blocks=len(gs),
        singleton=sum(len(g) == 1 for g in gs),
        distinct_cues=len(set(r.x for r in rows)),
        eligible_pairs=len(pairs),
        available_later_raw=sum(d <= 0 for d in a),
        min_lead_us=min(t),
        min_raw_us=min(a),
        min_own_raw_margin_us=min(r.now - r.raw for r in rows),
    )


@dataclass(frozen=True)
class Fit:
    numerator: int
    steps: tuple


def table(rows, grid, clip):
    w, _ = scale(rows)
    b = np.array([r.base for r in rows])[:, None]
    y = np.array([r.y for r in rows])[:, None]
    p = b + grid
    if clip:
        p = np.clip(p, LO, HI)
    return (np.abs(b - y) - np.abs(p - y)) * w[:, None]


def fit(rows, sign=1, anchor=True, clip=True):
    """Max gain DP, ties resolved towards 0 from the outermost cue (#499)."""
    assert sign in (1, -1)
    grid = levels(rows, clip)
    scores = table(rows, grid, clip)
    z = np.zeros(len(rows), dtype=np.int64)
    total = 0
    for side in (-1, 1) if anchor else (1,):
        xs = [i for i, r in enumerate(rows) if not anchor or sign * side * r.x > 0]

        def key(i, side=side):
            return side * sign * rows[i].x

        order = [list(block) for _, block in groupby(sorted(xs, key=key), key)]
        if not anchor:
            sel = np.arange(len(grid))
        elif side == 1:
            sel = np.flatnonzero(grid >= 0)
        else:
            sel = np.flatnonzero(grid <= 0)[::-1]
        prev = np.zeros(len(sel), dtype=np.int64)
        trace = []
        for g in order:
            cur = scores[g[0], sel] if len(g) == 1 else scores[g].sum(axis=0)[sel]
            prev = np.maximum.accumulate(prev) + cur
            trace.append(prev)
        total += int(prev.max())
        k = len(sel)
        for g, a in zip(order[::-1], trace[::-1], strict=True):
            j = int(a[:k].argmax())
            z[g] = int(grid[sel[j]])
            k = j + 1
    steps = tuple(map(int, z))
    assert total == value(rows, steps, clip)
    check_shape(rows, steps, sign, anchor)
    return Fit(total, steps)


def check_shape(rows, steps, sign=1, anchor=True):
    t = {0: 0} if anchor else {}
    for r, z in zip(rows, steps, strict=True):
        assert t.setdefault(sign * r.x, z) == z
    assert [t[x] for x in sorted(t)] == sorted(t.values())


def step_predict(rows, steps):
    """Use the nearest observed knot no farther from zero."""
    d = {r.x: s for r, s in zip(rows, steps, strict=True)}
    assert d.setdefault(0, 0) == 0
    keys = {side: sorted([side * x for x in d if side * x >= 0]) for side in (-1, 1)}

    def fn(x):
        side = 1 if x >= 0 else -1
        a = keys[side]
        return d[side * a[bisect_right(a, abs(x)) - 1]]

    return fn


def one_exchange(rows, anchor=True, sign=1):
    """Enumerate all within-block transpositions. Prefix/suffix DP saves work."""
    assert len({r.x for r in rows}) == len(rows)
    ix = sorted(range(len(rows)), key=lambda i: sign * rows[i].x)
    inv = {p: i for i, p in enumerate(ix)}
    grid = levels(rows, True)
    mat = table(rows, grid, True)[ix]
    valid = np.ones_like(mat, dtype=bool)
    if anchor:
        for j, i in enumerate(ix):
            x = sign * rows[i].x
            if x <= 0:
                valid[j, grid > 0] = False
            if x >= 0:
                valid[j, grid < 0] = False
    n = len(rows)
    left = np.zeros((n + 1, len(grid)), dtype=np.int64)
    right = left.copy()
    for j in range(n):
        left[j + 1] = np.maximum.accumulate(np.where(valid[j], left[j] + mat[j], BAD))
    for j in reversed(range(n)):
        right[j] = np.maximum.accumulate(np.where(valid[j], right[j + 1] + mat[j], BAD)[::-1])[::-1]
    assert left[n, -1] == right[0, 0] == fit(rows, sign, anchor).numerator
    stats = []
    for g in groups(rows):
        for u, v in combinations(g, 2):
            i, j = sorted((inv[u], inv[v]))
            a = np.maximum.accumulate(np.where(valid[i], left[i] + mat[j], BAD))
            for h in range(i + 1, j):
                a = np.maximum.accumulate(np.where(valid[h], a + mat[h], BAD))
            z = int(np.max(a + np.where(valid[j], mat[i], BAD) + right[j + 1]))
            stats.append((z, u, v))
    best, u, v = max(stats)
    perm = list(range(n))
    perm[u], perm[v] = v, u
    assert fit(transform(rows, perm), sign, anchor).numerator == best
    return stats, perm
