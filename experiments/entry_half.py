"""S01 local-role forecast. Pass the pinned dialogue CSV as argument."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from pathlib import Path
from statistics import mean

path = Path(sys.argv[1])
assert hashlib.sha256(path.read_bytes()).hexdigest() == (
    "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2")
tags = "106a 114b 119a 061b 078a 085a 090a".split()
groups = defaultdict(list)
with path.open(newline="") as f:
    for line, r in enumerate(csv.DictReader(f), 2):
        if r["REC"][2:6] in tags:
            assert int(r["Whale"]) > 0
            groups[r["REC"]].append((D(r["TsTo"])*1000, line, r))

counts = Counter()
scores = defaultdict(list)
by_half = defaultdict(list)
check = {}
print("Errors in ms: repeat, entry, rotated, fixed -5 and +5 (last two added after scoring)")
for rec, rows in sorted(groups.items()):
    day = rec[2:6]
    rows.sort()
    print("view", rec, len(rows), rows[0][0], rows[-1][0])
    # Only onset, label and B's elapsed first interval enter the forecast.
    calls = []
    for t, b, row in rows:
        gap = D(row["ICI1"])*1000
        if gap <= 0:
            counts["no gap"] += 1
            continue
        inside = [(s-t, a) for s, a, other in rows
                  if t < s < t+gap and other["Whale"] != row["Whale"]]
        counts[len(inside)] += 1
        if len(inside) == 1:
            (lag, a), = inside
            sign = 5 if lag > gap/2 else -5
            clear = min(lag, gap-lag, abs(lag-gap/2)) > 5
            # Truncate all onset streams at the decision and erase follow-up.
            prefix = [(s, j, z["Whale"]) for s, j, z in rows if s <= t+gap]
            assert [(j, 5 if s > t+gap/2 else -5)
                    for s, j, role in prefix if t < s < t+gap
                    and role != row["Whale"]] == [(a, sign)]
            calls.append((b, a, gap, sign, clear, row))
    counts["singletons"] += int(len(calls) == 1)
    for i, (b, a, gap, sign, clear, row) in enumerate(calls):
        shifted = calls[i-1][3]
        counts["changed"] += int(shifted != sign)
        actual = D(row["ICI2"])*1000
        if actual <= 0:
            counts["missing", sign] += 1
            print("missing", b, a, sign)
            continue
        # Review controls use the same cases but ignore which half A entered.
        change = actual - gap
        errors = tuple(abs(change-x) for x in (0, sign, shifted, -5, 5))
        scores[day].append((errors, clear))
        by_half[sign].append((gap, change))
        check[b] = (a, sign, errors[0]-errors[1])
        print("B A correction base cue shift fixed-5 fixed+5 clear", b, a, sign, *errors, clear)

    # Rebuild from each A, using exact decimal seconds and interval endpoints.
    hits = defaultdict(list)
    for s, a, x in rows:
        for t, b, y in rows:
            left = D(x["TsTo"])-D(y["TsTo"])
            right = D(y["ICI1"])-left
            if min(left, right) > 0 and x["Whale"] != y["Whale"]:
                hits[b].append((a, 5 if left > right else -5))
    for _, b, y in rows:
        if len(hits[b]) == 1 and int(y["nClicks"]) >= 3:
            a, k = hits[b][0]
            change = 1000*(D(y["ICI2"])-D(y["ICI1"]))
            gain = max(-5, min(5, 2*change*(k//5)-5))
            assert check[b] == (a, k, gain)
        else:
            assert b not in check

print("wins ties losses", Counter((v > 0)-(v < 0) for _, _, v in check.values()))
print("screen", counts, "n", len(check))
for sign in (-5, 5):
    gaps, changes = zip(*by_half[sign])
    print("half", sign, len(gaps), mean(gaps), "mean change (ms)", mean(changes))
for strict in (False, True):
    gains = []
    daily = []
    for day in tags:
        values = [e for e, clear in scores[day] if clear or not strict]
        if values:
            means = tuple(map(mean, zip(*values)))
            daily.append(means)
            gains.append(means[0] - means[1])
            print(day, len(values), *[round(x, 4) for x in means])
    print("date means", *map(mean, zip(*daily)))
    omitted = [mean(gains[:i]+gains[i+1:]) for i in range(len(gains))]
    print("clear only", strict, "gain", mean(gains), "omit", min(omitted), max(omitted))
