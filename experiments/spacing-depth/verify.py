"""Check fixed-roster ranges by linear assignment, independently of audit.py."""
import csv
from collections import defaultdict
from hashlib import sha256
from pathlib import Path

import numpy as np
from scipy.optimize import linear_sum_assignment

HERE = Path(__file__).resolve().parent


def read(table):
    with (HERE.parent / table).open(newline="") as f:
        yield from csv.DictReader(f)


def key(r):
    return r["recording"].removesuffix(".flac"), int(r["whale"])


def original():
    depth = {}
    for r in read("adeon/pace-ranged-2018-2020.csv"):
        assert key(r) not in depth
        depth[key(r)] = float(r["depth"] or "nan")
    groups = defaultdict(list)
    for r in read("adeon/length-development.csv"):
        z = depth.get(key(r), np.nan)
        if r["clear"] == "1" and np.isfinite(z):
            groups[key(r)[0]].append([np.log(float(r["spacing"])), z])
    return groups


def together():
    groups = defaultdict(list)
    for r in read("depth-elsewhere/size-escarpment.csv"):
        if r["spacing"] and float(r["spacing"]) > 0 and r["depth"]:
            name = "AMAR" + r["deployment"][-3:] + "." + r["file"] + "Z"
            groups[name].append([np.log(float(r["spacing"])), float(r["depth"])])
    return groups


def check(groups, within):
    rows = []
    for group in groups.values():
        a = np.array(group)
        if within:
            if len(a) < 2:
                continue
            a -= a.mean(axis=0)
        x, y = a.T
        costs = np.outer(x, y)
        cols = [x, y]
        for maximize in (False, True):
            i, j = linear_sum_assignment(costs, maximize=maximize)
            assert np.array_equal(i, np.arange(len(x)))
            cols.append(y[j])
        rows.append(np.column_stack(cols))
    v = np.vstack(rows)
    r = np.corrcoef(v.T)[0, 1:]
    print("within" if within else "pooled", len(v), len(rows), *(f"{i:+.6f}" for i in r))
    assert r[1] <= r[0] <= r[2]
    return len(v), *r


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Use Python without -O")
    for row in (HERE / "inputs.sha256").read_text().splitlines():
        digest, path = row.split()
        assert sha256((HERE.parent / path).read_bytes()).hexdigest() == digest
    numbered, same = original(), together()
    print("rows files r minimum maximum")
    for g in (numbered, same, {k: v for k, v in same.items() if k in numbered}):
        a, b = check(g, False), check(g, True)
        if g is numbered:
            assert a[0] == 595 and b[0] == 404
            assert a[3] < 0 and b[2] < 0 < b[3]
