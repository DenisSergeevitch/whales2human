"""Audit the six published T01 source assignments. Read the frozen plan first."""

import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

PINS = (
    "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
)
FIELDS = ("TsTo", "ICI1", "ICI2", "ICI3", "ICI4")
CASES = (
    ("2014-04-29", "119a", "119b", 3422, 3517, "slow"),
    ("2015-03-19", "078a", "078c", 1350, 1501, "fast"),
    ("2015-03-31", "090a", "090b", 2156, 2441, "slow"),
    ("2015-03-31", "090a", "090b", 2171, 2456, "slow"),
    ("2015-03-31", "090a", "090b", 2182, 2470, "slow"),
    ("2015-03-31", "090a", "090b", 2210, 2498, "slow"),
)
TAGS = {tag for _, a, b, *_ in CASES for tag in (a, b)}


def number(value):
    try:
        parsed = Decimal(value)
    except InvalidOperation:
        return None
    return parsed if parsed.is_finite() else None


@dataclass(frozen=True)
class Mark:
    line: int
    tag: str
    prefix: tuple | None
    focal: int | None
    role_one: bool
    idn: int | None


def read(path, retagged, tags=TAGS):
    marks = {}
    with path.open(newline="", encoding="utf-8-sig") as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            tag = row["Tag"].removeprefix("sw") if retagged else row["REC"][2:6]
            if tags is not None and tag not in tags:
                continue
            prefix = tuple(number(row[name]) for name in FIELDS)
            n_clicks = number(row["nClicks"])
            if (n_clicks is None or n_clicks < 5 or None in prefix
                    or min(prefix[1:]) <= 0):
                prefix = None
            role_one = number(row["Whale"]) == 1
            focal = number(row["Focal"]) if retagged else None
            idn = number(row["IDN"]) if retagged else None
            marks[line] = Mark(
                line, tag, prefix, int(focal) if focal in (0, 1) else None,
                role_one, int(idn) if idn is not None and idn > 0
                and idn == int(idn) and idn != 9999 else None,
            )
    return marks


def candidates(anchor, marks, tolerance):
    if anchor.prefix is None:
        return ()
    return tuple(
        mark.line for mark in marks.values()
        if mark.tag == anchor.tag and mark.prefix is not None
        and all(abs(x - y) <= tolerance for x, y in zip(anchor.prefix, mark.prefix))
    )


def direct_recount(paths, tolerance):
    """Use raw CSV positions and independent exact rational range checks."""
    sides = []
    for path, tag_field in zip(paths, ("REC", "Tag")):
        with path.open(newline="", encoding="utf-8-sig") as stream:
            rows = csv.reader(stream)
            columns = {heading: i for i, heading in enumerate(next(rows))}
            usable = {}
            focal = {}
            for line, row in enumerate(rows, 2):
                tag = row[columns[tag_field]][2:6]
                if tag not in TAGS or Fraction(row[columns["nClicks"]]) < 5:
                    continue
                try:
                    values = tuple(Fraction(row[columns[field]]) for field in FIELDS)
                except ValueError:
                    continue
                if any(value <= 0 for value in values[1:]):
                    continue
                usable[line] = (tag, values)
                if tag_field == "Tag":
                    flag = row[columns["Focal"]].strip()
                    focal[line] = {"0": 0, "0.0": 0, "1": 1, "1.0": 1}.get(flag)
        sides.append((usable, focal))
    (original, _), (retagged, focal) = sides

    def scan(line, data, other):
        if line not in data:
            return ()
        tag, values = data[line]
        return tuple(
            pos for pos, (other_tag, points) in other.items()
            if tag == other_tag and all(
                target - tolerance <= point <= target + tolerance
                for point, target in zip(points, values)
            )
        )

    for _, _, _, left, right, _ in CASES:
        for line in (left, right):
            hits = scan(line, original, retagged)
            yield hits, tuple(
                (hit, scan(hit, retagged, original), focal[hit]) for hit in hits
            )


def disposition(base, flags):
    if None in flags:
        return "unresolved focal"
    if flags == base:
        return "same side"
    if flags == base[::-1]:
        return "reversed"
    return "both focal" if all(flags) else "neither focal"


