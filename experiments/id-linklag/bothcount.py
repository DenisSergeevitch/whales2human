"""Recount all systematic deletions by marking which alignments survive."""
from bisect import bisect_left, bisect_right
from collections import defaultdict
from decimal import Decimal as D
from itertools import accumulate, combinations, product
from pathlib import Path
import runpy
import sys


def subsequences(tag, k):
    for i, row in rows.items():
        if row.tag != tag:
            continue
        times = tuple(accumulate(row.gaps, initial=near['elapsed'](row)))
        n = len(times)
        for indices in combinations(range(n), k):
            alive = [p for p in range(5) if min(p, n-1) not in indices]
            if alive:
                yield i, tuple(times[j] for j in indices), alive


def offers(day, k):
    anchor, base, ppm = map(D, near['clock'][day])
    right = sorted(subsequences(day+'b', k), key=lambda x: x[1][0])
    starts = [item[1][0] for item in right]
    available = defaultdict(set)
    for a, x, left in subsequences(day+'a', k):
        pred = x[0]-base-(x[0]-anchor)*ppm/1000000
        lo = bisect_left(starts, pred-D('.100'))
        hi = bisect_right(starts, pred+D('.100'))
        for b, y, keep in right[lo:hi]:
            lag = [u-v for u, v in zip(x, y, strict=True)]
            if max(lag)-min(lag) <= D('.001'):
                available[a, b].update(product(left, keep))
    neighbors = defaultdict(set)
    for (a, b), scenarios in available.items():
        for ij in scenarios:
            neighbors[a, ij].add(b)
            neighbors[b, ij].add(a)
    return neighbors


def score(pairs, options, scenarios):
    correct = wrong = hidden = every = 0
    for q, ref in pairs:
        wins = 0
        for ij in scenarios:
            chosen = options[q, ij]
            wins += chosen == {ref}
            wrong += len(chosen) == 1 and ref not in chosen
            hidden += len(chosen-{ref}) == 1
        correct += wins
        every += wins == len(scenarios)
    n = len(pairs)*len(scenarios)
    return n, correct, wrong, n-correct-wrong, hidden, every


near = runpy.run_path(str(Path(__file__).with_name('near.py')))
rows, refs = near['catalog'](Path(sys.argv[1]))
print('day side stratum k queries trials correct wrong withheld hidden every')
passed = True
for day in near['clock']:
    graphs = {k: offers(day, k) for k in (4, 3)}
    for side in 'AB':
        pairs = [(a, b) if side == 'A' else (b, a) for a, b in refs if rows[a].tag == day+'a']
        for equal in (False, True):
            scenarios = [(i, j) for i in range(5) for j in range(5) if (i == j) == equal]
            wins = []
            for k, options in graphs.items():
                result = score(pairs, options, scenarios)
                print(day, side, 'equal' if equal else 'different', k, len(pairs), *result)
                wins.append(result[1])
            n, correct, wrong, withheld, hidden, every = result
            passed &= 2*(wins[1]-wins[0]) >= (0 if equal else n) and wrong == hidden == 0
print('pass', passed)
