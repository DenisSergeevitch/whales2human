"""T-827. Measure the best one-mark correction, with residual order controls."""
import argparse
import csv
import hashlib
from collections import defaultdict
from fractions import Fraction
from itertools import permutations, pairwise
from pathlib import Path
from statistics import mean

SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
DATES = {"106": "2014-04-16", "114": "2014-04-24", "119": "2014-04-29",
         "061": "2015-03-02", "078": "2015-03-19", "085": "2015-03-26",
         "090": "2015-03-31"}


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected S01 dialogue CSV")
    tags = defaultdict(list)
    total = dev = five = 0
    with path.open(newline="") as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            total += 1
            tag = row["REC"][:6]
            if tag[2:5] not in DATES:
                continue
            dev += 1
            if int(row["nClicks"]) != 5:
                continue
            five += 1
            gaps = [Fraction(row[f"ICI{i}"]) for i in range(1, 5)]
            if min(gaps) > 0:
                length = sum(gaps)
                tags[tag].append((line, tuple(g / length for g in gaps)))
    days = {}
    for tag in sorted(tags):
        days.setdefault(DATES[tag[2:5]], tags[tag])
    print("total, dev, five, positive, single-view", total, dev, five,
          sum(map(len, tags.values())), sum(map(len, days.values())))
    print("positive by tag", sorted((tag, len(v)) for tag, v in tags.items()))
    return days


def fit(line, shape, donors):
    def compare(donor):
        other, template = donor
        residual = tuple(a - b for a, b in zip(shape, template))
        return sum(r*r for r in residual), other, residual

    error, other, residual = min(map(compare, donors))

    def gain(order):
        # Minimize (a+t)^2 + (b-t)^2 over all real t.
        return float(max((a-b)**2 for a, b in pairwise(order))/(2*error)) if error else 0.

    return -error, line, other, gain(residual), mean(map(gain, permutations(residual)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--cases", action="store_true")
    args = parser.parse_args()
    days = read(args.csv)
    scores = []
    print("date n tail_n tail_gain tail_null body_gain body_null contrast")
    for day, rows in sorted(days.items()):
        if len(rows) < 8:
            print(day, "abstain", len(rows))
            continue
        donors = [x for date, v in days.items() if date != day for x in v]
        cases = sorted(fit(line, shape, donors) for line, shape in rows)
        k = (len(rows)+3)//4
        a, b, c, d = (mean(r[j] for r in group)
                      for group in (cases[:k], cases[k:]) for j in (3, 4))
        scores.append((a, b, c, d, a-b-c+d))
        print(day, len(rows), k, *(f"{x:.6f}" for x in scores[-1]))
        if args.cases:
            for i, (err, line, other, gain, null) in enumerate(cases):
                print("tail" if i < k else "body", line, other,
                      f"{float(-err):.8f} {gain:.6f} {null:.6f}")
    if len(scores) < 4:
        print("inconclusive")
        return
    avg = list(map(mean, zip(*scores)))
    loo = [mean(row[-1] for j, row in enumerate(scores) if j != i)
           for i in range(len(scores))]
    print("means", *(f"{v:.6f}" for v in avg))
    print("omit one score", min(loo), max(loo))
    print("pass" if avg[-1] >= .05 and avg[0] > avg[1] and min(loo) > 0 else "retire")


if __name__ == "__main__":
    main()
