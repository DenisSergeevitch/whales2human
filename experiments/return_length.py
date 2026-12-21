"""Exploratory T02. Supply the original S01 dialogues CSV as argument."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

tags = "sw106a sw114b sw119a sw061b sw078a sw085a sw090a".split()
source = Path(sys.argv[1])
if hashlib.sha256(source.read_bytes()).hexdigest() != (
    "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
):
    raise ValueError("Expected S01")
records = defaultdict(list)
with source.open(newline="") as stream:
    for number, row in enumerate(csv.DictReader(stream), 2):
        if row["REC"][:6] in tags:
            records[row["REC"]].append((float(row["TsTo"]), number,
                                        row["Whale"], float(row["Duration"]),
                                        int(row["nClicks"])))

excluded = Counter()
scores = Counter()
for rec, calls in sorted(records.items()):
    calls.sort()
    if "--exclude-tied-records" in sys.argv and len({c[0] for c in calls}) != len(calls):
        continue
    prior = last = None
    pairs = []
    tag = rec[:6]
    for event in calls:
        t, line, role, _, actual = event
        if role == "1":
            if prior is None:
                excluded["first"] += 1
            elif last[2] == "1":
                excluded["no intervening voice"] += 1
            elif t - prior[0] > 10:
                excluded["stale"] += 1
            elif not prior[0] < last[0] < t or any(
                c[0] + c[3] >= t for c in (prior, last)
            ):
                excluded["tie or overlap"] += 1
            elif last[4] == prior[4]:
                excluded["agree"] += 1
            else:
                a, b = last[4], prior[4]
                pairs.append((a, actual))
                scores[tag, "n"] += 1
                scores[tag, "A"] += a == actual
                scores[tag, "B"] += b == actual
                print("case", rec, prior[1], last[1], line, b, a, actual)
            prior = event
        last = event
    n = len(pairs)
    if n > 1:
        scores[tag, "blocks"] += 1
        scores[tag, "shiftN"] += n
        scores[tag, "direct"] += sum(a == y for a, y in pairs)
        scores[tag, "shift"] += mean(
            sum(pairs[(i + k) % n][0] == y for i, (_, y) in enumerate(pairs))
            for k in range(1, n)
        )

keys = "n A B blocks shiftN direct shift".split()
print(len(records), sum(map(len, records.values())), excluded)
print(*keys)
for tag in tags + ["all"]:
    print(tag, *(sum(scores[d, k] for d in tags if tag in (d, "all")) for k in keys))
for drop in tags:
    n, a, b = (sum(scores[d, k] for d in tags if d != drop) for k in keys[:3])
    print("omit", drop, (a-b)/n if n else None)
