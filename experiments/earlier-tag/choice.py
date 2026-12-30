"""T-4014. Exact sensitivity to choosing the click once per linked call."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from math import lcm
from pathlib import Path
import runpy
import sys

import numpy as np

s = runpy.run_path(str(Path(__file__).with_name("score.py")))


def components():
    parent = {}

    def find(i):
        parent.setdefault(i, i)
        while i != parent[i]:
            i = parent[i]
        return i

    for row in s["read"](s["LINKS"]):
        if row["table"] == "S19A":
            a, b = find(int(row["line"])), find(int(row["other_line"]))
            parent[max(a, b)] = min(a, b)
    return {i: find(i) for i in parent}


def build(cases, by_call):
    ids = {}
    table = []
    for row in cases:
        part = row["section"]
        bits = [1 << ids.setdefault((by_call[e[0]] if by_call else e), len(ids))
                for _, e, _, _ in part]
        scores = {}
        for pattern in product([0, 1], repeat=3):
            mask = sum(set(b for b, choice in zip(bits, pattern) if choice))
            if [bool(mask & b) for b in bits] != list(pattern):
                continue
            t, u = [[event[col][idx] for event, idx in zip(part, pattern)]
                    for col in [2, 3]]
            if not (t[0] < t[1] < t[2] and u[0] < u[1] < u[2]):
                continue
            y = s["timing"](t, u)[0]
            shifted, observed, later = (2*s["score"](row["X"][0, :3], y)).astype(int)
            value = int(observed)
            gain = int(2*observed-shifted-later)
            # Maximize each coordinate separately. Every witness is a bit mask.
            scores[mask] = (value, -value, gain, -gain)
        table.append((sum(set(bits)), scores))
    return table, len(ids)


def update(out, key, candidates):
    if key not in out:
        out[key] = candidates
    else:
        out[key] = tuple(map(max, out[key], candidates))


def maxima(table, n):
    # Key = assignments still needed by later triples, number of second calls.
    later = [0]
    for scope, _ in table[::-1]:
        later.append(later[-1] | scope)
    state = {(0, 0): ((0, 0),)*4}
    seen = 0
    for j, (scope, lookup) in enumerate(table):
        nxt = {}
        shared = scope & seen
        for (bits, cost), record in state.items():
            for value, score in lookup.items():
                if (bits ^ value) & shared:
                    continue
                key = ((bits | value) & later[-2-j], cost+(value & ~seen).bit_count())
                cand = tuple((best+gain, witness | value)
                             for (best, witness), gain in zip(record, score))
                update(nxt, key, cand)
        state = nxt
        seen |= scope
    assert seen == (1 << n)-1
    results = {cost: values for (bits, cost), values in state.items()}
    for cost, values in results.items():
        for k, (best, mask) in enumerate(values):
            assert mask.bit_count() == cost
            assert sum(scores[mask & active][k] for active, scores in table) == best
    for mask in (0, seen):
        for k in range(4):
            assert results[mask.bit_count()][k][0] == sum(
                scores[mask & active][k] for active, scores in table)
    return {cost: tuple(x[0] for x in values) for cost, values in results.items()}


def brute(table, n, scores):
    full = {}
    for mask in range(1 << n):
        try:
            contrib = [lookup[mask & bits] for bits, lookup in table]
        except KeyError:
            continue
        update(full, mask.bit_count(), tuple(map(sum, zip(*contrib))))
    assert scores == full


def combine(panels, omit=None):
    selected = [v for d, v in panels.items() if d != omit]
    den = lcm(*(n for n, _ in selected))
    answers = {0: (0, 0, 0, 0)}
    for n, scores in selected:
        merged = {}
        for p, value in answers.items():
            for q, extra in scores.items():
                update(merged, p+q, tuple(x+y*(den//n) for x, y in zip(value, extra)))
        answers = merged
    weight = 2*den*len(selected)
    return {cost: tuple(F(z, w) for z, w in zip(values, (weight, weight, 2*weight, 2*weight)))
            for cost, values in sorted(answers.items())}


def show(panel, omit):
    result = combine(panel, omit)
    goals = (F(3, 5), -F(1, 2), F(1, 20), F(0))
    needed = [next((k for k, v in result.items() if v[j] >= limit), None)
              for j, limit in enumerate(goals)]
    best = tuple(map(max, zip(*result.values())))
    summary = [-best[1], best[0], -best[3], best[2]]
    print("omit", omit, "threshold costs", *needed, "ranges",
          *(f"{float(x):.6f}" for x in summary))
    return result


def run(rows, labels):
    daily = defaultdict(list)
    for row in rows:
        daily[row["date"]].append(row)
    panels, unshared = {}, []
    print("units", "connected calls" if labels else "separate links")
    for day, cases in sorted(daily.items()):
        if len(cases) < 5:
            continue
        table, n = build(cases, labels)
        result = maxima(table, n)
        if n <= 20:
            brute(table, n, result)
        panels[day] = (len(cases), result)
        high, neg = (sum(max(v[k] for v in lookup.values()) for _, lookup in table)
                     for k in (0, 1))
        unshared.append([-neg/(2*len(cases)), high/(2*len(cases))])
        print(day, "triples", len(cases), "units", n, "all first", result[0][0],
              "all second", result[n][0], "twice agreements")
        for j, key in enumerate(("first", "second")):
            expected = sum(2*s["score"](row["X"][0, 1], row["sign" if j == 0 else "later"])
                           for row in cases)
            assert expected == result[j*n][0]
    print("independent triple endpoints", *np.mean(unshared, axis=0))
    total = show(panels, None)
    for day in panels:
        show(panels, day)
    print("checked witnesses, agreement/gain at both constants",
          total[0][0], total[0][2], total[max(total)][0], total[max(total)][2])


if __name__ == "__main__":
    data = s["calculate"](Path(sys.argv[1]))
    run(data, components())
    run(data, None)
