"""Recount from #88's --cases roster and raw S01, without importing either scorer."""

import csv
import hashlib
import sys
from bisect import bisect_left, bisect_right
from collections import defaultdict
from decimal import Decimal
from math import lcm
from pathlib import Path


def micros(s):
    return int((Decimal(s) * 10**6).to_integral_value())


def read(source, roster):
    assert hashlib.sha256(source.read_bytes()).hexdigest() == (
        "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
    )
    with source.open(newline="") as f:
        calls = dict(enumerate(csv.DictReader(f), 2))
    starts = defaultdict(list)
    with roster.open() as f:
        while not next(f).startswith("day,p,a,b,"):
            pass
        records = list(csv.reader(f))
    assert len(records) == 509
    recs = {calls[int(r[3])]["REC"] for r in records}
    for c in calls.values():
        if c["REC"] in recs:
            starts[c["REC"]].append(micros(c["TsTo"]))
    for times in starts.values():
        times.sort()
    blocks = defaultdict(list)
    inputs, cue, day, reference = {}, {}, {}, {}
    for d, p, a, b, base, surprise, target, *_ in records:
        i = int(b)
        P, A, B = (calls[int(r)] for r in (p, a, b))
        t = micros(B["TsTo"])
        times = starts[B["REC"]]
        n = bisect_left(times, t) - bisect_left(times, t - 5000000)
        x, y = micros(A["ICI1"]), micros(A["ICI2"])
        inputs[i] = (
            micros(B["ICI1"]),
            micros(P["ICI1"]),
            micros(P["ICI2"]),
            x,
            t - micros(A["TsTo"]),
            t - micros(P["TsTo"]),
            n,
        )
        cue[i] = (y, (x + y) / 2, y - x, abs(x - y), min(x, y), max(x, y))
        day[i] = d
        reference[i] = (int(base), int(surprise), micros(B["ICI2"]))
        assert reference[i][2] == int(target)
        blocks[B["REC"], A["Whale"], B["Whale"]].append((t, i))

    scales = [20000, 50000, 50000, 50000, 2000000, 5000000, 3]
    adj = {}
    for i, query in inputs.items():

        def distance(j, query=query):
            return sum(
                abs(a - b) * (lcm(*scales) // s) for a, b, s in zip(query, inputs[j], scales)
            )

        pool = [j for j in inputs if day[j] != day[i]]
        near = sorted(pool, key=lambda j: (distance(j), j))[:15]
        assert sorted(reference[j][2] for j in near)[7] == reference[i][0]
        adj[i] = [
            int(2 * (value - sorted(cue[j][k] for j in near)[7])) for k, value in enumerate(cue[i])
        ]
        assert adj[i][0] == 2 * reference[i][1]
    result = defaultdict(list)
    for pairs in blocks.values():
        if len(pairs) > 1:
            ids = [i for _, i in sorted(pairs)]
            for donor, i in zip(ids, ids[1:] + ids[:1]):
                offset = 8 * (reference[i][0] - reference[i][2])
                result[day[i]].append(
                    [abs(offset + a) - abs(offset + b) for a, b in zip(adj[donor], adj[i])]
                )
    return result


def selection(result):
    # Integer scale shared across all dates. Double the score table for each date.
    size = lcm(*(len(rows) for rows in result.values()))
    scores = [[0] * 6]
    for rows in result.values():
        changes = [sum(col) * (size // len(rows)) for col in zip(*rows)]
        scores = [[v + s * w for v, w in zip(total, changes)] for total in scores for s in (1, -1)]
    n = len(scores)

    def ranks(column):
        ordered = sorted(column)
        return [n - bisect_left(ordered, x) for x in column]

    single = list(zip(*(ranks(col) for col in zip(*scores))))
    minimum = list(map(min, single))
    maximum = list(map(max, scores))
    chosen = [r[s.index(max(s))] for s, r in zip(scores, single)]
    columns = [next(zip(*single)), minimum, ranks([-v for v in minimum]), chosen, ranks(maximum)]
    print(
        "observed tails",
        [c[0] for c in columns],
        "flags",
        [bisect_right(sorted(c), n // 20) for c in columns],
        "of",
        n,
    )


if __name__ == "__main__":
    data = read(Path(sys.argv[1]), Path(sys.argv[2]))
    selection(data)
    for omit in sorted(data):
        print("omit", omit, end=" ")
        selection({d: rows for d, rows in data.items() if d != omit})
