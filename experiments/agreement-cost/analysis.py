"""What does requiring two audio votes cost on picture-positive rows and their own comparison windows?"""
import csv
import hashlib
from pathlib import Path
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from itertools import combinations
from math import inf
import re

FILES = {
    "experiments/whale-buzzes/buzzes.csv":
        "ee00e89df32f2e7c9d0b55283554e42dba631b7f6ff8814b92b4fef2c78e0dc1",
    "experiments/whale-buzzes/controls.csv":
        "d50e5be22fed95133cfead2f6bcd08e9a50c233025ea58ec7048639ed303bdb4",
}


def load(path):
    f = Path(path)
    if hashlib.sha256(f.read_bytes()).hexdigest() != FILES[path]:
        raise ValueError(f"Unexpected input {path}")
    with f.open(encoding="utf8", newline="") as stream:
        return list(csv.DictReader(stream))


table1, table2 = map(load, FILES)


def votes(r):
    x, y = r["astra_hears"] == "buzz", r["gemini_hears"] == "buzz"
    return {"both": x and y, "astra": x, "gemini": y, "either": x or y}


def audit(rows, detail=False):
    totals = {}
    for rule in ("both", "astra", "gemini", "either"):
        states = Counter((x[rule], y[rule]) for _, x, y in rows)
        a = states[1, 0] + states[1, 1]
        b = states[0, 1] + states[1, 1]
        totals[rule] = a, b
        if detail:
            print(rule, "candidate, control, net", a, b, a - b,
                  "states 00 01 10 11", *(states[p] for p in [(0,0),(0,1),(1,0),(1,1)]))
    base, cost = totals["both"]
    lower = Fraction(0)
    for a, b in totals.values():
        assert a >= base and b >= cost
        if b == cost and a > base:
            lower = inf
        elif b > cost:
            lower = max(lower, Fraction(a - base, b - cost))
    # Independent check at all crossings and on every open price interval.
    knots = {Fraction(0)}
    for (a, b), (x, y) in combinations(totals.values(), 2):
        if b != y and Fraction(a - x, b - y) >= 0:
            knots.add(Fraction(a - x, b - y))
    knots = sorted(knots)
    mids = [(x + y) / 2 for x, y in zip(knots, knots[1:])]
    for p in knots + mids + [knots[-1] + 1]:
        maximum = max(a - p*b for a, b in totals.values())
        assert (base - p*cost == maximum) == (p >= lower)
    return lower


candidates = {r["buzz"]: r for r in table1}
assert len(candidates) == len(table1)
controls = defaultdict(list)
drop = Counter()
for row in table2:
    if row["witness"] == "ears":
        controls[row["buzz"]].append(row)
    else:
        drop["other witness"] += 1
pairs = []
for key, options in controls.items():
    ref = min(options, key=lambda r: Decimal(r["second_in_recording"]))
    drop["duplicate controls"] += len(options) - 1
    if key not in candidates:
        drop["not linked"] += 1
        continue
    trial = candidates[key]
    if any("ears" in r["set_up"] for r in (trial, ref)):
        drop["setup"] += 1
    elif trial["counts"] != "yes":
        drop["not representative"] += 1
    elif trial["both_say_buzz"] != "yes":
        drop["not both flagged"] += 1
    elif not all(r[ear] for r in (trial, ref) for ear in ("astra_hears", "gemini_hears")):
        drop["no audio votes"] += 1
    else:
        date = re.search(r"([0-9]{8})T", key).group(1)
        pairs.append((date, votes(trial), votes(ref)))
assert len(pairs) + sum(drop.values()) == len(table2)
print("list, control table, linked trials", len(table1), len(table2), len(pairs), dict(drop))
if not pairs:
    raise SystemExit("No trials")
full = audit(pairs, detail=True)
print("joint rule optimal at and above", full)
days = sorted({x[0] for x in pairs})
print(len(days), "recording dates")
limits = []
print("date pairs joint-only positives candidate/control, threshold without date")
for day in days:
    here = [x for x in pairs if x[0] == day]
    subset = [x for x in pairs if x[0] != day]
    if not subset:
        raise SystemExit("No omission support")
    limit = audit(subset)
    limits.append((limit, day))
    print(day, len(here), sum(x["both"] and not y["both"] for _, x, y in here),
          sum(y["both"] and not x["both"] for _, x, y in here), limit)
print("omission limits", min(limits), max(limits))
print("joint threshold over full and omissions", max(full, max(limits)[0]))
