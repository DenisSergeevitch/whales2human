"""Replay the frozen wearer-clock test on a local S19A CSV."""
import argparse
import csv
import hashlib
import json
import math
import random
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path
from statistics import mean, median


DIGEST = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
ROSTER = dict(zip(
    ("sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a",
     "sw091b", "sw097a", "sw100b", "sw103a", "sw115b", "sw133a", "sw134a"),
    ("2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02", "2015-03-19",
     "2015-03-26", "2015-03-31", "2015-04-01", "2015-04-07", "2015-04-10",
     "2016-04-12", "2016-04-24", "2016-05-12", "2016-05-13"),
    strict=True,
))
ALTERNATES = {"sw119a": "sw119b", "sw090a": "sw090b", "sw091b": "sw091a"}
MONTHS = {"מרץ": 3, "מאי": 5}
UNKNOWN = {"", "nan", "null", "none"}


@dataclass(frozen=True)
class Mark:
    line: int
    tag: str
    day: str
    rec: str
    bout: str
    start: float | None
    role: int | None
    focal: int | None
    identity: int | None
    count: int | None
    kind: str
    gaps: tuple
    clicks: tuple

    @property
    def end(self):
        return self.clicks[-1] if self.clicks else None

    @property
    def wearer(self):
        return self.focal == self.role == 1

    @property
    def other(self):
        return self.focal == 0 and self.role is not None and self.role >= 2


@dataclass(frozen=True)
class Opportunity:
    anchor: Mark
    first: Mark
    previous: Mark
    gap: float
    slope: float
    role: int
    freshness: bool
    wearer_count: int
    other_count: int
    recency: float

    @property
    def issue(self):
        return self.anchor.start + 0.5 * self.gap

    @property
    def horizon(self):
        return self.anchor.start + 3.25 * self.gap

    @property
    def group(self):
        if self.anchor.day == "2015-04-01":
            return "2015-03-31"
        return self.anchor.day

    @property
    def line(self):
        return self.anchor.line


def number(value):
    try:
        result = float(value)
    except (ValueError, TypeError):
        return None
    return result if math.isfinite(result) else None


def integer(value):
    result = number(value)
    if result is not None and result.is_integer():
        return int(result)
    return None


def clean(value):
    value = value.strip()
    return "" if value.lower() in UNKNOWN else value


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("S19A input checksum mismatch")
    wanted = ROSTER.keys() | set(ALTERNATES.values())
    tag_days = dict(ROSTER) | {tag: ROSTER[base] for base, tag in ALTERNATES.items()}
    tags = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as file:
        for line, row in enumerate(csv.DictReader(file), 2):
            tag = clean(row["Tag"])
            if tag not in wanted:
                continue
            day, month, year = row["Date"].strip().split("-")
            month = MONTHS[month] if month in MONTHS else int(month)
            supplied = date(int(year), month, int(day))
            decoded = date(int(year), 1, 1) + timedelta(days=int(tag[2:-1]) - 1)
            if supplied != decoded or supplied.isoformat() != tag_days[tag]:
                raise ValueError(f"Unexpected date on line {line}")
            start = number(row["TsTo"])
            count = integer(row["nClicks"])
            gaps = ()
            clicks = ()
            if count is not None and 4 <= count <= 41 and start is not None:
                values = tuple(number(row[f"ICI{i}"]) for i in range(1, count))
                if all(value is not None and value > 0 for value in values):
                    gaps = values
                    clicks = (start,) + tuple(start + sum(gaps[:i]) for i in range(1, count))
            tags[tag].append(Mark(
                line, tag, decoded.isoformat(), clean(row["REC"]), clean(row["Bout"]),
                start, integer(row["Whale"]), integer(row["Focal"]), integer(row["IDN"]),
                count, clean(row["guy_coda_type"]), gaps, clicks,
            ))
    if tags.keys() != wanted:
        raise ValueError("Unexpected input tag roster")
    return tags


def group_key(row):
    return row.tag, row.rec, row.bout


def clock_history(anchor, prior, wearers):
    if len(wearers) < 3 or any(not row.kind or not row.clicks for row in prior):
        return None
    first, previous, last = prior
    if len({(row.kind, row.count) for row in prior}) != 1:
        return None
    first_gap = previous.start - first.start
    second_gap = last.start - previous.start
    low, high = sorted((first_gap, second_gap))
    if low < 2 or high > 10 or high / low > 1.25:
        return None
    if first.end >= previous.start or previous.end >= last.start:
        return None
    gap = (first_gap + second_gap) / 2
    if anchor.end > anchor.start + 0.5 * gap - 0.15:
        return None
    return gap, (second_gap - first_gap) / gap


