"""Re-pair the published GC14 times without row links. Python 3.10+."""

import csv
import hashlib
import sys
from collections import defaultdict
from datetime import datetime
from itertools import pairwise
from pathlib import Path

SHA = "e78a4566a7f12f97a3e801694343800562102f107958142cf87ea1a2979f7dc7"


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Check GC14 version")
    days = defaultdict(lambda: (set(), set()))
    links = set()
    with path.open(newline="") as src:
        for row in csv.DictReader(src):
            pair = []
            for side, field in enumerate(("TDet_GC01", "TDet_GC02")):
                dt = datetime.strptime(row[field], "%m/%d/%Y %H:%M:%S.%f")
                if dt.microsecond % 1000:
                    raise ValueError("sub-ms precision")
                ms = (
                    (dt.hour * 60 + dt.minute) * 60 + dt.second
                ) * 1000 + dt.microsecond // 1000
                days[dt.date()][side].add(ms)
                pair.append((dt.date(), ms))
            links.add(tuple(pair))
    return days, links


def runs(times):
    ordered = sorted(times)
    windows = {}
    for i in range(len(ordered) - 6):
        w = tuple(ordered[i : i + 7])
        gaps = tuple(b - a for a, b in pairwise(w))
        if min(gaps) >= 100 and max(gaps) <= 1000:
            windows[w] = gaps
    return windows


def match(left, right, reverse):
    partners = defaultdict(list)
    degree = defaultdict(int)
    for a, xs in left.items():
        for b, ys in right.items():
            gaps = ys[::-1] if reverse else ys
            if all(1000 * abs(x - y) <= 2000 + 15 * x for x, y in zip(xs, gaps)):
                partners[a].append(b)
                degree[b] += 1
    unique = [(a, bs[0]) for a, bs in partners.items() if len(bs) == degree[bs[0]] == 1]
    used_a, used_b, kept = set(), set(), []
    for a, b in sorted(unique):
        if used_a.isdisjoint(a) and used_b.isdisjoint(b):
            used_a.update(a)
            used_b.update(b)
            kept.append((a[0], b[0]))
    losses = (
        len(left) - len(partners),
        len(partners) - len(unique),
        len(unique) - len(kept),
    )
    return kept, losses


def main(folder):
    days, links = read(folder / "Database_BeakedWhale.csv")
    print(
        "date times1 times2 runs1 runs2 | each: miss ambiguous overlap kept inside1s",
        "| forward: linked daily_low daily_high (ms)",
    )
    differences = []
    status = defaultdict(int)
    totals = [0] * 15
    for day, (a, b) in sorted(days.items()):
        left, right = runs(a), runs(b)
        row = [len(a), len(b), len(left), len(right)]
        counts = []
        for reverse in (False, True):
            kept, losses = match(left, right, reverse)
            delays = [y - x for x, y in kept]
            row.extend((*losses, len(kept), sum(abs(d) + 560 <= 1000 for d in delays)))
            counts.append(len(kept))
            if not reverse:
                linked = sum(((day, x), (day, y)) in links for x, y in kept)
                if not delays:
                    bounds = ("-", "-")
                    status["unsupported"] += 1
                else:
                    lo, hi = max(delays) - 560, min(delays) + 560
                    bounds = lo, hi
                    if lo > hi:
                        status["empty"] += 1
                        print("incompatible delays (ms)", day, delays)
                    elif lo >= -1000 and hi <= 1000:
                        status["within"] += 1
                    else:
                        status["extends outside"] += 1
        row.append(linked)
        differences.append(counts[0] - counts[1])
        totals = [x + y for x, y in zip(totals, row, strict=True)]
        print(day, *row, *bounds)
    print("total", *totals)
    print("days", dict(status))
    delta = sum(differences)
    print(
        "forward minus reverse",
        delta,
        "delete one",
        delta - max(differences),
        delta - min(differences),
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
