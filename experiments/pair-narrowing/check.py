"""Recount independently in integer ticks of 10^-16 seconds, without importing score.py."""

import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction as Q
from pathlib import Path
from statistics import mean

source = Path(sys.argv[1])
if (
    hashlib.sha256(source.read_bytes()).hexdigest()
    != "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
):
    raise ValueError("Wrong table")

S = 10**16
ms = S // 1000
bad = {52, 129, *range(899, 903)}
starts, clicks, voice, block = {}, {}, {}, {}
events = defaultdict(list)


def ticks(value):
    scaled = Decimal(value or 0) * S
    assert int(scaled) == scaled
    return int(scaled)


with source.open(encoding="utf-8-sig") as f:
    for i, row in enumerate(csv.DictReader(f)):
        tag = row["Tag"][2:]
        if tag not in ["061b", "078a", "085a", "090a", "106a", "114a", "119a"]:
            continue
        events[tag].append(i)
        voice[i] = int(row["Whale"])
        block[i] = row["REC"], int(float(row["Bout"]))
        starts[i] = ticks(row["TsTo"])
        clicks[i] = [starts[i]]
        for k in range(1, 41):
            dt = ticks(row["ICI" + str(k)])
            if dt <= 0:
                break
            clicks[i].append(clicks[i][-1] + dt)


def difference(i, j):
    def middle(x):
        first, mid, third = clicks[x][:3]
        return Q(mid - first, third - first)

    return 2 * abs(middle(i) - middle(j))


def probability(hist, cutoff, target, accelerated):
    t = [starts[i] for i in hist]
    factor = min(Q(2), max(Q(1, 2), Q(t[-1] - t[-3], t[-3] - t[-5]))) if accelerated else 1
    w = {}
    for r in set(map(voice.get, hist)):
        x = [starts[i] for i in hist if voice[i] == r]
        age = cutoff - x[-1]
        cycle = (max(250 * ms, x[-1] - x[-2]) if len(x) > 1 else 4 * S) * factor
        w[r] = Q(1 + len(x), 4 * S + age) * Q(cycle, cycle + abs(age - cycle))
    return w[voice[target]] / sum(w.values())


def rebuild(tag, ids):
    ordered = sorted(ids, key=lambda x: (starts[x], x))
    for pos, B in enumerate(ordered):
        limit = starts[B] + 800 * ms
        h = [i for i in ordered if starts[B] - 30 * S <= starts[i] <= starts[B]]
        if (
            len(h) < 5
            or len(set(map(starts.get, h))) != len(h)
            or set(h) & bad
            or len(set(map(block.get, h))) != 1
        ):
            continue
        A = h[-2]
        if voice[A] == voice[B] or starts[B] - starts[A] > 4 * S:
            continue
        if pos + 1 < len(ids) and starts[ordered[pos + 1]] <= limit:
            continue
        earlier = h[-3::-1]
        a = next((i for i in earlier if voice[i] == voice[A]), None)
        b = next((i for i in earlier if voice[i] == voice[B]), None)
        C = next((i for i in earlier if voice[i] not in {voice[A], voice[B]}), None)
        if None in (a, b, C) or any(starts[A] <= x <= limit for x in clicks[C]):
            continue
        stop = limit - 200 * ms
        if any(
            len(clicks[i]) < 3
            or clicks[i][2] > stop
            or not all(15 * ms <= v - u <= 600 * ms for u, v in zip(clicks[i][:2], clicks[i][1:3]))
            for i in [A, B, a, b]
        ):
            continue
        if max(clicks[a][2], clicks[b][2]) >= starts[A]:
            continue
        nearby = [i for i in ids if starts[i] <= stop and clicks[i][-1] >= starts[h[0]] - 2 * ms]
        if any(
            abs(x - y) <= 2 * ms
            for i in (A, B, a, b, C)
            for j in nearby
            if j != i
            for x in clicks[i]
            if x <= stop
            for y in clicks[j]
            if y <= stop
        ):
            continue
        delta = difference(a, b) - difference(A, B)
        sign = 1 if delta >= Q(1, 10) else -1 if delta <= Q(-1, 10) else 0
        nxt = next((i for i in ordered if limit < starts[i] <= limit + 4 * S), None)
        outcome = "?"
        if (
            nxt is not None
            and block[nxt] == block[B]
            and nxt not in bad
            and all(abs(starts[nxt] - x) > 2 * ms for i in ids if i != nxt for x in clicks[i])
        ):
            outcome = {voice[A]: "A", voice[B]: "B", voice[C]: "C"}.get(voice[nxt], "outside")
        yield tag, B, sign, outcome, probability(h, limit, C, True), probability(h, limit, C, False)


cases = [r for tag, ids in events.items() for r in rebuild(tag, ids)]
print("issued", len(cases), Counter((s, y) for _, _, s, y, *_ in cases))
print("changed B rows", sorted(b for _, b, s, *_ in cases if s))


def recount(omit=None, fast=True):
    daily = defaultdict(list)
    for tag, b, s, outcome, p, slow in cases:
        if b == omit or outcome == "?":
            continue
        if not fast:
            p = slow
        y = int(outcome == "C")
        odds = p / (1 - p) * Q(3, 2) ** s
        q = odds / (1 + odds)
        daily[tag].append(((p - y) ** 2, (q - y) ** 2))
    losses = [mean(mean(pair[k] for pair in series) for series in daily.values()) for k in (0, 1)]
    print(
        "omit",
        omit,
        "accelerated",
        fast,
        "counts",
        {t: len(v) for t, v in daily.items()},
        "losses",
        *map(float, losses),
        "gain",
        float(losses[0] - losses[1]),
    )


recount()
# Post hoc influence of the sole changed C return and removal of the speed adjustment.
recount(omit=353)
recount(fast=False)
