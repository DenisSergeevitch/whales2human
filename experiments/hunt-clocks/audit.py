"""Reconstruct the reference hunts and bound the real overlap with one clock per tag."""

import csv
import gzip
import hashlib
import math
import statistics
from collections import defaultdict
from datetime import datetime, timezone
from itertools import combinations
from pathlib import Path

import numpy as np

EXP = Path(__file__).resolve().parents[1]
ROWS = EXP / "dc-blackfish-audit/extract/s2648r_audit_rc_buzz.csv.gz"
PRINT = EXP / "tag-pair-worlds/pairs.txt"
MAX = 300
DIFF = np.arange(-MAX, MAX + 1)


def require(ok, what):
    if not ok:
        raise ValueError(what)


def sec(t):
    return math.floor(t + 0.5)


def merge(intervals, gap):
    joined = []
    for start, end in intervals:
        if not joined or start - joined[-1][1] > gap:
            joined.append([start, end])
        elif gap == 0:
            joined[-1][1] = max(joined[-1][1], end)
        else:
            # Reproduce T-5605 even for the bad interval in the first run.
            joined[-1][1] = end
    return joined


class Record:
    def __init__(self, rows):
        spans = sorted((start, end) for start, end, _ in rows)
        self.start = spans[0][0]
        self.end = max(end for _, end in spans)
        self.lo, self.hi = sec(self.start) + 120, sec(self.end) - 120
        self.hunts = [(a, b) for a, b in merge(merge(spans, 0), 480) if b - a >= 600]
        self.grid = [(sec(a), sec(b)) for a, b in self.hunts]
        self.buzz = [t for t, _, label in rows if label == "BUZZ"]
        self.donations = [(sec(t), i, (t - a) / (b - a))
                          for t in self.buzz for i, (a, b) in enumerate(self.hunts) if a <= t <= b]

    def share(self, starts):
        inside = sum(any(a <= t <= b for a, b in self.grid) for t in starts)
        return inside / len(starts)


def records(clean):
    data = defaultdict(list)
    negative = []
    with gzip.open(ROWS, "rt", newline="") as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            tag, label = row["ind"], row["label"]
            t, dt = float(row["GMTtime"]), float(row["duration"])
            if dt < 0:
                negative.append((i, tag, label))
                if clean:
                    continue
            data[tag].append((t, t + dt, label))
    require(negative == [(4922, "sw10_147a", "RC")], negative)
    return {k: Record(v) for k, v in sorted(data.items())}


def groups(tags):
    clusters = []
    pairs = []
    for key in sorted(tags):
        t = tags[key]
        near = {key}
        for prev in tags:
            if prev >= key:
                continue
            s = tags[prev]
            if s.start < t.end and t.start < s.end:
                pairs.append((prev, key))
                near.add(prev)
            if abs(s.start - t.start) <= 43200:
                near.add(prev)
        for group in clusters.copy():
            if near & group:
                near |= group
                clusters.remove(group)
        clusters.append(near)
    require((len(clusters), len(pairs)) == (31, 15), "encounter roster")
    for group in clusters:
        links = [p for p in pairs if p[0] in group]
        if links:
            name = min(group, key=lambda x: (-len(tags[x].buzz), x))
            yield name, group, links


