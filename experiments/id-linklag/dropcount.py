"""Recount missing positions by indexing all offer quartets on their first gap."""
from bisect import bisect_left, bisect_right
from decimal import Decimal as D
from itertools import accumulate, combinations
from pathlib import Path
import runpy
import sys


def marks(row):
    t = row.start
    if row.tag == 'sw091a' and t > 6432:
        t += D('11.23')
    return tuple(accumulate(row.gaps, initial=t))


def classify(query, index, gaps, side, line):
    t0, offset, rate = line

    def inside(t):
        a, b = (query[0], t) if side == 0 else (t, query[0])
        return abs((a-b-offset)*1000000-rate*(a-t0)) <= 100000

    first = query[1]-query[0]
    lo = bisect_left(gaps, first-D('.001'))
    hi = bisect_right(gaps, first+D('.001'))
    observed, aligned = set(), set()
    for _, offer, start, quartet in index[lo:hi]:
        differences = [a-b for a, b in zip(query, quartet, strict=True)]
        if max(differences)-min(differences) <= D('.001'):
            if inside(start):
                observed.add(offer)
            if inside(quartet[0]):
                aligned.add(offer)
    return observed, aligned


def recount(day, side):
    line = tuple(map(D, near['clock'][day]))
    index = sorted((v[1]-v[0], i, times[i][0], v)
                   for i, r in rows.items() if r.tag == day+'ba'[side]
                   for v in combinations(times[i], 4))
    gaps = [item[0] for item in index]
    pairs = [(e[side], e[1-side]) for e in refs if rows[e[0]].tag == day+'a']
    kept = [[set() for _ in range(5)] for _ in range(2)]
    for k in range(5):
        stats = [[0]*4 for _ in range(2)]
        for q, ref in pairs:
            partial = times[q][:k]+times[q][k+1:]
            for method, options in enumerate(classify(partial, index, gaps, side, line)):
                c = stats[method]
                if options == {ref}:
                    kept[method][k].add(q)
                    c[0] += 1
                elif len(options) == 1:
                    c[1] += 1
                else:
                    c[2] += 1
                c[3] += len(options - {ref}) == 1
        print(day, 'AB'[side], k+1, len(pairs), *stats[0], *stats[1])
    print(day, 'AB'[side], 'every', len(pairs), *(len(set.intersection(*s)) for s in kept))


near = runpy.run_path(str(Path(__file__).with_name('near.py')))
rows, refs = near['catalog'](Path(sys.argv[1]))
times = {i: marks(row) for i, row in rows.items()}
print('day side position n observed_ok other hold hidden aligned_ok other hold hidden')
print('day side every n observed_ok aligned_ok')
for day in near['clock']:
    for side in (0, 1):
        recount(day, side)
