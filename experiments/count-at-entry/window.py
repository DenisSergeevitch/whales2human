"""Bound the gain for every common cue window and copying weight. See window-plan.md."""
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from decimal import Decimal, localcontext
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from heapq import heappop, heappush
from math import log2
from pathlib import Path
from statistics import mean
import sys

PINS = {
    "dialogues": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "retag": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "recount": "58f7b080d641f9a0a306d9b752661a390af46ddd032c0a27537c158d257a0071",
    "aligned": "d8b266bf68c2402c3f0bccd5a715a1cd89b988d7908c16ae4b46cd75ab903c5f",
    "summed": "8351d107d0d365ebe27d778b8a428c37c540effe7d870628b4e52e71407d9de4",
}
EXPECTED = {"retag": (991, 547, 196, -.017202), "recount": (991, 548, 203, -.016703),
            "aligned": (1002, 550, 205, -.016009), "summed": (1002, 550, 205, -.016009)}
TAGS = "106a 106b 114a 114b 119a 119b 061b 078a 078b 078c 085a 090a 090b".split()
SCALE = 10**12


def read(folder, name):
    raw = (folder / (name + ".csv")).read_bytes()
    if sha256(raw).hexdigest() != PINS[name]:
        raise ValueError("Unexpected file: " + name)
    return csv.DictReader(raw.decode("utf-8-sig").splitlines())


def clip(n):
    return min(8, max(3, n))


def options(clicks, left, t, target, prob):
    """Increasing (age, copy ratio) pairs from clicks sorted by time then line."""
    choices = []
    for u, line, ordinal in reversed(clicks[:bisect_left(clicks, (t,))]):
        if u <= left:
            break
        d = t-u
        if not choices or d != choices[-1][0]:
            choices.append((d, F(clip(ordinal) == target) / prob))
    return choices


def sample(folder, layout, counts=None):
    sections = defaultdict(set)
    for row in read(folder, "dialogues"):
        if row["REC"].startswith("sw061b"):
            sections[F(row["TsTo"])].add(row["REC"])
    groups = defaultdict(lambda: ([], []))
    for line, row in enumerate(read(folder, layout), 2):
        tag = row["Tag"].removeprefix("sw")
        if tag not in TAGS:
            continue
        t, rec = F(row["TsTo"]), row["REC"]
        if rec == "sw061b00":
            if layout == "summed":
                rec, = [s for u, names in sections.items() if abs(t-u) < F(1,10000) for s in names]
            else:
                rec, = sections[t]
        n = int(F(row["nClicks"]))
        ticks = [t]
        for k in range(1, min(n, 41)):
            step = F(row[f"ICI{k}"] or "0")
            if step <= 0:
                break
            ticks.append(ticks[-1]+step)
        own, other = groups[tag, rec]
        if row["Focal"] == "1.0":
            own.append((t, line, ticks, clip(n)))
        elif row["Focal"] == "0.0":
            other.extend((u, line, k) for k, u in enumerate(ticks, 1))
    for (tag, _), (own, other) in groups.items():
        if counts is not None:
            counts['B rows'] += len(own)
            counts['first in section'] += int(bool(own))
        own.sort()
        other.sort()
        for i, (t, line, _, y) in enumerate(own[1:], 1):
            if own[i-1][0] == t:
                raise ValueError("Tied B onsets")
            prev = own[i-1][2]
            left = prev[bisect_left(prev, t)-1]
            if t-left > 30:
                if counts is not None:
                    counts['gap over 30 s'] += 1
                continue
            past = [clip(bisect_left(marks,t)) for start, _, marks, _ in own[:i] if start >= t-60]
            if not past:
                raise ValueError("Empty B history")
            p = (F(1+past.count(y), 6+len(past)) + (past[-1] == y))/2
            yield tag[:3], line, options(other, left, t, y, p)


def summary(rows, a, b, w, detail=False):
    days = defaultdict(list)
    for day, _, choices in rows:
        r = next((r for d,r in choices if a < d <= b), None)
        days[day].append(r)
    scores = []
    cues = hits = 0
    for day, group in sorted(days.items()):
        values = [r for r in group if r is not None]
        right = sum(r > 0 for r in values)
        if w == 1 and right < len(values):
            score = -float("inf")
        else:
            score = sum(log2(float(1 + w*(r-1))) for r in values) / len(group)
        scores.append(score)
        cues += len(values)
        hits += right
        if detail:
            print(" ", day, len(group), len(values), right, f"{score:.8f}")
    return len(rows), cues, hits, mean(scores)


def batches(rows):
    """At b = age, add each mark to exactly the a's where it wins."""
    sizes = Counter(day for day, _, _ in rows)
    ages = sorted({0} | {d for _, _, picks in rows for d, _ in picks})
    index = {d:i for i,d in enumerate(ages)}
    events = [[] for _ in ages]
    for day, _, picks in rows:
        previous = 0
        for d, r in picks:
            events[index[d]].append((previous, (r, len(sizes)*sizes[day])))
            previous = index[d]
    return ages, events


