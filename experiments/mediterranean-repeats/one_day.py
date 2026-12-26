"""T-858 in the Mediterranean, counted again without its program: which day moves when the second rows go?

  python3 -I experiments/mediterranean-repeats/one_day.py TABLE WITHOUT

TABLE is the S782M table as published, WITHOUT the same table as repeats.py has written it. Only the standard library is needed.
For every day and area: all pairs of files that hold a different number of typed five-click codas, the chance that two codas drawn from the
larger file have two types, minus the same for the smaller file. Mean over the pairs, the areas, the days. A file needs 2, 3 or 5 such codas.
"""
import csv
import sys
from collections import Counter, defaultdict
from itertools import combinations
from statistics import mean


def fives(path):
    files = defaultdict(list)
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            if r["nclicks"] == "5" and r["codatype"] not in ("", "NA") and "NOISE" not in r["codatype"].upper() and min(float(r[f"ICI{k}"]) for k in range(1, 5)) > 0:
                files[r["date"], r["loc"], r["grpvar"], r["file"]].append(r["codatype"])
    return files


def two_types(types):
    n = len(types)
    return 1 - sum(k * (k - 1) for k in Counter(types).values()) / (n * (n - 1))


def by_day(files, least):
    areas, days = defaultdict(list), defaultdict(list)
    for (day, area, _, name), types in files.items():
        if len(types) >= least:
            areas[day, area].append((len(types), two_types(types), name))
    for (day, _), found in areas.items():
        gaps = [max(a, b)[1] - min(a, b)[1] for a, b in combinations(found, 2) if a[0] != b[0]]
        if gaps:
            days[day].append(mean(gaps))
    return {day: 100 * mean(x) for day, x in days.items()}, areas


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(sys.argv[1:] != ["--help"])
    before, after = map(fives, sys.argv[1:])
    for least in (2, 3, 5):
        (a, files), (b, left) = by_day(before, least), by_day(after, least)
        print(f"files with {least} or more: {len(a)} and {len(b)} days, {mean(a.values()):+.2f} and {mean(b.values()):+.2f} points")
        for day in sorted(set(a) | set(b)):
            if a.get(day) != b.get(day):
                print(f"   {day}: {a[day]:+.1f} and {b[day]:+.1f}")
                for key in files:
                    if key[0] == day:
                        print("      codas in each file:", *(f"{name}: {n}" + (f" and {m}" if m != n else "") for n, _, name in files[key] for m in [dict((x[2], x[0]) for x in left[key]).get(name, 0)]))
