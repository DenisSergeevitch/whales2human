"""Sharp instantaneous joint acceleration cost and a filtered necessary test."""
from dataclasses import dataclass
from itertools import combinations
from math import asin, cos, radians, sin

import numpy as np

G, CAP, TOL = 9.81, 2 / 9.81, 1e-7


def budget(beta, eta):
    """Raw norm and joint thresholds in units of g. beta is in degrees."""
    s = (1 + cos(radians(beta))) / 2
    t = (1 - s + eta) / s
    norm = CAP/s + t
    return norm, norm + 2*sin(asin(min(1, t))/2)


def field(m):
    """Addition in field.md. Angular aperture 10 degrees, fractional error 1%."""
    b = lengths(m)
    r = b.max()/b.min()
    eta = max(0., (r*cos(radians(10))-1)/(r+1))
    return r, eta, reject(r, 1.01/(cos(radians(10))-.01))


def lengths(v):
    return np.sqrt(np.einsum('ij,ij->i', v, v))


def project(a, m):
    d = m / lengths(m)[:, None]
    return np.column_stack((np.einsum('ij,ij->i', a, d), lengths(np.cross(a, d))))


@dataclass
class Certificate:
    indices: tuple
    weights: np.ndarray
    center: np.ndarray
    lower: float
    upper: float


def support(points, q, ids):
    """Return a lower bound from nonnegative weights on 1 to 3 rows."""
    p, r = points[list(ids)], q[list(ids)]
    if len(ids) < 3:
        weights = r
    else:
        # Equal losses mean equal distances from x in the original problem.
        # x is the circumcenter of the three points, y=(1-J^2)x.
        diff = p[1:] - p[0]
        try:
            rel = np.linalg.solve(2*diff, np.sum(diff**2, axis=1))
            x = p[0] + rel
            if x @ x == 0:
                return None
            y = (1 - (rel @ rel)/(x @ x))*x
            uv = np.linalg.solve(diff.T, y-p[0])
        except np.linalg.LinAlgError:
            return None
        weights = np.r_[1-uv.sum(), uv] * r**2
        if np.min(weights) < 0:
            return None
    # Even if the proposed weights are suboptimal, minimization of the
    # weighted mean squared loss gives a lower bound on the squared maximum.
    weights = weights/weights.sum()
    b = weights/r**2
    y = (b @ p)/b.sum()
    loss = np.sqrt(b @ np.sum((p-y)**2, axis=1))
    return Certificate(ids, weights, y, loss, float('inf'))


def solve(u):
    """Keep a support, add its worst violator and solve the <=4 point problem."""
    q = lengths(u)
    assert len(u) and q.min() > 0 and np.isfinite(q).all()
    cert = support(u, q, (0,))
    for _ in range(100):
        residuals = lengths(u-cert.center)/q
        i = int(np.argmax(residuals))
        cert.upper = residuals[i]
        if cert.upper - cert.lower < 1e-10:
            assert cert.lower <= cert.upper + 1e-12
            return cert
        pool = cert.indices + (i,)
        candidates = (support(u, q, ids) for k in (2, 3) for ids in combinations(pool, k))
        cert = max((s for s in candidates if s is not None), key=lambda s: s.lower)
    raise ArithmeticError('no tight certificate')


def floors(u):
    q = lengths(u)
    theta = np.arctan2(u[:, 1], u[:, 0])
    norm = np.ptp(q)/(q.max() + q.min())
    direction = sin(np.ptp(theta)/2)
    cert = solve(u)
    assert cert.upper >= max(norm, direction)-1e-10
    return norm, direction, cert


def reject(value, threshold):
    if abs(value-threshold) <= TOL:
        raise ArithmeticError('abstain and inspect boundary')
    return int(value > threshold)
