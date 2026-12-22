"""Exact integer upper bounds under two different budgets.

The search relaxes cross-layer consistency. Its reported values are certified
maxima only when matched by an explicit feasible solution, checked separately.
"""

from collections import Counter
from dataclasses import dataclass
from functools import lru_cache

import numpy as np

from curves import (
    BAD,
    check_perm,
    fit,
    groups,
    levels,
    one_exchange,
    scale,
    timing,
    transform,
    value,
)
from layers import optimize, slopes


def future_marginals(v, ranks, cap):
    """v: level by time, ranks: cue ranks in time order (0 = largest).
    At local cut h write D = #active assigned - #active supplied, on
    each time prefix. An assignment with at most m forward looks satisfies
    max(D)-min(D) <= m. For each possible lower limit -a, do a path DP.
    """
    n = len(ranks)
    status = np.array(ranks)[:, None] < np.arange(n + 1)
    vec, ix = np.unique(v, axis=0, return_inverse=True)
    old = vec @ status
    out = []
    assert 2 <= n < 1000 and cap > 0
    for m in range(1, min(cap, n // 2) + 1):
        # (level, local cut, a, D+a). Start and finish at D=0.
        dp = np.full((len(vec), n + 1, m + 1, m + 1), -10000, dtype=np.int32)
        a = np.arange(m + 1)
        dp[:, :, a, a] = 0
        for i, active in enumerate(status):
            c = vec[:, i, None, None, None]
            new = dp + active[None, :, None, None] * c
            new[:, active, :, :-1] = np.maximum(new[:, active, :, :-1], dp[:, active, :, 1:])
            new[:, ~active, :, 1:] = np.maximum(new[:, ~active, :, 1:], dp[:, ~active, :, :-1] + c)
            dp = new
        current = dp[:, :, a, a].max(axis=2)
        out.append(current - old)
        old = current
    inc = np.stack(out, axis=-1)
    assert inc.min() >= 0
    # Any binary set can be realized with min(h,n-h) disjoint swaps.
    if cap >= n // 2:
        assert np.array_equal(old[:, 1:], np.sort(vec, axis=1)[:, ::-1].cumsum(axis=1))
    return inc[ix, 1:-1, :]


def swap_marginals(v, ranks, cap):
    """At h, one transposition can replace at most one active row."""
    n = len(ranks)
    seq = v[:, np.argsort(ranks)]
    limit = min(n // 2, cap)
    m = np.zeros((len(v), n - 1, limit), dtype=np.int64)
    for h in range(1, n):
        low = np.sort(seq[:, :h], axis=1)
        high = np.sort(seq[:, h:], axis=1)[:, ::-1]
        b = min(h, n - h, limit)
        m[:, h - 1, :b] = np.maximum(high[:, :b] - low[:, :b], 0)
    return m


@dataclass
class Certificate:
    numerator: int
    nodes: int
    allocation: dict


class Budget:
    def __init__(self, rows, cap, kind):
        assert kind in ("swaps", "future") and cap > 0
        assert len({r.x for r in rows}) == len(rows)
        self.rows = rows
        self.cap = cap
        self.kind = kind
        self.groups = groups(rows)
        self.order = sorted(range(len(rows)), key=lambda i: rows[i].x, reverse=True)
        rank = np.argsort(self.order)
        self.w, self.den = scale(rows)
        self.grid = levels(rows, True)
        self.slopes = slopes(rows, list(range(len(rows))), self.grid[:-1], True)
        self.delta = self.slopes * self.w
        self.increments = {}
        # At each global cut take the cap largest available marginal bonuses.
        # This is only a screen. The allocation below is fixed across layers.
        a = len(self.grid) - 1
        n = len(rows)
        top = np.zeros((a, n + 1, cap), dtype=np.int64)
        method = swap_marginals if kind == "swaps" else future_marginals
        for b, g in enumerate(self.groups):
            if len(g) < 2:
                continue
            local = np.argsort(np.argsort(rank[g]))
            ids = np.sort(rank[g])
            part = method(self.slopes[:, g], local, cap) * int(self.w[g[0]])
            if not np.any(part):
                continue
            self.increments[b] = (ids, part)
            for h in range(len(g) - 1):
                lo, hi = int(ids[h] + 1), int(ids[h + 1] + 1)
                v = top[:, lo:hi, :]
                bonus = np.broadcast_to(part[:, h, None, :], (a, hi - lo, part.shape[2]))
                top[:, lo:hi, :] = np.sort(np.concatenate((v, bonus), axis=2), axis=2)[:, :, -cap:]
        self.screen = top.sum(axis=2)

    def bounds(self, anchor):
        """Search all allocations of each budget by branch and bound.

        Independent cuts per layer are allowed. Independent choice of
        marginal items (even skipping earlier ones) is also allowed.
        A maximum of the relaxed problem upper-bounds every real assignment.
        """
        base = np.c_[
            np.zeros(len(self.grid) - 1, dtype=np.int64), self.delta[:, self.order].cumsum(axis=1)
        ]
        neg = self.grid[:-1] < 0
        base[neg] -= base[neg, -1, None]
        if anchor:
            x = np.array([r.x for r in self.rows])
            base[neg, : int((x >= 0).sum())] = BAD
            base[~neg, int((x > 0).sum()) + 1 :] = BAD
        v = base.max(axis=1)
        null = int(v @ np.diff(self.grid))
        gap = base - v[:, None]
        # A cut unable to beat the zero-budget maximum can be discarded.
        i, j = np.where(gap + self.screen > 0)
        items = []
        for b, (ids, part) in self.increments.items():
            h = np.searchsorted(ids, j, side="left")
            active = (h > 0) & (h < len(ids))
            vals = np.zeros((len(i), part.shape[2]), dtype=np.int64)
            vals[active] = part[i[active], h[active] - 1, :]
            for m in range(vals.shape[1]):
                if vals[:, m].any():
                    items.append((b, m, vals[:, m]))
        if not items:
            return [Certificate(null, 1, {}) for _ in range(self.cap + 1)]
        layers, starts = np.unique(i, return_index=True)
        width = np.diff(self.grid)[layers]
        penalty = gap[i, j]
        relaxed = self.screen[i, j]

        def score(a):
            return int(np.maximum(0, np.maximum.reduceat(a, starts)) @ width)

        items.sort(key=lambda item: score(np.minimum(item[2], penalty + relaxed)), reverse=True)
        # Upper at a search node: each remaining point may spend the whole
        # remaining budget on its own preferred items in the suffix.
        m = len(items)
        suffix = np.zeros((m + 1, self.cap + 1, len(i)), dtype=np.int64)
        for t in reversed(range(m)):
            suffix[t, 1:] = np.maximum(suffix[t + 1, 1:], suffix[t + 1, :-1] + items[t][2])

        def run(limit):
            best = Certificate(null, 0, {})

            def dfs(t, left, cur, path):
                best.nodes += 1
                upper = null + score(cur + suffix[t, left])
                if upper <= best.numerator:
                    return
                if left == 0 or t == m:
                    best.numerator = upper
                    best.allocation = dict(Counter(path))
                    return
                b, _, bonus = items[t]
                dfs(t + 1, left - 1, cur + bonus, path + [b])
                # Nonnegative bonuses: if every remaining item fits,
                # including all of them dominates exclusion.
                if m - t > left:
                    dfs(t + 1, left, cur, path)

            dfs(0, limit, penalty, [])
            return best

        return [run(k) for k in range(self.cap + 1)]

    def candidate(self, allocation, anchor):
        """Try the prefix marginals and a single common curve for a witness."""
        changes = self.delta.copy()
        for b, cap in allocation.items():
            ids, part = self.increments[b]
            f = part[:, :, :cap].sum(axis=2)
            cols = np.array(self.order)[ids]
            changes[:, cols] += np.diff(np.pad(f, ((0, 0), (1, 1))), axis=1)
        _, z, _ = optimize(self.rows, self.order, self.grid, changes, 1, anchor)
        return z


def best_forward(rows, g, z, cap):
    """One late donor makes one cyclic shift along a chronological subsequence.
    For multiple late donors use exact subset DP on the small selected groups.
    """
    n = len(g)
    cost = [[rows[i].loss(z[j]) for j in g] for i in g]
    if cap == 1:
        best = 0
        perm = list(range(n))
        for start in range(n):
            gain = [0] * n
            paths = [[] for _ in range(n)]
            paths[start] = [start]
            for j in range(start + 1, n):
                gain[j], i = max((gain[i] + cost[j][j] - cost[j][i], i) for i in range(start, j))
                paths[j] = paths[i] + [j]
                score = gain[j] + cost[start][start] - cost[start][j]
                if score > best:
                    best = score
                    perm = list(range(n))
                    for a, t in enumerate(paths[j]):
                        perm[t] = paths[j][a - 1]
        return [g[j] for j in perm]
    assert n <= 16

    @lru_cache(None)
    def recurse(used, remaining):
        t = used.bit_count()
        if t == n:
            return 0, ()
        options = []
        for j in range(n):
            if (used >> j) & 1 or (j > t and remaining == 0):
                continue
            score, tail = recurse(used | (1 << j), remaining - int(j > t))
            options.append((score + cost[t][j], (g[j],) + tail))
        return min(options, default=(10**12, ()))

    return recurse(0, cap)[1]


def make_chain(budget, cap, cert, anchor):
    rows = budget.rows
    z = budget.candidate(cert.allocation, anchor)
    perm = list(range(len(rows)))
    for b, limit in cert.allocation.items():
        g = budget.groups[b]
        for i, j in zip(g, best_forward(rows, g, z, limit), strict=True):
            perm[i] = j
    check_perm(rows, perm)
    assert timing(rows, perm)["future"] <= cap
    score = value(rows, [z[j] for j in perm])
    assert score == cert.numerator
    return perm


def certificates(rows):
    budgets = {}
    for kind in ("swaps", "future"):
        model = Budget(rows, 6, kind)
        for anchor in (True, False):
            label = "zero" if anchor else "free"
            b = model.bounds(anchor)
            budgets[kind, label] = b
            if kind == "future":
                chain = make_chain(model, 6, b[6], anchor)
                assert timing(rows, chain)["future"] == 6
                budgets["chain", label] = chain
    out = {}
    for anchor in (True, False):
        label = "zero" if anchor else "free"
        perm = list(range(len(rows)))
        den = scale(rows)[1]
        record = []
        for k in range(8):
            data = transform(rows, perm)
            g = fit(data, anchor=anchor).numerator
            costs = timing(rows, perm)
            check_perm(rows, perm)
            assert costs["future"] <= k
            item = dict(k=k, swap_witness=g, swap_gain_ms=g / den, usage=costs)
            if k <= 6:
                swap = budgets["swaps", label][k]
                future = budgets["future", label][k]
                assert swap.numerator == g
                if k < 6:
                    assert future.numerator == g
                item.update(
                    swap_upper=swap.numerator,
                    swap_nodes=swap.nodes,
                    future_upper=future.numerator,
                    future_nodes=future.nodes,
                    future_gain_ms=future.numerator / den,
                )
                if k == 6:
                    item["chain_usage"] = timing(rows, budgets["chain", label])
            record.append(item)
            if g >= 2 * den:
                break
            all_swaps, change = one_exchange(data, anchor)
            if k == 0:
                item["checked_single_exchanges"] = len(all_swaps)
            perm = [perm[j] for j in change]
        assert record[-1]["swap_witness"] >= 2 * den > record[-2]["swap_upper"]
        assert record[6]["future_upper"] >= 2 * den > record[5]["future_upper"]
        out[label] = dict(
            denominator=den, first_k_swaps=record[-1]["k"], first_k_future=6, curve=record
        )
    return out
