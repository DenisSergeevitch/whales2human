"""Second count with plain loops, no shared code. The same agent wrote both. recount.py S06"""
import random
import sys
from statistics import median

from scipy.io import loadmat

ADD = {"14_119a": 0, "14_119b": 1870.17, "15_061b": 0, "15_061c": 3833.84, "15_078a": 0, "15_078b": 1224.22,
       "15_078c": 2466.84, "15_090a": 0, "15_090b": 1449.72, "15_091a": 0, "15_091b": 2011.47}
dive = {}
for tag, add in ADD.items():
    m = loadmat(f"{sys.argv[1]}/sw{tag}prh10.mat", variable_names=["p", "fs"])
    fs, p = float(m["fs"].ravel()[0]), m["p"].ravel().tolist()
    if tag == "15_078c":
        p = p[:int(16346 * fs)]
    out, start, most = [], None, 0
    for i, z in enumerate(p):
        t = i / fs + add + (11.23 if tag == "15_091a" and i / fs > 6432 else 0)
        if z < 10:
            if start is not None and most >= 200:
                out.append((start, t))
            start, most = None, 0
            up = t
        else:
            if start is None and i > 0 and p[i - 1] < 10:
                start = t
            most = max(most, z)
    dive[tag] = out
pairs = []
for x in sorted(ADD):
    for y in sorted(ADD):
        if x < y and x[:6] == y[:6]:
            for i, a in enumerate(dive[x]):
                for j, b in enumerate(dive[y]):
                    if abs(a[0] - b[0]) < 60:
                        pairs.append((x, i, y, j))
real = median(abs(dive[x][i][1] - dive[y][j][1]) / 60 for x, i, y, j in pairs)
rnd, near, mid = random.Random(4), 0, []
for _ in range(4000):
    new = {t: rnd.sample([b - a for a, b in v], len(v)) for t, v in dive.items()}
    mid.append(median(abs(dive[x][i][0] + new[x][i] - dive[y][j][0] - new[y][j]) / 60 for x, i, y, j in pairs))
print(f"{sum(map(len, dive.values()))} dives, {len(pairs)} pairs, median {real:.1f} min apart, by chance {median(mid):.1f}, as near in {sum(v <= real + 1e-9 for v in mid)} of 4000")
