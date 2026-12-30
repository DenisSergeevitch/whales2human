"""Post hoc comparison with whale 4 in S785P Table III. No caller assignment."""

from collections import defaultdict
from datetime import date
from decimal import Decimal
from pathlib import Path
from statistics import median, median_high
import sys

DAYS = {date(2016, 5, 12), date(2016, 5, 13)}
REFERENCE = Decimal("3.31")  # SoundTrap envelope median, ms


def split(groups):
    files = defaultdict(list)
    for (_, day, kind, name), rows in groups.items():
        if day.year == 2016 and kind == "1st clicks":
            files[day, name.strip()].extend(values[0] for _, _, values in rows)  # F, phase
    # The pinned 2016 filenames sort by recording time within each day.
    may = [files[key] for key in sorted(files) if key[0] in DAYS]
    other = {key: values for key, values in files.items() if key[0] not in DAYS}
    return may, other


def pooled(may, numbers):
    return [x for i in numbers for x in may[i - 1]]


def close_files(other, tolerance, center=median):
    hits = {}
    for key, values in other.items():
        m = center(values)
        if abs(m - REFERENCE) <= tolerance:
            hits[key] = m
    return hits


def compare(groups):
    may, other = split(groups)
    print("May 12-13 files, other files, other dates", len(may), len(other), len({d for d, _ in other}))
    for numbers in [(3, 6, 7), (8, 12), (3, 7)]:
        values = pooled(may, numbers)
        print("files, counts, total, median ms", numbers, [len(may[i - 1]) for i in numbers],
              len(values), median(values))
    tolerance = abs(median(pooled(may, (3, 6, 7))) - REFERENCE)
    hits = close_files(other, tolerance)
    print("within", tolerance, "ms", len(hits), sorted((day.isoformat(), str(m)) for (day, _), m in hits.items()))
    limited = {k: [x for x in v if 2 <= x <= 6] for k, v in other.items()}
    for center in (median, median_high):
        print("2-6 ms, same tolerance", center.__name__, len(close_files(limited, tolerance, center)))


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import mark_spacing

    groups, _, _ = mark_spacing.read(Path(sys.argv[1]))
    compare(groups)
