"""Twelve leave-unit-out folds for the historical S01 table. See unit-order-plan.md."""
import csv
import sys
from collections import Counter, defaultdict
from datetime import datetime
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from statistics import mean

DIGEST = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"


def center(vectors):
    return tuple(map(mean, zip(*vectors, strict=True)))


def distance(x, y):
    return sum((a-b)**2 for a, b in zip(x, y, strict=True))


def read(file):
    if sha256(file.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Expected pinned S01 DominicaCodas.csv")
    labels, units = {}, defaultdict(list)
    dates, ids = defaultdict(set), defaultdict(set)
    counts = Counter()
    with file.open(encoding="utf-8-sig", newline="") as f:
        for x in csv.DictReader(f):
            u, animal = x["Unit"], x["IDN"]
            # One day can use both separators, even within the same unit.
            day = datetime.strptime(x["Date"].replace("-", "/"), "%d/%m/%Y").date()
            assert labels.setdefault(u, x["Clan"]) == x["Clan"]
            dates[u].add(day)
            if animal not in ("", "0"):
                ids[u].add(animal)
            if int(x["nClicks"]) != 5:
                counts["other length"] += 1
                continue
            g = [float(x[f"ICI{i}"]) for i in range(1, 5)]
            if min(g) <= 0:
                counts["invalid"] += 1
                continue
            units[u].append((day, animal, tuple(v/sum(g) for v in g)))
            counts["ZZZ" if u == "ZZZ" else "named"] += 1
    print("eligibility", dict(counts))
    return labels, units, dates, ids


def views(rows, equal_days):
    days = defaultdict(list)
    for day, _, g in rows:
        days[day].append(g)
    result = []
    for fn in (tuple, sorted):
        if equal_days:
            result.append(center(center(map(fn, v)) for v in days.values()))
        else:
            result.append(center(fn(g) for _, _, g in rows))
    return result


def folds(data, keep, equal_days=True, details=False):
    _, units, dates, ids = data
    out = {}
    for test in keep:
        ref = {}
        gone = 0
        for u in keep:
            if u == test:
                continue
            train = [r for r in units[u] if r[0] not in dates[test] and r[1] not in ids[test]]
            gone += len(units[u])-len(train)
            if train:
                ref[u] = views(train, equal_days)
        out[test] = views(units[test], equal_days), ref
        if details:
            print("unit, calls, dates, purged training calls", test, len(units[test]),
                  len({r[0] for r in units[test]}), gone)
    return out


def score(parts, ec2, details=False):
    correct = [Counter(), Counter()]
    for u, (target, donors) in parts.items():
        group = [u in ec2 for u in donors]
        if not all(b in group for b in (False, True)):
            return None
        preds = []
        for k in (0, 1):
            costs = [distance(target[k], center(val[k] for key, val in donors.items()
                                               if (key in ec2) == b)) for b in (False, True)]
            pred = None if abs(costs[0]-costs[1]) < 1e-15 else costs[1] < costs[0]
            preds.append({None: "tie", True: "EC2", False: "EC1"}[pred])
            correct[k][u in ec2] += int(pred == (u in ec2))
        if details:
            print("truth, ordered, sorted", u, "EC2" if u in ec2 else "EC1", *preds)
    return tuple((c[False]/(len(parts)-len(ec2))+c[True]/len(ec2))/2 for c in correct)


def run(file):
    data = read(file)
    labels = data[0]
    keep = sorted(set(labels)-{"ZZZ"})
    rare = {u for u in keep if labels[u] == "EC2"}
    parts = folds(data, keep, details=True)
    for u, (target, _) in parts.items():
        print("unordered mean shares", u, *target[1])
    obs = score(parts, rare, True)
    print("primary", obs)
    if obs is None:
        return
    null = [score(parts, set(v)) for v in combinations(keep, len(rare))]
    valid = [v for v in null if v is not None]
    print("gain, tail, valid, total", obs[0]-obs[1],
          sum(a-b >= obs[0]-obs[1]-1e-12 for a, b in valid), len(valid), len(null))
    print("descriptive perfect folds, ordered and sorted",
          [sum(v[i] == 1 for v in valid) for i in (0, 1)])
    for u in keep:
        if u not in rare:
            print("omit", u, score(folds(data, [x for x in keep if x != u]), rare))
    print("by call", score(folds(data, keep, False), rare))
    print("include ZZZ", score(folds(data, sorted(labels)),
                               {u for u in labels if labels[u] == "EC2"}))


if __name__ == "__main__":
    run(Path(sys.argv[1]))
