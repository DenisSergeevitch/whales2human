"""Matched five-second buzz-end forecasts from paired Norwegian tag marks."""

import csv
import gzip
import hashlib
import math
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
from statistics import mean, median

SOURCE = Path(__file__).resolve().parents[1] / "dc-blackfish-audit/extract/s2648r_audit_rc_buzz.csv.gz"
SHA = "68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d"
TRIO = ["sw05_199" + suffix for suffix in "abc"]
PAIRS = ["sw17_182a sw17_182b", "sw17_186a sw17_186b", "sw19_241a sw19_241b",
         "sw19_244a sw19_245a", "sw19_255b sw19_255c", "sw19_259a sw19_259b"]
GROUPS = [list(zip(TRIO, TRIO[1:] + TRIO[:1]))]
for pair in PAIRS:
    a, b = pair.split()
    GROUPS.append([(a, b), (b, a)])
TAGS = set(x for group in GROUPS for pair in group for x in pair)


def check(condition, message):
    if not condition:
        raise ValueError(message)


class Timeline:
    def __init__(self, marks):
        # (start, end, one-based extract data row)
        self.runs = []
        for left, right, key in sorted(marks):
            if self.runs and self.runs[-1][1] >= left:
                begin, end, identifier = self.runs[-1]
                self.runs[-1] = begin, max(right, end), identifier
            else:
                self.runs.append((left, right, key))
        self.starts = [t for t, _, _ in self.runs]

    def covering(self, left, through):
        i = bisect_right(self.starts, left) - 1
        return self.runs[i] if i >= 0 and self.runs[i][1] >= through else None

    def overlaps(self, left, right):
        i = bisect_left(self.starts, right) - 1
        return i >= 0 and self.runs[i][1] > left


class Tag:
    def __init__(self, marks):
        self.rc = Timeline(marks["RC"])
        self.buzz = Timeline(marks["BUZZ"])
        self.first = min(t.starts[0] for t in (self.rc, self.buzz))
        self.last = max(t.runs[-1][1] for t in (self.rc, self.buzz))


def load():
    check(hashlib.sha256(SOURCE.read_bytes()).hexdigest() == SHA, "source changed")
    raw = defaultdict(lambda: defaultdict(list))
    with gzip.open(SOURCE, "rt") as handle:
        for i, row in enumerate(csv.DictReader(handle), 1):
            if row["ind"] not in TAGS:
                continue
            length = float(row["duration"])
            if not math.isfinite(length) or length <= 0:
                continue
            t = round(float(row["GMTtime"]) * 1000)
            if round(length * 1000) > 0:
                raw[row["ind"]][row["label"]].append((t, t + round(length * 1000), i))
    check(set(raw) == TAGS, "unexpected tags")
    return {name: Tag(marks) for name, marks in raw.items()}


def pair_rows(a, b, shift, delay):
    """Tick in B's clock, use x = tick-shift to query A's lists."""
    reasons, result = Counter(), []
    runs, src = b.buzz.runs, a.buzz
    catch = delay + 5000

    def at(i, s, cue):
        x, opening = s - shift, runs[i][0]
        if i < 3 or s - b.first < 60000 or x - a.first < 60000:
            return "history"
        if runs[i][1] < s + delay:
            return "ended"
        if b.rc.overlaps(opening, s + delay):
            return "B regular"
        end = x if cue else x + delay
        if src.overlaps(x - 5000, end):
            return "A buzz"
        rc = a.rc.covering(x - 5000, x - 1000 if cue else end)
        if not rc or (cue and rc[1] > x):
            return "A regular"
        if x + catch > a.last or s + catch > b.last:
            return "edge"
        prior = median(r - l for l, r, _ in runs[i - 3:i])
        recent = bisect_left(src.starts, x - 5000) - bisect_left(src.starts, x - 60000)
        return math.log2(x - rc[0]), math.log2(prior), recent

    for i, (left, right, key) in enumerate(runs):
        j = bisect_right(src.starts, left + 1000 - shift)
        if j == len(src.starts) or src.starts[j] + shift >= right:
            reasons["no start"] += 1
            continue
        u, v, key_a = src.runs[j]
        s = u + shift
        if v < u + delay:
            reasons["A ended"] += 1
            continue
        f = at(i, s, True)
        if isinstance(f, str):
            reasons[f] += 1
            continue
        controls = []
        for k in range(3, i):
            start, stop, ident = runs[k]
            anchor = start + s - left
            if anchor + catch > left:
                continue
            g = at(k, anchor, False)
            if isinstance(g, str):
                continue
            distance = sum(abs(x - y) for x, y in zip(f, g))
            controls.append((distance, -anchor, ident, int(stop <= anchor + catch)))
        if len(controls) < 3:
            reasons["few controls"] += 1
            continue
        controls.sort()
        neighbours = controls[:10]
        ids = [r[2] for r in neighbours]
        ends = sum(r[3] for r in neighbours)
        p = (ends + 1) / (len(ids) + 2)
        y = int(right <= s + catch)
        reasons["scored"] += 1
        result.append((key_a, key, s - left, right - s, ids, ends, y, p))
    check(sum(reasons.values()) == len(runs), "unaccounted B buzz")
    return result, reasons


