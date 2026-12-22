"""Second count with plain loops, no shared code. The same agent wrote both. recount.py S06 retag.csv"""
import csv
import glob
import os
import sys

from scipy.io import loadmat

coda = {}
for r in csv.DictReader(open(sys.argv[2], encoding="utf-8-sig")):
    coda.setdefault(r["Tag"][2:], []).append(float(r["TsTo"]))
n = first = last = one = two = 0
for f in sorted(glob.glob(sys.argv[1] + "/sw*prh1*.mat")):
    tag = os.path.basename(f)[5:9]
    if tag not in coda:
        continue
    m = loadmat(f, variable_names=["p", "fs"])
    fs, p = float(m["fs"].ravel()[0]), m["p"].ravel().tolist()
    begin, most = None, 0
    for i in range(1, len(p)):
        if p[i] >= 5:
            if p[i - 1] < 5:
                begin, most = i, 0
            most = max(most, p[i])
        elif p[i - 1] >= 5 and begin is not None and most >= 200 and i - begin >= 600 * fs:
            a, b = begin / fs, i / fs
            if a >= min(coda[tag]) - 600 and b <= max(coda[tag]) + 600:
                x, y = any(0 < c - a <= 120 for c in coda[tag]), any(0 <= b - c < 120 for c in coda[tag])
                n, first, last, one, two = n + 1, first + x, last + y, one + (x and not y), two + (y and not x)
print(f"{n} dives, down {first}, up {last}, only down {one}, only up {two}")
