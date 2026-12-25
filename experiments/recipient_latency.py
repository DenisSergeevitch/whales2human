"""NEW: test whether a fast opening shortens another role's next start.

Usage:
    python3 -I experiments/recipient_latency.py DIALOGUES.csv [--rows]
    python3 -I experiments/recipient_latency.py --self-check

The input is the pinned S01 release described in SOURCES.md. No packages or
network access are needed. The plan and all frozen rules are in
recipient-latency-plan.md.

The analysis is retrospective: the first observed different-role return in the
next 10 s selects the recipient role, and latest-cue deduplication also uses
that return. It is not a real-time forecast at the fifth click. Use
--exclude-disputed for the cross-tag wearer-assignment sensitivity.
"""
import argparse
import csv
import hashlib
import math
import random
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path

HASH = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
# One view per development date, fixed before looking at this rule's outcomes.
TAG_DATE = {
    "sw106a": "2014-04-16",
    "sw114b": "2014-04-24",
    "sw119a": "2014-04-29",
    "sw061b": "2015-03-02",
    "sw078a": "2015-03-19",
    "sw085a": "2015-03-26",
    "sw090a": "2015-03-31",
}
# Load the other development views only to detect disputed cross-tag wearers.
DEVELOPMENT_TAG_DATE = {
    **TAG_DATE,
    "sw106b": "2014-04-16", "sw114a": "2014-04-24",
    "sw119b": "2014-04-29", "sw078b": "2015-03-19",
    "sw078c": "2015-03-19", "sw090b": "2015-03-31",
}
DUPLICATE_GAP_TOLERANCE = .002


