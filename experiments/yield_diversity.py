"""T-858. Compare recording yield after fixing the number of codas drawn."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import date, datetime
from fractions import Fraction as F
from itertools import combinations
from math import comb
from pathlib import Path
from statistics import mean

import openpyxl

HASHES = (
    "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29",
    "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
)


def dominica(path, sheet):
    with path.open(encoding="utf-8-sig", newline="") as f:
        raw = {int(r["codaNUM2018"]): r for r in csv.DictReader(f)
               if 1 <= int(r["codaNUM2018"]) <= 4930}
    assert len(raw) == 4930
    wb = openpyxl.load_workbook(sheet, read_only=True, data_only=True)
    it = wb["allcodas"].values
    fields = next(it)
    flags = Counter()
    for values in it:
        r = dict(zip(fields, values))
        key = r["codaNUM2018"]
        if not isinstance(key, int) or not 1 <= key <= 4930:
            continue
        c = raw.pop(key)
        day = datetime.strptime(c["Date"], "%d/%m/%Y").date()
        n = int(c["nClicks"])
        assert (day, n, c["Unit"], c["IDN"]) == (
            r["Date"].date(), r["nClicks"], r["Unit"], str(r["IDN"]))
        assert abs(float(c["ICI1"]) - r["ICI1"]) < 1e-7 and r["REC"]
        flags.update(k for k in ("URN", "AIS_Data") if r[k] is not None)
        if "NOISE" not in c["CodaType"]:
            yield day, c["Unit"], n, r["REC"], c["CodaType"]
    wb.close()
    assert not raw
    print("nonblank URN, AIS_Data", flags["URN"], flags["AIS_Data"])


def mediterranean(path, units=False):
    keys = set()
    files = {}
    with path.open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            assert r["codanum"] and r["codanum"] not in keys
            keys.add(r["codanum"])
            d = date(*(int(r[k]) for k in ("year", "month", "day")))
            n = int(r["nclicks"])
            if r["codatype"] in ("", "NA") or any(
                    float(r[f"ICI{i}"]) <= 0 for i in range(1, n)):
                continue
            rec = r["loc"], r["grpvar"], r["file"]
            assert files.setdefault(rec, d) == d
            if units and (r["loc"] != "HEL" or not r["socunit"]):
                continue
            yield d, r["socunit"] if units else r["loc"], n, rec, r["codatype"]
    print("Mediterranean input rows", len(keys))


def value(c, k):
    n = c.total()
    if k == 2:
        return 1 - F(sum(comb(x, 2) for x in c.values()), comb(n, 2))
    return sum(1 - F(comb(n-x, k), comb(n, k)) for x in c.values())


def score(rows, k=2, factor=1, fives=True, minimum=2):
    cells = defaultdict(lambda: defaultdict(Counter))
    for day, group, n, rec, label in rows:
        if n == 5 or not fives:
            cells[day, group, n][rec][label] += 1
    totals = Counter()
    days = defaultdict(list)
    primary = k == 2 and factor == 1 and fives and minimum == 2
    for (day, group, n), files in sorted(cells.items()):
        totals["files"] += len(files)
        totals["codas"] += sum(c.total() for c in files.values())
        good = {rec: c for rec, c in files.items() if c.total() >= max(k, minimum)}
        totals["short"] += len(files)-len(good)
        pairs = []
        used = set()
        order = sorted(good, key=lambda rec: good[rec].total())
        for first, second in combinations(order, 2):
            small, large = good[first], good[second]
            if small.total() == large.total():
                totals["ties"] += 1
                continue
            if large.total() < factor*small.total():
                totals["below factor"] += 1
                continue
            used.update([first, second])
            pairs.append((value(large, k), value(small, k)))
        if pairs:
            totals["strata"] += 1
            totals["pairs"] += len(pairs)
            totals["included codas"] += sum(good[x].total() for x in used)
            days[day].append(tuple(map(mean, zip(*pairs))))
            if primary:
                print("cell", day, group, len(pairs),
                      *(round(float(z), 8) for z in days[day][-1]))
    daily = {d: tuple(map(mean, zip(*a))) for d, a in days.items()}
    delta = {d: x-y for d, (x, y) in daily.items()}
    print("minimum", max(k, minimum), "draw", k, "factor", factor, "fives", fives, len(cells), totals)
    print("dates, years, larger, smaller, gap", len(daily), len({d.year for d in daily}),
          *(round(float(mean(z)), 8) for z in zip(*daily.values())),
          round(float(mean(delta.values())), 8))
    print("wins ties losses", *(sum((v > 0)-(v < 0) == i for v in delta.values())
                               for i in (1, 0, -1)))
    for key in (lambda d: d, lambda d: d.year):
        omit = {x: float(mean(v for d, v in delta.items() if key(d) != x))
                for x in sorted(set(map(key, delta)))}
        print("omissions", min(omit.values()), max(omit.values()))
    if primary:
        for d, v in sorted(delta.items()):
            print("date", d, float(v))


if __name__ == "__main__":
    paths = list(map(Path, sys.argv[1:]))
    for path, h in zip(paths, HASHES, strict=True):
        if hashlib.sha256(path.read_bytes()).hexdigest() != h:
            raise ValueError("Use pinned S01, S82R, S782M in order")
    for gen in (dominica(*paths[:2]), mediterranean(paths[2])):
        obs = list(gen)
        print("retained", len(obs))
        score(obs)
        score(obs, factor=2)
        score(obs, fives=False)
        score(obs, k=5)
        score(obs, minimum=3)
        score(obs, minimum=5)
    print("Hellenic probable units")
    score(list(mediterranean(paths[2], units=True)))
