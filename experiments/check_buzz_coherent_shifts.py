"""Recount exported predictions without NumPy or the forecasting implementation."""
import csv
import math
import statistics
import sys
from collections import defaultdict

with open(sys.argv[1], newline="") as f:
    rows = list(csv.DictReader(f))
with open(sys.argv[2], newline="") as f:
    controls = list(csv.DictReader(f))
groups = defaultdict(list)
for row in rows:
    groups[row["pair"], row["recipient"]].append(row)
assert len(rows) == 1542 and len(groups) == 8
assert len({r["Brow"] for r in rows}) == len(rows)
assert len(controls) == 200 and len({c["draw"] for c in controls}) == 200

def mse(column):
    pairs = defaultdict(list)
    for (p, b), g in groups.items():
        pairs[p].append(statistics.mean(
            (float(r[column])-float(r["y"]))**2 for r in g))
    return statistics.mean(statistics.mean(v) for v in pairs.values())

for key, g in sorted(groups.items()):
    print(*key, len(g), sum(int(r["flag"]) for r in g))
b, p = math.sqrt(mse("joint")), math.sqrt(mse("plus"))
gain = 1-p/b
rank = sum(float(r["gain"]) >= gain for r in controls)
seams = sum(int(r["seams"]) for r in controls)
assert sum(int(r["flag"]) for r in rows) == 778
assert abs(b-36.99808044641515) < 1e-8
assert abs(p-37.07267633814738) < 1e-8
assert rank == 188 and seams == 26876
print("Independent CSV recount:", b, p, gain, rank, seams)
