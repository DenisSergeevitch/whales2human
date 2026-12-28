"""Identify probabilities from observable population tables in a square block."""
from fractions import Fraction as F
from typing import NamedTuple

from algebra import add, column, diag, identity, inverse, mm, projectors, scale, sub, transpose


class Tables(NamedTuple):
    first: list         # K by 1. Margins use the original denominator and all marks.
    next: list          # 1 by K
    pairs: list         # consecutive
    adjacent: list      # consecutive, and verified adjacent
    lag_two: list       # two retained steps apart


def weights(t):
    """Signed weights for a role or a known calibration on the first mark."""
    row = mm(t.next, inverse(t.adjacent))
    return scale(row, 1/mm(row, t.first)[0][0])


def dynamics(t):
    """True transition in coordinates given by the first mark."""
    eye = identity(len(t.first))
    inv = inverse(t.pairs)
    return add(eye, mm(t.adjacent, inv, sub(mm(t.lag_two, inv), eye)))


def known(t, joint):
    """joint[x][i] = P(first mark x and true role i)."""
    return mm(weights(t), joint), mm(inverse(joint), dynamics(t), joint)


def flows(t, yes):
    """Use a binary response on adjacent pairs. No input success probabilities."""
    a = mm(yes, inverse(t.adjacent))
    groups = projectors(a)
    f, p = weights(t), dynamics(t)
    return {(i, j): mm(f, x, p, y, t.first)[0][0]
            for i, x in groups.items() for j, y in groups.items()}


def binary_range(t, observed, budget):
    """Conservative interval, plus candidate true labels for witness checks.

    observed[x] is P(first mark x and check says role 1).
    budget bounds the total fraction wrong among retained starts.
    Use exactly two roles. Two marks can also represent a partition
    of many symbols. The proof of sharpness uses exactly two marks.
    """
    if len(observed) != 2 or not 0 <= budget <= 1:
        raise ValueError("use two marks and a valid disagreement fraction")
    f = weights(t)[0]
    totals = [x for x, in t.first]
    if any(not 0 <= a <= s for a, s in zip(observed, totals, strict=True)):
        raise ValueError("inconsistent label mass")
    p = dynamics(t)
    k = 2-p[0][0]-p[1][1]  # 1 - lambda
    if not 0 < k <= 2:
        raise ValueError("incompatible with an irreducible binary chain")

    def move(direction):
        remaining, candidate = budget, list(observed)
        for i in sorted(range(2), key=lambda j: -abs(f[j])):
            if not f[i]:
                continue
            up = direction*f[i] > 0
            capacity = totals[i]-observed[i] if up else observed[i]
            transfer = min(remaining, capacity)
            candidate[i] += transfer if up else -transfer
            remaining -= transfer
        return candidate

    def mean(z):
        return mm([f], column(z))[0][0]

    low, high = move(-1), move(1)
    left = max(mean(low), F(0), 1-1/k)
    right = min(mean(high), F(1), 1/k)
    if left > right:
        raise ValueError("no compatible probability in the linear bound")
    points = sorted({left, right, min(right, max(left, F(1, 2)))})
    values = [2*k*x*(1-x) for x in points]
    splits = []
    for x in points:
        width = mean(high)-mean(low)
        h = (x-mean(low))/width if width else 0
        z = [(1-h)*a+h*b for a, b in zip(low, high, strict=True)]
        assert mean(z) == x
        splits.append([[s-b, b] for s, b in zip(totals, z, strict=True)])
    return (left, right), (min(values), max(values)), splits


def current_only(first, g, h, middle, preceding):
    """Current-role emissions, invertible Q. Requires no A by second mark.

    middle holds pair tables separated by a specified middle mark.
    preceding is the joint probability of first mark and adjacency.
    """
    ginv = inverse(g)
    q_star = mm(h, ginv)
    ops = [mm(g, inverse(h), triple, ginv) for triple in middle]
    groups = [identity(len(first))]
    for op in ops:
        parts = projectors(op)
        products = (mm(a, b) for a in groups for b in parts.values())
        groups = [c for c in products if any(any(row) for row in c)]
    if len(groups) != len(first):
        raise ValueError("emissions do not separate the roles")
    joint = transpose([transpose(mm(a, first))[0] for a in groups])
    q = mm(inverse(joint), q_star, joint)
    prob = mm(inverse(joint), preceding)
    qinv = inverse(q)
    r = [x/(1+x-y) for (x,), (y,) in zip(prob, mm(qinv, prob), strict=True)]
    eye = identity(len(first))
    p = inverse(add(eye, mm(diag(r), sub(qinv, eye))))
    return joint, q, r, p
