"""Rebuild histories incrementally and subtract open rival intervals."""

import argparse
from collections import defaultdict
from datetime import date
from fractions import Fraction
from hashlib import sha256
from itertools import groupby
from pathlib import Path

DIGEST = "edee5098c567f9d4d506df1621d8e209a55917fe652222d803027cff1500a774"
OWN = Fraction(1, 20)
RIVAL = Fraction(1, 10)
BINS = ("empty", "single", "unseen", "short", "long")


def middle(values):
    ordered = sorted(values)
    size = len(ordered)
    return (ordered[(size - 1) // 2] + ordered[size // 2]) / 2 if size else None


def observations(path):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != DIGEST:
        raise ValueError("Unexpected input digest")
    cells = defaultdict(list)
    for line in raw.decode("utf-8").splitlines()[2:41]:
        _, sheet, name, day, file_name, spacing, *_ = line.split("|")
        if not all(field.strip() for field in (sheet, name, day, file_name, spacing)):
            raise ValueError("Empty field in the pinned dive table")
        cells[date.fromisoformat(day.strip()), sheet.strip(), name.strip()].append(
            Fraction(spacing.strip())
        )
    return [(*key, middle(cells[key])) for key in sorted(cells)]


def opening(center, rivals):
    intervals = [(center - OWN, center + OWN)]
    for rival in rivals:
        low, high = rival - RIVAL, rival + RIVAL
        next_intervals = []
        for left, right in intervals:
            if left <= low:
                next_intervals.append((left, min(low, right)))
            if right >= high:
                next_intervals.append((max(high, left), right))
        intervals = next_intervals
    return intervals


def trace(rows, omit=None):
    history = defaultdict(lambda: defaultdict(list))
    result = []
    for day, block in groupby(rows, key=lambda row: row[0]):
        if day == omit:
            continue
        today = list(block)
        for _, sheet, name, pulse in today:
            earlier = history[sheet]
            references = {
                candidate: middle(value for _, value in entries)
                for candidate, entries in earlier.items()
            }
            distances = {candidate: abs(pulse - value) for candidate, value in references.items()}
            closest = sorted(distances, key=distances.get)
            strict = "refused"
            if len(closest) > 1 and distances[closest[0]] <= OWN and distances[closest[1]] >= RIVAL:
                strict = "right" if closest[0] == name else "wrong"
            geometry = None
            if not references:
                group = "empty"
            elif len(references) == 1:
                group = "single"
            elif name not in earlier:
                group = "unseen"
            else:
                gap = (day - earlier[name][-1][0]).days
                group = "long" if gap >= 30 else "short"
                possible = opening(references[name],
                                   [value for candidate, value in references.items() if candidate != name])
                centered = any(left <= references[name] <= right for left, right in possible)
                kind = "center" if centered else "off-center" if possible else "impossible"
                failed_own = distances[name] > OWN
                failed_rival = any(distance < RIVAL for rival, distance in distances.items()
                                   if rival != name)
                failure = "both" if failed_own and failed_rival else (
                    "own" if failed_own else "rival" if failed_rival else "neither"
                )
                width = sum((right - left for left, right in possible), Fraction(0)) if possible else None
                shift = min((max(left - pulse, pulse - right, Fraction(0))
                             for left, right in possible), default=None)
                geometry = kind, failure, width, shift
            result.append((day, sheet, name, group, strict, geometry))
        for _, sheet, name, pulse in today:
            history[sheet][name].append((day, pulse))
    return result


def by_day(rows):
    daily = []
    for _, block in groupby(rows, key=lambda row: row[0]):
        statuses = [row[5][0] for row in block]
        daily.append(Fraction(statuses.count("impossible"), len(statuses)))
    return sum(daily) / len(daily) if daily else None


def summary(rows, details):
    result = trace(rows)
    print(f"daily observations {len(result)}")
    for group in BINS:
        selected = [row for row in result if row[3] == group]
        print(group, "queries/dates", len(selected), len({row[0] for row in selected}))
        if group in ("long", "short"):
            kinds = [row[5][0] for row in selected]
            rejected = [row[5][1] for row in selected]
            widths = [row[5][2] for row in selected if row[5][2] is not None]
            shifts = [row[5][3] for row in selected if row[5][3] is not None]
            print("  geometry", *(f"{key}={kinds.count(key)}"
                                   for key in ("impossible", "center", "off-center")))
            print("  observed", *(f"{key}={rejected.count(key)}"
                                   for key in ("own", "rival", "both", "neither")))
            print("  singleton-only", widths.count(0), "median width/displacement",
                  middle(widths), middle(shifts), "date mean impossible", by_day(selected))
    calls = [row[4] for row in result if row[3] not in ("empty", "single")]
    print("strict calls", *(f"{key}={calls.count(key)}" for key in ("right", "wrong", "refused")))
    omissions = {
        day: by_day([row for row in trace(rows, day) if row[3] == "long"])
        for day in sorted({row[0] for row in rows})
    }
    present = [rate for rate in omissions.values() if rate is not None]
    print("omit-date range/empty", min(present, default=None), max(present, default=None),
          len(omissions) - len(present))
    if details:
        for day, sheet, name, group, call, geometry in result:
            print("query", day, sheet, name, group, call, *(geometry or ()))
        for day, value in omissions.items():
            print("omission", day, value)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dive_summary", type=Path)
    parser.add_argument("--private-details", action="store_true")
    args = parser.parse_args()
    summary(observations(args.dive_summary), args.private_details)
