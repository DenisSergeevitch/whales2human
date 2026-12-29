"""Independently reconstruct roster windows, return clocks, matches and deletion support."""
import argparse
import csv
import hashlib
import json
import math
from collections import Counter, defaultdict, namedtuple
from datetime import date
from itertools import accumulate, pairwise
from pathlib import Path


Record = namedtuple("Record", "line tag day rec bout t source label n gaps times")
Window = namedtuple("Window", "b g cut stop a exposed rooms pace counts")


def load(path):
    data = path.read_bytes()
    expected = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError("unexpected S19A version")
    roster = "106a 114b 119a 061b 078a 085a 090a 091b 097a 100b 103a 115b 133a 134a".split()
    by_tag = defaultdict(list)
    unknown_wearers = defaultdict(set)
    invalid = {"", "nan", "none", "null"}
    with path.open(encoding="utf-8-sig", newline="") as source:
        for line, value in enumerate(csv.DictReader(source), 2):
            fields = {key: val.strip() for key, val in value.items()}
            tag = fields["Tag"]
            if tag[2:] not in roster:
                continue
            d, m, y = fields["Date"].split("-")
            m = {"מרץ": "03", "מאי": "05"}.get(m, m)
            stamp = date(int(y), int(m), int(d))
            if stamp.timetuple().tm_yday != int(tag[2:-1]):
                raise ValueError("tag date mismatch")
            t = float(fields["TsTo"])
            n = int(fields["nClicks"])
            fields["guy_coda_type"] = "" if fields["guy_coda_type"].lower() in invalid else fields["guy_coda_type"]
            kind = fields["guy_coda_type"]
            role = float(fields["Whale"]) if fields["Whale"].lower() not in invalid else math.nan
            focal = float(fields["Focal"]) if fields["Focal"].lower() not in invalid else math.nan
            called = None
            if focal == 1 and role == 1:
                called = 1
                unknown_wearers[tag].add(fields["IDN"])
            elif focal == 0 and role >= 2 and role.is_integer():
                called = int(role)
            gaps = []
            for j in range(1, n if 4 <= n <= 41 else 1):
                v = fields[f"ICI{j}"]
                gaps.append(float(v) if v.lower() not in invalid else math.nan)
            valid = 4 <= n <= 41 and all(math.isfinite(v) and v > 0 for v in gaps)
            times = tuple(t + elapsed for elapsed in accumulate([0] + gaps)) if valid else ()
            day = stamp.isoformat()
            if day == "2015-04-01":
                day = "2015-03-31"
            rec, bout = (fields[name] if fields[name].lower() not in invalid else "" for name in ("REC", "Bout"))
            by_tag[tag].append(Record(line, tag, day, rec, bout, t, called, kind, n, gaps, times))
    supported = {}
    for tag, rows in by_tag.items():
        identities = unknown_wearers[tag]
        if len(identities) != 1:
            continue
        only = next(iter(identities))
        if only.lower() not in invalid and float(only).is_integer() and float(only) > 0 and float(only) != 9999:
            supported[tag] = rows
    return supported


