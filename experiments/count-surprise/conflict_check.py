"""Recount from return rows, integer line keys and a floating clock."""

import csv
import hashlib
import sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

path = Path(sys.argv[1])
links = Path(__file__).resolve().parents[2] / "tools/coda-pairs.csv"
assert (
    hashlib.sha256(path.read_bytes()).hexdigest()
    == "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
)
assert (
    hashlib.sha256(links.read_bytes()).hexdigest()
    == "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"
)
limits = {
    "106a": 30625,
    "114b": 23360,
    "119a": 33440,
    "061b": 26800,
    "078a": 35570,
    "085a": 34230,
    "090a": 1e9,
    "091a": 1e9,
    "097a": 1e9,
    "100b": 1e9,
    "115b": 1e9,
    "134a": 1e9,
}
records = defaultdict(list)
wearers = defaultdict(list)
role, times, gaps, tag = {}, {}, {}, {}
with path.open() as f:
    for i, row in enumerate(csv.reader(f), 1):
        if i == 1 or row[0][2:5] not in {k[:3] for k in limits}:
            continue
        tag[i] = row[0][2:6]
        role[i] = int(row[-2])
        gaps[i] = [round(float(s) * 1e7) for s in row[3 : 2 + int(row[1])]]
        times[i] = [round(float(row[-1]) * 1e7) + sum(gaps[i][:j]) for j in range(int(row[1]))]
        if role[i] == 1:
            wearers[tag[i][:3]].append(i)
        if tag[i] in limits:
            records[row[0]].append(i)

bad = set()
with links.open() as f:
    for row in csv.reader(f):
        if row[0] == "dialogues":
            a, b = int(row[2]), int(row[4])
            if role.get(a) == role.get(b) == 1:
                bad.update((a, b))
for lines in wearers.values():
    for a, b in combinations(lines, 2):
        if (
            tag[a] != tag[b]
            and len(gaps[a]) == len(gaps[b]) > 0
            and max(abs(x - y) for x, y in zip(gaps[a], gaps[b])) <= 20000
        ):
            bad.update((a, b))

totals = Counter()
for rec, seq in records.items():
    seq.sort(key=lambda i: (times[i][0], i))
    starts = Counter(times[i][0] for i in seq)
    tests = []
    for k in range(2, len(seq)):
        b, a, y = seq[k - 2 : k + 1]
        if (role[b], role[a], role[y]) != (1, 2, 1) or bad.intersection((b, y)):
            continue
        if not gaps[b] or not gaps[a] or any(starts[times[i][0]] > 1 for i in (b, a, y)):
            continue
        issue = times[a][1]
        left = times[a][0] - 300000000
        if (
            times[b][0] < left
            or times[b][-1] >= times[a][0]
            or times[y][-1] >= limits[tag[y]] * 1e7
        ):
            continue
        if not 1000000 <= times[y][0] - issue <= 50000000:
            continue
        if any(times[a][0] - 20000 <= t <= issue for i in seq if i != a for t in times[i]):
            continue
        hist = [i for i in seq if role[i] == 1 and left <= times[i][0] < times[a][0]]
        hits = sum(sum(t <= issue for t in times[i]) == len(times[b]) for i in hist)
        tests.append((b, a, y, hist, hits))
        totals[tag[y]] += 1
    for (b, a, y, h, u), (c, d, z, g, v) in combinations(tests, 2):
        if len(times[b]) != len(times[c]):
            continue
        n = len(times[b])
        if (len(times[y]) == n) == (len(times[z]) == n):
            continue
        first = sorted((gaps[b][0], gaps[a][0]))
        second = sorted((gaps[c][0], gaps[d][0]))
        dm = first[1] * second[0] - second[1] * first[0]
        df = u * len(g) - v * len(h)
        if dm * df >= 0:
            continue
        choices = [v]
        if y in g:
            base = v - int(sum(t <= times[d][1] for t in times[y]) == n)
            choices = [base, base + 1]
        stable = y != c and all((u * len(g) - w * len(h)) * df > 0 for w in choices)
        print(
            rec,
            y,
            z,
            "M wins" if (dm > 0) == (len(times[y]) == n) else "F wins",
            "shares",
            y == c,
            "stable",
            stable,
            "F",
            u,
            len(h),
            choices,
            len(g),
            "return counts",
            len(times[y]),
            len(times[z]),
            "return minus A end",
            times[y][0] - times[a][-1],
            times[z][0] - times[d][-1],
        )
print(totals)
