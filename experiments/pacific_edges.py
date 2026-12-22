"""T-868. Which end of a Pacific six best matches earlier fives?"""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from pathlib import Path
from statistics import fmean

SHA = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"


def read(path, screen):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected S02 version 2")
    days = defaultdict(lambda: {5: [], 6: []})
    excluded = Counter()
    with path.open(encoding="utf-8-sig", newline="") as f:
        for line, row in enumerate(csv.DictReader(f), 2):
            n = int(row["nclicks"])
            if n not in (5, 6):
                excluded["other"] += 1
                continue
            try:
                d = date.fromisoformat(row["date"])
                if d.year != int(row["year"]):
                    raise ValueError
            except ValueError:
                excluded["date", n] += 1
                continue
            g = tuple(Decimal(row[f"ICI{i}"] or 0) for i in range(1, n))
            if min(g) <= 0:
                excluded["gap", n] += 1
                continue
            group = days[row["loc"], d][n]
            if screen and any(all(abs(a-b) < Decimal(".002") for a, b in zip(g, h))
                              for _, _, h in group):
                excluded["near", n] += 1
                continue
            group.append((line, row["grpvar"], g))
    print("excluded", excluded, "retained fives and sixes",
          *(sum(len(day[n]) for day in days.values()) for n in (5, 6)))
    return days


def shape(g):
    total = sum(g)
    return tuple(float(x/total) for x in g)


def compare(first, last, bank):
    def nearest(g):
        return min((sum(abs(a-b) for a, b in zip(g, h)), line) for line, h in bank)

    left, right = nearest(first), nearest(last)
    diff = right[0] - left[0]
    return (0.5 if abs(diff) <= 1e-12 else float(diff > 0)), left, right


def evaluate(days, screen):
    previous = {}
    records = []
    missing = common = 0
    for (loc, d), calls in sorted(days.items()):
        if loc in previous and calls[6]:
            old, refs = previous[loc]
            shared = {r[1] for r in refs} & {r[1] for r in calls[6]}
            common += len(calls[6]) if shared else 0
            shapes = [(i, shape(g)) for i, _, g in refs]
            reverse = [(i, g[::-1]) for i, g in shapes]
            raw = [(i, tuple(map(float, g))) for i, _, g in refs]
            if not (screen and shared):
                for i, _, g in calls[6]:
                    a, b = shape(g[:4]), shape(g[1:])
                    win, left, right = compare(a, b, shapes)
                    rev = compare(a, b, reverse)[0]
                    h = tuple(map(float, g))
                    direct = compare(h[:4], h[1:], raw)[0]
                    records.append((loc, d, old, win, rev, direct))
                    if "--details" in sys.argv:
                        print("case", i, loc, d, old, win, rev, direct, *left, *right)
        elif calls[6]:
            missing += len(calls[6])
        if calls[5]:
            previous[loc] = d, calls[5]
    print("no earlier fives", missing, "shared group cases", common)
    return records


def report(rows, details=False):
    days = defaultdict(list)
    for loc, d, old, *scores in rows:
        days[d].append(scores)
    if not days:
        print("no support")
        return
    values = []
    for d, day in sorted(days.items()):
        means = list(map(fmean, zip(*day)))
        values.append(means)
        if details:
            print("day", d, len(day), *means)
    a, b, c = map(fmean, zip(*values))
    print(len(rows), len(days), *[round(100*x, 5) for x in (a, b, c, a-b)])
    return a, b, c


if __name__ == "__main__":
    for screen in (False, True):
        print("screen", screen)
        data = evaluate(read(Path(sys.argv[1]), screen), screen)
        print("wins", Counter(r[3] for r in data))
        print("overall: calls dates first reversed raw difference")
        report(data, "--details" in sys.argv)
        if screen:
            continue
        scores = []
        for site in sorted({r[0] for r in data}):
            print("site", site, end=" ")
            scores.append(report([r for r in data if r[0] == site]))
            print("omit", site, end=" ")
            report([r for r in data if r[0] != site])
        print("equal site", *map(fmean, zip(*scores)))
        for year in sorted({d.year for r in data for d in r[1:3]}):
            print("omit", year, end=" ")
            report([r for r in data if year not in (r[1].year, r[2].year)])