def sweep(events, values):
    """Maximize an additive score over windows. Each leaf is one possible a."""
    n = 1 << (len(events)-1).bit_length()
    lazy = [0]*(2*n)
    top = [0]*(2*n)

    def add(i, start, end, left, right, value):
        if left <= start and end <= right:
            lazy[i] += value
            top[i] += value
            return
        mid = (start+end)//2
        if left < mid:
            add(2*i, start, mid, left, right, value)
        if mid < right:
            add(2*i+1, mid, end, left, right, value)
        top[i] = lazy[i] + max(top[2*i], top[2*i+1])

    best = 0, 0, 0
    for right, group in enumerate(events):
        for left, key in group:
            add(1, 0, n, left, right, values[key])
        # Query only after the entire tied group, including all penalties.
        if top[1] > best[0]:
            i = 1
            while i < n:
                i = 2*i + int(top[2*i] < top[2*i+1])
            best = top[1], i-n, right
    return best


@lru_cache(maxsize=8192)
def logs(n):
    # Decimal.ln rounds correctly. Enclose ln(integer) before any subtraction.
    if n == 1:
        return F(0), F(0)
    with localcontext() as ctx:
        ctx.prec = 40
        v = Decimal(n).ln()
        return F(v.next_minus()), F(v.next_plus())


LN2 = logs(2)


def limits(key, middle, half):
    """Per-return floor at the midpoint and ceilings on its two tangent endpoints."""
    r, denominator = key
    x = r-1
    q = 1 + middle*x
    low, high = logs(q.numerator)
    lo, hi = logs(q.denominator)
    delta = half*x/q

    def floor(z):
        # Use the larger divisor for a nonnegative lower bound, smaller for negative.
        divisor = LN2[1] if z >= 0 else LN2[0]
        return (z*SCALE) // (denominator * divisor)

    return floor(low-hi), -floor(-(high-lo-delta)), -floor(-(high-lo+delta))


def bound(rows, tolerance=SCALE//10000, max_splits=128):
    ages, events = batches(rows)
    keys = {key for batch in events for _, key in batch}
    best = (0, 0, 0, F(0))
    queue = []

    def bracket(l, h):
        nonlocal best
        mid = (l+h)/2
        table = {k:limits(k, mid, (h-l)/2) for k in keys}
        upper = 0
        for col in (1,2):
            value, a, b = sweep(events, {k:v[col] for k,v in table.items()})
            upper = max(upper, value)
            lower = sum(table[k][0] for group in events[a+1:b+1] for left,k in group if left <= a)
            if lower > best[0]:
                best = lower, ages[a], ages[b], mid
        heappush(queue, (-upper, l, h))

    bracket(F(0), F(1))
    splits = 0
    while -queue[0][0]-best[0] > tolerance and splits < max_splits:
        _, l, h = heappop(queue)
        bracket(l, (l+h)/2)
        bracket((l+h)/2, h)
        splits += 1
    return best, -queue[0][0], len(ages)-1, splits


def run(folder):
    panel = {}
    for layout, expected in EXPECTED.items():
        counts = Counter()
        rows = list(sample(folder, layout, counts))
        if counts['B rows'] - counts['first in section'] - counts['gap over 30 s'] != len(rows):
            raise ValueError('Exclusion count mismatch')
        print(layout, 'cohort', dict(counts))
        base = summary(rows, 0, 30, F(1,10))
        if (*base[:3], round(base[3],6)) != expected or len({d for d,_,_ in rows}) != 7:
            raise ValueError("Parent mismatch: " + layout)
        print(layout, "full window at 10%", *base)
        panel[layout] = rows
    all_bounds = []
    print("layout omitted_date ages splits lower upper a(s) b(s) weight N cues hits bits")
    for layout, rows in panel.items():
        held = []
        for omit in ["none", *sorted({d for d,_,_ in rows})]:
            sub = [row for row in rows if row[0] != omit]
            (low,a,b,w), high, ages, splits = bound(sub)
            report = summary(sub, a, b, w)
            if not low/SCALE-1e-13 <= report[-1] <= high/SCALE+1e-13:
                raise ValueError("Witness mismatch")
            print(layout, omit, ages, splits, f"{low/SCALE:.12f}", f"{high/SCALE:.12f}",
                  a, b, w, *report, flush=True)
            if omit == "none":
                all_bounds.append((low,high))
                summary(sub, a, b, w, True)
            else:
                # Post hoc. Use the exact training witness with no adjustment on the omitted day.
                test = [row for row in rows if row[0] == omit]
                held.append(summary(test, a, b, w))
        print("Omitted-day cues, hits and mean bits", sum(h[1] for h in held),
              sum(h[2] for h in held), mean(h[3] for h in held))
    lower, upper = map(max, zip(*all_bounds))
    print("All dates across layouts, units of 1e-12 bits", lower, upper)
    print("Below target" if upper*50 < SCALE else "Target reached" if lower*50 >= SCALE else "Unresolved")


if __name__ == "__main__":
    run(Path(sys.argv[1]))
