'''Post hoc cross-tag Focal-credit sensitivity for PR #2344.'''
import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from runpy import run_path
from statistics import mean, median

CHECKER = Path(__file__).with_name("check_recent_onset_annotation.py")
CHECK = run_path(str(CHECKER))
DATE = CHECK["DATE"]
F = Fraction


def clicks(row):
    n = CHECK["number"](row["nClicks"])
    if n is None or n.denominator != 1 or not 4 <= n <= 41:
        return ()
    gaps = tuple(CHECK["number"](row[f"ICI{i}"]) for i in range(1, int(n)))
    return gaps if all(gap is not None and gap > 0 for gap in gaps) else ()


def unique(matches):
    left = Counter(a for a, _, _ in matches)
    right = Counter(b for _, b, _ in matches)
    return [(a, b, delta) for a, b, delta in matches if left[a] == right[b] == 1]


def dispute(right, gap_tolerance, clock_tolerance):
    events = defaultdict(list)
    focal = set()
    for rec, starts in right.items():
        for t, row in starts:
            gaps = clicks(row)
            if gaps:
                key = (rec, t)
                events[rec[2:6]].append((key, gaps))
                if CHECK["number"](row["Focal"]) == 1:
                    focal.add(key)
    endpoints = set()
    print(f"Match settings: {float(gap_tolerance)*1000:g} ms ICI; "
          f"±{float(clock_tolerance)*1000:g} ms clock")
    for a, b in combinations(sorted(events), 2):
        if DATE[a] != DATE[b]:
            continue
        by_count = defaultdict(list)
        for key, gaps in events[b]:
            by_count[len(gaps)].append((key, gaps))
        ordered = sorted(
            (bk[1]-ak[1], ak, bk) for ak, ag in events[a] for bk, bg in by_count[len(ag)]
            if all(abs(x-y) <= gap_tolerance for x, y in zip(ag, bg))
        )
        if not ordered:
            continue
        offsets = [value[0] for value in ordered]
        def neighborhood(i):
            upper = bisect_right(offsets, offsets[i] + 2 * clock_tolerance)
            return unique([(ak, bk, d) for d, ak, bk in ordered[i:upper]])

        # Maximize unambiguous pairs. Python's max keeps the first, lowest offset in ties.
        starts = (i for i, offset in enumerate(offsets) if i == 0 or offsets[i-1] != offset)
        band = max(map(neighborhood, starts), key=len)
        if len(band) < 4:
            continue
        center = median(d for _, _, d in band)
        matches = unique([(ak, bk, d) for d, ak, bk in ordered if abs(d-center) <= clock_tolerance])
        if len(matches) < 4:
            continue
        double = [(ak, bk) for ak, bk, _ in matches if ak in focal and bk in focal]
        endpoints.update(key for pair in double for key in pair)
        print(f"  sw{a}/sw{b}: {len(matches)} clock witnesses; {len(double)} double credits")
    return endpoints


def filter_gaps(left, right, rows, endpoints):
    boundary = {}
    for rec in sorted(left.keys() & right.keys()):
        roles = CHECK["classify"]((left[rec], right[rec]))
        if roles is not None:
            wearer = roles[1]
            boundary.update({(rec, p): (rec, q) for p, q in zip(wearer, wearer[1:])})
    ids = {row[1] for row in rows}
    dropped = {key for key in ids if key in endpoints or boundary[key] in endpoints}
    excluded_by_date = Counter(DATE[rec[2:6]] for rec, _ in dropped)
    return [row for row in rows if row[1] not in dropped], excluded_by_date


def scores(rows, banned=None):
    per_date = CHECK["recount"](rows, banned)
    return per_date, tuple(mean(values[i] for values in per_date.values()) for i in (1, 2))


def report(left, right, rows, gap_tolerance, clock_tolerance):
    flags = dispute(right, gap_tolerance, clock_tolerance)
    retained, dropped = filter_gaps(left, right, rows, flags)
    per_date, overall = scores(retained)
    changed_bins = [r[1] for r in retained if r[4] != r[5]]
    changes = set(changed_bins)
    original_changes = {r[1] for r in rows if r[4] != r[5]}
    print(f"  {sum(dropped.values())} excluded, {sum(value[0] for value in per_date.values())} retained; "
          f"{len(changed_bins)} changed bins in {len(changes)} gaps on "
          f"{len({DATE[r[2:6]] for r, _ in changes})} dates; "
          f"same gaps as original: {changes == original_changes}")
    for day, (count, ref, replaced) in per_date.items():
        print(f"  {day} {dropped[day]:3d} excluded / {count+dropped[day]:3d}; "
              f"{ref:+.7f} / {replaced:+.7f}")
    print(f"  Full refit: {overall[0]:+.7f} / {overall[1]:+.7f} bits/gap")
    return retained, per_date


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--s01", type=Path, required=True)
    parser.add_argument("--s19a", type=Path, required=True)
    args = parser.parse_args()
    left = CHECK["open_table"](args.s01, "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2", False)
    right = CHECK["open_table"](args.s19a, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856", True)
    rows = CHECK["extract"](left, right)
    assert len({r[1] for r in rows}) == 814
    _, original = scores(rows)
    print(f"Original refit: {original[0]:+.7f} / {original[1]:+.7f} bits/gap")
    retained, kept = report(left, right, rows, F("0.002"), F("0.100"))
    day = min(kept, key=lambda date: (-kept[date][0], date))
    _, reduced = scores(retained, day)
    print(f"  Without largest date ({day}), full refit: {reduced[0]:+.7f} / {reduced[1]:+.7f}")
    report(left, right, rows, F("0.001"), F("0.100"))
    report(left, right, rows, F("0.002"), F("0.050"))


if __name__ == "__main__":
    main()
