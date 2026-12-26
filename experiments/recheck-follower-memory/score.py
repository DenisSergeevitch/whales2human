"""Audit the follower-memory comparison using bout-local off-tag labels."""

import argparse
import csv
import hashlib
import json
import math
import random
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from statistics import mean

DIALOGUE_HASH = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
RETAG_HASH = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
TAGS = ("106a", "114b", "119b", "061b", "078a", "085a", "090b")
RECORDINGS = ("sw061b002", "sw061b003", "sw061b004")
SECOND = 1_000_000_000
JOIN = 2_000_000
CHOICES = ("similar", "recent", "latest", "frequent", "reverse")


@dataclass(frozen=True)
class Mark:
    row: int
    role: int
    start: int
    gaps: tuple


@dataclass(frozen=True)
class Decision:
    target: Mark
    candidates: tuple
    near: tuple
    latest: tuple
    history: tuple
    hits: tuple
    consulted: frozenset


def rows(path, digest):
    data = Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Unexpected input digest: {path.name}")
    return enumerate(csv.DictReader(data.decode("utf-8-sig").splitlines()), 2)


def ticks(text):
    return int(Decimal(text) * SECOND)


def dialogue(path):
    selected = defaultdict(list)
    wearer_views = defaultdict(list)
    for row, item in rows(path, DIALOGUE_HASH):
        rec = item["REC"]
        tag = rec[2:6]
        if not any(tag[:3] == value[:3] for value in TAGS):
            continue
        mark = Mark(row, int(item["Whale"]), ticks(item["TsTo"]),
                    tuple(ticks(item[f"ICI{k}"]) for k in range(1, int(item["nClicks"]))))
        if mark.role == 1 and len(mark.gaps) >= 3:
            wearer_views[tag[:3], len(mark.gaps)].append((tag, mark))
        if tag in TAGS:
            selected[rec].append(mark)
    disputed = set()
    for views in wearer_views.values():
        for tag, mark in views:
            if any(tag != other_tag and all(abs(a - b) < JOIN for a, b in zip(mark.gaps, other.gaps))
                   for other_tag, other in views):
                disputed.add(mark.row)
    return {rec: sorted(marks, key=lambda mark: (mark.start, mark.row))
            for rec, marks in selected.items()}, disputed


def conversation_scopes(path, selected):
    retag = defaultdict(list)
    for _, item in rows(path, RETAG_HASH):
        tag = item["Tag"].lower()
        if tag != "sw061b" or not item["Bout"]:
            continue
        bout = Decimal(item["Bout"])
        if bout != int(bout):
            raise ValueError("Fractional bout number")
        retag[tag].append((ticks(item["TsTo"]), int(bout), item))
    scopes = {}
    joins = Counter()
    for rec in RECORDINGS:
        marks = selected[rec]
        direct = []
        for mark in marks:
            matches = [entry for entry in retag[rec[:6]] if abs(entry[0] - mark.start) <= JOIN]
            options = {bout for _, bout, _ in matches}
            if len(options) > 1:
                options = {
                    bout for _, bout, item in matches
                    if Decimal(item["nClicks"]) == len(mark.gaps) + 1
                    and all(item[f"ICI{k}"] and abs(ticks(item[f"ICI{k}"]) - gap) <= JOIN
                            for k, gap in enumerate(mark.gaps[:2], 1))
                }
            direct.append(next(iter(options)) if len(options) == 1 else None)
        filled = direct.copy()
        for index, bout in enumerate(direct):
            if bout is not None:
                joins[rec, "direct"] += 1
                continue
            left = next((prior for prior in reversed(direct[:index]) if prior is not None), None)
            right = next((later for later in direct[index + 1:] if later is not None), None)
            if left is not None and left == right:
                filled[index] = left
                joins[rec, "inherited"] += 1
            else:
                joins[rec, "unknown"] += 1
        scopes[rec] = filled
    return scopes, joins


