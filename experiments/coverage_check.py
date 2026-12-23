"""Verify T-844 distributions via subset inversion, separate from the replay."""
import csv
from collections import Counter, defaultdict
from datetime import date
from math import comb
from fractions import Fraction
import sys


def histogram(older, newer, target, left, right):
    # Count selections that contain no relevant label outside a proposed set.
    labels = sorted((set(older) | set(newer)) & set(target))
    ways, hits = [], []
    for mask in range(1 << len(labels)):
        banned = {v for i, v in enumerate(labels) if not (mask >> i) & 1}
        ways.append(comb(sum(v not in banned for v in older), left) *
                    comb(sum(v not in banned for v in newer), right))
        hits.append(sum(v not in banned and v in labels for v in target))
    total = ways[-1]
    # Subtract all strict subsets to count sets with exactly these labels.
    for i in range(len(labels)):
        bit = 1 << i
        for mask in range(len(ways)):
            if mask & bit:
                ways[mask] -= ways[mask ^ bit]
    assert min(ways) >= 0 and sum(ways) == total
    return Fraction(sum(w for w, k in zip(ways, hits) if 2*k < len(target)), total)


def verify(path, results):
    data = defaultdict(list)
    with open(path, encoding="utf-8-sig") as f:
        for row in csv.reader(f):
            if row[0].isdigit() and 1 <= int(row[0]) <= 4930 and 'NOISE' not in row[13]:
                d, m, y = map(int, row[1].split('/'))
                data[row[15], date(y, m, d)].append(row[13])
    with open(results) as f:
        printed = [s.split() for s in f if len(s.split()) == 9 and len(s.split()[0]) == 1]
    seen = 0
    for (unit, day), t in sorted(data.items()):
        prior = sorted((d for (u, d), v in data.items()
                        if u == unit and d < day and len(v) >= 10), reverse=True)
        if len(prior) < 2:
            continue
        b, a = prior[:2]
        x, y = data[unit, a], data[unit, b]
        info = printed[seen]
        assert info[:5] == list(map(str, (unit, day, a, b, len(t))))
        probs = (histogram(x, y, t, 5, 5), histogram([], y, t, 0, 10),
                 histogram(x+y, [], t, 10, 0), histogram(x, [], t, 10, 0))
        assert info[5:] == [f"{float(z):.9f}" for z in probs]
        seen += 1
    assert seen == len(printed) == 66
    print("verified", 4*seen, "unit-day risks")


if __name__ == "__main__":
    verify(*sys.argv[1:])
