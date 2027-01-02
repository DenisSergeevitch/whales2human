"""T-4910. Retrospective replay of the 28 December T-4410 review search."""
from collections import Counter
from itertools import combinations
from pathlib import Path
from random import Random
from statistics import mean
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "caller-permutations")]
from paircheck import check
import direct
import sample as s
import search


def propose(rows, floor):
    whole, labels, encode = search.objective(rows)
    subset, compare, _ = search.objective(rows, retain=floor)
    assert labels == compare
    ids = encode([r.name for r in rows])
    edges = [p for block in s.groups(rows, False) for p in combinations(block, 2)]
    rng = Random(4410)

    def score():
        b = subset(ids)
        if b == float("inf"):
            return b
        a = whole(ids)
        return max(a, b) + min(a, b) / 4

    best = score()
    moves = tried = 0
    for _ in range(3):
        old = moves
        rng.shuffle(edges)
        for i, j in edges:
            if ids[i] == ids[j]:
                continue
            ids[i], ids[j] = ids[j], ids[i]
            value = score()
            tried += 1
            if value < best - 1e-10:
                moves += 1
                best = value
            else:
                ids[i], ids[j] = ids[j], ids[i]
            if tried == 80000:
                break
        if moves == old or tried == 80000:
            break
    print("floor, tried, accepted", floor, tried, moves, flush=True)
    return [labels[i] for i in ids]


def report(rows, names, daily=False):
    old = [r.name for r in rows]
    s.valid(rows, names, False)
    base, _ = check(rows, old)
    new, slopes = check(rows, names)
    common = base.keys() & new.keys()
    tables = [base, new, {i: base[i] for i in common}, {i: new[i] for i in common}]
    print("changed, old, new, common", sum(a != b for a, b in zip(old, names)),
          len(base), len(new), len(common))
    days, values = zip(*(direct.average(rows, table) for table in tables))
    print("dates old, new, common", *days[:3])
    print("new slope", f"{float(slopes[None]):+.9f}")
    print("gains old, new, old common, new common", *(f"{float(v):+.9f}" for v in values))
    if daily:
        print("rank size quota_distance old new common gain_old gain_new old_common new_common")
        totals = [[] for _ in tables]
        for rank, d in enumerate(sorted({r.day for r in rows}), 1):
            group = [i for i, r in enumerate(rows) if r.day == d]
            diff = Counter(old[i] for i in group)
            diff.subtract(names[i] for i in group)
            dist = sum(map(abs, diff.values()))
            assert dist == 0
            local = [[tab[i] for i in group if i in tab] for tab in tables]
            parts = []
            for vals, cum in zip(local, totals):
                parts.append(mean(vals)*10**9//1 if vals else ".")
                if vals:
                    cum.append(mean(vals))
            print(rank, len(group), dist, *map(len, local[:3]), *parts)
        assert tuple(mean(v) for v in totals) == values
    return values[1] < 0 and values[2] > 0 and values[3] < 0, days, len(common), base


def trial(rows, floor):
    labels = propose(rows, floor)
    passed, days, kept, base = report(rows, labels, daily=True)
    assert days[2] == days[0] and 100*kept >= floor*len(base)
    sizes = Counter(rows[i].day for i in base)
    omit = min(sizes, key=lambda d: (-sizes[d], d))
    print("Witness", passed, "then remove largest original scored day and refit")
    part = [(r, n) for r, n in zip(rows, labels) if r.day != omit]
    report(*map(list, zip(*part)))
    return passed


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    for key, rows in s.inputs():
        print(key, "original T-4410 assignment starting at observed labels")
        report(rows, search.swaps(rows, False, original=True), daily=True)
        print(key, "joint objective")
        if not trial(rows, 90):
            trial(rows, 70)
        trial(rows, 100)
