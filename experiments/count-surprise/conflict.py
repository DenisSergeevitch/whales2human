"""Paired repeat rankings on the T-1741 S01 dates. See conflict-plan.md."""

import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from itertools import accumulate, combinations
from pathlib import Path
from statistics import mean
from typing import NamedTuple

SEC = 10_000_000
STOP = {"106a": 30625, "114b": 23360, "119a": 33440, "061b": 26800, "078a": 35570, "085a": 34230}
PANELS = ("106a 114b 119a 061b 078a 085a 090a", "091a 097a 100b 115b 134a")


class Call(NamedTuple):
    line: int
    rec: str
    role: int
    marks: tuple

    @property
    def start(self):
        return self.marks[0]

    @property
    def gaps(self):
        return tuple(b - a for a, b in zip(self.marks, self.marks[1:]))


def read(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Digest mismatch: {path.name}")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream)


def inputs(path):
    tags = defaultdict(list)
    calls = {}
    keep = {tag[:3] for panel in PANELS for tag in panel.split()}
    for line, row in enumerate(
        read(path, "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"), 2
    ):
        tag = row["REC"][2:6]
        if tag[:3] not in keep:
            continue
        fields = ["TsTo"] + [f"ICI{i}" for i in range(1, int(row["nClicks"]))]
        marks = tuple(accumulate(round(Decimal(row[k]) * SEC) for k in fields))
        call = Call(line, row["REC"], int(row["Whale"]), marks)
        if any(g <= 0 for g in call.gaps):
            raise ValueError(line)
        calls[line] = call
        tags[tag].append(call)
    disputed = set()
    links = Path(__file__).resolve().parents[2] / "tools/coda-pairs.csv"
    for row in read(links, "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"):
        if row["table"] == "dialogues":
            i, j = int(row["line"]), int(row["other_line"])
            if i in calls and j in calls and calls[i].role == calls[j].role == 1:
                disputed.update((i, j))
    for tag, rows in tags.items():
        print(
            "view",
            tag,
            len(rows),
            sum(len(c.marks) for c in rows),
            min(c.start for c in rows) / SEC,
            max(c.marks[-1] for c in rows) / SEC,
        )
        for other, siblings in tags.items():
            if tag >= other or tag[:3] != other[:3]:
                continue
            for b in rows:
                if b.role == 1 and b.gaps:
                    for c in siblings:
                        if (
                            c.role == 1
                            and len(b.marks) == len(c.marks)
                            and all(abs(g - h) <= SEC // 500 for g, h in zip(b.gaps, c.gaps))
                        ):
                            disputed.update((b.line, c.line))
    return tags, disputed


def mismatch(a, b):
    return Fraction(max(a, b), min(a, b))


def issue(rows, i):
    a = rows[i]
    t = a.marks[1]
    if not i or rows[i - 1].role != 1 or a.start - rows[i - 1].start > 30 * SEC:
        return "prior"
    b = rows[i - 1]
    if sum(c.start == b.start for c in rows) != 1:
        return "prior"
    if not b.gaps or b.marks[1] > t or any(a.start <= u <= t for u in b.marks):
        return "active/short"
    if any(a.start - SEC // 500 <= u <= t for c in rows if c != a for u in c.marks):
        return "busy"
    n = sum(u <= t for u in b.marks)
    counts = {
        c.line: sum(u <= t for u in c.marks)
        for c in rows[:i]
        if c.role == 1 and c.start >= a.start - 30 * SEC
    }
    return n, mismatch(a.gaps[0], b.gaps[0]), counts


class Case(NamedTuple):
    b: Call
    a: Call
    y: Call
    n: int
    m: Fraction
    counts: dict
    strict: bool

    @property
    def f(self):
        return Fraction(list(self.counts.values()).count(self.n), len(self.counts))

    @property
    def repeat(self):
        return len(self.y.marks) == self.n

    @property
    def lines(self):
        return self.b.line, self.a.line, self.y.line


def select(rows, stop, disputed, flow):
    starts = Counter(c.start for c in rows)
    for i, a in enumerate(rows):
        if a.role != 2:
            continue
        if not a.gaps or starts[a.start] != 1 or a.marks[1] >= stop:
            flow["cue"] += 1
            continue
        t = a.marks[1]
        forecast = issue(rows, i)
        prefix = [
            c._replace(marks=tuple(u for u in c.marks if u <= t)) for c in rows if c.start <= t
        ]
        assert issue(prefix, i) == forecast
        if isinstance(forecast, str):
            flow[forecast] += 1
            continue
        n, m, counts = forecast
        b = rows[i - 1]
        y = rows[i + 1] if i + 1 < len(rows) else None
        if y is None:
            reason = "missing"
        elif starts[y.start] != 1 or y.role != 1:
            reason = "other"
        elif y.start - t < SEC // 10:
            reason = "early"
        elif y.start - t > 5 * SEC:
            reason = "late"
        elif y.marks[-1] >= stop:
            reason = "stop"
        elif b.marks[-1] > t:
            reason = "resumed"
        elif {b.line, y.line} & disputed:
            reason = "credit"
        else:
            reason = "scored"
            strict = (
                not disputed.intersection(counts)
                and y.start > a.marks[-1]
                and all(
                    c.line not in (52, 129) and all(g >= 150000 for g in c.gaps)
                    for c in rows
                    if c.line in counts or c in (a, y)
                )
            )
            case = Case(b, a, y, n, m, counts, strict)
            print("case", a.rec, case.lines, n, m, case.f, int(case.repeat), int(strict))
            yield case
        flow[reason] += 1


def order(a, b):
    return int(a > b) - int(a < b)


def compare(cases, label):
    flow = Counter()
    wins = []
    for x, z in combinations(cases, 2):
        if x.n != z.n or x.a.rec != z.a.rec:
            continue
        dm, df = order(x.m, z.m), order(x.f, z.f)
        if dm * df != -1:
            flow["agree" if dm * df else "tie"] += 1
            continue
        status = "outside"
        if set(x.lines).intersection(z.lines):
            status = "shared"
        elif x.y.line in z.counts:
            unit = Fraction(1, len(z.counts))
            low = z.f - unit * (z.counts[x.y.line] == z.n)
            status = "stable" if all(order(x.f, v) == df for v in (low, low + unit)) else "fragile"
        flow[status] += 1
        truth = order(x.repeat, z.repeat)
        if not truth:
            continue
        swap = order(mismatch(z.a.gaps[0], x.b.gaps[0]), mismatch(x.a.gaps[0], z.b.gaps[0]))
        win = int(dm == truth)
        flow["M" if win else "F"] += 1
        print("contrast", label, x.a.rec, x.y.line, z.y.line, status, win, dm * swap)
        if status in ("outside", "stable"):
            wins.append((x.y.line, z.y.line, win, (1 + swap * truth) / 2))
            flow["reversed"] += int(dm * swap < 0)
            flow[status + " wins"] += win
            flow[status + " trials"] += 1
    print(label, dict(flow), len(wins), sum(w[2] for w in wins), sum(w[3] for w in wins))
    return wins


def summarize(days):
    def score(index=2, omit=None):
        means = [
            mean(w[index] for w in rows if omit not in w[:2])
            for tag, rows in days.items()
            if tag != omit and any(omit not in w[:2] for w in rows)
        ]
        return mean(means) if means else None

    print("M vs swap", score(), score(3))
    for key in [list(days), sorted({i for rows in days.values() for w in rows for i in w[:2]})]:
        print("omissions", {k: score(omit=k) for k in key})


def main(path):
    tags, disputed = inputs(path)
    for panel in PANELS:
        primary, strict = {}, {}
        for tag in panel.split():
            flow = Counter()
            records = defaultdict(list)
            for c in tags[tag]:
                records[c.rec].append(c)
            cases = [
                case
                for seq in records.values()
                for case in select(
                    sorted(seq, key=lambda c: (c.start, c.line)),
                    STOP.get(tag, float("inf")) * SEC,
                    disputed,
                    flow,
                )
            ]
            print("flow", tag, len(records), dict(flow), sum(c.repeat for c in cases))
            primary[tag] = compare(cases, tag)
            clean = [c for c in cases if c.strict]
            print("strict", tag, len(clean))
            strict[tag] = compare(clean, tag + " strict")
        summarize(primary)
        summarize(strict)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
