"""Second count with plain loops, no shared code. The same agent wrote both. recount.py S06 retag.csv"""
import csv
import random
import sys

from scipy.io import loadmat

ADD = {"14_119a": 0, "14_119b": 1870.17, "15_061b": 0, "15_061c": 3833.84, "15_078a": 0, "15_078b": 1224.22,
       "15_078c": 2466.84, "15_090a": 0, "15_090b": 1449.72, "15_091a": 0, "15_091b": 2011.47}
said = {}
for r in csv.DictReader(open(sys.argv[2], encoding="utf-8-sig")):
    said.setdefault(r["Tag"], []).append(float(r["TsTo"]))


def clock(tag, t):
    extra = 11.23 if tag == "15_091a" and t > 6432 else 12 if tag == "15_078c" and t > 16346 else 0
    return t + extra + ADD[tag]


stay = {}
for tag in ADD:
    m = loadmat(f"{sys.argv[1]}/sw{tag}prh10.mat", variable_names=["p", "fs"])
    p, fs = m["p"].ravel().tolist(), float(m["fs"].ravel()[0])
    left, down, out = None, False, []
    for i, z in enumerate(p):
        if z < 10:
            left, down = i, False
        elif z >= 200 and not down:
            down = True
            if left is None:
                continue
            j = left
            while j >= 0 and p[j] <= 50:
                j -= 1
            if j >= 0:
                out.append((clock(tag, j / fs), clock(tag, (left + 1) / fs)))
    stay[tag] = out
cases, apart = [], 0
tags = sorted(ADD)
for i, x in enumerate(tags):
    for y in tags[i + 1:]:
        if x[:6] != y[:6]:
            continue
        for a in stay[x]:
            for b in stay[y]:
                s, e = max(a[0], b[0]), min(a[1], b[1])
                if e - s < 60:
                    continue
                if abs(a[1] - b[1]) >= 60:
                    apart += 1
                    continue
                cases.append((s, e, [clock(t, v) for t in (x, y) for v in said.get("sw" + t[3:], [])]))
hit = sum(any(e - 60 < v <= e for v in w) for s, e, w in cases)
rnd, luck = random.Random(3), 0
for s, e, w in cases:
    n = 0
    for _ in range(4000):
        at = rnd.uniform(s + 60, e)
        n += any(at - 60 < v <= at for v in w)
    luck += n / 4000
print(f"{len(cases)} joint, {apart} apart; a coda in the last minute in {hit}, by luck {luck:.2f}")
quiet = sum(not any(e - 300 < v <= e for v in w) for s, e, w in cases)
after = sum(any(e < v <= e + 120 for v in w) for s, e, w in cases)
print(f"silent for the last 5 min in {quiet}, a coda in the 2 min after the first departure in {after}")
