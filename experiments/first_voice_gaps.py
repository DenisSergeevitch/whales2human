"""Cross-check all incomplete S19A vectors against the S01 dialogue release."""
import csv
from decimal import Decimal as D
from itertools import accumulate
from hashlib import sha256
from pathlib import Path
import sys


def load(path, pin):
    assert sha256(path.read_bytes()).hexdigest() == pin
    with path.open(encoding="utf-8-sig") as f:
        return dict(enumerate(csv.DictReader(f), 2))


def intervals(r, size):
    return [D(r[f"ICI{i}"]) for i in range(1, size+1)]


def times(r, size):
    return [D(r["TsTo"])+v for v in accumulate(intervals(r, size), initial=D(0))]


def check(root):
    older = load(root/"sperm-whale-dialogues.csv",
                 "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2")
    newer = load(root/"dswp-2014-2016-retagged-maor-2025.csv",
                 "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    exact, full = [], 0
    for i, row in newer.items():
        n = int(row["nClicks"])-1
        g = intervals(row, 40)
        values = [x for x in g if x > 0]
        if len(values) > n:
            print("extra", i, values[n:])
        v = values[:n]
        assert abs(sum(v)-D(row["Duration"])) < D("1e-7")
        full += len(v) == n
        if n <= 40 and min(g[:n]) > 0:
            continue
        j, = [k for k, x in older.items() if x["REC"][:6] == row["Tag"]
              and D(x["TsTo"]) == D(row["TsTo"])]
        same = int(older[j]["nClicks"]) == n+1
        print("row", i, "required", n, "positive", len(v), "S01", j, "count agrees", same)
        if same and len(v) == n:
            exact.append(max(abs(a-b) for a, b in zip(v, intervals(older[j], n))))
    print("full", full, "comparable", len(exact), "max gap disagreement", max(exact))
    a = times(newer[396], 39)
    b = [t for j in (400, 401, 402) for t in times(older[j], int(older[j]["nClicks"])-1)]
    assert len(a) == len(b) == 40
    print("line 396 max time disagreement", max(abs(x-y) for x, y in zip(a, b)))


if __name__ == "__main__":
    check(Path(sys.argv[1]))
