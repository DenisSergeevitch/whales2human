"""Second count in plain Python loops, no shared code. The same agent wrote both. recount.py S06"""
import random
import sys

from scipy.io import loadmat

CLOCK = {"14_119a": 0, "14_119b": 1870.17, "15_061b": 0, "15_061c": 3833.84, "15_078a": 0, "15_078b": 1224.22, "15_078c": 2466.84,
         "15_090a": 0, "15_090b": 1449.72, "15_091a": 0, "15_091b": 2011.47, "16_133a": 0, "16_133b": 109.28}
up = {}
for t in CLOCK:
    m = loadmat(f"{sys.argv[1]}/sw{t}prh{'13' if t == '16_133b' else '10'}.mat", variable_names=["p", "fs"])
    fs, z = float(m["fs"].ravel()[0]), m["p"].ravel().tolist()
    if t == "15_078c":
        z = z[:int(16346 * fs)]

    def clock(i):
        return i / fs + CLOCK[t] + (11.23 if t == "15_091a" and i / fs > 6432 else 0)
    came, start, most, up[t] = None, None, 0, []
    for i, d in enumerate(z):
        if d >= 10:
            if start is None:
                start, most = i, 0
            most = max(most, d)
        elif start is not None:
            if most >= 200:
                if came is not None:
                    up[t].append((came, clock(start)))
                came = clock(i)
            start = None
    if start is not None and most >= 200 and came is not None:
        up[t].append((came, clock(start)))
pairs = []
for a in up:
    for b in up:
        if a != b and a[:6] == b[:6]:
            for i, (x, _) in enumerate(up[a]):
                for j, (y, _) in enumerate(up[b]):
                    if 60 <= y - x <= 900 and all(abs(y - q) >= y - x for q, _ in up[a]) and all(abs(q - x) >= y - x for q, _ in up[b]):
                        pairs.append((a, i, b, j))


def place(v, k):
    return (sum(q < v[k] for q in v) + (sum(q == v[k] for q in v) - 1) / 2) / (len(v) - 1)


def both(r):
    one = [place(r[a], i) for a, i, _, _ in pairs if len(r[a]) >= 4]
    two = [place(r[b], j) for _, _, b, j in pairs if len(r[b]) >= 4]
    return sum(one) / len(one), sum(two) / len(two)


rest = {t: [y - x for x, y in v] for t, v in up.items()}
g, rnd, hi, lo = both(rest), random.Random(1), 0, 0
for _ in range(4999):
    n = both({t: rnd.sample(v, len(v)) for t, v in rest.items()})
    hi, lo = hi + (n[0] >= g[0] - 1e-9), lo + (n[1] <= g[1] + 1e-9)
print(f"{len(pairs)} cases; first {g[0]:.2f}, p {(1 + hi) / 5000:.4f}; second {g[1]:.2f}, p {(1 + lo) / 5000:.4f}")
