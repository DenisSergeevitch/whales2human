"""Transport diagnostic. Restrict to openings inside the training convex hull."""
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.spatial import Delaunay

parent = runpy.run_path("experiments/spectrum-export/audit.py")


def design(rows, unique):
    keep = []
    seen = set()
    for day, key, letters, gaps in sorted(rows, key=lambda row: row[1]):
        if len(letters) < 3 or not all(map(parent["valid"], gaps[:3])):
            continue
        token = day, gaps[:3]
        if unique and token in seen:
            continue
        seen.add(token)
        keep.append((day, *gaps[:3], letters[1] != letters[2]))
    day, first, second, third, switch = map(np.array, zip(*keep))
    x, y = np.log(first), np.log(second)
    return day, np.c_[np.ones(len(day)), x, y, x*x, x*y, y*y, switch], np.log(third)


def check(train, test, unique):
    _, a, b = design(train, unique)
    dates, u, v = design(test, unique)
    inside = Delaunay(a[:, 1:3]).find_simplex(u[:, 1:3]) >= 0
    print("unique", unique, "train", len(b), "test", len(v))
    errors = []
    for stop in (6, 7):
        coef = np.linalg.lstsq(a[:, :stop], b, rcond=None)[0]
        errors.append(np.abs(u[:, :stop] @ coef - v))
    print("switch coefficient %.8f" % coef[-1])
    for name, mask in (("inside", inside), ("outside", ~inside)):
        days = np.unique(dates[mask])
        if len(days):
            means = [np.mean([err[mask & (dates == d)].mean() for d in days])
                     for err in errors]
            print(name, mask.sum(), len(days), "%.8f %.8f" % tuple(means))


if __name__ == "__main__":
    data = parent["data"](Path(sys.argv[1]))
    for unique in (False, True):
        check(*data, unique)
