"""T-1438 post-score screen. Rank from 44.1 kHz alone before reading errors."""
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy import signal

grid = runpy.run_path(str(Path(__file__).with_name("id_grid.py")))


def quality(low):
    x = low - low.mean(axis=1, keepdims=True)
    c = np.array([np.correlate(row, row, "full")[440:] for row in x])
    a = (abs(c[:, 89:221]) / c[:, :1]).mean(axis=0)
    winner = np.argmax(a)
    local = (a > np.r_[-np.inf, a[:-1]]) & (a >= np.r_[a[1:], -np.inf])
    rivals = local & (abs(np.arange(len(a))-winner) >= 3)
    return a[winner], a[winner]-a[rivals].max(initial=0.)


def extract(windows):
    native = np.array([np.convolve(w, grid["FIR"], "same") for w in windows])
    low = signal.resample_poly(native, 147, 200, axis=1)[:, 441:882]
    return quality(low), windows


def evaluate(rows):
    # Input order is ascending sheet line. Fix both lists before scoring.
    q = np.array([data[0] for _, data in rows.values()])
    n = len(rows)
    keep = [np.arange(n)] + [np.argsort(v, kind="stable")[n//4:] for v in q.T]
    errors = []
    for _, (_, windows) in rows.values():
        lag = grid["measure"](windows)
        errors.append(abs(lag[1]-lag[-1]))
    e = np.array(errors)
    return np.array([[len(idx), sum(e[idx] > 50+1e-9), sum(e[idx] > 100+1e-9)]
                     for idx in keep])


def main(root):
    results = {}
    for key, sheet, audio in grid["inputs"](root):
        if key in ("140b-19", "140b-21"):
            continue
        rows = grid["read"](sheet, audio, extract)
        results[key] = evaluate(rows)
    total = sum(results.values())
    if len(results) != 17 or list(total[0]) != [216, 22, 4]:
        raise ValueError("Check original cohort")
    for key, counts in results.items():
        print(key, counts.tolist())
    passed = True
    for date in ("140", "143"):
        day = sum(v for key, v in results.items() if key.startswith(date))
        print(date, day.tolist())
        passed &= day[2, 1] < day[1, 1] and day[2, 2] <= day[1, 2]
    omit = [a[1, 1]-a[2, 1] for a in (total-v for v in results.values())]
    print("total", total.tolist(), "omit", min(omit), max(omit),
          "pass", bool(passed and min(omit) > 0))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
