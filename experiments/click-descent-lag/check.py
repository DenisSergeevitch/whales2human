"""Separate run finder, forward pressure scan and endpoint count."""

import sys
from bisect import bisect_left
from collections import Counter
from itertools import pairwise, permutations, product
from math import isfinite
from pathlib import Path
from statistics import median

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score


def starts(x, others):
    shared = set()
    for y in others:
        for i in range(len(x) - 4):
            k = bisect_left(y, x[i])
            for j in range(max(k - 9, 0), min(k + 10, len(y) - 4)):
                if abs(x[i] - y[j]) < 2.5 and all(
                    abs((x[i + l] - x[i + l - 1]) - (y[j + l] - y[j + l - 1])) < 0.002
                    for l in range(1, 5)
                ):
                    shared.update(x[i : i + 5])
    return shared


def intervals(grouped, raw):
    times = {}
    runs = {}
    for tag, (x, z) in raw.items():
        keep = [
            i
            for i, t in enumerate(x)
            if (not i or t - x[i - 1] > 0.2) and (i + 1 == len(x) or x[i + 1] - t > 0.2)
        ]
        times[tag] = x[keep].tolist()
        splits = [0] + [k for k, t in enumerate(times[tag]) if k and t - times[tag][k - 1] >= 480]
        out = []
        for i, j in pairwise(splits):
            a, b = times[tag][i], times[tag][j - 1]
            if (i or a >= 480) and b - a >= 600 and median(z[keep[i:j]]) >= 200:
                out.append((a, b))
        runs[tag] = out
    for tag, x in times.items():
        shared = set()
        for g in grouped:
            if tag in g:
                shared.update(
                    t - g[tag]
                    for t in starts(
                        [u + g[tag] for u in x],
                        [[u + g[j] for u in times[j]] for j in g if j != tag],
                    )
                )
        runs[tag] = [(s, e) for s, e in runs[tag] if all(abs(t - e) >= 60 for t in shared)]
    return runs


def scan(tag, spans, tracks):
    if tag not in tracks:
        return {}
    p, low, high = tracks[tag]
    result = {}
    for n, (s, e) in enumerate(spans, 1):
        surf = first = second = None
        for k in range(low, high):
            seam = tag.endswith("091a") and k >= 64324
            tick = k / 10 + (11.23 if seam else 0)
            if tick > (s + e) / 2:
                break
            if (seam and k == 64324) or not isfinite(p[k]):
                surf = first = second = None
            if p[k] <= 10:
                surf, first, second = k, None, None
            if surf is not None and p[k] >= 30 and first is None:
                first = tick
            if surf is not None and p[k] >= 100 and second is None:
                second = tick
        else:
            continue
        if second is not None and p[k - 1] >= 100:
            result[n] = (surf, first, second)
    counts = Counter(r[0] for r in result.values())
    return {i: v for i, v in result.items() if counts[v[0]] == 1}


def check(root, wear):
    raw, tracks = score.inputs(root, wear)
    # Inspect unfiltered marks on the same verified file before any run screen.
    third = 0
    with (root / "clall.txt").open() as stream:
        next(stream)
        for line in stream:
            if '"sw15_061a"' in line:
                third += 1
    print("061a rows outside the paired screen", third)
    groups = [g for sets in score.DAYS.values() for g in sets]
    runs = intervals(groups, raw)
    dep = {t: scan(t, r, tracks) for t, r in runs.items()}
    for tag, n in [("sw15_061c", 3), ("sw15_061b", 4)]:
        t = runs[tag][n - 1][0]
        times = raw[tag][0]
        k = np.searchsorted(times, t)
        if k == 0 or times[k] != t:
            raise ValueError("Check first mark and predecessor")
        print(tag, "previous and first mark, gap", times[k - 1], t, t - times[k - 1])
        print(
            tag,
            n,
            "delay 30,100",
            t - dep[tag][n][1],
            t - dep[tag][n][2],
            "pressure and z",
            tracks[tag][0][int(10 * t)],
            raw[tag][1][np.searchsorted(raw[tag][0], t)],
        )
    pairs = {}
    for g in groups:

        def valid(t, g=g):
            for i, (s, e) in enumerate(runs[t], 1):
                if t.endswith("078c") and not (e <= 16316 if len(g) == 3 else s >= 16376):
                    continue
                yield i, s, e

        for a, b in permutations(g, 2):
            if len(runs[b]) < 2:
                continue
            for (i, s, e), (j, u, v) in product(valid(a), valid(b)):
                if i not in dep[a] or j not in dep[b]:
                    continue
                off = g[b] - g[a]
                pairs[a, i, b, j] = [
                    u - s + off,
                    dep[b][j][1] - dep[a][i][1] + off,
                    dep[b][j][2] - dep[a][i][2] + off,
                    v - e + off,
                ]
    x = np.array(list(pairs.values()))
    click, d30, d100, end = x.T
    for t in (click, d30, d100):
        subset = (t >= 180) & (t < 900)
        print(
            "members, pre, post",
            sum(subset),
            sum(subset & (end >= -600) & (end < 0)),
            sum(subset & (end >= 0) & (end < 600)),
        )
    for test in [(click >= 0) & (click < 180), (d30 >= 180) & (d30 < 900)]:
        print("shorter", sum(test & (d30 < click)), "of", sum(test))
    key = ("sw15_061c", 3, "sw15_061b", 4)
    for delta in [-30, 30]:
        print("offset", delta, [180 <= t + delta < 900 for t in pairs[key][:3]])
    original = score.run(root, wear)
    if len(original) != len(pairs):
        raise ValueError("pair count")
    for lag, x30, x100, a, b, y in original:
        np.testing.assert_allclose(
            pairs[a.tag, a.number, b.tag, b.number], [lag, x30, x100, y], rtol=0, atol=1e-7
        )
    print("verified", len(pairs))


if __name__ == "__main__":
    check(*map(Path, sys.argv[1:]))
