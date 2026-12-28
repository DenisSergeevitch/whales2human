"""Matched, minute-resolution dive-end risk sets for two spent Bahamas pairs."""
import argparse
import csv
import hashlib
import json
from collections import Counter
from dataclasses import dataclass, replace
from datetime import datetime
from pathlib import Path

DIGEST = "f91db731fad20c6118d8bfb57067253fad2b2dc7a5182c54ecbc4c087cfc0ef5"
GROUPS = (
    ("2012", ("111665", "111666"), "04/28/2012", "05/03/2012"),
    ("2013", ("111671", "111673"), "06/03/2013", "06/06/2013"),
)
DIRECTIONS = {"post": 2, "lead": -7}


def minute(value):
    stamp = datetime.strptime(value, "%m/%d/%Y %H:%M")
    return stamp.toordinal() * 1440 + stamp.hour * 60 + stamp.minute


@dataclass(frozen=True)
class Dive:
    start: int
    end: int
    depth: float | None


@dataclass
class Track:
    dives: list
    blocks: list

    def covers(self, start, end):
        return any(left <= start <= end <= right for left, right in self.blocks)

    def ongoing(self, issue):
        if not self.covers(issue, issue):
            return None, "issue_coverage"
        active = [dive for dive in self.dives if dive.start <= issue < dive.end]
        if not active:
            return None, "no_ongoing_dive"
        if len(active) > 1:
            return None, "conflicting_dives"
        dive = active[0]
        if dive.start == issue:
            return None, "start_at_issue"
        if not self.covers(dive.start, issue):
            return None, "dive_start_coverage"
        return dive, None

    def history(self, current):
        dives = [
            dive for dive in self.dives
            if dive.end < current.start and self.covers(dive.start, dive.end)
        ]
        if not dives:
            return None
        last = max(dives, key=lambda dive: (dive.end, dive.start))
        return last.end - last.start

    def outcome(self, current, issue):
        horizon = issue + 5
        limit = min(current.end, horizon)
        starts = [
            dive.start for dive in self.dives
            if dive is not current and issue < dive.start <= limit
        ]
        if starts:
            return None, "conflicting_start"
        if not self.covers(issue, limit):
            return None, "followup_coverage"
        if current.end <= horizon:
            if sum(dive.end == current.end for dive in self.dives) > 1:
                return None, "conflicting_end"
            return 1, None
        return 0, None


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("BEHAV.csv SHA-256 differs from the frozen input")
    tags = {tag for _, pair, _, _ in GROUPS for tag in pair}
    rows = {tag: set() for tag in tags}
    duplicates = Counter()
    with path.open(newline="", encoding="utf-8-sig") as source:
        for row in csv.DictReader(source):
            tag, kind = row["Ptt"], row["What"]
            if tag not in tags or kind not in {"Dive", "Message"}:
                continue
            start, end = minute(row["Start"]), minute(row["End"])
            if end < start:
                raise ValueError("Selected row has an endpoint before its start")
            depth = row["DepthMin"]
            depth = float(depth) if kind == "Dive" and depth not in {"", "NA"} else None
            item = kind, start, end, depth
            if item in rows[tag]:
                duplicates[tag] += 1
            rows[tag].add(item)
    return rows, duplicates


def build(rows, lower, upper, shift, bridge):
    dives, messages = [], []
    for kind, start, end, depth in rows:
        start, end = start + shift, end + shift
        if kind == "Dive" and lower <= start < upper:
            dives.append(Dive(start, end, depth))
        if kind == "Message" and start < upper and end >= lower:
            messages.append((max(start, lower), min(end, upper - 1)))
    blocks = []
    for start, end in sorted(messages):
        if blocks and start <= blocks[-1][1] + bridge:
            blocks[-1] = (blocks[-1][0], max(end, blocks[-1][1]))
        else:
            blocks.append((start, end))
    dives.sort(key=lambda dive: (dive.start, dive.end, dive.depth or 0))
    return Track(dives, blocks)


def history_difference(first, second):
    if first is None or second is None:
        return 0 if first is second else None
    amount = abs(first - second)
    return amount if amount <= 10 else None


def features(a, b, a_dive, issue):
    b_dive, problem = b.ongoing(issue)
    if problem:
        return None, problem
    return (b_dive, issue - b_dive.start, a.history(a_dive), b.history(b_dive)), None


def prefix_check(a, b, a_dive, b_dive, issue, predictor):
    # Alter future ends and replace future starts while retaining the local issue prefix.
    def alter(track):
        dives = [
            replace(dive, end=issue + 1000 + index, depth=None) if dive.end > issue else dive
            for index, dive in enumerate(track.dives) if dive.start <= issue
        ]
        dives.append(Dive(issue + 1, issue + 2, None))
        return Track(dives, track.blocks)

    changed_a, changed_b = alter(a), alter(b)
    changed, error = features(changed_a, changed_b, a_dive, issue)
    if error or changed[0].start != b_dive.start or changed[1:] != predictor[1:]:
        raise AssertionError("Post-issue changes altered issue features")
    boundary = Track([replace(dive, end=issue) if dive is b_dive else dive for dive in b.dives], b.blocks)
    if boundary.ongoing(issue)[0] is not None:
        raise AssertionError("Endpoint at issue did not remove the ongoing dive")


