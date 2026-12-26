"""Recount the switches and baseline comparison with decimal clocks and binary search."""

import csv
import hashlib
import sys
from bisect import bisect_left
from collections import defaultdict
from decimal import Decimal
from math import log2
from pathlib import Path
from statistics import mean


def rows(name, digest):
    data = (Path(sys.argv[1]) / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(name)
    return csv.DictReader(data.decode("utf-8-sig").splitlines())


def category(n):
    return sorted((3, n, 8))[1]


sections = defaultdict(set)
for row in rows(
    "dialogues.csv", "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
):
    if row["REC"].startswith("sw061b"):
        sections[Decimal(row["TsTo"])].add(row["REC"])

groups = defaultdict(lambda: ([], [], []))
ticks, classes = {}, {}
source = rows(
    "retag.csv", "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
)
for i, row in enumerate(source, 2):
    tag = row["Tag"][2:]
    if tag not in [
        "106a",
        "106b",
        "114a",
        "114b",
        "119a",
        "119b",
        "061b",
        "078a",
        "078b",
        "078c",
        "085a",
        "090a",
        "090b",
    ]:
        continue
    rec, start = row["REC"], Decimal(row["TsTo"])
    if rec == "sw061b00":
        (rec,) = sections[start]
    own, ends, clicks = groups[tag, rec]
    n = int(Decimal(row["nClicks"]))
    classes[i] = category(n)
    ticks[i] = [start]
    for k in range(1, min(n, 41)):
        delta = Decimal(row[f"ICI{k}"] or 0)
        if delta <= 0:
            break
        ticks[i].append(ticks[i][-1] + delta)
    end = ticks[i][-1] if len(ticks[i]) == n else start + Decimal(row["Duration"])
    if row["Focal"] == "1.0":
        own.append((start, i, end))
    elif row["Focal"] == "0.0":
        ends.append((end, i, classes[i]))
        clicks.extend((t, i, category(j)) for j, t in enumerate(ticks[i], 1))


def latest(events, lower, upper):
    idx = bisect_left(events, (upper,))
    if idx and events[idx - 1][0] > lower:
        return events[idx - 1][2]


scores = defaultdict(list)
changes = cues = 0
for (tag, rec), (own, ends, clicks) in groups.items():
    own.sort()
    ends.sort()
    clicks.sort()
    for pos, (t, q, _) in enumerate(own):
        if not pos:
            continue
        _, p, end = own[pos - 1]
        if 0 < t - end <= 30:
            changes += latest(ends, end, t) != latest(clicks, end, t)
        # There are no simultaneous B onsets in these sections.
        if (pos + 1 < len(own) and own[pos + 1][0] == t) or own[pos - 1][0] == t:
            raise ValueError("Tied onset")
        last = ticks[p][bisect_left(ticks[p], t) - 1]
        if t - last > 30:
            continue
        prediction = latest(clicks, last, t)
        cues += prediction is not None
        history = [
            category(bisect_left(ticks[j], t))
            for start, j, _ in own[:pos]
            if start >= t - 60
        ]
        target = classes[q]
        prob = (history.count(target) + 1) / (len(history) + 6)
        prob = (prob + (history[-1] == target)) / 2
        updated = (9 * prob + (prediction == target)) / 10 if prediction else prob
        scores[tag[:3]].append(log2(updated) - log2(prob))

print(
    "changes, gaps, cues, gain",
    changes,
    sum(map(len, scores.values())),
    cues,
    mean(map(mean, scores.values())),
)