def load_rows(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASH:
        raise ValueError(f"{path} differs from the pinned S01 release")
    rows = []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for number, row in enumerate(csv.DictReader(stream), start=2):
            tag = row["REC"][:6]
            if tag not in DEVELOPMENT_TAG_DATE:
                continue
            n = int(row["nClicks"])
            gaps = [float(row[f"ICI{i}"]) for i in range(1, n)]
            start = float(row["TsTo"])
            duration = float(row["Duration"])
            # Never let an annotated row end before its own annotated clicks.
            end = start + max(duration, sum(gaps))
            rows.append({
                "date": DEVELOPMENT_TAG_DATE[tag], "tag": tag, "rec": row["REC"],
                "row": number, "role": row["Whale"], "n": n,
                "gaps": gaps, "start": start, "end": end,
            })
    return rows


def disputed_wearer_rows(rows):
    """Return row numbers with a cross-tag duplicate role-1 five-click view."""
    by_date = defaultdict(list)
    for row in rows:
        if (row["role"] == "1" and row["n"] == 5
                and len(row["gaps"]) == 4
                and all(gap > 0 for gap in row["gaps"])):
            by_date[row["date"]].append(row)
    disputed = set()
    for group in by_date.values():
        for row in group:
            if any(other["tag"] != row["tag"]
                   and max(abs(a - b) for a, b in zip(row["gaps"], other["gaps"]))
                   < DUPLICATE_GAP_TOLERANCE
                   for other in group):
                disputed.add(row["row"])
    return disputed


def candidates(rows):
    """Build retrospective pairs and count exclusions before deduplication."""
    by_recording = defaultdict(list)
    for row in rows:
        by_recording[row["rec"]].append(row)
    for group in by_recording.values():
        group.sort(key=lambda row: (row["start"], row["row"]))

    counts = Counter()
    result = []
    for recording, group in by_recording.items():
        others = [row for row in group if row["role"] != "1"]
        for cue in group:
            if cue["role"] != "1" or cue["n"] != 5:
                continue
            counts["role1_five"] += 1
            if len(cue["gaps"]) != 4 or any(gap <= 0 for gap in cue["gaps"]):
                counts["invalid_gaps"] += 1
                continue
            span = sum(cue["gaps"])
            fifth = cue["start"] + span
            # A different role already sounding, or starting since cue onset,
            # means the proposed response may already have begun.
            if any(row["start"] <= fifth and row["end"] > cue["start"]
                   for row in others):
                counts["already_active"] += 1
                continue
            future = [row for row in others
                      if fifth < row["start"] <= fifth + 10]
            if not future:
                counts["no_return_10s"] += 1
                continue
            recipient = min(future, key=lambda row: (row["start"], row["row"]))
            history_rows = [row for row in group
                            if row["role"] == recipient["role"]
                            and row["start"] < cue["start"]
                            and row["end"] <= cue["start"]]
            if len(history_rows) < 2:
                counts["insufficient_history"] += 1
                continue
            history = history_rows[-1]["start"] - history_rows[-2]["start"]
            if history <= 0:
                counts["invalid_history"] += 1
                continue
            activity = sum(
                fifth - 10 <= row["start"] <= fifth
                for row in group if row["role"] == recipient["role"]
            )
            result.append({
                "date": cue["date"], "rec": recording,
                "cue_row": cue["row"], "recipient_row": recipient["row"],
                "role": recipient["role"], "fifth": fifth,
                "fast": int(span < 0.5), "history": history,
                "activity": activity, "latency": recipient["start"] - fifth,
                "short": int(recipient["start"] - fifth <= 2),
            })
            counts["candidate_pairs"] += 1
    return result, counts


def candidates_with_disputed(rows, disputed_rows):
    """Remove disputed role-1 cue rows without changing other cue logic."""
    selected_disputed = {row["row"] for row in rows if row["row"] in disputed_rows}
    result, counts = candidates(
        [row for row in rows if row["row"] not in selected_disputed])
    counts["role1_five"] += len(selected_disputed)
    counts["disputed_wearer"] = len(selected_disputed)
    return result, counts


def analysis_pairs(rows, exclude_disputed, disputed_rows):
    if not exclude_disputed:
        return candidates(rows)
    result, counts = candidates_with_disputed(rows, disputed_rows)
    original_pairs, _ = candidates(rows)
    print(f"Disputed wearer cues excluded before pairing: {counts['disputed_wearer']}; "
          f"candidate pairs removed: {len(original_pairs) - len(result)}")
    return result, counts


def deduplicate(pairs):
    """Retrospectively keep the latest cue for each observed recipient start."""
    latest = {}
    ordered = sorted(pairs, key=lambda pair: (
        pair["rec"], pair["recipient_row"], pair["fifth"], pair["cue_row"]
    ))
    for pair in ordered:
        latest[(pair["rec"], pair["recipient_row"])] = pair
    result = sorted(latest.values(), key=lambda pair: (
        pair["date"], pair["rec"], pair["cue_row"]
    ))
    return result, len(pairs) - len(result)


def design_row(pair, acoustic, fast_value=None):
    fast = pair["fast"] if fast_value is None else fast_value
    row = [1.0, math.log(pair["history"]), float(pair["activity"])]
    if acoustic:
        row.append(float(fast))
    return row


def fit(pairs, acoustic, fast_values=None):
    """Small ridge-stabilized least-squares fit using only the standard library."""
    if not pairs:
        raise ValueError("cannot fit an empty sample")
    x = [design_row(pair, acoustic,
                    None if fast_values is None else fast_values[i])
         for i, pair in enumerate(pairs)]
    y = [math.log(pair["latency"]) for pair in pairs]
    width = len(x[0])
    matrix = [[0.0] * (width + 1) for _ in range(width)]
    for i in range(width):
        for j in range(width):
            matrix[i][j] = sum(row[i] * row[j] for row in x)
        matrix[i][width] = sum(row[i] * value for row, value in zip(x, y))
        matrix[i][i] += 1e-8
    # Gauss-Jordan elimination with partial pivoting.
    for column in range(width):
        pivot = max(range(column, width), key=lambda row: abs(matrix[row][column]))
        if abs(matrix[pivot][column]) < 1e-12:
            raise ValueError("singular regression design")
        matrix[column], matrix[pivot] = matrix[pivot], matrix[column]
        divisor = matrix[column][column]
        matrix[column] = [value / divisor for value in matrix[column]]
        for row in range(width):
            if row == column:
                continue
            factor = matrix[row][column]
            if factor:
                matrix[row] = [a - factor * b
                               for a, b in zip(matrix[row], matrix[column])]
    return [matrix[i][width] for i in range(width)]


def predict(coefficients, pair, acoustic):
    return sum(a * b for a, b in zip(coefficients, design_row(pair, acoustic)))


def cross_validate(pairs, dates):
    folds = []
    for date in dates:
        test = [pair for pair in pairs if pair["date"] == date]
        train = [pair for pair in pairs if pair["date"] != date]
        if not test or not train:
            continue
        if len({pair["fast"] for pair in train}) < 2:
            folds.append({"date": date, "inconclusive": "no fast/slow training variation"})
            continue
        baseline = fit(train, False)
        acoustic = fit(train, True)
        items = []
        for pair in test:
            observed = math.log(pair["latency"])
            pred0 = predict(baseline, pair, False)
            pred1 = predict(acoustic, pair, True)
            items.append({"pair": pair, "observed": observed,
                          "baseline": pred0, "acoustic": pred1})
        mse0 = sum((item["observed"] - item["baseline"]) ** 2 for item in items) / len(items)
        mse1 = sum((item["observed"] - item["acoustic"]) ** 2 for item in items) / len(items)
        folds.append({"date": date, "items": items, "baseline_mse": mse0,
                      "acoustic_mse": mse1, "gain": mse0 - mse1,
                      "fast_coefficient": acoustic[-1]})
    return folds


def permutation_null(pairs, repetitions=2000):
    """Rotate fast labels within recording and recipient-role strata."""
    groups = defaultdict(list)
    for i, pair in enumerate(pairs):
        groups[(pair["rec"], pair["role"])].append(i)
    observed = fit(pairs, True)[-1]
    rng = random.Random(0)
    null = []
    for _ in range(repetitions):
        values = [pair["fast"] for pair in pairs]
        for indices in groups.values():
            shuffled = [values[i] for i in indices]
            rng.shuffle(shuffled)
            for i, value in zip(indices, shuffled):
                values[i] = value
        null.append(fit(pairs, True, values)[-1])
    two_sided = (1 + sum(abs(value) >= abs(observed) - 1e-12 for value in null)) / (len(null) + 1)
    negative = (1 + sum(value <= observed + 1e-12 for value in null)) / (len(null) + 1)
    return observed, null, two_sided, negative


def sign_flip_check(folds):
    gains = [fold["gain"] for fold in folds if "gain" in fold]
    if not gains:
        return None
    observed = sum(gains) / len(gains)
    favorable = 0
    for signs in product((-1, 1), repeat=len(gains)):
        value = sum(sign * gain for sign, gain in zip(signs, gains)) / len(gains)
        favorable += value >= observed - 1e-12
    return observed, favorable, 2 ** len(gains)


def self_check():
    # Exact recovery of a known four-term model, plus latest-cue deduplication.
    pairs = []
    for history in (1.0, 2.0, 4.0):
        for activity in (0.0, 1.0, 3.0):
            for fast in (0, 1):
                latency = math.exp(0.2 + 0.3 * math.log(history)
                                   - 0.1 * activity - 0.4 * fast)
                pairs.append({"history": history, "activity": activity,
                              "fast": fast, "latency": latency})
    coefficients = fit(pairs, True)
    expected = [0.2, 0.3, -0.1, -0.4]
    assert max(abs(a - b) for a, b in zip(coefficients, expected)) < 1e-5
    candidates_ = [
        {"rec": "r", "recipient_row": 9, "fifth": 1.0, "cue_row": 2,
         "date": "d"},
        {"rec": "r", "recipient_row": 9, "fifth": 2.0, "cue_row": 3,
         "date": "d"},
    ]
    unique, removed = deduplicate(candidates_)
    assert removed == 1 and unique[0]["cue_row"] == 3
    duplicate_rows = [
        {"row": 1, "date": "d", "tag": "a", "role": "1", "n": 5,
         "gaps": [.1, .1, .1, .1]},
        {"row": 2, "date": "d", "tag": "b", "role": "1", "n": 5,
         "gaps": [.1001, .1, .1, .1]},
        {"row": 3, "date": "d", "tag": "c", "role": "1", "n": 5,
         "gaps": [.2, .2, .2, .2]},
    ]
    assert disputed_wearer_rows(duplicate_rows) == {1, 2}
    same_tag = [dict(duplicate_rows[0], row=4), dict(duplicate_rows[0], row=5)]
    assert disputed_wearer_rows(same_tag) == set()
    print("self-check passed: regression, deduplication and disputed-view detection")


def analyze(path, show_rows=False, exclude_disputed=False):
    all_rows = load_rows(path)
    rows = [row for row in all_rows if row["tag"] in TAG_DATE]
    disputed = disputed_wearer_rows(all_rows) if exclude_disputed else set()
    print("Retrospective comparison: recipient role and latest-cue selection use the observed 10 s return.")
    pairs, counts = analysis_pairs(rows, exclude_disputed, disputed)
    pairs, removed = deduplicate(pairs)
    counts["duplicate_targets_removed"] = removed
    counts["scored_unique_starts"] = len(pairs)
    dates = sorted({pair["date"] for pair in pairs})
    folds = cross_validate(pairs, dates)
    valid = [fold for fold in folds if "gain" in fold]
    print(f"S01 rows in selected one-tag views: {len(rows)}")
    print(f"Role-1 five-click cues: {counts['role1_five']}; invalid gaps: {counts['invalid_gaps']}")
    print(f"Already active: {counts['already_active']}; no return within 10 s: {counts['no_return_10s']}; "
          f"insufficient history: {counts['insufficient_history']}; invalid history: {counts['invalid_history']}")
    print(f"Candidate pairs: {counts['candidate_pairs']}; duplicate targets removed: {removed}; "
          f"scored unique recipient starts: {len(pairs)}")
    print(f"Fast/slow among scored pairs: {sum(p['fast'] for p in pairs)}/{len(pairs)-sum(p['fast'] for p in pairs)}")
    print(f"Starts within 2 s: {sum(p['short'] for p in pairs)}/{len(pairs)}")
    print("date | n | fast/slow | short fast/slow | baseline MSE | acoustic MSE | gain | fast coef")
    for fold in folds:
        if "gain" not in fold:
            print(f"{fold['date']} | inconclusive: {fold['inconclusive']}")
            continue
        test = [item["pair"] for item in fold["items"]]
        fast = [pair for pair in test if pair["fast"]]
        slow = [pair for pair in test if not pair["fast"]]
        print(f"{fold['date']} | {len(test)} | {len(fast)}/{len(slow)} | "
              f"{sum(p['short'] for p in fast)}/{len(fast)}/{sum(p['short'] for p in slow)}/{len(slow)} | "
              f"{fold['baseline_mse']:.6f} | {fold['acoustic_mse']:.6f} | "
              f"{fold['gain']:.6f} | {fold['fast_coefficient']:.6f}")
    if valid:
        mean_gain = sum(fold["gain"] for fold in valid) / len(valid)
        print(f"Equal-date held-out gain: {mean_gain:.6f} log² over {len(valid)} dates")
        check = sign_flip_check(valid)
        print(f"Date sign flips as favorable: {check[1]}/{check[2]}")
        largest = max(pairs and dates or [], key=lambda date: sum(p["date"] == date for p in pairs))
        remaining = [pair for pair in pairs if pair["date"] != largest]
        remaining_folds = [fold for fold in cross_validate(
            remaining, sorted({pair["date"] for pair in remaining})) if "gain" in fold]
        if remaining_folds:
            deleted_gain = sum(fold["gain"] for fold in remaining_folds) / len(remaining_folds)
            print(f"Largest-date deletion ({largest}, n={sum(p['date'] == largest for p in pairs)}): "
                  f"gain {deleted_gain:.6f}")
        misses = [item for fold in valid for item in fold["items"]
                  if abs(item["observed"] - item["acoustic"]) > math.log(2)]
        total = sum(len(fold["items"]) for fold in valid)
        print(f"Factor-of-two acoustic misses: {len(misses)}/{total}")
        for item in sorted(misses, key=lambda item: abs(item["observed"] - item["acoustic"]), reverse=True)[:20]:
            pair = item["pair"]
            print(f"  miss {pair['date']} {pair['rec']} cue row {pair['cue_row']} -> "
                  f"recipient row {pair['recipient_row']}: latency {pair['latency']:.3f}s, "
                  f"predicted {math.exp(item['acoustic']):.3f}s")
    if pairs:
        observed, null, two_sided, negative = permutation_null(pairs)
        print(f"Pooled acoustic fast coefficient: {observed:.6f}")
        print(f"Within-recording/role rotation null mean: {sum(null)/len(null):.6f}; "
              f"two-sided p={two_sided:.4f}; negative-direction p={negative:.4f} (2,000 rotations, seed 0)")
    if show_rows:
        print("rows: date,recording,cue_row,recipient_row,fast,history,activity,latency_s,short")
        for pair in pairs:
            print(f"{pair['date']},{pair['rec']},{pair['cue_row']},{pair['recipient_row']},"
                  f"{pair['fast']},{pair['history']:.6f},{pair['activity']},"
                  f"{pair['latency']:.6f},{pair['short']}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dialogues", type=Path, nargs="?")
    parser.add_argument("--rows", action="store_true")
    parser.add_argument("--self-check", action="store_true")
    parser.add_argument("--exclude-disputed", action="store_true",
                        help="exclude cross-tag duplicate role-1 wearer cues before pairing")
    args = parser.parse_args()
    if args.self_check:
        self_check()
        return
    if not args.dialogues:
        parser.error("provide the S01 dialogue CSV or --self-check")
    analyze(args.dialogues, args.rows, args.exclude_disputed)


if __name__ == "__main__":
    main()