def assess_issue(rows, prior, wearers):
    first, previous, anchor = prior
    clock = clock_history(anchor, prior, wearers)
    if clock is None:
        return "no_regular_clock", None
    gap, slope = clock
    issue = anchor.start + 0.5 * gap
    window = [row for row in rows if first.start <= row.start <= issue]
    recent = [row for row in rows if anchor.start - 3 * gap <= row.start < anchor.start]
    if any(not (row.wearer or row.other) for row in window):
        return "unknown_role_at_issue", None
    if anchor.rec == "sw061b00" and any(row.other and row.role == 2 for row in recent + window):
        return "flagged_role", None
    if any(row.other and row.start <= anchor.start and
           ((row.end is not None and row.end >= anchor.start) or
            (row.end is None and row.start >= min(first.start, anchor.start - 3 * gap)))
           for row in rows):
        return "nonwearer_active_or_unknown_at_anchor", None
    recent_others = [row for row in recent if row.other and row.clicks]
    if not recent_others:
        return "no_recent_reference_role", None
    reference = recent_others[-1]
    after = [row for row in window if row.start > anchor.start]
    fresh = bool(after)
    if fresh:
        if len(after) != 1:
            return "competing_starts_at_issue", None
        cue = after[0]
        if not cue.other or cue.role != reference.role:
            return "wrong_cue_role_or_wearer_underway", None
        if cue.end is None or cue.start <= anchor.end + 0.15 or cue.end + 0.15 >= issue:
            return "timing_or_cue_mark_failure", None
        if any(abs(left - right) <= 0.002 for row in window if row != cue
               for left in row.clicks for right in cue.clicks):
            return "competing_clicks", None
    return "fresh" if fresh else "control", Opportunity(
        anchor, first, previous, gap, slope, reference.role, fresh,
        sum(row.wearer and bool(row.clicks) for row in recent), len(recent_others),
        (anchor.start - reference.start) / gap,
    )


def issue_all(tags):
    counts = Counter()
    history = []
    kept = []
    for tag in ROSTER:
        source = tags[tag]
        identities = {row.identity for row in source if row.wearer}
        if len(identities) != 1 or any(value is None or value <= 0 or value == 9999 for value in identities):
            history.extend((row.line, "tag_identity_excluded") for row in source)
            counts["tag_identity_excluded"] += 1
            continue
        groups = defaultdict(list)
        for row in source:
            groups[group_key(row)].append(row)
        issued = []
        for (_, rec, bout), rows in groups.items():
            if not rec or not bout or any(row.start is None for row in rows):
                history.extend((row.line, "group_missing_fields") for row in rows)
                counts["group_missing_fields"] += 1
                continue
            if len({row.start for row in rows}) != len(rows):
                history.extend((row.line, "group_tied_start") for row in rows)
                counts["group_tied_start"] += 1
                continue
            rows.sort(key=lambda row: row.start)
            wearers = [row for row in rows if row.wearer]
            for index, anchor in enumerate(wearers):
                if index < 2:
                    history.append((anchor.line, "no_regular_clock"))
                    counts["no_regular_clock"] += 1
                    continue
                prior = wearers[index - 2:index + 1]
                reason, item = assess_issue(rows, prior, wearers[:index + 1])
                counts[reason] += 1
                history.append((anchor.line, reason))
                if item is not None:
                    stopped_rows = [row for row in rows if row.start <= item.issue]
                    truncated_reason, truncated_item = assess_issue(stopped_rows, prior, wearers[:index + 1])
                    if truncated_reason != reason or truncated_item != item:
                        raise ValueError(f"Forecast depends on future at line {anchor.line}")
                    issued.append(item)
        last = -math.inf
        for item in sorted(issued, key=lambda entry: (entry.issue, entry.line)):
            if item.issue > last:
                kept.append(item)
                last = item.horizon
            else:
                counts["overlapping_window"] += 1
                history.append((item.line, "overlapping_window"))
    return kept, counts, history


