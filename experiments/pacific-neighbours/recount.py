"""Independent recount using explicit paths, pairwise differences and ordered roles."""

import csv
import gzip
import hashlib
import itertools
import math
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean

table = Path(sys.argv[1])
if (
    hashlib.sha256(table.read_bytes()).hexdigest()
    != "09eef43ac5d054d01d31e36fa29d9f8f5a0fbf82944b26be047d391d7eb984bb"
):
    raise ValueError("Wrong input")
files = defaultdict(lambda: defaultdict(dict))
with gzip.open(table, "rt") as source:
    for r in csv.DictReader(source):
        files[r["recording"]][r["whale"]][int(r["second"])] = round(100 * float(r["bearing"]))


def evaluate(t, y):
    # Slope in hundredths of a degree per second via all pairwise differences.
    diffs = [(t[j] - t[i], y[j] - y[i]) for i, j in itertools.combinations(range(len(t)), 2)]
    xx = sum(dt**2 for dt, dy in diffs)
    xy = sum(dt * dy for dt, dy in diffs)
    yy = sum(dy**2 for dt, dy in diffs)
    variance = (yy * xx - xy**2) / (xx * len(t) * (len(t) - 2))
    z = xy / math.sqrt(2 * max(25, variance) * len(t) * xx)
    return sum(y), max(-3.0, min(3.0, z))


def alternatives(paths):
    yield "actual", paths
    for bits in range(8):
        yield (
            "mirror",
            [[2 * p[0] - x if bits & (1 << i) else x for x in p] for i, p in enumerate(paths)],
        )
    for src in itertools.permutations(paths):
        yield "exchange", [[a[0] + x - b[0] for x in b] for a, b in zip(paths, src)]


for full in (False, True):
    sums = defaultdict(list)
    without_april = defaultdict(list)
    support = defaultdict(list)
    for rec, whales in sorted(files.items()):
        if not full and rec.startswith("BACNH"):
            continue
        for group in itertools.combinations(whales.values(), 3):
            t = sorted(k for k in group[0] if k in group[1] and k in group[2])
            n = len(t)
            if n < 4 or t[-1] - t[0] < 120:
                continue
            for method, paths in alternatives([[w[k] for k in t] for w in group]):
                fits = [evaluate(t, y) for y in paths]
                for a, b, c in itertools.permutations(fits):
                    x, y, z = [
                        abs(p[0] - q[0] - 36000 * n * round((p[0] - q[0]) / (36000 * n)))
                        for p, q in [(a, b), (a, c), (b, c)]
                    ]
                    if min(x, z) < 1200 * n or x > 4500 * n or y <= 4500 * n:
                        continue
                    near, far = a[1] * b[1], a[1] * c[1]
                    sums[method, "plain"].append((near, far))
                    sums[method, "cos"].append(
                        (
                            near * math.cos(math.pi * x / (18000 * n)),
                            far * math.cos(math.pi * y / (18000 * n)),
                        )
                    )
                    if not full and method == "actual":
                        support[rec].append((near, far))
                    if not full and rec.split(".")[1][:8] not in ("20240419", "20240420"):
                        without_april[method].append(sums[method, "cos"][-1])
    for key, pairs in sums.items():
        u, v = [mean(values) / mean(map(abs, values)) for values in zip(*pairs)]
        print("all" if full else "outside", *key, len(pairs), f"{u:+.6f} {v:+.6f} {u - v:+.6f}")

    for k, pairs in without_april.items():
        u, v = [sum(a) / sum(map(abs, a)) for a in zip(*pairs)]
        print("outside except Apr 19-20", k, len(pairs), f"{u - v:+.6f}")
    for rec, pairs in support.items():
        print(
            rec,
            len(pairs),
            "near negative and far positive before weighting",
            sum(u < 0 < v for u, v in pairs),
        )


# Also verify the pair comparison where there is no shared focal track.
for full in (False, True):
    bins = defaultdict(lambda: [[], []])
    for rec, whales in files.items():
        if not full and rec.startswith("BACNH"):
            continue
        for a, b in itertools.combinations(whales.values(), 2):
            t = sorted(a.keys() & b.keys())
            n = len(t)
            if n < 4 or t[-1] - t[0] < 120:
                continue
            for bits in range(4):
                first, second = [
                    evaluate(t, [2 * w[t[0]] - w[k] if bits & i else w[k] for k in t])
                    for w, i in ((a, 1), (b, 2))
                ]
                gap = abs(math.remainder(first[0] - second[0], 36000 * n))
                if gap < 1200 * n:
                    continue
                value = first[1] * second[1] * math.cos(math.pi * gap / (18000 * n))
                bins["mirror"][gap > 4500 * n].append(value)
                if bits == 0:
                    bins["actual"][gap > 4500 * n].append(value)
    for k, (a, b) in bins.items():
        delta = sum(a) / sum(map(abs, a)) - sum(b) / sum(map(abs, b))
        print("all" if full else "outside", "pairs", k, len(a), len(b), f"{delta:+.6f}")
