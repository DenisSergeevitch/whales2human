"""Compare entire anonymous pairs to a separate reading of the pressure windows."""

from collections import Counter
from decimal import Decimal
from functools import lru_cache
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from audit import reparse
from check_audio import block, independent
from recount import TABLE, parse, supported
from study import load


def check(parent, nav, audio):
    # Compare multisets, not a join on a published rank, timestamp or instrument.
    with TABLE.open(encoding="ascii", newline="") as stream:
        table = parse(stream)
    published = Counter()
    for day, arm, entries in table.values():
        marks = []
        for mark in range(1, 9):
            marks.append(tuple(tuple(map(str, entries[mark, d])) for d in (-137, 0, 137)))
        published[day, arm, tuple(sorted(marks))] += 1

    @lru_cache(maxsize=None)
    def reread(file, sensor, centre):
        readings = []
        for offset in (-13700, 0, 13700):
            flags, level, corr = independent(block(audio, file, sensor, centre + offset))
            values = [*level[1:], corr[1, 2], corr[1, 3], corr[2, 3]]
            strings = tuple(f"{value:.5f}" for value in values)
            if supported(tuple(map(Decimal, strings))) != flags["sides"]:
                raise ValueError("Change in an individual decision")
            readings.append(strings)
        return tuple(readings)

    measured = Counter()
    rows = load(parent, nav)
    dates = sorted({r.day for r in rows})
    for row, item in zip(rows, reparse(HERE.parents[1], nav), strict=True):
        if not row.strict:
            continue
        group, keys, _, _, stamps = item
        if row.group != group or keys != row.keys or row.day != group[0][2]:
            raise ValueError("Source grouping mismatch")
        name, segment = group[0][3:5]
        marks = []
        for pulse in stamps:
            for sensor, stamp in zip("ABCD", pulse, strict=True):
                centre = int(segment) * 100000 + round(stamp / 10) + 25
                marks.append(reread(name, sensor, centre))
        day = f"D{dates.index(row.day) + 1}"
        arm = "original" if row.parent else "other"
        measured[day, arm, tuple(sorted(marks))] += 1
    if measured != published:
        raise ValueError("Measured and published pairs differ in values or multiplicity")
    print(
        "Independent pressure check:",
        len(rows),
        "candidates,",
        len(table),
        "complete sets of measurements",
    )
    print(
        "Mark occurrences",
        len(table) * 8,
        "distinct centres",
        reread.cache_info().currsize,
        "matched values",
        len(table) * 8 * 3 * 6,
    )


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 4:
        raise SystemExit("check_sides.py PARENT NAVIGATION AUDIO")
    check(*map(Path, sys.argv[1:]))
