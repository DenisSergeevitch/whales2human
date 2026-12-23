"""Switch two opening-gap forecasts at five seconds elapsed since a role's last start."""
import argparse
import csv
import hashlib
import random
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import combinations
from pathlib import Path
from statistics import median, fmean
from typing import NamedTuple

EARLY = "sw106a sw114b sw119a sw061b sw078a sw085a sw090a".split()
LATE = "sw091a sw097a sw100b sw115b sw133a sw134a".split()
END = {"sw061b": 26830, "sw078a": 35600, "sw085a": 34260,
       "sw106a": 30655, "sw114b": 23390, "sw119a": 33470}  # dive.py


class Mark(NamedTuple):
    line: int
    rec: str
    role: str
    time: Decimal
    gaps: tuple

    @property
    def first(self):
        return self.gaps[0] if self.gaps else 0


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != (
            "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"):
        raise ValueError("Check S01 dialogue CSV version")
    events, copies, flags = defaultdict(list), defaultdict(list), set()
    with path.open(newline="") as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            g = tuple(Decimal(row[f"ICI{k}"] or 0)*1000 for k in range(1, int(row["nClicks"])))
            r = Mark(i, row["REC"], row["Whale"], 1000*Decimal(row["TsTo"]), g)
            if r.rec[:6] in EARLY+LATE:
                events[r.rec].append(r)
            if g and min(g) > 0:
                copies[r.rec[2:5], len(g)].append(r)
    for group in copies.values():
        for r, s in combinations(group, 2):
            if r.rec[:6] != s.rec[:6] and all(abs(a-b) <= 2 for a, b in zip(r.gaps, s.gaps)):
                flags.update((r.line, s.line))
    print("input rows", i-1, "other tags", i-1-sum(map(len, events.values())))
    return events, flags


class Case(NamedTuple):
    rec: str
    lines: tuple
    long: bool
    spread: Decimal
    disjoint: bool
    clear: bool
    latest: float
    typical: float


def sample(events, flags, tags):
    out, counts, used = defaultdict(list), Counter(), set()
    for rec in sorted(events):
        if rec[:6] not in tags:
            continue
        history = defaultdict(list)
        times = Counter(m.time for m in events[rec])
        for r in sorted(events[rec], key=lambda m: (m.time, m.line)):
            prev = history[r.role][-3:]
            history[r.role].append(r)
            counts["starts"] += 1
            if r.time >= (END.get(rec[:6], 10**9)-30)*1000:
                counts["release"] += 1
            elif len(prev) != 3 or r.time-prev[0].time > 60000:
                counts["history"] += 1
            elif any(times[x.time] > 1 for x in prev+[r]):
                counts["ties"] += 1
            elif any(x.first < 15 or x.time+x.first > r.time-100 for x in prev):
                counts["not ready"] += 1
            elif r.first < 15:
                counts["target"] += 1
            else:
                last = prev[-1].first
                center = median(x.first for x in prev)
                lines = tuple(x.line for x in prev+[r])
                free = used.isdisjoint(lines)
                if free:
                    used.update(lines)
                out[rec, r.role].append(Case(
                    rec, lines, r.time-prev[-1].time >= 5000, abs(last-center),
                    free, flags.isdisjoint(lines), float(abs(last-r.first)), float(abs(center-r.first))))
    print("counts", dict(counts))
    return out


def losses(case, share):
    a, b = case.latest, case.typical
    # Every offset places each flag at this target once.
    switch, inverse = (b, a) if case.long else (a, b)
    return switch, a, b, inverse, a*(1-share)+b*share


def avg(rows):
    return tuple(map(fmean, zip(*rows)))


def fmt(values):
    return " ".join(f"{x:.6f}" for x in values)


def summarize(groups, tags, panel, details):
    data = defaultdict(list)
    stats = defaultdict(Counter)
    for cases in groups.values():
        if panel == "common bins":
            cases = [c for c in cases if c.spread]
            bins = defaultdict(set)
            for c in cases:
                bins[int(c.spread//10)].add(c.long)
            cases = [c for c in cases if len(bins[int(c.spread//10)]) == 2]
        elif panel != "all":
            cases = [c for c in cases if getattr(c, panel)]
        if not cases:
            continue
        share = fmean(c.long for c in cases)
        for c in cases:
            tag = c.rec[:6]
            val = losses(c, share)
            data[tag].append(val)
            stats[tag][c.long, bool(c.spread)] += 1
            if details and panel == "all":
                print("case", *c.lines, int(c.long), int(c.disjoint), int(c.clear), fmt(val))
    daily = {t: avg(data[t]) for t in tags if data[t]}
    print(panel, sum(map(len, data.values())), len(daily), fmt(avg(daily.values())))
    if panel != "all":
        return
    cases = [c for block in groups.values() for c in block]
    print("long, disagree short, disagree long", sum(c.long for c in cases),
          sum(not c.long and c.spread != 0 for c in cases),
          sum(c.long and c.spread != 0 for c in cases))
    changes = [c.typical-c.latest for c in cases if c.long and c.spread]
    print("switch vs latest on long disagreements, wins ties losses",
          sum(z < 0 for z in changes), changes.count(0), sum(z > 0 for z in changes))
    for tag in tags:
        cnt = stats[tag]
        print(tag, len(data[tag]), cnt[False, True]+cnt[False, False], cnt[True, True]+cnt[True, False],
              cnt[False, True], cnt[True, True], fmt(daily.get(tag, ())))
    for j in range(1, 5):
        v = [u[j]-u[0] for u in daily.values()]
        rng = random.Random(713)
        boot = sorted(fmean(rng.choices(v, k=len(v))) for _ in range(10000))
        omit = [fmean(v[:i]+v[i+1:]) for i in range(len(v))]
        print("savings vs", j, "mean limits omissions", fmt((fmean(v), boot[249], boot[9749],
                                                               min(omit), max(omit))))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--rows", action="store_true")
    args = parser.parse_args()
    table, shared = load(args.csv)
    print("switch, latest, median, inverse, shifts (ms)")
    print("tag count short long disagree-short disagree-long then losses")
    for block in (EARLY, LATE):
        observed = sample(table, shared, block)
        for mode in ("all", "spread", "clear", "disjoint", "common bins"):
            summarize(observed, block, mode, args.rows)
