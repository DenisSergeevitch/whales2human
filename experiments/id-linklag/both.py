"""Enumerate eligible alignments once, then mask deletions on both sides."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from decimal import Decimal as D
from itertools import accumulate, combinations, product
from pathlib import Path
import runpy
import sys

drop = runpy.run_path(str(Path(__file__).with_name('drop.py')))
near = drop['near']
positions = range(5)


def indexed(rows, tag, k):
    for key, row in rows.items():
        if row.tag != tag:
            continue
        ticks = tuple(accumulate(row.gaps, initial=near['elapsed'](row)))
        for indices in combinations(range(len(ticks)), k):
            allowed = tuple(i for i in positions if min(i, len(ticks)-1) not in indices)
            if allowed:
                yield tuple(ticks[i] for i in indices), key, allowed


def edges(rows, day, k):
    b_rows = sorted(indexed(rows, day+'b', k))
    starts = [marks[0] for marks, _, _ in b_rows]
    hits = defaultdict(set)
    for a, left, keep_a in indexed(rows, day+'a', k):
        t = drop['stamp'](a[0], 0, day)
        lo = bisect_left(starts, t-D('.1'))
        hi = bisect_right(starts, t+D('.1'))
        for b, right, keep_b in b_rows[lo:hi]:
            shifts = [x-y for x, y in zip(a, b)]
            if max(shifts)-min(shifts) <= D('.001'):
                for i, j in product(keep_a, keep_b):
                    hits[0, left, i, j].add(right)
                    hits[1, right, i, j].add(left)
    return hits


def main(path):
    rows, refs = near['catalog'](path)
    passed = True
    print('day query losses k trials correct wrong abstain hidden_issue always pairs')
    for day in near['clock']:
        pairs = [p for p in refs if rows[p[0]].tag[:-1] == day]
        graph = {k: edges(rows, day, k) for k in (4, 3)}
        for side, same in product((0, 1), (False, True)):
            cases = [(i, j) for i, j in product(positions, repeat=2) if (i == j) == same]
            wins = []
            for k, hits in graph.items():
                counts = Counter()
                for pair in pairs:
                    q, ref = pair[side], pair[1-side]
                    always = True
                    for i, j in cases:
                        offers = hits.get((side, q, i, j), set())
                        if offers == {ref}:
                            counts['correct'] += 1
                        else:
                            always = False
                            counts['wrong' if len(offers) == 1 else 'abstain'] += 1
                        counts['hidden'] += len(offers-{ref}) == 1
                    counts['always'] += always
                n = len(pairs)*len(cases)
                print(day, 'AB'[side], 'same' if same else 'different', k, n,
                      *(counts[j] for j in ('correct','wrong','abstain','hidden','always')), len(pairs))
                wins.append(counts['correct'])
                if k == 3:
                    passed &= counts['wrong'] == counts['hidden'] == 0
            passed &= 2*(wins[1]-wins[0]) >= (0 if same else n)
    print('pass', passed)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
