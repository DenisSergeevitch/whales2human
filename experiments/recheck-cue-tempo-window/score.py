"""Audit the support of T-269 cue-tempo transfers at fixed annotation starts."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
import math
from pathlib import Path


SOURCE_SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
DEV = dict(zip("sw106a sw114b sw119a sw061b sw078a sw085a sw090a".split(),
               (26, 9, 8, 336, 46, 88, 46)))
LATER = dict(zip("sw091b sw097a sw100b sw115b sw133b sw134a".split(),
                 (41, 10, 53, 15, 32, 12)))


@dataclass(frozen=True)
class Call:
    row: int
    start: float
    role: str
    count: int
    duration: float
    valid: bool

    @property
    def end(self):
        return self.start + self.duration

    @property
    def mean(self):
        return self.duration / (self.count - 1)

    @property
    def kind(self):
        return sum(self.count > boundary for boundary in (3, 4, 5, 9))


def read_cases(source):
    if sha256(source.read_bytes()).hexdigest() != SOURCE_SHA:
        raise ValueError("Expected pinned S01 dialogue CSV")
    recordings = defaultdict(list)
    with source.open(newline="", encoding="utf-8-sig") as stream:
        for row, record in enumerate(csv.DictReader(stream), 2):
            rec = record["REC"]
            if rec[:6] not in DEV and rec[:6] not in LATER:
                continue
            count = int(record["nClicks"])
            gaps = [float(record[f"ICI{k}"]) for k in range(1, count)]
            valid = count >= 3 and all(0 < gap <= 1 for gap in gaps)
            recordings[rec].append(Call(row, float(record["TsTo"]), record["Whale"],
                                        count, sum(gaps), valid))

    cases = defaultdict(list)
    exclusions = defaultdict(Counter)
    for rec, calls in sorted(recordings.items()):
        tag = rec[:6]
        calls.sort(key=lambda call: (call.start, call.row))
        for cue in calls:
            if not cue.valid:
                exclusions[tag]["invalid cue"] += 1
                continue
            others = [other for other in calls if other.role != cue.role]
            if any(other.start <= cue.end and other.end > cue.start for other in others):
                exclusions[tag]["overlap"] += 1
                continue
            reply = next((other for other in others if cue.end < other.start <= cue.end + 10), None)
            if reply is None:
                exclusions[tag]["no reply"] += 1
                continue
            previous = next((other for other in reversed(others) if other.role == reply.role
                             and cue.start - 60 <= other.start < cue.start), None)
            if not reply.valid or previous is None or not previous.valid:
                exclusions[tag]["invalid reply or history"] += 1
                continue
            cases[tag].append((rec, cue, reply))
    counts = {tag: len(rows) for tag, rows in cases.items()}
    if counts != DEV | LATER:
        raise ValueError(f"Roster sizes differ from T-269: {counts}")
    return cases, exclusions


def window(cue, reply, donor):
    duration = donor.duration if donor.count == cue.count else (cue.count - 1) * donor.mean
    end = cue.start + duration
    if reply.start <= end:
        return "late"
    if end + 10 < reply.start:
        return "early"
    return None


def components(edges):
    """Label the strongly connected components in two depth-first passes."""
    inverse = [[] for _ in edges]
    for source, destinations in enumerate(edges):
        for destination in destinations:
            inverse[destination].append(source)

    seen = set()
    finish = []

    def visit(node):
        seen.add(node)
        for neighbor in edges[node]:
            if neighbor not in seen:
                visit(neighbor)
        finish.append(node)

    for node in range(len(edges)):
        if node not in seen:
            visit(node)

    labels = {}

    def assign(node, label):
        labels[node] = label
        for neighbor in inverse[node]:
            if neighbor not in labels:
                assign(neighbor, label)

    for node in reversed(finish):
        if node not in labels:
            assign(node, node)
    return labels


SUM_FIELDS = ("positions", "mobile", "kept", "edges", "late", "early",
              "expected_late", "expected_early", "offsets", "passing_offsets")


def totals():
    return dict.fromkeys(SUM_FIELDS, 0) | {"all_pass": Fraction(1)}


def audit_group(control, rows, failures, stats):
    length = len(rows)
    values = [math.log(cue.mean) for cue, _ in rows]
    reasons = [[window(cue, reply, donor) for donor, _ in rows] for cue, reply in rows]
    if any(reasons[i][i] is not None for i in range(length)):
        raise ValueError("Identity assignment does not preserve the original window")

    if control == "I":
        word = [cue.kind for cue, _ in rows]
        offsets = [offset for offset in range(length) if word == word[-offset:] + word[:-offset]]
        passing = [offset for offset in offsets
                   if all(reasons[i][(i - offset) % length] is None for i in range(length))]
        stats["offsets"] += len(offsets)
        stats["passing_offsets"] += len(passing)
        stats["all_pass"] *= Fraction(len(passing), len(offsets))
        original = [[(i - offset) % length for offset in offsets] for i in range(length)]
        screened = [[(i - offset) % length for offset in passing] for i in range(length)]
    else:
        original = [range(length) for _ in rows]
        edges = [[j for j, reason in enumerate(row) if reason is None] for row in reasons]
        labels = components(edges)
        screened = [[j for j in edges[i] if labels[i] == labels[j]] for i in range(length)]

    stats["positions"] += length
    for i, (cue, reply) in enumerate(rows):
        stats["mobile"] += any(values[i] != values[j] for j in original[i])
        stats["kept"] += any(values[i] != values[j] for j in screened[i])
        stats["edges"] += len(original[i])
        counts = Counter(reasons[i][j] for j in original[i])
        for reason in ("late", "early"):
            stats[reason] += counts[reason]
            stats[f"expected_{reason}"] += Fraction(counts[reason], len(original[i]))
        for j in original[i]:
            if reasons[i][j] is not None:
                failures.add((control, cue.row, reply.row, rows[j][0].row, reasons[i][j]))


def audit(source):
    cases, exclusions = read_cases(source)
    summary = {}
    failures = set()
    for tag, cases_on_date in cases.items():
        for control in ("I", "C"):
            groups = defaultdict(list)
            for rec, cue, reply in cases_on_date:
                key = (rec, cue.role) if control == "I" else (rec, cue.role, cue.kind)
                groups[key].append((cue, reply))
            stats = totals()
            for rows in groups.values():
                audit_group(control, rows, failures, stats)
            summary[control, tag] = stats
    row_pairs = {tag: [(cue.row, reply.row) for _, cue, reply in rows] for tag, rows in cases.items()}
    return summary, failures, row_pairs, exclusions


def show(label, control, records):
    combined = {field: sum(item[field] for item in records) for field in SUM_FIELDS}
    ratio = lambda item: (item["expected_late"] + item["expected_early"]) / item["positions"]
    equal_date = sum(ratio(item) for item in records) / len(records)
    late = combined["expected_late"] / combined["positions"]
    early = combined["expected_early"] / combined["positions"]
    failed = Fraction(1) - math.prod(item["all_pass"] for item in records)
    lost = combined["mobile"] - combined["kept"]
    mobile = combined["mobile"]
    positions = combined["positions"]
    print(f"{label:17} {control} {positions:3} {mobile:3} {combined['kept']:3} "
          f"{lost:3} {float(lost / mobile) if mobile else 0:7.3%} {lost / positions:7.3%} "
          f"{combined['edges']:6} {combined['late']:5} {combined['early']:5} "
          f"{float(late):7.3%} {float(early):7.3%} {float(late + early):7.3%} "
          f"{float(equal_date):7.3%} ", end="")
    if control == "I":
        print(f"{combined['passing_offsets']}/{combined['offsets']} "
              f"{failed} ({float(failed):.6%})")
    else:
        print("- -")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--cases", type=Path, help="write a new private file with failed edges")
    args = parser.parse_args()
    summary, failures, _, exclusions = audit(args.source)
    if args.cases:
        with args.cases.open("x", newline="", encoding="utf-8") as stream:
            writer = csv.writer(stream, delimiter="\t")
            writer.writerow(("control", "cue_row", "reply_row", "donor_row", "reason"))
            writer.writerows(sorted(failures))
    print("date excludes: invalid_cue overlap no_reply invalid_reply_or_history")
    for tag in DEV | LATER:
        print(tag, *(exclusions[tag][key] for key in
                     ("invalid cue", "overlap", "no reply", "invalid reply or history")))
    print("group control cases mobile kept lost lost/mobile lost/cases edges late early "
          "weighted_late weighted_early pooled_failure equal_date_failure "
          "pass_offsets I_probability_any_failure")
    for control in ("I", "C"):
        for tag in DEV | LATER:
            show(tag, control, [summary[control, tag]])
        for label, tags in (("development", DEV), ("dev_omit_sw061b", DEV.keys() - {"sw061b"}),
                            ("later", LATER)):
            show(label, control, [summary[control, tag] for tag in tags])


if __name__ == "__main__":
    main()
