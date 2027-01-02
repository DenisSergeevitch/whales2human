"""Exploratory S19A audit. Times are decimal seconds on a single recorder."""

import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from decimal import Decimal as D
from itertools import groupby
from math import log
from pathlib import Path
from statistics import mean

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
PIN = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
WAIT = D(".4")


@dataclass(frozen=True)
class Call:
    line: int
    role: int
    clicks: tuple

    @property
    def start(self):
        return self.clicks[0]


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("Check S19A version")
    blocks = defaultdict(list)
    counts = Counter()
    with path.open(newline="") as stream:
        for i, row in enumerate(csv.DictReader(stream), 2):
            tag = row["Tag"][2:]
            if tag not in TAGS:
                counts["other view"] += 1
                continue
            marks = [D(row["TsTo"])]
            for j in range(1, int(row["nClicks"])):
                gap = D(row.get(f"ICI{j}") or "0")
                if gap < D(".015"):
                    counts["truncated"] += 1
                    break
                marks.append(marks[-1] + gap)
            key = tag, row["REC"], row["Bout"], tag == "091a" and marks[0] >= 6432
            blocks[key].append(Call(i, int(row["Whale"]), tuple(marks)))
            counts["selected"] += 1
    print(dict(counts), "blocks", len(blocks))
    for block in blocks.values():
        block.sort(key=lambda c: (c.start, c.line))
    return blocks


def collision(calls, block, margin, cutoff=D("Infinity")):
    return any(
        abs(x - y) <= margin
        for c in calls
        for other in block
        if c.line != other.line
        for x in c.clicks
        if x < cutoff
        for y in other.clicks
        if y < cutoff
    )


@dataclass(frozen=True)
class Forecast:
    key: tuple
    a: Call
    ref: Call
    older: Call
    last: Call
    repeat: bool
    n: int
    f: D
    deadline: D
    x: tuple
    added: int
    reason: str

    @property
    def group(self):
        return "090a" if self.key[0] == "091a" else self.key[0]

    @property
    def cue(self):
        return int(self.added > 0)

    @property
    def order(self):
        return self.f, self.a.line, self.last.line

    def signature(self):
        return (
            self.order,
            self.ref.line,
            self.older.line,
            self.repeat,
            self.n,
            self.deadline,
            self.x,
            self.added,
            self.reason,
        )


def forecasts(key, block, a, counts):
    s = a.start
    history = defaultdict(list)
    for c in block:
        if c.start < s:
            history[c.role].append(c)
    refs = history.pop(a.role, [])
    if not refs or not 2 <= s - refs[-1].start <= 10:
        counts["no reference"] += 1
        return
    ref = refs[-1]
    r = [m for m in ref.clicks if m < s]
    n = len(r)
    if n < 3 or s - r[-1] < WAIT:
        counts["reference short or recent"] += 1
        return
    if len(a.clicks) < n or a.clicks[n - 1] + WAIT > s + D("1.75"):
        counts["prefix unavailable"] += 1
        return
    u = a.clicks[n - 1]
    f = u + WAIT
    repeat = all(
        5 * abs((a.clicks[i] - a.clicks[i - 1]) - (r[i] - r[i - 1])) <= r[i] - r[i - 1]
        for i in range(1, n)
    )
    added = sum(m < f for m in a.clicks[n:])
    activity = sum(s - 8 <= c.start < s for c in block)
    counts["prefix"] += 1
    for role, past in history.items():
        if len(past) < 2:
            counts["one B"] += 1
            continue
        older, last = past[-2:]
        t = last.start
        p = t - older.start
        deadline = t + D("1.25") * p
        if not D(".5") <= p <= 8 or deadline <= s:
            counts["B pace or overdue"] += 1
            continue
        x = (
            log(p),
            float((s - t) / p),
            float((f - t) / p),
            log(s - ref.start),
            log(n),
            log(u - s),
            int(repeat),
            log(1 + activity),
        )
        reason = ""
        if f >= deadline:
            reason = "deadline"
        elif any(c.role == role and s <= c.start < f for c in block):
            reason = "early"
        elif any(c.role == a.role and s < c.start < f for c in block):
            reason = "restart"
        elif collision([a], block, D(".002"), f):
            reason = "collision"
        yield Forecast(key, a, ref, older, last, repeat, n, f, deadline, x, added, reason)


def challenge(q, block):
    # Erase every suffix, then insert the target at issue. Check both prefixes.
    clipped = [
        replace(c, clicks=tuple(m for m in c.clicks if m < q.f)) for c in block if c.start < q.f
    ]
    a = next(c for c in clipped if c.line == q.a.line)
    for view in (clipped, clipped + [Call(-1, q.last.role, (q.f,))]):
        fresh = next(v for v in forecasts(q.key, view, a, Counter()) if v.last.line == q.last.line)
        if fresh.signature() != q.signature():
            raise AssertionError(q.order)


