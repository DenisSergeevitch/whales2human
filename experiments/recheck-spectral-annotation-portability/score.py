"""Reconstruct spectral timing opportunities in two pinned annotation exports."""

import argparse
import csv
import json
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from itertools import accumulate, pairwise
from pathlib import Path

PINS = (
    "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899",
    "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
)
DATES = {
    "sw106a": "2014-04-16", "sw114b": "2014-04-24", "sw119b": "2014-04-29",
    "sw061b": "2015-03-02", "sw078a": "2015-03-19", "sw085a": "2015-03-26",
    "sw090a": "2015-03-31",
}
MONTHS = {
    name: number for calendar in (
        "jan feb mar apr may jun jul aug sep oct nov dec",
        "ינואר פברואר מרץ אפריל מאי יוני יולי אוגוסט ספטמבר אוקטובר נובמבר דצמבר",
    ) for number, name in enumerate(calendar.split(), 1)
}
EPS = Decimal(".002")
MARGIN = 2 * EPS
MILLISECOND = Decimal(".001")
HORIZON = 10


def decimal(raw):
    try:
        value = Decimal(raw or "NaN")
    except InvalidOperation:
        return None
    return value if value.is_finite() else None


def iso(raw):
    try:
        day, month, year = raw.strip().split("-")
        month = MONTHS.get(month.casefold(), month)
        return date(int(year), int(month), int(day)).isoformat()
    except (AttributeError, ValueError):
        return None


@dataclass(frozen=True)
class Mark:
    line: int
    tag: str
    rec: str
    key: str
    day: str | None
    role: str
    start: Decimal | None
    duration: Decimal | None
    clicks: tuple
    count: int

    def end(self, marked=True):
        if self.start is not None and not marked and self.duration is not None:
            return self.start + self.duration
        if marked and self.clicks:
            return self.clicks[-1]
        return None


def read_mark(row, line, retagged):
    rec = row["REC"].strip()
    tag = row["Tag"].strip() if retagged else rec[:6]
    if tag not in DATES:
        return None
    day = iso(row["Date"]) if retagged else DATES[tag]
    if retagged and day != DATES[tag]:
        return None
    whale = decimal(row["Whale"])
    focal = decimal(row["Focal"]) if retagged else None
    role = "unknown"
    if whale == 1 and (not retagged or focal == 1):
        role = "wearer"
    elif whale is not None and whale > 1 and whale == int(whale) and (not retagged or focal == 0):
        role = "other"
    start = decimal(row["TsTo"])
    start = start if start is not None and start >= 0 else None
    duration = decimal(row["Duration"])
    duration = duration if duration is not None and duration > 0 else None
    count = decimal(row["nClicks"])
    count = int(count) if count is not None and count >= 1 and count == int(count) else 0
    gaps = [decimal(row.get(f"ICI{index}")) for index in range(1, count)]
    clicks = ()
    if start is not None and count and all(gap is not None and gap > 0 for gap in gaps):
        clicks = tuple(accumulate(gaps, initial=start))
    return Mark(line, tag, rec, row.get("codaNUM2018", "").strip(), day, role, start, duration, clicks, count)


def load(paths):
    for path, expected in zip(paths, PINS):
        if sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Unexpected SHA-256 for {path.name}")
    tables = []
    for path in paths:
        with path.open(encoding="utf-8-sig", newline="") as stream:
            tables.append(list(csv.DictReader(stream)))
    source, labels, original = tables
    credit = Counter(row["codaNUM2018"].strip() for row in source)
    labels_by_key = defaultdict(list)
    for row in labels:
        labels_by_key[row["codanum"].strip()].append(row)
    sides = [
        [mark for line, row in enumerate(rows, 2) if (mark := read_mark(row, line, side == 0))]
        for side, rows in enumerate((source, original))
    ]
    return sides, credit, labels_by_key


def compatible(left, right):
    if len(left) != len(right) or len(left) < 3:
        return False
    shifts = [a - b for a, b in zip(left, right)]
    return max(map(abs, shifts)) <= EPS and all(abs(a - b) <= EPS for a, b in pairwise(shifts[:3]))


