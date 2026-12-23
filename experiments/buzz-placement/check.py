"""Check all three joins forward from A. Split the loss by convolution."""

import csv
import hashlib
import itertools
import math
import runpy
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np


def reconstruct(tags, names, shift):
    """Use the first possible B after each A, in unrounded source seconds."""
    expected = {}
    for a, b in itertools.permutations(names):
        d, r = tags[a], tags[b]
        last = -2
        for j, t in enumerate(d.t):
            i = reader["first"](r, t + shift + 90)
            if i < 5 or i >= len(r.t) or j < 4 or r.z[i] < 20:
                continue
            assert 30 <= round(r.t[i]-t-shift-60, 1) < 90
            u, v = slice(i-5, i), slice(j-4, j+1)
            if not (r.u[u].all() and r.u[i] and d.u[v].all()):
                continue
            if not np.isfinite([*r.z[u], *r.s[u], *r.x[u], r.z[i], r.x[i],
                                *d.z[v], *d.s[v], *d.x[v]]).all():
                continue
            if i != last+1:
                first = int(r.row[i])
            last = i
            expected[a, int(d.row[j]), b, int(r.row[i])] = first, int(d.x[j]), int(r.x[i])
    return expected


def split(run, model):
    # Coefficient of t^k in the product of (1-p) + p*t.
    poly, ordinary, k = [1.], 0., 0
    for row in run:
        p = float(row[model])
        y = int(row["Y"])
        k += y
        ordinary -= math.log(p) if y else math.log1p(-p)
        poly = np.convolve(poly, [1-p, p])
    count = -math.log(poly[k])
    return np.array([ordinary, ordinary-count, count])


folder, report = map(Path, sys.argv[1:])
root = Path(__file__).resolve().parents[1] / "buzz-direction"
for name, digest in runpy.run_path(str(root / "score.py"))["FILES"]:
    if hashlib.sha256((folder / name).read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected digest for {name}")
reader = runpy.run_path(str(root / "check.py"))
tags = reader["records"](folder)
groups = {"241": ("241a", "241b"), "245": ("244a", "245a"),
          "255": ("255b", "255c"), "259": ("259a", "259b")}
by_pair = defaultdict(list)
with report.open(encoding="utf-8-sig", newline="") as file:
    for row in csv.DictReader(file):
        by_pair[int(row["shift"]), row["group"]].append(row)

print("H then D, each ordinary / placement / count")
for shift in (0, -15, 15):
    scores = []
    for g, names in groups.items():
        expected = reconstruct(tags, names, shift)
        rows = by_pair.pop((shift, g))
        runs = defaultdict(list)
        for row in rows:
            key = row["A"], int(row["a_row"]), row["B"], int(row["b_row"])
            first, x, y = expected.pop(key)
            assert (first, x, y) == tuple(int(row[k]) for k in ("first", "X", "Y"))
            h, q, d = (float(row[k]) for k in ("H", "q", "D"))
            odds = h/(1-h) * 1.5**(x-q)
            assert abs(odds/(1+odds)-d) < 1e-12
            runs[key[2], first].append(row)
        assert not expected
        result = np.array([sum(split(run, m) for run in runs.values()) for m in "HD"])/len(rows)
        print(shift, g, len(rows), len(runs), *result.ravel())
        scores.append(result)
    means = np.mean(scores, axis=0)
    print("equal pairs", shift, *means.ravel(), "saved", means[0, 1]-means[1, 1])
assert not by_pair
