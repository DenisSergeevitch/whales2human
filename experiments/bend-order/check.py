"""Recount via a pooled clock and integer votes. No imports from score.py."""

import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from itertools import pairwise, product
from math import prod
from pathlib import Path
from statistics import mean

early = ("106a", "114b", "119a", "061b", "078a", "085a", "090a")
late = ("091a", "097a", "100b", "103a", "115b", "133a", "134a")
source = Path(sys.argv[1])
if hashlib.sha256(source.read_bytes()).hexdigest() != (
    "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
):
    sys.exit("Wrong input")
with source.open(encoding="utf-8") as f:
    data = dict(enumerate(csv.DictReader(f), 2))
print("first three lengths", [sum(int(r["nClicks"]) == n for r in data.values()) for n in (1, 2, 3)])
tag = {i: r["Tag"][2:] for i, r in data.items()}
voice = {i: int(r["Whale"]) for i, r in data.items() if tag[i] in early + late}
groups = defaultdict(list)
times, context, donors = {}, {}, []
for i in voice:
    r = data[i]
    groups[tag[i], r["REC"], r["Bout"]].append(i)
    times[i] = [round(Decimal(r["TsTo"]) * 10**9)]
    for j in range(1, int(r["nClicks"])):
        gap = round(Decimal(r.get("ICI" + str(j)) or 0) * 10**9)
        if gap < 1:
            break
        times[i].append(times[i][-1] + gap)
    else:
        if tag[i] in early:
            donors.append(i)

cases = []
for ids in groups.values():
    stream = sorted((t, i, j) for i in ids for j, t in enumerate(times[i]))
    starts = [(t, i) for t, i, j in stream if j == 0]
    freq = Counter(t for t, _ in starts)
    for start, i in starts:
        recent = Counter(voice[h] == voice[i] for t, h in starts if start - 10**10 <= t < start)
        context[i] = (recent[True], recent[False])
    for cut, a, index in stream:
        if index != 2 or freq[times[a][0]] > 1:
            continue
        window = [(i, t) for t, i, _ in stream if times[a][0] <= t <= cut]
        if len({i for i, _ in window}) != 2 or len(window) not in (5, 6):
            continue
        b = next(i for i, _ in window if i != a)
        if freq[times[b][0]] != 1 or voice[a] == voice[b]:
            continue
        if not (0 < times[b][0] - times[a][0] <= 150000000 and times[b][0] < times[a][1]):
            continue
        if any(abs(u - v) <= 2000000 for i, u in window for h, v in window if i != h):
            continue
        if all(
            30000000 <= y - x <= 400000000 for h in (a, b) for x, y in zip(times[h], times[h][1:]) if y <= cut
        ):
            assert all(len(times[h]) == int(data[h]["nClicks"]) for h in (a, b))
            cases.append((a, b, len(window) - 3))


def match(i, k, cutoff):
    elapsed = cutoff - times[i][k - 1]

    def distance(h):
        d = sum(abs(context[h][j] - context[i][j]) for j in (0, 1)) * 20000000
        diffs = [times[i][j] - times[h][j] for j in range(k)]
        return d + sum(abs(x - y) for x, y in pairwise(diffs)), h

    return sorted(
        (
            h
            for h in donors
            if tag[i] != tag[h]
            and len(times[h]) >= k
            and sum(t <= times[h][k - 1] + elapsed for t in times[h]) == k
        ),
        key=distance,
    )[:21]


for panel in (early, late):
    totals = defaultdict(list)
    signals = []
    for a, b, k in sorted(cases):
        if tag[a] not in panel:
            continue
        t, u, cut = times[a][:3]
        signal = (cut - u) * 10 >= (u - t) * 11
        left = match(a, 3, cut)
        right = match(b, k, cut)
        assert len(left) == len(right) == 21
        y = int(times[a][-1] - times[b][-1] > 25000000)
        z = int(times[b][-1] <= cut + 200000000)
        votes = Counter()
        for i, j in product(left, right):
            end_a = cut + times[i][-1] - times[i][2]
            end_b = times[b][k - 1] + times[j][-1] - times[j][k - 1]
            new_b = end_b
            if signal and len(times[j]) > max(k, 3):
                new_b -= times[j][-1] - times[j][-2]
            for label, end in enumerate((end_b, new_b)):
                votes[label] += end + 25000000 < end_a
                votes[label + 2] += end <= cut + 200000000
        x, q, m, n = [Fraction(votes[j], 441) for j in range(4)]
        totals[tag[a]].append(((x - y) ** 2, (q - y) ** 2, (m - z) ** 2 - (n - z) ** 2))
        if signal:
            assert cut - times[b][1] > 25000000 and k == 2 and y == 0
            signals.append((tag[a], x, q))
            print(
                "signal",
                a,
                b,
                "votes",
                [votes[j] for j in range(4)],
                "of 441",
                "B2 to issue, issue to B3 (ms)",
                (cut - times[b][1]) / 1e6,
                (times[b][2] - cut) / 1e6,
                "B donor lengths",
                Counter(len(times[j]) for j in right),
            )
    print("counts", {k: len(v) for k, v in totals.items()})
    print(
        "baseline, edited, B gain",
        [float(mean(mean(v[j] for v in group) for group in totals.values())) for j in range(3)],
    )
    # Post-score stress test. Add one unlisted B2 stop per signal, preserving its prefix and A.
    print("independent chance of zero", float(prod(1 - x for _, x, _ in signals)))
    print(
        "with one hidden stop per signal",
        float(
            mean(
                mean(
                    [x - q for x, q, _ in group]
                    + [(1 - x) ** 2 - (1 - q) ** 2 for day, x, q in signals if day == key]
                )
                for key, group in totals.items()
            )
        ),
    )