def match_distance(target, control):
    if group_key(target.anchor) != group_key(control.anchor):
        return None
    if (target.role, target.anchor.kind, target.anchor.count) != (control.role, control.anchor.kind, control.anchor.count):
        return None
    ratio = control.gap / target.gap
    slope = abs(target.slope - control.slope)
    elapsed = abs(target.anchor.start - control.anchor.start)
    wearer_count = abs(target.wearer_count - control.wearer_count)
    other_count = abs(target.other_count - control.other_count)
    recency = abs(target.recency - control.recency)
    if not 0.8 <= ratio <= 1.25 or slope > 0.20 or elapsed > 30:
        return None
    if wearer_count > 2 or other_count > 2 or recency > 0.5:
        return None
    return abs(math.log(ratio)) + slope + elapsed / 30 + (wearer_count + other_count) / 2 + recency / 0.5


def match(opportunities):
    controls = {item.line: item for item in opportunities if not item.freshness}
    pairs = []
    targets = sorted((item for item in opportunities if item.freshness),
                     key=lambda item: (item.anchor.day, item.anchor.start, item.line))
    for target in targets:
        candidates = []
        for control in controls.values():
            distance = match_distance(target, control)
            if distance is not None:
                candidates.append((distance, control.anchor.start, control.line))
        if candidates:
            _, _, control_line = min(candidates)
            pairs.append((target, controls.pop(control_line)))
    return pairs


def within(item, row, beat):
    return item.anchor.start + (beat - 0.25) * item.gap <= row.start <= item.anchor.start + (beat + 0.25) * item.gap


def same_shape(item, row):
    return row.kind == item.anchor.kind and row.count == item.anchor.count


def first_beat_mark(item, tags):
    """Find positive first-beat evidence without requiring a later bracket."""
    rows = (row for row in tags[item.anchor.tag]
            if group_key(row) == group_key(item.anchor) and row.wearer
            and row.start is not None and item.issue < row.start and within(item, row, 1))
    mark = min(rows, key=lambda row: (row.start, row.line), default=None)
    if mark is None:
        return None
    return {"row": mark.line, "beats": (mark.start - item.anchor.start) / item.gap}


def outcome(item, tags, removed=()):
    relevant = [row for row in tags[item.anchor.tag] if row.rec == item.anchor.rec and row.line not in removed]
    if any(row.start is None for row in relevant):
        return "unresolved_clock", None, ()
    follow = sorted((row for row in relevant if item.issue < row.start <= item.horizon),
                    key=lambda row: (row.start, row.line))
    if any(row.bout != item.anchor.bout for row in follow):
        return "unresolved_bout", None, ()
    if any(not (row.wearer or row.other) for row in follow):
        return "unresolved_role", None, ()
    if not any(item.horizon < row.start <= item.horizon + item.gap
               and row.bout == item.anchor.bout for row in relevant):
        return "unresolved_bracket", None, ()
    returning = [row for row in follow if row.wearer]
    witnesses = tuple(row.line for row in follow if row.other and row.role == item.role)
    if not returning:
        return "unresolved_no_B", None, witnesses
    if within(item, returning[0], 1):
        deletable = None
        if len(returning) == 3 and all(
            within(item, row, beat) and same_shape(item, row)
            for beat, row in enumerate(returning, 1)
        ):
            deletable = returning[0].line
        return "timely", deletable, witnesses
    if len(returning) >= 2 and all(
        within(item, row, beat) and same_shape(item, row)
        for beat, row in zip((2, 3), returning)
    ):
        if any(row.other and row.role == item.role and within(item, row, 1) for row in follow):
            return "selective", None, witnesses
        return "no_A_witness", None, witnesses
    return "off_template", None, witnesses


def pair_bounds(pairs, cases):
    grouped = defaultdict(list)
    joint = Counter()
    for target, control in pairs:
        left, right = cases[target.line][0], cases[control.line][0]
        joint[(left, right)] += 1
        lo = int(left == "selective") - int(right == "selective" or right.startswith("unresolved"))
        hi = int(left == "selective" or left.startswith("unresolved")) - int(right == "selective")
        grouped[target.group].append((lo, hi))
    per_group = [mean(x[0] for x in values) for values in grouped.values()]
    upper = [mean(x[1] for x in values) for values in grouped.values()]
    bounds = [mean(per_group), mean(upper)] if per_group else None
    largest = min(grouped, key=lambda group: (-len(grouped[group]), group)) if grouped else None
    remainder = [values for group, values in grouped.items() if group != largest]
    without = [mean(mean(pair[i] for pair in values) for values in remainder) for i in (0, 1)] if remainder else None
    return {"bounds": bounds, "bounds_without_largest": without, "groups": {key: len(values) for key, values in grouped.items()},
            "joint": {"|".join(key): value for key, value in sorted(joint.items())}}


