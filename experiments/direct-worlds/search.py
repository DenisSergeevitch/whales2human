"""Optional proposals. Only proof.py decides feasibility.

Force the relevant cubic controls onto the bisector of two ray origins.
This makes distances agree exactly throughout a piece. The linear
program approximates the remaining common lag in metres.
"""
import json
import sys
from fractions import Fraction as F
from itertools import product
from math import sqrt
from pathlib import Path

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix

from sample import CLOCK, MU, overlaps, samples
from proof import limits

STEP = 250  # ms on clock A


def basis(t, j0):
    v = float(t)/STEP
    j = int(v)
    u = v-j
    w = ((1-u)**3, 4-6*u*u+3*u**3, 1+3*u+3*u*u-3*u**3, u**3)
    return [(j-j0+k, a/6) for k, a in enumerate(w)]


def setup(p):
    if p.first == 2092:
        sources = [[-436000, -900000, 16000], [-436000, 900000, 16000]]
        use_b = [b for a, b in overlaps(p)]
        echoes = [set(), {2101}]
        axes = ((.56, .56, .56), (.50, .76, .40))
    else:
        sources = [[-1000000, 0, 601500], [-1000000, -598500, 60000]]
        use_b = [2163, 2166, 2168, 2172, 2174, 2176, 2179, 2181,
                 2182, 2186, 2191, 2198, 2200, 2202, 2204, 2206]
        echoes = [{2163, 2166, 2168, 2179, 2181, 2182, 2186}, set()]
        axes = ((.57,)*3, (.58,)*3)
    rays = [{i for i, (a, _) in enumerate(p.marks) if a[1] in rows} for rows in echoes]
    return sources, use_b, rays, axes


def bisectors(p, sources, use_b, rays, third):
    """Where a plane applies save y/z as a reduced exact fraction."""
    j0, _ = limits(p, STEP)
    (a, b, c), (d, e, f) = sources
    assert a == d and a*a+b*b+c*c == d*d+e*e+f*f
    slopes = [{}, {}]
    for i, pair in enumerate(p.marks):
        added = third and pair[0][1] == 2184
        if not added and pair[0][1] not in set(use_b) | {p.first+2}:
            assert all(i not in r for r in rays)
            continue
        for side, (mark, (offset, q)) in enumerate(zip(pair, CLOCK)):
            ratio = F(f+c if i in rays[side] else f-c, b-e)
            if added:
                ratio = F(1, 3)
            for delta in (-MU, MU):
                j = (offset+q*(mark[0]+delta))//STEP-j0
                for k in range(j, j+4):
                    assert slopes[side].get(k, ratio) == ratio
                    slopes[side][k] = ratio
    return slopes


