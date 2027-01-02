"""Rebuild the anonymous table from the frozen S09 marks and checked pressure data."""

from functools import lru_cache
import csv
import json
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from acoustic import LINKS, features, slice4
from outside_data import requested
from recount import DAYS, HEADER, SHIFTS
from slices import RATE, centres, digest
from study import load


def rounded(values, thresholds):
    """Refuse a rounding change even if it would not affect a complete pair."""
    out = []
    for value in values:
        val = float(value)
        if not math.isfinite(val):
            raise ValueError("Nonfinite measurement")
        text = f"{val:.5f}"
        if any((float(text) >= t) != (val >= t) for t in thresholds):
            raise ValueError("Published precision would change a threshold decision")
        out.append(text)
    return tuple(out)


def measurements(raw):
    level, rho = features(raw)
    if LINKS[:3] != ((1, 2), (1, 3), (2, 3)) or len(level) != 4:
        raise ValueError("Unexpected microphone order")
    if min(level[1:]) <= 0 or any(not -1 < x <= 1 for x in rho[:3]):
        raise ValueError("Recheck side-channel availability in this panel")
    return rounded(level[1:], (3, 10**0.65)) + rounded(rho[:3], (0.55,))


def export(parent, nav, audio, out):
    report = json.loads((HERE / "expected/outside.json").read_text())
    rows = load(parent, nav)
    if list(digest(requested(rows), audio)) != report["input"]:
        raise ValueError("S09 pressure fingerprint changed")
    dates = sorted({row.day for row in rows})
    if dates != report["dates"]:
        raise ValueError("Day grouping changed")
    days = dict(zip(dates, DAYS, strict=True))

    @lru_cache(maxsize=None)
    def windows(name, letter, sample):
        return tuple(
            measurements(slice4(audio, name, letter, sample + shift * RATE // 1000))
            for shift in SHIFTS
        )

    # Sort on the released numbers only, never on track IDs, times, or positions.
    # The three windows of a mark travel together, as do all eight marks of a pair.
    groups = []
    for row in rows:
        if row.strict:
            marks = sorted(windows(*key) for key in centres(row))
            groups.append((days[row.day], "original" if row.parent else "other", marks))
    if len(groups) != 158 or windows.cache_info().currsize != 1248:
        raise ValueError("Unexpected common-order panel")
    with out.open("x", encoding="ascii", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(HEADER)
        for index, (day, arm, marks) in enumerate(sorted(groups), 1):
            for mark, readings in enumerate(marks, 1):
                for shift, values in zip(SHIFTS, readings, strict=True):
                    writer.writerow((day, arm, f"P{index:03d}", mark, shift, *values))


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 5:
        raise SystemExit("export_sides.py PARENT NAVIGATION AUDIO EXTERNAL_TSV")
    p, n, w, target = (Path(arg).resolve() for arg in sys.argv[1:])
    if any(target.is_relative_to(root) for root in (HERE.parents[1], p, n, w)):
        raise SystemExit("Use a new file outside the checkout and source data")
    export(p, n, w, target)
    print("Exported 158 pairs with eight marks at all three offsets")
