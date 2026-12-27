"""Recount both primary tests independently. Also run the post-score diagnostics."""

import hashlib
import sys
from bisect import bisect_left, bisect_right
from collections import Counter
from itertools import combinations, permutations
from pathlib import Path

import numpy as np
import rdata
from scipy.io import loadmat

HOME = Path(__file__).resolve().parent
sys.path.insert(0, str(HOME.parents[1] / "tools"))
from s06 import END, FAULTS

# Entries in plan order. Norway offsets include UTC date.
SITES = {
    "sw14_106": ("ab", [0, 12898]),
    "sw14_114": ("ab", [0, 4286]),
    "sw15_100": ("ab", [0, 2751]),
    "sw19_255": ("bc", [25901, 28993]),
    "sw19_259": ("ab", [33921, 37725]),
    "sw14_119": ("ab", [0, 1870.17]),
    "sw15_061": ("bc", [0, 3833.84]),
    "sw15_078": ("abc", [0, 1224.22, 2466.84]),
    "sw15_090": ("ab", [0, 1449.72]),
    "sw15_091": ("ab", [0, 2011.47]),
    "sw19_241": ("ab", [30765.4, 34995.4]),
}


def read(folder):
    pins = (HOME.parent / "three-more-pairs" / "inputs.sha256").read_text().splitlines()
    pins.append("aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8  Supplementary_data.Rdata")
    for item in pins:
        expected, name = item.split()
        with (folder / name).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != expected:
                raise ValueError(name)
    rows = {prefix + k: [] for prefix, (keys, _) in SITES.items() for k in keys}
    with (folder / "clall.txt").open() as f:
        next(f)
        for line in f:
            _, t, name, z = line.split()
            tag = name.strip('"')
            if tag in rows:
                rows[tag].append((float(t), float(z) if z != "NA" else np.nan))
    return rows, rdata.read_rda(folder / "Supplementary_data.Rdata")["mtab"]


class Record:
    def __init__(self, tag, offset, rows, table, folder):
        if tag.startswith("sw19"):
            self.dt = 60
            group = table[table.ind == tag]
            midnight = 1546300800 + 86400 * (int(tag[5:8]) - 1)
            order = np.argsort(np.asarray(group.datetime))
            self.t = np.asarray(group.datetime, float)[order] - midnight
            self.p = np.asarray(group.depth_first, float)[order]
        else:
            m = loadmat(folder / "S06" / (tag + "prh10.mat"), variable_names=["fs", "p"])
            rate = m["fs"].item()
            self.dt = 1 / rate
            p = m["p"].flatten()
            p = p[: round(END.get(tag, len(p) / rate) * rate)]
            if tag == "sw15_078c":
                p = p[: round(16316 * rate) + 1]
            for a, b in FAULTS.get(tag, []):
                p[max(0, round((a - 1) * rate)) : round((b + 1) * rate) + 1] = np.nan
            self.p = p
            self.t = np.arange(len(p)) / rate + offset
            if tag == "sw15_091a":
                self.t[round(6432 * rate) :] += 11.23

        times, depths = np.asarray(rows).T
        times, idx = np.unique(times, return_index=True)
        times = times + offset
        use = (times >= self.t[0]) & (times <= self.t[-1])
        self.clicks, self.z = times[use], depths[idx[use]]
        gaps = np.flatnonzero(np.diff(self.clicks, prepend=-np.inf) > 300)
        self.start = {
            self.clicks[i]: i for i in gaps if bisect_left(self.clicks, self.clicks[i] + 60) >= i + 10
        }
        n = np.clip(np.searchsorted(self.clicks, self.t), 1, len(self.clicks) - 1)
        closest = np.where(self.t - self.clicks[n - 1] <= self.clicks[n] - self.t, n - 1, n)
        keep = (abs(self.clicks[closest] - self.t) <= 0.5) & np.isfinite(self.p + self.z[closest])
        print(
            tag,
            "clock n and median absolute depth difference (m)",
            keep.sum(),
            round(float(np.median(abs(self.p[keep] - self.z[closest[keep]]))), 3),
        )

    def valid(self, left, right):
        return (
            left >= 0
            and right < len(self.t)
            and np.all(np.isfinite(self.p[left : right + 1]))
            and np.allclose(np.diff(self.t[left : right + 1]), self.dt, rtol=0, atol=1e-6)
        )

    def last(self, cue, level=10):
        i = bisect_right(self.t, cue) - 1
        if i < 0 or cue - self.t[i] >= self.dt or not self.p[i] >= level:
            return None
        j = i - 1
        while j >= 0 and self.p[j] >= level:
            j -= 1
        if self.valid(j, i):
            return float(self.t[j])

    def outcome(self, cue):
        lo = bisect_right(self.t, cue - 60) - 1
        hi = bisect_left(self.t, cue + 150)
        if not self.valid(lo, hi):
            return None
        for j in range(lo, hi + 1):
            if self.p[j] < 10:
                continue
            if self.t[j] <= cue:
                return None
            if self.t[j] > cue + 120:
                return 0
            stop = bisect_left(self.t, self.t[j] + 30 - 1e-7)
            return int(min(self.p[j : stop + 1]) >= 10)
        return 0