class Chronology:
    def __init__(self, marks):
        self.marks = marks
        self.tied = Counter(mark.start for mark in marks)
        self.window = []
        self.follow = []
        recent_start = 0
        for index, cue in enumerate(marks):
            while cue.start - marks[recent_start].start > 30 * SECOND:
                recent_start += 1
            self.window.append(range(index - 1, recent_start - 1, -1))
            later = index + 1 if index + 1 < len(marks) else None
            cutoff = cue.start + sum(cue.gaps[:2])
            if len(cue.gaps) < 2:
                result = "short"
            elif self.tied[cue.start] > 1 or (later is not None and marks[later].start <= cutoff):
                result = "already started or tied"
            elif later is None or marks[later].start - cutoff > 8 * SECOND:
                result = "no timely mark"
            elif self.tied[marks[later].start] > 1:
                result = "tied target"
            else:
                result = later
            self.follow.append(result)

    def decisions(self, scope=None, whole=False, detail=True):
        marks = self.marks
        if whole:
            by_bout = defaultdict(list)
            for mark, bout in zip(marks, scope):
                by_bout[(bout, mark.row if bout is None else 0)].append(mark)
            output = {}
            for group in by_bout.values():
                output.update(Chronology(group).decisions(detail=detail))
            return output
        roles = [(mark.role, 0) if scope is None or mark.role == 1 else
                 (mark.role, scope[index] if scope[index] is not None else -mark.row)
                 for index, mark in enumerate(marks)]
        output = {}
        memory = defaultdict(list)
        for index, cue in enumerate(marks):
            target_index = self.follow[index]
            if target_index in ("short", "already started or tied"):
                output[cue.row] = target_index
                continue
            caller = roles[index]
            candidates = {}
            consulted = {cue.row}
            for earlier in self.window[index]:
                if detail:
                    consulted.add(marks[earlier].row)
                if roles[earlier] != caller:
                    candidates.setdefault(roles[earlier], earlier)
                if len(candidates) == 2:
                    break
            if isinstance(target_index, int):
                target = marks[target_index]
                if detail:
                    consulted.add(target.row)
                actual = roles[target_index]
                outcome = "caller again" if actual == caller else "other"
            else:
                outcome = target_index

            if len(candidates) < 2 or any(self.tied[marks[earlier].start] > 1 for earlier in candidates.values()):
                result = "no unique pair"
            else:
                past = []
                for origin, follower in memory[caller]:
                    if marks[follower].start >= cue.start:
                        continue
                    if detail:
                        consulted.update((marks[origin].row, marks[follower].row))
                    if roles[follower] in candidates:
                        past.append((origin, follower))
                # An unlinked off-tag caller can also remove a historical pair from memory.
                if detail and scope is not None:
                    consulted.update(marks[earlier].row for earlier in range(index)
                                     if scope[earlier] is None and marks[earlier].role == cue.role)
                freq = Counter(roles[follower] for _, follower in past)
                if len(freq) < 2:
                    result = "no two-sided history"
                elif outcome != "other":
                    result = outcome
                elif actual not in candidates:
                    result = "outsider"
                else:
                    near = min(past, key=lambda pair: (
                        sum(abs(math.log(gap / old)) for gap, old in
                            zip(cue.gaps[:2], marks[pair[0]].gaps[:2])),
                        -marks[pair[0]].start, marks[pair[0]].row))
                    latest = past[-1]
                    nearest_role = roles[near[1]]
                    latest_role = roles[latest[1]]
                    if not detail:
                        result = int(latest_role == actual) - int(nearest_role == actual)
                    else:
                        guesses = (nearest_role, next(iter(candidates)), latest_role,
                                   max(candidates, key=lambda role: (freq[role], role == latest_role)),
                                   next(role for role in candidates if role != nearest_role))
                        result = Decision(
                            target, tuple(marks[p] for p in candidates.values()),
                            tuple(marks[p] for p in near), tuple(marks[p] for p in latest),
                            tuple((marks[a], marks[b]) for a, b in past),
                            tuple(int(guess == actual) for guess in guesses), frozenset(consulted))
            output[cue.row] = result
            if outcome == "other":
                memory[caller].append((index, target_index))
        return output


def scored(output):
    return {row: decision for row, decision in output.items() if isinstance(decision, Decision)}


def score(decisions):
    values = [decision.hits for decision in decisions]
    return [len(values)] + [sum(point[index] for point in values) for index in range(5)]


def margin(tallies):
    return Fraction(tallies[3] - tallies[1], tallies[0]) if tallies[0] else None


def summarize(panel, marks_by_row):
    by_tag = {tag: score(case for row, case in panel.items() if marks_by_row[row][0][2:6] == tag)
              for tag in TAGS}
    date_margins = [value for result in by_tag.values() if (value := margin(result)) is not None]
    return {"score": score(panel.values()), "tags": by_tag,
            "equal_date_margin": float(mean(date_margins)) if date_margins else None,
            "without_2_march": score(case for row, case in panel.items()
                                     if marks_by_row[row][0][2:6] != "061b")}


