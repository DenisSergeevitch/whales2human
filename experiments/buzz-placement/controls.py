"""Post hoc checks on the saved probabilities. See decisions.md."""

import csv
import itertools
import runpy
import sys
from pathlib import Path

import numpy as np


placement = runpy.run_path(str(Path(__file__).with_name("score.py")))["placement"]
clocks = (-15, 0, 15)
tables = {s: {} for s in clocks}
with open(sys.argv[1], newline="", encoding="utf-8") as file:
    for row in csv.DictReader(file):
        key = row["B"], row["b_row"]
        tables[int(row["shift"])][key] = row
common = set.intersection(*(set(t) for t in tables.values()))


def score(rows, origin=None):
    """Use the original stretch boundaries and break again at any missing row."""
    saved = n = informative = 0
    for _, stretch in itertools.groupby(rows, key=lambda r: r["first"] if r else None):
        stretch = list(stretch)
        if stretch[0] is None:
            continue
        width = len(stretch) if origin is None else 5
        for start in range(-(origin or 0), len(stretch), width):
            block = stretch[max(start, 0):start+width]
            y = np.array([int(r["Y"]) for r in block])
            p = np.array([[float(r["H"]), float(r["D"])] for r in block])
            h, d = placement(np.log(p/(1-p)), y)
            saved += h-d
            n += len(block)
            if 0 < y.sum() < len(block):
                informative += len(block)
    return saved/n, informative, n


def shifted(keys, s, physical):
    first_tag = min(k[0] for k in keys)
    rows = []
    for key in keys:
        # For A's clock shift use the opposite sign when B is the first tag.
        offset = -s if physical and key[0] == first_tag else s
        if key in common:
            r = tables[offset][key]
            # Preserve gaps even if a shifted run spans an omitted original row.
            rows.append(dict(r, first=(tables[0][key]["first"], r["first"])))
        else:
            rows.append(None)
    return score(rows)[0]


options, local, directional = [], [], []
for group in ("241", "245", "255", "259"):
    keys = [k for k, r in tables[0].items() if r["group"] == group]
    options.append([shifted(keys, s, True) for s in clocks])
    directional.append([shifted(keys, s, False) for s in clocks])
    local.append([score([tables[0][k] for k in keys], i) for i in range(5)])
    print(group, "common", len(common.intersection(keys)), "first tag shifted", options[-1])
print("common", len(common), "donor shifted", np.mean(directional, axis=0))
settings = [(np.mean([opt[j] for opt, j in zip(options, ids)]), tuple(clocks[j] for j in ids))
            for ids in itertools.product(range(3), repeat=4)]
print("coherent min/max, nonpositive", min(settings), max(settings),
      sum(gain <= 0 for gain, _ in settings), "/", len(settings))
print("nonpositive settings", [s for gain, s in settings if gain <= 0])
gains, support, sizes = np.array(local).transpose(2, 0, 1)
print("block origins 0..4, rows in mixed blocks", support.sum(axis=0), "of", sizes.sum(axis=0))
print("gains by pair", gains, "means", gains.mean(axis=0), "omit 259", gains[:3].mean(axis=0))
