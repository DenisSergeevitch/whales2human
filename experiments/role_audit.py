"""T-21. Audit local role 1 using independent-of-role S01 links."""

import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import accumulate, combinations, product
from pathlib import Path
from statistics import median
from typing import NamedTuple

DATES = {
    "sw106a": "2014-04-16", "sw106b": "2014-04-16",
    "sw114a": "2014-04-24", "sw114b": "2014-04-24",
    "sw119a": "2014-04-29", "sw119b": "2014-04-29",
    "sw061b": "2015-03-02",
    "sw078a": "2015-03-19", "sw078b": "2015-03-19", "sw078c": "2015-03-19",
    "sw085a": "2015-03-26",
    "sw090a": "2015-03-31", "sw090b": "2015-03-31",
}
SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
HERE = Path(__file__).parent
MS = 1_000_000  # integer nanoseconds


class Mark(NamedTuple):
    row: int
    tag: str
    time: int
    role: int
    gaps: tuple


def ns(x):
    return int(Decimal(x) * 10**9)


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Need original S01 dialogue file")
    eligible = {tag: [] for tag in DATES}
    clicks = defaultdict(list)
    timeline = defaultdict(list)
    with path.open(newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            tag = r["REC"][:6]
            if tag not in DATES:
                continue
            gaps = tuple(ns(r[f"ICI{k}"]) for k in range(1, int(r["nClicks"])))
            t = ns(r["TsTo"])
            timeline[tag].append((t, i, r["REC"]))
            clicks[tag].extend((v, i) for v in accumulate(gaps, initial=t))
            if len(gaps) >= 4 and min(gaps) > 0:
                eligible[tag].append(Mark(i, tag, t, int(r["Whale"]), gaps))
    conflict = set()
    for items in clicks.values():
        items.sort()
        for i, (t, row) in enumerate(items):
            j = i + 1
            while j < len(items) and items[j][0] <= t + 2*MS:
                if items[j][1] != row:
                    conflict.update((row, items[j][1]))
                j += 1
    print("marks, clicks, eligible marks, marks with competition:", sum(map(len, timeline.values())),
          sum(map(len, clicks.values())), sum(map(len, eligible.values())), len(conflict))
    adjacent = set()
    for items in timeline.values():
        items.sort()
        counts = Counter(t for t, _, _ in items)
        for (t, i, rec), (u, j, other) in zip(items, items[1:]):
            if rec == other and counts[t] == counts[u] == 1 and u-t <= 8000*MS:
                adjacent.add((i, j))
    return eligible, conflict, adjacent


def distance(a, b):
    return max(abs(x-y) for x, y in zip(a.gaps, b.gaps))


def link(left, right, tolerance):
    pairs = [(a, b) for a, b in product(left, right)
             if len(a.gaps) == len(b.gaps) and distance(a, b) <= tolerance]
    degree = Counter(m.row for pair in pairs for m in pair)
    unique = [(a, b) for a, b in pairs if degree[a.row] == degree[b.row] == 1]
    return len(pairs), unique


def offset(pair):
    a, b = pair
    return b.time - a.time


def window(pairs, center):
    return [p for p in pairs if abs(offset(p)-center) <= 100*MS]


def anchor(pairs):
    centers = sorted(map(offset, pairs))
    best = max((window(pairs, c) for c in centers), key=len, default=[])
    if len(best) >= 5:
        return median(map(offset, best))
    return None


def runs(doubles):
    # Count triples, not independent trials. Require the span on both clocks.
    for tri in combinations(doubles, 3):
        offsets = list(map(offset, tri))
        if max(offsets)-min(offsets) > 20*MS:
            continue
        for view in zip(*tri):
            times = [m.time for m in view]
            if max(times)-min(times) > 60_000*MS or len({m.gaps for m in view}) < 3:
                break
        else:
            yield tuple((a.row, b.row) for a, b in tri)


def audit(tags, conflict, tolerance, rows):
    shifted = defaultdict(list)
    print("tolerance (ms)", tolerance/MS)
    kept = []
    for left, right in combinations(sorted(tags), 2):
        if DATES[left] != DATES[right]:
            continue
        n, pairs = link(tags[left], tags[right], tolerance)
        center = anchor(pairs)
        print(left, right, "raw, unique, center(ms)", n, len(pairs),
              None if center is None else center/MS)
        accepted = window(pairs, center) if center is not None else []
        if rows:
            for a, b in pairs:
                if (a, b) not in accepted:
                    print("unanchored", a.row, b.row)
        if center is not None:
            kept.extend(accepted)
            for s in range(-10, 11):
                if s:
                    shifted[s].extend(window(pairs, center+s*1000*MS))
    controls = [screen(v, conflict, False, False) for v in shifted.values()]
    print("displaced strict links, max runs:", sum(map(len, controls)),
          max((len(triples(v)) for v in controls), default=0))
    return screen(kept, conflict, rows, True)


def screen(kept, conflict, rows, verbose):
    # A row shared between edges connects three tags. Quarantine the component.
    degree = Counter(m.row for pair in kept for m in pair)
    multi = {m.row for pair in kept if any(degree[x.row] > 1 for x in pair) for m in pair}
    if verbose:
        print("anchored links, multi-view rows:", len(kept), sorted(multi))
    strict = []
    for a, b in kept:
        flags = {a.row, b.row}
        status = "multi" if flags & multi else "competing" if flags & conflict else "strict"
        if status == "strict":
            strict.append((a, b))
        if rows:
            print("link", a.row, b.row, a.role, b.role, offset((a, b))/MS, distance(a, b)/MS, status)
    return strict


def triples(pairs):
    groups = defaultdict(list)
    for a, b in pairs:
        if a.role == b.role == 1:
            groups[a.tag, b.tag].append((a, b))
    return [t for group in groups.values() for t in runs(group)]


def targets(previous):
    with (HERE / "dive-events.csv").open() as f:
        yield "W02", {int(r["dialogue_row"]) for r in csv.DictReader(f)}
    with (HERE / "paired-starts.csv").open() as f:
        yield "W03", {int(r[k]) for r in csv.DictReader(f) for k in ("earlier", "later")
                      if r[k].isdigit()}
    if previous:
        lines = [s.split() for s in previous.read_text().splitlines()]
        results = [r for r in lines if len(r) == 10 and r[0].isdigit()]
        if len(results) != 114 or len({r[2] for r in results}) != 114:
            raise ValueError("Expected --rows output from T-15")
        yield "T-15", {int(i) for r in results for i in r[:3]}


def report(strict, previous):
    for date in sorted(set(DATES.values())):
        day = [(a, b) for a, b in strict if DATES[a.tag] == date]
        both = [(a, b) for a, b in day if a.role == b.role == 1]
        variable = [(a, b) for a, b in both if distance(a, b) >= MS//10]
        print(date, "strict, double, runs, variable runs:", len(day), len(both),
              len(triples(both)), len(triples(variable)))
        if example := next(runs(both), None):
            print("first run:", example)
    linked = {m.row for pair in strict for m in pair}
    double = {m.row for a, b in strict if a.role == b.role == 1 for m in (a, b)}
    for name, ids in targets(previous):
        print(name, "rows, linked, double rows:", len(ids), len(ids & linked), sorted(ids & double))


def switches(strict, adjacent, rows):
    tables = defaultdict(Counter)
    shared = used = 0
    for first in strict:
        for second in strict:
            if not all((a.row, b.row) in adjacent for a, b in zip(first, second)):
                continue
            shared += 1
            margin = min(b.time-a.time-sum(a.gaps) for a, b in zip(first, second))
            if margin <= 0:
                continue
            used += 1
            code = "".join("S" if a.role != b.role else "R" for a, b in zip(first, second))
            robust = margin >= 100*MS and all(MS//10 <= distance(*p) <= MS//2
                                              for p in (first, second))
            day = DATES[first[0].tag]
            tables[day, "all"][code] += 1
            if robust:
                tables[day, "robust"][code] += 1
            if rows or code in ("SR", "RS"):
                print("turn", code, *(m.row for m in first+second), margin/MS, robust)
    print("common adjacent within constraints, nonoverlapping:", shared, used)
    for key in sorted(tables):
        print(*key, dict(tables[key]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--rows", action="store_true")
    parser.add_argument("--previous", type=Path, help="optional T-15 --rows output")
    args = parser.parse_args()
    tags, conflict, adjacent = load(args.csv)
    for tolerance in (MS, MS//2):
        strict = audit(tags, conflict, tolerance, args.rows)
        report(strict, args.previous)
        if tolerance == MS:
            switches(strict, adjacent, args.rows)
