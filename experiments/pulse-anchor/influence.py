"""Descriptive refits with one or two earlier series omitted, measured in ticks."""
from collections import Counter
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from statistics import mean, median
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from prior import calc, sample

TARGET = (2185, 2187)
LATE = set(range(2193, 2208))


def eligible(data):
    values = {}
    for row, paired in data.items():
        cols = [[p[i] for p in paired if p[i] is not None] for i in range(2)]
        if min(map(len, cols)) >= 3:
            values[row] = tuple(map(median, cols))
    return values


def same(result, rows, k):
    a, b = result
    return {r for r in rows if a[r][3][k-1] == b[r][3][k-1]}


def report(label, result, rows):
    a, b = result
    print(label, len(rows), 'agree k2 k3', *(len(same(result, rows, k)) for k in (2, 3)),
          'joint middle', sorted(i for i in rows if a[i][3][2] == b[i][3][2] == 2))
    for i, view in enumerate(result):
        print('ab'[i], 'offset k2 k3', *(f'{mean(view[r][2][j] for r in rows):.6f}'
                                        for j in (1, 4, 5)))
    for k in (2, 3):
        print('discordant', k, sorted(rows-same(result, rows, k)))


def describe(label, records):
    print(label, len(records), 'support counts', sorted(Counter(v[0] for v in records.values()).items()))
    for k in (2, 3):
        for unit in ('count', 'share'):
            scores = {pair: (Fraction(v[k-1], v[0]) if unit == 'share' else v[k-1])
                      for pair, v in records.items()}
            target = scores[TARGET]
            ties = [pair for pair in scores if scores[pair] == target]
            print(k, unit, 'range', min(scores.values()), max(scores.values()),
                  'target', target, 'better', sum(z > target for z in scores.values()),
                  'tied incl target', len(ties))
            print('  ties', ties)
            if unit == 'count':
                print('  histogram', sorted(Counter(scores.values()).items()))


def run(q, times, values):
    def refit(drop):
        return calc(q, times, {r: z for r, z in values.items() if r not in drop})

    original = refit(())
    scored = set(original[0]) & set(original[1])
    early = {r for r in values if all(a < b for a, b in zip(times[r][1], times[min(LATE)][0]))}
    assert LATE <= scored and early.isdisjoint(LATE)
    print('linked eligible scored early', len(q), len(values), len(scored), len(early))
    print('largest absolute between-view gaps in ticks', sorted(
          [(abs(a-b), i) for i, (a, b) in values.items()], reverse=True)[:2])
    report('original all', original, scored)
    selected = refit(TARGET)
    shared = scored & set(selected[0]) & set(selected[1])
    print('common', sorted(shared))
    report('original common', original, shared)
    report('refit common', selected, shared)
    for drop in [(), (2185,), (2187,), TARGET]:
        out = refit(drop)
        assert LATE <= set(out[0]) & set(out[1])
        report('late '+str(drop), out, LATE)

    def compare(result, rows):
        assert rows
        return (len(rows), *(len(same(result, rows, k))-len(same(original, rows, k))
                             for k in (2, 3)))

    all_pairs, active, late = {}, {}, {}
    for pair in combinations(sorted(values), 2):
        result = refit(pair)
        common = scored & set(result[0]) & set(result[1])
        all_pairs[pair] = compare(result, common)
        if scored.issuperset(pair):
            active[pair] = all_pairs[pair]
        if early.issuperset(pair) and LATE <= common:
            late[pair] = compare(result, LATE)
    describe('all', all_pairs)
    describe('scored only', active)
    print('unscorable on late', len(early)*(len(early)-1)//2-len(late))
    describe('late', late)


if __name__ == '__main__':
    for start, quarters, clocks, raw in sample(Path(sys.argv[1])):
        if start == 2173:
            run(quarters, clocks, eligible(raw))
