import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from math import log2
from pathlib import Path
from statistics import mean

FLAGS = dict(zip("106a 114b 119b 061b 078a 085a 090b".split(),
                 [30655, 23390, 31620, 26830, 35600, 34260, 32485]))
SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"


class Mark:
    def __init__(self, i, row):
        self.i = i
        self.rec = row["REC"]
        self.tag = self.rec[2:6]
        self.role = int(row["Whale"])
        self.start = Decimal(row["TsTo"])
        self.gaps = [Decimal(row[f"ICI{k}"]) for k in range(1, int(row["nClicks"]))]
        self.end = self.start + sum(self.gaps)
        self.good = 2 <= len(self.gaps) <= 11 and all(
            Decimal(".02") <= g <= Decimal("1.5") for g in self.gaps)
        if self.good:
            x, y = self.gaps[:2]
            self.family = "F" if 10*x >= 13*y else "L" if 10*y >= 13*x else "E"


def similar(a, b):
    return len(a.gaps) == len(b.gaps) and all(
        abs(x-y) <= Decimal(".002") for x, y in zip(a.gaps, b.gaps))


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("S01 checksum")
    wearers = defaultdict(list)
    records = defaultdict(list)
    with path.open(newline="") as stream:
        for i, row in enumerate(csv.DictReader(stream), 2):
            if row["REC"][2:5] not in {t[:3] for t in FLAGS}:
                continue
            mark = Mark(i, row)
            if mark.tag in FLAGS:
                records[mark.rec].append(mark)
            if mark.role == 1 and mark.gaps:
                wearers[mark.tag[:3]].append(mark)
    for marks in records.values():
        for m in marks:
            if m.role == 1 and any(w.tag != m.tag and similar(w, m)
                                   for w in wearers[m.tag[:3]]):
                m.good = False
    return records


def forecast(history, prior, cue, target):
    weights = dict.fromkeys("EFL", 1)
    for m in history:
        weights[m.family] += 2 if m.role == 1 else 1
    weights[prior.family] += 4
    base = weights[target.family] / sum(weights.values())

    def gain(signal, copy=False):
        if target.family == prior.family or signal.family == prior.family:
            return 0.
        third, = set(weights) - {signal.family, prior.family}
        favored = signal.family if copy else third
        mass = sum(weights.values()) - weights[prior.family]
        return log2(mass / (mass + weights[favored])) + (target.family == favored)

    lag = next((m for m in reversed(history) if m.role == cue.role), None)
    return -log2(base), gain(cue), gain(cue, True), gain(lag) if lag else None


def evaluate(marks, flow, cases):
    marks.sort(key=lambda m: (m.start, m.i))
    starts = Counter(m.start for m in marks)
    stop = FLAGS[marks[0].tag] - 30
    for a in marks:
        if a.role == 1:
            flow["wearer"] += 1
            continue
        if a.end >= stop or not a.good or starts[a.start] > 1:
            flow["cue"] += 1
            continue
        cutoff = a.end + Decimal(".5")
        if any(m != a and m.start <= cutoff and m.end >= a.start for m in marks):
            flow["overlap"] += 1
            continue
        b = next((m for m in reversed(marks) if m.role == 1 and m.start < a.start), None)
        if not b or a.start-b.start > 30 or starts[b.start] > 1 or not b.good:
            flow["history"] += 1
            continue
        if similar(a, b) or a.family == b.family:
            flow["echo" if similar(a, b) else "agreement"] += 1
            continue
        t = next((m for m in marks if m.role == 1 and m.start > cutoff), None)
        if not t or t.start > a.end + 10:
            flow["unknown"] += 1
            continue
        if t.end >= stop or not t.good or starts[t.start] > 1 or similar(a, t):
            flow["target"] += 1
            continue
        history = [m for m in marks if m.good and a.start-120 <= m.start
                   and m.end < a.start]
        result = "repeat" if t.family == b.family else "copy" if t.family == a.family else "third"
        scores = forecast(history, b, a, t)
        flow["scored"] += 1
        cases.append((a.tag, a.rec, t.i, result, *scores))
        print(b.i, a.i, t.i, b.family+a.family+t.family, result,
              *["-" if x is None else round(x, 6) for x in scores])


def report(cases):
    gains, paired, losses, copies = [], [], [], []
    for tag in FLAGS:
        rows = [r for r in cases if r[0] == tag]
        matched = [r for r in rows if r[-1] is not None]
        print(tag, len(rows), dict(Counter(r[3] for r in rows)), "lag n", len(matched))
        if rows:
            losses.append(mean(r[4] for r in rows))
            gains.append(mean(r[5] for r in rows))
            copies.append(mean(r[6] for r in rows))
            print("loss, gains", losses[-1], gains[-1], copies[-1])
        if matched:
            paired.append([mean(r[i] for r in matched) for i in (5, 7)])
            print("paired", paired[-1])
    print("records, targets", len({r[1] for r in cases}), len({r[2] for r in cases}))
    print("loss, gains", mean(losses), mean(gains), mean(copies))
    print("paired", *map(mean, zip(*paired)))
    print("delete", [mean(gains[:i]+gains[i+1:]) for i in range(len(gains))])
    print("pooled", mean(r[5] for r in cases))


if __name__ == "__main__":
    records = read(Path(sys.argv[1]))
    flow, cases = Counter(), []
    print("records, marks, clicks", len(records), sum(map(len, records.values())),
          sum(len(m.gaps)+1 for marks in records.values() for m in marks))
    print("prior cue target families result baseline_loss third_gain copy_gain lag_gain")
    for marks in records.values():
        evaluate(marks, flow, cases)
    print(flow)
    report(cases)
