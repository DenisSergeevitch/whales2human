"""Post hoc only. Check sections, uncertain marks and the ceiling for a fixed delay."""
import csv
import hashlib
import runpy
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from itertools import product
from pathlib import Path

score = runpy.run_path(str(Path(__file__).with_name("score.py")))
MS = 10**6


def pairs(calls, panel):
    streams = defaultdict(list)
    for r in calls:
        if r.tag in score["PANELS"][panel]:
            streams[r.tag, r.record].append(r)
    for rows in streams.values():
        for x, a, y in score["matches"](rows, Counter()):
            if y and x.b.gap is not None and y.b.gap is not None:
                yield score["Pair"](x, a, y, tuple(score["audit"](x, a, y, rows, calls)))


def split_check(root, calls, table, original):
    source = root / "S01/sperm-whale-dialogues.csv"
    if hashlib.sha256(source.read_bytes()).hexdigest() != (
        "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
    ):
        raise ValueError("Check S01 dialogues")
    labels = defaultdict(set)
    with source.open(newline="") as file:
        for r in csv.DictReader(file):
            if r["REC"].startswith("sw061b"):
                labels[Decimal(r["TsTo"])].add(r["REC"])
    restored, counts = [], Counter()
    for r in calls:
        if r.record == "sw061b00":
            name, = labels[Decimal(table[r.line]["TsTo"])]
            counts[name] += 1
            r = r._replace(record=name)
        restored.append(r)

    def keys(sample):
        return sorted((p.x.b.line, p.a.line, p.y.b.line, p.measures(), p.flags) for p in sample)

    assert keys(original) == keys(pairs(restored, "primary"))
    print("S01 sections", dict(counts), "same pairs, measures and flags")


def ceiling(panel, sample):
    # For equal group weight, any weighted median of signed errors minimizes
    # absolute loss. Check the nonnegative solution at every possible kink.
    sizes = Counter(p.group for p in sample)
    points = sorted((Fraction(p.x.b.gap - max(p.x.pace, p.age)),
                     Fraction(1, len(sizes)*sizes[p.group])) for p in sample)
    cumulative = 0
    for error, weight in points:
        cumulative += weight
        if cumulative >= Fraction(1, 2):
            delay = max(error, 0)
            break

    def gain(d):
        return sum(w*(abs(e) - abs(e-d)) for e, w in points)

    assert gain(delay) == max(gain(max(e, 0)) for e, _ in points)
    print(panel, "best delay and maximum real gain (ms)", float(delay/MS), float(gain(delay)/MS))


def run(root):
    calls = list(score["read"](root))
    with (root / score["CSV"]).open(newline="") as file:
        table = dict(enumerate(csv.DictReader(file), 2))
    print("0.1 ms grid", sum(Decimal(r["TsTo"])*10000 % 1 == 0 for r in table.values()))
    panels = {name: list(pairs(calls, name)) for name in score["PANELS"]}
    primary = panels["primary"]
    split_check(root, calls, table, primary)
    close = [p for p in primary if p.x.b.gap - p.age <= 2*MS]
    for p in close:
        ipi = Decimal(table[p.x.b.line]["IPI2"])
        print("B,A", p.x.b.line, p.a.line, "lead ms", (p.x.b.gap-p.age)/MS,
              "same positive IPI", ipi > 0 and ipi == Decimal(table[p.a.line]["IPI1"]))
    for bits in product((0, 1), repeat=len(close)):
        drop = {p for p, omit in zip(close, bits) if omit}
        score["show"]("drop " + str(sorted(p.x.b.line for p in drop)), [p for p in primary if p not in drop])
    score["show"]("omit 078a + 085a", [p for p in primary if p.a.tag not in ("078a", "085a")])
    score["show"]("omit disputed May target",
                  [p for p in panels["may"] if (p.a.record, p.x.b.line) != ("sw140b_Coda_25", 52)])
    for name, sample in panels.items():
        ceiling(name, sample)


if __name__ == "__main__":
    run(Path(sys.argv[1]))
