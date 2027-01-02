"""Count distinct row alternatives using triple spacings on the full deployment."""
from bisect import bisect_left, bisect_right
from collections import defaultdict
from decimal import Decimal as D
from itertools import accumulate, combinations, product
from pathlib import Path
import runpy
import sys


def triples(tag):
    for key, row in rows.items():
        if row.tag != tag:
            continue
        t = tuple(accumulate(row.gaps, initial=near['elapsed'](row)))
        for indices in combinations(range(len(t)), 3):
            survive = [p for p in range(5) if min(p, len(t)-1) not in indices]
            if survive:
                a, b, c = (t[i] for i in indices)
                yield b-a, c-a, a, key, survive


def match(day):
    tol = D('.001')
    t0, base, ppm = map(D, near['clock'][day])
    right = sorted(triples(day+'b'))
    gaps = [r[0] for r in right]
    gated, free = defaultdict(set), defaultdict(set)
    for x, y, a, i, active in triples(day+'a'):
        pred = a-base-(a-t0)*ppm/1000000
        lo, hi = bisect_left(gaps, x-tol), bisect_right(gaps, x+tol)
        for u, v, b, j, other in right[lo:hi]:
            # Subtracting the first shift gives the same width.
            if max(0, x-u, y-v)-min(0, x-u, y-v) > tol:
                continue
            inside = abs(pred-b) <= D('.100')
            for pos in product(active, other):
                free[i, pos].add(j)
                free[j, pos].add(i)
                if inside:
                    gated[i, pos].add(j)
                    gated[j, pos].add(i)
    return gated, free


def score(graph, pairs, cases):
    empty = multi = correct = wrong = hidden = every = 0
    for q, ref in pairs:
        wins = 0
        for pos in cases:
            pool = graph[q, pos]
            empty += not pool
            multi += len(pool) > 1
            wins += pool == {ref}
            wrong += len(pool) == 1 and ref not in pool
            hidden += len(pool-{ref}) == 1
        correct += wins
        every += wins == len(cases)
    n = len(pairs)*len(cases)
    assert empty+multi+correct+wrong == n
    return n, empty, multi, correct, wrong, hidden, every


near = runpy.run_path(str(Path(__file__).with_name('near.py')))
rows, refs = near['catalog'](Path(sys.argv[1]))
print('day side loss clock n empty multi correct wrong hidden every')
for day in near['clock']:
    gated, free = match(day)
    for side in 'AB':
        pairs = [(a, b) if side == 'A' else (b, a) for a, b in refs if rows[a].tag == day+'a']
        for equal in (False, True):
            cases = [(i, j) for i in range(5) for j in range(5) if (i == j) == equal]
            for label, graph in [('line', gated), ('free', free)]:
                print(day, side, 'equal' if equal else 'different', label, *score(graph, pairs, cases))
