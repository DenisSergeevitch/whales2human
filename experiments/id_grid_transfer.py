"""T-1438 post hoc cross-tag agreement on individual S04 positions."""
from collections import Counter
from pathlib import Path
import runpy
import sys

import numpy as np
import xlrd

HERE = Path(__file__).resolve().parent
anchor = runpy.run_path(str(HERE / "caller_anchor.py"))
screen = runpy.run_path(str(HERE / "id_grid_screen.py"))


def load(root, stem, hashes):
    audio, series = anchor["load"](root, stem, hashes)
    table = xlrd.open_workbook(str(root / (stem + ".xls"))).sheet_by_name("Sheet1")
    marks = np.array([round(float(v)*60000) for i in range(1, table.nrows)
                      for v in table.row_values(i)[4:] if v != ""])
    return series, audio * 32768, marks


def window(view, line, index):
    series, audio, marks = view
    t = series[line][index]
    if t < 720 or t+1080 > len(audio) or np.count_nonzero(abs(marks-t) < 600) != 1:
        return None
    x = audio[t-720:t+1080]
    if not np.ptp(x[600:1200]) or abs(x).max() >= 32735:
        return None
    return x[None, :]


def select(keys, quality):
    order = np.lexsort((keys[:, 1], keys[:, 0], quality))
    return order[len(order)//4:]


def counts(errors):
    return [int(sum(errors > cutoff + 1e-9)) for cutoff in (50, 100)]


def compare(keys, source, target):
    # Reversing the direction changes the sheet line but keeps the paired index.
    quality = np.array([screen["extract"](x)[0] for x in source])
    selections = [np.arange(len(keys))] + [select(keys, q) for q in quality.T]
    measure = screen["grid"]["measure"]
    low = np.array([measure(x)[1] for x in source])
    dense = np.array([measure(x)[-1] for x in target])
    errors = abs(low-dense)
    shifted = np.full(len(keys), np.nan)
    for line in np.unique(keys[:, 0]):
        ids = np.flatnonzero(keys[:, 0] == line)
        if len(ids) > 1:
            # Every other target appears once at each position across rotations.
            shifted[ids] = np.mean([abs(low[ids]-np.roll(dense[ids], k))
                                    for k in range(1, len(ids))], axis=0)
    for name, ids in zip(("all", "height", "margin"), selections):
        ok = ids[np.isfinite(shifted[ids])]
        print(name, len(ids), errors[ids].mean(), counts(errors[ids]),
              "rotatable", len(ok), errors[ok].mean(), shifted[ok].mean())
    margins = []
    for line in np.unique(keys[:, 0]):
        mask = keys[:, 0] != line
        h, m = [counts(errors[mask][select(keys[mask], q[mask])]) for q in quality.T]
        print("omit source line", line, "height", h, "margin", m)
        margins.append(h[0]-m[0])
    print("height minus margin >50 range", min(margins), max(margins))


def run(root, first, second, expected):
    manifest = HERE / "sensor-shape.sha256"
    hashes = {name: h for h, name in map(str.split, manifest.read_text().splitlines())}
    a = load(root, "sw140a_Coda_"+first, hashes)
    b = load(root, "sw140b_Coda_"+second, hashes)
    links = anchor["link"](a[0], b[0])
    rows = []
    total = 0
    for i, j in links:
        for k in range(len(a[0][i])):
            total += 1
            x, y = window(a, i, k), window(b, j, k)
            if x is not None and y is not None:
                rows.append((i, j, k, x, y))
    support = Counter(i for i, *_ in rows)
    print("links, positions, usable, sizes", len(links), total, len(rows), sorted(support.values()))
    if (total, len(rows), len(support)) != expected:
        raise ValueError("Check paired click eligibility")
    i, j, k, x, y = zip(*rows)
    print("a"+first, "to b"+second)
    compare(np.c_[i, k], x, y)
    print("b"+second, "to a"+first)
    compare(np.c_[j, k], y, x)


if __name__ == "__main__":
    root = Path(sys.argv[1]) / "S04"
    run(root, "15", "19", (56, 42, 8))
    run(root, "16", "21", (55, 43, 13))
