"""Directional restatements after completed codas. See slower-restatement-plan.md."""
import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from itertools import product
from math import log
from pathlib import Path
from statistics import mean

S01 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DEV = dict(zip("sw106a sw114b sw119a sw061b sw078a sw085a sw090a".split(),
               "2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 2015-03-26 2015-03-31".split()))
EXTRA = {"sw103a": "2016-04-12"}


def us(value):
    return round(Decimal(value) * 1_000_000)


@dataclass(frozen=True)
class Call:
    line: int
    rec: str
    role: int
    start: int
    gaps: tuple[int, ...]

    @property
    def duration(self):
        return sum(self.gaps)

    @property
    def end(self):
        return self.start + self.duration


@dataclass(frozen=True)
class Trial:
    date: str
    a: Call
    b: Call
    c: Call
    p: Call | None

    @property
    def brief(self):
        return self.b.duration <= 500_000

    @property
    def lines(self):
        return {self.a.line, self.b.line, self.c.line}


def same_shape(x, y):
    if len(x.gaps) != len(y.gaps):
        return False
    for g, h in zip(x.gaps, y.gaps):
        a, b = g * y.duration, h * x.duration
        if 100 * max(a, b) > 115 * min(a, b):
            return False
    return True


def slower(x, y):
    return int(10 * y.duration >= 11 * x.duration and same_shape(x, y))


def hit(t):
    return slower(t.a, t.c)


def parse(i, r):
    gaps = tuple(us(r[f"ICI{k}"]) for k in range(1, int(Decimal(r["nClicks"]))))
    return Call(i, r["REC"], int(r["Whale"]), us(r["TsTo"]), gaps)


def audit(s01, s19a):
    """Descriptive check only. Both inputs have already passed the hash checks."""
    lines = {234, 236, 237, 238, 1236, 1237, 1238, 1312, 1314, 1315, 1316}
    with s01.open(encoding="utf-8-sig", newline="") as stream:
        calls = [parse(i, r) for i, r in enumerate(csv.DictReader(stream), 2) if i in lines]
    matches = defaultdict(list)
    with s19a.open(encoding="utf-8-sig", newline="") as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            for x in calls:
                if x.rec[:6] != r["Tag"] or abs(x.start-us(r["TsTo"])) > 2000:
                    continue
                y = parse(i, r)
                if len(x.gaps) == len(y.gaps) and all(abs(g-h) <= 2000 for g, h in zip(x.gaps, y.gaps)):
                    matches[x.line].append((i, int(Decimal(r["Focal"]))))
    print("S01 line, milliseconds, role 1, S19A matches (line, focal)")
    for x in calls:
        print(x.line, x.duration/1000, int(x.role == 1), matches[x.line])


