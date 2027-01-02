"""Does the same planted hunt obtain a decisive forecast twice more often than a comparable hunt would?"""
import csv
import hashlib
from pathlib import Path
import re
from collections import Counter, defaultdict
from math import comb, isclose

FILES = {
    "experiments/hunts-in-sound/rows.csv":
        "3cade91c92df7f9a7b9c3e6771cb034295e66057260e21f17dc9f7a20ff9f6a3",
}


def load(path):
    f = Path(path)
    if hashlib.sha256(f.read_bytes()).hexdigest() != FILES[path]:
        raise ValueError(f"Unexpected input {path}")
    with f.open(encoding="utf8", newline="") as stream:
        return list(csv.DictReader(stream))


table1,  = map(load, FILES)


def null(n, a, b):
    return {k: comb(a, k) * comb(n - a, b - k) / comb(n, b)
            for k in range(max(0, a + b - n), min(a, b) + 1)}


assert null(2, 1, 1) == {0: .5, 1: .5}


def count(rows, detail=False):
    bins = defaultdict(list)
    for key, a, b, dates in rows:
        bins[key].append((a, b))
    expected = 0
    observed = sum(a * b for _, a, b, _ in rows)
    law = {0: 1.0}
    for pairs in bins.values():
        n = len(pairs)
        a, b = map(sum, zip(*pairs))
        expected += a * b / n
        if detail:
            update = Counter()
            for i, prob in law.items():
                for j, q in null(n, a, b).items():
                    update[i + j] += prob * q
            law = update
    if detail:
        assert isclose(sum(law.values()), 1)
        assert isclose(sum(k * p for k, p in law.items()), expected)
        check = sum(b / len(group) for group in bins.values()
                    for a, _ in group if a for _, b in group)
        assert isclose(check, expected)
        tail = sum(p for k, p in law.items() if k >= observed)
        print("strata, double decisions, expected, support, inclusive upper tail")
        print(len(bins), observed, f"{expected:.6f}", min(law), max(law), f"{tail:.8g}")
    return observed - expected


def host_date(s):
    return re.search(r"([0-9]{8})_[0-9]{6}", s).group(1)


groups = defaultdict(list)
for record in table1:
    if record["kind"] == "hunts":
        groups[record["row"]].append(record)
rows = []
for raw in groups.values():
    x, y = sorted(raw, key=lambda r: int(r["number"]))
    fields = ("tag", "clicks", "truth")
    key = tuple(x[k] for k in fields)
    assert key == tuple(y[k] for k in fields)
    a, b = [int(r["word"] in {"right", "wrong"}) for r in (x, y)]
    rows.append((key, a, b, {host_date(r["host"]) for r in (x, y)}))
states = Counter((a, b) for _, a, b, _ in rows)
print("other placements", len(table1) - 2 * len(rows), "paired hunts", len(rows))
print("neither / second only / first only / both",
      *(states[p] for p in [(0, 0), (0, 1), (1, 0), (1, 1)]))
for x in (0, 1):
    print("second given first", x, "%.6f" % (states[x, 1] / sum(states[x, j] for j in (0, 1))))
print("unrestricted")
count([(0, a, b, ds) for _, a, b, ds in rows], True)
print("matched")
count(rows, True)
tags = {key[0] for key, _, _, _ in rows}
dates = set.union(*(ds for _, _, _, ds in rows))
print("tag pairs both")
for t in sorted(tags):
    sample = [(a, b) for k, a, b, _ in rows if k[0] == t]
    print(t, len(sample), sum(a * b for a, b in sample))
for name, units, drop in (("tag", tags, lambda x, u: x[0][0] == u),
                          ("date", dates, lambda x, u: u in x[3])):
    changes = [(count([r for r in rows if not drop(r, u)]), u) for u in units]
    print(len(units), name, "omission excess %.4f (%s) to %.4f (%s)"
          % (*min(changes), *max(changes)))
