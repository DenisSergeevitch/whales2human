"""Two direct figures behind types.py. Descriptive, after all scores.

Usage: python3 -I experiments/inner-clock/endings.py S02.csv S782M.csv S01.csv S19A.csv
1. Long even calls: likeness of gaps by distance. 2. Calls that end slowly: likeness of the last
gap to the opening, against the likeness of the opening gaps to each other.
"""
import collections
import importlib.util
import pathlib
import sys

import numpy as np
import scipy.stats

here = pathlib.Path(__file__)
spec = importlib.util.spec_from_file_location("score", here.with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
groups = s.read(sys.argv[1:5])
rng = np.random.default_rng(2)


def dates(rows):
    top, size = collections.defaultdict(float), collections.Counter()
    for key, n, v in rows:
        top[key] = top[key] + n * np.asarray(v, float)
        size[key] += n
    return np.array([top[k] / size[k] for k in size]), sum(size.values())


def line(name, v):
    half = scipy.stats.t.ppf(.975, len(v) - 1) * v.std(ddof=1) / len(v) ** .5
    return f"{name} {v.mean():+.3f} ({v.mean() - half:+.3f} to {v.mean() + half:+.3f}), p {s.flip(v, rng):.4f}"


even = [(k, x) for k, x in groups if x.shape[1] >= 6 and x.mean(0).max() / x.mean(0).min() < 1.3]
for sea in s.SEAS:
    use = [(k, len(x), [np.diag(np.corrcoef(x.T), d).mean() for d in range(1, 6)]) for k, x in even if k[0] == sea]
    if len({k for k, *_ in use}) >= 5:
        v, calls = dates(use)
        print(f"{sea}, even calls of 7 or more clicks: dates {len(v)} calls {calls}  likeness at distance 1 to 5", v.mean(0).round(3).tolist())
        print("   ", line("D", v[:, 0] - v[:, 1]), ";", line("distance 1 minus 5", v[:, 0] - v[:, 4]))
for sea in s.SEAS:
    rows = []
    for k, x in groups:
        m = x.mean(0)
        if k[0] == sea and x.shape[1] >= 4 and m[-1] == m.max() and m[-1] > 1.3 * np.median(m[:-1]) and m[:3].max() < 1.3 * m[:3].min():
            z = (x - m) / x.std(0, ddof=1)
            opening = np.mean([(z[:, i] * z[:, j]).sum() / (len(x) - 1) for i in range(3) for j in range(i)])
            last = np.mean([(z[:, i] * z[:, -1]).sum() / (len(x) - 1) for i in range(3)])
            rows.append((k, len(x), [opening, last]))
    if len({k for k, *_ in rows}) >= 5:
        v, calls = dates(rows)
        print(f"{sea}, even opening and slow last gap: dates {len(v)} calls {calls}  opening gaps with each other {v[:, 0].mean():.3f}, last gap with them {v[:, 1].mean():.3f}")
        print("   ", line("difference", v[:, 0] - v[:, 1]), f"; lower on {np.sum(v[:, 1] < v[:, 0])} of {len(v)} dates")
