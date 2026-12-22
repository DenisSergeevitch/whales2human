"""Independently reconstruct W01 continuation decisions from Decimal intervals."""
import argparse
import csv
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from pathlib import Path


S02_DIGEST = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
HUNDRED_MS = Decimal(".100")
ERROR_NAMES = ("return_error", "relaxed_error", "carry_error")


def reconstruct(columns, data):
    day, year = data[columns.index("date")], data[columns.index("year")]
    try:
        parsed = datetime.strptime(day, "%Y-%m-%d").date()
        if parsed.isoformat() != day or parsed.year != int(year):
            return "uncertain date", None
    except ValueError:
        return "uncertain date", None

    intervals = [Decimal(value or "0") for col, value in zip(columns, data) if col.startswith("ICI")]
    occupied = [i for i, gap in enumerate(intervals) if gap != 0]
    intervals = intervals[:occupied[-1]+1] if occupied else []
    if len(intervals) < 8:
        return "short", None
    if min(intervals) <= 0:
        raise ValueError("nonpositive gap inside Pacific call")

    first, second = intervals[:2]
    if min(intervals[:8]) < Decimal(".01499999") or max(first, second) > Decimal(".2300001"):
        return "ineligible opening", None
    scr = 0
    if max(first, second) >= Decimal(".0999999999"):
        scr = 2 if second > first else 1
    lower, upper = sorted(intervals[scr:scr+6])[2:4]
    if not Decimal(".060") <= lower + upper <= Decimal(".120"):
        return "ineligible opening", None

    crosses = [i for i, gap in enumerate(intervals[7:], 7) if gap >= HUNDRED_MS]
    if not crosses:
        return "no crossing", None
    at = crosses[0]
    remaining = len(intervals[at+1:])
    if remaining == 0:
        return "no marked continuation", None
    prior = sorted(intervals[at-3:at])[1]
    old_log, long_log, next_log = [gap.ln() for gap in (prior, intervals[at], intervals[at+1])]
    return "scored", (remaining, prior < HUNDRED_MS, (
        abs(next_log - old_log), abs(next_log - (old_log + long_log) / 2), abs(next_log - long_log),
    ))


def check(input_path, details_path):
    assert sha256(input_path.read_bytes()).hexdigest() == S02_DIGEST, "S02 bytes differ"
    counts = Counter()
    groups = defaultdict(list)
    with input_path.open(encoding="utf-8-sig", newline="") as s02, details_path.open(
        encoding="utf-8", newline=""
    ) as details:
        raw = csv.reader(s02)
        cols = next(raw)
        expected = csv.DictReader(details)
        for rownum, (record, previous) in enumerate(zip(raw, expected, strict=True), 2):
            status, score = reconstruct(cols, record)
            assert int(previous["row"]) == rownum, rownum
            assert previous["date"] == record[cols.index("date")], rownum
            assert previous["status"] == status, (rownum, status, previous["status"])
            counts[status] += 1
            if score is None:
                continue
            remaining, below, errors = score
            assert remaining == int(previous["remaining"]), rownum
            assert below == bool(int(previous["earlier_below_100ms"])), rownum
            for name, value in zip(ERROR_NAMES, errors):
                assert abs(value - Decimal(previous[name])) < Decimal("1e-12"), (rownum, name)
            groups[previous["date"]].append(Fraction(errors[1] - errors[0]))
    if groups:
        mean_gain = sum(sum(gains) / len(gains) for gains in groups.values()) / len(groups)
        print(f"Independent date-weighted gain: {float(mean_gain):+.9f}")
    print(f"All {sum(counts.values())} row decisions and {counts['scored']} errors per model agree.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("details", type=Path)
    args = parser.parse_args()
    check(args.input, args.details)
