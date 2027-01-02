"""Bound a continuum of common rules. Floating proposals, exact rational checks."""

from fractions import Fraction as F
from itertools import combinations
from math import gcd

import numpy as np

from forecast import POP, B, T

R = 10**9
B2 = SCALE = B**2
PAIRS = list(combinations(range(5), 2))


def grid(x):
    y = np.maximum(x, 0)
    y = y / y.sum(axis=-1, keepdims=True)
    m = np.rint(R * y).astype(np.int64)
    flat = m.reshape((-1, 5))
    flat[np.arange(len(flat)), flat.argmax(axis=1)] += R - flat.sum(axis=1)
    assert np.all(m >= 0) and np.all(m.sum(axis=-1) == R)
    return m


def tables(c, p):
    """Aggregate integer losses and squared distances for each horizon and group."""
    result = []
    for g in range(4):
        result.append(contribution(c, p, np.flatnonzero(c.panels == g)))
    return np.stack(result, axis=1)


def contribution(c, p, ids):
    """Unnormalized integer terms, additive over disjoint sets of decisions."""
    assert len(ids) * SCALE < 2**63
    j = np.arange(len(c.points))
    on = c.last[ids, None] >= j
    y = (c.first[ids, None] <= j) * B
    z = [a[ids].astype(np.int64) for a in p]
    losses = [(((a - y) ** 2) * on).sum(axis=0) for a in z]
    ds = [(((z[i] - z[k]) ** 2) * on).sum(axis=0) for i, k in PAIRS]
    return np.column_stack([on.sum(axis=0)] + losses + ds)


def oracle(g, d):
    """Search simplex faces. Feasibility and tangent verification are separate."""
    best = np.max(g, axis=1)
    w = np.eye(5)[g.argmax(axis=1)]
    # Restrict the support only for proposing points. The checker considers all vertices.
    for k in range(2, 6):
        for ix in combinations(range(5), k):
            ii = list(ix)
            A = d[:, ii, :][:, :, ii]
            b = g[:, ii]
            # Eliminate the last coefficient and optimize on this affine hull.
            M = A[:, :-1, :-1] - A[:, -1:, :-1] - A[:, :-1, -1:]
            h = b[:, -1, None] - b[:, :-1] - A[:, :-1, -1]
            if k == 2:
                t = np.divide(h, M[:, :, 0], out=np.zeros_like(h), where=np.abs(M[:, :, 0]) > 1e-14)
            else:
                t = (np.linalg.pinv(M, hermitian=True, rcond=1e-11) @ h[:, :, None])[:, :, 0]
            x = np.column_stack([t, 1 - t.sum(axis=1)])
            valid = x.min(axis=1) >= -1e-8
            gains = (b * x).sum(axis=1) + 0.5 * np.einsum("ij,ijk,ik->i", x, A, x)
            change = valid & (gains > best)
            best[change] = gains[change]
            w[change] = 0.0
            w[np.ix_(change, ii)] = x[change]
    return grid(w)


def require(x, what):
    if not x:
        raise ValueError(what)


