"""Second calculation. Usage: check.py S28V.xlsx S782M.csv S02.csv  (openpyxl, standard library)

Medians over calls, dates and years, and the median of slopes between all pairs of years.
"""
import csv
import itertools
import random
import statistics as st
import sys
from collections import defaultdict
from math import exp, log

import openpyxl

random.seed(2)
series = defaultdict(lambda: defaultdict(list))
rows = openpyxl.load_workbook(sys.argv[1], read_only=True)["FULL"].iter_rows(values_only=True)
head = next(rows)
at = {n: head.index(n) for n in ("Year", "Month", "Day", "LocName", "NumClicks", "ICI1", "ICI2", "ICI3", "ICI4")}
for r in rows:
    if r[at["NumClicks"]] == 5:
        g = [float(r[at[f"ICI{k}"]] or 0) for k in range(1, 5)]
        if min(g) > 0:
            key = ("", r[at["Year"]], (r[at["LocName"]], r[at["Month"]], r[at["Day"]]))
            if g[0] > 1.4 * g[2] and g[1] > 1.4 * g[3]:
                series["Caribbean 1+1+3"][key].append(log(sum(g)))
            if max(g) < 1.4 * min(g):
                series["Caribbean even"][key].append(log(sum(g)))
for r in csv.DictReader(open(sys.argv[2], encoding="utf-8-sig", newline="")):
    if r["codacontam"] == "clean" and int(float(r["nclicks"])) == 4:
        g = [float(r[f"ICI{k}"]) for k in (1, 2, 3)]
        if min(g) > 0 and r["loc"] in ("BAL", "HEL"):
            series["Balearic" if r["loc"] == "BAL" else "Hellenic"]["", int(r["year"]), r["date"]].append(log(sum(g)))
pacific = defaultdict(list)
for r in csv.DictReader(open(sys.argv[3], encoding="utf-8-sig", newline="")):
    n = int(float(r["nclicks"]))
    if r["clan_name"] != "#N/A" and len(r["date"]) == 10 and 3 <= n <= 10 and float(r["duration"]) > 0:
        pacific[r["clan_name"], n].append((int(r["year"]), r["loc"] + r["date"], log(float(r["duration"]))))
for (clan, _), v in pacific.items():
    mid = st.median(x for *_, x in v)
    for year, date, x in v:
        series["Pacific"][clan, year, date].append(x - mid)


def slope(groups, turn=False):
    pairs = []
    for years in groups.values():
        y = [v for _, v in years]
        if turn:
            random.shuffle(y)
        pairs += [(b - a) / (q - p) * 10 for ((p, _), a), ((q, _), b) in itertools.combinations(zip(years, y), 2)]
    return st.median(pairs)


for name in ("Caribbean 1+1+3", "Caribbean even", "Balearic", "Hellenic", "Pacific"):
    dates = defaultdict(list)
    for (clan, year, _), v in series[name].items():
        if len(v) >= 3:
            dates[clan, year].append(st.median(v))
    groups = defaultdict(list)
    for (clan, year), v in sorted(dates.items()):
        groups[clan].append((year, st.median(v)))
    groups = {k: v for k, v in groups.items() if len(v) >= 3}
    real = slope(groups)
    fake = [slope(groups, True) for _ in range(2000)]
    print(f"{name:16} years {sum(map(len, groups.values())):2}  {100 * (exp(real) - 1):+.1f}% per decade  p {(1 + sum(abs(f) >= abs(real) for f in fake)) / 2001:.4f}")
