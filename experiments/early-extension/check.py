"""Recount independently, starting with B intervals. No imports from score.py."""

import csv
import hashlib
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import accumulate, pairwise
from math import log
from pathlib import Path
from statistics import mean

path = Path(sys.argv[1])
if (
    hashlib.sha256(path.read_bytes()).hexdigest()
    != "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
):
    raise ValueError("Check CSV")

S = 10**24


def ticks(x):
    v = Fraction(x) * S
    assert v == int(v)
    return int(v)


parts = defaultdict(lambda: defaultdict(list))
time, group, gap = {}, {}, {}
with path.open(newline="") as stream:
    for i, row in enumerate(csv.DictReader(stream), 2):
        tag = row["Tag"]
        if tag not in [
            "sw061b",
            "sw078a",
            "sw085a",
            "sw090a",
            "sw091a",
            "sw097a",
            "sw100b",
            "sw103a",
            "sw106a",
            "sw114b",
            "sw115b",
            "sw119a",
            "sw133a",
            "sw134a",
        ]:
            continue
        t = ticks(row["TsTo"])
        gap[i] = []
        for j in range(1, min(int(row["nClicks"]), 41)):
            x = ticks(row[f"ICI{j}"] or "0")
            if 1000 * x < 15 * S:
                break
            gap[i].append(x)
        time[i] = list(accumulate([t] + gap[i]))
        group[i] = "sw090a" if tag == "sw091a" else tag
        parts[tag, row["REC"], row["Bout"], tag == "sw091a" and t >= 6432 * S][
            int(row["Whale"])
        ].append(i)


def start(i):
    return time[i][0]


def history(ids, s):
    return [i for i in ids if start(i) < s]


prefix = defaultdict(dict)
extended, pairs, trials = set(), [], {}
for roles in parts.values():
    all_ids = sorted(
        [i for v in roles.values() for i in v], key=lambda i: (start(i), i)
    )
    for ids in roles.values():
        ids.sort(key=lambda i: (start(i), i))
    for bs in roles.values():
        for old, last in pairwise(bs):
            t = start(last)
            period = t - start(old)
            if not S <= 2 * period <= 16 * S:
                continue
            for i in all_ids:
                s = start(i)
                if (
                    i in bs
                    or not 0 < 4 * (s - t) < 5 * period
                    or history(bs, s)[-1] != last
                ):
                    continue
                own = next(v for v in roles.values() if i in v)
                prior = history(own, s)
                if not prior:
                    continue
                r = prior[-1]
                n = sum(v < s for v in time[r])
                if (
                    n < 3
                    or 5 * (s - time[r][n - 1]) < 2 * S
                    or not 2 * S <= s - start(r) <= 10 * S
                ):
                    continue
                vector = []
                for a, b in zip(gap[i][: n - 1], gap[r]):
                    k = len(vector) // 2 + 2
                    if (
                        not 4 * b <= 5 * a <= 6 * b
                        or 20 * (time[i][k - 1] - s) > 27 * S
                    ):
                        break
                    vector += [log(a / S), log(a / b)]
                    prefix[n, k][i] = tuple(vector)
                if not vector:
                    continue
                if (
                    len(vector) == 2 * (n - 1)
                    and len(gap[i]) >= n
                    and gap[i][n - 1] * 5 < 2 * S
                ):
                    extended.add(i)
                target = next((j for j in bs if s <= start(j) <= t + 12 * S), None)
                pairs.append((i, last, target, n))
                h = time[i][1]
                if 4 * (h - t) >= 5 * period or (target and start(target) <= h):
                    continue
                if any(s < start(j) <= h for j in own):
                    continue
                if any(
                    abs(u - v) * 500 <= S
                    for j in all_ids
                    if j != i
                    for v in time[j]
                    if v <= h
                    for u in (s, h)
                ):
                    continue
                x = (
                    log(period / S),
                    (s - t) / period,
                    (h - t) / period,
                    log((s - start(r)) / S),
                    log(n),
                    log(1 + sum(s - 8 * S <= start(j) < s for j in all_ids)),
                )
                trials.setdefault(last, []).append(
                    (h, i, target, x, target and 4 * (start(target) - t) > 5 * period)
                )


def nearest(data, i, ids):
    return sorted(
        ids, key=lambda j: (sum(map(abs, (x - y for x, y in zip(data[i], data[j])))), j)
    )[:25]


warnings = {}
loss = defaultdict(list)
floor, empty = set(), set()
for (n, k), data in sorted(prefix.items()):
    for i in data:
        ids = [j for j in data if group[i] != group[j]]
        ns = nearest(data, i, ids)
        p = Fraction(1 + len(extended.intersection(ids)), 2 + len(ids))
        hits = len(extended.intersection(ns))
        q = Fraction(hits + 1, 27) if len(ns) == 25 else p
        loss[i].append(((p - int(i in extended)) ** 2, (q - int(i in extended)) ** 2))
        if i not in warnings and q / (1 - q) >= 2 * p / (1 - p):
            warnings[i] = k
            if 1 - p >= 52 * p:
                floor.add(i)
            if hits == 0:
                empty.add(i)


def average(scores):
    by_day = defaultdict(list)
    for i, v in scores.items():
        by_day[group[i]].append(v)
    return [
        float(mean(c))
        for c in zip(*[list(map(mean, zip(*day))) for day in by_day.values()])
    ]


print(
    "A",
    len(loss),
    len(extended),
    len(warnings),
    len(extended.intersection(warnings)),
    average({i: list(map(mean, zip(*rows))) for i, rows in loss.items()}),
)
print(
    "floor and empty",
    len(floor),
    len(empty),
    len(floor & extended),
    len(empty & extended),
)
bins = Counter()
for i, last, b, n in sorted(pairs):
    if i not in extended:
        continue
    k = warnings.get(i)
    print("case", i, last, b, n, k)
    if b and start(b) <= time[i][n]:
        bins["before second" if start(b) <= time[i][1] else "after second"] += 1
        bins[
            "none" if not k else "late" if start(b) <= time[i][k - 1] else "leads"
        ] += 1
        if k and start(b) > time[i][k - 1]:
            print("advance", i, k, (start(b) - time[i][k - 1]) * 1000 / S, i in floor)
print("early", bins)

scored = {
    (i, last): (x, y)
    for last, rows in trials.items()
    for _, i, b, x, y in [min(rows)]
    if b
}
data = {key: v[0] for key, v in scored.items()}
by_group = defaultdict(list)
alerts = Counter()
for key, (x, y) in scored.items():
    i, last = key
    ns = nearest(data, key, [j for j in scored if group[i] != group[j[0]]])
    p = Fraction(1 + sum(scored[j][1] for j in ns), len(ns) + 2)
    alert = warnings.get(i) == 2
    alerts[alert, y] += 1
    q = 2 * p / (1 + p) if alert else p
    f = 2 * p / (1 + p) if alert and i in floor else p
    by_group[group[i]].append(((p - y) ** 2, (q - y) ** 2, (f - y) ** 2))
print(
    "B",
    len(scored),
    alerts,
    [
        float(mean(c))
        for c in zip(*[list(map(mean, zip(*v))) for v in by_group.values()])
    ],
)
