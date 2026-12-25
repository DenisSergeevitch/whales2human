"""Second count in plain Python loops, no shared code. The same agent wrote both. recount.py S06"""
import math
import sys
from itertools import product
from statistics import mean, median

from scipy.io import loadmat

CLOCK = {"14_119a": 0, "14_119b": 1870.17, "15_061b": 0, "15_061c": 3833.84, "15_078a": 0, "15_078b": 1224.22, "15_078c": 2466.84,
         "15_090a": 0, "15_090b": 1449.72, "15_091a": 0, "15_091b": 2011.47, "16_133a": 0, "16_133b": 109.28}
D = {}
for t in CLOCK:
    m = loadmat(f"{sys.argv[1]}/sw{t}prh{'13' if t == '16_133b' else '10'}.mat", variable_names=["p", "fs"])
    fs, z = float(m["fs"].ravel()[0]), m["p"].ravel().tolist()
    if t == "15_078c":
        z = z[:int(16346 * fs)]

    def clock(i):
        return i / fs + CLOCK[t] + (11.23 if t == "15_091a" and i / fs > 6432 else 0)
    D[t], a = [], None
    for i in range(1, len(z)):
        if z[i] >= 10 and z[i - 1] < 10:
            a = i
        if z[i] < 10 and z[i - 1] >= 10 and a is not None:
            top = max(z[a:i])
            if top >= 200:
                D[t].append((clock(a), clock(i), math.log(median(x for x in z[a:i] if x >= .8 * top))))
            a = None


def over(u, v):
    return (min(u[1], v[1]) - max(u[0], v[0])) / min(u[1] - u[0], v[1] - v[0])


group = {}
for a in CLOCK:
    for b in CLOCK:
        if a < b and a[:6] == b[:6]:
            for i, u in enumerate(D[a]):
                for j, v in enumerate(D[b]):
                    o = over(u, v)
                    if o >= .5 and all(over(u, w) <= o for w in D[b]) and all(over(w, v) <= o for w in D[a]):
                        side = [abs(u[2] - D[b][k][2]) for k in (j - 1, j + 1) if 0 <= k < len(D[b])]
                        side += [abs(v[2] - D[a][k][2]) for k in (i - 1, i + 1) if 0 <= k < len(D[a])]
                        group.setdefault((a, b), []).append(abs(u[2] - v[2]) - mean(side))
g = [mean(v) for v in group.values()]
signs = [sum(s * x for s, x in zip(k, g)) <= sum(g) + 1e-12 for k in product((-1, 1), repeat=len(g))]
print(f"{sum(map(len, group.values()))} cases, {len(g)} pairs: {mean(g):+.3f}, p {mean(signs):.4f}")