def collect(blocks, rows):
    days = defaultdict(Counter)
    counts, audit, exclusions = Counter(), defaultdict(Counter), defaultdict(Counter)
    scores = {}
    for key, block in blocks.items():
        locked = set()
        candidates = [q for a in block for q in forecasts(key, block, a, counts)]
        for q in sorted(candidates, key=lambda v: v.order):
            challenge(q, block)
            a, f, n = q.a, q.f, q.n
            target = next(
                (
                    c
                    for c in block
                    if c.role == q.last.role and a.start <= c.start <= q.last.start + 12
                ),
                None,
            )
            b = target.start if target else D("Infinity")
            extra = a.clicks[n] if q.cue else None
            bin_name = (
                "through n"
                if b <= a.clicks[n - 1]
                else "through extra"
                if q.cue and b <= extra
                else "before issue"
                if b < f
                else "later"
                if target
                else "unknown"
            )
            day = days[key[0]]
            if q.repeat and q.cue:
                day["extension"] += 1
                day["by extra"] += b <= extra
                day["between"] += extra < b < f
            tally = audit[q.repeat, q.cue]
            tally[bin_name] += 1
            if q.cue:
                tally["single"] += q.added == 1
                tally["D expired"] += q.deadline <= extra
                for lag in (D(0), D(".100")):
                    tally[f"room+{lag}"] += extra + lag < min(q.deadline, b)
            else:
                tally["future extra"] += len(a.clicks) > n
            reason = q.reason
            if not reason:
                if q.last.line in locked:
                    reason = "locked"
                else:
                    locked.add(q.last.line)
                    reason = "score" if target else "unknown"
            exclusions[q.repeat, q.cue][reason] += 1
            if rows:
                print(
                    "case",
                    key[0],
                    a.line,
                    q.ref.line,
                    q.older.line,
                    q.last.line,
                    target.line if target else "-",
                    int(q.repeat),
                    q.added,
                    "ms vs D (nth,extra,issue,B)",
                    *[
                        round((m - q.deadline) * 1000, 3) if m is not None else "-"
                        for m in (a.clicks[n - 1], extra, f, b if target else None)
                    ],
                    bin_name,
                    reason,
                )
            if reason == "score":
                masked = collision([a, q.ref, q.older, q.last, target], block, D(".007"))
                scores[q] = (int(b > q.deadline), masked)
                if q.repeat:
                    day["late", q.cue] += b > q.deadline
                    day["total", q.cue] += 1
                    if q.cue and masked:
                        print("7ms exclusion A, B history", a.line, q.last.line)
    print("screen", dict(counts))
    for k in sorted(audit):
        print("repeat,cue", k, dict(audit[k]), dict(exclusions[k]))
    print("repeat by tag: extension, B by extra, between, late/total with and without")
    for tag in TAGS:
        d = days[tag]
        print(
            tag,
            d["extension"],
            d["by extra"],
            d["between"],
            *(f"{d['late', c]}/{d['total', c]}" for c in (1, 0)),
        )
    return scores


def loss(y, p):
    return (p - y) ** 2


def evaluate(scores, repeat, rows=False, verbose=False):
    selected = [q for q in scores if q.repeat == repeat]
    rotated = {}

    def stratum(q):
        return q.key, q.a.role, q.last.role

    for _, group in groupby(sorted(selected, key=lambda q: (stratum(q), q.order)), stratum):
        seq = list(group)
        for i, q in enumerate(seq):
            rotated[q] = seq[i - 1].cue
    by_group = defaultdict(list)
    changed = 0
    for q in selected:

        def distance(c, query=q):
            return sum(abs(x - y) for x, y in zip(query.x, c.x)), c.a.line, c.last.line

        pool = sorted((c for c in scores if c.group != q.group), key=distance)[:25]
        if not pool:
            return None
        p = (1 + sum(scores[c][0] for c in pool)) / (2 + len(pool))
        up = 2 * p / (1 + p)
        y, masked = scores[q]
        changed += rotated[q] != q.cue
        probs = (p, up if q.cue else p, up if rotated[q] else p)
        by_group[q.group].append((*(loss(y, v) for v in probs), q.cue * loss(y, p)))
        if rows:
            print(
                "forecast",
                q.a.line,
                q.last.line,
                y,
                int(masked),
                rotated[q],
                *(f"{v:.6f}" for v in probs),
                "errors",
                *(int((v >= 0.5) != y) for v in probs),
            )

    def averages(items):
        return tuple(map(mean, zip(*items)))

    if not by_group:
        return None
    if verbose:
        for g, items in sorted(by_group.items()):
            print(g, len(items), *(round(v, 7) for v in averages(items)))
    return (*averages(averages(v) for v in by_group.values()), changed)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("csv", type=Path)
    parser.add_argument("--rows", action="store_true")
    args = parser.parse_args()
    scores = collect(read(args.csv), args.rows)
    for repeat in (True, False):
        print(
            "repeat",
            repeat,
            "late by cue",
            Counter((q.cue, v[0]) for q, v in scores.items() if q.repeat == repeat),
        )
        print(
            "history, update, rotation, ceiling, changed", evaluate(scores, repeat, args.rows, True)
        )
        for g in sorted({q.group for q in scores}):
            print("omit", g, evaluate({q: v for q, v in scores.items() if q.group != g}, repeat))
        print("clean", evaluate({q: v for q, v in scores.items() if not v[1]}, repeat))


if __name__ == "__main__":
    main()