def evaluate_anchor(rows, first, second, current):
    intervals = (second.t - first.t, current.t - second.t)
    dmin, dmax = sorted(intervals)
    if dmin < 2 or dmax > 10 or dmax > dmin * 1.25:
        return
    chain = (first, second, current)
    if any(not row.times or not row.label for row in chain):
        return
    if any(head.times[-1] >= tail.t for head, tail in pairwise(chain)):
        return
    if any((x.label, x.n) != (current.label, current.n) for x in chain):
        return
    g = sum(intervals) / 2
    cut = current.t + g / 2
    if cut - current.times[-1] < .15:
        return
    clock_rows = [x for x in rows if first.t <= x.t <= cut]
    recent = [x for x in rows if current.t - 3*g <= x.t < current.t]
    if None in {x.source for x in clock_rows}:
        return
    if current.rec == "sw061b00" and 2 in {x.source for x in clock_rows + recent}:
        return
    for x in rows:
        if x.source in (None, 1) or x.t > current.t:
            continue
        if x.times and x.times[-1] >= current.t:
            return
        if not x.times and x.t >= min(first.t, current.t - 3*g):
            return
    valid_recent = [x for x in recent if x.times and x.source is not None]
    previous_a = [x for x in valid_recent if x.source != 1]
    if not previous_a:
        return
    prior = previous_a[-1]
    current_cues = [x for x in clock_rows if x.t > current.t]
    if len(current_cues) > 1:
        return
    for cue in current_cues:
        if cue.source != prior.source or not cue.times:
            return
        if cue.t - current.times[-1] <= .15 or cut - cue.times[-1] <= .15:
            return
        if min((abs(r - s) for x in clock_rows if x != cue for r in x.times
                for s in cue.times), default=math.inf) <= .002:
            return
    return Window(current, g, cut, current.t + 3.25*g, prior.source, bool(current_cues),
                  (current.rec, current.bout), (intervals[-1] - intervals[0]) / g,
                  (sum(x.source == 1 for x in valid_recent), len(previous_a), (current.t-prior.t)/g))


def scan(tags):
    items = []
    for rows in tags.values():
        by_room = defaultdict(list)
        for row in rows:
            by_room[row.rec, row.bout].append(row)
        local = []
        for (rec, bout), block in by_room.items():
            unique_times = {x.t for x in block}
            if not rec or not bout or len(unique_times) != len(block) or not all(map(math.isfinite, unique_times)):
                continue
            block.sort(key=lambda x: x.t)
            own = [x for x in block if x.source == 1]
            for first, second, current in zip(own, own[1:], own[2:]):
                opportunity = evaluate_anchor(block, first, second, current)
                if opportunity:
                    local.append(opportunity)
        end = -math.inf
        for candidate in sorted(local, key=lambda w: (w.cut, w.b.line)):
            if candidate.cut > end:
                items.append(candidate)
                end = candidate.stop
    return items


def pair(items):
    left = sorted((w for w in items if w.exposed), key=lambda w: (w.b.day, w.b.t, w.b.line))
    controls = {w.b.line: w for w in items if not w.exposed}
    result = []
    for fresh in left:
        rankings = []
        for sham in controls.values():
            if (fresh.b.tag, fresh.rooms, fresh.a, fresh.b.label, fresh.b.n) != (
                    sham.b.tag, sham.rooms, sham.a, sham.b.label, sham.b.n):
                continue
            ratio = sham.g / fresh.g
            differences = [abs(x-y) for x, y in zip(fresh.counts, sham.counts)]
            differences += [abs(fresh.pace - sham.pace), abs(fresh.b.t - sham.b.t)]
            if not 0.8 <= ratio <= 1.25 or any(
                v > bound for v, bound in zip(differences, [2, 2, .5, .20, 30])
            ):
                continue
            wearer, other, recency, drift, age = differences
            distance = abs(math.log(ratio)) + drift + age/30 + (wearer+other)/2 + recency/.5
            rankings.append((distance, sham.b.t, sham.b.line))
        if rankings:
            result.append((fresh.b.line, controls.pop(min(rankings)[2]).b.line))
    return result


