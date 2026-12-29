"""One opportunity per B start interval. See plan.md. Standard library only."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from decimal import Decimal as D
from fractions import Fraction
from itertools import pairwise
from pathlib import Path
from statistics import mean, median

RELEASE = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
TAGS = dict(sw106a=(9925, 30598), sw114b=(0, 23339), sw119b=(0, 31572),
            sw061b=(0, 26738), sw078a=(0, 35538), sw085a=(0, 34153),
            sw090b=(0, 32423))


@dataclass(frozen=True)
class Call:
    line: int
    role: str
    marks: tuple

    @property
    def start(self):
        return self.marks[0]


def read(path, removed, counts):
    if hashlib.sha256(path.read_bytes()).hexdigest() != RELEASE:
        raise ValueError("Expected the pinned S19A CSV")
    groups = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for i, row in enumerate(csv.DictReader(stream), 2):
            tag = row["Tag"]
            if tag not in TAGS or i in removed:
                counts["outside"] += 1
                continue
            on, off = TAGS[tag]
            key = tag, row["REC"], row["Bout"]
            marks = [D(row["TsTo"])]
            if not all(key) or not row["Whale"] or not on <= marks[0] < off:
                counts["label or interval"] += 1
                continue
            for j in range(1, int(D(row["nClicks"]))):
                gap = D(row.get(f"ICI{j}") or "0")
                if gap <= 0:
                    counts["truncated"] += 1
                    break
                marks.append(marks[-1] + gap)
            groups[key].append(Call(i, row["Whale"], tuple(marks)))
    return groups


def fast(marks):
    gaps = [b - a for a, b in pairwise(marks[:9])]
    if len(gaps) < 8 or min(gaps) < D(".015") or max(gaps[:2]) > D(".230"):
        return False
    offset = 0
    if max(gaps[:2]) >= D(".1"):
        offset = 1 if gaps[0] >= gaps[1] else 2
    return D(".03") <= median(gaps[offset:offset+6]) <= D(".06")


def history(a, group):
    t = a.marks[8]
    past = sorted((b for b in group if b.role != a.role and b.start < t),
                  key=lambda b: (-b.start, b.line))
    if not past or t - past[0].start > 10:
        return "no recent B"
    last = past[0]
    if last.start >= a.start:
        return "started"
    prior = next((b for b in past if b.role == last.role and b.start < last.start), None)
    if prior is None or last.start - prior.start > 30:
        return "short history"
    if any(a.start <= m < t for b in past if b.role == last.role for m in b.marks):
        return "overlap"
    return prior.line, last.line


@dataclass(frozen=True)
class Case:
    tag: str
    a: Call
    prior: Call
    last: Call
    target: Call | None

    @property
    def expected(self):
        return 2*self.last.start - self.prior.start

    @property
    def ticks(self):
        return tuple(m for m in self.a.marks[8:] if m <= self.a.marks[8] + 10)


def alarms(c, k):
    ticks = c.ticks
    w = next((u for prev, u in zip(c.a.marks[7:], ticks) if u-prev >= D(".1")), None)
    clock = next((u for u in ticks if u >= c.expected-2), None)
    fitted = ticks[k-9] if k is not None and len(ticks) >= k-8 else None
    return w, ticks[0], fitted, clock


def select(path, removed=()):
    counts = Counter()
    cases = []
    for (tag, _, _), group in read(path, removed, counts).items():
        by_line = {b.line: b for b in group}
        seen = set()
        openings = [a for a in group if fast(a.marks)]
        counts["opening failed"] += len(group)-len(openings)
        for a in sorted(openings, key=lambda a: (a.marks[8], a.line)):
            t = a.marks[8]
            if t + 10 >= TAGS[tag][1]:
                counts["off"] += 1
                continue
            h = history(a, group)
            prefix = [replace(b, marks=tuple(m for m in b.marks if m < t))
                      for b in group if b.start < t]
            cut = replace(a, marks=a.marks[:9])
            assert fast(cut.marks) and history(cut, prefix) == h
            if isinstance(h, str):
                counts[h] += 1
                continue
            prior, last = map(by_line.get, h)
            assert history(cut, prefix+[Call(-1, last.role, (t,))]) == h
            key = last.role, last.start
            if key in seen:
                counts["repeat"] += 1
                continue
            seen.add(key)
            target = min((b for b in group if b.role == last.role and t <= b.start <= t+10),
                         key=lambda b: (b.start, b.line), default=None)
            case = Case(tag, a, prior, last, target)
            if target is None:
                counts["unknown W" if alarms(case, 9)[0] else "unknown no W"] += 1
                continue
            cases.append(case)
    print("exclusions and diagnostics", dict(counts))
    print("scored", len(cases), "unique target lines", len({c.target.line for c in cases}))
    return cases


def result(u, start, delay=0):
    if u is None:
        return "none"
    if start <= u+delay:
        return "late"
    return "hit" if start <= u+delay+2 else "early"


def fit(days, held):
    def score(k):
        return mean(Fraction(sum(result(alarms(c, k)[2], c.target.start) == "hit"
                                 for c in cases), len(cases))
                    for day, cases in days.items() if day != held)
    return max(range(9, 42), key=score)


def compare(cases, label, delay=0, control=False, detail=False):
    days = {day: [c for c in cases if c.tag == day] for day in TAGS}
    days = {d: cs for d, cs in days.items() if cs}
    print(label, "W01 nine fitted clock ceiling")
    rates = []
    tails = Counter()
    for day, calls in days.items():
        k = fit(days, day) if len(days) > 1 else None
        sums = Counter()
        for c in calls:
            start = c.expected if control else c.target.start
            choices = alarms(c, k)
            outcomes = [result(u, start, delay) for u in choices]
            if k is None:
                outcomes[2] = "NA"
            possible = any(result(u, start, delay) == "hit" for u in c.ticks)
            for i, hit in enumerate([x == "hit" for x in outcomes]+[possible]):
                sums[i] += hit
            if detail:
                for n, u in enumerate(c.ticks, 9):
                    cut = replace(c, a=replace(c.a, marks=c.a.marks[:n]), target=None)
                    assert alarms(cut, k) == tuple(
                        x if x is not None and x <= u else None for x in choices)
                w = choices[0]
                left = None if w is None else len(c.a.marks)-1-c.a.marks.index(w)
                tail = "absent" if left is None else ("0" if left == 0 else "1-2" if left <= 2 else "3+")
                tails[tail, outcomes[0]] += 1
                print("lines A prior last B", c.a.line, c.prior.line, c.last.line,
                      c.target.line, "left", left, *outcomes, int(possible))
        print(day, "k", k, "n", len(calls),
              *("NA" if k is None and i == 2 else sums[i] for i in range(5)))
        rates.append([Fraction(sums[i], len(calls)) for i in range(5)])
    if detail:
        print("remaining / result", dict(tails))
    if rates:
        print("mean", *("NA" if len(days) == 1 and i == 2 else f"{float(mean(col)):.6f}"
                        for i, col in enumerate(zip(*rates))))


def clean(cases):
    pairs = Path(__file__).resolve().parents[2] / "tools/coda-pairs.csv"
    if hashlib.sha256(pairs.read_bytes()).hexdigest() != (
            "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"):
        raise ValueError("Check the T-3074 list against the study revision")
    with pairs.open() as f:
        linked = {int(r[key]) for r in csv.DictReader(f) if r["table"] == "S19A"
                  for key in ("line", "other_line")}
    for c in cases:
        bs = (c.prior, c.last, c.target)
        if any(b.line in linked or any(v-u < D(".015") for u, v in pairwise(b.marks))
               for b in (c.a, *bs)):
            continue
        if not any(abs(m-n) <= D(".001") for b in bs for n in b.marks for m in c.a.marks):
            yield c


if __name__ == "__main__":
    path = Path(sys.argv[1])
    cases = select(path)
    compare(cases, "primary", detail=True)
    compare(cases, "delay", delay=D(".1"))
    compare(cases, "repeat", control=True)
    for tag in sorted({c.tag for c in cases}):
        compare([c for c in cases if c.tag != tag], "without "+tag)
    compare(select(path, (52, 129)), "without 52 and 129")
    strict = list(clean(cases))
    compare(strict, "stress")

    # Post-score diagnostics. Never use row length or duration to issue a warning.
    groups = read(path, (), Counter())
    keys = {b.line: key for key, group in groups.items() for b in group}
    print("bouts", len({keys[c.a.line] for c in cases}),
          "A marks", sum(len(c.a.marks) for c in cases),
          "decision marks", sum(len(c.ticks) for c in cases))
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = dict(enumerate(csv.DictReader(stream), 2))
    incomplete = set()
    for c in cases:
        for b in (c.a, c.prior, c.last, c.target):
            if len(b.marks) < D(rows[b.line]["nClicks"]):
                incomplete.add(c.a.line)
                print("incomplete", b.line, len(b.marks), rows[b.line]["nClicks"])
        print("A", c.a.line, "seconds to B from nine", c.target.start-c.ticks[0],
              "from last available", c.target.start-c.ticks[-1], "stress", c in strict)
    compare([c for c in cases if c.a.line not in incomplete], "complete rows only")
