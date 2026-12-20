"""T-366. Check a --details stream and bound savings over cue reassignments."""

import argparse
import csv
import hashlib
import sys
from collections import defaultdict
from decimal import Decimal
from itertools import pairwise
from math import isclose, log2
from pathlib import Path
from statistics import mean


def read(path, expected):
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError("Unexpected release of " + path.name)
    with path.open(encoding="utf-8-sig", newline="") as f:
        return dict(enumerate(csv.DictReader(f), 2))


def consecutive(data):
    by_rec = defaultdict(list)
    for i, r in data.items():
        by_rec[r["REC"]].append(i)
    for rec, indices in by_rec.items():
        yield from ((rec, i, j) for i, j in pairwise(
            sorted(indices, key=lambda k: Decimal(data[k]["TsTo"]))))


def prefix(r):
    return [Decimal(r["ICI"+str(j)]) for j in (1, 2, 3)]


def agrees(pair, original):
    a, b = pair
    for c, d in original[a["REC"]]:
        if (int(c["Whale"]) > 1 and (int(d["Whale"]) == 1) == (b["Focal"] == "1.0")
                and all(abs(Decimal(u["TsTo"])-Decimal(v["TsTo"])) <= Decimal(".0001")
                        for u, v in ((a, c), (b, d)))
                and all(abs(g-h) <= Decimal(".002") for g, h in zip(prefix(a), prefix(c)))):
            return True
    return False


def saving(y, p, x):
    return y*x - log2(1-p+p*2**x)


def audit(root, lines, as_released):
    data = read(root/"dswp-2014-2016-retagged-maor-2025.csv",
                "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    old = read(root/"S01/sperm-whale-dialogues.csv",
               "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2")
    original = defaultdict(list)
    if not as_released:
        # Rebuild section membership from disjoint S01 ranges, not the scoring join.
        spans = defaultdict(list)
        for r in old.values():
            if r["REC"] in {"sw061b002", "sw061b003", "sw061b004"}:
                spans[r["REC"]].append(Decimal(r["TsTo"]))
        for r in data.values():
            if r["REC"] == "sw061b00":
                t = Decimal(r["TsTo"])
                r["REC"], = [k for k, times in spans.items()
                              if min(times)-Decimal(".0001") <= t <= max(times)+Decimal(".0001")]
    pairs = {(i, j) for _, i, j in consecutive(data)}
    for rec, i, j in consecutive(old):
        original[rec].append((old[i], old[j]))
    result = defaultdict(lambda: defaultdict(list))
    seen = set()
    last = {}
    expected = None
    for line in lines:
        if line.startswith("mean "):
            if expected is not None:
                raise ValueError("Audit one run at a time")
            expected = int(line.split()[1])
        if not line.startswith("turn "):
            continue
        _, tag, i, j, y, delay, offset, p, q, gain = line.split()
        i, j, y, p = int(i), int(j), int(y), float(p)
        a, b = data[i], data[j]
        g = prefix(a)
        x = float((g[0]-g[2])/(g[0]+g[2])) * (-1 if tag == "103a" else 1)
        lag = Decimal(b["TsTo"]) - Decimal(a["TsTo"]) - sum(g)
        rec = a["REC"]
        if (i in seen or (i, j) not in pairs or a["Tag"] != "sw"+tag
                or (rec in last and Decimal(a["TsTo"]) <= last[rec])
                or not 0 < p < 1 or not isclose(float(offset), x, rel_tol=0, abs_tol=1e-10)
                or a["Focal"] != "0.0" or float(b["Focal"]) != y
                or not Decimal(".1") < lag <= 6 or abs(lag-Decimal(delay)) > Decimal("1e-7")
                or not isclose(float(q), p*2**x/(1-p+p*2**x), rel_tol=0, abs_tol=1e-10)
                or not isclose(float(gain), saving(y, p, x), rel_tol=0, abs_tol=1e-10)):
            raise ValueError(f"Check source pair {i}, {j}")
        seen.add(i)
        last[rec] = Decimal(a["TsTo"])
        result[tag][rec].append((y, p, x, agrees((a, b), original)))
    if not seen or len(seen) != expected:
        raise ValueError("Pipe the complete output of local_turn.py with --details")
    return result


def bounds(group):
    """Min, max and mean summed saving over cyclic shifts, then unrestricted extrema."""
    def total(slots, offsets):
        return sum(saving(y, p, x) for (y, p, *_), x in zip(slots, offsets))

    xs = [x for y, p, x, ok in group]
    shifts = [total(group, xs[k:]+xs[:k]) for k in range(len(group))]
    # The derivative y - updated_probability orders slots identically at every x.
    order = sorted(group, key=lambda row: (row[0], -row[1]))
    return (min(shifts), max(shifts), mean(shifts),
            total(order, sorted(xs, reverse=True)), total(order, sorted(xs)))


def report(data):
    pooled, matched = [], []
    print("tag n positive flips | cyclic min max mean | any min max | omit REC min max | S01 n gain")
    for tag, records in data.items():
        slots = sum(records.values(), [])
        n = len(slots)
        gains = [saving(y, p, x) for y, p, x, _ in slots]
        pooled.extend(gains)
        yes = [g for g, row in zip(gains, slots) if row[-1]]
        if yes:
            matched.append(mean(yes))
        limits = [sum(v)/n for v in zip(*(bounds(r) for r in records.values()))]
        drops = [(sum(gains)-sum(saving(y, p, x) for y, p, x, _ in r))/(n-len(r))
                 for r in records.values() if len(r) < n]
        print(tag, n, sum(x > 0 for _, _, x, _ in slots),
              sum((p > .5) != (p*2**x > 1-p) for _, p, x, _ in slots),
              *(f"{v:+.8f}" for v in limits),
              f"{min(drops):+.8f} {max(drops):+.8f}" if drops else "- -",
              len(yes), f"{mean(yes):+.8f}" if yes else "-")
    print("pooled gain", mean(pooled), "S01 date mean", mean(matched) if matched else "-")
    turns = [r for day in data.values() for rec in day.values() for r in rec]
    for sign in (1, -1):
        group = [y for y, p, x, _ in turns if sign*x > 0]
        print("offset sign", sign, "wearer starts / turns", sum(group), len(group))
    for label, k in (("history", 0), ("updated", 1)):
        picks = [y for y, p, x, _ in turns if p*2**(k*x) > 1-p]
        print(label, "wearer picks, hits, false alarms, misses", len(picks), sum(picks),
              len(picks)-sum(picks), sum(row[0] for row in turns)-sum(picks))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("--as-released", action="store_true")
    args = cli.parse_args()
    report(audit(args.root, sys.stdin, args.as_released))
