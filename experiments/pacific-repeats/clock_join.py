"""T-4409. Independent S02/S7 join and replay of #4403. Print aggregates only."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from csv import DictReader
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal as D
from fractions import Fraction as Q
from hashlib import sha256
from itertools import groupby, pairwise
from pathlib import Path
import re
from statistics import mean

import openpyxl


S02 = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
S7 = "c60e9712dd09a44ac912d4591f672cabc3ffea0241392fcb053ae20cfc16114e"


@dataclass(frozen=True)
class Mark:
    pos: int
    day: str
    year: int
    n: int
    gaps: tuple
    kind: str

    @property
    def duration(self):
        return sum(self.gaps[:self.n-1], D(0))


@dataclass(frozen=True)
class Entry:
    second: int
    n: int
    mark: Mark | None

    def valid(self, day):
        x = self.mark
        return (x is not None and x.day == day and x.year == int(day[:4])
                and self.n == x.n and 2 <= x.n <= len(x.gaps)+1
                and all(v >= D(".015") for v in x.gaps[:x.n-1]))


def integer(x):
    value = D(str(x))
    if value != int(value):
        raise ValueError("Nonintegral field")
    return int(value)


def intervals(row, size):
    return tuple(D(str(row[f"ICI{k}"] or 0)) for k in range(1, size+1))


def first_table(path, audit):
    marks, totals = defaultdict(list), Counter()
    with path.open(encoding="utf-8-sig", newline="") as src:
        for i, row in enumerate(DictReader(src)):
            day, year = row["date"], integer(row["year"])
            totals[day] += 1
            if not re.fullmatch(r"\d{4}-\d\d-\d\d", day):
                audit["incomplete_S02_date"] += 1
            elif int(day[:4]) != year:
                audit["inconsistent_S02_year"] += 1
            key = row["coda_number"].strip()
            if not re.fullmatch(r"\d+(?:\.0+)?", key):
                audit["prefixed_S02"] += 1
                continue
            kind = row["coda_type"].strip()
            marks[integer(key)].append(Mark(i, day, year, integer(row["nclicks"]),
                                            intervals(row, 30), "" if kind == "#N/A" else kind))
    audit["S02"] = sum(totals.values())
    return marks, totals


def read_book(path):
    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    try:
        table = book.active.values
        headers = [str(x).strip() for x in next(table)]
        for row in table:
            data = dict(zip(headers, row, strict=True))
            time = data["FullDateTime"]
            if isinstance(time, str):
                time = datetime.strptime(time, "%m/%d/%Y %H:%M:%S")
            assert isinstance(time, datetime) and time.microsecond == 0
            yield time, integer(data["CodaNum"]), integer(data["NumClicks"]), intervals(data, 11)
    finally:
        book.close()


def match_kind(mark, gaps):
    errors = [abs(a-b) for a, b in zip(gaps, mark.gaps)]
    if max(errors) <= D(".0015"):
        return "direct"
    if all(abs(a-2*b) <= D(".0055") for a, b in zip(gaps, mark.gaps)):
        return "doubled"
    return None


def attach(marks, book, audit):
    calendar, doubled = defaultdict(list), set()
    seen, keys = set(), set()
    for time, key, n, gaps in read_book(book):
        day = time.date().isoformat()
        sec = (time.hour*60 + time.minute)*60 + time.second
        audit["S7"] += 1
        good = [(x, k) for x in marks.get(key, ()) if (k := match_kind(x, gaps))]
        x = None
        if good:
            (x, k), = good
            assert x.pos not in seen and key not in keys
            seen.add(x.pos)
            keys.add(key)
            audit[k] += 1
            audit["different_dates"] += x.day != day
            audit["different_counts"] += x.n != n
            if k == "doubled":
                doubled.add(day)
        else:
            audit["unmatched_S7"] += 1
        calendar[day].append(Entry(sec, n, x))
    audit["doubled_days"] = len(doubled)
    audit["matched"] = len(seen)
    return {d: sorted(v, key=lambda a: (a.second, a.mark.pos if a.mark else -1))
            for d, v in calendar.items() if d not in doubled and int(d[:4]) < 2013}


def reduce_marks(rows, binary=False):
    kept = []
    for e in rows:
        x = e.mark
        duplicate = False
        if x.n >= 4:
            for prior in reversed(kept[-30:]):
                if e.second-prior.second > 2:
                    break
                y = prior.mark
                if x.n != y.n:
                    continue
                close = all(abs(a-b) <= D(".001") for a, b in zip(x.gaps, y.gaps))
                if binary:
                    close = all(abs(float(a)-float(b)) <= .001 for a, b in zip(x.gaps, y.gaps))
                if close:
                    duplicate = True
                    break
        if not duplicate:
            kept.append(e)
    return kept


def compare(session):
    marks = Counter(x.mark.kind for x in session if x.mark.kind)
    total = sum(marks.values())
    if total < 2:
        return
    ref = Q(sum(k*(k-1) for k in marks.values()), total*(total-1))
    by_stamp = [(s, Counter(x.mark.kind for x in rows if x.mark.kind))
                for s, rows in groupby(session, lambda e: e.second)]
    for (a, left), (b, right) in pairwise(by_stamp):
        if b-a <= 10 and left and right:
            hit = sum(left[k]*right[k] for k in left)
            yield Q(hit, left.total()*right.total()), ref


def replay(days, binary=False):
    print("Gap comparison", "binary64" if binary else "decimal")
    matched = removed = steps = 0
    values = []
    for day, rows in sorted(days.items()):
        selected = [e for e in rows if e.mark and e.mark.day == day]
        matched += len(selected)
        kept = reduce_marks(selected, binary)
        removed += len(selected)-len(kept)
        out, section = [], []
        for e in kept:
            if section and e.second-section[-1].second > 300:
                out.extend(compare(section))
                section = []
            section.append(e)
        out.extend(compare(section))
        if len(out) >= 20:
            steps += len(out)
            values.append(tuple(mean(column) for column in zip(*out)))
    obs, ref = [mean(column) for column in zip(*values)]
    print("Eligible before thinning, removed", matched, removed)
    print("Replay days and steps", len(values), steps)
    print("Agreement, session expectation, excess", *(f"{float(x):.6f}" for x in (obs, ref, obs-ref)))
    print("Positive days", sum(x > y for x, y in values))
    assert (len(values), steps) == (58, 7401 if binary else 7400)
    assert (round(float(obs), 3), round(float(ref), 3)) == (.283, .180)


def load():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    parser = ArgumentParser()
    parser.add_argument("s02", type=Path)
    parser.add_argument("s7", type=Path)
    args = parser.parse_args()
    for path, digest in [(args.s02, S02), (args.s7, S7)]:
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError("Input hash mismatch")
    tally = Counter()
    marks, total = first_table(args.s02, tally)
    dates = attach(marks, args.s7, tally)
    print("Join", *(f"{k}={v}" for k, v in sorted(tally.items())))
    assert tally["matched"] == 16219
    return dates, total


if __name__ == "__main__":
    days, _ = load()
    replay(days)
    replay(days, binary=True)
