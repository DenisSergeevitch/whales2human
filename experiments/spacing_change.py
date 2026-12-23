import csv
import hashlib
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from decimal import Decimal
from itertools import accumulate, product
from math import log
from pathlib import Path
from random import Random
from statistics import mean, median, pstdev

S = 10_000_000
TOL = S // 500
TAGS = "106a 114b 119a 061b 078a 085a 090a".split()


def ticks(value):
    return int(Decimal(value) * S)


class Call:
    def __init__(self, line, row):
        self.line = line
        self.rec = row["REC"]
        self.tag = self.rec[2:6]
        self.role = int(row["Whale"])
        self.start = ticks(row["TsTo"])
        gaps = [ticks(row[f"ICI{i}"]) for i in range(1, int(row["nClicks"]))]
        self.times = list(accumulate(gaps, initial=self.start))
        self.gaps = gaps[:3]
        self.end = self.start + sum(self.gaps)
        self.valid = len(self.gaps) == 3 and min(self.gaps) >= S // 50 and max(self.gaps) <= S // 2
        if self.valid:
            self.cv = 100 * pstdev(self.gaps) / mean(self.gaps)
            self.shape = max(self.gaps) > 1.5 * min(self.gaps)
            self.span = log(sum(self.gaps) / S)

    def problem(self, day, cutoff):
        if not self.valid:
            return "gaps"
        for other in day:
            if other is self:
                continue
            same = other.tag == self.tag
            if same and other.start <= self.end + TOL and other.times[-1] >= self.start - TOL:
                if any(abs(t-u) <= TOL for t in self.times[:4] for u in other.times if u <= cutoff):
                    return "collision"
            if same and (abs(self.start-other.start) > S or other.end > cutoff):
                continue
            if not same and not self.role == other.role == 1:
                continue
            if len(other.gaps) == 3 and max(abs(x-y) for x, y in zip(self.gaps, other.gaps)) <= TOL:
                return "echo" if same else "credit"
        return None


@dataclass
class Trial:
    tag: str
    rec: str
    lines: tuple
    features: tuple
    change: float
    target: float
    delay: float
    stable: bool