def fingerprint(a, b):
    return bool(a.gaps) and a.count == b.count and bool(b.gaps) and all(
        abs(left - right) < 0.002 for left, right in zip(a.gaps, b.gaps)
    )


def reciprocal(rows, offset, tolerance=0.5):
    left = Counter(a.line for a, _, difference in rows if abs(difference - offset) <= tolerance)
    right = Counter(b.line for _, b, difference in rows if abs(difference - offset) <= tolerance)
    return [(a, b, difference) for a, b, difference in rows if
            abs(difference - offset) <= tolerance and left[a.line] == right[b.line] == 1]


def align(item, tags):
    other_tag = ALTERNATES[item.anchor.tag]
    base = [row for row in tags[item.anchor.tag] if row.start is not None]
    other = [row for row in tags[other_tag] if row.start is not None]
    all_matches = [(a, b, b.start - a.start) for a in base for b in other if fingerprint(a, b)]
    first = item.anchor.start - 3 * item.gap
    last = item.horizon + item.gap
    usable = sorted((entry for entry in all_matches if not first <= entry[0].start <= last),
                    key=lambda entry: entry[2])
    largest = 0
    candidates = []
    for index, (_, _, lower) in enumerate(usable):
        window = []
        for entry in usable[index:]:
            if entry[2] > lower + 1:
                break
            window.append(entry)
        offset = median(entry[2] for entry in window)
        linked = reciprocal(window, offset, tolerance=1)
        if len(linked) < 5 or len(linked) < largest:
            continue
        if len(linked) > largest:
            largest = len(linked)
            candidates = []
        candidates.append(linked)
    if not candidates:
        return {"state": "clock_no_five_links"}
    keys = {frozenset((a.line, b.line) for a, b, _ in links) for links in candidates}
    if len(keys) != 1:
        return {"state": "clock_tied"}
    offset = median(entry[2] for entry in candidates[0])
    linked = reciprocal(usable, offset)
    if len(linked) < 5 or not min(a.start for a, _, _ in linked) < first < last < max(a.start for a, _, _ in linked):
        return {"state": "clock_not_bracketed"}
    residuals = [difference - offset for _, _, difference in linked]
    roles = set()
    for prior in (item.first, item.previous, item.anchor):
        found = [(b, difference) for a, b, difference in reciprocal(all_matches, offset) if a.line == prior.line]
        if len(found) != 1 or not found[0][0].other:
            return {"state": "B_role_unverified"}
        roles.add(found[0][0].role)
    if len(roles) != 1:
        return {"state": "B_role_ambiguous"}
    role = roles.pop()
    lo = item.anchor.start + 0.75 * item.gap
    hi = item.anchor.start + 1.25 * item.gap
    inside, edges = [], []
    for row in other:
        if not row.other or row.role != role:
            continue
        low = row.start - offset - max(residuals) - 0.15
        high = row.start - offset - min(residuals) + 0.15
        if lo <= low and high <= hi:
            inside.append(row.line)
        elif max(lo, low) <= min(hi, high):
            edges.append(row.line)
    return {"state": "aligned", "provisional_timely": inside, "edge_rows": edges,
            "shifted_links": [len(reciprocal(usable, offset + shift)) for shift in (-30, 30)]}