def propose(p, third=False):
    sources, use_b, rays, axes = setup(p)
    j0, j1 = limits(p, STEP)
    n = j1-j0+1
    slopes = bisectors(p, sources, use_b, rays, third)
    bounds, costs, rows, cols, values, rhs = [], [], [], [], [], []

    def var(lo, hi, cost=0):
        bounds.append((lo, hi))
        costs.append(cost)
        return len(bounds)-1

    def limit(terms, value):
        for k, w in terms:
            if w:
                rows.append(len(rhs))
                cols.append(k)
                values.append(w)
        rhs.append(value)

    def tube(terms, center, width):
        for sign in (-1, 1):
            limit([(k, sign*w) for k, w in terms]+[(width, -1)], sign*center)

    residual = var(0, 3 if third else (2.6 if p.first == 2092 else 2), 1)
    error = var(0, .997, .01)
    vel = var(0, 4.96, .01)
    acc = var(0, 1.975, .01)
    extent = var(0, 19.995, .0001)
    x = [var(-10, 10) for _ in range(n)]
    z = [[var(.005, 200) for _ in range(n)] for _ in range(2)]
    y = [[var(-32, 32) if j not in slopes[s] else z[s][j] for j in range(n)] for s in range(2)]

    def vec(j, side, u):
        return [(x[j], u[0]*(2*side-1)), (y[side][j], float(slopes[side].get(j, 1))*u[1]),
                (z[side][j], u[2])]

    for side, ((k0, data), (b, q)) in enumerate(zip(p.pressure, CLOCK)):
        for k, sample in enumerate(data, k0):
            tube([(z[side][j], w) for j, w in basis(b+q*k*100, j0)], float(sample)/1000, error)

    # Outer approximation for separation, component bounds for motion.
    for order in range(3):
        normals = []
        for j in range(3):
            for sign in (-1, 1):
                normals.append((np.eye(3)[j]*sign, 1 if order == 0 else axes[order-1][j]))
        if order == 0:
            for j, k in product([-1, 1], repeat=2):
                normals.extend([(np.array([j, k, 0])/sqrt(2), 1), (np.array([j, 0, k])/sqrt(2), 1)])
        for side in range(2 if order else 1):
            for j in range(n-order):
                for normal, val in normals:
                    if order == 0:
                        terms = vec(j, 1, normal)+vec(j, 0, -normal)
                        limit(terms+[(extent, -val)], 0)
                    else:
                        diff = (-1, 1) if order == 1 else (1, -2, 1)
                        terms = [pair for h, u in enumerate(diff) for pair in vec(j+h, side, normal*u)]
                        bound = vel if order == 1 else acc
                        limit(terms+[(bound, -val*(STEP/1000)**order)], 0)

    # Linearize the stationary-source ranges near observed depth and
    # zero horizontal coordinates. The certificates use actual ranges.
    for i, pair in enumerate(p.marks):
        terms = []
        lag = 1.5*float(CLOCK[1][0]+CLOCK[1][1]*pair[1][0]-pair[0][0])
        for side, (mark, (b, q)) in enumerate(zip(pair, CLOCK)):
            sign = 2*side-1
            t = mark[0]
            src = np.array(sources[0])/1000
            if i in rays[side]:
                src[2] *= -1
            k0, data = p.pressure[side]
            ref = np.array([0, 0, float(data[t//100-k0])/1000])
            distance = np.linalg.norm(ref-src)
            g = (ref-src)/distance
            terms.extend(term for j, w in basis(b+q*t, j0) for term in vec(j, side, sign*w*g))
            lag -= sign*(distance-ref@g)
        tube(terms, lag, residual)

    mat = coo_matrix((values, (rows, cols)), shape=(len(rhs), len(bounds))).tocsr()
    sol = linprog(costs, A_ub=mat, b_ub=rhs, bounds=bounds, method='highs-ipm')
    if not sol.success:
        raise RuntimeError('Numerical search failed. No exclusion. '+sol.message)
    coded = []
    for s in range(2):
        yy = np.array([float(slopes[s].get(j, 1))*sol.x[y[s][j]] for j in range(n)])
        points = np.column_stack(((2*s-1)*sol.x[x], yy, sol.x[z[s]]))
        pp = np.rint(points*10**7).astype(int).tolist()
        for j, v in slopes[s].items():
            k = round(pp[j][2]/v.denominator)
            pp[j][1] = k*v.numerator
            pp[j][2] = k*v.denominator
        coded.append(pp)
    obj = dict(first=p.first, step_ms=STEP, limit_m=20, use_B=sorted(use_b), patterns=['ABAB', 'ABBA'],
               direct_mm=sources, single_mm=sources[0], returns=[sorted(r) for r in rays])
    if third:
        # Rotate (y,z) of A by the 3-4-5 triangle. Its bisector has y = z/3.
        obj['third_mm'] = [-1000000, 360900, 481200]
    obj['controls_tenth_um'] = coded
    return obj


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    directory = Path(sys.argv[2])
    directory.mkdir(exist_ok=False)
    for case in samples(sys.argv[1]):
        obj = propose(case)
        (directory/f'{case.first}.json').write_text(json.dumps(obj, separators=(',', ':'))+'\n')
        if case.first == 2173:
            obj = propose(case, third=True)
            (directory/'2173-third.json').write_text(json.dumps(obj, separators=(',', ':'))+'\n')
