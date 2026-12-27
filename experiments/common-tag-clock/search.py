"""Optional numerical search for proposals. Based on #3379 b92e369b. See checks.py for acceptance."""
import json
import sys
from math import cos, pi, sin, sqrt
from pathlib import Path

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix

from sample import samples
from calibration import calibrate, streams


def basis(t, j0, step):
    tick = float(t) / step
    i = int(tick)
    u = tick - i
    w = ((1-u)**3, 4-6*u*u+3*u**3, 1+3*u+3*u*u-3*u**3, u**3)
    return [(i-j0+j, a/6) for j, a in enumerate(w)]


def propose(p, clock, ratio, scale, rays, penalty, target, extent, bearing):
    """Units m, s except for local times in ms. Use an inscribed octagon."""
    step = 500
    radius = scale * sqrt(1 - ratio**2)
    source = scale * ratio
    bounds, costs, row_index, col_index, values, rhs = [], [], [], [], [], []

    def var(lo, hi, cost=0):
        bounds.append((lo, hi))
        costs.append(cost)
        return len(bounds)-1

    def limit(terms, value):
        for k, weight in terms:
            row_index.append(len(rhs))
            col_index.append(k)
            values.append(weight)
        rhs.append(value)

    speed = var(0, 4.975, penalty)
    accel = var(0, 1.99, penalty)
    residual = var(0, target, 1)
    pressure_error = var(0, .9999, 1)
    curves = []
    for side, (k0, pressure) in enumerate(p.pressure):
        physical = step*float(clock[1] if side else 1)
        j0 = k0*100//step
        j1 = (k0+len(pressure)-1)*100//step + 3
        x = [var(-extent, extent) for _ in range(j0, j1+1)]  # distance from reference radius
        z = [var(.0011, 200) for _ in x]
        curves.append((j0, x, z))
        for k, sample in enumerate(pressure, k0):
            for q in (-1, 1):
                row = [(z[j], q*a) for j, a in basis(k*100, j0, step)]
                limit(row + [(pressure_error, -1)], q*float(sample)/1000)
        for m, (diff, bound) in enumerate((((-1, 1), speed), ((1, -2, 1), accel)), 1):
            for j in range(len(x)-m):
                for direction in range(8):
                    phi = (direction + .5)*pi/4
                    row = [(ctrl[j+h], d*g) for ctrl, g in ((x, cos(phi)), (z, sin(phi)))
                           for h, d in enumerate(diff)]
                    limit(row + [(bound, -cos(pi/8)*(physical/1000)**m)], 0)

    # First-order range at the common radius and locally interpolated pressure.
    for i, pair in enumerate(p.marks):
        terms = []
        lag = 1.5 * float(clock[0] + clock[1]*pair[1][0] - pair[0][0])
        for side, (t, _, _) in enumerate(pair):
            j0, x, z = curves[side]
            k0, pressure = p.pressure[side]
            k = t // 100
            f = t/100 - k
            depth = float((1-f)*pressure[k-k0] + f*pressure[k-k0+1])/1000
            h = 1 if i in rays[side] else -1
            distance = np.hypot(radius, source+h*depth)
            gx, gz = radius/distance, (h*source+depth)/distance
            sign = 2*side-1
            terms.extend((ctrl[j], sign*g*a) for ctrl, g in ((x, gx), (z, gz))
                         for j, a in basis(t, j0, step))
            lag -= sign*(distance-gz*depth)
        for q in (1, -1):
            limit([(k, w*q) for k, w in terms] + [(residual, -1)], lag*q)

    mat = coo_matrix((values, (row_index, col_index)), shape=(len(rhs), len(costs)))
    res = linprog(costs, A_ub=mat.tocsr(), b_ub=rhs, bounds=bounds, method='highs-ipm')
    if not res.success:
        raise RuntimeError('Inconclusive numerical search: ' + res.message)
    controls = []
    for _, x, z in curves:
        xy = np.column_stack((res.x[x]+radius, res.x[z]))
        controls.append(np.rint(xy*10000).astype(int).tolist())
    return dict(first=p.first, step_ms=step, source_mm=round(source*1000),
                bearing_den=bearing, returns=[sorted(r) for r in rays], controls_tenth_mm=controls)


def main(data, dest):
    dest.mkdir(parents=True, exist_ok=False)
    cases = list(samples(data))
    clock, _, _ = calibrate(streams(data/'clall.txt'))
    if clock is None:
        raise RuntimeError('No supported clock')
    # First checked proposal passing each excerpt, see README for all attempts.
    a = {*range(14), *range(120, 126), 139}
    b = set(range(35, 42))
    settings = [
        (0, '', .025, 1000, ([], range(72, 75)), 2, 1.42, 8.8, 2000),
        (1, '', .53, 1200, (a, b), .05, 1.47, 9.90, 10000),
        # Post hoc. Leave more room for changes in clock rate and intercept.
        (1, '-alt', .53, 1200, (a, b | set(range(14, 21))), .05, 1.295, 9.964, 10000),
    ]
    for index, suffix, *args in settings:
        p = cases[index]
        result = propose(p, clock, *args)
        path = dest / f'{p.first}{suffix}.json'
        with path.open('x') as f:
            json.dump(result, f, separators=(',', ':'))
            f.write('\n')
        print(path.name, flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    main(Path(sys.argv[1]), Path(sys.argv[2]))
