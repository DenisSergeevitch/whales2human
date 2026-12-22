"""T-684. Conditional next-call length, using local roles only."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict, namedtuple
from decimal import Decimal
from pathlib import Path

source = Path(sys.argv[1])
if hashlib.sha256(source.read_bytes()).hexdigest() != (
    "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
):
    raise ValueError("Expected pinned S01 dialogue file")
tags = "106a 114b 119a 061b 078a 085a 090a".split()
Call = namedtuple("Call", "line role t gap end n")
groups = defaultdict(list)
rows = {}
with source.open(newline="") as stream:
    for line, r in enumerate(csv.DictReader(stream), 2):
        if r["REC"][2:6] not in tags:
            continue
        rows[line] = r
        t = Decimal(r["TsTo"])
        n = int(r["nClicks"])
        gaps = [Decimal(r[f"ICI{k}"]) for k in range(1, n)]
        assert all(g > 0 for g in gaps)
        groups[r["REC"]].append(Call(line, r["Whale"], t, gaps[0] if gaps else None, t + sum(gaps), n))


def classify(seq, i, freq, a_tag):
    a = seq[i]
    if not i or seq[i-1].role == a.role:
        return "no switch"
    b = seq[i-1]
    history = [c for c in seq[:i] if c.role == b.role and a.t-c.t <= 30]
    if len(history) < 2:
        return "short history"
    old = history[-2]
    if None in (old.gap, b.gap, a.gap):
        return "missing gap"
    if max(old.end, b.end) >= a.t:
        return "unfinished"
    if old.n == b.n:
        return "same count"
    if any(freq[c.t] > 1 for c in (old, b, a)):
        return "tie"
    if i+1 == len(seq):
        return "no next"
    y = seq[i+1]
    delay = y.t - a.t - a.gap
    if freq[y.t] > 1:
        return "tie"
    if delay < Decimal("0.1"):
        return "early"
    if delay > 5:
        return "late"
    if y.role != b.role:
        return "other"
    cases[a_tag].append((old, b, a, y))
    return "scored"


cases = defaultdict(list)
counts = Counter()
for rec, seq in sorted(groups.items()):
    a_tag = rec[2:6]
    seq.sort(key=lambda c: c.t)
    freq = Counter(c.t for c in seq)
    counts.update(classify(seq, i, freq, a_tag) for i in range(len(seq)))
print(len(rows), len(groups), counts)
total = Counter()
for tag in tags:
    losses = Counter()
    separated = []
    data = cases[tag]
    for i, (old, b, a, y) in enumerate(data):
        def choose(g):
            return old.n if abs(g-old.gap) < abs(g-b.gap) else b.n

        prediction = choose(a.gap)
        # Recheck choice from original fields by testing the signed midpoint.
        ids = [c.line for c in (old, b, a, y)]
        x, z, cue, target = [rows[j] for j in ids]
        u, v, w = [Decimal(r["ICI1"]) for r in (x, z, cue)]
        selected = x if (2*w-u-v)*(u-v) > 0 else z
        assert prediction == int(selected["nClicks"])
        assert abs(prediction-y.n) == abs(int(selected["nClicks"])-int(target["nClicks"]))
        forecasts = dict(cue=prediction, last=b.n, mean=(old.n+b.n)/2,
                         rotated=choose(data[i-1][2].gap))
        losses.update({k: abs(f-y.n) for k, f in forecasts.items()})
        if y.t > a.t + Decimal(cue["Duration"]) + Decimal("0.1"):
            separated.append(abs(prediction-y.n) - abs(b.n-y.n))
        print(tag, *ids, "counts", old.n, b.n, prediction, y.n)
    print("Separated", tag, len(separated), sum(separated))
    print("SUM", tag, len(data), losses)
    total.update(losses)
print(total)
