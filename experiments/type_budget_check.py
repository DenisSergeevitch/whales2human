"""Reconstruct all T-828 donor assignments and scores using sequential draws."""
import csv
import sys
from collections import defaultdict
from fractions import Fraction
from math import prod


def miss(labels, label, n):
    size = len(labels)
    available = size - labels.count(label)
    return prod(Fraction(max(0, available-i), size-i) for i in range(n))


def check(panel, budget, fives):
    groups = defaultdict(list)
    with open(sys.argv[1], encoding="utf-8-sig", newline="") as source:
        reader = csv.reader(source)
        next(reader)
        for _ in range(4930):
            row = next(reader)
            if row[13].endswith("-NOISE") or (fives and row[2] != "5"):
                continue
            date = "-".join(reversed(row[1].split("/")))
            groups[row[15], date].append(row[13])
    found = {}
    for line in panel.splitlines():
        fields = line.split()
        if len(fields) == 11 and len(fields[0]) == 1:
            unit, date, *rest = fields
            assert (unit, date) not in found
            found[unit, date] = rest
    count = 0
    for (unit, date), target in groups.items():
        donors = sorted(d for (u, d), calls in groups.items()
                        if u == unit and d < date and len(calls) >= budget)
        if len(donors) < 2:
            continue
        old, new = donors[-2:]
        a, b = groups[unit, old], groups[unit, new]
        result = [Fraction(0) for _ in range(6)]
        for t in set(target + a + b):
            split = 1 - miss(a, t, budget//2)*miss(b, t, budget//2)
            single = 1 - miss(b, t, budget)
            coin = (single + 1 - miss(a, t, budget))/2
            pool = 1 - miss(a+b, t, budget)
            for i, p in enumerate([split, single, coin, pool, split, single]):
                result[i] += p if i >= 4 else p*target.count(t)/len(target)
        record = found.pop((unit, date))
        assert record[:3] == [old, new, str(len(target))]
        assert all(abs(float(x)-float(y)) < 5.1e-10
                   for x, y in zip(result, record[3:], strict=True))
        count += 1
    assert not found
    print("verified", count)


with open(sys.argv[2]) as report:
    panels = report.read().split("budget ")[1:]
for panel, settings in zip(panels, [(10, False), (10, True), (20, False)], strict=True):
    check(panel, *settings)
