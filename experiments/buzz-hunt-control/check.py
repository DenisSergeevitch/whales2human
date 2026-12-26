"""Separate scalar rebuild of T-2061 case counts, rotations and hunt contrasts."""
from bisect import bisect_left, bisect_right
from collections import defaultdict
from hashlib import file_digest
from itertools import permutations
from math import log
from statistics import mean, median
import sys

import numpy as np

OFFSETS = {"sw03_253a": 0, "sw03_253b": 582.55, "sw03_253c": 2363.91,
           "sw18_140a": 0, "sw18_140b": 2093.46}


def read(path):
    with open(path, "rb") as f:
        if file_digest(f, "sha256").hexdigest() != "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2":
            raise ValueError("Wrong S429C version")
    rows = defaultdict(list)
    with open(path) as f:
        next(f)
        for line in f:
            _, t, tag, z = line.replace('"', '').split()
            if tag in OFFSETS:
                rows[tag].append((float(t) + OFFSETS[tag], float(z)))
    return {tag: Record(sorted(rows[tag])) for tag in OFFSETS}


class Record:
    def __init__(self, rows):
        self.t, self.z = zip(*rows)
        self.baseline = median(z for z in self.z if z >= 200)
        self.hunts, self.ends, self.starts = [], [], []
        start = fast = 0
        for j in range(1, len(rows) + 1):
            dt = self.t[j] - self.t[j-1] if j < len(rows) else float("inf")
            if dt >= .1:
                if j - fast >= 11:
                    if self.ends and self.t[fast] - self.ends[-1] <= 1:
                        self.ends.pop()
                    else:
                        self.starts.append(self.t[fast])
                    self.ends.append(self.t[j-1])
                fast = j
            if dt >= 480:
                if self.t[j-1] - self.t[start] >= 600 and median(self.z[start:j]) >= 200:
                    self.hunts.append((self.t[start], self.t[j-1]))
                start = j

        x, y = [], []
        for left, right in self.hunts:
            t = left + 60
            while t < right - 60:
                if self.depth(t) >= 200:
                    design, change = self.row(t, left)
                    if all(np.isfinite(design)) and np.isfinite(change):
                        x.append(design)
                        y.append(change)
                t += 5
        self.weights = np.linalg.pinv(x) @ y

    def depth(self, t):
        i = bisect_left(self.t, t)
        if i == 0 or i == len(self.t):
            j = 0 if i == 0 else -1
            return self.z[j] if abs(self.t[j] - t) <= 10 else float('nan')
        left, right = t - self.t[i-1], self.t[i] - t
        if min(left, right) > 10:
            return float('nan')
        return (self.z[i-1]*right + self.z[i]*left) / (left+right)

    def row(self, t, left):
        z = self.depth(t)
        d, age = (z - self.baseline)/100, log((t-left)/60)
        return [1, z-self.depth(t-60), z-self.depth(t-20), d, d*d, age, age*age], self.depth(t+60)-z

    def hunt(self, t, past=0, future=0):
        return next((l for l, r in self.hunts if l+past <= t <= r-future), None)


def check(a, b):
    by_cell = defaultdict(list)
    local = defaultdict(list)
    keys = []
    cases, scores = [], []
    g = max(a.t[0], b.t[0]) + 70
    while g < min(a.t[-1], b.t[-1]) - 130:
        ha, hb = a.hunt(g-5), b.hunt(g, 60, 60)
        u, v = a.depth(g-5), b.depth(g)
        if ha is not None and hb is not None and min(u, v) >= 200 and abs(u-v) >= 30:
            design, change = b.row(g, hb)
            sign = 1 if u > v else -1
            r = (change - np.dot(design, b.weights)) * sign
            if np.isfinite(r):
                key = ha, hb, sign
                by_cell[key].append(r)
                n = bisect_right(a.ends, g-5) - bisect_right(a.ends, g-10)
                cases.extend([(len(scores), key)] * n)
                recent = bisect_left(b.starts, g) != bisect_left(b.starts, g-60)
                block = (key, int((g-hb)/300), recent)
                local[block].append(r)
                keys.append(block)
                scores.append(r)
        g += 5

    # Explicitly enumerate the parent shifts. Reconstruct each case from
    # pairwise differences to all eligible controls inside its cell.
    n = len(scores)
    parent = mean(scores[i] - mean(scores[(i+k) % n] for k in range(24, n-24)) for i, _ in cases)
    values = [(hb, mean(scores[i]-r for r in by_cell[ha, hb, s])) for i, (ha, hb, s) in cases]
    deleted = [mean(v for hunt, v in values if hunt != h) for h in {j for j, _ in values}]
    split = [(keys[i][-1], scores[i]-mean(local[keys[i]])) for i, _ in cases]
    return (len(cases), parent, mean(v for _, v in values), min(deleted), max(deleted),
            sum(flag for flag, _ in split), mean(v for _, v in split),
            mean(v for flag, v in split if not flag))


if __name__ == "__main__":
    records = read(sys.argv[1])
    print("A B cases shifts side omit_min omit_max own split without")
    for name, other in permutations(records, 2):
        if name[:4] == other[:4]:
            print(name, other, "%d %+.4f %+.4f %+.4f %+.4f %d %+.4f %+.4f" % check(records[name], records[other]))
