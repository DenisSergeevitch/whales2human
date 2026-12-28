"""Propose sideways motion using depth controls from an earlier fit."""
import json
import sys
from math import cos, sin, pi, sqrt
from fractions import Fraction as F
from pathlib import Path

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix

from geometry import choose, grid
from sample import B, Q, selected
from search import polygon


def propose(sample, positive, old, height=1.15, center=2.75, width=2.25,
            pad=.02, faces=24, previous=None, adaptive=False):
    data = old['controls_um']
    h = old['step']
    first, last = grid(sample, h)
    size = last-first+1
    assert size == len(data)
    depth = np.array([v[-2:] for v in data])*1e-6
    origin = float(sample.marks[139][0][0])
    limits = [(3.13, 3.6)]
    row, col, values, rhs = [], [], [], []
    costs = [1.]
    offset = 0

    def var(lo, hi, cost=0.):
        limits.append((lo, hi))
        costs.append(cost)
        return len(limits)-1

    def bound(items, limit):
        for j, v in items:
            row.append(len(rhs))
            col.append(j)
            values.append(v)
        rhs.append(limit)

    def relative(j):
        return ((j-1+first)*h-origin)/1000

    def weights(t):
        x = float(t)/h
        i = int(x)
        u = x-i
        w = ((1-u)**3, 4-6*u*u+3*u**3, 1+3*u+3*u*u-3*u**3, u**3)
        return [(i-first+k, a/6) for k, a in enumerate(w)]

    def angle(t, wp):
        # Project onto the previous relative direction to get a
        # linear sufficient spacing test at each sampled time.
        if previous is not None:
            coords = np.array([previous['controls_um'][j][:2] for j, w in wp])
            pos = sum(q*w for q, (_, w) in zip(coords, wp))
            return np.arctan2(pos[1], pos[0])
        return height*cos((t-center)*pi/2/width)**2 if abs(t-center) <= width else 0.

    vel = var(0, 4.996, 1e-6)
    accel = var(0, 1.996, 1e-6)
    xs = [var(-10, 10) for _ in range(size)]
    free = [abs(relative(j)) < 10 for j in range(size)]
    ys = [var(-10, 10) if open_y else var(0, 0) for open_y in free]
    for j in range(size):
        lim = sqrt(19.99**2-(depth[j, 0]-depth[j, 1])**2)/2
        if free[j]:
            for u, v in polygon(16):
                bound([(xs[j], u), (ys[j], v)], lim)
        else:
            bound([(xs[j], 1)], lim)
        if abs(relative(j)-center) > width+1 and not (adaptive and -8 <= relative(j) <= 0):
            bound([(xs[j], -1)], -2.0051)
        else:
            for k in range(5):
                t = (j-1+first+k/5)*h
                wp = weights(t)
                theta = angle((t-origin)/1000, wp)
                bound([(xs[i], -cos(theta)*w) for i, w in wp]+
                      [(ys[i], -sin(theta)*w) for i, w in wp], -2.0051)

    # The two depth curves consume separate parts of the motion
    # budgets. Use the smaller horizontal remainder at every step.
    for order, co, m, budget in ((1, (-1, 1), 4.996, vel), (2, (1, -2, 1), 1.996, accel)):
        scale = (h/1000)**order
        dz = np.diff(depth, n=order, axis=0)/scale
        for i in range(size-order):
            reserve = sqrt(m*m-max(abs(dz[i]))**2)
            multi = any(free[i:i+order+1])
            for u, v in polygon(faces) if multi else [(1, 0), (-1, 0)]:
                terms = [(xs[i+j], u*z) for j, z in enumerate(co)]
                if multi:
                    terms += [(ys[i+j], v*z) for j, z in enumerate(co)]
                bound(terms+[(budget, -scale*reserve/m)], 0)

    # Direct rays throughout. Change the supporting direction of
    # some lower range bounds once the first curved fit exists.
    for pair in sample.marks:
        if pair[0][1] not in positive:
            t, u = choose(pair, positive, F(499, 1000))
            wp = weights(t)+weights(u)
            if adaptive and pair[0][1] == 2186:
                theta = angle(0., wp)
                terms = [(xs[i], -w*cos(theta)) for i, w in wp]+[(ys[i], -w*sin(theta)) for i, w in wp]
            else:
                terms = [(xs[i], -w) for i, w in wp]
            bound(terms, -1.5*abs(float(u-t))-.002)
        else:
            for sign in (-1, 1):
                correction = F(sign*499, 1000)
                t = pair[0][0]-correction
                u = B+Q*(pair[1][0]+correction)
                g = float(u-t)*1.5
                a, b = weights(float(t)-3.3/1.5), weights(u)
                if sign < 0:
                    if adaptive and pair[0][1] in (2185, 2187, 2189):
                        vec = sum(w*np.asarray(previous['controls_um'][i][:2]) for i, w in a+b)
                        vec[0] -= previous['offset_um']
                        dx, dy = vec/np.linalg.norm(vec)
                        terms = [(xs[i], -dx*w) for i, w in a+b]+[(ys[i], -dy*w) for i, w in a+b]
                        bound(terms+[(offset, 1+dx)], -g-pad)
                    else:
                        bound([(xs[i], -w) for i, w in a+b]+[(offset, 2)], -g-pad)
                    continue
                z = sum(depth[i, 0]*w for i, w in a)-sum(depth[i, 1]*w for i, w in b)
                # Chord under sqrt((R+g-pad)^2-z^2) over the allowed R band.
                r1, r2 = limits[offset]
                l = sqrt((r1+g-pad)**2-z*z)
                m = (sqrt((r2+g-pad)**2-z*z)-l)/(r2-r1)
                multi = any(free[i] for i, w in a+b)
                for cx, cy in polygon(128 if adaptive else 32) if multi else [(1, 0), (-1, 0)]:
                    terms = [(xs[i], cx*w) for i, w in a+b]
                    if multi:
                        terms += [(ys[i], cy*w) for i, w in a+b]
                    bound(terms+[(offset, -cx-m)], l-m*r1)
    mat = coo_matrix((values, (row, col)), shape=(len(rhs), len(costs))).tocsr()
    sol = linprog(costs, A_ub=mat, b_ub=rhs, bounds=limits, method='highs-ipm')
    if not sol.success:
        raise RuntimeError(sol.message)
    print('turn', height, center, width, pad, faces, 'objectives', sol.x[:3], flush=True)
    controls = np.column_stack((sol.x[xs], sol.x[ys], depth))
    return dict(echo=False, step=h, offset_um=int(round(sol.x[0]*10**6)), adjustment_us=499,
                controls_um=np.rint(controls*10**6).astype(int).tolist())


