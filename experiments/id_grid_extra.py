"""T-1438 additional launch files. The same dates as the original sample."""
from pathlib import Path
import runpy
import sys

import numpy as np

screen = runpy.run_path(str(Path(__file__).with_name("id_grid_screen.py")))
grid = screen["grid"]
grid["FILES"].clear()
grid["FILES"].update({"140b": [7, 8, 27, 28, 30, 31, 33, 36, 38], "143a": [8]})
results = {}
for key, sheet, audio in grid["inputs"](Path(sys.argv[1])):
    rows = grid["read"](sheet, audio, screen["extract"])
    if not rows:
        print(key, "empty")
        continue
    e = np.array([abs(v[:2]-v[-1]) for _, (_, w) in rows.values()
                  for v in [grid["measure"](w)]])
    s = screen["evaluate"](rows)
    assert (e[:, 1] > 50+1e-9).sum() == s[0, 1]
    results[key] = e.mean(axis=0), (e > 100+1e-9).sum(axis=0), s


def summary(keys):
    means, gross, counts = zip(*(results[k] for k in keys))
    m, c = np.mean(means, axis=0), np.sum(counts, axis=0)
    return m, sum(gross), c


for label in list(results) + ["140", "143", "all"]:
    subset = [k for k in results if label == "all" or k.startswith(label)]
    if not subset:
        continue
    m, g, c = summary(subset)
    print(label, m.round(4), g, c.tolist())
    if len(subset) >= 2:
        deletions = []
        for omitted in subset:
            a, b, t = summary([k for k in subset if k != omitted])
            deletions.append([a[0]-a[1], b[0]-b[1], t[1, 1]-t[2, 1], t[1, 2]-t[2, 2]])
        print("omit min/max", np.min(deletions, axis=0), np.max(deletions, axis=0))
