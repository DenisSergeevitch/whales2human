"""Independent S01 check from integer nanoseconds and consecutive triples."""
import csv
import hashlib
import math
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean, median

source, output = map(Path, sys.argv[1:])
assert hashlib.sha256(source.read_bytes()).hexdigest() == (
    "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2")
dev = "106a 114b 119b 061b 078a 085a 090a".split()
later = "091a 097a 100b 115b 133a 134a".split()
ns = 10**9
calls, roles, gaps = {}, {}, {}
recordings = defaultdict(list)
with source.open(encoding="utf-8-sig", newline="") as stream:
    for i, row in enumerate(csv.DictReader(stream), 2):
        rec = row["REC"]
        if rec[2:6] not in dev + later:
            continue
        roles[i] = int(row["Whale"])
        intervals = [round(float(row[f"ICI{k}"])*ns) for k in range(1, int(row["nClicks"]))]
        start = round(float(row["TsTo"])*ns)
        calls[i] = [start+sum(intervals[:j]) for j in range(len(intervals)+1)]
        gaps[i] = intervals[:2]
        recordings[rec].append(i)


def classify(i, prior):
    residuals, features, candidates = [], [], [0.]
    for j in range(2):
        values = [math.log(gaps[q][j]) for q in prior]
        m = median(values)
        d = median([abs(x-m) for x in values])
        v = math.log(gaps[i][j])-m
        if abs(v) >= max(math.log(1.25), 2*d)-1e-12:
            candidates.append(v)
        residuals.append(v)
        features.extend([m, d])
    largest = max(candidates, key=abs)
    return (largest > 0)-(largest < 0), features, residuals


actual, predictions = {}, {}
for rec, order in recordings.items():
    order.sort(key=lambda i: calls[i][0])
    # First time some other row could disqualify this opening.
    blocked = {i: min((t for k in order if k != i for t in calls[k]
                       if any(abs(t-u) <= ns//500 for u in calls[i][:3])),
                      default=math.inf) for i in order}
    for h, i, k in zip(order, order[1:], order[2:]):
        if roles[h] != roles[k] or roles[i] == roles[k] or min(roles[i], roles[k]) <= 0:
            continue
        p, a, b = calls[h], calls[i], calls[k]
        if min(len(p), len(a), len(b)) < 3:
            continue
        if max(a[0]-p[0], b[0]-a[0]) > 5*ns or b[2]-b[0] > ns:
            continue
        if min(a[0]-p[2], b[0]-a[2]) < ns//10:
            continue
        if min(blocked[h], blocked[i]) <= a[2] or blocked[k] <= b[2]:
            continue
        seen = [q for q in order if len(calls[q]) >= 3 and calls[q][2] < a[0]
                and blocked[q] > a[2]]
        ca = [q for q in seen if roles[q] == roles[i]]
        cb = [q for q in seen if roles[q] == roles[k]]
        if min(len(ca), len(cb)) < 3:
            continue
        flag, fa, _ = classify(i, ca)
        y, fb, _ = classify(k, cb)
        prev = classify(h, cb[:-1])[0] if len(cb) > 3 else None
        actual[rec, h, i, k] = (flag, y, prev)
        density = sum(a[0]-10*ns <= calls[q][0] <= a[0] for q in order)
        x = fa+fb+classify(h, cb)[2]+[math.log(a[0]-p[0]), math.log(density)]
        predictions[i] = (rec[2:6], x, abs(flag), abs(y))

reported = {}
with output.open(encoding="utf-8-sig") as stream:
    for line in stream:
        if line.startswith("May"):
            break
        if line.startswith("turn "):
            _, rec, h, i, k, f, y, prev, *_ = line.split()
            if rec[2:6] in dev + later:
                key = (rec, int(h), int(i), int(k))
                assert key not in reported
                reported[key] = int(f), int(y), None if prev == "None" else int(prev)
assert actual == reported
print("matched", len(actual))
for panel in (dev, later):
    errors = defaultdict(list)
    for day, x, flag, y in predictions.values():
        if day not in panel:
            continue
        near = sorted((math.fsum(abs(a-b) for a, b in zip(x, z)), j, event)
                      for j, (date, z, _, event) in predictions.items()
                      if date in dev and date != day)[:25]
        p = (1+sum(n[2] for n in near))/27
        errors[day].append(((y-p)**2, (y-(9*p+flag)/10)**2))
    print(sum(map(len, errors.values())),
          *(round(mean(mean(v[j] for v in day) for day in errors.values()), 6)
            for j in (0, 1)))