def select(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2":
        raise ValueError("Expected S01 dialogues")
    days, groups = defaultdict(list), defaultdict(list)
    with path.open(encoding="utf-8-sig") as source:
        for i, row in enumerate(csv.DictReader(source), 2):
            if row["REC"][2:5] in {tag[:3] for tag in TAGS}:
                c = Call(i, row)
                days[c.tag[:3]].append(c)
                if c.tag in TAGS:
                    groups[c.rec].append(c)
    calls = [c for group in groups.values() for c in group]
    print("views calls clicks REC", sum(map(len, days.values())), len(calls),
          sum(len(c.times) for c in calls), len(groups))
    counts, issued, trials = Counter(), Counter(), []
    used = set()

    def attempt(a, group):
        day = days[a.tag[:3]]
        now = a.end + TOL
        if reason := a.problem(day, now):
            return "A-" + reason
        recent = [c for c in group if a.start-20*S <= c.start < a.start]
        prior = {c.role: c for c in recent}
        if not {1, 2} <= prior.keys():
            return "history"
        b, old = prior[1], prior[2]
        if any(a.start <= t <= now for c in group if c.role == 1 for t in c.times):
            return "B-underway"
        for c in (b, old):
            if c.end >= a.start:
                return "unfinished"
            if reason := c.problem(day, now):
                return "prior-" + reason
        if b in used:
            return "repeat"
        used.add(b)
        issued[a.tag] += 1
        features = (b.cv/10, a.cv/10, (a.start-b.start)/(10*S), (a.start-old.start)/(10*S),
                    len(recent)/10, old.span, a.span, b.span, old.shape, a.shape, b.shape)
        y = next((c for c in group if c.role == 1 and c.start > now), None)
        if y is None:
            return "missing"
        delay = (y.start-now)/S
        if delay < .25:
            return "early"
        if delay > 8:
            return "late"
        if reason := y.problem(day, y.end + TOL):
            return "target-" + reason
        trials.append(Trial(a.tag, a.rec, (old.line, b.line, a.line, y.line), features,
                            abs(a.cv-old.cv), abs(y.cv-b.cv), delay, old.shape == a.shape))
        return "scored"

    for group in groups.values():
        group.sort(key=lambda c: (c.start, c.line))
        for a in sorted((c for c in group if c.role == 2), key=lambda c: (c.end, c.line)):
            counts[attempt(a, group)] += 1
    print(counts, issued)
    print("scored REC, unique calls", len({t.rec for t in trials}), len({i for t in trials for i in t.lines}))
    assert len({t.lines[-1] for t in trials}) == len(trials)
    return trials


def score(trials, details=False):
    errors = defaultdict(list)
    for t in trials:
        def distance(u):
            return sum(abs(x-y) for x, y in zip(t.features, u.features)), u.lines[2]

        neighbors = sorted((u for u in trials if u.tag != t.tag), key=distance)[:9]
        assert len(neighbors) == 9
        base = median(u.target for u in neighbors)
        forecast = max(0, base + .2*(t.change - median(u.change for u in neighbors)))
        gain = abs(base-t.target) - abs(forecast-t.target)
        errors[t.tag].append((t, abs(base-t.target), abs(forecast-t.target), gain))
        if details:
            print(t.tag, *t.lines, *(round(x, 5) for x in (t.delay, t.change, t.target, base, forecast, gain)))
    return errors


def summary(errors, keep=lambda t: True):
    values = []
    for rows in errors.values():
        subset = [(t.target, b, f, g) for t, b, f, g in rows if keep(t)]
        if subset:
            values.append(list(map(mean, zip(*subset))))
    return [sum(keep(t) for rows in errors.values() for t, *_ in rows), len(values),
            *[mean(col) for col in zip(*values)]]


def movement_check(path, folder, trials):
    import numpy as np
    from scipy.io import loadmat

    release = {"061b": 26830, "078a": 35600, "085a": 34260,
               "106a": 30655, "114b": 23390, "119a": 33470}
    manifest = Path(__file__).with_name("inputs.sha256")
    hashes = {name: digest for digest, name in (line.split() for line in manifest.read_text().splitlines())}
    with path.open(encoding="utf-8-sig") as source:
        onsets = {i: ticks(r["TsTo"]) for i, r in enumerate(csv.DictReader(source), 2)
                  if r["REC"][2:6] in TAGS}
    covered, adjusted = [], []
    for tag in sorted({t.tag for t in trials}):
        year = 14 if tag.startswith("1") else 15
        name = f"S06/sw{year}_{tag}prh10.mat"
        file = folder / name
        if hashlib.sha256(file.read_bytes()).hexdigest() != hashes[name]:
            raise ValueError(name)
        data = loadmat(file, squeeze_me=True, variable_names=["fs", "p", "pitch"])
        if data["fs"] != 10:
            raise ValueError("Expected 10 Hz")
        values = np.column_stack((data["p"], data["pitch"]))
        if tag in release:
            values = values[:10 * (release[tag] - 30)]
        for t in trials:
            if t.tag != tag:
                continue
            i = (onsets[t.lines[2]] - S) // (S // 10)
            if i < 54 or i >= len(values):
                continue
            windows = np.stack((values[i-4:i+1], values[i-54:i-49]))
            if not np.isfinite(windows).all():
                continue
            (p, pitch), (old_p, old_pitch) = np.median(windows, axis=1).tolist()
            motion = (p/100, pitch, (p-old_p)/5, pitch-old_pitch)
            covered.append(t)
            adjusted.append(replace(t, features=t.features + motion))
    print("covered without motion", summary(score(covered)))
    errors = score(adjusted, True)
    print("covered with motion", summary(errors))
    for tag, rows in errors.items():
        print(tag, summary({tag: rows}))


def main():
    trials = select(Path(sys.argv[1]))
    print("tag oldA priorB A B delay change target baseline forecast gain")
    if len(sys.argv) == 3:
        movement_check(Path(sys.argv[1]), Path(sys.argv[2]), trials)
        return
    errors = score(trials, True)
    print("subset n dates zero baseline forecast gain")
    for tag, rows in sorted(errors.items()):
        reduced = score([t for t in trials if t.tag != tag])
        print(tag, summary({tag: rows}), "wins", sum(g > 0 for *_, g in rows),
              "without", summary(reduced)[-1])
    print("all", summary(errors))
    print("stable", summary(errors, lambda t: t.stable))
    print("long", summary(errors, lambda t: t.delay >= 1))
    gains = [mean(g for *_, g in rows) for rows in errors.values()]
    print("sign tail", sum(sum(x*s for x, s in zip(gains, signs)) >= sum(gains)
                           for signs in product([-1, 1], repeat=len(gains))), 2**len(gains))
    groups = defaultdict(list)
    for t in trials:
        groups[t.rec].append(t)
    rotated = [replace(t, change=group[i-1].change)
               for group in groups.values() for i, t in enumerate(group)]

    def movable(t):
        return len(groups[t.rec]) > 1

    print("movable", summary(errors, movable))
    print("shifted", summary(score(rotated), movable))
    print("first", summary(errors, lambda t: t is groups[t.rec][0]))
    gains_by_rec = defaultdict(list)
    for rows in errors.values():
        for t, _, _, g in rows:
            gains_by_rec[t.rec].append(g)
    print("equal REC gain", mean(mean(mean(values) for rec, values in gains_by_rec.items()
                                      if groups[rec][0].tag == tag) for tag in errors))
    random = Random(526)
    observed = summary(errors, movable)[-1]
    tail = 0
    for _ in range(999):
        shifted = []
        for group in groups.values():
            offset = random.randrange(len(group))
            shifted.extend(replace(t, change=group[i-offset].change) for i, t in enumerate(group))
        tail += summary(score(shifted), movable)[-1] >= observed
    print("rotation tail", tail, 999)


if __name__ == "__main__":
    main()
