import csv
import hashlib
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal as D
from itertools import combinations
from math import comb
from pathlib import Path
from statistics import mean, median

FLAGS = dict(sw106a=30655, sw114b=23390, sw119a=33470, sw061b=26830,
             sw078a=35600, sw085a=34260, sw090a=D("Infinity"))
SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"


@dataclass
class Call:
    line: int
    rec: str
    role: int
    start: D
    gaps: tuple

    @property
    def end(self):
        return self.start + sum(self.gaps)

    @property
    def regular(self):
        return len(self.gaps) == 4 and max(self.gaps) <= D("1.6") * min(self.gaps)

    @property
    def tail(self):
        return 1000 * mean(self.gaps[1:])


def similar(a, b):
    return len(a.gaps) == len(b.gaps) and all(
        abs(x-y) < D(".002") for x, y in zip(a.gaps, b.gaps))


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected pinned S01 dialogue CSV")
    groups, wearers = defaultdict(list), defaultdict(list)
    with path.open(newline="") as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            rec = row["REC"]
            if rec[:5] not in {key[:5] for key in FLAGS}:
                continue
            gaps = tuple(D(row[f"ICI{i}"]) for i in range(1, int(row["nClicks"])))
            assert all(x > 0 for x in gaps)
            c = Call(line, rec, int(row["Whale"]), D(row["TsTo"]), gaps)
            if c.role == 1:
                wearers[rec[:5]].append(c)
            if rec[:6] in FLAGS:
                groups[rec].append(c)
    disputed = set()
    for calls in wearers.values():
        for a, b in combinations(calls, 2):
            if a.rec[:6] != b.rec[:6] and similar(a, b):
                disputed.update((a.line, b.line))
    return groups, disputed


def predict(previous, last, opening, context, older, cue):
    base = (5*last + 2*previous + 2*opening + context) / 10
    shift = (cue-older) / 4
    return base, base+shift, last, base-shift


def score(calls, disputed, exclusions):
    calls.sort(key=lambda c: (c.start, c.line))
    times = Counter(c.start for c in calls)
    echo = set()
    for a, b in combinations(calls, 2):
        if a.role != b.role and b.start-a.start <= 1 and similar(a, b):
            echo.update((a.line, b.line))
    for i, b in enumerate(calls):
        if b.role != 1:
            continue
        if not i or calls[i-1].role != 2:
            exclusions["no adjacent A"] += 1
            continue
        a = calls[i-1]
        if not D(".1") <= b.start-a.end <= 5:
            exclusions["timing"] += 1
            continue
        history = [c for c in calls[:i-1] if b.start-c.start <= 30]
        aa = [c for c in history if c.role == 2]
        bb = [c for c in history if c.role == 1]
        if not aa or len(bb) < 2:
            exclusions["history missing"] += 1
            continue
        prior = [aa[-1], bb[-2], bb[-1]]
        window = prior + [a, b]
        if any(c.end >= a.start for c in prior):
            exclusions["unfinished history"] += 1
        elif any(not c.regular for c in prior + [a]):
            exclusions["history form"] += 1
        elif any(times[c.start] > 1 for c in window):
            exclusions["tie"] += 1
        elif any(c.line in disputed for c in window):
            exclusions["disputed"] += 1
        elif any(c.line in echo for c in window):
            exclusions["echo"] += 1
        elif any(c.end >= FLAGS[c.rec[:6]]-30 for c in window):
            exclusions["release"] += 1
        elif not b.regular:
            exclusions["target form"] += 1
        else:
            context = median(c.tail for c in history + [a] if c.end < b.start and c.regular)
            forecasts = predict(bb[-2].tail, bb[-1].tail, 1000*b.gaps[0],
                                context, aa[-1].tail, a.tail)
            yield [c.line for c in window], [abs(f-b.tail) for f in forecasts]


def averages(rows):
    return [mean(values) for values in zip(*rows)]


def display(values):
    return " ".join(f"{v:.6f}" for v in values)


def main(path):
    groups, disputed = load(path)
    exclusions = Counter()
    scores = defaultdict(list)
    calls = [c for group in groups.values() for c in group]
    print("REC calls clicks B", len(groups), len(calls), sum(len(c.gaps)+1 for c in calls),
          sum(c.role == 1 for c in calls))
    print("lines A0 B0 B1 A B | absolute ms history follow repeat reverse")
    for rec, group in sorted(groups.items()):
        for lines, errors in score(group, disputed, exclusions):
            print(*lines, "|", display(errors))
            scores[rec[:6]].append(errors)
    print(exclusions)
    rows = []
    for tag in FLAGS:
        values = averages(scores[tag])
        print(tag, len(scores[tag]), display(values))
        if values:
            rows.append(values)
    print("equal dates", display(averages(rows)))
    gains = [x-y for x, y, *_ in rows]
    if len(rows) > 1:
        print("gain and omissions", display([mean(gains)] + [
            mean(gains[:i]+gains[i+1:]) for i in range(len(rows))]))
    n = sum(v != 0 for v in gains)
    k = sum(v > 0 for v in gains)
    print("sign", k, n, min(1, 2*sum(comb(n, i) for i in range(min(k, n-k)+1))/2**n))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
