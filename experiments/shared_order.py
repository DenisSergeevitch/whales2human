"""T-873. Change the order of only the three gaps shared by two windows."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import date, datetime
from decimal import Decimal
from fractions import Fraction as F
from itertools import permutations
from math import comb
from pathlib import Path
from statistics import mean

DOM = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
HEL = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"
ORDERS = list(permutations((1, 2, 3)))


def rows(path, dom):
    if hashlib.sha256(path.read_bytes()).hexdigest() != (DOM if dom else HEL):
        raise ValueError("Use the pinned S01 and S782M")
    with path.open(encoding="utf-8-sig", newline="") as f:
        for line, row in enumerate(csv.DictReader(f), 2):
            if dom:
                if not 1 <= int(row["codaNUM2018"]) <= 4930:
                    continue
                d = datetime.strptime(row["Date"], "%d/%m/%Y").date()
                n = int(row["nClicks"])
            else:
                if row["loc"] != "HEL":
                    continue
                d = date(*(int(row[x]) for x in ("year", "month", "day")))
                n = int(row["nclicks"])
            if n in (5, 6):
                g = [Decimal(row[f"ICI{i}"] or 0)*10**9 for i in range(1, n)]
                assert all(x == int(x) for x in g)
                if min(g) > 0:
                    yield d, line, tuple(map(int, g))


def l1(g, h):
    s, t = sum(g), sum(h)
    return F(sum(abs(x*t-y*s) for x, y in zip(g, h)), s*t)


def ranks(g, bank):
    levels = defaultdict(list)
    for day, _, h in bank:
        a, b = l1(g[:4], h), l1(g[1:], h)
        levels[min(a, b)].append((day, (a < b)-(b < a)))
    return [levels[x] for x in sorted(levels)]


def expected(levels, n, skip):
    # Group subsets by their best distance. At this rank either only
    # first, only last, or both edges attain the joint minimum.
    left = n
    delta = 0
    for bucket in levels:
        if left < 10:
            break
        if len(bucket) == 1:
            day, sign = bucket[0]
            if day != skip:
                left -= 1
                delta += sign*comb(left, 9)
        else:
            a = b = 0
            for day, sign in bucket:
                if day != skip:
                    left -= 1
                    a += sign == 1
                    b += sign == -1
            delta += comb(left+a, 10)-comb(left+b, 10)
    return 0.5 + delta/(2*comb(n, 10))


def summarize(cases, omit=None):
    day = defaultdict(list)
    for (d, line), values in cases.items():
        if d.year != omit:
            day[d].append(values)
    return tuple(map(mean, zip(*(tuple(map(mean, zip(*v))) for v in day.values()))))


def interaction(cells):
    # source first, target second: DD, DH, HD, HH
    return [100*(a-b-c+d) for a, b, c, d in zip(*cells)]


def run(data, year):
    print("through", year)
    banks = [[r for r in area if r[0].year <= year and len(r[2]) == 4] for area in data]
    tests = [[r for r in area if r[0].year > year and len(r[2]) == 5] for area in data]
    for i in range(2):
        print(i, "refs/dates, targets/dates, unused fives or sixes",
              *(v for block in [banks[i], tests[i]] for v in
                [len(block), len({r[0] for r in block})]),
              len(data[i])-len(banks[i])-len(tests[i]))
    omitted = [None]
    if year == 2005:
        for d in sorted({r[0] for bank in banks for r in bank}):
            if all(sum(r[0] != d for r in bank) >= 10 for bank in banks):
                omitted.append(d)
            else:
                print("cannot omit", d)
    cells = defaultdict(list)
    for i, bank in enumerate(banks):
        counts = Counter(r[0] for r in bank)
        relevant = [None]+[d for d in omitted[1:] if counts[d]]
        for j, targets in enumerate(tests):
            values = {skip: {} for skip in relevant}
            for day, line, g in targets:
                levels = [ranks((g[0], *(g[k] for k in order), g[-1]), bank)
                          for order in ORDERS]
                for skip in relevant:
                    values[skip][day, line] = tuple(
                        expected(v, len(bank)-counts[skip], skip) for v in levels)
            actual = values[None]
            gaps = {key: 100*(v[0]-mean(v)) for key, v in actual.items()}
            print("source,target", i, j, "extremes pp",
                  min((v, k) for k, v in gaps.items()), max((v, k) for k, v in gaps.items()))
            if "--details" in sys.argv:
                for key, row in actual.items():
                    print("case", i, j, *key, *row)
            for skip in omitted:
                cells[skip].append(summarize(values.get(skip, actual)))
            for y in sorted({r[0].year for area in tests for r in area}):
                cells[y].append(summarize(actual, y))
    for k, table in cells.items():
        v = interaction(table)
        if k is None:
            for order, row, gap in zip(ORDERS, zip(*table), v):
                print("order", *order, *(round(x*100, 6) for x in row), round(gap, 6))
            print("mean", *(round(mean(col)*100, 6) for col in table), mean(v))
        print("omit", k, "recorded minus mean pp", v[0]-mean(v))


if __name__ == "__main__":
    groups = [list(rows(Path(sys.argv[1]), True)), list(rows(Path(sys.argv[2]), False))]
    for cutoff in [2005, 2007]:
        run(groups, cutoff)
