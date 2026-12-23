"""Should a change by role A widen the first-gap interval for returning B?"""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import combinations
from math import fsum, log
from random import Random
from pathlib import Path
from statistics import fmean
from typing import NamedTuple

EARLY = "sw106a sw114b sw119a sw061b sw078a sw085a sw090a".split()
LATE = "sw091a sw097a sw100b sw103a sw115b sw133a sw134a".split()
END = {"sw061b": 26830, "sw078a": 35600, "sw085a": 34260,
       "sw106a": 30655, "sw114b": 23390, "sw119a": 33470}  # dive.py


class Mark(NamedTuple):
    line: int
    tag: str
    rec: str
    role: str
    focal: str
    start: Decimal
    gaps: tuple
    pulse: Decimal

    def gap(self):
        return self.gaps[0] if self.gaps else Decimal(0)


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != (
            "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"):
        raise ValueError("Check version of S19A")
    excerpts, copies, flags = defaultdict(list), defaultdict(list), set()
    with path.open(newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            gaps = tuple(1000*Decimal(r.get(f"ICI{j}") or 0) for j in range(1, int(r["nClicks"])))
            m = Mark(i, r["Tag"], r["REC"], r["Whale"], r["Focal"],
                     1000*Decimal(r["TsTo"]), gaps, Decimal(r["IPI1"] or 0))
            excerpts[m.tag, m.rec].append(m)
            if gaps and min(gaps) > 0:
                copies[m.tag[2:5], len(gaps)].append(m)
    for rows in copies.values():
        for x, y in combinations(rows, 2):
            if x.tag != y.tag and all(abs(a-b) <= 2 for a, b in zip(x.gaps, y.gaps)):
                flags.update((x.line, y.line))
    print("all, primary and other tag rows", i-1,
          sum(len(g) for (t, _), g in excerpts.items() if t in EARLY+LATE),
          sum(len(g) for (t, _), g in excerpts.items() if t not in EARLY+LATE))
    return excerpts, flags


class Case(NamedTuple):
    target: Mark
    lines: tuple
    block: tuple
    features: tuple
    change: float
    previous: float
    error: float
    checks: tuple


def separated(a, b, r):
    # Retrospective source screen. Missing IPIs include the 65535 sentinel.
    return (all(0 < m.pulse < 65535 for m in (a, b, r))
            and abs(a.pulse-b.pulse) > Decimal("0.10")
            and abs(r.pulse-b.pulse) < abs(r.pulse-a.pulse))


def select(seq, counts, flags):
    times = Counter(m.start for m in seq)
    used = set()
    for i, r in enumerate(seq):
        counts["starts"] += 1
        if r.start >= 1000*(END.get(r.tag, 10**9)-30):
            counts["release"] += 1
            continue
        history = [m for m in seq[:i] if r.start-m.start <= 30000]
        if times[r.start] > 1 or any(times[m.start] > 1 for m in history):
            counts["tied"] += 1
            continue
        own = [m for m in history if m.role == r.role]
        if len(own) < 2 or history[-1].role == r.role:
            counts["no B history or intervening A"] += 1
            continue
        other = [m for m in history if m.role == history[-1].role]
        if len(other) < 3:
            counts["short A history"] += 1
            continue
        bb, aa = own[-2:], other[-3:]
        if any(m.gap() < 15 or m.start+m.gap() > r.start-100 for m in bb+aa):
            counts["short or early"] += 1
            continue
        if r.gap() < 15:
            counts["unscored"] += 1
            continue
        b, a = bb[-1], aa[-1]
        u, v = abs(b.gap()-bb[0].gap()), abs(aa[1].gap()-aa[0].gap())
        x = abs(a.gap()-aa[1].gap())
        activity = sum(m.start >= r.start-10000 for m in history)
        features = tuple(map(log, (b.gap(), a.gap(), 5+u, 5+v,
                                   (r.start-b.start)/1000, (r.start-a.start)/1000, 1+activity)))
        lines = tuple(m.line for m in bb+aa+[r])
        binary = all(m.focal == "1.0" for m in bb+[r]) and all(m.focal == "0.0" for m in aa)
        disjoint = used.isdisjoint(lines)
        if disjoint:
            used.update(lines)
        # Post hoc. Check opening marks against calls already started in the window.
        arrivals = [a.start, a.start+a.gap(), r.start, r.start+r.gap()]
        isolated = abs(arrivals[2]-arrivals[1]) > 2
        for m in history:
            if m == a:
                continue
            t = m.start
            for index, dt in enumerate((Decimal(0), *m.gaps)):
                if index and dt <= 0:
                    break
                t += dt
                if min(abs(t-x) for x in arrivals) <= 2:
                    isolated = False
                    break
        t = arrivals[1]
        for dt in a.gaps[1:]:
            if dt <= 0:
                break
            t += dt
            if min(abs(t-x) for x in arrivals[2:]) <= 2:
                isolated = False
        audits = (binary, flags.isdisjoint(lines), disjoint, separated(a, b, r), isolated)
        yield Case(r, lines, (r.tag, r.rec, a.role, r.role), features,
                   float(x), float(v), float(abs(r.gap()-b.gap())), audits)


def width(c, pool):
    def key(z):
        return fsum(abs(a-b) for a, b in zip(c.features, z.features)), z.target.line
    near = sorted((z for z in pool if z.target.tag != c.target.tag), key=key)[:20]
    if len(near) != 20:
        raise ValueError("Insufficient reference cases")
    return sorted(z.error for z in near)[15]


def average(rows):
    return tuple(map(fmean, zip(*rows)))


def fmt(row):
    return " ".join(f"{x:.6f}" for x in row)


def report(label, values, dates=False):
    groups = defaultdict(list)
    for d, scores in values:
        groups[d].append(scores)
    daily = {d: average(g) for d, g in groups.items()}
    print(label, len(values), len(daily), fmt(average(daily.values())))
    if dates:
        for d in sorted(groups):
            print("date", d, len(groups[d]), fmt(daily[d]))
        gains = [x[0]-x[1] for x in daily.values()]
        omitted = [(fsum(gains)-g)/(len(gains)-1) for g in gains]
        print("gain and omission range", fmt((fmean(gains), min(omitted), max(omitted))))
        rng = Random(366)
        boot = sorted(fmean(rng.choices(gains, k=len(gains))) for _ in range(10000))
        print("post hoc date interval", fmt([boot[249], boot[9749]]))


def score(label, rows, pool, details):
    blocks, values = defaultdict(list), []
    for c in rows:
        blocks[c.block].append(c.change)
    print("recordings, movable", len({c.block[:2] for c in rows}),
          sum(len(b) for b in blocks.values() if len(b) > 1))
    for c in rows:
        w = width(c, pool)
        delta = (c.change-c.previous)/4
        new, rev = max(0, w+delta), max(0, w-delta)

        def loss(q):
            return max(.8*(c.error-q), .2*(q-c.error))

        rotated = fmean(loss(max(0, w+(x-c.previous)/4)) for x in blocks[c.block])
        scores = (loss(w), loss(new), loss(rev), rotated, w, new, int(c.error <= w), int(c.error <= new))
        values.append((c.target.tag, scores))
        if details:
            print("row", label, *c.lines, *map(int, c.checks[:3]),
                  fmt((c.change, c.previous, c.error, *scores)))
    report(label, values, True)
    print("wins ties losses", *(sum((s[1] > s[0])-(s[1] < s[0]) == k
                                     for _, s in values) for k in (-1, 0, 1)))
    for i, name in enumerate(("focal B only", "no duplicate flag", "disjoint rows",
                              "pulse screen", "no earlier-row coincidence")):
        report(name, [v for c, v in zip(rows, values) if c.checks[i]])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv", type=Path)
    p.add_argument("--rows", action="store_true")
    args = p.parse_args()
    excerpts, flags = load(args.csv)
    print("loss history new reverse shift, width history new, coverage history new")
    for label, tags in [("early", EARLY), ("later", LATE)]:
        counts, rows = Counter(), []
        for (tag, rec), group in sorted(excerpts.items()):
            if tag in tags:
                rows.extend(select(sorted(group, key=lambda m: m.start), counts, flags))
        print(label, dict(counts))
        if label == "early":
            pool = rows
        score(label, rows, pool, args.rows)


if __name__ == "__main__":
    main()