def observe(window, tags):
    anchor, gap = window.b, window.g
    track = [x for x in tags[anchor.tag] if x.rec == anchor.rec]
    if not all(math.isfinite(x.t) for x in track):
        return "unresolved_clock", None
    rows = [x for x in track if window.cut < x.t <= window.stop]
    if any(x.bout != anchor.bout for x in rows):
        return "unresolved_bout", None
    if any(x.source is None for x in rows):
        return "unresolved_role", None
    if not any(x.bout == anchor.bout and window.stop < x.t <= window.stop + gap for x in track):
        return "unresolved_bracket", None
    own = sorted((x for x in rows if x.source == 1), key=lambda x: (x.t, x.line))
    if not own:
        return "unresolved_no_B", None
    first_three = [(x.t - anchor.t) / gap for x in own[:3]]
    shape = [(x.label, x.n) == (anchor.label, anchor.n) for x in own[:3]]
    trial = first_three[0]
    if .75 <= trial <= 1.25:
        delete = len(own) == 3 and all(shape) and all(
            beat-.25 <= elapsed <= beat+.25 for beat, elapsed in enumerate(first_three, 1)
        )
        return "timely", own[0].line if delete else None
    if len(own) >= 2 and all(shape[:2]) and all(
        beat-.25 <= elapsed <= beat+.25 for beat, elapsed in enumerate(first_three[:2], 2)
    ):
        has_A = any(x.source == window.a and .75 <= (x.t - anchor.t)/gap <= 1.25 for x in rows)
        return "selective" if has_A else "no_A_witness", None
    return "off_template", None


def first_beat_mark(window, tags):
    anchor = window.b
    marks = [(row.t, row.line) for row in tags[anchor.tag]
             if (row.rec, row.bout) == window.rooms and row.source == 1
             and window.cut < row.t and .75 <= (row.t - anchor.t) / window.g <= 1.25]
    if not marks:
        return None
    start, line = min(marks)
    return {"row": line, "beats": (start - anchor.t) / window.g}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--cases", type=Path)
    opts = parser.parse_args()
    tags = load(opts.input)
    items = scan(tags)
    paired = pair(items)
    first_beats = {w.b.line: first_beat_mark(w, tags) for w in items}
    outcomes = {w.b.line: observe(w, tags) for w in items}
    deletable = Counter("fresh" if w.exposed else "control" for w in items if outcomes[w.b.line][1])
    comparisons = Counter("|".join((outcomes[a][0], outcomes[b][0])) for a, b in paired)
    transferable = sum(outcomes[a][1] is not None and outcomes[b][1] is not None for a, b in paired)
    if opts.cases:
        original = json.loads(opts.cases.read_text(encoding="utf-8"))
        expected = {line: (group, exposed, observed, deleted)
                    for line, group, exposed, (observed, deleted, _) in original["opportunities"]}
        scanned = {w.b.line: (w.b.day, w.exposed, *outcomes[w.b.line]) for w in items}
        if scanned != expected:
            disagreement = set(scanned.items()) ^ set(expected.items())
            raise ValueError(f"{len(disagreement)} case disagreements")
        if [list(p) for p in paired] != original["matched"]:
            raise ValueError("case pairs disagree")
        if transferable != original["summary"]["calibration"]["eligible_pairs"]:
            raise ValueError("deletion support disagrees")
        if "posthoc_first_beat_marks" in original:
            if {str(line): mark for line, mark in first_beats.items()} != original["posthoc_first_beat_marks"]:
                raise ValueError("first-beat marks disagree")
    print(json.dumps({
        "case_count": len(items),
        "fresh": sum(w.exposed for w in items),
        "control": sum(not w.exposed for w in items),
        "outcomes": dict(Counter(outcome for outcome, _ in outcomes.values())),
        "pairs": len(paired), "paired_outcomes": dict(comparisons),
        "individually_deletable": dict(deletable), "common_deletion_support": transferable,
        "posthoc_first_beat": {
            "cue_timely": sum(w.exposed and first_beats[w.b.line] is not None for w in items),
            "control_timely": sum(not w.exposed and first_beats[w.b.line] is not None for w in items),
            "matched_pairs": [
                {
                    "cue_anchor": cue, "cue_mark": first_beats[cue],
                    "control_anchor": control, "control_mark": first_beats[control],
                    "marked_skip_difference": 0 if first_beats[cue] and first_beats[control] else None,
                }
                for cue, control in paired
            ],
        },
    }, sort_keys=True))


if __name__ == "__main__":
    main()
