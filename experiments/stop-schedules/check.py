"""Exact tails for fixed companion times on the original nine dates."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache
from itertools import accumulate, permutations
from math import factorial, lcm
from pathlib import Path
from runpy import run_path

# This separate raw-data reconstruction verifies both files and prints T-1799.
r = run_path(str(Path(__file__).resolve().parents[1] / "known-stop" / "recount.py"))
kept = r["kept"]
links = defaultdict(lambda: defaultdict(list))
for date, offsets in r["SETS"]:
    for a, b in permutations(offsets, 2):
        for start, end in kept[a]:
            if not r["span"](date, offsets, a, start, end):
                continue
            for i, (s, e) in enumerate(kept[b]):
                lag = s - start + (offsets[b] - offsets[a])
                if (len(kept[b]) >= 2 and 180 <= lag < 900
                        and r["span"](date, offsets, b, s, e)):
                    links[b][i].append(end - start - lag)

# A common denominator turns sums of inverse risk counts into integer scores.
unit = lcm(*range(1, max(len(kept[b]) for b in links) + 1))
lags = [kept[b][i][1] - kept[b][i][0] - h
        for b in links for i, ages in links[b].items() for h in ages]
print("links, distinct B runs, before, after, late:", len(lags), sum(map(len, links.values())),
      sum(-600 <= x < 0 for x in lags), sum(0 <= x < 600 for x in lags),
      sum(480.2 < x < 600 for x in lags))


def distribution(tag):
    slots = links[tag]
    marks = r["found"][tag][0]
    runs = kept[tag]
    cap = [marks[bisect_right(marks, e)] - s - 480 + 1e-6 for s, e in runs]
    lengths = sorted((e - s for s, e in runs), reverse=True)
    n = len(lengths)

    def score(i, y):
        values = []
        for left in (-600, 0):
            def hits(x):
                return sum(h + left <= x < h + left + 600 for h in slots[i])
            ref = sum(hits(x) * (unit // sum(z >= x for z in lengths))
                      for x in lengths if x <= y)
            values.append(hits(y) * unit - ref)
        return values

    observed = [0, 0]
    for i in slots:
        start, end = runs[i]
        observed = [x + y for x, y in zip(observed, score(i, end - start))]

    # Deal the longest remaining duration first. Every already used slot
    # could also accept it. Only slots with links need distinct identities.
    other = [c for i, c in enumerate(cap) if i not in slots]

    @cache
    def ways(k, free):
        if k == n:
            return Counter({(0, 0): 1})
        x = lengths[k]
        unused = sum(c >= x for c in other) - (k - len(slots) + len(free))
        result = Counter()
        if unused:
            for key, count in ways(k + 1, free).items():
                result[key] += unused * count
        for i in free:
            if x <= cap[i]:
                before, after = score(i, x)
                for (u, v), count in ways(k + 1, free - {i}).items():
                    result[u + before, v + after] += count
        return result

    freq = ways(0, frozenset(slots))
    print(tag, len(slots), sum(map(len, slots.values())), freq.total(), factorial(n))
    return observed, freq


def tail(marginals, threshold):
    # Split the tags in two. Count score pairs reaching the target by rank.
    halves = [Counter({0: 1}), Counter({0: 1})]
    for hist in sorted(marginals, key=len, reverse=True):
        halves.sort(key=len)
        out = Counter()
        for x, n in halves[0].items():
            for y, m in hist.items():
                out[x + y] += n * m
        halves[0] = out
    left, right = halves
    keys = sorted(right)
    below = list(accumulate((right[y] for y in keys), initial=0))
    misses = sum(n * below[bisect_left(keys, threshold - x)] for x, n in left.items())
    return 1 - Fraction(misses, left.total() * right.total())


print("tag B-runs links feasible unrestricted")
results = {b: distribution(b) for b in sorted(links)}
share = Fraction(1)
for tag, (_, freq) in results.items():
    share *= Fraction(freq.total(), factorial(len(kept[tag])))
print("feasible share", share, float(share))
for a, b, name in [(1, 0, "before"), (0, 1, "after"), (1, 1, "pooled"), (-1, 1, "after minus before")]:
    total, parts = 0, []
    for (before, after), freq in results.values():
        total += a * before + b * after
        hist = Counter()
        for (u, v), count in freq.items():
            hist[a * u + b * v] += count
        parts.append(hist)
    p = tail(parts, total)
    print(name, "observed", total / unit, "exact tail", p, float(p))