def metrics(rows):
    old = [(p - y) ** 2 for *_, y, p in rows]
    new = [(p + .2 * (1 - p) - y) ** 2 for *_, y, p in rows]
    return mean(old), mean(new), mean(old) - mean(new)


def after_score(tags):
    """Exploration after the 22/23. Change the prior, then the clock on 241a."""
    print("\nAfter scoring: remove smoothing, same matched controls")
    print("Group, observed, mean raw p, raw Brier, updated, gain")
    for directions in GROUPS:
        rows = [(*r[:-1], r[5] / len(r[4])) for a, b in directions
                for r in pair_rows(tags[a], tags[b], 0, 2000)[0]]
        if rows:
            print(directions[0][0], f"{mean(r[-2] for r in rows):.5f}",
                  f"{mean(r[-1] for r in rows):.5f}", *[f"{v:+.6f}" for v in metrics(rows)])
    print("\nAfter scoring: 241a shift, hits, decisions, mean p, smoothed gain")
    a, b = tags["sw19_241a"], tags["sw19_241b"]
    for s in range(-600, 601, 60):
        rows = pair_rows(a, b, s * 1000, 2000)[0] + pair_rows(b, a, -s * 1000, 2000)[0]
        if rows:
            print(f"{s:+}s", sum(r[-2] for r in rows), len(rows),
                  f"{mean(r[-1] for r in rows):.5f}", f"{metrics(rows)[2]:+.6f}")
        else:
            print(s, "no support")


def study(tags, name, shift=0, delay=2000, offsets=None, details=False):
    offsets = offsets or {}
    print("\n", name, "delay", delay / 1000)
    all_rows, gains = [], []
    excluded = Counter()
    for directions in GROUPS:
        group = []
        for a, b in directions:
            offset = shift + offsets.get(a, 0) - offsets.get(b, 0)
            rows, count = pair_rows(tags[a], tags[b], offset, delay)
            if details:
                print(a, "to", b, dict(sorted(count.items())))
            excluded.update(count)
            group.extend(rows)
        all_rows.extend(group)
        label = directions[0][0]
        if group:
            y = sum(r[-2] for r in group)
            old, new, gain = metrics(group)
            print(f"{label:10} {y:2}/{len(group):2} ends p={mean(r[-1] for r in group):.5f} "
                  f"history={old:.6f} cue={new:.6f} gain={gain:+.6f}")
            if len(group) >= 5:
                gains.append(gain)
        else:
            print(label, "no support")
    if all_rows:
        total = len(all_rows)
        print("Pooled", sum(row[-2] for row in all_rows), "/", total, "history, cue, gain",
              *[f"{x:+.6f}" for x in metrics(all_rows)])
    if gains:
        tail = sum(sum(x * y for x, y in zip(gains, signs)) >= sum(gains) - 1e-12
                   for signs in product([-1, 1], repeat=len(gains)))
        print(f"Groups at five {len(gains)}, gain {mean(gains):+.6f}, "
              f"positive {sum(v > 0 for v in gains)}, sign tail {tail}/{2**len(gains)}")
        if len(gains) > 1:
            print("Drop each in printed order",
                  *[f"{mean(gains[:i] + gains[i+1:]):+.6f}" for i in range(len(gains))])
    else:
        print("No group at five")
    if not details:
        return
    print("All", dict(sorted(excluded.items())))
    print("Hits by time from A start",
          *[sum(row[-2] and row[3] <= s * 1000 for row in all_rows) for s in [2, 5, 7]])
    ids = [key for row in all_rows for key in row[4]]
    print("Distinct comparison buzzes", len(set(ids)), "uses", len(ids))
    print("A row, B row, B age at A start (ms), B end from A start (ms),",
          "Y, control hits, control B rows")
    for a, b, age, time, keys, ends, y, _ in all_rows:
        print(a, b, age, time, y, ends, *keys)


if __name__ == "__main__":
    sample = load()
    study(sample, "Published", details=True)
    for sec in [-5, -2, 2, 5, 60, -60]:
        study(sample, f"A shift {sec:+} s", shift=1000 * sec)
    study(sample, "Pings", offsets={"sw19_244a": 2400, "sw19_255b": -12500})
    study(sample, "Wait", delay=5000)
    after_score(sample)
