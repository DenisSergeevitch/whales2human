#!/usr/bin/env python3
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
import hashlib
import io
import itertools
from pathlib import Path
import random
import re
from statistics import mean


PIN = "84435263cb27bfb2c5d4f239760b099e34a100b2306e462b6f330777a2a42333"
METHODS = ("buzz", "swapped", "deeper", "longer", "quieter")
STAGES = ("gap", "invalid measurement or flag", "depth ratio", "duration ratio",
          "noise difference", "slow-click mismatch", "same catch mark")


@dataclass(frozen=True)
class Dive:
    row: int
    number: int
    depth: Decimal
    duration: Decimal
    noise: Decimal
    buzz: str
    slow: str
    catch: str

    def valid(self):
        return (all(value.is_finite() for value in (self.depth, self.duration, self.noise))
                and self.depth > 0 and self.duration > 0
                and all(flag in {"0", "1"} for flag in (self.buzz, self.slow, self.catch)))


def number(value):
    try:
        return Decimal(value)
    except (InvalidOperation, TypeError):
        return Decimal("NaN")


def read_table(path):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != PIN:
        raise SystemExit("Unexpected SHA-256 for foraging_data.csv")
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""))
    expected = {"year", "code", "sex", "population", "deployment", "tagID", "divenum",
                "maxdep", "durwho", "bzsounds", "kindet", "sc", "NLmax"}
    if set(reader.fieldnames or ()) != expected:
        raise ValueError("Unexpected columns")
    dates = {}
    groups = defaultdict(dict)
    for row_number, row in enumerate(reader, 2):
        tag, code = row["deployment"], row["code"]
        dive_number = int(row["divenum"])
        if (not re.fullmatch(r"oo\d{2}_\d{3}[a-z]", tag) or dive_number < 1
                or not re.fullmatch(r"\d{4}_(?:0?[1-9]|[1-4]\d|5[0-3])", code)
                or code[:4] != row["year"] or code[2:4] != tag[2:4]):
            raise ValueError(f"Malformed key on row {row_number}")
        date = tag[:-1]
        if dates.setdefault(date, code) != code or dive_number in groups[tag]:
            raise ValueError(f"Inconsistent group or duplicate on row {row_number}")
        groups[tag][dive_number] = Dive(
            row_number, dive_number, number(row["maxdep"]), number(row["durwho"]),
            number(row["NLmax"]), row["bzsounds"], row["sc"], row["kindet"])
    return groups, dates


def exclusion(a, b):
    if b.number - a.number != 1:
        return STAGES[0]
    if not a.valid() or not b.valid():
        return STAGES[1]
    if max(a.depth, b.depth) > Decimal("1.5") * min(a.depth, b.depth):
        return STAGES[2]
    if max(a.duration, b.duration) > Decimal("1.5") * min(a.duration, b.duration):
        return STAGES[3]
    if abs(a.noise - b.noise) > 3:
        return STAGES[4]
    if a.slow != b.slow:
        return STAGES[5]
    if a.catch == b.catch:
        return STAGES[6]
    return None


def higher(marked, unmarked):
    return ((marked > unmarked) - (marked < unmarked) + 1) / 2


def aggregate(scores, dates, omit_tag=None):
    by_date = defaultdict(list)
    for tag, rows in sorted(scores.items()):
        if tag != omit_tag:
            by_date[tag[:-1]].append(tuple(map(mean, zip(*rows))))
    by_code = defaultdict(list)
    for date, values in sorted(by_date.items()):
        by_code[dates[date]].append(tuple(map(mean, zip(*values))))
    return {code: tuple(map(mean, zip(*values))) for code, values in sorted(by_code.items())}


def gap(scores):
    return mean(row[0] - row[1] for row in scores)


def quantile(values, q):
    index = (len(values) - 1) * q
    lower = int(index)
    fraction = index - lower
    return values[lower] + fraction * (values[lower + 1] - values[lower])