def joint(data, name):
    counter = Counter()
    kept = {}
    for x, y in combinations(data, 2):
        seq = sorted((t, k) for k in [x, y] for t in data[k].start)
        while len(seq) > 1:
            t, a = seq.pop(0)
            u, b = seq[0]
            A, B = data[a], data[b]
            if a == b or u > t + 600 or max(A.clicks[0], B.clicks[0]) > t - 300:
                continue
            if np.any((B.clicks >= t - 300) & (B.clicks < t - 3)):
                continue
            seq.pop(0)
            last = B.last(u)
            kind = (
                "missing"
                if last is None
                else "after"
                if last > t
                else "before"
                if last + B.dt < t
                else "overlap"
            )
            counter[kind] += 1
            if B.z[B.start[u]] <= 2 * (u - t) and ((u, b) not in kept or t < kept[u, b][0]):
                kept[u, b] = t, kind
            if name == "sw14_106":
                print(
                    "L at 5/10/25 relative to first mark",
                    [round(float(B.last(u, h) - t), 2) for h in [5, 10, 25]],
                )
                print("L at 10 relative to tenth mark", round(float(last - A.clicks[A.start[t] + 9]), 2))
                medians = [
                    round(float(np.median(B.p[(B.t >= t + i) & (B.t < t + i + 10)])), 2)
                    for i in range(-30, 40, 10)
                ]
                print("B depth medians (m) from -30 to +40", medians)
    print(name, "joint", dict(counter), "speed eligible", dict(Counter(k for t, k in kept.values())))


def main(folder):
    rows, table = read(folder)
    for name, (keys, offsets) in SITES.items():
        data = {k: Record(name + k, off, rows[name + k], table, folder) for k, off in zip(keys, offsets)}
        joint(data, name)
        for move in [0, -5, 5] if name in ("sw14_106", "sw14_114", "sw15_100") else [0]:
            actual, expected = [], []
            for x, y in permutations(keys, 2):
                A, B = data[x], data[y]
                pool = {}
                for t in sorted(A.start):
                    last = A.last(t)
                    if last is not None and last < t <= last + 600:
                        pool.setdefault(last, t - last)
                for base, delay in pool.items():
                    hit = B.outcome(base + delay + move)
                    if hit is None:
                        continue
                    values = [B.outcome(base + d + move) for j, d in pool.items() if j != base]
                    supported = [v for v in values if v is not None]
                    if supported:
                        actual.append(hit)
                        expected.append(sum(supported) / len(supported))
            print(
                name,
                "shift",
                move,
                "n",
                len(actual),
                "hits",
                sum(actual),
                "expected",
                round(sum(expected), 4),
            )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
