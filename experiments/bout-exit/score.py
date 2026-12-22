import csv
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate
from math import log
from pathlib import Path
from statistics import fmean

TAGS = "sw106a sw114b sw119a sw061b sw078a sw085a sw090a".split()
PIN = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"


@dataclass
class Call:
    line: int
    role: int
    t: Decimal
    gaps: list

    def third(self):
        if len(self.gaps) >= 2 and all(0 < g <= .5 for g in self.gaps[:2]):
            return self.t + sum(self.gaps[:2])


@dataclass
class Case:
    rec: str
    line: int
    back: int
    turns: int
    stretch: bool
    pace: bool
    clean: bool
    features: list
    predictions: tuple = ()


def read(path):
    if sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("Wrong S01 revision")
    groups = defaultdict(list)
    with path.open(newline="") as src:
        for line, row in enumerate(csv.DictReader(src), 2):
            if row["REC"][:6] in TAGS:
                gaps = [Decimal(row[f"ICI{i}"]) for i in range(1, int(row["nClicks"]))]
                groups[row["REC"]].append(Call(line, int(row["Whale"]), Decimal(row["TsTo"]), gaps))
    return groups


def tied(rows):
    return len({r.t for r in rows}) < len(rows)


def trial(rec, rows, i):
    a = rows[i]
    t = a.third()
    if t is None:
        return "opening"
    history = [r for r in rows[:i] if r.t >= a.t - 20]
    later = rows[i+1:]
    if tied(history + [a]) or (later and later[0].t <= t):
        return "ties_or_intervening"
    own = [r for r in history if r.role == a.role]
    if not own or history[-1].role == a.role:
        return "sequence"
    b = history[-1]
    other = [r for r in history if r.role == b.role]
    if len(other) < 2:
        return "short_B"
    old = own[-1]
    if old.third() is None or old.third() >= a.t:
        return "old_opening"
    clicks = [c for r in other for c in accumulate(r.gaps, initial=r.t)]
    if any(t - Decimal(".1") <= c <= t for c in clicks):
        return "active"
    cycle = b.t - other[-2].t
    period = a.t - old.t
    span = old.third() - old.t
    features = [log(max(.01, float(v))) for v in (t-b.t, cycle, period, span, a.t-b.t)]
    features += [len(own)/5, len(other)/5, (len(history)-len(own)-len(other))/5]
    back = next((r for r in later if r.role == b.role and r.t <= t+15), None)
    if back is None:
        return "unknown" if rows[-1].t >= t+15 else "edge"
    window = [r for r in later if r.t <= back.t]
    if tied(window):
        return "tied_return"
    if back.t-t <= .25:
        return "early"
    clean = a.t-b.t > Decimal(".1") and max(clicks) <= t
    return Case(rec, a.line, back.line, sum(r.role == a.role for r in window),
                t-a.t > span, cycle > period, clean, features)


def predict(case, cases):
    def distance(r):
        return sum(abs(x-y) for x, y in zip(r.features, case.features)), r.line

    training = [r for r in cases if r.rec[:6] != case.rec[:6]]
    near = sorted(training, key=distance)[:30]
    assert len(near) == 30
    p = (1 + sum(r.turns >= 2 for r in near))/32

    def update(flag):
        odds = p/(1-p) * (1.5 if flag else 1/1.5)
        return odds/(1+odds)

    case.predictions = p, update(case.stretch), update(case.pace)


def report(cases, threshold=2):
    gains = []
    print("tag n positives stretchN stretchY baseline cue placebo gain placeboGain")
    for tag in TAGS:
        rows = [r for r in cases if r.rec.startswith(tag)]
        if not rows:
            continue
        losses = [fmean((r.predictions[j] - (r.turns >= threshold))**2 for r in rows)
                  for j in range(3)]
        base, cue, pace = losses
        gains.append([base-cue, base-pace])
        print(tag, len(rows), sum(r.turns >= threshold for r in rows),
              sum(r.stretch for r in rows), sum(r.stretch and r.turns >= threshold for r in rows),
              *(f"{x:.7f}" for x in losses + gains[-1]))
    main, control = map(fmean, zip(*gains))
    omitted = [(main*len(gains)-g)/(len(gains)-1) for g, _ in gains]
    print("n positives meanGain controlGain minDrop maxDrop", len(cases),
          sum(r.turns >= threshold for r in cases), main, control, min(omitted), max(omitted))


def main(path):
    groups = read(path)
    counts = Counter()
    cases = []
    for rec, calls in sorted(groups.items()):
        calls.sort(key=lambda r: r.t)
        for i in range(len(calls)):
            result = trial(rec, calls, i)
            if isinstance(result, Case):
                cases.append(result)
            else:
                counts[result] += 1
    print("REC total scored, starts, clicks", len(groups), len({r.rec for r in cases}),
          sum(map(len, groups.values())), sum(len(r.gaps)+1 for rows in groups.values() for r in rows))
    print(counts)
    for r in cases:
        predict(r, cases)
        print("case", r.rec, r.line, r.back, r.turns, int(r.stretch), int(r.clean), *r.predictions)
    report(cases)
    print("erase marginal positives")
    report(cases, 3)
    print("exclude overlap")
    report([r for r in cases if r.clean])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
