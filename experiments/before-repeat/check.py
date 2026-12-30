"""Rebuild from the CSV without importing either forecast program."""

import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import pairwise, product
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
    "091b",
    "097a",
    "100b",
    "115b",
    "133b",
    "134a",
]
MULTI = ["sw061b002", "sw061b003", "sw061b004", "sw100b003"]


def read(path):
    data = path.read_bytes()
    if (
        hashlib.sha256(data).hexdigest()
        != "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
    ):
        raise ValueError("unexpected input")
    by_rec = defaultdict(list)
    for line, row in enumerate(
        csv.DictReader(data.decode("utf-8-sig").splitlines()), 2
    ):
        if row["REC"][2:6] in TAGS:
            t, x, y = [
                Decimal(row[k]).quantize(Decimal(".000001"))
                for k in ("TsTo", "ICI1", "ICI2")
            ]
            valid = min(x, y) >= Decimal(".02") and max(x, y) <= Decimal(".6")
            sign = int(x > y) - int(x < y)
            by_rec[row["REC"]].append((t, line, row["Whale"], t + x + y, sign, valid))
    return by_rec


def rebuild(rows):
    for i, (t, line, a, cutoff, sign, valid) in enumerate(rows):
        if not valid or sum(t <= r[0] <= cutoff for r in rows) > 1:
            continue
        past = []
        prev = t
        for r in rows[i - 1 :: -1] if i else ():
            if t - r[0] > 30 or prev - r[0] > 8:
                break
            past.append(r)
            prev = r[0]
        if len({r[0] for r in past}) < len(past):
            continue
        roles = [r[2] for r in past]
        unique = list(dict.fromkeys(r for r in roles if r != a))
        if len(unique) < 2:
            continue
        b, c = unique[:2]
        refs = [past[roles.index(k)] for k in (b, c)]
        if any(not r[-1] or r[3] >= t for r in refs):
            continue
        turns = [r for r, s in pairwise(roles) if s == a and r in (b, c)]
        wb, wc = [
            bias + roles.count(k) + turns.count(k) + 2 * (turns[:1] == [k])
            for k, bias in ((b, 2), (c, 1))
        ]
        p = wb / (wb + wc)
        if refs[0][4] * refs[1][4] == -1:
            wb *= 1 + (sign == refs[0][4])
            wc *= 1 + (sign == refs[1][4])
        u = wb / (wb + wc)
        future = [(s, k) for s, _, k, *_ in rows if cutoff < s <= t + 8]
        end = min((s for s, k in future if k == a), default=None)
        result = "open"
        if end is not None:
            times = [s for s, _ in future if s <= end]
            speakers = {k for s, k in future if s < end}
            if len(set(times)) < len(times):
                result = "tie"
            elif times[0] < cutoff + Decimal(".1"):
                result = "early"
            elif speakers - {b, c}:
                result = "outside"
            else:
                result = ("B" if b in speakers else "") + (
                    "C" if c in speakers else ""
                ) or "none"
        yield line, refs[0][1], refs[1][1], p, u, result


def main(path):
    cases = []
    for rec, rows in read(path).items():
        tag = rec[2:6]
        group = {"091b": "090a", "134a": "133b"}.get(tag, tag)
        for line, b, c, p, u, outcome in rebuild(sorted(rows)):
            result = "scope" if rec in MULTI else outcome
            print(line, b, c, f"{p:.10f}", f"{u:.10f}", outcome, result)
            cases.append((group, line, p, u, result))

    closed = [r for r in cases if r[-1] in ("B", "C", "BC", "none")]
    groups = sorted({r[0] for r in closed})
    weights = Counter(r[0] for r in closed)
    shared = [i for _, i, p, u, y in closed if y == "BC" and p != u]
    print("counts", len(cases), len(closed), Counter(r[-1] for r in cases))
    print("shared updates", shared)

    def loss(model, decisions):
        errors = []
        for g, i, p, u, y in closed:
            target = decisions.get(i, {"B": 1, "C": 0}.get(y, 0.5))
            errors.append(((p, u)[model] - target) ** 2 / weights[g])
        return sum(errors) / len(groups)

    gains = []
    for bits in product([0, 1], repeat=len(shared)):
        allocation = dict(zip(shared, bits))
        gains.append(loss(0, allocation) - loss(1, allocation))
    print("losses", loss(0, {}), loss(1, {}))
    print("allocations", len(gains), min(gains), max(gains))
    # Independent check added after scoring. At credit 1/2 each free
    # outcome can move the loss difference by at most abs(p - u).
    sizes = Counter(r[0] for r in cases)
    midpoint = radius = 0.0
    for g, _, p, u, label in cases:
        weight = 1 / (len(sizes) * sizes[g])
        credit = {"B": 1, "C": 0}.get(label, 0.5)
        midpoint += weight * (p - u) * (p + u - 2 * credit)
        if label not in ("B", "C", "BC", "none"):
            radius += weight * abs(p - u)
    print("unresolved", len(cases) - len(closed), midpoint - radius, midpoint + radius)

    for group in groups:
        points = [
            ((p - y) ** 2 - (u - y) ** 2)
            for g, _, p, u, k in closed
            if g == group
            for y in [{"B": 1, "C": 0}.get(k, 0.5)]
        ]
        print(group, len(points), mean(points))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
