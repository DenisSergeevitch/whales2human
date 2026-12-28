"""Pack only exposed focal triples, independently of any control assignment."""
import csv
import hashlib
import sys
from bisect import bisect_left
from collections import defaultdict, namedtuple
from itertools import accumulate
from pathlib import Path

Call = namedtuple("Call", "start line role kind gaps clicks")
EXCLUDE = {"2014-04-16", "2015-04-01", "2016-05-12"}
SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


def micros(value):
    return round(float(value) * 1_000_000)


def parse(line, row):
    role = float(row["Whale"])
    if not role.is_integer() or role <= 0 or float(row["Focal"]) != int(role == 1):
        raise ValueError
    start = micros(row["TsTo"])
    n = int(row["nClicks"])
    gaps = tuple(micros(row[f"ICI{i}"]) for i in range(1, n))
    if n < 1 or any(g <= 0 for g in gaps):
        raise ValueError
    return Call(start, line, role, row["decision_tree_coda_type"].strip(),
                gaps, tuple(accumulate(gaps, initial=start)))


def pack(calls):
    focal = [x for x in sorted(calls) if x.role == 1]
    others = [x for x in calls if x.role != 1]
    marks = sorted(t for x in others for t in x.clicks)

    def collision(t):
        j = bisect_left(marks, t - 2000)
        return j < len(marks) and marks[j] <= t + 2000

    exposed = selected = free = 0
    for i, (a, b, c) in enumerate(zip(focal, focal[1:], focal[2:])):
        if not b.kind or b.kind.lower() == "nan" or not a.kind == b.kind == c.kind:
            continue
        if not len(a.clicks) == len(b.clicks) == len(c.clicks) >= 4:
            continue
        if not all(0 < y.start - x.clicks[-1] <= 10_000_000 for x, y in ((a, b), (b, c))):
            continue
        if any(collision(t) for x in (a, b, c) for t in x.clicks):
            continue
        entries = [x for x in others if b.start < x.start < b.clicks[-1]]
        if len(entries) != 1 or entries[0].start <= b.clicks[2]:
            continue
        e = entries[0]
        if len(e.clicks) >= 4 and all(abs(e.gaps[k] - b.gaps[k]) <= 2000 for k in range(3)):
            continue
        exposed += 1
        if i >= free:
            selected += 1
            free = i + 3
    return exposed, selected


def main(source):
    if hashlib.sha256(source.read_bytes()).hexdigest() != SHA:
        raise ValueError("Unexpected S19A version")
    roster = {}
    with (Path(__file__).resolve().parents[2] / "tools/encounters.csv").open() as f:
        for row in csv.DictReader(f):
            tags = [v.replace("S19A:", "sw") for v in row["views"].split() if v.startswith("S19A:")]
            if tags and row["date"] not in EXCLUDE:
                roster[min(tags)] = row["date"]
    records = defaultdict(lambda: defaultdict(list))
    with source.open() as f:
        for line, row in enumerate(csv.DictReader(f), 2):
            if row["Tag"] in roster:
                records[row["Tag"]][row["REC"].strip()].append((line, row))
    print("date tag records discarded exposed packed")
    total = available = dates = 0
    for tag in sorted(roster, key=roster.get):
        bad = count = packed = 0
        for rec, rows in records[tag].items():
            try:
                if not rec:
                    raise ValueError
                calls = [parse(*r) for r in rows]
            except (ValueError, OverflowError, KeyError):
                bad += 1
                continue
            n, m = pack(calls)
            count += n
            packed += m
        print(roster[tag], tag, len(records[tag]), bad, count, packed)
        total += count
        available += packed
        dates += bool(packed)
    print(f"exposed={total} packed={available} dates_with_exposure={dates}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
