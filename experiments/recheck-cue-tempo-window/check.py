"""Independently reconstruct the T-269 roster and every allowed transfer."""
from collections import Counter, defaultdict
from csv import reader
from fractions import Fraction
from hashlib import sha256
from math import log, prod
from pathlib import Path
from runpy import run_path
import sys


TAGS = set("106a 114b 119a 061b 078a 085a 090a 091b 097a 100b 115b 133b 134a".split())
DIGEST = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"


def reconstruct(source):
    if sha256(source.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("S01 checksum failed")
    recordings = defaultdict(list)
    with source.open(encoding="utf-8-sig", newline="") as stream:
        table = reader(stream)
        header = next(table)
        index = {name: i for i, name in enumerate(header)}
        for row, fields in enumerate(table, 2):
            rec = fields[index["REC"]]
            if rec[2:6] not in TAGS or not rec.startswith("sw"):
                continue
            n = int(fields[index["nClicks"]])
            steps = [float(fields[index[f"ICI{k}"]]) for k in range(1, n)]
            start = float(fields[index["TsTo"]])
            duration = sum(steps)
            recordings[rec].append((start, row, fields[index["Whale"]], n,
                                    duration, n > 2 and min(steps) > 0 and max(steps) <= 1))

    picked = defaultdict(list)
    rejected = defaultdict(Counter)
    for rec in sorted(recordings):
        timeline = sorted(recordings[rec])
        tag = rec[:6]
        for cue in timeline:
            start, _, who, _, duration, usable = cue
            if not usable:
                rejected[tag]["invalid cue"] += 1
                continue
            cue_end = start + duration
            next_reply = None
            for mark in timeline:
                if mark[2] == who:
                    continue
                if mark[0] > cue_end:
                    if mark[0] <= cue_end + 10:
                        next_reply = mark
                    break
                if mark[0] + mark[4] > start:
                    rejected[tag]["overlap"] += 1
                    break
            else:
                mark = None
            if next_reply is None:
                if mark is None or mark[0] > cue_end:
                    rejected[tag]["no reply"] += 1
                continue
            history = [past for past in timeline if past[2] == next_reply[2]
                       and start - 60 <= past[0] < start]
            if history and history[-1][5] and next_reply[5]:
                picked[tag].append((rec, cue, next_reply))
            else:
                rejected[tag]["invalid reply or history"] += 1
    return picked, rejected


def grade(count):
    if count >= 10:
        return 4
    if count >= 6:
        return 3
    return max(0, count - 3)


def can_return(start, goal, available):
    frontier = [start]
    visited = {start}
    while frontier:
        current = frontier.pop()
        if current == goal:
            return True
        for node in available[current] - visited:
            visited.add(node)
            frontier.append(node)
    return False


def independently_count(picked, control):
    strata = defaultdict(list)
    for rec, cue, reply in picked:
        key = (rec, cue[2], grade(cue[3]) if control == "C" else None)
        strata[key].append((cue, reply))

    summary = Counter()
    failures = set()
    rotation_fractions = []
    for cell in strata.values():
        span = len(cell)
        classes = [grade(cue[3]) for cue, _ in cell]
        cues = [log(cue[4] / (cue[3] - 1)) for cue, _ in cell]
        if control == "I":
            period = next(k for k in range(1, span + 1)
                          if span % k == 0 and classes[:k] * (span // k) == classes)
            permutations = list(range(0, span, period))
        else:
            permutations = list(range(span))
        allowed = [set() for _ in cell]
        failed_rotations = set()
        for to_index, (dest, reply) in enumerate(cell):
            issues = Counter()
            for shift in permutations:
                from_index = (to_index + shift) % span
                donor = cell[from_index][0]
                induced_duration = donor[4]
                if donor[3] != dest[3]:
                    induced_duration = induced_duration / (donor[3] - 1) * (dest[3] - 1)
                end = induced_duration + dest[0]
                if end < reply[0] <= end + 10:
                    allowed[to_index].add(from_index)
                    continue
                cause = "late" if end >= reply[0] else "early"
                if shift == 0:
                    raise ValueError("Original donor outside reconstructed window")
                issues[cause] += 1
                failed_rotations.add(shift)
                failures.add((control, dest[1], reply[1], donor[1], cause))
            for cause in ("late", "early"):
                summary[cause] += issues[cause]
                summary[f"expected_{cause}"] += Fraction(issues[cause], len(permutations))

        summary["positions"] += span
        summary["edges"] += span * len(permutations)
        for position, options in enumerate(allowed):
            changed = {(position + shift) % span for shift in permutations
                       if cues[position] != cues[(position + shift) % span]}
            summary["mobile"] += bool(changed)
            if control == "I":
                kept = any((position + shift) % span in changed for shift in permutations
                           if shift not in failed_rotations)
            else:
                kept = any(can_return(donor, position, allowed) for donor in options & changed)
            summary["kept"] += kept

        if control == "I":
            passing = len(permutations) - len(failed_rotations)
            summary["offsets"] += len(permutations)
            summary["passing_offsets"] += passing
            rotation_fractions.append(Fraction(passing, len(permutations)))

    return dict(summary) | {"all_pass": prod(rotation_fractions)}, failures


def main(source):
    reconstructed, rejected = reconstruct(source)
    expected_pairs = {tag: [(cue[1], reply[1]) for _, cue, reply in picked]
                      for tag, picked in reconstructed.items()}
    expected_counts = {}
    expected_failures = set()
    for tag, picked in reconstructed.items():
        for control in ("I", "C"):
            counts, failures = independently_count(picked, control)
            expected_counts[control, tag] = counts
            expected_failures |= failures

    functions = run_path(str(Path(__file__).with_name("score.py")))
    counts, failures, pairs, exclusions = functions["audit"](source)
    if expected_pairs != pairs or rejected != exclusions:
        raise ValueError("Eligibility, excluded counts or reply rows disagree")
    if expected_failures != failures:
        raise ValueError(f"{len(expected_failures ^ failures)} incompatible edges disagree")
    for key, row in counts.items():
        if Counter(row) != Counter(expected_counts[key]):
            raise ValueError(f"{key} summary disagrees: {row} != {expected_counts[key]}")
    print(f"OK: {sum(map(len, pairs.values()))} cue-reply pairs, {len(counts)} date-control panels, "
          f"{len(failures)} failed edges, all exclusion counts, exact weights and mobility.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python -I check.py SOURCE.csv")
    main(Path(sys.argv[1]))
