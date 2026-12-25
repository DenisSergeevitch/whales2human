"""Compare W04 with the shortest third gaps at equal alarm counts."""
import argparse
import csv
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
from typing import NamedTuple

SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
TAGS = "sw106a sw114b sw119b sw061b sw078a sw085a sw090a".split()


class Call(NamedTuple):
    line: int
    third: Decimal
    sharp: bool
    seven: bool


def screen(path):
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected the S01 dialogue CSV")
    records = defaultdict(list)
    with path.open(newline="", encoding="utf-8") as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            rec = row["REC"]
            if rec[:6] not in TAGS:
                continue
            n = int(row["nClicks"])
            gaps = [1000 * Decimal(row[f"ICI{i}"]) for i in range(1, n)]
            if any(g <= 0 for g in gaps):
                raise ValueError(f"Nonpositive interval on line {line}")
            times = list(accumulate(gaps, initial=1000 * Decimal(row["TsTo"])))
            records[rec].append((line, row["Whale"], gaps, times))

    counts = Counter()
    groups = defaultdict(list)
    for rec, rows in records.items():
        marks = sorted((t, line) for line, _, _, times in rows for t in times)
        clock = [t for t, _ in marks]
        for line, role, gaps, times in rows:
            counts["rows"] += 1
            if not role or len(times) < 4:
                counts["incomplete"] += 1
                continue
            a, b, c = gaps[:3]
            if min(a, b) < 220 or not 15 <= c < 160:
                counts["outside"] += 1
                continue
            if any(other != line for t in times[:4]
                   for _, other in marks[bisect_left(clock, t - 2):
                                         bisect_right(clock, min(times[3], t + 2))]):
                counts["conflict"] += 1
                continue
            groups[rec, role].append(Call(line, c, 6 * c < a + b, len(times) >= 7))
    print(dict(counts))
    return groups


def score(calls, details):
    sharp = {x for x in calls if x.sharp}
    k = len(sharp)
    short = set(sorted(calls, key=lambda x: (x.third, x.line))[:k])
    if details:
        for x in calls:
            if x.sharp != x.seven or (x in short) != x.seven:
                print("line", x.line, "sharp short seven", int(x.sharp),
                      int(x in short), int(x.seven))

    def hits(rows):
        return sum(x.seven for x in rows)

    def tied(sign):
        return hits(sorted(calls, key=lambda x: (x.third, sign * x.seven))[:k])

    # Across all shifts each seven sees each alarm exactly once.
    return Counter(n=len(calls), seven=hits(calls), alarms=k, sharp=hits(sharp),
                   short=hits(short), low=tied(1), high=tied(-1),
                   swaps=len(sharp - short), shift=Fraction(k * hits(calls), len(calls)))


def report(label, s):
    print(label, *(s[key] for key in "n seven alarms sharp short low high swaps".split()),
          f"{float(s['shift']):.4f}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    groups = screen(args.csv)
    print("groups", len(groups))
    print("tag n seven alarms sharp short low high swaps shift")
    total, pooled = Counter(), Counter()
    days = {}
    for tag in TAGS:
        day = days[tag] = Counter()
        calls = []
        for (rec, _), group in groups.items():
            if rec.startswith(tag):
                day.update(score(group, args.details))
                calls.extend(group)
        report(tag, day)
        total.update(day)
        if calls:
            pooled.update(score(calls, False))
    report("total", total)
    report("date-only", pooled)
    for tag, day in days.items():
        rest = total - day
        print("omit", tag, f"{rest['sharp'] - rest['short']}/{rest['alarms']}")


if __name__ == "__main__":
    main()