def worlds(receiver, donors):
    by_clock, by_hunt = [], []
    lo, hi = receiver.lo, receiver.hi
    for other in donors:
        clock, hunt = [], []
        for t, k, proportion in other.donations:
            # Closest integer day to the midpoint, ties rounded down.
            image = t + 86400 * ((lo + hi - 2 * t + 86399) // 172800)
            if lo <= image <= hi:
                clock.append(image)
            if k < len(receiver.hunts):
                a, b = receiver.hunts[k]
                matched = sec(a + proportion * (b - a))
                if lo <= matched <= hi:
                    hunt.append(matched)
        if clock:
            by_clock.append(receiver.share(clock))
        if hunt:
            by_hunt.append(receiver.share(hunt))
    return (statistics.mean(by_clock), statistics.mean(by_hunt), len(donors),
            len(donors) - len(by_clock), len(donors) - len(by_hunt))


def previous():
    refs, counts, means = {}, {}, {}
    for line in PRINT.read_text().split("clock=-300")[0].splitlines():
        words = line.split()
        fields = dict(w.split("=", 1) for w in words if "=" in w)
        if line.startswith("worlds "):
            refs[words[1]] = tuple(map(float, (fields[k] for k in
                ("w0_mean", "w1", "strangers", "skip_w0", "skip_w1"))))
        if line.startswith("ordered "):
            n = int(fields["kept"])
            counts[words[1], words[3]] = n, round(n * float(fields["in_hunt"]))
        if line.startswith("encounter ") and "mean" in fields:
            means[words[1]] = float(fields["mean"])
    return refs, counts, means


def scores(a, b):
    # Translate A's eligible starts into B's frame. Each column is one clock difference.
    starts = np.array([sec(t) for t in a.buzz if a.lo <= sec(t) <= a.hi])
    t = starts[:, None] + DIFF
    eligible = (b.lo <= t) & (t <= b.hi)
    # A half-open interval [first, last + 1) contributes two boundary crossings.
    boundaries = [x for first, last in b.grid for x in (first, last + 1)]
    outside = np.searchsorted(boundaries, t, side="right") % 2 == 0
    span = np.minimum(a.end + DIFF, b.end) - np.maximum(a.start + DIFF, b.start)
    kept, inside = eligible.sum(axis=0), (eligible & ~outside).sum(axis=0)
    # Independent count: each start votes on the interval of offsets where it qualifies.
    for intervals, expected in (([(b.lo, b.hi)], kept), (b.grid, inside)):
        votes = np.zeros(len(DIFF) + 1, dtype=int)
        for first, last in intervals:
            left = np.maximum(-MAX, max(b.lo, first) - starts)
            right = np.minimum(MAX, min(b.hi, last) - starts)
            ok = left <= right
            np.add.at(votes, MAX + left[ok], 1)
            np.add.at(votes, MAX + right[ok] + 1, -1)
        require(np.array_equal(votes.cumsum()[:-1], expected), "offset votes")
    return kept, inside, span


def bounds(size, edges, width):
    """Search each offset vector once, by first index having the minimum offset zero."""
    lo, hi, n = (math.inf, ()), (-math.inf, ()), 0
    for anchor in range(size):
        axes = [np.arange(int(i < anchor), width + 1) if i != anchor else np.array([0])
                for i in range(size)]
        # Slice one free axis so even a four-tag encounter needs only O(width**2) cells.
        cut = (anchor + 1) % size
        for value in axes[cut]:
            block = axes.copy()
            block[cut] = np.array([value])
            x = np.ix_(*block)
            total = np.zeros(tuple(map(len, block)))
            for (i, j), weights in edges.items():
                total += weights[width + x[i] - x[j]]
            n += total.size
            for idx in (total.argmin(), total.argmax()):
                index = np.unravel_index(idx, total.shape)
                point = tuple(int(v[k]) for v, k in zip(block, index))
                score = float(total[index])
                lo, hi = min(lo, (score, point)), max(hi, (score, point))
    require(n == (width + 1) ** size - width ** size, "lost or repeated assignment")
    return lo, hi, n


def certify(size, edges, low, high):
    """Bound boxes relative to the first tag, without the minimum-zero convention."""
    boxes = [[(0, 0)] + [(-MAX, MAX)] * (size - 1)]
    while boxes:
        box = boxes.pop()
        lower = upper = 0.
        for (i, j), weights in edges.items():
            left = max(-MAX, box[i][0] - box[j][1])
            right = min(MAX, box[i][1] - box[j][0])
            if right < left:
                break  # This box has no admissible clocks.
            cells = weights[MAX + left:MAX + right + 1]
            lower += cells.min()
            upper += cells.max()
        else:
            if lower >= low - 1e-12 and upper <= high + 1e-12:
                continue
            k = max(range(size), key=lambda i: box[i][1] - box[i][0])
            a, b = box[k]
            require(a < b, "witness outside reported range")
            mid = (a + b) // 2
            for part in [(a, mid), (mid + 1, b)]:
                boxes.append(box[:k] + [part] + box[k + 1:])


def direct(tags, refs, keys, clocks, directions):
    # Recount a witness on the absolute grid, without lookups by pair difference.
    shift = dict(zip(keys, clocks))
    result = []
    for u, v in directions:
        a, b = tags[u], tags[v]
        lower = sec(max(a.start + shift[u], b.start + shift[v])) + 120
        upper = sec(min(a.end + shift[u], b.end + shift[v])) - 120
        times = [sec(t + shift[u]) for t in a.buzz if lower <= sec(t + shift[u]) <= upper]
        inside = sum(any(sec(l + shift[v]) <= t <= sec(r + shift[v])
                         for l, r in b.hunts) for t in times)
        zero, one = refs[v][:2]
        result.append((inside / len(times) - zero) / (one - zero))
    return statistics.mean(result)


def summary(table):
    for omit in [None] + sorted(table):
        cols = list(zip(*(table[k] for k in table if omit != k)))
        values = list(map(statistics.median, cols))
        print(f"{omit or 'all':10}", " ".join(f"{x:+.7f}" for x in values))


def audit(clean):
    tags = records(clean)
    refs0, counts0, means0 = previous()
    refs, counts, table = {}, {}, {}
    print("Without row 4922" if clean else "As printed, including row 4922")
    print("Records, hunts, starts", len(tags), sum(len(t.hunts) for t in tags.values()),
          sum(len(t.buzz) for t in tags.values()))
    for name, group, links in groups(tags):
        donors = [r for k, r in tags.items() if k not in group and len(r.buzz) >= 50]
        keys = sorted({k for pair in links for k in pair})
        print(name, "tags in offset order", *keys)
        for key in keys:
            refs[key] = worlds(tags[key], donors)
            if not clean:
                require(all(abs(p - q) < 1e-6 for p, q in zip(refs[key], refs0[key])), key)
            date = datetime.fromtimestamp(tags[key].start, timezone.utc).date()
            w0, w1, n, skip0, skip1 = refs[key]
            print(" ", date, key, f"W0 {w0:.8f} W1 {w1:.8f} donors {n} skipped {skip0}/{skip1}")
        edges, directions = {}, []
        for x, y in links:
            pair = np.zeros(len(DIFF))
            for a, b in ((x, y), (y, x)):
                n, m, overlap = scores(tags[a], tags[b])
                counts[a, b] = int(n[MAX]), int(m[MAX])
                w0, w1 = refs[b][:2]
                valid = (n >= 20) & (overlap >= 3600) & (w1 - w0 >= 0.05)
                print(f"  {a} -> {b} {m[MAX]}/{n[MAX]} kept {n.min()}..{n.max()} "
                      f"valid {valid.sum()}/{len(DIFF)}")
                if name == "sw19_253c" or not valid.all():
                    continue
                pos = (m / n - w0) / (w1 - w0)
                pair += pos if a == x else pos[::-1]
                directions.append((a, b))
            edges[keys.index(x), keys.index(y)] = pair
        if not directions:
            require(name == "sw19_253c", "lost encounter")
            print("  abstain, same whale and short")
            continue
        k = len(directions)
        zero = sum(e[MAX] for e in edges.values()) / k
        if not clean:
            require(abs(zero - means0[name]) < 1e-6, name)
        low, high, n = bounds(len(keys), edges, MAX)
        certify(len(keys), edges, low[0], high[0])
        for val, clocks in (low, high):
            recount = direct(tags, refs, keys, clocks, directions)
            require(abs(val / k - recount) < 1e-12, (name, clocks))
        outer_lo = sum(min(e) for e in edges.values()) / k
        outer_hi = sum(max(e) for e in edges.values()) / k
        require(outer_lo <= low[0] / k <= zero + 1e-12 and
                zero - 1e-12 <= high[0] / k <= outer_hi, name)
        table[name] = zero, outer_lo, low[0] / k, high[0] / k, outer_hi
        print(f"  directions {k}, assignments {n}, min {low[1]}, max {high[1]}")
    if not clean:
        require(counts == counts0 and refs.keys() == refs0.keys() and
                table.keys() == means0.keys(), "parent counts")
        print("Parent checks passed:", len(refs), "references,", len(counts), "direction counts")
    print("Encounter  original independent-low joint-low joint-high independent-high")
    for name, row in table.items():
        print(f"{name:10}", " ".join(f"{x:+.7f}" for x in row))
    print("Omit       original independent-low joint-low joint-high independent-high")
    summary(table)
    return refs


if __name__ == "__main__":
    for path, digest in (
        (ROWS, "68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d"),
        (PRINT, "a36dcc1e21a6eab6360ef89651786c50011ca759ca2458da71227dc10d4039cc"),
    ):
        require(hashlib.sha256(path.read_bytes()).hexdigest() == digest, path.name)
    want_early = np.array([1., 0., 0.])
    for size in (2, 3):
        edges = dict.fromkeys(combinations(range(size), 2), want_early)
        require(bounds(size, edges, 1)[1][0] == size - 1, "synthetic clock conflict")
    original, corrected = audit(False), audit(True)
    print("Changed references:", [k for k in original if original[k] != corrected[k]])