def psd(A):
    """Exact Schur complements, allowing singular matrices."""
    while A:
        p = A[0][0]
        if p < 0:
            return False
        if p == 0:
            if any(A[0]):
                return False
            A = [v[1:] for v in A[1:]]
        else:
            A = [[p * x - v[0] * y for x, y in zip(v[1:], A[0][1:])] for v in A[1:]]
            div = gcd(*(x for z in A for x in z))
            if div > 1:
                A = [[v // div for v in r] for r in A]
    return True


def parse(row):
    n, *fields = map(int, row)
    require(n > 0 and len(fields) == 15 and all(0 <= z <= n * B2 for z in fields), "loss range")
    dist = [[0] * 5 for _ in range(5)]
    for val, (i, j) in zip(fields[5:], PAIRS):
        dist[i][j] = dist[j][i] = val
    # Twice the Gram matrix of fitted probabilities relative to forecast zero.
    require(
        psd([[dist[0][i] + dist[0][j] - dist[i][j] for j in range(1, 5)] for i in range(1, 5)]),
        "not a squared-distance matrix",
    )
    return n, fields[:5], dist


def dot(w, d):
    return sum(a * b for a, b in zip(w, d))


def numerator(cell, r, x, tangent):
    n, loss, d = cell
    require(
        len(x) == 5 and all(type(t) is int and t >= 0 for t in x) and sum(x) == R, "invalid blend"
    )
    gain = [loss[r] - a for a in loss]
    bonus = sum(x[i] * x[j] * d[i][j] for i, j in PAIRS)
    if tangent:
        # Affine tangent evaluated at each simplex vertex. Its excess over
        # the quadratic is the half-Gram form of the displacement, hence >= 0.
        return [R * R * gain[i] + R * dot(x, d[i]) - bonus for i in range(5)]
    return R * dot(x, gain) + bonus


def bracket(data, c):
    N = len(data)
    r = c["ref"]
    group = list(map(F, c["group"]))
    weights = [F(a["mass"]) for a in c["feasible"]]
    for v in (group, weights):
        require(min(v) >= 0 and sum(v) == 1, "not probability weights")
    require(len(group) == 4 and len(c["tangents"]) == N, "coverage")
    low = []
    for j in range(4):
        u = F(0)
        for w, a in zip(weights, c["feasible"]):
            state = a["state"]
            require(0 <= state < N, "state outside support")
            cell = data[state][j]
            u += w * F(numerator(cell, r, a["blend"], False), R**2 * B2 * cell[0])
        low.append(u)
    high = []
    for block, x in zip(data, c["tangents"]):
        cap = [F(0)] * 5
        for w, cell in zip(group, block):
            for j, k in enumerate(numerator(cell, r, x, True)):
                cap[j] += w * F(k, R**2 * B2 * cell[0])
        high.append(max(cap))
    a, b = min(low), max(high)
    require(0 <= b - a < F(1, 10**7), "unresolved threshold")
    return dict(
        reference=("Self", "Activity")[r],
        lower=str(a),
        upper=str(b),
        low=round(float(a), 12),
        high=round(float(b), 12),
        worst_tangent=high.index(b),
        gap=float("%.7g" % float(b - a)),
    )


def ensemble(c, p, proposed):
    """Tangent at every state against every vertex, plus the primal mixture."""
    return certify(tables(c, p), proposed)


def certify(raw, proposed, references=(0, 1)):
    """Check proposals on specified evaluation sums with no new fits."""
    require(np.all(raw[:, :, 0] > 0), "empty group at a deadline")
    loss = raw[:, :, 1:6] / raw[:, :, 0, None] / SCALE
    D = np.zeros((*loss.shape, 5))
    for z, (i, j) in enumerate(PAIRS, 6):
        D[:, :, i, j] = D[:, :, j, i] = raw[:, :, z] / raw[:, :, 0] / SCALE
    data = [[parse(row) for row in block] for block in raw]
    require(tuple(a["ref"] for a in proposed) == references, "references")
    results = []
    for item in proposed:
        r = item["ref"]
        weights = np.array([float(F(w)) for w in item["group"]])
        g = np.einsum("hgi,g->hi", loss[:, :, r, None] - loss, weights)
        d = np.einsum("hgij,g->hij", D, weights)
        x = oracle(g, d)
        results.append(bracket(data, dict(item, tangents=x.tolist())))
    return results


def shape_pair(c, p, proof, optimistic):
    """Temporal mixtures only. Score the shape vs prefix pair on the two May groups."""
    weight = [F(proof["weights"][g]) for g in POP[2:]]
    pi = {int(i): F(w) for i, w in proof["horizon"].items()}
    require(
        min(weight) >= 0 and sum(weight) == 1 and min(pi.values()) > 0 and sum(pi.values()) == 1,
        "masses",
    )
    gains = []
    distances = []
    for j in (2, 3):
        selected = c.panels == j
        require(int(selected.sum()) * SCALE < 2**63, "overflow")
        u = np.arange(len(c.points))
        known = c.last[selected, None] >= u
        y = c.first[selected, None] <= u
        a = p[3, selected].astype(np.int64)
        b = p[4, selected].astype(np.int64)
        g = (a - b) * (a + b - 2 * B * y)
        if optimistic:
            g += (~(known | y)) * np.maximum(0, 2 * B * (b - a))
            known = np.ones_like(known)
        size = known.sum(axis=0)

        def avg(m):
            return [F(int(v), int(n) * SCALE) for v, n in zip((m * known).sum(axis=0), size)]

        gains.append(avg(g))
        distances.append(avg((a - b) ** 2))
    lower = min(sum(w * values[t] for t, w in pi.items()) for values in gains)
    upper = max(sum(w * v for w, v in zip(weight, s)) for s in zip(*gains))
    require(0 <= upper - lower < F(1, 10**8), "loose May bracket")
    # The same upper bound even when each move is shrunk toward Prefix.
    for i in range(len(c.points)):
        gain = sum(w * v[i] for w, v in zip(weight, gains))
        dist = sum(w * v[i] for w, v in zip(weight, distances))
        if gain >= dist:
            best = gain
        elif gain <= -dist:
            best = 0
        else:
            best = (gain + dist) ** 2 / (4 * dist)
        require(best <= upper, "amplitude")
    return dict(
        individual=[float(max(v)) for v in gains],
        single=float(max(min(v) for v in zip(*gains))),
        lower=str(lower),
        upper=str(upper),
        mixture=float(upper),
    )


def joint_interval(c, p):
    """Half-open and isolated passing states of Timing vs Self in May."""
    ok = np.ones(len(c.points), dtype=bool)
    for j in (2, 3):
        subset = c.panels == j
        known = c.last[subset, None] >= np.arange(len(c.points))
        answer = B * (c.first[subset, None] <= np.arange(len(c.points)))
        losses = [((p[k, subset] - answer) ** 2 * known).sum(axis=0) for k in (0, 2)]
        ok &= losses[0] - losses[1] >= known.sum(axis=0) * (SCALE // 200)
    return dict(
        states=np.flatnonzero(ok).tolist(),
        seconds=sum(dt for dt, yes in zip(c.lengths, ok) if yes) / T,
    )
