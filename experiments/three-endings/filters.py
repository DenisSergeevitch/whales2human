"""Three-arm maximin programs and conditional upper bounds."""
from collections import Counter
from dataclasses import dataclass
import warnings

import numpy as np
from scipy.linalg import block_diag
from scipy.optimize import OptimizeWarning, linprog

from guard import FLOOR, K, ONSET, S, STEP, TOL, overlap, shapes
from triples import key


@dataclass
class Filter:
    ids: tuple
    m: float
    w: np.ndarray


def model(arms, test):
    pace = overlap([(x.p+2*S, x.p+4*S) for x in arms])
    ctrl = [np.vstack((np.ones(len(K)), K, ONSET,
                       pace if test == "all_paces" else pace[i]))
            for i in range(3)]
    x = np.vstack((np.tile(np.eye(len(K)), 3), block_diag(*ctrl)))
    vertices = [shapes(a.d)[1] for a in arms]
    f = block_diag(*vertices)
    free = np.ones((3, len(K)), bool)
    if test == "arbitrary":
        for i, a in enumerate(arms):
            delta = abs(np.arange(15, 76)*STEP - 3*S - a.d)
            free[i] = delta >= 215*S//100
            assert np.array_equal(~free[i], (vertices[i] > 0).any(axis=0))
    return x, f, free, .5 if test == "half" else 1.


def solve(x, f, free, alpha, details=None):
    n, nv = f.shape[1], len(f)
    budgets = np.repeat(np.eye(3), n//3, axis=1)
    eq = np.c_[x, -x, np.zeros(len(x))]
    ub = np.vstack((np.c_[-alpha*f, f, np.ones(nv)],
                    np.c_[budgets, budgets, np.zeros(3)]))
    bounds = np.zeros((2*n+1, 2))
    bounds[:, 1] = np.inf
    bounds[n:2*n, 1][~free.ravel()] = 0
    options = dict(presolve=True, primal_feasibility_tolerance=1e-9,
                   dual_feasibility_tolerance=1e-9, threads=1)
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", "Unrecognized options detected: .*threads", OptimizeWarning)
        sol = linprog(np.r_[np.zeros(2*n), -1.], ub, np.r_[np.zeros(nv), np.ones(3)],
                      eq, np.zeros(len(x)), bounds=bounds, method="highs-ds", options=options)
    if not sol.success:
        raise RuntimeError(sol.message)

    w = sol.x[:n] - sol.x[n:2*n]
    # The worst retained fraction multiplies positive weights only.
    worst = alpha*np.maximum(0., w) + np.minimum(0., w)
    gain = np.min(f @ worst)
    z = np.maximum(0., -sol.ineqlin.marginals[:nv])
    if not z.sum() > 0:
        raise ArithmeticError("No upper bound")
    # A weighted average of vertex rows dominates their minimum.
    # Adding any equality combination leaves feasible scores unchanged.
    avg = f.T @ z
    v = x.T @ sol.eqlin.marginals
    pos = (alpha*avg+v).reshape(3, -1)
    neg = np.where(free, (-avg-v).reshape(3, -1), 0.)
    bound = np.maximum(np.maximum(pos, neg).max(1), 0.).sum()/z.sum()
    err = np.array([
        np.max(abs(x @ w), initial=0.),
        max(0., np.max(budgets @ abs(w))-1, np.max(budgets @ (sol.x[:n]+sol.x[n:2*n]))-1),
        max(0., -min(sol.x), max(sol.x-bounds[:, 1]), np.max(-w[~free.ravel()], initial=0.)),
        abs(gain-sol.x[-1]), abs(bound-gain)])
    if not np.all(err <= TOL):
        raise ArithmeticError(err.tolist())
    if details is not None:
        details.extend((z, sol.eqlin.marginals))
    return float(gain)-1e-8, w.reshape(3, -1), bound, err


def run(calls, rows, test, audit=None):
    days = sorted({c.date for c in calls})
    counts = {d: Counter() for d in days}
    selected, below, failures = [], [], []
    outer = np.zeros(5)
    for ids in rows:
        day = calls[ids[0]].date
        details = [] if audit is not None else None
        try:
            m, w, bound, errors = solve(*model([calls[i] for i in ids], test), details=details)
        except (RuntimeError, ArithmeticError) as exc:
            failures.append((key(calls, ids), str(exc)))
            counts[day]["failure"] += 1
            continue
        if audit is not None:
            audit(ids, m, w, bound, *details)
        outer = np.maximum(outer, errors)
        if m >= FLOOR:
            counts[day]["kept"] += 1
            selected.append(Filter(ids, m, w))
        elif bound < FLOOR:
            counts[day]["below"] += 1
            below.append(bound)
        else:
            counts[day]["uncertain"] += 1
            print("Threshold unresolved", test, key(calls, ids), m, bound)
    print(test, "below retained uncertain failed")
    cols = ("below", "kept", "uncertain", "failure")
    for day, c in counts.items():
        # Absent rows have no programs in this test.
        if c:
            print(day, *(c[k] for k in cols))
    print("Total", *(sum(c[k] for c in counts.values()) for k in cols))
    print("Max errors equality norm bounds gain dual", *(f"{e:.2g}" for e in outer))
    if below:
        print("Largest below-floor numerical upper bound", f"{max(below):.5g}")
    if selected:
        m = [r.m for r in selected]
        print("Margins min median max", *(f"{x:.10g}" for x in (min(m), np.median(m), max(m))))
    for fail in failures:
        print("Failure", *fail)
    print(flush=True)
    return selected
