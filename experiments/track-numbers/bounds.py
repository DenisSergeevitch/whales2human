"""Post hoc fixed-design sensitivity. See join-bounds.md."""
import sys
from collections import defaultdict
from math import log
from pathlib import Path

import numpy as np
from scipy.optimize import linear_sum_assignment

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import literal_rows


def demean(array, days):
    result = array.copy()
    for ii in days.values():
        result[ii] -= result[ii].mean(axis=0)
    return result


def endpoints(rows, design, y, options, allow_unused):
    days, files = defaultdict(list), defaultdict(list)
    for i, row in enumerate(rows):
        days[row["day"]].append(i)
        if row["recording"].startswith("AMAR384."):
            files[row["recording"]].append(i)
    z = demean(design, days)
    nuisance, up = z[:, :-1], z[:, -1]
    resid = up - nuisance @ np.linalg.lstsq(nuisance, up, rcond=None)[0]
    if resid @ up < 1e-9 * (up @ up):
        raise ValueError("No support for the direction contrast")
    w = resid / (resid @ up)

    def fit(response):
        return np.linalg.lstsq(z, demean(response, days), rcond=None)[0][-1]

    def compare(first, second):
        if not abs(first - second) < 1e-7:
            raise ValueError((first, second))

    compare(w @ y, fit(y))
    solutions = [y.copy(), y.copy()]
    widths = {}
    movable = 0
    for name, ii in files.items():
        vals = np.sort(options[name] if allow_unused else y[ii])
        m = len(ii)
        if len(vals) < m:
            raise ValueError(name)
        movable += vals[-1] > vals[0]
        order = np.argsort(np.pad(w[ii], (0, len(vals) - m)))
        costs = np.outer(w[ii], vals)
        for j, offered in enumerate([vals[::-1], vals]):
            chosen = np.empty_like(vals)
            chosen[order] = offered
            solutions[j][ii] = chosen[:m]
            opt = linear_sum_assignment(costs, maximize=bool(j))
            compare(w[ii] @ chosen[:m], costs[opt].sum())
        widths[name] = w[ii] @ (solutions[1][ii] - solutions[0][ii])

    for endpoint in solutions:
        compare(w @ endpoint, fit(endpoint))
    lo, hi = [w @ x for x in solutions]
    compare(hi - lo, sum(widths.values()))
    print("tracks", len(rows), "AMAR384 files", len(files), "with distinct options", movable,
          "nonzero width (>1e-12)", sum(v > 1e-12 for v in widths.values()))
    print(f"literal {fit(y):+.8f} bounds {lo:+.8f} {hi:+.8f}",
          "largest file contribution", max(widths, key=widths.get), f"{max(widths.values()):.8f}")


if __name__ == "__main__":
    data, pace, X, response = literal_rows()
    available = defaultdict(list)
    for (recording, _), value in pace.items():
        available[recording].append(log(value))
    for local in (False, True):
        idx = [i for i, row in enumerate(data) if not local or row["recording"].startswith("AMAR384.")]
        for unused in (False, True):
            print("AMAR384" if local else "All", "injections" if unused else "permutations")
            endpoints([data[i] for i in idx], X[idx], response[idx], available, unused)