def refine(p, w, h):
    """Resample the proposal, extending its endpoint tangents linearly."""
    i, _ = grid(p, w['step'])
    a, b = grid(p, h)
    x = np.asarray(w['controls_um'], float)
    before = [(1+k)*x[0]-k*x[1] for k in range(4, 0, -1)]
    after = [(1+k)*x[-1]-k*x[-2] for k in range(1, 5)]
    extended = np.vstack(before+[x]+after)
    rows = []
    for k in range(a, b+1):
        d = (k-1)*h/w['step']-(i-1)+4
        m = int(np.floor(d))
        z = d-m
        c = np.asarray([(1-z)**3, 4-6*z*z+3*z**3, 1+3*z+3*z*z-3*z**3, z**3])
        rows.append(c@extended[m-1:m+3]/6)
    return {**w, 'step': h, 'controls_um': np.rint(rows).astype(int).tolist()}


def save(directory, name, obj):
    (directory/f'{name}.json').write_text(json.dumps(obj, separators=(',', ':'))+'\n')


def generate(root, out):
    p, f = selected(root)
    old = json.loads((out/'echo.json').read_text())
    w = propose(p, f, old)
    for _ in range(4):
        w = propose(p, f, old, pad=.015, faces=48, previous=w)
    save(out, 'turn', w)
    w = refine(p, w, 100)
    for iters, pad, faces, adaptive in ((2, .010, 48, False), (3, .010, 48, True),
                                        (4, .0085, 64, True)):
        for _ in range(iters):
            w = propose(p, f, w, pad=pad, faces=faces, previous=w, adaptive=adaptive)
    save(out, 'attached', w)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    generate(sys.argv[1], Path(sys.argv[2]))
