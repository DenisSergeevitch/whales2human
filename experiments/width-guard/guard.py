"""One signed maximin filter per pair. All times are integer multiples of 1e-16 s."""
from collections import Counter
from dataclasses import dataclass
from functools import cache
from itertools import product
import warnings

import numpy as np
from scipy.optimize import linprog, OptimizeWarning

from cohort import UNIT as S


STEP = S // 10
TOL = 1e-7
K = np.arange(15, 76) / 10
LO = np.arange(10, 71) * STEP
HI = LO + S
FLOOR = .0001


def overlap(points):
    a, b = np.array(points, dtype=np.int64).T
    lengths = np.maximum(0, np.minimum(HI, b[:, None]) - np.maximum(LO, a[:, None]))
    # Convert each distinct integer ratio directly to a double.
    values, loc = np.unique(lengths.ravel(), return_inverse=True)
    return np.array([int(v)/S for v in values])[loc].reshape(lengths.shape)


ONSET = overlap([(3*S - j*STEP, 3*S + j*STEP) for j in range(5, 16)])


@cache
def shapes(d):
    """Sorted intersections of sum, difference, vertical and horizontal lines."""
    sums = (2*d + 57*STEP, 2*d + 63*STEP)
    widths = (S, 3*S)
    corners = {((s-q)//2, (s+q)//2) for s, q in product(sums, widths)}
    for k in range(10, 81):
        x = k*STEP
        for s in sums:
            corners.update([(x, s-x), (s-x, x)])
        for q in widths:
            corners.update([(x, x+q), (x-q, x)])
        for j in range(k+10, min(80, k+30) + 1):
            corners.add((x, j*STEP))
    points = sorted((a, b) for a, b in corners
                    if S <= b-a <= 3*S and sums[0] <= a+b <= sums[1])
    return points, overlap(points)


def controls(p, q, level):
    rows = [np.ones(61), K]
    if level >= 1:
        rows.extend(ONSET)
    if level == 2:
        rows.extend(overlap([(v+2*S, v+4*S) for v in (p, q)]))
    return np.array(rows)


def blocked(a, b, p, q, level):
    if abs(a-b) <= 3*STEP:
        return "intersect"
    if level >= 1 and min(a, b) <= 3*STEP//2:
        return "onset"
    if level == 2 and min(abs(x-y) for x in (a, b) for y in (p, q)) <= 3*STEP//2:
        return "pace"
    return None


def solve(a, b, p, q, level):
    x = controls(p, q, level)
    f = np.vstack((shapes(a)[1], -shapes(b)[1]))
    # x w = 0. f w >= g. Last row is sum(w+ + w-) <= 1.
    eq = np.c_[x, -x, np.zeros(len(x))]
    ub = np.c_[-f, f, np.ones(len(f))]
    ub = np.vstack((ub, np.r_[np.ones(122), 0.]))
    options = dict(presolve=True, primal_feasibility_tolerance=1e-9,
                   dual_feasibility_tolerance=1e-9, threads=1)
    with warnings.catch_warnings():
        # SciPy forwards the native HiGHS thread setting and warns once per run.
        warnings.filterwarnings("ignore", "Unrecognized options detected: .*threads", OptimizeWarning)
        result = linprog(np.r_[np.zeros(122), -1.], ub, np.r_[np.zeros(len(f)), 1.],
                         eq, np.zeros(len(x)), method="highs-ds", options=options)
    if not result.success:
        raise RuntimeError((a, b, p, q, level, result.message))
    w = result.x[:61] - result.x[61:122]
    gain = min(f @ w)
    # Every convex combination of signed gains bounds their minimum.
    # Adding an arbitrary row combination from x does not change the gain.
    z = np.maximum(0., -result.ineqlin.marginals[:-1])
    assert z.sum() > 0
    upper = np.max(np.abs(f.T @ z + x.T @ result.eqlin.marginals)) / z.sum()
    errs = np.array([max(abs(x @ w)), max(0., sum(abs(w))-1),
                     abs(gain - result.x[-1]), abs(upper-gain)])
    if not np.all(errs <= TOL):
        raise ArithmeticError((a, b, p, q, level, errs))
    return gain-1e-8, w, errs


@dataclass
class Pair:
    i: int
    j: int
    m: float
    w: np.ndarray


def screen(calls, links, level):
    original = Counter(calls[i].date for i, j in links)
    counts = Counter()
    errors = np.zeros(4)
    retained = []
    for i, j in links:
        a, b = calls[i], calls[j]
        args = a.d, b.d, a.p, b.p, level
        reason = blocked(*args)
        if reason:
            counts[reason] += 1
            continue
        m, w, err = solve(*args)
        counts["solved"] += 1
        errors = np.maximum(errors, err)
        if m >= FLOOR:
            retained.append(Pair(i, j, m, w))
        else:
            counts["low"] += 1
    used = {i for r in retained for i in (r.i, r.j)}
    days = {calls[i].date for i in used}
    groups = {calls[i].group for i in used}
    cost = sum(2*r.m**2/original[calls[r.i].date] for r in retained)
    med = np.median([r.m for r in retained]) if retained else np.nan
    print("Level", level, "intersect onset pace low retained calls dates groups median common-cost")
    print(*(counts[x] for x in ("intersect", "onset", "pace", "low")),
          len(retained), len(used), len(days), len(groups), f"{med:.8f}", f"{cost:.10g}")
    print("Retained by date", sorted(Counter(calls[r.i].date for r in retained).items()))
    print("LPs solved", counts["solved"], "failed 0, max errors (nuisance norm gain dual)",
          *(f"{x:.2g}" for x in errors), flush=True)
    return retained
