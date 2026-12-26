"""Independent count. Freeze each list's trains in tag time, then merge streams."""
import hashlib
import sys
from bisect import bisect_left
from collections import Counter, defaultdict
from heapq import merge
from itertools import combinations, pairwise

import numpy as np

# Same draw order as the plan. Keys are the last four characters of tag names.
groups = [
    {"119a": 0, "119b": 1870.17},
    {"061b": 0, "061c": 3833.84},
    {"078a": 0, "078b": 1224.22, "078c": 2466.84},
    {"078c": 2466.84, "078d": 3053.39},
    {"090a": 0, "090b": 1449.72},
    {"091a": 0, "091b": 2011.47},
    {"140a": 0, "140b": 2093.46},
    {"215a": 0, "215b": 13570.05},
    {"254a": 40164, "254b": 37731, "254c": 38055},
    {"241a": 0, "241b": 4230},
]


def load(path):
    tags = {}
    for year, group in zip("14 15 15 15 15 15 18 21 02 19".split(), groups):
        for key in group:
            tags[f'"sw{year}_{key}"'] = key
    rows = defaultdict(dict)
    with open(path, "rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
        if digest != "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2":
            raise ValueError("wrong release")
    with open(path) as f:
        next(f)
        for line in f:
            _, sec, name, depth = line.split()
            if name in tags:
                rows[tags[name]].setdefault(float(sec), depth)
    return rows


def prepare(rows, group):
    times, starts = {}, {}
    for key, offset in group.items():
        t = sorted(rows[key])
        if key.startswith("254"):
            t = [s for s in t if s >= 55200 - offset]
        if key == "078c":
            if "078d" in group:
                t = [s for s in t if s >= 16376]
            else:
                t = [s for s in t if s <= 16316]
        times[key] = t
        starts[key] = [s for i, s in enumerate(t[:-9])
                       if (not i or s - t[i-1] > 300) and t[i+9] - s < 60]
    return times, starts


def count(rows, prepared, rng):
    followers = Counter()
    early = 0
    for group, (times, starts) in zip(groups, prepared):
        clock = group.copy()
        if rng is not None:
            for k in list(group)[1:]:
                clock[k] += float(rng.choice([-1, 1])) * rng.uniform(1200, 5400)

        def events(k):
            return [(s + clock[k], k, s) for s in starts[k]]

        for a, b in combinations(group, 2):
            edge = max(times[k][0] + clock[k] for k in (a, b))
            last = None
            for left, right in pairwise(merge(events(a), events(b))):
                t, x, _ = left
                u, y, sec = right
                if left == last or x == y or u > t + 600 or t < edge + 300:
                    continue
                start = t - clock[y]
                i = bisect_left(times[y], start - 300)
                if i < len(times[y]) and times[y][i] < start - 3:
                    continue
                last = right
                if rows[y][sec] == "NA":
                    continue
                if 2 * (u - t) >= float(rows[y][sec]):
                    followers[y, sec] += 1
                else:
                    early += 1
    return early, followers


def main(path):
    rows = load(path)
    prepared = [prepare(rows, g) for g in groups]
    early, observed = count(rows, prepared, None)
    print("early, possible links, distinct B:", early, observed.total(), len(observed))
    print("B starts by multiplicity:", sorted(Counter(observed.values()).items()))
    rng = np.random.default_rng(20261222)
    sizes = [len(count(rows, prepared, rng)[1]) for _ in range(999)]
    tail = sum(n >= len(observed) for n in sizes)
    print("shift total, mean, tail, upper rank:", sum(sizes), round(sum(sizes)/999, 3),
          tail, (tail + 1)/1000)


if __name__ == "__main__":
    main(sys.argv[1])
