"""Independently recount the frozen support decision with exact rational clocks."""
import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction
from itertools import groupby
import hashlib
import json
from math import isclose, log, log1p
from pathlib import Path


SHA = "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"
ACTIVE = ("CAS", "HPS", "MPS")
COPY_FIELDS = ("depth_first", "pitch_first", "pausedur", "ICI_first", "ICI_med")


def number(raw):
    try:
        return Fraction(raw)
    except (ValueError, ZeroDivisionError):
        return None


def unique(rows, field):
    found = {number(row[field]) for row in rows}
    return next(iter(found)) if len(found) == 1 else None


def partitions(rows):
    bound = min((number(row["sfromtot"]) for row in rows if row["ExposureType"] in ACTIVE),
                default=None)
    items = []
    for row in rows:
        t = number(row["sfromtot"])
        d = number(row["duration"])
        n = number(row["ClickN"])
        if d is not None and 0 <= d <= Fraction(1, 10**9) and n == 0:
            if row["ExposureType"] in ACTIVE and (t is None or t < 0):
                return
            continue
        if t is None or t < 0:
            return
        if bound is None or t < bound:
            items.append((t, d, row["label"], row["ExposureType"], n, row))
    items.sort(key=lambda item: item[0])
    marks = []
    for start, copies in groupby(items, key=lambda item: item[0]):
        copies = list(copies)
        if any(item[1] is None or item[1] < 0 for item in copies):
            bound = start
            break
        signatures = {item[1:-1] for item in copies}
        end = start + max(item[1] for item in copies)
        eligible = (len(signatures) == 1 and end > start
                    and copies[0][2] in ("RC", "BUZZ") and copies[0][3] == "BP")
        marks.append((start, end, copies[0][2], copies[0][4], eligible, [item[-1] for item in copies]))

    cluster = []
    right = None
    for mark in marks:
        if right is not None and mark[0] >= right:
            yield cluster
            cluster = []
            right = None
        cluster.append(mark)
        right = mark[1] if right is None else max(right, mark[1])
    if cluster:
        yield cluster


def across_segments(rows):
    segment = []
    exposure_starts = [number(row["sfromtot"]) for row in rows if row["ExposureType"] in ACTIVE]
    ends = [number(row["sfromtot"]) for row in rows if number(row["duration"]) is None or
            number(row["duration"]) < 0]
    ends = [t for t in exposure_starts + ends if t is not None and t >= 0]
    cutoff = min(ends, default=None)
    for block in partitions(rows):
        start, end, _, _, eligible, _ = block[0]
        good = len(block) == 1 and eligible and (cutoff is None or end <= cutoff)
        if segment and (not good or start - segment[-1][1] > 300):
            yield segment
            segment = []
        if good:
            segment.append(block[0])
    if segment:
        yield segment


def regular_interval(mark, field):
    value = unique(mark[-1], field)
    if (mark[3] is not None and mark[3] >= 2 and value is not None
            and Fraction(1, 5) <= value <= Fraction(5, 2) and value <= mark[1] - mark[0]):
        return value
    return None