def uncertainty(codes):
    deltas = tuple(week[0] - week[1] for week in codes)
    observed = sum(deltas)
    signs = itertools.product((-1, 1), repeat=len(deltas))
    p = sum(sum(sign * value for sign, value in zip(row, deltas)) >= observed - 1e-12
            for row in signs) / 2 ** len(deltas)
    rng = random.Random(1850)
    draws = sorted(mean(rng.choices(deltas, k=len(deltas))) for _ in range(10_000))
    return p, quantile(draws, 0.025), quantile(draws, 0.975)


def main():
    cli = argparse.ArgumentParser(description="Replay the registered matched-dive comparison.")
    cli.add_argument("csv", type=Path)
    cli.add_argument("--misses", type=Path, help="write local CSV row locators for buzz losses and ties")
    args = cli.parse_args()
    groups, dates = read_table(args.csv)
    counts = Counter()
    scores = defaultdict(list)
    misses = []
    for tag, dives in groups.items():
        sequence = [dives[key] for key in sorted(dives)]
        for a, b in itertools.pairwise(sequence):
            reason = exclusion(a, b)
            if reason:
                counts[reason] += 1
                continue
            marked, unmarked = (a, b) if a.catch == "1" else (b, a)
            buzz = higher(marked.buzz, unmarked.buzz)
            if buzz < 1:
                misses.append((marked.row, unmarked.row, "loss" if buzz == 0 else "tie"))
            scores[tag].append((buzz, 1 - buzz, higher(marked.depth, unmarked.depth),
                                higher(marked.duration, unmarked.duration),
                                higher(unmarked.noise, marked.noise)))
    if args.misses:
        with args.misses.open("x", encoding="utf-8", newline="") as file:
            writer = csv.writer(file, lineterminator="\n")
            writer.writerow(("marked_csv_row", "unmarked_csv_row", "classification"))
            writer.writerows(misses)

    n_rows = sum(map(len, groups.values()))
    n_pairs = sum(map(len, scores.values()))
    n_dates = len({tag[:-1] for tag in scores})
    codes = aggregate(scores, dates)
    print(f"Rows {n_rows}; within-deployment neighbors {n_rows - len(groups)}")
    for stage in STAGES:
        print(f"Excluded {stage}: {counts[stage]}")
    print(f"Scored {n_pairs} pairs on {len(scores)} deployments, {n_dates} dates, {len(codes)} codes")
    if not scores:
        print("Inconclusive below support floor")
        return
    means = tuple(map(mean, zip(*codes.values())))
    for method, score, ordered in zip(METHODS, means, zip(*itertools.chain.from_iterable(scores.values()))):
        tally = Counter(ordered)
        print(f"{method}: {score:.8f}; wins/ties/losses {tally[1]}/{tally[0.5]}/{tally[0]}")
    if n_pairs < 25 or n_dates < 8 or len(codes) < 6:
        print("Inconclusive below support floor")
        return

    difference = gap(codes.values())
    p, low, high = uncertainty(codes.values())
    leave_code = [gap(row for key, row in codes.items() if key != code) for code in codes]
    leave_tag = [gap(aggregate(scores, dates, tag).values()) for tag in scores]
    largest = max(map(len, scores.values()))
    largest_removals = [leave_tag[i] for i, tag in enumerate(scores) if len(scores[tag]) == largest]
    print(f"Actual minus swapped: {difference:.8f}; 95% bootstrap [{low:.8f}, {high:.8f}]; p={p:.8f}")
    print("Code differences:", " ".join(f"{row[0] - row[1]:+.5f}" for row in codes.values()))
    print(f"Leave one code [{min(leave_code):.8f}, {max(leave_code):.8f}]")
    print(f"Leave one deployment [{min(leave_tag):.8f}, {max(leave_tag):.8f}]")
    print(f"Largest deployment size {largest}; removal differences:",
          " ".join(f"{value:.8f}" for value in sorted(largest_removals)))
    passed = (difference >= 0.10 and p <= 0.05 and means[0] > max(means[2:])
              and min(leave_code) > 0 and min(leave_tag) > 0)
    print("Positive control passed on reused dives" if passed else "Positive control not established")


if __name__ == "__main__":
    main()