def links(left, right):
    right_by_tag_and_count = defaultdict(list)
    for mark in right:
        if len(mark.clicks) >= 3:
            right_by_tag_and_count[mark.tag, mark.count].append(mark)
    choices = {
        mark: [candidate for candidate in right_by_tag_and_count[mark.tag, mark.count]
               if abs(mark.start - candidate.start) <= EPS and compatible(mark.clicks, candidate.clicks)]
        for mark in left if len(mark.clicks) >= 3
    }
    degree = Counter(candidate for candidates in choices.values() for candidate in candidates)
    return ({mark: candidates[0] for mark, candidates in choices.items()
             if len(candidates) == 1 and degree[candidates[0]] == 1}, choices, degree)


def concatenations(cue, rows):
    sections = defaultdict(list)
    for row in rows:
        if row.tag == cue.tag and row.clicks and cue.start - EPS <= row.start <= cue.end() + EPS:
            if len(row.clicks) < len(cue.clicks):
                sections[row.rec].append(row)

    def count_paths(marks, joined=()):
        cursor = len(joined)
        if cursor == len(cue.clicks):
            return int(compatible(cue.clicks, joined))
        total = 0
        for mark in marks:
            if joined and mark.start <= joined[-1]:
                continue
            tail = cursor + len(mark.clicks)
            window = cue.clicks[cursor:tail]
            if len(mark.clicks) == len(window) and all(abs(x-y) <= EPS for x, y in zip(window, mark.clicks)):
                total += count_paths(marks, joined + mark.clicks)
                if total > 1:
                    return 2
        return total

    return sum(count_paths(rows) for rows in sections.values()) == 1


def bracket(cue, peer, cross):
    if not cue.rec or not peer.rec:
        return None
    lo = min(cue.start, peer.start)
    hi = max(cue.end(), peer.end()) + HORIZON
    same_section = [(left, right) for left, right in cross.items() if left.tag == cue.tag
                    and (left.rec == cue.rec or right.rec == peer.rec)]
    if any(
        (left.rec != cue.rec or right.rec != peer.rec)
        and any(mark.start <= hi and mark.end() >= lo for mark in (left, right))
        for left, right in same_section
    ):
        return None
    matched = [(left, right) for left, right in same_section if left.rec == cue.rec and right.rec == peer.rec]
    before = [(left, right) for left, right in matched if max(left.end(), right.end()) < lo]
    after = any(min(left.start, right.start) > hi for left, right in matched)
    if not before or not after:
        return None
    return max(before, key=lambda pair: (max(mark.end() for mark in pair), -pair[0].line, -pair[1].line))


def overlap(cue, section, flank, marked):
    end = cue.end(marked)
    if end is None or any(mark.start is None for mark in section):
        return "ambiguous", (), 0
    overlaps = []
    uncertain = False
    outside = 0
    for mark in section:
        if mark.role == "wearer" or mark.start >= end:
            continue
        stop = mark.end(marked)
        if stop is None and mark.start < flank.start:
            outside += 1
        elif stop is None:
            uncertain = True
        elif stop > cue.start:
            if mark.role == "other":
                overlaps.append((mark, min(end - mark.start, stop - cue.start)))
            else:
                uncertain = True
    if overlaps:
        return "overlap", tuple(overlaps), outside
    return ("ambiguous" if uncertain else "clean"), (), outside


def target(cue, section):
    if any(mark.start is None for mark in section):
        return "ambiguous", None
    end = cue.end()
    limit = end + HORIZON
    marks = sorted((mark for mark in section if mark.role == "other"),
                   key=lambda mark: (mark.start, mark.line))
    if any(abs(mark.start - end) <= EPS for mark in marks):
        return "ambiguous", None
    later = [mark for mark in marks if mark.start > end]
    first = later[0] if later else None
    cutoff = min(limit, first.start) if first is not None else limit
    if any(mark.role == "unknown" and end < mark.start <= cutoff for mark in section):
        return "ambiguous", None
    if first is None:
        return "unobserved", None
    if abs(first.start - limit) <= EPS:
        return "ambiguous", None
    if first.start > limit:
        return "unobserved", None
    if len(later) > 1 and later[1].start <= limit and later[1].start - first.start <= EPS:
        return "ambiguous", None
    return "observed", first


def separated(cue, mark, marked):
    end = mark.end(marked)
    return (mark.role == "other" and end is not None
            and max(mark.start - cue.end(marked), cue.start - end) > MARGIN)


