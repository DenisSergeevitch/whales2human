"""Replay T-269 with two evaluation units. Requires the pinned S01 CSV."""

import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass, replace
from hashlib import sha256
import json
import math
from pathlib import Path
from statistics import mean

SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
DEV = "sw106a sw114b sw119a sw061b sw078a sw085a sw090a".split()
LATER = "sw091b sw097a sw100b sw115b sw133b sw134a".split()
EXPECTED = [(2491, 7, 1222, 569, 134, 559), (592, 1, 228, 168, 32, 163)]
EPS = 1e-10


@dataclass(frozen=True)
class Mark:
    row: int
    role: str
    start: float
    gaps: tuple

    @property
    def end(self):
        return self.start + sum(self.gaps, 0.0)

    @property
    def valid(self):
        return len(self.gaps) >= 2 and all(0 < gap <= 1 for gap in self.gaps)

    @property
    def tempo(self):
        return math.log(sum(self.gaps, 0.0) / len(self.gaps))


@dataclass(frozen=True)
class Case:
    cue: int
    reply: int
    base: tuple
    shared: float
    tempo: float
    outcome: float


def read(path):
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected the pinned S01 dialogue CSV")
    recordings = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row, record in enumerate(csv.DictReader(stream), 2):
            rec = record["REC"]
            if rec[:6] in DEV + LATER:
                recordings[rec].append(Mark(
                    row, record["Whale"], float(record["TsTo"]),
                    tuple(float(record[f"ICI{k}"])
                          for k in range(1, int(record["nClicks"]))),
                ))
    return {rec: sorted(marks, key=lambda mark: (mark.start, mark.row))
            for rec, marks in sorted(recordings.items())}


def select(marks, cue):
    if not cue.valid:
        return 1, None
    other = [mark for mark in marks if mark.role != cue.role]
    end = cue.end
    if any(mark.start <= end and mark.end > cue.start for mark in other):
        return 2, None
    reply = next((mark for mark in other if end < mark.start <= end + 10), None)
    if reply is None:
        return 3, None
    history = next((mark for mark in reversed(other)
                    if mark.role == reply.role
                    and cue.start - 60 <= mark.start < cue.start), None)
    if not reply.valid or history is None or not history.valid:
        return 4, None
    preceding = [mark for mark in other if mark.start < cue.start]
    since = min(60, cue.start - preceding[-1].start) if preceding else 60
    recent = [mark for mark in marks if cue.start - 30 <= mark.start < cue.start]
    counts = Counter(mark.role == cue.role for mark in recent)
    shared = [mark.tempo for mark in recent if mark.valid and mark.end <= cue.start]
    base = (
        history.tempo, math.log1p(since), counts[False], counts[True],
        math.log(reply.start - end),
    )
    return 5, Case(cue.row, reply.row, base, mean(shared) if shared else history.tempo,
                   cue.tempo, reply.tempo)


def build(path, case_rows):
    opportunities = {tag: [] for tag in DEV + LATER}
    exclusions = {tag: [0] * 6 for tag in DEV + LATER}
    for rec, marks in read(path).items():
        tag = rec[:6]
        indices = {mark.row: index for index, mark in enumerate(marks)}
        for cue in marks:
            gate, case = select(marks, cue)
            exclusions[tag][0] += 1
            exclusions[tag][gate] += 1
            case_rows.append(("eligibility", tag, cue.row, case.reply if case else "", gate))
            if case is None:
                continue
            opportunities[tag].append(case)

            # Change the eligible reply's gaps without moving its onset.
            reply_index = indices[case.reply]
            reply = marks[reply_index]
            changed = replace(reply, gaps=tuple(gap / 2 for gap in reply.gaps))
            altered_marks = list(marks)
            altered_marks[reply_index] = changed
            altered_gate, altered = select(altered_marks, cue)
            if altered_gate != gate or altered != replace(case, outcome=changed.tempo):
                raise ValueError("Reply gaps affected eligibility or predictors")
    totals = [tuple(map(sum, zip(*(exclusions[tag] for tag in panel))))
              for panel in (DEV, LATER)]
    if totals != EXPECTED:
        raise ValueError(f"Eligibility differs from parent: {totals}")
    return opportunities, exclusions


def solve(matrix, rhs):
    """Pivoted elimination for the small ridge normal equations."""
    augmented = [list(row) + [value] for row, value in zip(matrix, rhs)]
    width = len(matrix)
    for i in range(width):
        pivot = max(range(i, width), key=lambda j: abs(augmented[j][i]))
        augmented[i], augmented[pivot] = augmented[pivot], augmented[i]
        divisor = augmented[i][i]
        augmented[i] = [entry / divisor for entry in augmented[i]]
        for j in range(width):
            if j != i:
                multiplier = augmented[j][i]
                augmented[j] = [a - multiplier * b
                                for a, b in zip(augmented[j], augmented[i])]
    return [row[-1] for row in augmented]


