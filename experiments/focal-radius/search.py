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


def propose(p, positive, echo=False, h=250, radius=10, tcut=29132, delta=499, clock=CLOCK):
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

    r = var(0, radius, 1)
    vel = var(0, 4.98, .0001)
    accel = var(0, 1.995, .0001)
    err = var(0, .999, .001)
    x = [var(-10, 10) for _ in range(size)]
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
        for u, v in polygon(16):
            bound([(x[j], 2*u), (depths[0][j], v), (depths[1][j], -v)], 19.995)

    for pair in p.marks:
        t, u = choose(pair, positive, F(delta, 1000), clock)
        line = pair[0][1]
        reflected = echo and line == 2186
        g = float(u-t)*1.5
        a, b = weights(t), weights(u)
        dx = [(x[j], v) for j, v in a+b]
        dz = [(depths[0][j], v) for j, v in a]+[(depths[1][j], v if reflected else -v) for j, v in b]
        if reflected:
            bound([(j, -w) for j, w in dz], -abs(g)-.002)
        else:
            sign = 1 if echo or t < tcut*1000 else -1
            bound([(j, -sign*w) for j, w in dx], -abs(g)-.002)
        if line in positive:
            for cx, cz in polygon(24):
                terms = [(j, cx*v) for j, v in dx]+[(j, cz*v) for j, v in dz]
                bound(terms+[(r, -2/(1+5/1500))], g-.0001)
    mat = coo_matrix((val, (row, col)), shape=(len(rhs), len(costs))).tocsr()
    sol = linprog(costs, A_ub=mat, b_ub=rhs, bounds=limits, method='highs-ipm')
    if not sol.success:
        raise RuntimeError(sol.message)
    print('echo', echo, 'step', h, 'objective terms', sol.x[:4], flush=True)
    controls = np.column_stack([sol.x[v] for v in (x, *depths)])
    return dict(echo=echo, step=h, adjustment_us=delta,
                controls_um=np.rint(controls*10**6).astype(int).tolist())


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    p, positive = selected(sys.argv[1])
    target = Path(sys.argv[2])
    target.mkdir(exist_ok=False)
    for echo, name in ((False, 'direct'), (True, 'echo')):
        w = propose(p, positive, echo=echo)
        (target/f'{name}.json').write_text(json.dumps(w, separators=(',', ':'))+'\n')
