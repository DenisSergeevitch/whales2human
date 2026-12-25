"""Second count with plain loops, no shared code. The same agent wrote both. The first version shared the fixed limit of 10 degrees and with it the error. recount.py S06"""
import math
import sys
from statistics import median

from scipy.io import loadmat

ADD = {"14_119a": 0, "14_119b": 1870.17, "15_061b": 0, "15_061c": 3833.84, "15_078a": 0, "15_078b": 1224.22,
       "15_078c": 2466.84, "15_090a": 0, "15_090b": 1449.72, "15_091a": 0, "15_091b": 2011.47}
dive = {}
for tag, add in ADD.items():
    m = loadmat(f"{sys.argv[1]}/sw{tag}prh10.mat", variable_names=["p", "fs", "pitch"])
    fs = float(m["fs"].ravel()[0])
    p, pitch = m["p"].ravel().tolist(), [math.degrees(v) for v in m["pitch"].ravel().tolist()]
    if tag == "15_078c":
        p = p[:int(16346 * fs)]
    clock = lambda i: i / fs + add + (11.23 if tag == "15_091a" and i / fs > 6432 else 0)  # noqa: E731
    out, last, down = [], None, False
    for i, z in enumerate(p):
        if z < 10:
            last, down = i, False
        elif z >= 200 and not down:
            down = True
            if last is None:
                continue
            j = last
            while j >= 0 and p[j] <= 50:
                j -= 1
            if j < 0:
                continue
            g = last
            while p[g] >= 2:
                g -= 1
            b = g
            flat = [sum(pitch[q - 5:q + 5]) / 10 for q in range(max(j, g - int(120 * fs)), g - int(20 * fs)) if p[q] < 2]
            if len(flat) < 10 * fs:
                continue
            while sum(pitch[b - 5:b + 5]) / 10 <= median(flat) - 10:
                b -= 1
            out.append((clock(j), clock(b), clock(g), clock(last + 1)))
    dive[tag] = out
gaps, early = [], 0
for x in sorted(ADD):
    for y in sorted(ADD):
        if x < y and x[:6] == y[:6]:
            for a in dive[x]:
                for b in dive[y]:
                    if min(a[3], b[3]) - max(a[0], b[0]) >= 60 and abs(a[3] - b[3]) < 60:
                        one, two = (a, b) if a[1] < b[1] else (b, a)
                        gaps.append(two[1] - one[1])
                        early += two[1] < one[2]
print(f"{len(gaps)} joint departures, median gap between the bends {median(gaps):.1f} s, within 3 s {sum(g <= 3 for g in gaps)}, within 10 s {sum(g <= 10 for g in gaps)}, second bent before the first was gone {early}")