def predictors(case, add_cue, add_shared):
    return case.base + ((case.shared,) if add_shared else ()) + ((case.tempo,) if add_cue else ())


def fit(train, add_cue, add_shared):
    raw = [predictors(case, add_cue, add_shared) for case in train]
    columns = list(zip(*raw))
    centers = [mean(column) for column in columns]
    scales = [math.sqrt(mean([(value - center) ** 2 for value in column])) or 1
              for column, center in zip(columns, centers)]

    def standardized(row):
        return (1.0,) + tuple((value - center) / scale
                              for value, center, scale in zip(row, centers, scales))

    design = [standardized(row) for row in raw]
    cols = list(zip(*design))
    matrix = [[math.fsum(a * b for a, b in zip(ci, cj)) + (i == j and i > 0)
               for j, cj in enumerate(cols)] for i, ci in enumerate(cols)]
    rhs = [math.fsum(value * case.outcome for value, case in zip(column, train))
           for column in cols]
    weights = solve(matrix, rhs)

    def predict(case):
        return math.fsum(w * x for w, x in zip(
            weights, standardized(predictors(case, add_cue, add_shared)),
        ))
    return predict


def summarize(cases, losses):
    target_losses = defaultdict(list)
    for case, pair in zip(cases, losses):
        target_losses[case.reply].append(pair)
    by_reply = [tuple(map(mean, zip(*group))) for group in target_losses.values()]
    sizes = [len(group) for group in target_losses.values()]
    return {
        "cues": len(cases), "replies": len(sizes),
        "cues_to_shared": sum(size for size in sizes if size > 1),
        "max_multiplicity": max(sizes), "weights_equal": len(set(sizes)) == 1,
        "cue_losses": list(map(mean, zip(*losses))),
        "reply_losses": list(map(mean, zip(*by_reply))),
    }


def trial(opportunities, dev, shared, label, case_rows):
    result = {}
    for tag in dev + LATER:
        train = [case for source in dev if source != tag for case in opportunities[source]]
        cases = opportunities[tag]
        base = fit(train, False, shared)
        cue = fit(train, True, shared)
        losses = [((base(case) - case.outcome) ** 2, (cue(case) - case.outcome) ** 2)
                  for case in cases]
        for case, (base_loss, cue_loss) in zip(cases, losses):
            if base_loss <= cue_loss:
                case_rows.append((label, tag, case.cue, case.reply, base_loss - cue_loss))
        result[tag] = summarize(cases, losses)
    return result


def run(path):
    case_rows = []
    opportunities, exclusions = build(path, case_rows)
    variants = {
        "primary": trial(opportunities, DEV, False, "primary", case_rows),
        "shared": trial(opportunities, DEV, True, "shared", case_rows),
        "without_sw061b": trial(opportunities, [tag for tag in DEV if tag != "sw061b"],
                                False, "without_sw061b", case_rows),
    }
    return {"exclusions": exclusions, "variants": variants}, case_rows


def gain(losses):
    return losses[0] - losses[1]


def panels(scores):
    return [[scores[tag] for tag in tags if tag in scores] for tags in (DEV, LATER)]


def display(result):
    for label, scores in result["variants"].items():
        print(label)
        for tag, score in scores.items():
            print(f"{tag}: {score['cues']} cues, {score['replies']} replies, "
                  f"{score['cues_to_shared']} cues to shared, "
                  f"maximum {score['max_multiplicity']}, equal weights {score['weights_equal']}; "
                  f"cue gain {gain(score['cue_losses']):+.8f}, "
                  f"reply gain {gain(score['reply_losses']):+.8f}")
        for name, panel in zip(("development", "later"), panels(scores)):
            gains = {}
            print(f"{name}: {sum(row['cues'] for row in panel)} cues, "
                  f"{sum(row['replies'] for row in panel)} replies")
            for unit in ("cue", "reply"):
                key = f"{unit}_losses"
                totals = tuple(map(mean, zip(*(row[key] for row in panel))))
                gains[unit] = gain(totals)
                each = [gain(row[key]) for row in panel]
                deletes = [mean(each[:i] + each[i + 1:]) for i in range(len(each))]
                print(f"  {unit} losses {totals[0]:.8f} vs {totals[1]:.8f}, "
                      f"gain {gains[unit]:+.8f}, drop-date {min(deletes):+.8f} to {max(deletes):+.8f}")
            if gains["cue"] <= EPS:
                verdict = "positive cue-weighted gain absent"
            elif gains["reply"] <= 0:
                verdict = "reversal"
            elif gains["reply"] <= gains["cue"] / 2:
                verdict = "material attenuation"
            else:
                verdict = "attenuation criterion not met"
            print(f"  {verdict}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--cases", type=Path)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    result, case_rows = run(args.csv)
    if args.cases:
        with args.cases.open("w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file, delimiter="\t")
            writer.writerow(("rule", "tag", "cue", "reply", "gate_or_gain"))
            writer.writerows(case_rows)
    if args.json:
        print(json.dumps(result))
    else:
        display(result)


if __name__ == "__main__":
    main()