def merge(runs):
    return {row: decision for output in runs.values() for row, decision in output.items()}


def boundaries(scope):
    seen = None
    cuts = []
    for index, bout in enumerate(scope):
        if bout is not None:
            if seen is not None and bout != seen:
                cuts.append(index - 1)
            seen = bout
    return cuts


def placebo(scopes, chronologies, baseline, observed):
    rng = random.Random(278)
    fixed = scored(merge({rec: output for rec, output in baseline.items() if rec not in scopes}))
    fixed_counts = score(fixed.values())
    cuts = {rec: boundaries(scope) for rec, scope in scopes.items()}
    values = []
    cache = defaultdict(dict)
    for _ in range(999):
        count, wins = fixed_counts[0], fixed_counts[3] - fixed_counts[1]
        for rec in sorted(cuts):
            size = len(scopes[rec]) - 1
            shift = rng.randrange(1, size) if cuts[rec] and size > 1 else 0
            if shift not in cache[rec]:
                moved = {(cut + shift) % size + 1 for cut in cuts[rec]}
                segment = 0
                fake = []
                for index, bout in enumerate(scopes[rec]):
                    segment += index in moved
                    fake.append(segment if bout is not None else None)
                outcomes = [result for result in chronologies[rec].decisions(fake, detail=False).values()
                            if isinstance(result, int)]
                cache[rec][shift] = len(outcomes), sum(outcomes)
            added_count, added_wins = cache[rec][shift]
            count += added_count
            wins += added_wins
        values.append(Fraction(wins, count))
    return {"draws": len(values), "margin_at_most_observed": sum(value <= observed for value in values),
            "margin_min": float(min(values)), "margin_max": float(max(values))}


