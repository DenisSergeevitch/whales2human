"""Independent linear programming check of the post hoc pair-deletion limits.

For a target j with mandatory partners, write one common weight h for
them. Give each optional partner weight in [0,h]. Weights sum to one.
Every vertex has each optional weight either 0 or h: if one weight is
interior, vary h and its tied weights, offsetting by that interior weight.
With no mandatory partner the convex hull is the simplex with sum <= 1,
whose vertices choose one partner or none. The resulting product of
polytopes has the same extreme ratios as unrestricted subset selection.

Scale all weights by t = 1/(total denominator), so each row sums to t
(or at most t) and the scaled denominator is 1. Solve two LPs and verify
that the actual retained subsets attain the reported values.
"""
from collections import Counter, defaultdict
from itertools import product
from math import fsum, isfinite
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import verify


def score(edges, keep):
    counts = Counter(edges[i][0] for i in keep)
    top = fsum(edges[i][2]/counts[edges[i][0]] for i in keep)
    bottom = fsum(edges[i][3]/counts[edges[i][0]] for i in keep)
    return top/bottom, len(keep), len(counts)


def solve(edges):
    # An edge is (target, mandatory, numerator, denominator).
    n = len(edges)
    if not any(must and d > 0 for j, must, c, d in edges):
        raise ValueError("No mandatory positive denominator")
    groups = defaultdict(list)
    for i, (j, must, c, d) in enumerate(edges):
        groups[j].append(i)
    equal, upper = [[(i, e[3]) for i, e in enumerate(edges)]], []
    for ids in groups.values():
        required = [i for i in ids if edges[i][1]]
        total = [(i, 1.) for i in ids]+[(n, -1.)]
        if required:
            equal.append(total)
            pivot = required[0]
            for i in ids:
                if i != pivot:
                    (equal if edges[i][1] else upper).append([(i, 1.), (pivot, -1.)])
        else:
            upper.append(total)

    def sparse(rows):
        data = [(k, i, x) for k, row in enumerate(rows) for i, x in row]
        return coo_matrix(([x for k, i, x in data],
                           ([k for k, i, x in data], [i for k, i, x in data])),
                          shape=(len(rows), n+1)).tocsr()

    A, B = sparse(equal), sparse(upper)
    target = np.zeros(len(equal))
    target[0] = 1
    objective = np.array([e[2] for e in edges]+[0.])
    out = []
    for sign in (1, -1):
        fit = linprog(sign*objective, A_ub=B, b_ub=np.zeros(len(upper)), A_eq=A, b_eq=target,
                      method="highs-ds", options={"primal_feasibility_tolerance": 1e-10,
                                                  "dual_feasibility_tolerance": 1e-10})
        if not fit.success or fit.x[-1] <= 0:
            raise ArithmeticError(fit.message)
        w = fit.x[:-1]/fit.x[-1]
        keep = list(np.flatnonzero(w > 1e-7))
        counts = Counter(edges[i][0] for i in keep)
        if any(e[1] and w[i] <= 1e-7 for i, e in enumerate(edges)):
            raise ArithmeticError("Mandatory pair lost")
        if max(abs(w[i]-1/counts[edges[i][0]]) for i in keep) > 1e-7:
            raise ArithmeticError("Unequal weights in a selected subset")
        got = score(edges, keep)
        if abs(got[0]-sign*fit.fun) > 1e-9:
            raise ArithmeticError("The discrete selection did not reproduce the optimum")
        out.append(got)
    return out


def tiny():
    # Multiple mandatory, mandatory plus optional, optional only and ties.
    cases = [
        [(0, True, 1, 2), (0, True, -2, 3), (0, False, 1, 4),
         (0, False, -3, 4), (1, False, 0, 1), (1, False, 2, 3)],
        [(0, True, -1, 2), (1, False, -1, 2), (1, False, -1, 2)],
        [(0, True, 0, 1), (1, False, 1, 1), (2, True, 1, 1), (2, False, -1, 1)],
    ]
    for edges in cases:
        scores = [score(edges, [i for i, use in enumerate(mask) if use])[0]
                  for mask in product(*[[True] if e[1] else [False, True] for e in edges])]
        for answer, ref in zip(solve(edges), (min(scores), max(scores))):
            if abs(answer[0]-ref) > 1e-10:
                raise ArithmeticError("Enumeration disagrees")
    print("Three synthetic cases agree with exhaustive enumeration.")


def main():
    if sys.argv[1:]:
        raise SystemExit("usage: limits_lp.py")
    tiny()
    root = Path(__file__).resolve().parents[1]
    a, b = [verify.read(root/k, v) for k, v in verify.SOURCES.items()]
    if Counter(a) != Counter(b):
        raise ValueError("Test rows no longer agree")
    groups = defaultdict(list)
    for i, row in enumerate(a):
        groups[row.dep].append(i)
    pairs = [(i, j, verify.screen(a[i], a[j], g, d, "primary"))
             for i, j, g, d in verify.original(a, groups)]
    if (len(pairs), sum(t[2] for t in pairs)) != (3081, 1206):
        raise ValueError("Unexpected roster")
    plain, adjusted = verify.depths(a, groups)
    for name, z, drop in [("all", plain, False), ("without two dates", plain, True),
                          ("less hour and place", adjusted, False)]:
        edges = [(j, must, z[i]*z[j], (z[i]**2+z[j]**2)/2) for i, j, must in pairs
                 if isfinite(z[i]+z[j]) and not (drop and a[j].day in {"ble50820180910", "ble50820180911"})]
        print(name, "mandatory", sum(e[1] for e in edges), "of", len(edges))
        for label, (r, count, later) in zip(("min", "max"), solve(edges)):
            print(f"  {label} {r:+.12f}, {count} pairs, {later} later tracks")


if __name__ == "__main__":
    main()
