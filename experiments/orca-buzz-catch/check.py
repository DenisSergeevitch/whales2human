#!/usr/bin/env python3
"""Recount matched-dive eligibility and scores with exact arithmetic."""

from collections import Counter, defaultdict
import csv
from decimal import Decimal, InvalidOperation
from fractions import Fraction
import hashlib
import io
from pathlib import Path
from statistics import mean
import sys


def measurement(value):
    try:
        return Decimal(value)
    except InvalidOperation:
        return Decimal("NaN")


def compare(chosen, other):
    if chosen > other:
        return 2
    return int(chosen == other)


def recount(path):
    raw = path.read_bytes()
    expected = "84435263cb27bfb2c5d4f239760b099e34a100b2306e462b6f330777a2a42333"
    if hashlib.sha256(raw).hexdigest() != expected:
        raise SystemExit("Unexpected input SHA-256")

    table = csv.reader(io.StringIO(raw.decode("utf-8-sig")))
    field = {name: position for position, name in enumerate(next(table))}
    dives = {}
    tag_codes = {}
    for row in table:
        tag = row[field["deployment"]]
        key = tag, int(row[field["divenum"]])
        if key in dives:
            raise ValueError("Duplicate dive")
        tag_codes[tag] = row[field["code"]]
        stats = tuple(measurement(row[field[name]]) for name in ("maxdep", "durwho", "NLmax"))
        flags = tuple(row[field[name]] for name in ("bzsounds", "sc", "kindet"))
        dives[key] = stats, flags

    eligible = defaultdict(list)
    excluded = Counter()
    for (tag, index), first in dives.items():
        second = dives.get((tag, index + 1))
        if second is None:
            continue
        (ad, at, an), (ab, asl, ac) = first
        (bd, bt, bn), (bb, bsl, bc) = second
        if (not all(x.is_finite() for x in (ad, at, an, bd, bt, bn))
                or min(ad, at, bd, bt) <= 0
                or not set((ab, asl, ac, bb, bsl, bc)) <= {"0", "1"}):
            excluded["invalid measurement or flag"] += 1
        elif 2 * max(ad, bd) > 3 * min(ad, bd):
            excluded["depth ratio"] += 1
        elif 2 * max(at, bt) > 3 * min(at, bt):
            excluded["duration ratio"] += 1
        elif abs(an - bn) > 3:
            excluded["noise difference"] += 1
        elif asl != bsl:
            excluded["slow-click mismatch"] += 1
        elif ac == bc:
            excluded["same catch mark"] += 1
        else:
            rankings = [compare(ab, bb), compare(bb, ab), compare(ad, bd),
                        compare(at, bt), compare(bn, an)]
            eligible[tag].append(tuple(value if ac == "1" else 2 - value for value in rankings))

    gap_count = len(dives) - len(tag_codes)
    gap_count -= sum((tag, index + 1) in dives for tag, index in dives)
    excluded["gap"] = gap_count
    date_groups = defaultdict(list)
    codes = {}
    for tag, pairs in eligible.items():
        date = tag[:-1]
        codes[date] = tag_codes[tag]
        date_groups[date].append([Fraction(sum(points), 2 * len(pairs)) for points in zip(*pairs)])
    week_groups = defaultdict(list)
    for date, scores in date_groups.items():
        week_groups[codes[date]].append([mean(column) for column in zip(*scores)])
    week_scores = [[mean(column) for column in zip(*rows)] for rows in week_groups.values()]

    for name in ("gap", "invalid measurement or flag", "depth ratio", "duration ratio",
                 "noise difference", "slow-click mismatch", "same catch mark"):
        print(f"Excluded {name}: {excluded[name]}")
    pairs = sum(map(len, eligible.values()))
    print(f"Scored {pairs} pairs on {len(eligible)} deployments, "
          f"{len(date_groups)} dates, {len(week_groups)} codes")
    if week_scores:
        totals = [mean(column) for column in zip(*week_scores)]
        columns = zip(*(pair for pairs in eligible.values() for pair in pairs))
        for label, exact, cases in zip(("buzz", "swapped", "deeper", "longer", "quieter"), totals, columns):
            counts = Counter(cases)
            print(f"{label}: {float(exact):.8f}; wins/ties/losses {counts[2]}/{counts[1]}/{counts[0]}")
        print(f"Actual minus swapped: {float(totals[0] - totals[1]):.8f}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: check.py path/to/foraging_data.csv")
    recount(Path(sys.argv[1]))
