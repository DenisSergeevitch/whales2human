"""Outer speed bounds and explicit tracks, in the horizontal water frame."""
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import lil_matrix, vstack

from scene import unit

NORMALS = unit(np.arange(64)*360/64)


def program(t, p, az, width, c, mode='free', inner=False, budget=None, high=False, step_times=None):
    """Variables are east and north positions in metres, then reception speed."""
    n = len(t)
    dt = np.diff(t)
    assert np.all(dt > 0) and np.all(p[0] == 0)
    v = np.max(np.linalg.norm(np.diff(p, axis=0), axis=1)/dt)
    matrix = lil_matrix if n > 20 else np.zeros
    rows = matrix((3*n+64*(n-1), 2*n+1))
    rhs = np.zeros(rows.shape[0])
    for k in range(n):
        outward = unit(az[k]+np.array([90+width, -90-width, 180]))
        rows[3*k:3*k+3, 2*k:2*k+2] = outward
        rhs[3*k:3*k+3] = outward@p[k]
        if inner:
            rhs[3*k+2] -= 1.
    for k, gap in enumerate(dt):
        block = slice(3*n+64*k, 3*n+64*(k+1))
        rows[block, 2*k:2*k+2] = -NORMALS
        rows[block, 2*k+2:2*k+4] = NORMALS
        rows[block, -1] = -gap
    cos = np.cos(np.radians(width))
    if mode == 'near':
        rows[2] *= -1
        rhs[2] = 5000*(cos if inner else 1.)
        if inner:
            stack = vstack if n > 20 else np.vstack
            rows = stack((rows, -rows[2]))
            rhs = np.r_[rhs, -1.]
    if mode == 'far':
        rhs[2] = -10000*(1. if inner else cos)
    cost = np.zeros(2*n+1)
    if budget is None:
        cost[-1] = 1.
        limit = None
    else:
        cost[:2] = (-1 if high else 1)*unit(az[0])
        limit = budget*(1+v/c)/(1-budget/c)
        if inner:
            limit = budget*np.cos(np.pi/64)*(1-v/c)/(1+budget/c)
    if step_times is not None:
        # Post-fit proposal only. Replace w by a fixed projected speed.
        assert inner and budget is not None and min(step_times) > 0
        rows[3*n:, -1] = -np.repeat(step_times, 64)[:, None]
        limit = 1.999*np.cos(np.pi/64)
    res = linprog(cost, rows, rhs, bounds=[(None, None)]*(2*n)+[(0, limit)], method='highs')
    if res.status == 2 and budget is not None:
        return np.inf
    if res.status == 3 and high and not inner:
        return np.inf
    if not res.success:
        raise ValueError(res.message)
    assert np.max(rows@res.x-rhs) < 1e-5
    if budget is not None and not inner:
        return -res.fun/cos if high else max(0., res.fun)
    w = res.fun
    if not inner:
        return w/(1+(v+w)/c)
    # Verify a real path without relying on the polygon or small-angle approximations.
    x = res.x[:-1].reshape(-1, 2)
    ray = x-p
    r = np.linalg.norm(ray, axis=1)
    assert min(r) > .99999
    assert np.all(np.sum(unit(az)*ray, axis=1) >= r*cos-1e-5)
    assert mode != 'near' or r[0] <= 5000.00001
    assert mode != 'far' or r[0] >= 9999.99999
    emission = t-r/c
    assert min(np.diff(emission)) > 0
    speeds = np.linalg.norm(np.diff(x, axis=0), axis=1)/np.diff(emission)
    if step_times is not None:
        return x, np.diff(emission)
    if budget is not None:
        assert max(speeds) <= budget+1e-5
        return r[0]
    return max(speeds), r, speeds


def bounds(args, mode, trace=False):
    lower = program(*args, mode)
    upper, ranges, speeds = program(*args, mode, inner=True)
    assert lower <= upper+1e-7
    if trace:
        print(mode, 'witness ranges m', ranges.round(2), 'speeds m/s', speeds.round(5))
    return lower, upper


def assess(args, trace=False):
    out = [bounds(args, mode, trace) for mode in ('near', 'far', 'free')]
    floors = [program(*args, budget=u) for u in (0., 2.)]
    return np.round([v for pair in out for v in pair]+floors, 5)


def interval(args):
    """Outer enclosure and two actual ranges under the movement budget."""
    return [program(*args, budget=2, inner=inside, high=high)
            for inside, high in ((False, False), (True, False), (True, True), (False, True))]


def pair_bound(t, p, az, width, c):
    """Adjacent wedge separation and back-propagated starting range ceiling."""
    dt = np.diff(t)
    dr = np.linalg.norm(np.diff(p, axis=0), axis=1)
    w = 2*(1+max(dr/dt)/c)/(1-2/c)
    angle = abs((np.diff(az)+180) % 360-180)-2*width
    i = np.flatnonzero(angle > 0)
    if not len(i):
        return
    local = (dr[i]+w*dt[i])/np.sin(np.radians(np.minimum(90, angle[i])))
    upper = local+np.linalg.norm(p[i], axis=1)+w*(t[i]-t[0])
    k = upper.argmin()
    j = i[k]
    print('tightest pair sec / excess deg / local and initial cap m',
          np.round([t[j], t[j+1], angle[j], local[k], upper[k]], 5))


def two_legs(t, p, az, label):
    """Post-fit certificate using two of the later directions, width 5 degrees."""
    i, j = (3, 4) if label == 'D' else (1, 2)
    n, m = unit(az[i]-85), unit(az[j]+85)
    a = .8*(n@p[i])+m@p[j]
    v = .8*n+m
    b = np.linalg.norm(v)*(t[i]-t[0])+t[j]-t[i]
    h = max(unit(az[0]+np.array([-5, 5]))@v)
    if unit(az[0])@v >= np.linalg.norm(v)*np.cos(np.radians(5)):
        h = np.linalg.norm(v)
    assert h > 0
    w = (a-5000*h)/b
    speed = max(np.linalg.norm(np.diff(p, axis=0), axis=1)/np.diff(t))
    print('two legs A B H speed lower bound', np.round([a, b, h, w/(1+(speed+w)/1538)], 7))


def near_example(t, p, az, c):
    """Two solves propose a path. Test its actual speeds and bearings separately."""
    gaps = np.diff(t)
    for _ in range(2):
        x, gaps = program(t, p, az, 7.999, c, inner=True, budget=2, step_times=gaps)
    r = np.linalg.norm(x-p, axis=1)
    angle = np.degrees(np.arctan2(*(x-p).T))
    error = max(abs((angle-az+180) % 360-180))
    gaps = np.diff(t-r/c)
    speed = max(np.linalg.norm(np.diff(x, axis=0), axis=1)/gaps)
    assert r[0] < 5000 and error < 8 and min(gaps) > 0 and speed < 2
    print('near D range, max error, shortest emission gap, speed',
          np.round([r[0], error, min(gaps), speed], 8))
