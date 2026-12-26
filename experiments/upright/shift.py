"""How far did single whales move with the new vertical?    python3 shift.py PUBLISHED/whales.csv NEW/whales.csv

A whale is the same if it was heard in the same recording, from and to the same second within 10 s, and nobody else fits. Bearings are not compared: their zero is another one."""
import csv
import sys

import numpy as np


def read(path):
    out = {}
    for r in csv.DictReader(open(path)):
        out.setdefault((r["deployment"], r["file"]), []).append([float(r[k]) for k in ("first", "last", "depth", "range")])
    return out


A, B = read(sys.argv[1]), read(sys.argv[2])
D = {}
for k, old in A.items():
    for w in old:
        fit = [v for v in B.get(k, []) if abs(v[0] - w[0]) <= 10 and abs(v[1] - w[1]) <= 10]
        back = [v for v in old if abs(v[0] - w[0]) <= 10 and abs(v[1] - w[1]) <= 10]
        if len(fit) == 1 and len(back) == 1:
            D.setdefault(k[0], []).append((fit[0][2] - w[2], fit[0][3] / w[3] - 1))
print("recorder  whales in both | depth, new less published: middle, half within | range: middle, half within")
for n, v in D.items():
    z, r = np.array(v).T
    if n != "ble384":
        print(f"{n}  {len(v):5d} | {np.median(z):+5.0f} m {np.median(abs(z)):4.0f} m | {np.median(r):+5.0%} {np.median(abs(r)):4.0%}")
