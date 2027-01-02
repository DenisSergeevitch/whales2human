"""Independently verify the roster, regressions and evaluation weights."""

import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import math
from pathlib import Path
import runpy

INPUT_SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
DEVELOPMENT = ("sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a")
LATER = ("sw091b", "sw097a", "sw100b", "sw115b", "sw133b", "sw134a")


def load(path):
    if sha256(path.read_bytes()).hexdigest() != INPUT_SHA:
        raise ValueError("S01 checksum mismatch")
    recordings = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            if row["REC"][:6] not in DEVELOPMENT + LATER:
                continue
            start = float(row["TsTo"])
            gaps = [float(row["ICI" + str(i)]) for i in range(1, int(row["nClicks"]))]
            duration = sum(gaps)
            tempo = (math.log(duration / len(gaps))
                     if len(gaps) >= 2 and all(0 < gap <= 1 for gap in gaps) else None)
            recordings[row["REC"]].append((start, line, row["Whale"], start + duration, tempo))
    return recordings


def roster(path):
    dates = defaultdict(list)
    pointers = {}
    excluded = {tag: [0] * 6 for tag in DEVELOPMENT + LATER}
    for recording, calls in load(path).items():
        tag = recording[:6]
        for start, line, role, end, tempo in calls:
            other = [call for call in calls if call[2] != role]
            gate = 1
            selected = None
            if tempo is not None:
                gate = 2
                if all(o[0] > end or o[3] <= start for o in other):
                    gate = 3
                    selected = min((o for o in other if o[0] > end and o[0] <= end + 10),
                                   default=None)
                    if selected is not None:
                        gate = 4
                        began, target, respondent, _, outcome = selected
                        last = max((o for o in other if o[2] == respondent and
                                    0 < start - o[0] and o[0] >= start - 60), default=None)
                        if last is not None and None not in (outcome, last[4]):
                            gate = 5
                            seconds = min((start - o[0] for o in other if o[0] < start),
                                          default=60)
                            other_count = sum(start - 30 <= o[0] < start for o in other)
                            own_count = sum(start - 30 <= o[0] < start and o[2] == role
                                            for o in calls)
                            shared = [o[4] for o in calls if start - 30 <= o[0] < start
                                      and o[3] <= start and o[4] is not None]
                            history = math.fsum(shared) / len(shared) if shared else last[4]
                            dates[tag].append((target, outcome, tempo, history, (
                                last[4], math.log1p(min(60, seconds)), other_count,
                                own_count, math.log(began - end),
                            )))
            excluded[tag][0] += 1
            excluded[tag][gate] += 1
            pointers[(tag, line)] = (gate, selected[1] if gate == 5 else "")
    return dates, excluded, pointers


def cholesky(matrix, rhs):
    """Solve the positive-definite ridge system by triangular substitution."""
    size = len(rhs)
    lower = [[0.0] * size for _ in rhs]
    for i in range(size):
        for j in range(i + 1):
            partial = matrix[i][j] - math.fsum(lower[i][k] * lower[j][k] for k in range(j))
            lower[i][j] = math.sqrt(partial) if i == j else partial / lower[j][j]
    forward = []
    for i in range(size):
        forward.append((rhs[i] - math.fsum(lower[i][j] * forward[j]
                                            for j in range(i))) / lower[i][i])
    coefficients = [0.0] * size
    for i in range(size - 1, -1, -1):
        coefficients[i] = (forward[i] - math.fsum(lower[j][i] * coefficients[j]
                                                  for j in range(i + 1, size))) / lower[i][i]
    return coefficients


def errors(training, evaluation, use_shared, use_tempo):
    def columns(record):
        base = list(record[4])
        if use_shared:
            base.append(record[3])
        if use_tempo:
            base.append(record[2])
        return base

    train_levels = list(zip(*(columns(record) for record in training)))
    n = len(training)
    center = [math.fsum(values) / n for values in train_levels]
    scale = [math.sqrt(math.fsum((v - c) ** 2 for v in values) / n) or 1
             for values, c in zip(train_levels, center)]

    def design(record):
        return [1.0] + [(x - avg) / sd for x, avg, sd in zip(columns(record), center, scale)]

    normalized = [design(record) for record in training]
    width = len(center) + 1
    matrix = [[math.fsum(row[i] * row[j] for row in normalized) + int(0 < i == j)
               for j in range(width)] for i in range(width)]
    rhs = [math.fsum(row[i] * record[1] for row, record in zip(normalized, training))
           for i in range(width)]
    fitted = cholesky(matrix, rhs)
    return [(record[1] - math.fsum(x * c for x, c in zip(design(record), fitted))) ** 2
            for record in evaluation]


def estimate(dates, development, shared):
    values = {}
    for tag in development + LATER:
        training = [row for date in development if date != tag for row in dates[date]]
        evaluation = dates[tag]
        weights = Counter(row[0] for row in evaluation)
        losses = [errors(training, evaluation, shared, use_tempo) for use_tempo in (False, True)]
        values[tag] = {
            "cues": len(evaluation), "replies": len(weights),
            "cues_to_shared": sum(n for n in weights.values() if n > 1),
            "max_multiplicity": max(weights.values()),
            "weights_equal": len(set(weights.values())) == 1,
            "cue_losses": [math.fsum(arm) / len(arm) for arm in losses],
            "reply_losses": [math.fsum(error / weights[record[0]]
                                      for error, record in zip(arm, evaluation)) / len(weights)
                             for arm in losses],
        }
    return values


def check(path):
    dates, exclusions, pointers = roster(path)
    scorer = runpy.run_path(str(Path(__file__).with_name("score.py")))
    main, rows = scorer["run"](path)
    expected = {(tag, cue): (gate, reply)
                for label, tag, cue, reply, gate in rows if label == "eligibility"}
    if pointers != expected or exclusions != main["exclusions"]:
        raise ValueError("Independent source row and target match disagrees")
    variants = {
        "primary": estimate(dates, DEVELOPMENT, False),
        "shared": estimate(dates, DEVELOPMENT, True),
        "without_sw061b": estimate(dates, tuple(t for t in DEVELOPMENT if t != "sw061b"), False),
    }
    worst = 0.0
    for name, values in variants.items():
        original = main["variants"][name]
        if values.keys() != original.keys():
            raise ValueError("Independent dates disagree")
        for tag, check_values in values.items():
            for key, actual in check_values.items():
                target = original[tag][key]
                if key in ("cue_losses", "reply_losses"):
                    worst = max(worst, *(abs(a - b) for a, b in zip(actual, target)))
                elif target != actual:
                    raise ValueError(f"Independent count differs in {name}, {tag}, {key}")
    if worst > 1e-10:
        raise ValueError(f"Independent loss disagrees by {worst}")
    for group, expected_gain in ((DEVELOPMENT, 0.01282), (LATER, 0.00670)):
        observed = math.fsum(values["cue_losses"][0] - values["cue_losses"][1]
                             for tag, values in variants["primary"].items()
                             if tag in group) / len(group)
        if abs(observed - expected_gain) > 5.1e-6:
            raise ValueError(f"Parent gain differs: {observed}")
    print("Independent roster and per-date loss checks passed")
    print(f"Checked {len(pointers)} cue rows; maximum loss difference {worst:.3g}")
    scorer["display"](main)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    check(parser.parse_args().csv)
