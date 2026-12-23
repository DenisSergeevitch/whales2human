"""T-73. Forecast a change in the other annotated role's three-click span."""

import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from itertools import groupby
from pathlib import Path
from statistics import mean

# One deployment per development day, selected by role 1 row count.
DAYS = {
    "sw106a": "2014-04-16", "sw114b": "2014-04-24", "sw119a": "2014-04-29",
    "sw061b": "2015-03-02", "sw078a": "2015-03-19", "sw085a": "2015-03-26",
    "sw090a": "2015-03-31",
}
SHA256 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"


@dataclass(frozen=True)
class Call:
    line: int
    role: int
    start: Decimal
    gaps: tuple[Decimal, ...]

    @property
    def span(self):
        return sum(self.gaps[:2])

    def usable(self):
        return len(self.gaps) >= 2 and min(self.gaps[:2]) > 0


def recordings(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        raise ValueError("Expected the S01 dialogue CSV in SOURCES.md")
    groups = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            rec = row["REC"]
            if rec[:6] in DAYS:
                gaps = tuple(Decimal(row[f"ICI{i}"]) for i in range(1, int(row["nClicks"])))
                groups[rec].append(Call(line, int(row["Whale"]), Decimal(row["TsTo"]), gaps))
    for rec, calls in sorted(groups.items()):
        yield rec, sorted(calls, key=lambda x: x.start)


def changed(a, b):
    return 4 * max(a.span, b.span) >= 5 * min(a.span, b.span)


def disputed(call, calls):
    return any(other.role != call.role and abs(other.start - call.start) <= 1
               and other.usable() and all(abs(other.gaps[i] - call.gaps[i]) <= Decimal("0.002")
                                          for i in (0, 1)) for other in calls)


@dataclass(frozen=True)
class Forecast:
    rec: str
    lines: tuple[int, ...]
    context: tuple[bool, bool, bool]
    cue: bool
    outcome: bool
    suspect: bool
    overlap: bool

    @property
    def day(self):
        return DAYS[self.rec[:6]]


def opportunities(rec, calls, counts):
    used = set()
    for a in calls:
        if a.role != 2:
            continue
        past = [c for c in calls if a.start - 20 <= c.start < a.start]
        senders = [c for c in past if c.role == 2]
        receivers = [c for c in past if c.role == 1]
        if not senders or len(receivers) < 2:
            counts["history"] += 1
            continue
        prev = senders[-1]
        b0, b1 = receivers[-2:]
        history = (prev, b0, b1)
        if not all(c.usable() for c in (*history, a)):
            counts["bad input"] += 1
            continue
        if any(c.start + sum(c.gaps) >= a.start for c in history):
            counts["unfinished history"] += 1
            continue
        t = a.start + a.span
        first = min(c.start for c in history)
        if (any(c.role not in (1, 2) and c.start >= first for c in past)
                or any(c != a and a.start <= c.start <= t for c in calls)):
            counts["competing start"] += 1
            continue
        if b1.line in used:
            counts["repeat"] += 1
            continue
        used.add(b1.line)  # Lock the forecast before looking ahead.
        context = (changed(b0, b1), t - b1.start <= 3,
                   sum(c.start >= a.start - 10 for c in past) >= 4)
        cue = changed(prev, a)
        target = next((c for c in calls if c.role == 1 and t < c.start <= t + 10), None)
        if target is None:
            counts["no follow-up"] += 1
        elif not target.usable():
            counts["bad target"] += 1
        elif sum(c.start == target.start for c in calls) > 1:
            counts["tie"] += 1
        elif target.start - t < Decimal("0.1"):
            counts["short lead"] += 1
        else:
            group = (*history, a, target)
            counts["scored"] += 1
            yield Forecast(rec, tuple(c.line for c in group), context, cue,
                           changed(b1, target), any(disputed(c, calls) for c in group),
                           target.start <= a.start + sum(a.gaps))


def rates(training, context):
    local = [f for f in training if f.context == context]

    def smooth(field):
        pooled = (1 + sum(map(field, training))) / (len(training) + 2)
        return (sum(map(field, local)) + 5 * pooled) / (len(local) + 5)

    return smooth(lambda f: f.outcome), smooth(lambda f: f.cue)


def update(p, cue, rate):
    return min(1.0, max(0.0, p + 0.10 * (cue - rate)))


def evaluate(rows, details=False, cases=False):
    gains = []
    controls = []
    daily = []
    for day in sorted({f.day for f in rows}):
        train = [f for f in rows if f.day != day]
        test = [f for f in rows if f.day == day]
        model = {f.context: rates(train, f.context) for f in test}
        base, candidate, shifted = [], [], []
        movable = 0
        for _, group in groupby(test, key=lambda f: f.rec):
            block = list(group)
            n = len(block)
            if n > 1:
                movable += n
            for i, f in enumerate(block):
                p, rate = model[f.context]
                q = update(p, f.cue, rate)
                y = f.outcome
                base.append((p - y) ** 2)
                candidate.append((q - y) ** 2)
                # Average over all other positions in this recording.
                offsets = range(1, n) if n > 1 else [0]
                shifted.append(mean((update(p, block[(i + k) % n].cue, rate) - y) ** 2
                                    for k in offsets))
                if cases:
                    print(f.rec, *f.lines, int(f.cue), int(y), f"{p:.8f}", f"{q:.8f}",
                          int((p >= .5) != y), int((q >= .5) != y),
                          int(f.suspect), int(f.overlap))
        gains.append(mean(base) - mean(candidate))
        controls.append(mean(base) - mean(shifted))
        daily.append((day, len(test), sum(f.cue for f in test), sum(f.outcome for f in test),
                      movable, mean(base), mean(candidate), gains[-1], controls[-1]))
    if details:
        print("Day N cues changes movable baseline updated gain shifted_gain")
        for row in daily:
            print(*row[:5], *(f"{value:.6f}" for value in row[5:]))
        print("Equal-date Brier (baseline, updated):",
              *(f"{mean(row[i] for row in daily):.6f}" for i in (5, 6)))
    return mean(gains), mean(controls)


def frequencies(label, rows):
    print(label, len(rows), "forecasts")
    for cue in (True, False):
        group = [f for f in rows if f.cue == cue]
        print(f"  cue={int(cue)}: {sum(f.outcome for f in group)}/{len(group)} changes")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dialogues", type=Path)
    parser.add_argument("--cases", action="store_true")
    args = parser.parse_args()
    counts = Counter()
    rows = []
    lengths = {}
    for rec, calls in recordings(args.dialogues):
        rows.extend(opportunities(rec, calls, counts))
        lengths.update({c.line: len(c.gaps) + 1 for c in calls})
    print("Role 2 starts", counts.total(), dict(counts))
    print("Scored recordings", len({f.rec for f in rows}))
    lines = {line for f in rows for line in f.lines}
    print("Distinct calls", len(lines), "click marks", sum(lengths[i] for i in lines))
    flags = defaultdict(set)
    for f in rows:
        flags[f.rec].add(f.cue)
    mixed = {rec for rec, values in flags.items() if len(values) > 1}
    print("Mixed recordings", len(mixed), "forecasts", sum(f.rec in mixed for f in rows))
    if args.cases:
        print("REC prevA olderB lastB A nextB cue outcome baseline updated missB missU suspect overlap")
    gain, control = evaluate(rows, details=True, cases=args.cases)
    print(f"Date means: gain {gain:.6f}, shifted gain {control:.6f}")
    frequencies("Primary", rows)
    for day in sorted({f.day for f in rows}):
        reduced, _ = evaluate([f for f in rows if f.day != day])
        print(f"Omit {day}: {reduced:.6f}")
    clean = [f for f in rows if not f.suspect]
    print(f"Screened: {len(clean)} forecasts, gain {evaluate(clean)[0]:.6f}")
    separate = [f for f in rows if not f.overlap]
    frequencies("Post hoc, no overlap", separate)
    print(f"Post hoc gain {evaluate(separate)[0]:.6f}")


if __name__ == "__main__":
    main()