def recount(source):
    with source.open("rb") as raw:
        assert hashlib.file_digest(raw, "sha256").hexdigest() == SHA, "input hash"
    with source.open(encoding="utf-8-sig", newline="") as raw:
        rows = list(csv.DictReader(raw))
    rows.sort(key=lambda row: row["ind"])
    events = {}
    counters = Counter()
    gap_splits = Counter()
    for tag, tag_rows in groupby(rows, key=lambda row: row["ind"]):
        for segment in across_segments(list(tag_rows)):
            for i, (previous, anchor) in enumerate(zip(segment, segment[1:]), start=1):
                if previous[2] != "BUZZ" or anchor[2] != "RC":
                    continue
                counters["buzz_rc_candidates"] += 1
                gap = anchor[0] - previous[1]
                pause = unique(previous[-1], "pausedur")
                if not 0 < gap <= 60:
                    counters["gap_or_clock"] += 1
                    gap_splits["touching"] += gap == 0
                    gap_splits["over_60"] += gap > 60
                    assert gap >= 0
                    continue
                if pause is None or abs(gap - pause) > Fraction(1, 10):
                    counters["gap_or_clock"] += 1
                    gap_splits["clock_mismatch"] += 1
                    continue
                depth_a = unique(anchor[-1], "depth_first")
                depth_b = unique(previous[-1], "depth_first")
                if depth_a is None or depth_b is None or min(depth_a, depth_b) < 200:
                    counters["depth"] += 1
                    continue
                for prior in reversed(segment[:i-1]):
                    pace = regular_interval(prior, "ICI_med") if prior[2] == "RC" else None
                    if pace is not None:
                        break
                else:
                    pace = None
                depth_p = unique(prior[-1], "depth_first") if pace is not None else None
                if depth_p is None:
                    counters["prior_rc"] += 1
                    continue
                pitch = unique(anchor[-1], "pitch_first")
                if pitch is None:
                    counters["anchor_pitch"] += 1
                    continue
                target = regular_interval(anchor, "ICI_first")
                if target is None:
                    counters["target_interval"] += 1
                    continue
                counters["eligible"] += 1
                x = (depth_a, pitch, depth_a - depth_b, (depth_b - depth_p) / (previous[0] - prior[0]),
                     log1p(anchor[0] - segment[0][0]), log1p(previous[1] - previous[0]),
                     log(pace), log1p(gap))
                events[tag, anchor[0]] = (previous[0], prior[0], x, log(target))
    return events, counters, gap_splits


