"""How much can the mix of tag sources change the lower estimate for W01 in the Gulf?"""
import csv
import hashlib
from pathlib import Path
from collections import Counter, defaultdict
from fractions import Fraction as F
from math import inf

FILES = {
    "experiments/after-the-end/rows.csv":
        "d3b8c19ecc6fc6dfddbad5faace1b4a678848791684c130c4ecc14649309f1f5",
    "experiments/after-the-end/test-five.csv":
        "155853a015d09a04def3de8efeb4f76d52482bed5460507001e930c4c71ebd9e",
}


def load(path):
    f = Path(path)
    if hashlib.sha256(f.read_bytes()).hexdigest() != FILES[path]:
        raise ValueError(f"Unexpected input {path}")
    with f.open(encoding="utf8", newline="") as stream:
        return list(csv.DictReader(stream))


table1, table2 = map(load, FILES)


def ratios(records, long):
    by = defaultdict(lambda: defaultdict(Counter))
    for row in records:
        if long and row["length"] != "long":
            continue
        s, n = int(row["seen"]), int(row["lost"])
        assert 0 <= s <= n
        if n:
            by[row["kind"]][row["tag"]].update(seen=s, lost=n)
    assert len(by) == 5
    return by


def counts(records, long):
    selected = [r for r in records if not long or int(r["clicks"]) > 25]
    correct = [r for r in selected if r["word"] == "right"]
    flags = sum(int(r["after_same"]) + int(r["after_new"]) > 0 for r in correct)
    return len(selected), len(correct), flags


def floor_score(real, sensitivity):
    n, r, a = real
    return max(F(0), (r - a / sensitivity) / n) if sensitivity else F(0)


def frontier(group, target, detail=False):
    points = sorted((v["seen"], v["lost"]) for v in group.values())
    points.sort(key=lambda p: F(*p))
    total_s, total_n = map(sum, zip(*points))
    if detail:
        print(f"{total_s}/{total_n}", len(points), "tag sources")
    s = n = 0
    crossing = inf
    worst = {g: F(total_s, total_n) for g in (1, 2, 4, 8)}
    if worst[1] <= target:
        crossing = F(1)
    for a, b in points:
        s += a
        n += b
        for g in worst:
            ratio = F(total_s + (g - 1) * s, total_n + (g - 1) * n)
            worst[g] = min(worst[g], ratio)
        if s < target * n:
            crossing = min(crossing, max(F(1), 1 + (total_s - target * total_n)
                                         / (target * n - s)))
    for g, value in worst.items():
        residual = sum(min(a - value * b, g * (a - value * b)) for a, b in points)
        assert residual == 0
    if crossing < inf and crossing > 1:
        assert sum(min(a - target*b, crossing*(a - target*b)) for a, b in points) == 0
    worst[inf] = F(*points[0])
    return worst, crossing


for long, line in [(False, F(59, 100)), (True, F(48, 100))]:
    real = counts(table1, long)
    print("long" if long else "all", "N R A", *real, "comparison", float(line))
    n, r, a = real
    assert r > n * line
    critical = a / (r - line * n)
    by = ratios(table2, long)
    print("critical sensitivity", critical)
    bounds = {}
    for kind in sorted(by):
        print(kind, end=" ")
        bounds[kind] = frontier(by[kind], critical, True)
    print("first crossing", min((z[1], name) for name, z in bounds.items()))
    for g in (1, 2, 4, 8, inf):
        s, name = min((z[0][g], name) for name, z in bounds.items())
        print(f"G={g} {name} sensitivity {float(s):.6f} floor {float(floor_score(real, s)):.6f}")
    tags = {r["tag"] for r in table2 if not long or r["length"] == "long"}
    encounters = {r["encounter"] for r in table1 if not long or int(r["clicks"]) > 25}
    tag_scores = []
    for tag in tags:
        groups = ratios([row for row in table2 if row["tag"] != tag], long)
        s = min(frontier(v, critical)[0][2] for v in groups.values())
        tag_scores.append((float(floor_score(real, s)), tag))
    s = min(z[0][2] for z in bounds.values())
    host_scores = []
    for host in encounters:
        case = counts([x for x in table1 if x["encounter"] != host], long)
        host_scores.append((float(floor_score(case, s)), host))
    for label, scores in (("tag", tag_scores), ("encounter", host_scores)):
        print(label, len(scores), "omissions at G=2, range %.5f (%s) to %.5f (%s)"
              % (*min(scores), *max(scores)))
