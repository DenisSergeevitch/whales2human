"""Exploratory S01 overlap test. See overlap-repeat-plan.md for the decision rule."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
from itertools import product
from math import log
from pathlib import Path
from statistics import mean

SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
DAYS = {
    "sw106": "2014-04-16", "sw114": "2014-04-24", "sw119": "2014-04-29",
    "sw061": "2015-03-02", "sw078": "2015-03-19", "sw085": "2015-03-26",
    "sw090": "2015-03-31",
}


@dataclass(frozen=True)
class Call:
    row: int
    rec: str
    wearer: bool
    start: Decimal
    gaps: tuple

    @property
    def tag(self):
        return self.rec[:6]

    @property
    def day(self):
        return DAYS[self.rec[:5]]

    @property
    def n(self):
        return len(self.gaps) + 1

    @property
    def duration(self):
        return sum(self.gaps, Decimal(0))

    @property
    def end(self):
        return self.start + self.duration


@dataclass(frozen=True)
class Transition:
    a: Call
    c: Call
    speakers: tuple
    prior: str
    activity: int

    @property
    def repeat(self):
        return int(self.a.n == self.c.n)

    @property
    def stratum(self):
        return self.a.tag, self.a.n, self.prior, bool(self.activity)


def group(items, key):
    groups = defaultdict(list)
    for x in items:
        groups[key(x)].append(x)
    return groups


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Use the pinned S01 dialogue CSV, with original line endings")
    rows = []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for i, d in enumerate(csv.DictReader(stream), 2):
            if d["REC"][:5] not in DAYS:
                continue
            gaps = tuple(Decimal(d[f"ICI{k}"]) for k in range(1, int(d["nClicks"])))
            c = Call(i, d["REC"], d["Whale"] == "1", Decimal(d["TsTo"]), gaps)
            if int(d['nClicks']) < 1 or not c.start.is_finite() or any(
                not g.is_finite() or g <= 0 for g in gaps
            ):
                raise ValueError(f"Bad time or gap on row {i}")
            rows.append(c)
    return rows


def disputed(rows):
    bad = set()
    for calls in group((a for a in rows if a.wearer), lambda a: (a.day, a.n)).values():
        for i, a in enumerate(calls):
            for b in calls[:i]:
                if a.tag != b.tag and all(
                    abs(x - y) < Decimal(".002") for x, y in zip(a.gaps, b.gaps)
                ):
                    bad.update((a.row, b.row))
    return bad


def screen(rows):
    bad = disputed(rows)
    tags = {}
    counts = Counter()
    for day, calls in sorted(group(rows, lambda a: a.day).items()):
        sizes = Counter(a.tag for a in calls if a.wearer)
        tags[day] = min(sizes, key=lambda tag: (-sizes[tag], tag))
    selected = [a for a in rows if a.tag == tags[a.day]]
    out = []
    for rec in group(selected, lambda a: a.rec).values():
        seq = sorted(rec, key=lambda x: (x.start, x.row))
        ties = Counter(x.start for x in seq)
        own = [a for a in seq if a.wearer]
        for i, a in enumerate(own):
            if a.row in bad:
                counts["disputed A"] += 1
                continue
            if any(x.start < a.start < x.end for x in seq):
                counts["ongoing at A"] += 1
                continue
            if ties[a.start] != 1 or ties[a.end]:
                counts["A boundary tie"] += 1
                continue
            b = tuple(x for x in seq if not x.wearer and a.start < x.start < a.end)
            arm = "overlap " if b else "control "
            if i+1 == len(own) or own[i+1].start > a.end + 10:
                counts[arm + "unobserved C within 10s"] += 1
                continue
            c = own[i+1]
            if c.start <= a.end or c.row in bad or ties[c.start] != 1:
                counts[arm + "ambiguous or early C"] += 1
                continue
            history = [x for x in own[:i] if x.row not in bad and
                       a.start-10 <= x.start < a.start and x.end <= a.start]
            prior = "none" if not history else "same" if history[-1].n == a.n else "other"
            activity = sum(not x.wearer and a.start-5 <= x.start < a.start
                           and x.end <= a.start for x in seq)
            out.append(Transition(a, c, b, prior, activity))
            counts[arm + "eligible"] += 1
    print("Selected tags:", *tags.values())
    print("Development rows:", len(rows), "role 1:", sum(x.wearer for x in rows))
    print("Selected role 1:", sum(counts.values()), "disputed credits all tags:", len(bad))
    for k, v in sorted(counts.items()):
        print(f"  {k}: {v}")
    return out


def ids(t):
    return {t.a.row, t.c.row}


def match(events, *, same_rec=False, unique=False, separate=False, disjoint=False):
    controls = group((x for x in events if not x.speakers), lambda x: x.stratum)
    pairs, used = [], set()
    for x in sorted((t for t in events if t.speakers), key=lambda t: t.a.row):
        if disjoint and ids(x) & used:
            continue
        options = []
        for y in controls[x.stratum]:
            if (unique and y.a.row in used) or (same_rec and y.a.rec != x.a.rec):
                continue
            if (separate or disjoint) and ids(x) & ids(y):
                continue
            if disjoint and ids(y) & used:
                continue
            d1, d2 = x.a.duration, y.a.duration
            if max(d1, d2)*4 <= min(d1, d2)*5:
                options.append((x.a.rec != y.a.rec, abs(d1-d2),
                                abs(x.activity-y.activity), y.a.row, y))
        if options:
            y = min(options)[-1]
            if disjoint:
                used.update(ids(x) | ids(y))
            else:
                used.add(y.a.row)
            pairs.append((x, y))
    return pairs


def shift(events):
    # Move the next eligible transition's outcome into the current slot.
    moved = {}
    for rec in group(events, lambda x: x.a.rec).values():
        seq = sorted(rec, key=lambda x: (x.a.start, x.a.row))
        for x, y in zip(seq, seq[1:] + seq[:1]):
            moved[x.a.row] = y.repeat
    return moved


def describe(label, pairs, measure=lambda x: x.repeat, scale=100, detail=False):
    if not pairs:
        print(label, "no pairs")
        return []
    days = group(pairs, lambda p: p[0].a.day)
    diffs, left, right = [], [], []
    for day, cases in sorted(days.items()):
        a = sum(measure(x) for x, _ in cases)
        b = sum(measure(y) for _, y in cases)
        n = len(cases)
        left.append(a/n)
        right.append(b/n)
        delta = Fraction(a-b, n) if isinstance(a, int) else (a-b)/n
        diffs.append(delta)
        if detail:
            controls = len({y.a.row for _, y in cases})
            print(f"{day} pairs {n} repeats {a} vs {b} diff {float(delta)*scale:+.3f}"
                  f" controls {controls}")
    print(f"{label}: pairs {len(pairs)}, dates {len(days)}, dates >=3 pairs "
          f"{sum(len(v) >= 3 for v in days.values())}, distinct controls "
          f"{len(set(y.a.row for _, y in pairs))}, equal-date means "
          f"{scale*mean(left):.6f} vs {scale*mean(right):.6f}, "
          f"difference {scale*float(mean(diffs)):+.6f}")
    if scale == 100:
        print("  pooled repeat counts", sum(measure(x) for x, _ in pairs),
              "vs", sum(measure(y) for _, y in pairs))
    if detail:
        tail = sum(sum(d*s for d, s in zip(diffs, signs)) >= sum(diffs)
                   for signs in product([-1, 1], repeat=len(diffs)))
        print("  whole-date upper tail", tail, "/", 2**len(diffs))
        if len(diffs) > 1:
            for day, d in zip(sorted(days), diffs):
                print(f"  omit {day}: {scale*float((sum(diffs)-d)/(len(diffs)-1)):+.4f}")
    return diffs


def rhythm(t):
    return sum(abs(float(a/t.a.duration - c/t.c.duration))
               for a, c in zip(t.a.gaps, t.c.gaps, strict=True))/2


def report(events, pairs):
    for exposed in (True, False):
        group_rows = [t for t in events if bool(t.speakers) == exposed]
        print("All eligible", "overlap" if exposed else "control",
              sum(t.repeat for t in group_rows), "/", len(group_rows))
    describe("Primary (percentage points)", pairs, detail=True)
    print("  paired outcomes", sorted(Counter((x.repeat, y.repeat) for x, y in pairs).items()))
    describe("Same REC", match(events, same_rec=True))
    describe("Unique control", match(events, unique=True))
    describe("Remove five", [(x, y) for x, y in pairs if x.a.n != 5])
    describe("B finished", [(x, y) for x, y in pairs if all(
        b.end <= x.c.start for b in x.speakers)])
    moved = shift(events)
    describe("Shifted", pairs, lambda x: moved[x.a.row])
    describe("Duration distance", pairs,
             lambda x: abs(log(x.c.duration/x.a.duration)), 1)
    describe("Rhythm distance", [(x, y) for x, y in pairs if x.repeat and y.repeat],
             rhythm, 1)


def diagnostics(rows, events, pairs):
    print("Supplementary checks specified after the primary result")
    print("  pairs sharing a wearer row", sum(bool(ids(x) & ids(y)) for x, y in pairs))
    describe("No linked transitions", match(events, separate=True))
    describe("No wearer row reuse", match(events, disjoint=True))
    describe("Only five", [(x, y) for x, y in pairs if x.a.n == 5])
    clean = [r for r in rows if r.n > 1]
    print("  singleton onsets removed", len(rows) - len(clean))
    describe("No singletons", match(screen(clean)))


def audit(path, pairs):
    with path.open("x", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["a", "c", "control", "control_c", "date", "overlap_repeat",
                         "control_repeat", "b_rows", "same_excerpt"])
        for x, y in pairs:
            writer.writerow([x.a.row, x.c.row, y.a.row, y.c.row, x.a.day, x.repeat,
                             y.repeat, " ".join(str(b.row) for b in x.speakers),
                             int(x.a.rec == y.a.rec)])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dialogues", type=Path)
    parser.add_argument("--pairs", type=Path, help="New CSV outside the repository")
    args = parser.parse_args()
    calls = read(args.dialogues)
    transitions = screen(calls)
    matched = match(transitions)
    report(transitions, matched)
    diagnostics(calls, transitions, matched)
    if args.pairs:
        audit(args.pairs, matched)
