"""Independent audit of full-panel frozen log-score bounds. NumPy + SciPy."""
import csv
import sys
from collections import Counter, defaultdict
from math import log2, fsum
import numpy as np
from scipy.optimize import linprog


def bounds(rows):
    n = len(rows)
    dates = Counter(r["rec"][:6] for r in rows)
    groups, cells = {}, defaultdict(list)
    for i, r in enumerate(rows):
        k = (r["rec"], r["order"])
        groups.setdefault(k, len(groups))
        cells[k, int(r["a"]), int(r["b"])].append(i)
    incidence = np.zeros((6*len(groups), n))
    for (k, a, b), ix in cells.items():
        incidence[6*groups[k]+a, ix] = 1
        incidence[6*groups[k]+3+b, ix] = -1
    y = np.array([int(r["y"]) for r in rows])
    margins = incidence @ y

    def gain(r, label):
        j, s = float(r["joint"]), float(r["separate"])
        return log2(j/s if label else (1-j)/(1-s)) / (len(dates)*dates[r["rec"][:6]])

    observed = fsum(gain(r, z) for r, z in zip(rows, y))
    costs = np.array([gain(r, 1)-gain(r, 0) for r in rows])
    means = costs.copy()
    for ix in cells.values():
        means[ix] = fsum(costs[ix])/len(ix)

    def optimize(cost, direction):
        solution = linprog(1e5*direction*cost, A_eq=incidence, b_eq=margins,
                           bounds=(0, 1), method="highs-ds")
        assert solution.success, solution.message
        # Signed bipartite incidence and integral capacities admit integral vertices.
        x = np.rint(solution.x)
        assert np.max(np.abs(x-solution.x)) < 1e-8
        assert np.array_equal(incidence@x, margins)
        return observed + fsum((x-y)*cost)

    print(n, "trials,", len(dates), "dates,", len(groups), "groups")
    print("observed", observed)
    for name, c in [("individual", costs), ("cell average", means)]:
        print(name, optimize(c, 1), optimize(c, -1))


if __name__ == "__main__":
    panels = defaultdict(list)
    with open(sys.argv[1], newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            panels[row["panel"]].append(row)
    for panel, rows in panels.items():
        print(panel)
        bounds(rows)
