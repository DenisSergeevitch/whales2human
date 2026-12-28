"""Sensitivity to multiple views in the training data. No change to the test set."""
import csv
from decimal import Decimal
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import runpy
import sys

import numpy as np


def components(root):
    path = Path("tools/coda-pairs.csv")
    assert sha256(path.read_bytes()).hexdigest() == "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"
    adj = defaultdict(set)
    with path.open() as f:
        for row in csv.DictReader(f):
            if row["table"] == "S19A":
                a, b = int(row["line"]), int(row["other_line"])
                adj[a].add(b)
                adj[b].add(a)
    with (root / "time.csv").open(encoding="utf-8-sig") as f:
        lines = {int(r["codaNUM2018"]): i for i, r in enumerate(csv.DictReader(f), 2)}
    group = {}
    for start in sorted(adj):
        todo = [start]
        while todo:
            i = todo.pop()
            if i not in group:
                group[i] = start
                todo.extend(adj[i])
    return lines, group


def main(root):
    model = runpy.run_path("experiments/letter-gap/score.py")
    a, b = model["audit"]["data"](root)
    train, test = model["panel"]("Dominica", a), model["panel"]("Galapagos", b)
    lines, group = components(root)
    cases = defaultdict(list)
    for i, key in enumerate(train.key):
        line = lines[key]
        cases[group.get(line, line)].append((line, i))
    multi = [v for v in cases.values() if len(v) > 1]
    disagree = sum(len({train.design[i,-1] for _,i in v}) > 1 for v in multi)
    print("groups, multiple eligible, differing switch", len(cases), len(multi), disagree)
    print("linked eligible", sum(lines[k] in group for k in train.key))
    with (root / "time.csv").open(encoding="utf-8-sig") as f:
        rows = dict(enumerate(csv.DictReader(f), 2))
    table = defaultdict(lambda: [0]*4)
    for pair in multi:
        (a1, i), (a2, j) = sorted(pair)
        assert train.day[i] == train.day[j]
        assert rows[a1]["Tag"] != rows[a2]["Tag"]
        state = 2*int(train.design[i, -1]) + int(train.design[j, -1])
        table[train.day[i]][state] += 1
        table["all"][state] += 1
        if all(abs(Decimal(rows[a1][k])-Decimal(rows[a2][k])) <= Decimal("0.002")
               for k in ("ICI1", "ICI2", "ICI3")):
            table["close"][state] += 1
    print("by line order: neither later_only earlier_only both")
    for day in sorted(table):
        print(day, *table[day])
    if not multi:
        return
    print("choice rows switches coefficient quadratic repeat nearest25 augmented")
    for choice in ("first", "last", "single"):
        keep = sorted((max(v) if choice == "last" else min(v))[1]
                      for v in cases.values() if choice != "single" or len(v) == 1)
        subset = type(train)(*(x[keep] for x in train))
        loss, coef = model["errors"](subset, test)
        days = model["daily"](test, loss, np.ones(len(test.key), dtype=bool))
        print(choice, len(keep), int(subset.design[:, -1].sum()), "%.8f" % coef,
              model["fmt"](days.mean(axis=0)))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
