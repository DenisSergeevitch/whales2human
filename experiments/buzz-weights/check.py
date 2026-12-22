"""T-1226. Recount flags from source, score in odds and check bounds without a solver."""
import csv
import hashlib
import itertools
import json
import math
import runpy
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def key(r):
    return tuple(r[k] for k in ("group", "b", "br", "offset", "a", "ar"))


folder, order_path, weights_path, bounds_path = map(Path, sys.argv[1:])
direction = Path(__file__).resolve().parents[1] / "buzz-direction"
for filename, digest in runpy.run_path(str(direction / "score.py"))["FILES"]:
    if hashlib.sha256((folder / filename).read_bytes()).hexdigest() != digest:
        raise ValueError(filename)
tags = runpy.run_path(str(direction / "check.py"))["records"](folder)

# The parent checker rebuilds these M probabilities by enumerating 120 orders.
orders, rows = read(order_path), read(weights_path)
index = {key(r): r for r in orders}
assert len(index) == len(orders)
offsets = defaultdict(set)
for k in index:
    offsets[k[:3]].add(int(k[3]))
expected = {k for k in index if offsets[k[:3]] == {-15, 0, 15}}
assert len(expected) == len(rows) and {key(r) for r in rows} == expected

cells = defaultdict(list)
nominal = defaultdict(list)
for r in rows:
    g, b, br, offset, a, ar = key(r)
    shift = int(offset) if a < b else -int(offset)
    assert int(r["shift"]) == shift
    rec = tags[a]
    j = np.flatnonzero(rec.row == int(ar)).item()
    assert j >= 4 and rec.u[j-4:j+1].all()
    x = rec.x[j-4:j+1][::-1]
    assert r["flags"] == "".join(str(int(v)) for v in x)
    o = index[key(r)]
    m, y = float(o["m"]), int(o["y"])
    for field in ("m", "y", "pre", "clear", "k", "x", "h", "c"):
        assert abs(float(o[field])-float(r[field])) < 1e-9
    odds = m/(1-m)
    odds *= 1.5 ** ((2*(x[0]-x[4]) + x[1]-x[3])/4)
    p = odds/(1+odds)
    gain = math.log(p/m if y else (1-p)/(1-m))
    assert abs(float(r["p"])-p) < 1e-9 and abs(float(r["gain"])-gain) < 1e-9
    cells[g, shift].append([m, y, *x])
    if shift == 0:
        nominal[g].append(gain)
scores = {g: np.mean(v) for g, v in nominal.items()}
print("verified", len(rows), "rows, nominal savings", scores, "equal", np.mean(list(scores.values())))


def cell_score(rows, w):
    data = np.array(rows)
    m, y, x = data[:, 0], data[:, 1], data[:, 2:]
    odds = m/(1-m)*np.exp(x @ w)
    p = odds/(1+odds)
    gain = np.log(np.where(y, p/m, (1-p)/(1-m)))
    return np.r_[gain.mean(), (x.T @ (y-p))/len(y)]


bounds = json.loads(bounds_path.read_text(encoding="utf-8"))
required = {(tuple(g for g in sorted(scores) if g != omit), mono)
            for omit in [None, *scores] for mono in (True, False)}
assert len(bounds) == 10 and {(tuple(b["groups"]), b["monotone"]) for b in bounds} == required
for item in bounds:
    names, mix, w = item["groups"], item["mix"], np.array(item["w"])
    assert w.shape == (5,) and abs(w.sum()) < 1e-10 and np.ptp(w) <= math.log(3)+1e-10
    assert not item["monotone"] or max(np.diff(w)) < 1e-10
    assert all(mass >= 0 and len(s) == len(names) for s, mass in mix)
    assert abs(sum(mass for _, mass in mix)-1) < 1e-10
    table = {k: cell_score(v, w) for k, v in cells.items()}
    scenarios = {s: np.mean([table[k] for k in zip(names, s)], axis=0)
                 for s in itertools.product((-15, 0, 15), repeat=len(names))}
    worst = min(v[0] for v in scenarios.values())
    blend = sum(mass * scenarios[tuple(s)] for s, mass in mix)
    # An ordered box takes its maximum on a prefix, a free box on positive entries.
    centered = blend[1:] - blend[1:].mean()
    best = max(0., max(np.cumsum(centered))) if item["monotone"] else centered[centered > 0].sum()
    tangent = blend[0] - centered @ w + math.log(3)*best
    np.testing.assert_allclose([worst, tangent], [item["lower"], item["upper"]], atol=1e-9, rtol=0)
    print(names, "monotone" if item["monotone"] else "any", worst, tangent)