def calibration(pairs, cases, tags, opportunities):
    eligible = defaultdict(list)
    denominators = Counter(target.group for target, _ in pairs)
    for target, control in pairs:
        t_deleted, c_deleted = cases[target.line][1], cases[control.line][1]
        if t_deleted is not None and c_deleted is not None:
            fresh_alone = outcome(target, tags, (t_deleted,))[0]
            control_alone = outcome(control, tags, (c_deleted,))[0]
            shared_end = outcome(target, tags, (t_deleted,) + cases[target.line][2])[0]
            eligible[target.group].append((fresh_alone, control_alone, shared_end))
    individual = Counter("fresh" if item.freshness else "control"
                         for item in opportunities if cases[item.line][1] is not None)
    if not eligible:
        return {"eligible_pairs": 0, "eligible_groups": {}, "max_realized_pairs": 0, "individually_deletable": individual, "draws": {}}
    specs = ("fresh", "control", "both", "shared_ending")
    results = {"eligible_pairs": sum(map(len, eligible.values())),
               "eligible_groups": {group: len(values) for group, values in eligible.items()},
               "max_realized_pairs": sum(map(len, eligible.values())),
               "individually_deletable": individual, "draws": {}}
    retained_groups = sorted(denominators)
    dropped = min(retained_groups, key=lambda group: (-denominators[group], group))
    for dose in (10, 20):
        randomizer = random.Random(81)
        quotas = {group: len(eligible[group]) * dose // 100 for group in retained_groups}
        stats = {name: Counter() for name in specs}
        for _ in range(1000):
            sample = {group: randomizer.sample(eligible[group], quotas[group]) for group in retained_groups}
            for mode in specs:
                outcomes = {}
                for group, values in sample.items():
                    difference = []
                    for fresh, control, shared in values:
                        left = shared if mode == "shared_ending" else fresh if mode in ("fresh", "both") else "timely"
                        right = control if mode in ("control", "both") else "timely"
                        difference.append(int(left == "selective") - int(right == "selective"))
                        stats[mode]["unresolved_arms"] += left.startswith("unresolved") + right.startswith("unresolved")
                        stats[mode]["selective_arms"] += (left == "selective") + (right == "selective")
                    outcomes[group] = sum(difference) / denominators[group]
                value = mean(outcomes.values())
                stats[mode]["positive" if value > 0 else "negative" if value < 0 else "zero"] += 1
                stats[mode]["at_least_10pp"] += value >= 0.10
                remainder = [v for g, v in outcomes.items() if g != dropped]
                if remainder:
                    stats[mode]["positive_without_largest"] += mean(remainder) > 0
        results["draws"][str(dose)] = {"pairs_per_draw": sum(quotas.values()),
                                      "quota_by_group": quotas, "stats": stats}
    return results


def run(input_path):
    tags = load(input_path)
    items, exclusions, history = issue_all(tags)
    pairs = match(items)
    first_beats = {item.line: first_beat_mark(item, tags) for item in items}
    cases = {item.line: outcome(item, tags) for item in items}
    controls = Counter((item.group, "fresh" if item.freshness else "control") for item in items)
    states = Counter(("fresh" if item.freshness else "control", cases[item.line][0]) for item in items)
    paired_views = {item.line: align(item, tags) for item in items if item.anchor.tag in ALTERNATES}
    clocks = Counter(entry["state"] for entry in paired_views.values())
    contradictions = sum(bool(entry.get("provisional_timely")) and
                         cases[line][0] in {"selective", "no_A_witness"}
                         for line, entry in paired_views.items())
    summary = {
        "exclusions": dict(exclusions),
        "opportunities": {"|".join(key): value for key, value in sorted(controls.items())},
        "outcomes": {"|".join(key): value for key, value in sorted(states.items())},
        "matched_pairs": len(pairs),
        "pair_summary": pair_bounds(pairs, cases),
        "paired_catalogue_clock": dict(clocks),
        "paired_template_counterexamples_provisional": contradictions,
        "strict_audio_verified_pairs": 0,
        "calibration": calibration(pairs, cases, tags, items),
        "posthoc_first_beat": {
            "cue_timely": sum(item.freshness and first_beats[item.line] is not None for item in items),
            "control_timely": sum(not item.freshness and first_beats[item.line] is not None for item in items),
            "matched_pairs": [
                {
                    "cue_anchor": cue.line, "cue_mark": first_beats[cue.line],
                    "control_anchor": control.line, "control_mark": first_beats[control.line],
                    "marked_skip_difference": 0 if first_beats[cue.line] and first_beats[control.line] else None,
                }
                for cue, control in pairs
            ],
        },
    }
    detailed = {"summary": summary, "history": history,
                "opportunities": [[x.line, x.group, x.freshness, cases[x.line]] for x in items],
                "matched": [[a.line, b.line] for a, b in pairs], "paired_views": paired_views,
                "posthoc_first_beat_marks": first_beats}
    return summary, detailed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    summary, detailed = run(args.input)
    if args.cases:
        args.cases.write_text(json.dumps(detailed, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
