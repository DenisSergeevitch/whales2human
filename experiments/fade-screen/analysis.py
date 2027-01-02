"""Does the evenness screen pick buzz candidates that survive attenuation at the same printed sound level?"""
import csv
import hashlib
from pathlib import Path
from collections import Counter, defaultdict
from fractions import Fraction
import re

FILES = {
    "experiments/whale-buzzes/buzzes.csv":
        "ee00e89df32f2e7c9d0b55283554e42dba631b7f6ff8814b92b4fef2c78e0dc1",
    "experiments/louder-sea/singles.csv":
        "efa31ac1d9d9e0692a5933a9a0614a8d7bdc5bfc5596e986ec93b7cd32d13476",
}


def load(path):
    f = Path(path)
    if hashlib.sha256(f.read_bytes()).hexdigest() != FILES[path]:
        raise ValueError(f"Unexpected input {path}")
    with f.open(encoding="utf8", newline="") as stream:
        return list(csv.DictReader(stream))


table1, table2 = map(load, FILES)


def estimate(rows, extra=None, verify=False):
    cells = defaultdict(list)
    for day, db, clicks, high, hit in rows:
        k = (db, day if extra == "date" else clicks.bit_length()-1 if extra == "size" else 0)
        cells[k].append((high, hit))
    numerator = denominator = check = Fraction(0)
    used = strata = 0
    for cases in cells.values():
        yes = [y for x, y in cases if x]
        no = [y for x, y in cases if not x]
        if not yes or not no:
            continue
        n, m = len(yes), len(no)
        weight = Fraction(n*m, n+m)
        numerator += weight * (Fraction(sum(yes), n) - Fraction(sum(no), m))
        denominator += weight
        used += n+m
        strata += 1
        if verify:
            check += Fraction(sum(a-b for a in yes for b in no), n+m)
    if verify:
        assert numerator == check
    return (float(numerator / denominator) if denominator else None), used, strata


buzzes = {r["buzz"]: r for r in table1}
assert len(buzzes) == len(table1)
groups = defaultdict(list)
excluded = Counter()
for s in table2:
    r = buzzes.get(s["buzz"])
    if not r:
        excluded["unlinked"] += 1
    elif r["counts"] != "yes" or r["both_say_buzz"] != "yes":
        excluded["not a counted flag"] += 1
    elif not r["more_even_than"] or s["again_3"] not in {"yes", "no"}:
        excluded["missing"] += 1
    else:
        day = re.search(r"([0-9]{8})T", s["buzz"]).group(1)
        assert s["date"] == day
        groups[s["place"]].append((day, float(s["db_over_noise"]), int(s["clicks"]),
                                   float(r["more_even_than"]) >= .95, s["again_3"] == "yes"))

print("list, singles, omissions", len(table1), len(table2), dict(excluded))
for place, rows in sorted(groups.items()):
    print(place, len(rows))
    for label in (True, False):
        selected = [y for _, _, _, h, y in rows if h == label]
        print("high" if label else "low", sum(selected), "/", len(selected))
    for extra in (None, "date", "size"):
        contrast, used, count = estimate(rows, extra, True)
        print("dB plus", extra, "used, strata, difference", used, count,
              "%.6f" % contrast if contrast is not None else "unsupported")
    leave = []
    missing = []
    for d in sorted({r[0] for r in rows}):
        contrast, _, _ = estimate([r for r in rows if r[0] != d])
        if contrast is None:
            missing.append(d)
        else:
            leave.append((contrast, d))
    print("unsupported omissions", missing)
    if leave:
        print(len(leave), "date omissions, difference %.6f (%s) to %.6f (%s)"
              % (*min(leave), *max(leave)))
