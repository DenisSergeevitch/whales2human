"""Reconstruct the warning time of archived S299R search-train summaries."""

import argparse
from collections import Counter, defaultdict
import csv
from decimal import Decimal, InvalidOperation, localcontext
from fractions import Fraction
import hashlib
import json
from pathlib import Path
from statistics import median

DIGEST = "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"
TAGS = {
    "sw16_126a", "sw16_130a", "sw16_131a", "sw16_134a", "sw16_134b",
    "sw16_135a", "sw16_136a", "sw17_180a", "sw17_182a", "sw17_182b",
    "sw17_184a", "sw17_186a", "sw17_186b", "sw17_188a", "sw17_191a",
}
LABELS = ("BUZZ", "RC")
SONAR = {"CAS", "HPS", "MPS"}
PARENT_FIELDS = (
    "depth_last", "vspeed_mean", "pitch_mean", "odba_rms", "fluken",
    "duration", "ICI_med", "ICI_first", "zpeak0",
)


def number(text):
    try:
        value = Decimal(text)
    except InvalidOperation:
        return None
    return value if value.is_finite() else None


def load(source):
    if hashlib.sha256(source.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("S299R SHA-256 mismatch")
    by_tag = defaultdict(list)
    with source.open(newline="", encoding="utf-8") as stream:
        for index, raw in enumerate(csv.DictReader(stream), 1):
            if raw["ind"] not in TAGS:
                continue
            row = raw | {key: number(raw[key]) for key in (
                *PARENT_FIELDS, "sfromtot", "ClickN",
            )}
            row["index"] = index
            row["mark"] = tuple(row[key] for key in (
                "sfromtot", "duration", "label", "ExposureType", "ClickN",
            ))
            by_tag[row["ind"]].append(row)
    if set(by_tag) != TAGS:
        raise ValueError("Expected 15 pinned deployment tags")
    return by_tag


def eligible(row, cutoff):
    return (
        row["ExposureType"] == "BP"
        and row["label"] == "RC"
        and row["nextLabel"] in LABELS
        and row["sfromtot"] is not None
        and row["sfromtot"] < cutoff
        and all(row[key] is not None for key in PARENT_FIELDS)
        and row["duration"] > 0
        and all(Decimal(".20") <= row[key] <= Decimal("2.50")
                for key in ("ICI_first", "ICI_med"))
    )


def end(mark):
    start, duration = mark[:2]
    if start is None or duration is None or duration <= 0:
        return None
    return start + duration


def classify(anchor, cutoff, slots, index, earlier_overlap, unknown_start):
    start = anchor[0]
    finish = end(anchor)
    if finish is None:
        return "invalid_anchor", None
    if unknown_start:
        return "unknown_start", None
    if len(slots[index]) != 1:
        return "anchor_collision", None
    if earlier_overlap:
        return "earlier_overlap", None
    if index + 1 == len(slots):
        return "no_successor", None
    if len(slots[index + 1]) != 1:
        return "successor_collision", None
    successor, = slots[index + 1]
    target_end = end(successor)
    if target_end is None:
        return "invalid_successor", None
    if successor[0] < finish:
        return "successor_overlap", None
    if successor[2] not in LABELS:
        return "unknown_label", None
    if successor[2] != anchor[5]:
        return "label_disagreement", None
    if successor[3] != "BP" or max(start, successor[0]) >= cutoff or max(finish, target_end) > cutoff:
        return "outside_baseline", None
    return "resolved", successor[0] - finish


def reconstruct(by_tag):
    decisions = []
    accounting = Counter()
    for tag, rows in sorted(by_tag.items()):
        cutoff = min(
            (row["sfromtot"] for row in rows if row["ExposureType"] in SONAR
             and row["sfromtot"] is not None),
            default=Decimal("Infinity"),
        )
        marks = defaultdict(set)
        copies = Counter()
        unknown_start = False
        for row in rows:
            mark = row["mark"]
            start, duration, _, _, count = mark
            if duration is not None and 0 <= duration <= Decimal("0.000000001") and count == 0:
                accounting["empty_marks"] += 1
                continue
            if start is None:
                unknown_start = True
                accounting["nonfinite_start"] += 1
                continue
            copies[mark] += 1
            marks[start].add(mark)
        accounting["duplicate_marks"] += sum(count - 1 for count in copies.values())

        starts = sorted(marks)
        slots = [marks[start] for start in starts]
        positions = {start: index for index, start in enumerate(starts)}
        earlier = {}
        latest_end = Decimal("-Infinity")
        invalid_end = False
        for start in starts:
            earlier[start] = invalid_end or latest_end > start
            for mark in marks[start]:
                finish = end(mark)
                if finish is None:
                    invalid_end = True
                else:
                    latest_end = max(latest_end, finish)

        parent_seen = set()
        for row in rows:
            if not eligible(row, cutoff):
                continue
            label = row["nextLabel"]
            anchor = (*row["mark"], label)
            key = (*anchor, row["ICI_first"], row["ICI_med"])
            duplicate = key in parent_seen
            parent_seen.add(key)
            start = row["sfromtot"]
            index = positions.get(start)
            if index is None or row["mark"] not in slots[index]:
                reason, gap = "invalid_anchor", None
            else:
                reason, gap = classify(anchor, cutoff, slots, index, earlier[start], unknown_start)
            decisions.append((row["index"], tag[:-1], label, duplicate, reason, gap))
    return sorted(decisions), accounting


def stats(rows):
    gaps = sorted(row[-1] for row in rows if row[-1] is not None)
    result = {
        "n": len(rows),
        "unresolved": len(rows) - len(gaps),
        "on_time": sum(gap >= 1 for gap in gaps),
        "late": sum(gap < 1 for gap in gaps),
        "exactly_zero": gaps.count(Decimal(0)),
        "positive": sum(gap > 0 for gap in gaps),
        "two_seconds": sum(gap >= 2 for gap in gaps),
        "stress_minus_0.2": sum(gap >= Decimal("1.2") for gap in gaps),
        "stress_plus_0.2": sum(gap >= Decimal("0.8") for gap in gaps),
        "min_seconds": float(gaps[0]) if gaps else None,
        "median_seconds": float(median(gaps)) if gaps else None,
        "max_seconds": float(gaps[-1]) if gaps else None,
    }
    if rows:
        result["bounds"] = [
            str(Fraction(result["on_time"], len(rows))),
            str(Fraction(result["on_time"] + result["unresolved"], len(rows))),
        ]
    return result


def summarize(decisions, accounting):
    out = {"accounting": dict(accounting), "labels": {}}
    groups = sorted({row[1] for row in decisions})
    for label in LABELS:
        rows = [row for row in decisions if row[2] == label]
        by_group = {group: stats([row for row in rows if row[1] == group]) for group in groups}
        nonempty = [info for info in by_group.values() if info["n"]]
        out["labels"][label] = {
            "pooled": stats(rows),
            "unique_parent": stats([row for row in rows if not row[3]]),
            "categories": dict(sorted(Counter(row[4] for row in rows).items())),
            "by_group": by_group,
            "equal_group_bounds": [
                str(sum(Fraction(info["bounds"][edge]) for info in nonempty) / len(nonempty))
                for edge in range(2)
            ],
            "leave_one_group_out": {
                group: stats([row for row in rows if row[1] != group])["bounds"] for group in groups
            },
        }
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--private-details", type=Path, help="local JSON file with case locators")
    options = parser.parse_args()
    with localcontext() as context:
        context.prec = 80
        decisions, accounting = reconstruct(load(options.source))
        summary = summarize(decisions, accounting)
    if options.private_details is not None:
        local_rows = [(*row[:-1], str(row[-1]) if row[-1] is not None else None) for row in decisions]
        with options.private_details.open("x", encoding="utf-8") as output:
            json.dump(local_rows, output, indent=2)
            output.write("\n")
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
