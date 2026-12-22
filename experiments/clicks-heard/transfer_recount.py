"""Recount the transfer score from its locators and the raw worksheets, without the scorer.

transfer_recount.py DATA_DIR SCORE_OUTPUT
Types are matched here by nearest mean rhythm, a different rule, so a few may differ.
"""
import csv
import sys
from collections import defaultdict
from pathlib import Path

import xlrd

data, out = Path(sys.argv[1]), Path(sys.argv[2]).read_text().split("match\n", 1)[1].split()
refs = defaultdict(list)
for r in csv.DictReader(open(data / "S01/retag.csv", encoding="utf-8")):
    n = int(float(r["nClicks"]))
    g = [float(r[f"ICI{i}"] or 0) for i in range(1, min(n, 41))]
    if 3 <= n <= 41 and min(g) > 0:
        refs[n, r["guy_coda_type"]].append(g)
mean = {k: [sum(c) / len(v) for c in zip(*v)] for k, v in refs.items() if len(v) >= 3}
sheets, bad_dose, bad_type, tally = {}, 0, [], [[0, 0], [0, 0]]


def clicks(name, row):
    if name not in sheets:
        f = data / ("Remote" if name.startswith("CETI") else "S04") / (name + ".xls")
        sheets[name] = xlrd.open_workbook(f).sheet_by_index(0)
    v = sheets[name].row_values(row - 1)
    return [float(x) for x in (v if name.startswith("CETI") else v[4:]) if x != ""]


def kind(t):
    g = [b - a for a, b in zip(t, t[1:])]
    c = [(sum((x - y) ** 2 for x, y in zip(g, m)) / sum(g) ** 2, k[1]) for k, m in mean.items() if k[0] == len(t)]
    return min(c)[1] if c else str(len(t))


for name, item in zip(out[::2], out[1::2]):
    b, a, k, y = map(int, item.split(":"))
    B, A = clicks(name, b), clicks(name, a)
    heard = len([x for x in A if x <= B[0] - .1])
    bad_dose += heard != k or not A[0] < B[0] < A[-1] + 2
    tally[heard >= 3][0] += y
    tally[heard >= 3][1] += 1
    if (kind(A) == kind(B)) != bool(y):
        bad_type.append((name, b, a, kind(A), kind(B), y))
print("cases", sum(t[1] for t in tally), "| dose or window errors", bad_dose, "| blind", tally[0], "| informed", tally[1])
print("match differs under the nearest-mean type rule", len(bad_type), bad_type)
