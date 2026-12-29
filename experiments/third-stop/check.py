"""Recount independently in integer ticks, using lists of marked events per block."""

import csv
import hashlib
import json
import sys
from bisect import bisect_left, bisect_right
from fractions import Fraction
from itertools import accumulate
from pathlib import Path

MS = 10**18
TAGS = {"sw061b", "sw078a", "sw085a", "sw090a", "sw106a", "sw114a", "sw119a"}


def ticks(value):
    exact = Fraction(value) * MS * 1000
    assert exact.denominator == 1
    return int(exact)


def recount(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != (
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    ):
        raise ValueError("Check input version")
    with path.open() as stream:
        raw = dict(enumerate(csv.DictReader(stream), start=2))
    role, clicks, blocks = {}, {}, {}
    incomplete = set()
    for i, row in raw.items():
        tag = row["Tag"].lower()
        if tag in TAGS:
            blocks.setdefault((tag, row["REC"], int(row["Bout"])), []).append(i)
            role[i] = int(row["Whale"])
            data = [ticks(row["TsTo"])]
            for j in range(1, int(row["nClicks"])):
                v = row.get("ICI" + str(j))
                if not v or ticks(v) <= 0:
                    incomplete.add(i)
                    break
                data.append(ticks(v))
            clicks[i] = list(accumulate(data))
    start = {i: marks[0] for i, marks in clicks.items()}
    for (tag, _, _), ids in blocks.items():
        yield from block_cases(tag, ids, start, clicks, role, incomplete)


def block_cases(tag, ids, start, clicks, role, incomplete):
    ids.sort(key=lambda i: (start[i], i))
    events = sorted((t, i, j) for i in ids for j, t in enumerate(clicks[i]))
    times = [u for u, _, _ in events]
    histories = {}
    for i in ids:
        freq = {}
        for j in ids:
            if role[j] != role[i] and 0 < start[i] - start[j] <= 30000 * MS:
                freq.setdefault(role[j], []).append(start[j])
        if freq:
            a = min(freq, key=lambda n: (-len(freq[n]), -max(freq[n]), n))
            if len(freq[a]) >= 2:
                histories[i] = a, min(freq, key=lambda n: (-max(freq[n]), n)), set(freq)

    def evaluate(i, time, cue=None):
        if i not in histories or any(
            start[i] <= start[j] <= time for j in ids if j not in (cue, i)
        ):
            return None
        marks = clicks[i]
        k = bisect_right(marks, time)
        if k not in (2, 3, 4) or not 35 * MS <= time - marks[k - 1] <= 350 * MS:
            return None
        delta = [marks[j] - marks[j - 1] for j in range(1, k)]
        if min(delta) < 15 * MS or max(delta) > 600 * MS:
            return None
        query = [(i, u) for u in marks[:k]]
        if cue:
            query.append((cue, time))
        for source, u in query:
            lo = bisect_left(times, u - 2 * MS)
            hi = bisect_right(times, min(time, u + 2 * MS))
            for _, other, index in events[lo:hi]:
                if source != other and (other != cue or index != 0):
                    return None
        stop = int(bisect_right(marks, marks[k - 1] + 600 * MS) == k)
        return k, time - start[i], time - marks[k - 1], delta[-1], stop

    def compatible(first, second):
        return all(
            abs(first[j] - second[j]) <= limit * MS for j, limit in enumerate([0, 250, 100, 50])
        )

    for offset in (0, -2, 2):
        trials = {}
        for j in ids[1:]:
            t = start[j] + MS * offset
            i = ids[ids.index(j) - 1]
            if start[i] >= t or role[i] == role[j]:
                continue
            info = evaluate(i, t, j)
            if info:
                trials[i] = (j, info)
        order = list(trials)
        for i, after in zip(order, order[1:] + order[:1]):
            j, info = trials[i]
            k, _, wait, _, stop = info
            a, l, roster = histories[i]
            r = {
                "tag": tag,
                "b": i,
                "x": j,
                "k": k,
                "a": a,
                "l": l,
                "entrant": role[j],
                "outside": int(role[j] != a),
                "switch": int(role[j] != l),
                "absent": int(role[j] not in roster),
                "y": stop,
                "shifted": int(role[trials[after][0]] != a),
                "shared": min(abs(u - v) for u in clicks[i] for v in clicks[j]) <= 2 * MS,
                "damaged": bool(incomplete.intersection(ids)),
            }
            if offset == 0 and role[j] != a:
                for key in ["repeat", "mock"]:
                    weak, strict = [], []
                    for n in sorted(histories):
                        if n == i or role[n] != role[i] or histories[n][0] != a:
                            continue
                        if key == "repeat":
                            if n not in trials or role[trials[n][0]] != a:
                                continue
                            alt = trials[n][1]
                        elif len(clicks[n]) >= k:
                            alt = evaluate(n, clicks[n][k - 1] + wait)
                        else:
                            continue
                        if alt and alt[0] == k:
                            weak.append(n)
                            if compatible(info, alt):
                                strict.append((n, alt[-1]))
                    r[key + "_weak"], r[key] = weak, strict
            yield offset, r


if __name__ == "__main__":
    for shift, record in recount(Path(sys.argv[1])):
        print(shift, json.dumps(record, sort_keys=True))