def read(path, tags, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Expected pinned {digest} for {path.name}")
    dates = {tag[:5]: date for tag, date in tags.items()}
    blocks, focal = defaultdict(list), defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            rec = r["REC"]
            tag = r.get("Tag", rec[:6])
            if tag[:5] not in dates:
                continue
            date = dates[tag[:5]]
            x = parse(i, r)
            if tag in tags:
                blocks[date, rec].append(x)
            elif x.role == 1:
                focal[date, len(x.gaps)].append(x.gaps)
    return blocks, focal


def select(blocks, focal):
    counts, trials = Counter(), []
    for (date, rec), calls in sorted(blocks.items()):
        calls.sort(key=lambda x: (x.start, x.line))
        starts = Counter(x.start for x in calls)

        def problem(x):
            if starts[x.start] > 1:
                return "tied"
            if len(x.gaps) < 2 or not all(15_000 <= g <= 600_000 for g in x.gaps):
                return "gaps"
            if x.role == 1 and any(all(abs(u-v) <= 2_000 for u, v in zip(x.gaps, gs))
                                   for gs in focal[date, len(x.gaps)]):
                return "disputed"
            return None

        past, latest_end = {}, -1
        for a, b, c in zip(calls, calls[1:], calls[2:]):
            p = past.get(a.role)
            if a.role != c.role or a.role == b.role:
                counts["roles"] += 1
            elif reason := (problem(a) or problem(b) or problem(c)):
                counts[reason] += 1
            elif not (100_000 <= b.start-a.end <= 5_000_000 and
                      100_000 <= c.start-b.end <= 5_000_000):
                counts["separation"] += 1
            elif latest_end >= a.start:
                counts["earlier_overlap"] += 1
            elif b.duration > 1_500_000:
                counts["long_B"] += 1
            else:
                if p and (problem(p) or a.start-p.start > 15_000_000 or a.start-p.end < 100_000):
                    p = None
                trials.append(Trial(date, a, b, c, p))
                counts["eligible"] += 1
            past[a.role] = a
            latest_end = max(latest_end, a.end)
    print("rows", sum(map(len, blocks.values())), "RECs", len(blocks),
          "windows", sum(counts.values()), "first exclusion or kept", dict(counts))
    return trials


def disjoint(trials):
    kept, used = [], set()
    for t in trials:
        if used.isdisjoint(t.lines):
            kept.append(t)
            used.update(t.lines)
    return kept


def local_pairs(trials):
    edges = []
    for t, u in product([t for t in trials if t.brief], [t for t in trials if not t.brief]):
        a, b = t.a, u.a
        if (a.rec != b.rec or a.role != b.role or len(a.gaps) != len(b.gaps)
                or not t.lines.isdisjoint(u.lines)):
            continue
        dt = abs(a.start - b.start)
        x, y = sorted((a.duration, b.duration))
        if dt <= 60_000_000 and 5*y <= 6*x:
            edges.append(((log(y/x), dt, a.line, b.line), t, u))
    used = set()
    for _, t, u in sorted(edges, key=lambda e: e[0]):
        if used.isdisjoint(t.lines | u.lines):
            used.update(t.lines | u.lines)
            yield t, u


def groups(rows, score):
    return [(sum(score(t) for t in rows if t.brief == flag),
             sum(t.brief == flag for t in rows)) for flag in (True, False)]


def difference(arms):
    (a, n), (b, m) = arms
    return 100 * (Fraction(a, n) - Fraction(b, m)) if n and m else None


def pp(x):
    return "NA" if x is None else f"{float(x):+.3f}"


def report(label, trials, days, score=hit, primary=False):
    diffs = {}
    for d in days:
        arms = groups([t for t in trials if t.date == d], score)
        diff = difference(arms)
        if diff is not None:
            diffs[d] = diff
        if primary:
            print(d, arms, pp(diff))
    total = groups(trials, score)
    balanced = groups([t for t in trials if t.date in diffs], score)
    print(label, total, "pooled", pp(difference(total)), "mixed", len(diffs),
          balanced, "date mean", pp(mean(diffs.values()) if diffs else None))
    if primary and diffs:
        values = list(diffs.values())
        tail = sum(sum(s*x for s, x in zip(signs, values)) >= sum(values)
                   for signs in product([-1, 1], repeat=len(values)))
        print("sign tail", f"{tail}/{2**len(values)}")
        if len(values) > 1:
            print("omit date", {d: pp((sum(values)-x)/(len(values)-1)) for d, x in diffs.items()})


def run(path, tags, digest, cases):
    days = list(tags.values())
    trials = select(*read(path, tags, digest))
    kept = disjoint(trials)
    paired = list(local_pairs(trials))
    hist = [t for t in trials if t.p]
    report("slow", trials, days, primary=True)
    report("shape", trials, days, lambda t: int(same_shape(t.a, t.c)))
    report("fast", trials, days, lambda t: slower(t.c, t.a))
    report("history subset", hist, days)
    report("prior", hist, days, lambda t: slower(t.p, t.a))
    report("adjusted", hist, days, lambda t: hit(t)-slower(t.p, t.a))
    report("disjoint", kept, days)
    report("wearer", [t for t in trials if t.a.role == 1], days)
    report("paired", [t for pair in paired for t in pair], days)
    if cases:
        mates = {t.a.line: u.a.line for pair in paired for t, u in (pair, pair[::-1])}
        print("date A B C brief slow fast P prior disjoint wearer paired_A")
        for t in trials:
            print(t.date, t.a.line, t.b.line, t.c.line, int(t.brief),
                  hit(t), slower(t.c, t.a), t.p.line if t.p else "-",
                  slower(t.p, t.a) if t.p else "-", int(t in kept),
                  int(t.a.role == 1), mates.get(t.a.line, "-"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s01", type=Path)
    parser.add_argument("s19a", type=Path)
    parser.add_argument("--cases", action="store_true")
    parser.add_argument("--audit", action="store_true", help="Check focal labels separately after scoring.")
    args = parser.parse_args()
    print("S01 development. Counts are (hits, total) brief then longer. Differences in pp.")
    run(args.s01, DEV, S01, args.cases)
    print("S19A separate date")
    run(args.s19a, EXTRA, S19A, args.cases)
    if args.audit:
        audit(args.s01, args.s19a)
