"""Recount independently in decimal seconds, enumerate every substitution and endpoint."""

import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from fractions import Fraction as F
from functools import cache
from itertools import pairwise, product
from pathlib import Path
from statistics import median

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import trio_check

data = trio_check.file_rows(
    Path(sys.argv[1]), "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
)
side = trio_check.file_rows(
    Path(sys.argv[2]), "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
)
issued = trio_check.daycheck(data)
assert len(issued) == 186
limits = dict(
    zip(
        ["106a", "114b", "119b", "061b", "078a", "085a", "090b"],
        (30625, 23360, 31590, 26800, 35570, 34230, 32455),
    )
)
times = {i: trio_check.clicks(r) for i, r in data.items() if r["REC"][2:6] in limits}
role = {i: r["Whale"] for i, r in data.items()}
records = defaultdict(list)
for i in sorted(times, key=lambda j: (times[j][0], j)):
    rec = data[i]["REC"]
    if times[i][-1] < limits[rec[2:6]]:
        records[rec].append(i)


@cache
def bout(i):
    rec = data[i]["REC"][:6]
    labels = {
        D(r["Bout"])
        for r in side.values()
        if r["Tag"].lower() == rec and r["Bout"] and abs(D(r["TsTo"]) - times[i][0]) <= D(".002")
    }
    assert all(v == int(v) for v in labels)
    return labels.pop() if len(labels) == 1 else None


def dist(i, j):
    def rel(k, n):
        return F(times[k][n] - times[k][0]) / F(times[k][4] - times[k][0])

    return sum((rel(i, n) - rel(j, n)) ** 2 for n in range(1, 4))


def agrees(ids, outcome):
    if outcome not in ("A", "B", "C"):
        return False
    values = []
    for i in ids:
        tag = data[i]["REC"][:6]
        assert sum(data[j]["REC"][:6] == tag and times[j] == times[i] for j in times) == 1
        matches = [
            r
            for r in side.values()
            if r["Tag"].lower() == tag
            and int(r["nClicks"]) == len(times[i])
            and trio_check.clicks(r) == times[i]
        ]
        if len(matches) != 1:
            return False
        pulse = [D(matches[0][f"IPI{n}"] or 0) for n in range(1, 41)]
        pulse = [v for v in pulse if v.is_finite() and v > 0 and v != 65535]
        if len(pulse) < 3:
            return False
        values.append(median(pulse))
    x, y, z = sorted(values[:3])
    return min(y - x, z - y) > D(".1") and all(
        abs(v - values[-1]) <= D(".05") if role_id == outcome else abs(v - values[-1]) > D(".10")
        for role_id, v in zip("ABC", values)
    )


def eligible(a, rec, b, c):
    block = records[rec]
    start, t = times[a][0], times[a][4]
    label = bout(a)
    if label is None:
        return
    history = []
    for j in reversed(block[: block.index(a)]):
        if start - times[j][0] > 60 or bout(j) != label:
            break
        history.append(j)
    if b not in history or c not in history:
        return
    due = {}
    starts = Counter(times[j][0] for j in block)
    for i in (b, c):
        past = [
            times[j][0]
            for j in history
            if role[j] == role[i] and starts[times[j][0]] == 1 and t - times[j][0] <= 30
        ]
        if len(past) < 2:
            return
        due[i] = past[0] + median([u - v for u, v in pairwise(past[:4])])
    if due[b] == due[c]:
        return
    d, r = sorted(due, key=due.get)
    pool = [a]
    for j in history:
        ts = times[j][:5]
        if role[j] != role[a] or len(ts) < 5 or ts[4] >= start:
            continue
        if not all(D(".015") <= v - u <= D(".6") for u, v in pairwise(ts)):
            continue
        if not any(
            abs(u - v) <= D(".002") for k in block if k != j for u in times[k] if u <= t for v in ts
        ):
            pool.append(j)
    if len(pool) > 1:
        choices = []
        for j in pool:
            switch = dist(j, r) < dist(j, d) and all(
                dist(j, r) < dist(k, r) for k in pool if k != j
            )
            choices.append("B" if (r if switch else d) == b else "C")
        return "B" if d == b else "C", choices


scores = []
switches = []
for a, (rec, b, c, y, code, _) in issued.items():
    choice = eligible(a, rec, b, c)
    if not choice:
        continue
    clock, guesses = choice
    if y and bout(y) != bout(a):
        code = "boundary"
    tag = rec[:6]
    scores.append(
        (
            tag,
            int(code == clock),
            int(code == guesses[0]),
            int(code == "B"),
            F(guesses.count(code), len(guesses)),
            int(len(set(guesses)) > 1),
            int(code in guesses),  # post hoc upper bound
        )
    )
    if guesses[0] != clock:
        fixed = agrees((a, b, c, y), code)
        print(a, b, c, y, clock, guesses[0], code, len(guesses), fixed)
        switches.append((tag, code, fixed, int(code == guesses[0]) - int(code == clock)))
counts = Counter(row[0] for row in scores)
totals = [sum(col) for col in list(zip(*scores))[1:]]
print(counts, totals)
assert len(scores) == 64 and totals == [6, 8, 18, F(6571, 840), 32, 18]
assert len(switches) == 8 and sum(v[2] for v in switches) == 1


def gain(i, j):
    return sum(F(row[i] - row[j], counts[row[0]] * len(counts)) for row in scores)


assert gain(2, 1) == F(1, 147)
assert gain(2, 4) == -F(20947, 493920)
assert gain(6, 3) == -F(43, 1764)
intervals = {"gap": (-49, 55), "pulse": (-55, 58), "all": (-58, 58)}
for mode, (lo, hi) in intervals.items():
    options = []
    for tag, code, fixed, gain in switches:
        keep = (mode == "gap" and code in ("A", "B", "C", "outside")) or (mode == "pulse" and fixed)
        options.append([F(v, counts[tag] * len(counts)) for v in ([gain] if keep else [-1, 0, 1])])
    gains = list(map(sum, product(*options)))
    assert (min(gains), max(gains)) == (F(lo, 441), F(hi, 441))
    print(mode, len(gains), min(gains), max(gains))
