"""Propose trajectories. Only the exact checks decide."""
import json
import sys
from fractions import Fraction as F
from math import cos, pi, sin
from pathlib import Path

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix

from sample import CLOCK, selected
from geometry import choose, grid


def polygon(n=8):
    for k in range(n):
        theta = (2*k+1)*pi/n
        yield cos(theta)/cos(pi/n), sin(theta)/cos(pi/n)


def propose(p, positive, radius, echo=False, h=250, pad=.020, delta=499, clock=CLOCK):
    j0, j1 = grid(p, h, clock)
    size = j1-j0+1
    limits, costs, row, col, val, rhs = [], [], [], [], [], []

    def var(lo, hi, cost=0):
        limits.append((lo, hi))
        costs.append(cost)
        return len(costs)-1

    def bound(terms, limit):
        for k, w in terms:
            row.append(len(rhs))
            col.append(k)
            val.append(w)
        rhs.append(limit)

    def weights(t):
        step = float(t)/h
        i = int(step)
        u = step-i
        nums = ((1-u)**3, 4-6*u**2+3*u**3, 1+3*u+3*u*u-3*u**3, u**3)
        return [(i-j0+k, w/6) for k, w in enumerate(nums)]

    inverse = radius is None
    if inverse:
        minimum = var(4.00001, 4.00001)
        offset = var(3.13, 5, 1)
    else:
        minimum = var(0, 20, -1)
    vel = var(0, 4.98, .0001)
    accel = var(0, 1.995, .0001)
    err = var(0, .999, .001)
    x = [var(.001, 10) for _ in range(size)]
    depths = [[var(.01, 30) for _ in range(size)] for side in range(2)]
    for z, (k, data), (b, q) in zip(depths, p.pressure, clock):
        for j, sample in enumerate(data, k):
            for sign in (-1, 1):
                bound([(z[i], a*sign) for i, a in weights(b+q*100*j)]+[(err, -1)],
                      sign*float(sample)/1000)
        for order, coeff, budget in ((1, (-1, 1), vel), (2, (1, -2, 1), accel)):
            for j in range(size-order):
                for u, v in polygon():
                    terms = [(c[j+k], a*t) for c, a in ((x, u), (z, v)) for k, t in enumerate(coeff)]
                    bound(terms+[(budget, -(h/1000)**order)], 0)
    for j in range(size):
        bound([(x[j], -2), (minimum, 1)], 0)
        for u, v in polygon(16):
            bound([(x[j], 2*u), (depths[0][j], v), (depths[1][j], -v)], 19.995)

    B, Q = clock[1]
    correction = F(delta, 1000)
    for pair in p.marks:
        line = pair[0][1]
        if line in positive:
            # Set reception at each end of a's local window, estimate
            # emission by subtracting travel time at the trial distance.
            # Upper slant from a early / b late, lower from a late / b early.
            for sign in (-1, 1):
                t = pair[0][0]-sign*correction
                u = B+Q*(pair[1][0]+sign*correction)
                g = float(u-t)*1.5
                guess = 3.3 if inverse else radius
                a, b = weights(float(t)-guess/1.5), weights(u)
                dx = [(x[j], w) for j, w in a+b]
                dz = [(depths[0][j], -w) for j, w in a]+[(depths[1][j], w) for j, w in b]
                if sign == 1:
                    for cx, cz in polygon(32):
                        terms = [(j, w*cx) for j, w in dx]+[(j, w*cz) for j, w in dz]
                        if inverse:
                            bound(terms+[(offset, -1-cx)], g-pad)
                        else:
                            bound(terms, radius+g+radius*cx-pad)
                else:
                    terms = [(j, -w) for j, w in dx]
                    if inverse:
                        bound(terms+[(offset, 2)], -g-pad)
                    else:
                        bound(terms, -radius-(radius+g)-pad)
        else:
            t, u = choose(pair, positive, correction, clock)
            a, b = weights(t), weights(u)
            if echo and line == 2186:
                terms = [(z[j], -w) for z, tag in zip(depths, (a, b)) for j, w in tag]
            else:
                terms = [(x[j], -w) for j, w in a+b]
            bound(terms, -abs(float(u-t)*1.5)-.002)
    mat = coo_matrix((val, (row, col)), shape=(len(rhs), len(costs))).tocsr()
    sol = linprog(costs, A_ub=mat, b_ub=rhs, bounds=limits, method='highs-ipm')
    if not sol.success:
        raise RuntimeError(sol.message)
    print('echo', echo, 'step', h, 'objective terms', sol.x[:4], flush=True)
    controls = np.column_stack([sol.x[v] for v in (x, *depths)])
    if inverse:
        radius = sol.x[offset]
    return dict(echo=echo, step=h, offset_um=int(round(radius*10**6)), adjustment_us=delta,
                controls_um=np.rint(controls*10**6).astype(int).tolist())


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    p, positive = selected(sys.argv[1])
    target = Path(sys.argv[2])
    target.mkdir(exist_ok=False)
    for echo, radius, name in ((False, 5, 'direct'), (True, 3, 'echo'), (False, 3.13, 'tight'),
                              (False, None, 'inverse')):
        print(name, flush=True)
        try:
            w = propose(p, positive, radius, echo=echo)
        except RuntimeError as error:
            print(error, flush=True)
            continue
        (target/f'{name}.json').write_text(json.dumps(w, separators=(',', ':'))+'\n')
