"""Independent reconstruction from CSV. Arithmetic in exact rational seconds."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path
from statistics import mean, median
import sys
from typing import NamedTuple


class Mark(NamedTuple):
    time: Q
    line: int
    slot: int
    block: tuple
    focal: str
    taps: tuple


def load(path, expected, normalize=False):
    raw = path.read_bytes()
    if normalize:
        raw = raw.replace(b"\r\n", b"\n")
    assert sha256(raw).hexdigest() == expected, path.name
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def inputs(root):
    a = load(root / "S19A/dswp-2014-2016-retagged-maor-2025.csv",
             "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    b = load(root / "S01/sperm-whale-dialogues.csv",
             "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2")
    c = load(root / "S01/DominicaCodas.csv",
             "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45")
    d = load(Path("experiments/behaviour-labels/deployments.csv"),
             "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee", True)
    catalogue = {r["codaNUM2018"].removesuffix(".0"): r["Date"].replace("/", "-") for r in c}
    votes = defaultdict(Counter)
    for row in a:
        day = catalogue.get(row["codaNUM2018"].removesuffix(".0"))
        if day:
            votes[row["Tag"]][day] += 1
    days = {tag: counts.most_common(1)[0][0] for tag, counts in votes.items()}
    bounds = {row["tag"]: (Q(row["on_whale_s"]), Q(row["off_whale_s"])) for row in d}
    spans = {tag: bounds["sw"+day[-2:]+"_"+tag[2:]] for tag, day in days.items()}
    return a, b, days, spans


def ordered(rows):
    marks = []
    for line, row in enumerate(rows, 2):
        rec = row["REC"]
        block = row.get("Tag", rec[:6]), rec, row.get("Bout")
        taps = [Q(row["TsTo"])]
        for n in range(1, int(row["nClicks"])):
            step = Q(row.get("ICI"+str(n)) or 0)
            if step <= 0:
                break
            taps.append(taps[-1]+step)
        marks.append(Mark(taps[0], line, int(row["Whale"]), block, row.get("Focal"), tuple(taps)))
    return sorted(marks)


class Test(NamedTuple):
    x: Mark
    prior: Mark
    arms: int
    count: int
    novel: bool
    support: int
    base: Q
    recent: Q
    win: bool
    back: bool
    y: Q
    low: Q
    flags: bool

    def gain(self, actual):
        return abs(actual-self.base)-abs(actual-min(self.base+Q(1, 2), 4))


def reconstruct(rows, spans):
    tagged = Counter((m.block[0], m.time) for m in rows)
    groups = defaultdict(list)
    for mark in rows:
        groups[mark.block].append(mark)
    for block, seq in groups.items():
        tag = block[0]
        on, off = spans[tag]
        repeated = Counter(z.time for z in seq)
        for i, x in enumerate(seq):
            t = x.time
            if x.slot == 1 or tagged[tag, t] != 1 or t-7 < on or t+4 >= off:
                continue
            past = [m for m in seq[:i] if t-7 < m.time < t]
            slots = {}
            for m in reversed(past):
                if m.slot != x.slot:
                    slots.setdefault(m.slot, m)
            if len(slots) not in (1, 2) or 1 not in slots:
                continue
            if any(repeated[m.time] != 1 for m in slots.values()):
                continue
            b = slots[1]
            age = t-b.time
            starts = [m.time for m in seq[:i] if m.slot == 1 and on <= m.time]
            assert starts[-1] == b.time
            spans_before = [z-u for u, z in zip(starts, starts[1:])]
            left = [s-age for s in spans_before[-5:] if s > age]
            base = min(median(left), Q(4)) if left else Q(2)
            recent = min(left[-1], Q(4)) if left else Q(2)
            activity = sum(m.slot != 1 for m in past)
            novel = not any(m.slot == x.slot for m in seq[:i])
            # Outcomes and retrospective annotation flags only below.
            future = [m for m in seq[i+1:] if m.time <= t+4]
            target = next((m for m in future if m.slot == 1), None)
            win = bool(target and future[0] == target and repeated[target.time] == 1)
            y = target.time-t if target else Q(4)
            low = min(y, seq[-1].time-t)
            blank = any(m.focal == "" for m in past+[x])
            pair = [b, target] if target else [b]
            clash = any(abs(a-z) <= Q(1, 1000) for m in pair for a in m.taps for z in x.taps)
            yield Test(x, b, len(slots)+1, activity, novel, len(left), base, recent,
                       win, bool(target), y, low, blank or clash)


def first(rows):
    ids = set()
    for r in rows:
        if r.prior.line not in ids:
            ids.add(r.prior.line)
            yield r


FORK = {"sw078a", "sw085a", "sw090b"}


def outcomes(rr):
    if not rr:
        return [0]
    return [len(rr), sum(r.win for r in rr), sum(r.back for r in rr),
            sum(r.support > 0 for r in rr), sum(r.low < r.y for r in rr),
            mean(r.y-r.base for r in rr), mean(r.gain(r.y) for r in rr),
            mean(r.gain(r.low) for r in rr)]


def f(v):
    return str(v) if type(v) is int else f"{float(v):+.7f}"


def summary(title, rows, days, detailed=True):
    by_day = defaultdict(list)
    for r in rows:
        by_day[days[r.x.block[0]]].append(r)
    metrics = []
    print(title, "date, slots, N, next, by4, support, truncated, residual, gain, lower")
    for day, pool in sorted(by_day.items()):
        pair = [[r for r in pool if r.arms == a] for a in [2, 3]]
        groups = [outcomes(rr) for rr in pair]
        if detailed:
            for i, result in enumerate(groups, 2):
                print(day, i, *map(f, result))
        if not all(pair):
            continue
        lo, hi = groups
        errors = [mean(abs(r.y-get(r)) for r in pool)
                  for get in [lambda r: r.base, lambda r: Q(2), lambda r: r.recent]]
        v = [hi[-2], lo[-2], hi[-2]-lo[-2], hi[-1], hi[-1]-lo[-2], hi[-2]-lo[-1], *errors]
        metrics.append(v)
    print("dates, gain3, gain2, difference, lower3, lower/upper difference, MAE clock/two/recent")
    print(len(metrics), *(f(mean(col)) for col in zip(*metrics)))


def ranges(rows):
    choices = defaultdict(list)
    for r in rows:
        choices[r.prior.line].append(r)
    groups = list(choices.values())
    print("intervals, multiple, arm changes, by4 changes", len(groups),
          sum(len(g) > 1 for g in groups), sum(len({r.arms for r in g}) > 1 for g in groups),
          sum(len({r.back for r in g}) > 1 for g in groups))
    for outcome in ["win", "back"]:
        states = {(0, 0, 0)}
        for g in groups:
            options = {(r.arms-2, int(r.arms == 3 and getattr(r, outcome)),
                        int(r.arms == 2 and getattr(r, outcome))) for r in g}
            states = {(n+j, a+u, b+v) for n, a, b in states for j, u, v in options}
        diffs = [Q(a, n)-Q(b, len(groups)-n) for n, a, b in states if 0 < n < len(groups)]
        if diffs:
            print(outcome, len(diffs), "states with both arms, range", min(diffs), max(diffs))
        else:
            print(outcome, "no selection with both arms")


def run(root):
    a, b, days, spans = inputs(root)
    for label, raw in [("S19A", a), ("S01", b)]:
        expanded = list(reconstruct(ordered(raw), spans))
        unique = list(first(expanded))
        fork = [r for r in expanded if r.x.block[0] in FORK]
        kept = list(first(fork))
        print(label, "raw, eligible, unique, FORK eligible, FORK unique",
              len(raw), len(expanded), len(unique), len(fork), len(kept))
        summary("FORK", kept, days)
        summary("FORK supported", [r for r in kept if r.support], days)
        if label == "S19A":
            summary("FORK unflagged", [r for r in kept if not r.flags], days)
        summary("All tags", unique, days, False)
        summary("No 2 March", [r for r in unique if days[r.x.block[0]] != "02-03-2015"],
                days, False)
        for tag in sorted(FORK):
            print(tag)
            ranges([r for r in fork if r.x.block[0] == tag])
        print("FORK 19+26 March")
        ranges([r for r in fork if r.x.block[0] != "sw090b"])


if __name__ == "__main__":
    run(Path(sys.argv[1]))
