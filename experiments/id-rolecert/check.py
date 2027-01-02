"""Enumerate legal completions, then merge exact-cost fronts in pairs."""
import runpy
import sys
from collections import Counter
from pathlib import Path


def fronts(scores):
    n = len(scores).bit_length() - 1
    assert len(scores) == 1 << n
    swaps = [float('-inf')] * (n + 1)
    locks = [float('inf')] * (n + 1)
    for free, value in enumerate(scores):
        count = free.bit_count()
        swaps[count] = max(swaps[count], float(value))
        worst = float(scores[0])
        mask = free
        while mask:
            worst = max(worst, float(scores[mask]))
            mask = (mask - 1) & free
        locks[n - count] = min(locks[n - count], worst)
    assert locks[-1] == swaps[0] and locks[0] == max(swaps)
    return swaps, locks


def merge(a, b, best):
    cells = [[] for _ in range(len(a) + len(b) - 1)]
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            cells[i + j].append(x + y)
    return [best(cell) for cell in cells]


def report(label, scenes, pooled=False):
    totals = Counter()
    for day, n, _ in scenes:
        totals[day] += n
    for index, (action, best) in enumerate([('swap', max), ('lock', min)]):
        work = []
        for day, _, pair in scenes:
            denom = sum(totals.values()) if pooled else totals[day] * len(totals)
            work.append([x / denom for x in pair[index]])
        while len(work) > 1:
            work = [merge(a, b, best) for a, b in zip(work[::2], work[1::2])] + (
                work[-1:] if len(work) % 2 else [])
        values, = work
        direction = 1 if action == 'swap' else -1
        k = next((i for i, x in enumerate(values) if direction*x > 1e-10), None)
        def fmt(i):
            return 'NA' if i is None else format(values[i], '.12f')
        print(label, len(totals), sum(totals.values()), len(values)-1, action,
              fmt(0), k, fmt(k-1 if k else None), fmt(k))


if __name__ == "__main__":
    helper = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).with_name('maps.py')
    scenes = [(d, n, fronts(scores)) for d, n, scores in
              runpy.run_path(str(helper))['load'](Path(sys.argv[1]))]
    print('weight dates targets pairs action zero budget previous reached')
    report('dates', scenes)
    report('targets', scenes, True)
    for d in sorted({s[0] for s in scenes}):
        report(f'omit-{d}', [s for s in scenes if s[0] != d])
