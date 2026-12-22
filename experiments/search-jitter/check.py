import math
import sys
from bisect import bisect_right
from collections import Counter
from decimal import Decimal
from itertools import pairwise
from pathlib import Path
from statistics import median

import numpy as np
from scipy.io import loadmat

root = Path(sys.argv[1])
pairs = [
    ("sw14_119a", "sw14_119b", 1870170000),
    ("sw15_061b", "sw15_061c", 3833840000),
    ("sw15_078a", "sw15_078c", 2466840000),
    ("sw15_090a", "sw15_090b", 1449720000),
    ("sw15_091a", "sw15_091b", 2011470000),
]
limit = dict(
    sw14_119a=334400,
    sw14_119b=315900,
    sw15_061b=268000,
    sw15_078a=355700,
    sw15_090b=324550,
)
clicks = {tag: [] for a, b, _ in pairs for tag in (a, b)}
with (root / "clall.txt").open() as stream:
    next(stream)
    for line, record in enumerate(stream, 2):
        _, second, key, _ = record.split()
        tag = key.strip('"')
        if tag in clicks:
            clicks[tag].append((round(Decimal(second) * 1000000), line))


def veto(left, right):
    starts = {}
    for i in range(len(right) - 4):
        starts.setdefault(right[i] // 3000000, []).append(i)
    blocked = set()
    for i, t in enumerate(left[:-4]):
        key = t // 3000000
        for k in (key - 1, key, key + 1):
            for j in starts.get(k, []):
                if abs(t - right[j]) > 3000000:
                    continue
                lag = [left[i + n] - right[j + n] for n in range(5)]
                if all(abs(a - b) <= 3000 for a, b in pairwise(lag)):
                    first = (max(left[i + 4], right[j + 4]) + 9999999) // 10000000
                    blocked.update(range(first, first + 4))
    return blocked


def window(tag, end):
    t = stamps[tag]
    i = bisect_right(t, end - 10000000)
    j = bisect_right(t, end)
    chunk = t[i:j]
    if len(chunk) < 7 or end - chunk[-1] > 1500000 or end - chunk[0] < 8500000:
        return
    intervals = [b - a for a, b in pairwise(chunk)]
    if not all(280000 <= g <= 1500000 for g in intervals):
        return
    m = median(intervals)
    diff = median(abs(u - v) for u, v in pairwise(intervals))
    return [math.log(1 + 100 * diff / m), m / 1e6, j - i, intervals[-1] / 1e6]


ledger = np.loadtxt(root / "jitter.csv", delimiter=",", skiprows=1)
features = []
for first, second, lag in pairs:
    clocks = {first: 0, second: lag}
    stamps, records, sensors, stop = {}, {}, {}, {}
    for tag, c in clocks.items():
        marks, records[tag] = zip(*sorted(clicks[tag]))
        stamps[tag] = [m + c for m in marks]
        mat = loadmat(root / "S06" / (tag + "prh10.mat"), variable_names=["p", "pitch"])
        sensors[tag] = mat["p"].flatten().astype(float), mat["pitch"].flatten()
        stop[tag] = c + limit.get(tag, len(sensors[tag][0])) * 100000
    blocked = veto(stamps[first], stamps[second])
    totals = Counter()
    for s in range(0, min(stop.values()) // 1000000 + 1, 10):
        t = s * 1000000
        if t >= min(stop.values()) or t < lag + 25000000 or s // 10 in blocked:
            continue
        state = {}
        for tag, c in clocks.items():
            i = (t - c) // 100000
            z, p = sensors[tag]
            if z[i] >= 50 and abs(p[i]) <= math.pi / 4:
                state[tag] = [z[i], z[i] - z[i - 100], math.degrees(p[i])]
        if len(state) != 2:
            continue
        for a, b in [(first, second), (second, first)]:
            u, v = window(a, t - 15000000), window(a, t - 5000000)
            w, x = window(b, t - 10000000), window(b, t)
            if not all([u, v, w, x]):
                continue
            high = int(v[0] - u[0] >= 0.4)
            totals["issued", high] += 1
            y = window(b, t + 10000000)
            if not y or t + 10000000 >= stop[b]:
                totals["lost", high] += 1
                continue
            r = ledger[len(features)]
            lines = [
                records[tag][bisect_right(stamps[tag], cut) - 1]
                for tag, cut in [(a, t - 5000000), (b, t), (b, t + 10000000)]
            ]
            np.testing.assert_allclose(
                r[[0, 1, 2, 3, 4, 5, 6, 8, 9]],
                [int(a[-4:-1]), int(a == second), s, *lines, v[0], high, y[0]],
                rtol=0,
                atol=1e-12,
            )
            features.append(
                w
                + x
                + state[b]
                + u
                + v[1:]
                + state[a]
                + [abs(state[b][0] - state[a][0]), abs(v[1] - x[1])]
            )
    print(first, dict(totals))


def fit(values, targets, mask):
    mean = values[mask].mean(0)
    sigma = values[mask].std(0)
    sigma[sigma == 0] = 1
    design = np.column_stack((np.ones(len(values)), (values - mean) / sigma))
    penalty = math.sqrt(10) * np.eye(design.shape[1])[1:]
    model = np.linalg.lstsq(
        np.vstack((design[mask], penalty)),
        np.r_[targets[mask], np.zeros(len(penalty))],
        rcond=None,
    )[0]
    return design @ model


assert len(features) == len(ledger)
X = np.array(features)
days, high, y = ledger[:, [0, 8, 9]].T
for date in np.unique(days):
    mask = (days != date) & (days != 91)
    select = days == date
    b = fit(X[:, :11], y, mask)
    shared = fit(X, y, mask)
    update = shared + 0.1 * (high - np.clip(fit(X, high, mask), 0, 1))
    predicted = np.column_stack((b, shared, update))[select]
    np.testing.assert_allclose(predicted, ledger[select, 10:13], rtol=0, atol=1e-10)
    print(int(date), sum(select), np.mean((predicted - y[select, None]) ** 2, 0))
