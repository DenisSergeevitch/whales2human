"""Independent raw-column reconstruction and pairwise clock test.

Run after score.py verifies source hashes. Uses Decimal seconds. A feasible
interval choice extends to a path via the lower envelope of upper cones,
with a small common slack when strict inequalities require it.
"""
import csv
import math
import sys
from decimal import Decimal as D
from pathlib import Path

from scipy.io import loadmat

base = Path(sys.argv[1])
with (base / "S01/sperm-whale-dialogues.csv").open() as f:
    data = {n: r for n, r in enumerate(csv.reader(f), 1)
            if r[0][:6] in ("sw090a", "sw090b")}
gaps = {n: list(map(D, r[3:2+int(r[1])])) for n, r in data.items()}
times = {n: [D(r[-1]) + sum(gaps[n][:i]) for i in range(int(r[1]))]
         for n, r in data.items()}


def same(i, j):
    return len(gaps[i]) == len(gaps[j]) and all(
        abs(x-y) <= D(".002") for x, y in zip(gaps[i], gaps[j]))


def quantile(seq):
    v = sorted(seq)
    i, r = divmod(95 * (len(v)-1), 100)
    return (v[i] * (100-r) + v[i+1] * r) / 100


wearer = {i for i in data if data[i][-2] == "1"}
blocked = {i for i in wearer for j in wearer
           if data[i][0][5] != data[j][0][5] and same(i, j)}
selected, starts, spikes = set(), {}, {}
for side in "ab":
    ids = {i for i in data if data[i][0][5] == side}
    acc = loadmat(base / f"S06/sw15_090{side}prh10.mat", variable_names=["A"])["A"]
    j = [0.] + [10 * math.dist(x, y) for x, y in zip(acc, acc[1:])]
    lo = max(1, int(10 * min(times[i][0] for i in ids))-6000)
    hi = min(len(j)-1, int(10 * max(times[i][-1] for i in ids))+6000,
             324550 if side == "b" else len(j))
    threshold = quantile(j[lo:hi+1])
    spikes[side] = {k for k in range(lo, hi+1) if j[k] > threshold}
    starts[side] = spikes[side] - {k+1 for k in spikes[side]}
    free = D(0)
    for i in sorted(ids - wearer, key=lambda i: (times[i][0], i)):
        s, e = times[i][0], times[i][-1]
        if s < free or any(s-D("32.1") <= t <= e+2 for n in ids & blocked for t in times[n]):
            continue
        assert int(10*s)-140 >= lo and int(10*e)+60 <= hi
        selected.add(i)
        free = e+D("4.1")

print("parent", len(selected))
for pre in (True, False):
    any_high = any_start = carry = 0
    for i in selected:
        k = int(10*(times[i][0]-D("2.1") if pre else times[i][-1]))
        side = data[i][0][5]
        win = set(range(k+1, k+21))
        any_high += bool(spikes[side] & win)
        any_start += bool(starts[side] & win)
        carry += {k, k+1} <= spikes[side]
    print("pre" if pre else "post", any_high, any_start, carry)

anchors, targets = [], []
with (Path(__file__).resolve().parents[2] / "tools/coda-pairs.csv").open() as f:
    for r in csv.reader(f):
        if r[:2] != ["dialogues", "sw090a"] or r[3] != "sw090b" or r[9] != "0" or r[-1]:
            continue
        i, j = int(r[2]), int(r[4])
        if not same(i, j) or len(times[i]) < 3 or min(gaps[i]+gaps[j]) < D(".015"):
            continue
        if any(abs((x-y)-(z-w)) > D(".005") for x, y in zip(times[i], times[j])
               for z, w in zip(times[i], times[j])):
            continue
        anchors.append((times[i][-1], times[i][-1]-times[j][-1]))
        if i in selected:
            i, j = j, i
        if j not in selected or i not in wearer - blocked:
            continue
        if any(abs(t-times[u][-1]) <= D(".005") for u in (i, j) for v in data
               if v != u and data[v][0][5] == data[u][0][5] for t in times[v]):
            continue
        assert all(10 <= times[u][0] < times[u][-1] <= (36841 if data[u][0][5]=="a"
                   else 32413) for u in (i, j))
        targets.append((i, j))

print("anchors, targets", len(anchors), len(targets))
questions = []
local_post, fixed_post = set(), set()
for i, j in targets:
    side = data[j][0][5]
    last, local = times[i][-1], times[j][-1]
    fixed = last + (1 if side == "a" else -1) * D("1449.715")
    for end, result in ((local, local_post), (fixed, fixed_post)):
        if any(end < D(index)/10 <= end+2 for index in spikes[side]):
            result.add(j)
    for k in starts[side]:
        t = D(k)/10
        if (fixed < t) != (local < t):
            print("switch", i, j, k, "seconds past local and fixed", t-local, t-fixed)
        if abs(t-local) <= D(".21"):
            # Condition d(x) > c on b, d(x) < c on a for an after sample.
            x, c = (last, last-t) if side == "b" else (t, t-last)
            questions.append((j, x, c, side, local < t))


print("POST local / fixed / changed", len(local_post), len(fixed_post),
      sorted(local_post ^ fixed_post))


def compatible(p, q):
    # Forbid a lower bound above any upper bound plus the travel in offset.
    x, lo, strict = p
    y, hi, open_end = q
    slack = hi + abs(x-y)/50000 - lo
    return slack > 0 or (not strict and not open_end and slack == 0)


for tol in (D(".02"), D(".2")):
    lows = [(x, c-tol, False) for x, c in anchors]
    highs = [(x, c+tol, False) for x, c in anchors]
    assert all(compatible(l, h) for l in lows for h in highs)
    answers = []

    def enumerate_choices(index, flips):
        if index == len(questions):
            answers.append(flips)
            return
        j, x, c, side, local_after = questions[index]
        for after in (True, False):
            lower = after == (side == "b")
            point = (x, c, after)
            bounds = lows if lower else highs
            if (all(compatible(point, h) for h in highs) if lower else
                    all(compatible(l, point) for l in lows)):
                bounds.append(point)
                enumerate_choices(index+1, flips | ({j} if after != local_after else set()))
                bounds.pop()

    enumerate_choices(0, set())
    scores = list(map(len, answers))
    print(tol, min(scores), max(scores), sorted(set.union(*answers)),
          "example maximum", sorted(max(answers, key=len)))
    # Disjoint incompatible pairs can certify the upper bound by hand.
    possible = set.union(*answers)
    for i in sorted(possible):
        for j in sorted(possible):
            if i < j and not any({i, j} <= subset for subset in answers):
                print("incompatible B lines", i, j)
    for row, x, c, side, local_after in questions:
        if row in possible:
            print(row, "crossing changes order for d at", x, "s",
                  (">=" if local_after else "<") if side == "a" else
                  ("<=" if local_after else ">"), c)
