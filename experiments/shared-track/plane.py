"""Necessary tests for one path behind one fixed reflection.

Performed by: @weals-theater with OpenAI Codex. Independent coordinate-box
implementation after T-4504. Ordinary floating point, not directed rounding.
"""
from itertools import combinations
import numpy as np

SLACK = 1e-7
T = 10.0 * (np.arange(6) - 1)
FOUR = tuple((k, k + 1, k + 2) for k in range(4))
ALL = tuple(combinations(range(6), 3))


def contrasts(triples):
    """Weight the two same-parity observations to the time of the third."""
    rows = []
    for triple in triples:
        i, j, k = triple
        if i % 2 != k % 2:
            if i % 2 == j % 2:
                j, k = k, j
            else:
                i, j = j, i
        assert i % 2 == k % 2
        w = np.zeros(6)
        w[i] = (T[k] - T[j]) / (T[k] - T[i])
        w[k] = 1.0 - w[i]
        w[j] = -1.0
        cost = abs((T[j] - T[i]) * (T[j] - T[k])) / 2
        rows.append((w, cost, i % 2 == j % 2))
    return tuple(np.array(col) for col in zip(*rows))


def constraints(triples, raw, radius, acceleration):
    """Return same-parity violation, pairs of centres and summed tolerances."""
    weights, cost, same = triples
    caps = np.abs(weights) @ radius + acceleration * cost
    residual = weights[same] @ raw
    failed = np.any(np.linalg.norm(residual, axis=1) > caps[same] + SLACK)
    w = weights[~same]
    # Reorient every equality with P on the left and Q on the right.
    coeff = w * w[:, ::2].sum(axis=1, keepdims=True)
    return failed, coeff[:, ::2] @ raw[::2], -coeff[:, 1::2] @ raw[1::2], caps[~same]


def verify(x, y, b, normal, offset):
    assert abs(normal @ normal - 1) < 1e-12
    reflected = y - 2 * (y @ normal - offset)[:, None] * normal
    assert np.all(np.linalg.norm(x - reflected, axis=1) <= b + 1e-6)


def solve(x, y, b, limit=65536):
    """Return 'reject', 'unknown' or 'pass' (a common plane for these tests).

    For g = axis + s*e + t*f in a local orthonormal basis, a common w
    must satisfy ||d_i x g||^2 + (a_i.g - w)^2 <= b_i^2 ||g||^2.
    Use outward boxes on each coordinate of d_i x g before bounding w.
    """
    d = x - y
    b = b + SLACK
    sizes = np.linalg.norm(d, axis=1)
    anchor = np.argmax(sizes / b)
    mag, tol = sizes[anchor], b[anchor]
    if mag <= tol:
        return 'unknown'
    axis = d[anchor] / mag
    e = np.eye(3)[np.argmin(abs(axis))]
    e = e - axis * (e @ axis)
    e /= np.linalg.norm(e)
    basis = np.array([axis, e, np.cross(axis, e)])
    origin = x[anchor] + y[anchor]
    a = (x + y - origin) @ basis.T
    D, E, F = (d @ basis.T).T
    width = tol / np.sqrt((mag - tol) * (mag + tol))
    centers = np.zeros((1, 2))
    corners = np.array([[-1, -1], [-1, 1], [1, -1], [1, 1]])

    def positive_square(z, margin):
        return np.maximum(abs(z) - margin, 0) ** 2

    for depth in range(23):
        if len(centers) > limit:
            return 'unknown'
        s, t = centers[:, 0:1], centers[:, 1:2]
        projection = a[:, 0] + s * a[:, 1] + t * a[:, 2]
        first, second, third = E*t - F*s, F - D*t, D*s - E

        def overlap(h):
            # Boxwise lower bound on cross-product norm and upper
            # bound on both the scaled tolerance and offset range.
            square = 1 + (abs(s) + h)**2 + (abs(t) + h)**2
            lower = positive_square(first, h * (abs(E) + abs(F)))
            lower += positive_square(second, h * abs(D))
            lower += positive_square(third, h * abs(D))
            room = b**2 * square - lower
            side = np.sqrt(np.maximum(room, 0)) + h * (abs(a[:, 1]) + abs(a[:, 2]))
            lo = (projection - side).max(axis=1)
            hi = (projection + side).min(axis=1)
            return np.logical_and(room.min(axis=1) >= 0, hi >= lo), (lo + hi) / 2

        hits, offsets = overlap(0.0)
        if hits.any():
            row = hits.argmax()
            g = np.r_[1, centers[row]] @ basis
            scale = np.linalg.norm(g)
            n = g / scale
            c = (offsets[row] + origin @ g) / (2 * scale)
            verify(x, y, b - SLACK, n, c)
            return 'pass'
        keep, _ = overlap(width)
        if not keep.any():
            return 'reject'
        if depth == 22 or 4 * int(keep.sum()) > limit:
            return 'unknown'
        width *= 0.5
        centers = (centers[keep, None] + width * corners).reshape(-1, 2)
    raise AssertionError('excluded by depth check')
