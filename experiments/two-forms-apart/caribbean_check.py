"""A second count of plan-2.md without code from caribbean.py. Standard library, openpyxl only to read the workbook.
Usage: python3 -I experiments/two-forms-apart/caribbean_check.py S28V.xlsx DominicaCodas.csv"""
import csv
import datetime
import hashlib
import math
import pathlib
import random
import statistics
import sys
from collections import defaultdict

import openpyxl

for path, digest in zip(sys.argv[1:3], ("0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8", "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45")):
    if hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest() != digest:
        sys.exit("unexpected input file")
types = {}
for r in csv.DictReader(open(sys.argv[2], encoding="utf-8-sig")):
    d, m, y = (int(x) for x in r["Date"].replace("-", "/").split("/"))
    n = int(r["nClicks"])
    gaps = tuple(int(round(1000 * float(r[f"ICI{i}"] or 0))) for i in range(1, 6))
    types.setdefault((datetime.date(y, m, d), n, gaps), r["CodaType"])
sheet = openpyxl.load_workbook(sys.argv[1], read_only=True, data_only=True)["FULL"].iter_rows(values_only=True)
head = {name: i for i, name in enumerate(next(sheet))}
calls = []
for r in sheet:
    at = lambda name: r[head[name]]
    try:
        date, n = datetime.date(int(at("Year")), int(at("Month")), int(at("Day"))), int(at("NumClicks"))
    except (TypeError, ValueError):
        continue
    gaps = tuple(int(round(1000 * float(at(f"ICI{i}") or 0))) for i in range(1, 6))
    kind = types.get((date, n, gaps))
    if kind and "NOISE" not in kind and n >= 3 and float(at("TotalDur") or 0) > 0:
        calls.append(((str(at("FVUnit")), date), str(at("REC")), kind, float(at("TotalDur")) / (n - 1), n))
many = defaultdict(list)
for c in calls:
    many[c[2]].append(c)
many = {k: v for k, v in many.items() if len(v) >= 30}
pace = {k: math.log(statistics.median(c[3] for c in v)) for k, v in many.items()}
size = {k: v[0][4] for k, v in many.items()}
names = sorted(many)
found = {}
for i, a in enumerate(names):
    for b in names[i + 1:]:
        day = defaultdict(lambda: defaultdict(str))
        for c in many[a] + many[b]:
            day[c[0]][c[1]] += "a" if c[2] == a else "b"
        inside, between = [], []
        for files in day.values():
            whole = "".join(files.values())
            big = [f for f in files.values() if len(f) >= 3]
            if min(whole.count("a"), whole.count("b")) < 3 or len(big) < 2 or len(set("".join(big))) < 2:
                continue
            same = [x != y for f in big for p, x in enumerate(f) for y in f[p + 1:]]
            other = [x != y for p, f in enumerate(big) for g in big[p + 1:] for x in f for y in g]
            inside.append(sum(same) / len(same))
            between.append(sum(other) / len(other))
        if len(inside) >= 5:
            found[a, b] = 1 - sum(inside) / sum(between)


def order(v):
    s = sorted(v)
    return [(s.index(x) + len(s) - s[::-1].index(x) - 1) / 2 for x in v]


def link(value):
    return statistics.correlation(order([abs(value[a] - value[b]) for a, b in found]), order(list(found.values())))


real, rng, hit = link(pace), random.Random(11), 0
for _ in range(5000):
    v = list(pace.values())
    rng.shuffle(v)
    hit += link(dict(zip(pace, v))) >= real - 1e-12
print(f"{sum(map(len, many.values()))} calls, {len(many)} types, {len(found)} pairs; middle K {statistics.median(found.values()):+.3f}; link {real:+.3f}, p {(hit + 1) / 5001:.4f}")
clicks = link(size)
both = statistics.correlation(order([abs(pace[a] - pace[b]) for a, b in found]), order([abs(size[a] - size[b]) for a, b in found]))
print(f"with clicks held fixed {(real - clicks * both) / math.sqrt((1 - clicks ** 2) * (1 - both ** 2)):+.3f}")


def deal():
    now, hit = link(pace), 0
    for _ in range(5000):
        v = list(pace.values())
        rng.shuffle(v)
        hit += link(dict(zip(pace, v))) >= now - 1e-12
    return f"{len(found)} pairs, link {now:+.3f}, p {(hit + 1) / 5001:.4f}"


# After the score: the long types 6i to 10i are one family of like calls and make many of the pairs with little between them
whole = dict(found)
found = {k: v for k, v in whole.items() if not (k[0].endswith("i") and k[1].endswith("i"))}
print("without pairs of two types that end in i:", deal())
found = {k: v for k, v in whole.items() if not k[0].endswith("i") and not k[1].endswith("i")}
print("without any type that ends in i:", deal())