def eligible(cue, key_counts, labels):
    records = labels.get(cue.key, [])
    matching = [row for row in records
                if row["focal"].strip().casefold() == "true" and row["handv"] in {"a", "i"}]
    if not matching:
        return None, "no_manual_label"
    label = matching[0]["handv"] if len({row["handv"] for row in matching}) == 1 else "?"
    if key_counts[cue.key] != 1 or len(records) != 1 or not cue.key:
        return label, "duplicate_key"
    if cue.role != "wearer":
        return label, "not_wearer"
    if len(cue.clicks) < 3:
        return label, "incomplete_anchor"
    duration = decimal(matching[0]["Duration"])
    if duration is None or duration <= 0 or cue.duration is None or abs(duration - cue.duration) > MILLISECOND:
        return label, "duration_mismatch"
    return label, "eligible"


def examine(sides, key_counts, labels):
    left, right = sides
    cross, choices, degree = links(left, right)
    reverse = {value: key for key, value in cross.items()}
    sections = []
    for side in sides:
        groups = defaultdict(list)
        for mark in side:
            groups[mark.tag, mark.rec].append(mark)
        sections.append(groups)
    for cue in left:
        label, stage = eligible(cue, key_counts, labels)
        if label is None:
            continue
        case = {"date": cue.day, "label": label, "stage": stage, "left": cue.line}
        if stage != "eligible":
            yield case
            continue
        peer = cross.get(cue)
        if peer is None:
            candidates = choices.get(cue, [])
            case["link"] = ("ambiguous" if candidates and
                            (len(candidates) > 1 or degree[candidates[0]] > 1) else "unmatched")
            case["split"] = concatenations(cue, right)
            yield case
            continue
        case["right"] = peer.line
        if peer.role != "wearer":
            case["link"] = "role_disagrees"
            yield case
            continue
        flank = bracket(cue, peer, cross)
        if flank is None:
            case["link"] = "unsupported"
            yield case
            continue
        left_section, right_section = [groups[item.tag, item.rec]
                                       for groups, item in zip(sections, (cue, peer))]
        case["link"] = "supported"
        old, left_overlaps, old_outside = overlap(cue, left_section, flank[0], False)
        diagnostic, _, _ = overlap(cue, left_section, flank[0], True)
        new, right_overlaps, new_outside = overlap(peer, right_section, flank[1], True)
        first_label, first = target(cue, left_section)
        second_label, second = target(peer, right_section)
        case.update(overlap=[old, new], final_click_overlap=diagnostic,
                    target=[first_label, second_label], outside=[old_outside, new_outside])
        case["target_rows"] = [item.line if item else None for item in (first, second)]
        case["verified_overlap_change"] = False
        if old == "overlap" and new == "clean":
            case["verified_overlap_change"] = any(
                margin > MARGIN and (mate := cross.get(mark)) is not None
                and mate.rec == peer.rec and separated(peer, mate, True)
                for mark, margin in left_overlaps
            )
        if new == "overlap" and old == "clean":
            case["verified_overlap_change"] = any(
                margin > MARGIN and (mate := reverse.get(mark)) is not None
                and mate.rec == cue.rec and separated(cue, mate, False)
                for mark, margin in right_overlaps
            )
        case["target_agreement"] = "unresolved"
        if first is not None and second is not None:
            left_mate = cross.get(first)
            right_mate = reverse.get(second)
            if left_mate == second:
                difference = abs((first.start-cue.end()) - (second.start-peer.end()))
                if difference > MARGIN:
                    raise AssertionError("Linked target latency moved by more than 4 ms")
                case["target_agreement"] = "same"
                case["latency_difference_ms"] = float(difference * 1000)
            elif abs(first.start - second.start) > MARGIN:
                case["target_agreement"] = "changed"
                if left_mate is None or left_mate.rec != peer.rec or right_mate is None or right_mate.rec != cue.rec:
                    case["changed_target_link"] = "link_absent"
                elif left_mate.role != "other" or right_mate.role != "other":
                    case["changed_target_link"] = "role_disagrees"
                else:
                    case["changed_target_link"] = "both_nonwearer"
        yield case


