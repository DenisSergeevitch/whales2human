"""Exact within-cell win areas and common rank-law fitting. Times in seconds."""

import numpy as np
from scipy.optimize import linear_sum_assignment, linprog
from scipy.sparse import eye, hstack, kron, vstack


def rank_times(n, times, hazards, cumulative, probability):
    """Split at each internal conditional rank boundary. Skip flat stretches."""
    levels = -np.log1p(-probability * np.arange(1, n) / n)
    k = np.searchsorted(cumulative, levels, side='right') - 1
    assert np.all(hazards[k] > 0)
    return times[k] + (levels - cumulative[k]) / hazards[k]


def strips(n, times, rates, cum, raw):
    """Integrate ranks on pieces bounded by rate changes and both rank grids."""
    w, c = raw
    # Uniform conditional ranks on each axis. The win region for C is
    # the area below v = F_C(t)/c at u = F_W(t)/w.
    a, b = [rank_times(n, times, r, h, p) for r, h, p in zip(rates, cum, raw)]
    cuts = np.unique(np.r_[times, a, b])
    idx = np.searchsorted(times, cuts[:-1], side='right') - 1
    x, y = rates[:, idx]
    h, k = cum[:, idx] + rates[:, idx] * (cuts[:-1] - times[idx])
    span = np.diff(cuts)
    i, j = [np.searchsorted(edge, cuts[:-1], side='right') for edge in (a, b)]
    du = np.exp(-h) * -np.expm1(-x * span) / w
    # Integral of v du in each piece. v is a normalized exponential CDF.
    share = np.divide(x, x+y, out=np.zeros_like(x), where=x+y > 0)
    integral = (du - np.exp(-h-k) * share * -np.expm1(-(x+y)*span) / w) / c
    return a, i, j, du, integral


def cells(n, times, rates):
    """W and C piecewise-constant rates on a common partition.

    Returns the matrix of conditional C-win chances and cellwise lower and
    upper bounds allowing arbitrary placement within each cell. Additional
    outputs give raw chance of return by 3 and 15, and early win probabilities
    conditional on either starting by 15 under independence.
    """
    assert times[0] == 0 and times[-1] == 15 and 3 in times
    assert rates.shape == (2, len(times)-1) and np.all(rates >= 0)
    cum = np.c_[np.zeros(2), np.cumsum(rates * np.diff(times), axis=1)]
    early = -np.expm1(-cum[:, np.searchsorted(times, 3)])
    raw = -np.expm1(-cum[:, -1])
    w, c = raw
    d = w + c - w*c
    assert d > 0
    total = rates.sum(axis=0)
    flow = np.exp(-cum[:, :-1].sum(axis=0)) * -np.expm1(-total * np.diff(times))
    duration = np.divide(flow, total, out=np.zeros_like(flow), where=total > 0)
    early_wins = rates @ (duration * (times[1:] <= 3)) / d
    if not w*c:
        constant = np.full((n, n), c/d)
        return constant, constant, constant, early, raw, early_wins

    a, i, j, du, integral = strips(n, times, rates, cum, raw)
    # Add the strip from j/n up to v in cell (i,j), plus all complete
    # strips below it. Scaling by n^2 changes area to within-cell chance.
    area = np.zeros((n, n))
    full = np.zeros((n, n))
    np.add.at(area, (i, j), n*n * (integral - du * j / n))
    np.add.at(full, (i, j), n * du)
    area[:, :-1] += np.cumsum(full[:, :0:-1], axis=1)[:, ::-1]
    assert -1e-9 <= area.min() and area.max() <= 1+1e-9
    area = np.clip(area, 0, 1)

    # Monotone boundary at the vertical edges. W rank edges have zero
    # mass even for singular couplings. Widen to allow rounding and ties.
    edges = -np.expm1(-np.interp(np.r_[0., a, 15.], times, cum[1])) / c
    lower = (np.arange(1, n+1) / n < edges[:-1, None] - 1e-10)
    upper = (np.arange(n) / n <= edges[1:, None] + 1e-10)
    assert np.all(area >= lower-1e-9) and np.all(area <= upper+1e-9)
    concrete, low, high = [(c*(1-w) + w*c*m)/d for m in (area, lower, upper)]
    return concrete, low, high, early, raw, early_wins


def solve(low, high, target, symmetric=False, cap=False):
    """Fit two arm fractions. Variables are cell masses and one slack.

    The 'outer' problem allows independent credit between low and high
    per cell and arm. For the actual checkerboard law low == high.
    """
    n = low.shape[-1]
    if symmetric:
        low, high = [(a + a.transpose(0, 2, 1))/2 for a in (low, high)]
    a, b = [v.reshape(2, -1) for v in (low, high)]
    ones = np.ones((1, n))
    eq = vstack([kron(eye(n), ones), kron(ones, eye(n))])
    rhs = np.ones(2*n) / n
    if cap:
        assert np.array_equal(a, b)
        eq = vstack([eq, a])
        rhs = np.r_[rhs, target]
        ub = hstack([eye(n*n), -np.ones((n*n, 1))/(n*n)])
        bound = np.zeros(n*n)
    else:
        ub = np.column_stack([np.vstack([a, -b]), -np.ones(4)])
        bound = np.r_[target, -target]
    solution = linprog(np.r_[np.zeros(n*n), 1], ub, bound,
                       hstack([eq, np.zeros((len(rhs), 1))]), rhs,
                       method='highs', options={'primal_feasibility_tolerance': 1e-10,
                                                'dual_feasibility_tolerance': 1e-10})
    assert solution.success, solution.message
    p = solution.x[:-1].reshape(n, n)
    if symmetric:
        p = (p+p.T)/2
    assert p.min() >= -1e-9
    assert all(abs(p.sum(axis=k)-1/n).max() < 1e-8 for k in (0, 1))
    left, right = a @ p.ravel(), b @ p.ravel()
    gap = max(0, max(left-target), max(target-right))
    if cap:
        # A separate lower bound from the equality multipliers. For any
        # admissible masses, sum(cell_weight * mass) == dual @ rhs.
        dual = solution.eqlin.marginals
        weights = eq.T @ dual
        lower = (dual @ rhs) * n*n / np.maximum(weights, 0).sum()
        upper = p.max() * n*n
        assert gap < 1e-8
    else:
        # Any weighted mean of inequalities gives a lower bound to
        # the largest violation. Minimize that mean via assignment.
        weights = np.maximum(-solution.ineqlin.marginals, 0)
        weights /= max(1., weights.sum())
        cost = (weights @ ub[:, :-1]).reshape(n, n)
        lower = cost[linear_sum_assignment(cost)].mean() - weights @ bound
        upper = gap
    assert abs(lower-upper) < 1e-7, (lower, upper)
    return upper, p, left, None if cap else weights[:2] - weights[2:]