def select(a, b, offset, lower, upper):
    selected = []
    for cue in a.dives:
        if not lower <= cue.end < upper or cue.depth is None or cue.depth < 200:
            continue
        issue = cue.end + offset
        record = {"cue": cue.end, "issue": issue}
        selected.append(record)
        if not lower <= issue < upper:
            record["failure"] = "issue_outside_band"
            continue
        if offset > 0:
            if not a.covers(cue.start, issue):
                record["failure"] = "a_issue_coverage"
                continue
            if sum(dive.end == cue.end for dive in a.dives) > 1 or any(
                dive is not cue and dive.start < cue.end < dive.end for dive in a.dives
            ):
                record["failure"] = "a_conflicting_cue"
                continue
        elif a.ongoing(issue)[0] is not cue:
            record["failure"] = "a_not_ongoing_on_cue_dive"
            continue
        case, problem = features(a, b, cue, issue)
        if problem:
            record["failure"] = "b_" + problem
            continue
        prefix_check(a, b, cue, case[0], issue, case)
        candidates = []
        for donor in a.dives:
            other = donor.start + issue - cue.start
            if donor is cue or other // 1440 != issue // 1440 or abs(other - issue) > 360:
                continue
            if a.ongoing(other)[0] is not donor:
                continue
            control, problem = features(a, b, donor, other)
            if problem or control[0] is case[0] or abs(control[1] - case[1]) > 5:
                continue
            da = history_difference(control[2], case[2])
            db = history_difference(control[3], case[3])
            if da is None or db is None:
                continue
            key = abs(control[1] - case[1]), da + db, abs(other - issue), other, donor.start
            candidates.append((key, donor, control))
        if not candidates:
            record["failure"] = "unmatched"
            continue
        key, donor, control = min(candidates, key=lambda item: item[0])
        other = key[3]
        prefix_check(a, b, donor, control[0], other, control)
        record.update(control=other, control_start=donor.start, case_b_start=case[0].start,
                      control_b_start=control[0].start, comparison=(case[0], control[0], donor))
    return selected


def label(track, selected):
    for record in selected:
        if "comparison" not in record:
            continue
        case, control, donor = record.pop("comparison")
        record["case"], record["case_missing"] = track.outcome(case, record["issue"])
        record["match"], record["match_missing"] = track.outcome(control, record["control"])
        record["crossover"] = record["control"] < donor.end <= record["control"] + 5


def summarize(rows):
    failures = Counter(row["failure"] for row in rows if "failure" in row)
    matched = [row for row in rows if "case" in row]
    table = Counter(f'{row["case"]}{row["match"]}' for row in matched
                    if row["case"] is not None and row["match"] is not None)
    complete = sum(table.values())
    low = sum((row["case"] or 0) - (1 if row["match"] is None else row["match"]) for row in matched)
    high = sum((1 if row["case"] is None else row["case"]) - (row["match"] or 0) for row in matched)
    return {
        "candidates": len(rows),
        "failures": dict(failures),
        "matched": len(matched),
        "controls": len({(row["from"], row["control"], row["control_start"]) for row in matched}),
        "crossovers": sum(row["crossover"] for row in matched),
        "complete": complete,
        "cells": {cell: table[cell] for cell in ("00", "01", "10", "11")},
        "missing_cases": dict(Counter(row["case_missing"] for row in matched if row["case_missing"])),
        "missing_controls": dict(Counter(row["match_missing"] for row in matched if row["match_missing"])),
        "difference_pp": None if not complete else 100 * (table["10"] - table["01"]) / complete,
        "bounds_pp": None if not matched else [100 * low / len(matched), 100 * high / len(matched)],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--cases", type=Path, help="optional private event table")
    args = parser.parse_args()
    raw, duplicates = read(args.input)
    cases, report = [], {"duplicates": dict(duplicates), "analyses": {}}
    for name, shift, bridge in (("strict", 0, 0), ("bridge", 0, 2), ("minus_1", -1, 0), ("plus_1", 1, 0)):
        settings = report["analyses"][name] = {}
        for group, pair, start, end in GROUPS:
            lo, hi = minute(start + " 00:00"), minute(end + " 00:00")
            tracks = [build(raw[tag], lo, hi, index * shift, bridge) for index, tag in enumerate(pair)]
            coverage = {}
            for tag, track in zip(pair, tracks):
                minutes = sum(end - start for start, end in track.blocks)
                coverage[tag] = {"minutes": minutes, "fraction": minutes / (hi - lo)}
            settings[group] = {"message_coverage": coverage, "band_minutes": hi - lo}
            for arm, offset in DIRECTIONS.items():
                combined, directions = [], {}
                for index, tag in enumerate(pair):
                    a, b = tracks[index], tracks[1 - index]
                    rows = select(a, b, offset, lo, hi)
                    label(b, rows)
                    for row in rows:
                        row.update(setting=name, group=group, arm=arm, **{"from": tag})
                    directions[tag] = summarize(rows)
                    combined.extend(rows)
                settings[group][arm] = {"overall": summarize(combined), "directions": directions}
                cases.extend(combined)
    if args.cases:
        args.cases.write_text(json.dumps(cases, indent=2) + "\n", encoding="utf-8")
    for name, settings in report["analyses"].items():
        settings["combined"] = {}
        for arm in DIRECTIONS:
            pooled = summarize([row for row in cases if row["setting"] == name and row["arm"] == arm])
            estimates = [settings[group][arm]["overall"]["difference_pp"] for group, _, _, _ in GROUPS]
            mean = None if None in estimates else sum(estimates) / len(estimates)
            settings["combined"][arm] = {"pooled": pooled, "equal_encounter_difference_pp": mean}
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