def summarize(cases):
    aggregate = Counter()
    dates = defaultdict(Counter)
    labels = defaultdict(Counter)
    cells = defaultdict(Counter)
    target_usage = [Counter(), Counter()]
    latency = []
    for case in cases:
        counts = Counter({case["stage"]: 1})
        link = case.get("link")
        if link:
            counts[link] += 1
        if case.get("split"):
            counts["diagnostic_split"] += 1
        if link == "supported":
            old, new = case["overlap"]
            left_target, right_target = case["target"]
            counts[f"overlap:{old}->{new}"] += 1
            counts[f"target:{left_target}->{right_target}"] += 1
            counts["distant_incomplete_S19A"] += case["outside"][0]
            counts["distant_incomplete_S01"] += case["outside"][1]
            if old != case["final_click_overlap"]:
                counts["S19A_overlap_convention_changed"] += 1
                if old != new and case["final_click_overlap"] == new:
                    counts["overlap_transition_resolved_by_final_click"] += 1
            agreement = case["target_agreement"]
            counts[f"target_agreement:{agreement}"] += 1
            if agreement == "changed":
                counts[f"changed_links:{case['changed_target_link']}"] += 1
            if agreement == "same":
                latency.append(case["latency_difference_ms"])
            if case["verified_overlap_change"]:
                counts["verified_overlap_change"] += 1
            previous_clean = old == "clean" and left_target == "observed"
            alternate_clean = new == "clean" and right_target == "observed"
            counts[f"clean_with_target:{int(previous_clean)}->{int(alternate_clean)}"] += 1
            if previous_clean:
                counts["primary_denominator"] += 1
                if alternate_clean and agreement == "same":
                    counts["primary_portable"] += 1
                elif case["verified_overlap_change"] or agreement == "changed":
                    counts["primary_verified_change"] += 1
                else:
                    counts["primary_unresolved"] += 1
            for tally, row in zip(target_usage, case["target_rows"]):
                if row is not None:
                    tally[row] += 1
        aggregate.update(counts)
        dates[case["date"]].update(counts)
        labels[case["label"]].update(counts)
        cells[f"{case['date']} {case['label']}"].update(counts)
    return {
        "all": aggregate, "date": dates, "label": labels, "date_label": cells,
        "distinct_target_rows": [len(usage) for usage in target_usage],
        "repeated_target_rows": [sum(value > 1 for value in usage.values()) for usage in target_usage],
        "max_linked_latency_difference_ms": max(latency, default=None),
        "leave_one_date_out": {
            day: {key: aggregate[key] - counts[key] for key in (
                "primary_denominator", "primary_portable", "primary_verified_change", "primary_unresolved",
            )} for day, counts in dates.items()
        },
    }


def self_test():
    d = Decimal

    def mark(line, start, role="other", duration=".1", rec="rec"):
        t = d(start)
        return Mark(line, "sw106a", rec, str(line), DATES["sw106a"], role,
                    t, d(duration), (t, t+d(".1"), t+d(".2")), 3)

    a, b, duplicate = mark(1, "1"), mark(2, "1"), mark(3, "1.001")
    assert not links([a], [b, duplicate])[0]
    cue, peer = mark(4, "10", "wearer"), mark(5, "10", "wearer")
    early, late = mark(6, "9"), mark(7, "21")
    assert bracket(cue, peer, {early: early, late: late}) == (early, early)
    assert bracket(cue, peer, {early: early}) is None
    assert bracket(cue, peer, {early: early, late: late, a: mark(8, "11", rec="else")}) is None
    next_a, next_b = mark(9, "11"), mark(10, "11.001")
    assert target(cue, [next_a, next_b]) == ("ambiguous", None)
    assert target(cue, [mark(11, "20.201")]) == ("ambiguous", None)
    assert target(cue, [next_a])[1] == next_a and target(peer, [late])[1] is None
    assert target(peer, [mark(12, "12")])[1].start - next_a.start > MARGIN
    assert overlap(cue, [mark(13, "10.15")], early, False)[0] == "clean"
    assert overlap(cue, [mark(13, "10.15")], early, True)[0] == "overlap"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="*", type=Path)
    parser.add_argument("--cases", type=Path, help="optional private JSON of row-level adjudications")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test and not args.paths:
        self_test()
        print("synthetic checks passed")
        return
    if len(args.paths) != 3:
        parser.error("expected retag, codamd and dialogues CSV paths")
    records = list(examine(*load(args.paths)))
    if args.cases is not None:
        args.cases.write_text(json.dumps(records, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(summarize(records), sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
