"""Recount from consecutive B intervals instead of iterating over A forecasts."""

import csv
import hashlib
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import accumulate, pairwise
from math import log
from pathlib import Path
from statistics import mean

S = 10**18
TAGS = [
    "106a",
    "114b",
    "119a",
    "061b",
    "078a",
    "085a",
    "090a",
    "091a",
    "097a",
    "100b",
    "103a",
    "115b",
    "133a",
    "134a",
]
path = Path(sys.argv[1])
if (
    hashlib.sha256(path.read_bytes()).hexdigest()
    != "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
):
    raise ValueError("Wrong retagged table")


def ticks(x):
    value = Fraction(x) * S
    assert value.denominator == 1
    return int(value)


marks, who, times = {}, {}, {}
segments = defaultdict(list)
with path.open() as stream:
    reader = csv.reader(stream)
    cols = next(reader)
    for i, cells in enumerate(reader, 2):
        r = dict(zip(cols, cells))
        tag = r["Tag"].removeprefix("sw")
        if tag not in TAGS:
            continue
        times[i] = ticks(r["TsTo"])
        who[i] = r["Whale"]
        intervals = []
        for j in range(1, min(41, int(r["nClicks"]))):
            value = ticks(r["ICI" + str(j)] or "0")
            if value < 15 * S // 1000:
                break
            intervals.append(value)
        marks[i] = list(accumulate(intervals, initial=times[i]))
        section = tag == "091a" and times[i] >= 6432 * S
        segments[tag, section, r["Bout"], r["REC"]].append(i)

timing = Counter()
seen = set()
scored = {}
for (tag, *_), lines in segments.items():
    lines.sort(key=lambda i: (times[i], i))
    roles = defaultdict(list)
    for i in lines:
        roles[who[i]].append(i)
    for voice, series in roles.items():
        for j, (prev, b) in enumerate(pairwise(series), 1):
            t = times[b]
            p = t - times[prev]
            if not S // 2 <= p <= 8 * S:
                continue
            d = t + 5 * p // 4
            end = times[series[j + 1]] if j + 1 < len(series) else t + 13 * S
            if end > t + 12 * S:
                end = t + 13 * S
            possible = []
            for a in lines:
                s = times[a]
                if who[a] == voice or not t < s < d or s > end:
                    continue
                prev_a = [k for k in roles[who[a]] if times[k] < s]
                if not prev_a:
                    continue
                r = prev_a[-1]
                period = s - times[r]
                if not 2 * S <= period <= 10 * S:
                    continue
                base = [x for x in marks[r] if x < s]
                n = len(base)
                if n < 3 or s - base[-1] < 2 * S // 5 or len(marks[a]) < n:
                    continue
                u = marks[a][n - 1]
                f = u + 2 * S // 5
                if f > s + 7 * S // 4:
                    continue
                same = all(
                    4 * (y - x) <= 5 * (v - w) <= 6 * (y - x)
                    for (x, y), (w, v) in zip(pairwise(base), pairwise(marks[a]))
                )
                cue = len(marks[a]) > n and marks[a][n] < f
                if same and cue:
                    extra = marks[a][n]
                    seen.add(a)
                    timing["total"] += 1
                    timing["by extra"] += end <= extra
                    timing["after extra before issue"] += extra < end < f
                    timing["room"] += min(end, d) > extra
                    timing["100ms"] += min(end, d) > extra + S // 10
                if min(end, d) < f or d == f:
                    continue
                if any(s < times[k] < f for k in roles[who[a]]):
                    continue
                foreign = [m for k in lines if k != a for m in marks[k] if m < f]
                if any(abs(x - y) <= S // 500 for x in marks[a] if x < f for y in foreign):
                    continue
                activity = sum(s - 8 * S <= times[k] < s for k in lines)
                features = (
                    log(p / S),
                    (s - t) / p,
                    (f - t) / p,
                    log(period / S),
                    log(n),
                    log((u - s) / S),
                    int(same),
                    log(activity + 1),
                )
                possible.append((f, a, same, cue, features))
            if possible and end <= t + 12 * S:
                _, a, same, cue, features = min(possible)
                group = tag.replace("091a", "090a")
                scored[a, b] = group, same, cue, int(end > d), features

print("timing", dict(timing), "distinct A", len(seen))
print("repeat, extra, late", Counter((s, c, y) for g, s, c, y, x in scored.values()))
print(
    "repeat alerts (A, previous B)", sorted(k for k, (_, s, c, _, _) in scored.items() if s and c)
)
losses = defaultdict(list)
for group, same, cue, y, x in scored.values():
    if not same:
        continue
    candidates = [
        (sum(abs(left - right) for left, right in zip(x, z)), key, outcome)
        for key, (other, _, _, outcome, z) in scored.items()
        if other != group
    ]
    nearest = sorted(candidates)[:25]
    hits = 1 + sum(v for _, _, v in nearest)
    misses = len(nearest) + 2 - hits
    a = Fraction(hits, hits + misses)
    b = Fraction((1 + cue) * hits, (1 + cue) * hits + misses)
    losses[group].append(((y - a) ** 2, (y - b) ** 2, cue * (y - a) ** 2))
print(
    "Brier, update, ceiling",
    *(float(mean(mean(v[j] for v in group) for group in losses.values())) for j in range(3)),
)
