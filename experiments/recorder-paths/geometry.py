"""Geometry and controls for candidate caller families. Units km, min."""
from fractions import Fraction
from itertools import combinations
import numpy as np
from scipy.optimize import linprog

SOUND = 90.
# outward shift km, speed km/h, error seconds per time, detection vs emission
PANELS = [(0., 3.7, .001, True), (0., 3.7, .001, False),
          (.1, 14.8, 2., True), (-.05, 3.7, .001, True)]


def positions(data, D):
    """Project receiver locations. No call positions are in the release."""
    labels = np.asarray(data["marks"], int)
    coords = np.column_stack([data["Longitude"], data["Latitude"]])
    if not np.array_equal(np.unique(labels), np.arange(len(D))):
        raise ValueError("Unexpected receiver labels")
    by_site = [np.unique(coords[labels == k], axis=0) for k in range(len(D))]
    if any(len(rows) != 1 for rows in by_site):
        raise ValueError("Inconsistent site coordinates")
    angles = np.deg2rad(np.vstack(by_site))
    midpoint = angles.mean(0)
    sites = (angles - midpoint) * [6371 * np.cos(midpoint[1]), 6371]
    pairwise = np.linalg.norm(sites[:, None] - sites, axis=-1)
    gap = np.max(np.abs(pairwise - D))
    if not gap <= .2:
        raise ValueError(f"Distance discrepancy {gap:.4f} km")
    print(f"max |projected - released distance| {gap:.5f} km")
    return sites


def exact_nearest(sites, ids):
    """Circumcentre by exact solution of the two bisector equations."""
    a, b, c = (sites[i] for i in ids)
    norm = lambda v: sum(q*q for q in v)
    (x, y, p), (u, v, q) = [(2*(z[0]-a[0]), 2*(z[1]-a[1]), norm(z)-norm(a)) for z in (b,c)]
    det = x*v - u*y
    if det == 0:
        return set()
    centre = ((p*v - q*y)/det, (x*q - u*p)/det)
    d = [norm([z[0] - centre[0], z[1] - centre[1]]) for z in sites]
    return {i for i, value in enumerate(d) if value == min(d)}


def cells(sites):
    """Half-plane normals and upper limits at the nearest-site boundaries."""
    result = []
    for i, p in enumerate(sites):
        other = np.delete(sites, i, axis=0)
        normal = other - p
        normal /= np.linalg.norm(normal, axis=1)[:, None]
        result.append((normal, ((other+p)*normal).sum(1)/2))
    return result


def anchors(sites):
    """Enumerate possible common sites of a family, then restrict to two labels."""
    exact = [[Fraction(str(float(z))) for z in row] for row in sites]
    labels = {(i,) for i in range(len(sites))}
    constraints = cells(sites)
    for ids in combinations(range(len(sites)), 3):
        a, b, c = sites[list(ids)]
        U = np.stack((b-a, c-a))
        U /= np.linalg.norm(U, axis=1)[:, None]
        if abs(np.linalg.det(U)) < 1e-10:
            continue
        v = ((np.stack((b,c))+a)*U).sum(1)/2
        x = np.linalg.solve(U, v)
        shared = tuple(i for i,(M,h) in enumerate(constraints) if (M @ x <= h + 1e-8).all())
        if len(shared) > 1 and set(shared) == exact_nearest(exact, ids):
            labels.add(shared)
    pairs = {g for g in labels if len(g)==1}
    for group in labels:
        pairs.update(combinations(group, 2))
    return tuple(np.array([[i in group for group in sorted(panel)] for i in range(len(sites))])
                 for panel in (labels, pairs))


def bounds(sites, shift, verify=True):
    """Project the cells in 360 directions using two active dual constraints."""
    theta = np.deg2rad(np.arange(360))
    U = np.column_stack([np.cos(theta), np.sin(theta)])
    limits = []
    for normals, h in cells(sites):
        h = h + shift
        support = np.full(len(U), np.inf)
        for i, j in combinations(range(len(h)), 2):
            matrix = normals[[i,j]]
            if abs(np.linalg.det(matrix)) < 1e-8:
                continue
            coeff = U @ np.linalg.inv(matrix)
            valid = (coeff >= 0).all(axis=1)
            support[valid] = np.minimum(support[valid], coeff[valid] @ h[[i,j]])
        if verify:
            for k, direction in enumerate(U):
                lp = linprog(-direction, A_ub=normals, b_ub=h, bounds=(None,None), method="highs")
                if lp.status == 3:
                    assert np.isinf(support[k])
                else:
                    assert lp.success and abs(-lp.fun - support[k]) < 1e-5
        limits.append(support)
    right = np.array(limits)
    gaps = (-right[:,None,:] - np.roll(right,180,axis=1)[None,:,:]).max(axis=2)
    return np.maximum(0., gaps - .001)


def motion_table(sites, verify=True):
    gaps = {x:bounds(sites,x,verify) for x in (0., .1, -.05)}
    # For each ordered pair: minimum admissible recorded elapsed time.
    return np.array([gaps[shift] * (60/v - (1/SOUND if heard else 0)) - 2*e/60
                     for shift,v,e,heard in PANELS])


def one_family(times, labels, limit):
    """Violating pairs. One arbitrary bad label must touch all pairs to remove the evidence."""
    i, j = np.triu_indices(len(times), 1)
    bad = abs(times[j] - times[i]) < limit[labels[i], labels[j]]
    if not bad.any():
        return 0, 0
    degree = np.bincount(np.r_[i[bad], j[bad]])
    return 1, int(degree.max() < bad.sum())


def motion_controls(sites, D, limit):
    rng = np.random.default_rng(3511)
    times = np.arange(20.)
    for _ in range(1000):
        start = rng.uniform(sites.min(0), sites.max(0))
        a, speed = rng.uniform(0, 2*np.pi), rng.uniform(0, 3.7)/60
        x = start + speed*times[:,None]*[np.cos(a), np.sin(a)]
        d = np.linalg.norm(x[:,None]-sites, axis=-1)
        assert one_family(times+d.min(1)/SOUND, d.argmin(1), limit) == (0,0)
    near = [np.flatnonzero((r>0)&(r<10)) for r in D]
    walk, alternating = [], []
    for _ in range(1000):
        m = [int(rng.integers(len(D)))]
        for _ in range(9):
            m.append(rng.choice(near[m[-1]]))
        walk.append(one_family(times[:10], np.array(m), limit))
        alternating.append(one_family(times[:10], np.array(m[:2]*5), limit))
    print("conflict / survives one ignored label in 1000",
          "paths 0 0, walks", *np.sum(walk,0), "alternating", *np.sum(alternating,0))
