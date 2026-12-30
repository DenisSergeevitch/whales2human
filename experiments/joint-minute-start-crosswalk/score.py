"""Crosswalk annotated starts onto common pair-time intervals."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
import hashlib
from io import TextIOWrapper
from itertools import combinations
import json
import math
from pathlib import Path
from zipfile import ZipFile

import rdata

MINUTE = 60_000
GAP = 5_000
SHIFTS = (-1_000, 0, 1_000)
GROUPS = {
    "2005-07-18": ("sw05_199a", "sw05_199b", "sw05_199c"),
    "2017-07-01": ("sw17_182a", "sw17_182b"),
    "2017-07-05": ("sw17_186a", "sw17_186b"),
}
TAGS = {tag for tags in GROUPS.values() for tag in tags}
PARENTS = {
    "2005-07-18": (46, 15, 73, 15),
    "2017-07-01": (0, 0, 0, 0),
    "2017-07-05": (63, 17, 60, 4),
}
INPUTS = (
    "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb",
    "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5",
)


def ms(seconds):
    return round(1_000 * float(seconds))


def load(minute_path, buzz_path):
    for path, digest in zip((minute_path, buzz_path), INPUTS):
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Unexpected input version: {path.name}")
    minutes = defaultdict(list)
    origins = defaultdict(set)
    constructors = {**rdata.conversion.DEFAULT_CLASS_MAP, "POSIXct": lambda value, attrs: value}
    fields = ["Tag_ID", "Start_UTC", "sfromtot", "Session", "depth_first", "nBUZZ"]
    table = rdata.read_rda(minute_path, constructor_dict=constructors)["mtab"][fields]
    for tag, seconds, elapsed, session, depth, count in table.itertuples(index=False, name=None):
        if tag not in TAGS or not math.isfinite(seconds):
            continue
        time = ms(seconds)
        origins[tag].add(time - ms(elapsed))
        minutes[tag].append((time, bool(session == "Baseline") if isinstance(session, str) else False,
                             float(depth), float(count)))
    if any(len(origins[tag]) != 1 for tag in TAGS):
        raise ValueError("Missing or nonconstant start origin")
    origin = {tag: origins[tag].pop() for tag in sorted(TAGS)}
    starts = defaultdict(list)
    with ZipFile(buzz_path) as archive, archive.open("IsojunnoMiller_2018_btab.csv") as file:
        for row in csv.DictReader(TextIOWrapper(file, newline="")):
            if row["ind"] in TAGS:
                starts[row["ind"]].append(origin[row["ind"]] + ms(row["sfromtot"]))
    return {tag: sorted(minutes[tag], key=lambda row: row[0]) for tag in TAGS}, {
        tag: sorted(starts[tag]) for tag in TAGS
    }, origin


def hits(times, center, tolerance):
    first = bisect_left(times, center - tolerance)
    end = bisect_right(times, center + tolerance)
    return first if end - first == 1 else None


def available(value):
    return math.isfinite(value) and value >= 0


def valid(rows, times, index):
    start = times[index]
    history = [hits(times, start + h * MINUTE, 500) for h in range(-5, 1)]
    if None in history or history[-1] != index:
        return False
    window = [rows[i] for i in history]
    return (
        all(row[1] and available(row[2]) for row in window)
        and window[-2][2] >= 100
        and all(available(window[i][3]) for i in (0, 1, 2, 3, 5))
    )


def paired(minutes):
    for date, tags in GROUPS.items():
        for a, b in combinations(tags, 2):
            left, right = minutes[a], minutes[b]
            ta = [row[0] for row in left]
            tb = [row[0] for row in right]
            for i, (t, _, _, count_a) in enumerate(left):
                j = hits(tb, t, 15_000)
                if j is not None and valid(left, ta, i) and valid(right, tb, j):
                    yield date, a, b, t, tb[j], count_a, right[j][3]


def inside(times, lo, hi):
    return times[bisect_left(times, lo):bisect_left(times, hi)]


def phase_hits(a, b, lo, hi):
    """Count good integer offsets by merging their half-open ranges."""
    length = hi - lo
    spans = []
    for y in b:
        for x in a:
            first = (max(lo, x - GAP) - y) % length
            size = min(hi - 1, x + GAP) - max(lo, x - GAP) + 1
            end = first + size
            spans.append((first, min(length, end)))
            if end > length:
                spans.append((0, end - length))
    total = end = 0
    for first, stop in sorted(spans):
        total += max(0, stop - max(first, end))
        end = max(end, stop)
    return total


def measure(a, b, t, s, shift):
    lo = max(t, s + shift)
    hi = min(t, s + shift) + MINUTE
    a = inside(a, lo, hi)
    b = [time + shift for time in inside(b, lo - shift, hi - shift)]
    if not a or not b:
        return False, False, 0, hi - lo
    close = any(abs(x - y) <= GAP for x in a for y in b)
    return True, close, phase_hits(a, b, lo, hi), hi - lo


def audit(rows, starts, measure_case=measure, select=inside):
    dates = {date: Counter() for date in GROUPS}
    pairs = {f"{a}/{b}": Counter() for tags in GROUPS.values() for a, b in combinations(tags, 2)}
    aligned = Counter()
    for date, a, b, t, s, n, m in rows:
        groups = [dates[date], pairs[f"{a}/{b}"]]
        if t == s:
            groups.append(aligned)
        for group in groups:
            group[f"state_{int(n > 0) + 2 * int(m > 0)}"] += 1
        if n == 0 or m == 0:
            continue
        x = select(starts[a], t, t + MINUTE)
        y = select(starts[b], s, s + MINUTE)
        if len(x) != n or len(y) != m:
            for group in groups:
                group["unresolved"] += 1
            continue
        for shift in SHIFTS:
            both, close, good, length = measure_case(x, y, t, s, shift)
            for group in groups:
                if group is aligned and shift:
                    continue
                group[f"overlap_{shift}"] += both
                group[f"close_{shift}"] += close
                group[f"phase_{shift}"] += good / length
    for date, counts in dates.items():
        if tuple(counts[f"state_{i}"] for i in range(4)) != PARENTS[date]:
            raise ValueError(f"{date}: parent count mismatch {counts}")
    return {"dates": dates, "pairs": pairs, "aligned": aligned}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("minute", type=Path)
    parser.add_argument("buzz", type=Path)
    paths = parser.parse_args()
    minutes, starts, origins = load(paths.minute, paths.buzz)
    result = audit(paired(minutes), starts)
    result["origins_ms"] = origins
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
