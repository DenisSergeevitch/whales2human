"""Replay T-3217 on immutable derived HICEAS tables."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from fractions import Fraction
import hashlib
from itertools import combinations, product
import json
from pathlib import Path
from statistics import mean, median
import subprocess


BASE = "b03d103cabc09ad190b9404eef9f31bd250adbb5"
HASHES = {
    "hawaii-codas.csv": "04df1e8bec4fb3bce690b22d05907c230fab2968a7a2e4c9f48d2c12a0f99ba0",
    "hawaii-codas-minutes.csv": "f99bafc2a8d71b2bba0a93c9436eb7cd1e423d7e06c8159ae1d3ecbb8f7532e8",
    "hawaii-codas-noaa-times.csv": "5e3e488acaa83005b6c9070aa6532666286989fdee9e34003fa3a599cb10e8f7",
    "hawaii-codas-encounters.csv": "5967a39e721ffb9d7ab20a0d706ecfa26fd75d4eb28d6e7bb45540c433f7ea66",
    "who-clicks/codas-voices.csv": "879389406673e17bd6e079bd2721025f433a3f36cd6bd66ad8345a7f4e9d59dc",
}
GROUPS = {
    "1706-41": "2017-07-16", "1706-58": "2017-07-19", "1706-77": "2017-07-22",
    "1706-121": "2017-07-31", "1706-168": "2017-08-19", "1705-97": "2017-09-04",
    "1706-285": "2017-09-18", "1705-264": "2017-10-28",
}
FLAGS = {"double", "echo", "loose", "endfire", "turning", "edge"}


def read(name):
    data = subprocess.check_output(["git", "show", f"{BASE}:experiments/{name}"])
    if hashlib.sha256(data).hexdigest() != HASHES[name]:
        raise ValueError(f"Input hash mismatch: {name}")
    return list(csv.DictReader(data.decode("utf-8").splitlines()))


def overlaps(lo, hi, start, end):
    return lo < end and start <= hi


def union(intervals):
    merged = []
    for start, end in sorted(intervals):
        if not merged or start > merged[-1][1]:
            merged.append((start, end))
        else:
            merged[-1] = (merged[-1][0], max(end, merged[-1][1]))
    return merged


def seconds_since(value, key):
    delta = datetime.fromisoformat(value) - datetime.fromisoformat(key[:10])
    return Decimal(delta.days * 86400 + delta.seconds) + Decimal(delta.microseconds) / 1000000


@dataclass(frozen=True)
class Run:
    index: int
    start: Decimal
    end: Decimal
    delay: Decimal
    level: Decimal
    marks: tuple
    other_mark: bool


def covered_runs():
    encounters = {row["encounter"]: row["field_encounter"]
                  for row in read("hawaii-codas-encounters.csv")}
    minutes = defaultdict(list)
    for row in read("hawaii-codas-minutes.csv"):
        start = Decimal(row["start"])
        minutes[row["encounter"]].append((start, start + Decimal(row["seconds"]), row["file"]))
    sperm, other = defaultdict(list), defaultdict(list)
    for row in read("hawaii-codas-noaa-times.csv"):
        key, name = row["encounter"], row["species"].strip()
        if name:
            marks = sperm if name == "Sperm whale" else other
            marks[key].append(tuple(seconds_since(row[col], key) for col in ("start_utc", "end_utc")))
    sperm = {key: union(spans) for key, spans in sperm.items()}
    blocks, counts, row_misses = defaultdict(list), defaultdict(Counter), []

    for index, row in enumerate(read("hawaii-codas.csv")):
        key = row["encounter"]
        group = encounters[key]
        if group not in GROUPS:
            continue
        counts[group]["catalogue"] += 1
        reason = None
        if Decimal(row["likely"]) < Decimal(".50") or FLAGS.intersection(row["flags"].split()):
            reason = "catalogue gate"
        else:
            start, end, delay, level = (Decimal(row[k]) for k in ("start", "end", "delay_ms", "level_db"))
            gaps = tuple(Decimal(gap) / 1000 for gap in row["gaps_ms"].split())
            if (
                not all(x.is_finite() for x in (start, end, delay, level, *gaps))
                or int(row["clicks"]) < 4
                or len(gaps) != int(row["clicks"]) - 1
                or any(gap <= 0 for gap in gaps)
            ):
                reason = "invalid timing or marks"
            else:
                marks = [start]
                for gap in gaps:
                    marks.append(marks[-1] + gap)
                end = max(end, marks[-1])
                lo, hi = start - 3, end + 3
                files = [span for span in minutes[key] if overlaps(lo, hi, *span[:2])]
                whale = [span for span in sperm.get(key, ()) if span[0] <= lo and hi < span[1]]
                if len(files) != 1 or not (files[0][0] <= lo and hi < files[0][1]
                                           and files[0][1] - files[0][0] >= 60):
                    reason = "file coverage"
                elif len(whale) != 1:
                    reason = "sperm mark coverage"
                else:
                    mixed = any(overlaps(lo, hi, *span) for span in other[key])
                    blocks[group, key, files[0], whale[0]].append(
                        Run(index, start, end, delay, level, tuple(marks), mixed)
                    )
                    counts[group]["covered"] += 1
        if reason is not None:
            counts[group][reason] += 1
            row_misses.append((index, reason))
    return blocks, counts, row_misses


def echo(a, b):
    for left, right in product(combinations(a.marks, 3), combinations(b.marks, 3)):
        offsets = [t - s for s, t in zip(left, right)]
        if max(offsets) - min(offsets) <= Decimal(".004"):
            return True
    return False


def edge_gaps(bracket):
    left, middle, right = bracket
    return middle.start - left.start, right.start - middle.start


def ids(bracket):
    return tuple(row.index for row in bracket)


def brackets_for(rows):
    choices = {"AAA": {}, "ABA": {}}
    echoes = {}
    vetoes = Counter()
    for left, mid, right in combinations(sorted(rows, key=lambda row: (row.start, row.index)), 3):
        trial = left, mid, right
        left_gap, right_gap = edge_gaps(trial)
        if left.end >= mid.start or mid.end >= right.start or max(left_gap, right_gap) > 15:
            continue
        if round(abs(left.delay - right.delay), 3) > Decimal(".300"):
            continue
        deltas = (mid.delay - left.delay, mid.delay - right.delay)
        distances = tuple(round(abs(value), 3) for value in deltas)
        if max(distances) <= Decimal(".300"):
            label = "AAA"
        elif min(distances) >= 1 and deltas[0] * deltas[1] > 0:
            label = "ABA"
        else:
            continue
        for a, b in combinations(trial, 2):
            if (a.index, b.index) not in echoes:
                echoes[a.index, b.index] = echo(a, b)
            if echoes[a.index, b.index]:
                vetoes[label] += 1
                break
        else:
            rank = left_gap + right_gap, max(left_gap, right_gap), left.index, right.index
            old = choices[label].get(mid.index)
            if old is None or rank < old[0]:
                choices[label][mid.index] = (rank, trial)
    return {label: [trial for _, trial in selected.values()] for label, selected in choices.items()}, vetoes


def match_brackets(brackets):
    edges = []
    for aba, aaa in product(brackets["ABA"], brackets["AAA"]):
        if set(ids(aba)).intersection(ids(aaa)):
            continue
        separation = abs(aba[1].start - aaa[1].start)
        level = abs(aba[1].level - aaa[1].level)
        gap_diffs = [abs(x - y) for x, y in zip(edge_gaps(aba), edge_gaps(aaa))]
        if separation <= 15 and level <= 6 and max(gap_diffs) <= 5:
            rank = sum(gap_diffs), separation, level, aba[1].index, aaa[1].index
            edges.append((rank, aba, aaa))
    used = set()
    pairs = []
    for _, aba, aaa in sorted(edges, key=lambda edge: edge[0]):
        middle_ids = {aba[1].index, aaa[1].index}
        if used.isdisjoint(middle_ids):
            used.update(middle_ids)
            pairs.append((aba, aaa))
    matched = {ids(trial) for pair in pairs for trial in pair}
    unmatched = [(kind, ids(trial)) for kind, trials in brackets.items()
                 for trial in trials if ids(trial) not in matched]
    return pairs, unmatched


def pulse_values():
    values = {}
    invalid = set()
    for row in read("who-clicks/codas-voices.csv"):
        index = int(row["row"])
        if index in values or index in invalid:
            raise ValueError(f"Duplicate pulse row {index}")
        front, rear, quality = (
            Decimal(row[col]) if row[col] else Decimal("NaN")
            for col in ("front_ms", "rear_ms", "quality")
        )
        if (all(x.is_finite() for x in (front, rear, quality)) and min(front, rear) > 0
                and quality >= Decimal("1.2") and int(row["clicks"]) >= 3):
            values[index] = Fraction(front), Fraction(rear)
        else:
            invalid.add(index)
    return values, invalid


def residuals(trial, values):
    left, mid, right = trial
    weight = Fraction(mid.start - left.start) / Fraction(right.start - left.start)
    return tuple(b - a - weight * (c - a)
                 for a, b, c in zip(values[left.index], values[mid.index], values[right.index]))


def measure(pairs, counts):
    values, invalid = pulse_values()
    measured, unmarked = defaultdict(list), defaultdict(list)
    pair_rows = []
    for group, _, aba, aaa in pairs:
        missing = sorted(set(ids(aba) + ids(aaa)) - values.keys())
        mixed = any(row.other_mark for row in (*aba, *aaa))
        record = {"group": group, "ABA": ids(aba), "AAA": ids(aaa), "other_species": mixed}
        if missing:
            counts[group]["abstention"] += 1
            record["unreadable"] = {i: "quality or invalid" if i in invalid else "missing" for i in missing}
        else:
            a_front, a_rear = residuals(aba, values)
            b_front, b_rear = residuals(aaa, values)
            aba_product, aaa_product = a_front * a_rear, b_front * b_rear
            contrast = aba_product - aaa_product
            record.update(
                residuals_ms=tuple(map(str, (a_front, a_rear, b_front, b_rear))),
                contrast_ms2=str(contrast),
            )
            measured[group].append((contrast, aba_product, aaa_product))
            counts[group]["same_sign_ABA"] += aba_product > 0
            counts[group]["same_sign_AAA"] += aaa_product > 0
            if not mixed:
                unmarked[group].append((contrast, aba_product, aaa_product))
            counts[group]["positive"] += contrast > 0
            counts[group]["negative"] += contrast < 0
            counts[group]["tie"] += contrast == 0
        pair_rows.append(record)
    return measured, unmarked, pair_rows


def summarize(result):
    medians = {group: median(item[0] for item in score) for group, score in result.items() if score}
    if not medians:
        return "no measured pairs"
    largest = min(medians, key=lambda group: (-len(result[group]), GROUPS[group]))
    omissions = {group: mean(value for other, value in medians.items() if group != other)
                 for group in medians if len(medians) > 1}
    score = mean(medians.values())
    enough = sum(len(rows) >= 5 for rows in result.values()) >= 3
    positive = sum(value > 0 for value in medians.values())
    if not enough:
        verdict = "coverage shortfall"
    elif score > 0 and 2 * positive > len(medians) and omissions[largest] > 0:
        verdict = "direction supported in this panel"
    elif score <= 0 and 2 * (len(medians) - positive) > len(medians):
        verdict = "prediction failed in this panel"
    else:
        verdict = "inconclusive direction"
    omission_range = f"[{float(min(omissions.values())):.8f}, {float(max(omissions.values())):.8f}]" if omissions else "unavailable"
    return f"{float(score):+.8f} ms^2; omissions {omission_range}; largest {largest}; {verdict}"


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--cases", type=Path, help="Write matched pairs, exclusions and unmatched brackets locally")
    args = parser.parse_args()
    blocks, counts, row_misses = covered_runs()
    pairs, unmatched = [], []
    for i, ((group, *_), rows) in enumerate(blocks.items()):
        choices, vetoes = brackets_for(rows)
        for kind, choice in choices.items():
            counts[group][kind] += len(choice)
            counts[group][f"copy veto {kind}"] += vetoes[kind]
        file_pairs, unused = match_brackets(choices)
        pairs.extend((group, i, *pair) for pair in file_pairs)
        unmatched.extend((group, *item) for item in unused)
    measured, unmarked, pair_rows = measure(pairs, counts)

    columns = ("catalogue", "catalogue gate", "invalid timing or marks", "file coverage",
               "sperm mark coverage", "covered", "copy veto ABA", "copy veto AAA", "ABA", "AAA",
               "abstention", "positive", "negative", "tie", "same_sign_ABA", "same_sign_AAA")
    print("Field  " + " | ".join(columns) + " | median ABA | median AAA | median paired contrast")
    for group in GROUPS:
        scores = measured[group]
        medians = [f"{float(median(column)):+.8f}" for column in zip(*scores)] if scores else ["n/a"] * 3
        print(group, *(counts[group][key] for key in columns), medians[1], medians[2], medians[0])
    score_count = sum(len(rows) for rows in measured.values())
    print(f"Matched: {len(pairs)} ({score_count} measured), {len({p[1] for p in pairs})} files")
    used_rows = [row.index for _, _, aba, aaa in pairs for row in (*aba, *aaa)]
    print(f"Rows: {len(set(used_rows))} unique of {len(used_rows)} uses")
    print("Primary:", summarize(measured))
    print("No other marks:", sum(len(rows) for rows in unmarked.values()), "pairs;", summarize(unmarked))
    if score_count:
        contrasts = sorted(item[0] for field in measured.values() for item in field)
        n = len(contrasts)
        print("Pooled quartiles (median of lower/upper halves, excluding midpoint):",
              [float(median(contrasts[:n // 2] or contrasts)), float(median(contrasts)),
               float(median(contrasts[(n + 1) // 2:] or contrasts))])
    if args.cases:
        args.cases.write_text(json.dumps(
            {"row_misses": row_misses, "unmatched": unmatched, "pairs": pair_rows,
             "counts": counts},
            indent=2, ensure_ascii=False,
        ) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
