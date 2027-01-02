"""Rebuild the nominal 140b to 140a contrast directly from S429C."""

import hashlib
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from functools import cache
from math import copysign, fsum, isfinite, log, nan
from statistics import fmean, median

import numpy as np


def load(path):
    with open(path, "rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
        if digest != "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2":
            raise ValueError("Check clall.txt against the S429C release")
        stream.seek(0)
        rows = {b'"sw18_140a"': [], b'"sw18_140b"': []}
        for line in stream:
            if b"sw18_140" in line:
                _, t, tag, z = line.split()
                if tag in rows:
                    rows[tag].append((float(t), float(z)))
    return Track(rows[b'"sw18_140b"'], 2093.46), Track(rows[b'"sw18_140a"'], 0)


class Track:
    def __init__(self, rows, shift):
        self.times, self.z = zip(*((t + shift, z) for t, z in sorted(rows)))
        self.center = median(d for d in self.z if d >= 200)
        self.hunts = {}
        self.starts, self.ends = [], []
        first = streak = 0
        t = self.times
        for i in range(1, len(t) + 1):
            gap = t[i] - t[i - 1] if i < len(t) else float("inf")
            if gap < 0.1:
                streak += 1
                continue
            if streak >= 10:
                start = t[i - 1 - streak]
                if self.ends and start - self.ends[-1] <= 1:
                    self.ends[-1] = t[i - 1]
                else:
                    self.starts.append(start)
                    self.ends.append(t[i - 1])
            streak = 0
            if gap >= 480:
                if t[i-1] - t[first] >= 600 and median(self.z[first:i]) >= 200:
                    self.hunts[t[first]] = t[i-1]
                first = i

    def depth(self, t):
        i = bisect_right(self.times, t)
        left, right = max(i - 1, 0), min(i, len(self.times) - 1)
        lo, hi = self.times[left], self.times[right]
        if min(abs(t - lo), abs(hi - t)) > 10:
            return nan
        if left == right:
            return self.z[left]
        return self.z[left] + (t - lo) * (self.z[right] - self.z[left]) / (hi - lo)

    def movement(self, t, start):
        z = self.depth(t)
        if not z >= 200:
            return None
        a = (z - self.center) / 100
        b = log((t - start) / 60)
        row = [1, z - self.depth(t - 60), z - self.depth(t - 20), a, a*a, b, b*b]
        change = self.depth(t + 60) - z
        if all(map(isfinite, row + [change])):
            return row, change


def contrasts(sender, recipient):
    fit = []
    for start, end in recipient.hunts.items():
        t = start + 60
        while t < end - 60:
            sample = recipient.movement(t, start)
            if sample:
                fit.append(sample)
            t += 5
    predictors, changes = zip(*fit)
    weights = np.linalg.lstsq(predictors, changes, rcond=None)[0]
    cells = defaultdict(list)
    cues = []
    g = max(sender.times[0], recipient.times[0]) + 70
    stop = min(sender.times[-1], recipient.times[-1]) - 130
    while g < stop:
        a = next((s for s, e in sender.hunts.items() if s <= g - 5 <= e), None)
        b = next((s for s, e in recipient.hunts.items() if s <= g - 60 and g + 60 <= e), None)
        if a is not None and b is not None:
            z = sender.depth(g - 5)
            diff = z - recipient.depth(g)
            sample = recipient.movement(g, b)
            if sample and z >= 200 and abs(diff) >= 30:
                row, change = sample
                side = copysign(1, diff)
                signed = side * (change - row @ weights)
                recent = bisect_left(recipient.starts, g - 60) < bisect_left(recipient.starts, g)
                key = a, b, side, int((g - b) // 300), recent
                cells[key].append(signed)
                n = bisect_right(sender.ends, g - 5) - bisect_right(sender.ends, g - 10)
                cues.extend([(g, key, signed)] * n)
        g += 5
    if len(cues) != 93:
        raise ValueError(f"Expected 93 cases, got {len(cues)}")
    print("B fit rows", len(fit), "eligible pair ticks", sum(map(len, cells.values())),
          "cells", len(cells), "distinct cue ticks", len({g for g, _, _ in cues}))
    means = {k: fmean(v) for k, v in cells.items()}
    return [(g, key[1], value - means[key]) for g, key, value in cues]


def bounds(cases):
    # Enumerate each feasible first choice, including tied starts. Cache suffixes.
    @cache
    def solve(i):
        if i == len(cases):
            return 0, 0., 0.
        options = []
        for j in range(i, len(cases)):
            g, _, score = cases[j]
            if g >= cases[i][0] + 60:
                break  # An earlier case could be added, so this cannot be maximal.
            k = j + 1
            while k < len(cases) and cases[k][0] < g + 60:
                k += 1
            count, low, high = solve(k)
            options.append((count + 1, score + low, score + high))
        best = max(n for n, _, _ in options)
        return (best, min(lo for n, lo, _ in options if n == best),
                max(hi for n, _, hi in options if n == best))

    n, low, high = solve(0)
    return n, low / n, high / n


if __name__ == "__main__":
    a, b = load(sys.argv[1])
    print("A/B clicks", len(a.times), len(b.times), "buzzes", len(a.ends), len(b.ends),
          "hunts", len(a.hunts), len(b.hunts))
    cases = contrasts(a, b)
    counts = Counter(h for _, h, _ in cases)
    mean = fsum(v for _, _, v in cases) / len(cases)
    print(f"all-case mean {mean:.8f} m, fixed half {mean/2:.8f} m,",
          "misses", sum(v <= 0 for _, _, v in cases))
    print("omit_B_hunt(chronological) dropped cases maximum minimum_m maximum_m")
    for i, hunt in enumerate([None] + sorted(b.hunts)):
        kept = [c for c in cases if c[1] != hunt]
        n, low, high = bounds(kept)
        print(i or "none", counts[hunt], len(kept), n, f"{low:.8f}", f"{high:.8f}")
