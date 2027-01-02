"""Exact weekly menus, ratio bounds and costs. No independent-click sampling."""
from fractions import Fraction
from itertools import groupby, product
from typing import NamedTuple

import numpy as np

from search import score


class State(NamedTuple):
    n: int
    d: int
    masks: tuple

    @property
    def cost(self):
        return sum(m.bit_count() for m in self.masks)


def menu(f, leaves):
    # A free switch does not change the result. Leave it off for minimum cost.
    best = {}
    for leaf in leaves:
        key = score(leaf.roster, f.splits)
        if key not in best or (leaf.on.bit_count(), leaf.on) < best[key]:
            best[key] = (leaf.on.bit_count(), leaf.on)
    return [State(n, d, (best[n, d][1],)) for n, d in sorted(best)]


def weekly(data):
    """Combine files without allowing a different choice on a repeated draw."""
    assert [f.week for f, _ in data] == sorted(f.week for f, _ in data)
    result = {}
    for week, rows in groupby(data, key=lambda p: p[0].week):
        choices = [State(0, 0, ())]
        for f, leaves in rows:
            best = {}
            for a, b in product(choices, menu(f, leaves)):
                key = a.n + b.n, a.d + b.d
                value = a.cost + b.cost, a.masks + b.masks
                best[key] = min(best.get(key, value), value)
            choices = [State(n, d, best[n, d][1]) for n, d in sorted(best)]
        result[week] = choices
    return result


def positive_cost(data):
    """Largest D at each cost using only cheapest witnesses per file outcome."""
    dp = {0: State(0, 0, ())}
    for f, leaves in data:
        new = {}
        for (cost, a), b in product(dp.items(), menu(f, leaves)):
            k, d = cost + b.cost, a.d + b.d
            if k not in new or d > new[k].d:
                new[k] = State(a.n + b.n, d, a.masks + b.masks)
        dp = new
    viable = [k for k in dp if dp[k].d > 0]
    if not viable:
        return None, max(s.d for s in dp.values())
    k = min(viable)
    return dp[k], max((s.d for j, s in dp.items() if j < k), default=None)


def draws(k):
    """First row is the point, followed by 4,000 whole-week resamples."""
    assert k > 0
    index = np.random.default_rng(0).integers(0, k, (4000, k))
    rows = np.arange(len(index))[:, None]
    weights = np.zeros((4001, k), dtype=np.int64)
    weights[0] = 1
    np.add.at(weights[1:], (rows, index), 1)
    return weights


def change(d, n):
    return Fraction(25 * int(d), 3 * int(n))


def quantile(d, n, q):
    """Linear percentiles at q/40, using exact integer numerators."""
    values = sorted(change(a, b) for a, b in zip(d, n))
    i, rem = divmod((len(values) - 1) * q, 40)
    return (values[i] * (40 - rem) + values[i+1] * rem) / 40


def fixed(states):
    live = [s for s in states if s.n]
    k = len(live)
    weights = draws(k)
    n, d = (weights @ np.array([(s.n, s.d) for s in live], dtype=np.int64)).T
    return (int(n[0]), int(d[0]), k, change(d[0], n[0]),
            quantile(d[1:], n[1:], 1), quantile(d[1:], n[1:], 39))


def strata(table):
    """Condition on whether each week contributes at least one pair."""
    groups = []
    for row in table.values():
        groups.append([part for part in ([s for s in row if not s.n],
                                         [s for s in row if s.n]) if part])
    yield from product(*groups)


def extreme(panel, weights, sign):
    """Per draw, optimize D - r N in each week. Update r to D / N."""
    live = [row for row in panel if row[0].n]
    assert weights.shape[1] == len(live)
    # |D| <= 12 N. Bound both integer cross products in every row.
    largest = max(int(s.n) for row in live for s in row) * int(weights.sum(1).max())
    assert 24 * largest**2 < 2**63
    n = np.ones(len(weights), dtype=np.int64)
    d = np.zeros_like(n)
    for _ in range(3 + sum(map(len, live))):
        a, b = np.zeros_like(n), np.zeros_like(d)
        point = []
        for row, w in zip(live, weights.T):
            x, y = np.array([(s.n, s.d) for s in row], dtype=np.int64).T
            j = (sign * (n[:, None] * y - d[:, None] * x)).argmax(axis=1)
            a += w * x[j]
            b += w * y[j]
            point.append(row[j[0]])
        assert np.all(a > 0)
        if np.all(b * n == a * d):
            it = iter(point)
            witness = [next(it) if row[0].n else row[0] for row in panel]
            return a, b, witness
        n, d = a, b
    raise AssertionError("ratio search did not converge")


def bounds(table):
    results = {}
    for panel in strata(table):
        active = tuple(w for w, row in zip(table, panel) if row[0].n)
        weights = draws(len(active))
        for sign, q in ((-1, 1), (1, 39)):
            n, d, witness = extreme(panel, weights, sign)
            results[active, sign] = (change(d[0], n[0]), quantile(d[1:], n[1:], q),
                                     witness, n, d)
    return results