def audit(original, retagged, tolerance, recount):
    excluded = set()
    for _, _, _, left, right, _ in CASES:
        for line in (left, right):
            excluded.update(candidates(original[line], retagged, tolerance))
    by_tag = {
        tag: Counter(
            mark.idn for mark in retagged.values()
            if mark.tag == tag and mark.focal == 1 and mark.idn is not None
            and mark.line not in excluded
        ).most_common(2)
        for tag in TAGS
    }

    tally = Counter()
    for date, a, b, left, right, cue in CASES:
        anchors = [original[left], original[right]]
        if [mark.tag for mark in anchors] != [a, b]:
            raise ValueError(f"Unexpected tag for S01 lines {left}/{right}")
        base = tuple(mark.role_one for mark in anchors)
        tempo = ["fast" if sum(mark.prefix[1:]) < Decimal("0.5") else "slow"
                 for mark in anchors]
        if sum(base) != 1 or tempo != [cue, cue]:
            raise ValueError(f"Unexpected published role or cue for {left}/{right}")

        mapped = []
        linkage = []
        for anchor in anchors:
            hits = candidates(anchor, retagged, tolerance)
            details = tuple(
                (hit, candidates(retagged[hit], original, tolerance), retagged[hit].focal)
                for hit in hits
            )
            if recount is not None and (hits, details) != next(recount):
                raise ValueError(f"Independent recount disagreed at S01 line {anchor.line}")
            linkage.append(details)
            if len(details) == 1 and details[0][1] == (anchor.line,):
                mapped.append(retagged[details[0][0]])
        if len(mapped) != 2:
            print(date, cue, f"{left}/{right}", "unresolved link", linkage)
            result = "unresolved link"
        else:
            flags = tuple(mark.focal for mark in mapped)
            result = disposition(base, flags)
            weak = []
            for mark in mapped:
                modes = by_tag[mark.tag]
                if mark.focal == 1:
                    unique = modes and (len(modes) == 1 or modes[0][1] > modes[1][1])
                    weak.append(
                        "no check" if not unique or mark.idn is None
                        else "agrees" if mark.idn == modes[0][0] else "disagrees"
                    )
            role_agreement = [mark.focal == mark.role_one for mark in mapped]
            print(date, cue, f"{left}/{right}", f"{mapped[0].line}/{mapped[1].line}",
                  "S01 credit", a if base[0] else b, "S19A focal", flags,
                  result, "role/Focal agreement", role_agreement, "focal IDN", weak)
        tally[date, result] += 1
        tally[cue, result] += 1
        tally["all", result] += 1
        if date != "2015-03-31":
            tally["without 31 March", result] += 1
    for (group, result), count in sorted(tally.items()):
        print(group, result, count)


def archive_check(paths):
    """Post hoc review check of tag/onset roles and the frozen prefix rule."""
    by_onset = []
    for path, retagged in zip(paths, (False, True)):
        keys = defaultdict(list)
        with path.open(newline="", encoding="utf-8-sig") as stream:
            for line, row in enumerate(csv.DictReader(stream), 2):
                tag = row["Tag"].removeprefix("sw") if retagged else row["REC"][2:6]
                # Use the same 0.1 microsecond units as recipient/forecast.py.
                onset = int(Decimal(row["TsTo"]) * 10_000_000)
                keys[tag, onset].append((line, int(row["Whale"])))
        by_onset.append(keys)

    original_onsets, retagged_onsets = by_onset
    unique_onsets = {
        old[0][0]: (new[0][0], old[0][1] == new[0][1])
        for key, old in original_onsets.items()
        if len(old) == len(new := retagged_onsets.get(key, ())) == 1
    }
    original, retagged = (defaultdict(dict), defaultdict(dict))
    for path, is_retagged, groups in zip(paths, (False, True), (original, retagged)):
        for mark in read(path, is_retagged, tags=None).values():
            groups[mark.tag][mark.line] = mark

    tolerance = Decimal("0.001")
    prefix_links = {}
    for tag, marks in original.items():
        counterparts = retagged.get(tag, {})
        for line, mark in marks.items():
            hits = candidates(mark, counterparts, tolerance)
            if len(hits) == 1:
                other = counterparts[hits[0]]
                if candidates(other, marks, tolerance) == (line,):
                    prefix_links[line] = (other.line, other.focal, mark.role_one)

    filled = [flag == role for _, flag, role in prefix_links.values() if flag is not None]
    anchors = {line for _, _, _, left, right, _ in CASES for line in (left, right)}
    shared_anchors = sum(
        line in unique_onsets and line in prefix_links
        and unique_onsets[line] == (prefix_links[line][0], True)
        for line in anchors
    )
    agree = sum(agree for _, agree in unique_onsets.values())
    print(f"Post hoc exact tag/onset role agreement: {agree}/{len(unique_onsets)}")
    print(f"Post hoc 1 ms prefix: {len(prefix_links)} mutually unique links")
    print(f"S01 role 1 versus filled S19A Focal: {sum(filled)}/{len(filled)}")
    print(f"Frozen views with the same link in both checks: {shared_anchors}/{len(anchors)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s01", type=Path)
    parser.add_argument("s19a", type=Path)
    parser.add_argument("--check", action="store_true", help="also scan raw CSV positions")
    parser.add_argument("--archive", action="store_true", help="run the post hoc archive check")
    args = parser.parse_args()
    paths = (args.s01, args.s19a)
    for path, expected in zip(paths, PINS):
        if sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Unexpected input checksum: {path.name}")
    if args.archive:
        archive_check(paths)
        return
    original, retagged = read(args.s01, False), read(args.s19a, True)
    for value in ("0.001", "0.0005", "0.002"):
        print("Tolerance in seconds:", value)
        recount = direct_recount(paths, Fraction(value)) if args.check else None
        audit(original, retagged, Decimal(value), recount)
    if args.check:
        print("Independent direct scan agreed on all 36 view checks.")


if __name__ == "__main__":
    main()
