"""Independent primary recount using decimal input and exact rational votes.
Run score.py first for digest validation. Does not read its output.
"""

import csv
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from fractions import Fraction
from itertools import combinations, product
from statistics import mean


def table(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.reader(f))[1:]


raw = {n: row for n, row in enumerate(table(sys.argv[1]), 2)}
movement = {
    int(r[0]): r
    for r in table("experiments/galapagos-ocean/extensions/dominica/dialogue_motion.csv")
}
bounds = {
    r[0][-4:]: (int(r[1]), int(r[2])) for r in table("experiments/behaviour-labels/deployments.csv")
}
edges = [
    (int(r[2]), int(r[4]), int(r[9])) for r in table("tools/coda-pairs.csv") if r[0] == "dialogues"
]
degree = Counter(n for i, j, _ in edges for n in (i, j))
tag = {i: r[0][2:6] for i, r in raw.items()}
role = {i: D(r[-2] or 0) for i, r in raw.items()}
time = {i: D(r[-1]) for i, r in raw.items()}
gaps = {i: tuple(D(x or 0) for x in r[3 : 2 + int(D(r[1]))]) for i, r in raw.items()}
end = {i: time[i] + sum(gaps[i]) for i in raw}
bad = {
    "119b": [("1021.2", "1021.3"), ("2819.8", "2819.8")],
    "078a": [("3999.1", "3999.1")],
    "078c": [("16346", "Infinity")],
    "091a": [("6432", "6432")],
}


def valid(i):
    start, stop = bounds[tag[i]]
    lo = time[i] - 7
    return (
        3 <= int(D(raw[i][1])) <= 29
        and min(gaps[i]) >= D(".015")
        and movement[i][1] == "ok"
        and D(movement[i][2]) >= 2
        and start <= lo
        and end[i] < stop
        and lo > D("1.2")
        and all(end[i] < D(x) or lo > D(y) for x, y in bad.get(tag[i], []))
    )


def agrees(i, j):
    return len(gaps[i]) == len(gaps[j]) and max(abs(x - y) for x, y in zip(gaps[i], gaps[j])) <= D(
        ".002"
    )


partners = {}
for i, j, part in edges:
    if part or degree[i] + degree[j] != 2:
        continue
    if tuple(sorted((tag[i], tag[j]))) not in {
        ("119a", "119b"),
        ("078a", "078c"),
        ("090a", "090b"),
        ("091a", "091b"),
    }:
        continue
    if role[j] == 1:
        i, j = j, i
    if role[i] != 1 or role[j] <= 1 or not valid(i) or not valid(j):
        continue
    if not any(
        role[k] == 1 and tag[k][:3] == tag[i][:3] and tag[k] != tag[i] and agrees(i, k) for k in raw
    ):
        partners[i] = j

passes = {i for i, j in partners.items() if agrees(i, j)}
rejections = partners.keys() - passes
overlap = {
    i
    for i in partners
    if any(
        i != k and tag[i] == tag[k] and max(time[i], time[k]) <= min(end[i], end[k]) for k in raw
    )
}
print("kept, rejected", len(passes), len(rejections))
print("B fewer, equal, more", Counter(len(gaps[partners[i]]) - len(gaps[i]) for i in rejections))
comp = defaultdict(list)
for i in sorted(rejections):
    b = partners[i]
    for k in sorted(passes):
        d = partners[k]
        if (
            tag[i] == tag[k]
            and tag[b] == tag[d]
            and len(gaps[i]) == len(gaps[k])
            and (i in overlap) == (k in overlap)
            and 7 <= abs(time[i] - time[k]) <= 120
            and abs(D(movement[b][2]) - D(movement[d][2])) <= 10
            and (D(movement[b][3]) > 0) == (D(movement[d][3]) > 0)
        ):
            comp[i].append(k)
    print(f"{i}/{b}", *comp.get(i, []))


def win(i, k):
    x, y = D(movement[i][-1]), D(movement[k][-1])
    return Fraction(int(x >= y) + int(x > y), 2)


def weight(i, k):
    return win(partners[i], partners[k])


def block(i):
    return "spring" if tag[i][:3] in ("090", "091") else tag[i][:3]


def average(fn):
    groups = defaultdict(list)
    for i, controls in comp.items():
        groups[block(i)].append(mean(fn(i, k) for k in controls))
    return mean(mean(vals) for vals in groups.values())


print(
    "supported, edges, unique controls",
    len(comp),
    sum(map(len, comp.values())),
    len(set().union(*comp.values())),
)
print("equal groups B and A", average(weight), average(win))


# Post hoc: try every maximum assignment without reusing a control.
# This small graph allows direct enumeration, including all ties.
next_b = {}
for direction in {tag[i] for i in partners}:
    order = sorted((i for i in partners if tag[i] == direction), key=lambda i: (time[i], i))
    next_b.update(zip(order, [partners[i] for i in order[1:] + order[:1]]))


def assignments(group):
    ids = [i for i in comp if block(i) == group]
    for size in range(len(ids), 0, -1):
        outcomes = Counter()
        for subset in combinations(ids, size):
            for controls in product(*(comp[i] for i in subset)):
                if len(set(controls)) != size:
                    continue
                votes = [
                    (weight(i, k), win(i, k), win(next_b[i], next_b[k]))
                    for i, k in zip(subset, controls)
                ]
                outcomes[tuple(map(mean, zip(*votes)))] += 1
        if outcomes:
            print("disjoint", group, size, outcomes.total())
            return outcomes
    raise ValueError("no comparisons")


april, spring = assignments("119"), assignments("spring")
scores = Counter()
clear = 0
for left, right in product(april, spring):
    count = april[left] * spring[right]
    b, a, rotated = (mean(pair) for pair in zip(left, right))
    scores[b] += count
    if (
        b >= Fraction(65, 100)
        and b - max(a, rotated) >= Fraction(1, 10)
        and min(left[0], right[0]) > Fraction(1, 2)
    ):
        clear += count
print(
    "range",
    min(scores),
    max(scores),
    "total",
    scores.total(),
    "above target",
    sum(n for v, n in scores.items() if v >= Fraction(65, 100)),
    "all gates",
    clear,
)
