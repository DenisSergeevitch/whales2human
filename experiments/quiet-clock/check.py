"""Separate S01 reconstruction via complete intervals and explicit beat stepping."""
import csv
import hashlib
import sys
from collections import defaultdict
from decimal import Decimal
from itertools import combinations, product
from pathlib import Path
from statistics import fmean, median

source = Path(sys.argv[1])
assert hashlib.sha256(source.read_bytes()).hexdigest() == (
    '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2')
S = 10**7
data = defaultdict(lambda: defaultdict(list))
with source.open(newline='') as f:
    for i, row in enumerate(csv.DictReader(f), 2):
        rec = row['REC']
        if rec[2:6] in '106a 114b 119b 061b 078a 085a 090a'.split():
            u = round(Decimal(row['TsTo'])*S)
            span = sum(round(Decimal(row[f'ICI{k}'])*S) for k in range(1, int(row['nClicks'])))
            data[rec][int(row['Whale'])].append((u, u+span, i))


def intervals(seq):
    out = []
    for k in range(len(seq)-1):
        start, end, i = seq[k]
        back, _, j = seq[k+1]
        if not 0 < back-end <= 12*S or any(x[1] >= start for x in seq[:k]):
            continue
        if k+2 < len(seq) and seq[k+2][0] == back:
            continue
        prev = seq[k-1][0] if k else start
        valid = 1.5*S <= start-prev <= 8*S and (k < 2 or seq[k-2][0] < prev)
        out.append((start, end, back, i, j, start-prev if valid else None))
    return out


def substitute(side, other, pool, index):
    # The admissible endpoint is inside a fixed interval.
    if index == 1:
        lo, hi = side[2]-12*S, min(side[2], other[2])-S
    else:
        lo, hi = max(side[1], other[1])+S, side[1]+12*S
    points = [side[0]+r[index]-r[0] for r in pool]
    return fmean(abs(x-other[index]) <= S//4 for x in points if lo <= x <= hi)


def avg(rows):
    return tuple(round(fmean(c), 6) for c in zip(*rows))


def miss(start, period, issue, actual):
    while start <= issue:
        start += period
    return abs(start-actual)*1000/S


edges, groups = defaultdict(list), defaultdict(list)
keys = set()
for rec, tracks in data.items():
    day = rec[2:5]
    for x, y in combinations(sorted(tracks), 2):
        left, right = (intervals(sorted(tracks[r])) for r in (x, y))
        for a, b in product(left, right):
            gap = min(a[2], b[2])-max(a[1], b[1])
            if gap < S:
                continue
            key = (rec, x, y, a[3], a[4], b[3], b[4])
            keys.add((0, *key))
            low, high = a[1]+S-(b[2]-b[1]), a[2]-S
            width = min(high, a[1]+S//4)-max(low, a[1]-S//4)
            results = [width/(high-low) if high > low else 1.]
            for idx in (1, 2):
                results.extend((int(abs(a[idx]-b[idx]) <= S//4),
                                (substitute(a, b, left, idx)+substitute(b, a, right, idx))/2))
            edges[day].append(results)
            if not a[5] or not b[5] or abs(a[0]-b[0]) > 1.5*S:
                continue
            for w in (2, 4):
                if gap > w*S:
                    keys.add((w, *key))
                    groups[w, day, rec, x, y].append((max(a[1], b[1])+w*S, a, b))

# Compare exact row sets with the first panel of run.py --details.
reported = set()
with open(sys.argv[2]) as details:
    for line in details:
        fields = line.split()
        if fields[0] == '103a':
            break
        if fields[0] == 'edge':
            reported.add((0, fields[1], *map(int, fields[2:8])))
        if fields[0] == 'beat':
            reported.add((int(fields[1]), fields[2], *(int(fields[k]) for k in (3, 4, 6, 7, 9, 10))))
assert keys == reported, list(keys ^ reported)[:5]
print('exact row sets', len(keys))
print('edges', sum(map(len, edges.values())), [sum(r[k] for v in edges.values() for r in v)
                                               for k in (1, 3)], avg([avg(v) for v in edges.values()]))
for wait in (2, 4):
    scores = defaultdict(list)
    unchanged = 0
    for (w, day, rec, x, y), group in groups.items():
        if w != wait:
            continue
        training = [(r[5], r[2]-t) for (u, d, *_), cases in groups.items()
                    if u == w and d != day for t, a, b in cases for r in (a, b)]
        typical, delay = map(median, zip(*training))
        group.sort()
        for k, (t, a, b) in enumerate(group):
            mid, pace = (a[0]+b[0])/2, (a[5]+b[5])/2
            for r, other, donor in [(a, b, group[k-1][2]), (b, a, group[k-1][1])]:
                unchanged += donor[5] == other[5]
                scores[day].append([miss(r[0], r[5], t, r[2]), miss(r[0], pace, t, r[2]),
                                    miss(mid, r[5], t, r[2]), miss(mid, pace, t, r[2]),
                                    abs(r[2]-t-delay)*1000/S,
                                    miss(r[0], (r[5]+typical)/2, t, r[2]),
                                    miss(r[0], (r[5]+donor[5])/2, t, r[2])])
    print(wait, 'unchanged', unchanged, 'of', sum(map(len, scores.values())))
    for day, rows in sorted(scores.items()):
        print(day, len(rows)//2, avg(rows))
    print('equal dates', avg([avg(v) for v in scores.values()]))
    print('pooled', avg([r for v in scores.values() for r in v]))