def crossed(cue, pair, candidates, bout_by_row):
    original, follower = pair
    reference = next(mark for mark in candidates if mark.role == follower.role)

    def breaks(a, b):
        return (a.role != 1 and a.row in bout_by_row and b.row in bout_by_row
                and bout_by_row[a.row] is not None and bout_by_row[b.row] is not None
                and bout_by_row[a.row] != bout_by_row[b.row])

    return breaks(cue, original), breaks(reference, follower)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dialogues", type=Path)
    parser.add_argument("retag", type=Path)
    parser.add_argument("--cases", type=Path, help="Optional local audit with source row locators")
    args = parser.parse_args()
    selected, disputed = dialogue(args.dialogues)
    scopes, joins = conversation_scopes(args.retag, selected)
    marks_by_row = {mark.row: (rec, mark) for rec, marks in selected.items() for mark in marks}
    bout_by_row = {mark.row: bout for rec, scope in scopes.items() for mark, bout in zip(selected[rec], scope)}
    unknown = {row for row, bout in bout_by_row.items() if bout is None and marks_by_row[row][1].role != 1}
    chronologies = {rec: Chronology(marks) for rec, marks in selected.items()}
    baseline = {rec: sequence.decisions() for rec, sequence in chronologies.items()}
    reference = scored(merge(baseline))
    expected = [197, 115, 113, 143, 131, 82]
    if score(reference.values()) != expected:
        raise ValueError(f"Published score mismatch: {score(reference.values())}")
    scoped_runs = {**baseline, **{rec: chronologies[rec].decisions(scope) for rec, scope in scopes.items()}}
    whole_runs = {**baseline, **{rec: chronologies[rec].decisions(scope, whole=True)
                                for rec, scope in scopes.items()}}
    original_output = merge(baseline)
    scoped_output = merge(scoped_runs)
    scoped = scored(scoped_output)
    whole = scored(merge(whole_runs))
    common = reference.keys() & scoped.keys()
    lost = reference.keys() - scoped.keys()
    gained = scoped.keys() - reference.keys()
    if any(reference[row].target != scoped[row].target for row in common):
        raise ValueError("A next-mark row changed despite keeping recording chronology")
    reference_clean = {row: case for row, case in reference.items() if not (case.consulted & unknown)}
    scoped_clean = {row: case for row, case in scoped.items() if not (case.consulted & unknown)}
    transitions = Counter()
    scope_candidates_changed = 0
    common_memory_changed = Counter()
    lost_by_screen = defaultdict(list)
    for row, reference_case in reference.items():
        cue = marks_by_row[row][1]
        history = [crossed(cue, pair, reference_case.candidates, bout_by_row) for pair in reference_case.history]
        near = crossed(cue, reference_case.near, reference_case.candidates, bout_by_row)
        latest = crossed(cue, reference_case.latest, reference_case.candidates, bout_by_row)
        category = "common" if row in common else "lost"
        if any(any(pair) for pair in history):
            transitions[f"{category}_any_history"] += 1
        uncrossed_followers = {pair[1].role for pair, flags in zip(reference_case.history, history)
                               if not any(flags)}
        if len(uncrossed_followers) < 2:
            transitions[f"{category}_two_sided_proof_crosses"] += 1
        for label, flags in (("near", near), ("latest", latest)):
            if any(flags):
                crossing = "both" if all(flags) else "caller" if flags[0] else "follower"
                transitions[f"{category}_{label}_{crossing}"] += 1
        if row in common:
            other = scoped[row]
            scope_candidates_changed += reference_case.candidates != other.candidates
            common_memory_changed["near_pair"] += reference_case.near != other.near
            common_memory_changed["latest_pair"] += reference_case.latest != other.latest
            common_memory_changed["near_hit"] += reference_case.hits[0] != other.hits[0]
            common_memory_changed["latest_hit"] += reference_case.hits[2] != other.hits[2]
        else:
            lost_by_screen[scoped_output[row]].append(reference_case)
    clean_common = reference_clean.keys() & scoped_clean.keys()
    output = {
        "exclusions": {label: dict(sorted(Counter(value for value in results.values()
                                                 if isinstance(value, str)).items()))
                       for label, results in (("reference", original_output), ("scoped", scoped_output))},
        "columns": ["cases", *CHOICES],
        "join": {rec: {kind: joins[rec, kind] for kind in ("direct", "inherited", "unknown")}
                 | {"cuts": len(boundaries(scopes[rec]))} for rec in RECORDINGS},
        "reference": summarize(reference, marks_by_row), "scoped": summarize(scoped, marks_by_row),
        "whole_conversation": summarize(whole, marks_by_row),
        "by_affected_recording": {
            rec: {"reference": score(scored(baseline[rec]).values()),
                  "scoped": score(scored(scoped_runs[rec]).values())} for rec in RECORDINGS},
        "common_reference": score(reference[row] for row in common),
        "common_scoped": score(scoped[row] for row in common),
        "common_known_reference": score(reference[row] for row in clean_common),
        "common_known_scoped": score(scoped[row] for row in clean_common),
        "without_unlinked_reference": score(reference_clean.values()),
        "without_unlinked_scoped": score(scoped_clean.values()),
        "lost": score(reference[row] for row in lost), "gained": score(scoped[row] for row in gained),
        "lost_by_screen": {label: score(cases) for label, cases in sorted(lost_by_screen.items())},
        "gained_reason": dict(Counter(original_output[row] for row in gained)),
        "scope_candidate_rows_changed": scope_candidates_changed,
        "common_memory_changed": dict(common_memory_changed),
        "crossings": dict(sorted(transitions.items())),
        "published_checks": {
            "wearer": score(case for row, case in reference.items() if marks_by_row[row][1].role == 1),
            "over_100_ms": score(case for row, case in reference.items()
                                 if case.target.start - marks_by_row[row][1].start
                                 - sum(marks_by_row[row][1].gaps[:2]) > SECOND // 10),
            "clean": score(case for row, case in reference.items()
                           if not disputed.intersection({row, case.target.row, *(mark.row for mark in case.candidates),
                                                       *(mark.row for pair in case.history for mark in pair)})),
        },
        "placebo": placebo(scopes, chronologies, baseline, margin(score(scoped.values()))),
    }
    print(json.dumps(output, indent=2, sort_keys=True))
    if args.cases:
        with args.cases.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.writer(stream)
            writer.writerow(["rec", "cue", "outcome", "version", "candidates", "nearest_pair",
                             "latest_pair", "eligible_history", *CHOICES, "unlinked_consulted"])
            for row in sorted(reference.keys() | scoped.keys()):
                for version, results in (("reference", original_output), ("scoped", scoped_output)):
                    decision = results[row]
                    if isinstance(decision, Decision):
                        writer.writerow([marks_by_row[row][0], row, decision.target.row, version,
                                         [mark.row for mark in decision.candidates],
                                         [mark.row for mark in decision.near], [mark.row for mark in decision.latest],
                                         [(a.row, b.row) for a, b in decision.history],
                                         *decision.hits, sorted(decision.consulted & unknown)])
                    else:
                        writer.writerow([marks_by_row[row][0], row, decision, version])


if __name__ == "__main__":
    main()