def repeated_starts(source, private_path, scorer_audit):
    """Reconcile surplus raw rows with the frozen timeline and keep locators off-tree."""
    with source.open(encoding="utf-8-sig", newline="") as raw:
        rows = list(enumerate(csv.DictReader(raw), start=2))
    by_tag = defaultdict(list)
    for record, row in rows:
        by_tag[row["ind"]].append((record, row))

    totals = Counter()
    reasons = Counter()
    locators = []
    for tag, entries in sorted(by_tag.items()):
        tag_rows = [row for _, row in entries]
        cutoff = min((number(row["sfromtot"]) for row in tag_rows
                      if row["ExposureType"] in ACTIVE), default=None)
        blocks = {mark[0]: len(block) for block in partitions(tag_rows) for mark in block}
        survives = {mark[0] for segment in across_segments(tag_rows) for mark in segment}
        groups = defaultdict(list)
        for record, row in entries:
            groups[number(row["sfromtot"])].append((record, row))
        for start, group in sorted(groups.items()):
            if len(group) == 1:
                continue
            surplus = len(group) - 1
            totals["groups"] += 1
            totals["surplus"] += surplus
            nonempty = defaultdict(list)
            empty = []
            for record, row in group:
                duration = number(row["duration"])
                count = number(row["ClickN"])
                if duration is not None and 0 <= duration <= Fraction(1, 10**9) and count == 0:
                    empty.append(record)
                else:
                    nonempty[duration, row["label"], row["ExposureType"], count].append((record, row))

            record_groups = [[record for record, _ in copies] for copies in nonempty.values()]
            disagreed = sorted({
                field
                for copies in nonempty.values() if len(copies) > 1
                for field in (*COPY_FIELDS, "nextLabel")
                if len({row[field] if field == "nextLabel" else number(row[field])
                        for _, row in copies}) > 1
            })
            if cutoff is not None and start >= cutoff:
                totals["cutoff_surplus"] += surplus
                reason = "at_or_after_first_active_sonar"
            else:
                remaining = sum(map(len, nonempty.values()))
                totals["empty_surplus"] += surplus - max(0, remaining - 1)
                totals["copy_surplus"] += remaining - len(nonempty)
                totals["collision_surplus"] += max(0, len(nonempty) - 1)
                if not nonempty:
                    reason = "all_rows_empty"
                elif len(nonempty) > 1:
                    reason = "same_start_collision"
                elif blocks.get(start, 0) > 1:
                    reason = "overlap_barrier"
                elif start in survives:
                    reason = "retained_mark"
                elif next(iter(nonempty))[2] != "BP":
                    reason = "non_bp_barrier"
                else:
                    reason = "outside_usable_timeline"
                if remaining > len(nonempty):
                    reasons[f"copy_{reason}"] += 1
                    reasons["copy_next_label_disagreement"] += "nextLabel" in disagreed
            reasons[reason] += 1
            locators.append({
                "tag": tag,
                "start_seconds": str(start),
                "source_records": [record for record, _ in group],
                "empty_records": empty,
                "same_signature_record_groups": record_groups,
                "disagreed_fields": disagreed,
                "timeline_disposition": reason,
            })
    assert totals["surplus"] == sum(totals[key] for key in (
        "cutoff_surplus", "empty_surplus", "copy_surplus", "collision_surplus"
    ))
    assert totals["copy_surplus"] == scorer_audit["duplicate_surplus"]
    assert reasons["same_start_collision"] == scorer_audit["collision"]
    private_path.write_text(json.dumps({
        "locator_convention": "One-based CSV record number, including the header as record 1",
        "input_sha256": SHA,
        "starts": locators,
    }, indent=2) + "\n", encoding="utf-8")
    print("REPEATED_STARTS " + " ".join(f"{key}={totals[key]}" for key in (
        "groups", "surplus", "copy_surplus", "empty_surplus", "cutoff_surplus", "collision_surplus"
    )))
    print("REPEAT_DISPOSITIONS " + " ".join(f"{key}={reasons[key]}" for key in (
        "retained_mark", "overlap_barrier", "all_rows_empty", "at_or_after_first_active_sonar",
        "non_bp_barrier", "outside_usable_timeline", "copy_retained_mark", "copy_overlap_barrier",
        "copy_non_bp_barrier", "copy_next_label_disagreement"
    )))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("predictions", type=Path)
    parser.add_argument("--repeated-starts", type=Path, metavar="PRIVATE_JSON")
    args = parser.parse_args()
    events, counts, gap_splits = recount(args.source)
    original = json.loads(args.predictions.read_text(encoding="utf-8"))
    cases = {(case["tag"], Fraction(case["start"])): case for case in original["cases"]}
    assert cases.keys() == events.keys(), "eligible opportunity disagreement"
    for key, (buzz_start, prior_start, x, y) in events.items():
        row = cases[key]
        assert Fraction(row["buzz_start"]) == buzz_start
        assert Fraction(row["previous_rc_start"]) == prior_start
        assert all(isclose(a, b, rel_tol=1e-12, abs_tol=1e-12) for a, b in zip(row["x"], x, strict=True))
        assert isclose(row["y"], y, rel_tol=1e-12, abs_tol=1e-12)
    source_counts = sum((Counter(audit) for audit in original["audit"].values()), Counter())
    for key in ("buzz_rc_candidates", "gap_or_clock", "depth", "prior_rc",
                "anchor_pitch", "target_interval", "eligible"):
        assert counts[key] == source_counts[key], f"attrition mismatch: {key}"
    per_date = Counter(tag[:-1] for tag, _ in events)
    supported = [value for value in per_date.values() if value >= 10]
    assert len(supported) < 6 or sum(supported) < 100, "cannot verify a scored archive"
    assert original["summary"]["verdict"] == "INCONCLUSIVE_SUPPORT"
    assert original["summary"]["small_dates"] == {key: n for key, n in per_date.items() if n < 10}
    assert not original["summary"]["days"]
    assert all("base_error" not in case and "added_error" not in case for case in cases.values())
    print(f"CHECK_PASS eligible={len(events)} dates_with_eligible={len(per_date)} "
          f"dates_at_least_10={len(supported)} anchors_on_those_dates={sum(supported)}")
    print("GAP_REFUSALS " + " ".join(f"{key}={value}" for key, value in sorted(gap_splits.items())))
    print("DATE_COUNTS " + json.dumps(dict(sorted(per_date.items()))))
    if args.repeated_starts:
        repeated_starts(args.source, args.repeated_starts, source_counts)


if __name__ == "__main__":
    main()
