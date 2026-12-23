"""T-862. Compare earlier samples from other Hellenic unit codes."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import date
from fractions import Fraction as F
from math import comb, cos, radians, sin
from pathlib import Path
from statistics import mean

SHA = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"
MIXED = {"KeriUNK", "PylosUNK", "Zakpylos", "PylosVeneti"}


def load(path, mode):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Use S782M analyzed codas")
    groups = defaultdict(Counter)
    positions = {}
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            u = row["socunit"]
            if row["loc"] != "HEL" or not u or row["codatype"] in ("", "NA"):
                continue
            if mode == "simple" and u in MIXED:
                continue
            if mode == "clean" and row["codacontam"] != "clean":
                continue
            if any(float(row[f"ICI{i}"]) <= 0 for i in range(1, int(row["nclicks"]))):
                continue
            d = date(*(int(row[x]) for x in ("year", "month", "day")))
            a, b = radians(float(row["lat"])), radians(float(row["long"]))
            xyz = cos(a)*cos(b), cos(a)*sin(b), sin(a)
            assert positions.setdefault((d, u), xyz) == xyz
            groups[d, u][row["codatype"]] += 1
    return groups, positions


def coverage(ref, target):
    n = ref.total()
    missed = sum(k*comb(n-ref[label], 10) for label, k in target.items())
    return 1-F(missed, target.total()*comb(n, 10))


def select(groups, positions, skip=None, details=False):
    rows = {}
    uses = Counter()
    changed = 0
    for (d, u), target in sorted(groups.items()):
        years = defaultdict(dict)
        for (day, unit), counts in sorted(groups.items()):
            if day < d and unit not in (u, skip) and counts.total() >= 10:
                years[day.year][unit] = day
        valid = [year for year, v in years.items() if len(v) >= 3]
        if not valid:
            continue
        pool = years[max(valid)]
        scores = {v: coverage(groups[day, v], target) for v, day in pool.items()}
        # Squared chord length is monotone in great-circle distance.
        distances = {v: sum((x-y)**2 for x, y in zip(positions[d, u], positions[day, v]))
                     for v, day in pool.items()}
        near = sorted(v for v in pool if distances[v] == min(distances.values()))
        latest = sorted(v for v in pool if pool[v] == max(pool.values()))
        changed += near != latest
        for v in near:
            uses[v] += F(1, len(near))
        values = mean(scores[v] for v in near), mean(scores[v] for v in latest), mean(scores.values())
        rows[d, u] = values
        if details:
            print(d, u, target.total(), max(valid), len(pool), "/".join(near), "/".join(latest),
                  *(f"{float(x):.10f}" for x in values))
    if details:
        print("differing choices", changed, "nearest uses", dict(uses))
    return rows


def summary(rows):
    groups = defaultdict(list)
    for (d, _), v in rows.items():
        groups[d].append(v)
    days = [list(map(mean, zip(*v))) for v in groups.values()]
    a, b, c = map(mean, zip(*days))
    return len(days), *(round(float(x)*100, 6) for x in (a, b, c, a-b, a-c))


def report(path, mode):
    groups, positions = load(path, mode)
    print(mode, "date unit n year candidates near recent coverage_near recent uniform")
    rows = select(groups, positions, details=True)
    print(mode, "eligible unit-days, excluded, targets, dates, scores %, differences pp",
          len(rows), len(groups)-len(rows), sum(groups[k].total() for k in rows), *summary(rows))
    if mode == "all":
        for field in [lambda k: k[0].year, lambda k: k[1]]:
            for x in sorted(set(map(field, rows))):
                print("omit target", x, *summary({k: v for k, v in rows.items() if field(k) != x}))
        for code in sorted({u for d, u in groups}):
            subset = select(groups, positions, skip=code)
            print("omit donor", code, len(subset), *summary(subset))


if __name__ == "__main__":
    for name in ("all", "simple", "clean"):
        report(Path(sys.argv[1]), name)
