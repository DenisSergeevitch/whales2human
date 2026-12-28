"""Verify reciprocal errors by direct deletion and by column blockers."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
from pathlib import Path
import runpy
import numpy as np


def check(matrix, i):
    n = len(matrix)
    rivals = [k for k in range(n) if k != i and matrix[i][k]]
    others = set(range(n)) - {i}
    if len(rivals) != 1:
        label, releases = 'ineligible', set()
    else:
        k, = rivals
        blockers = {j for j in others if matrix[j][k]}
        label = ('one' if len(blockers)==1 else 'many') + ('_owner' if k in blockers else '_other')
        if not blockers:
            label = 'persistent'
        releases = others if not blockers else blockers if len(blockers)==1 else set()

    # Directly construct the rectangular list, removing the designated column.
    reduced = [r[:i]+r[i+1:] for r in matrix]
    row = reduced[i]
    def accepts(rows):
        return sum(row)==1 and sum(r[row.index(1)] for r in rows)==1
    assert accepts(reduced) == (label=='persistent')
    for j in others:
        assert accepts(reduced[:j]+reduced[j+1:]) == (j in releases)
    return label, Fraction(len(releases), n-1)


def exhaustive():
    matrices = deletions = 0
    for n in range(2,5):
        for matrix in product(list(product((0,1), repeat=n)), repeat=n):
            matrices += 1
            for i in range(n):
                check(matrix, i)
                deletions += n-1
    print('matrices, query and row deletions', matrices, deletions)


def run():
    score = runpy.run_path(str(Path(__file__).with_name('score.py')))
    counts, weights = defaultdict(Counter), defaultdict(Counter)
    for day,b,ms,d in score['panels']():
        for h in (1,2,3):
            matrix = []
            for row in d:
                _, pred = score['parent']['surface'](b,row,h,ms,True)
                matrix.append(tuple(np.any(abs(pred[:,None]-d[:,h]) <= 2.5,axis=0).tolist()))
            for i in range(len(d)):
                label, weight = check(matrix,i)
                counts[day][label] += 1
                weights[day][label] += weight
    labels = 'persistent one_owner one_other many_owner many_other'.split()
    dates = sorted(counts)
    counts['all'] = sum(counts.values(), Counter())
    weights['all'] = sum(weights.values(), Counter())
    assert sum(counts['all'].values()) == 825
    print('date queries', *labels, 'owner_added other_added total_expected')
    for day in dates + ['all']:
        c,w = counts[day],weights[day]
        print(day, sum(c.values()), *(c[k] for k in labels),
              w['one_owner'], w['one_other'], sum(w.values()))
    print('equal-date rates: persistent, owner added, other added, total')
    rates = [sum(weights[d][k]/Fraction(sum(counts[d].values())) for d in dates)/len(dates)
             for k in labels[:3]]
    print(*(f'{float(v):.8f}' for v in rates+[sum(rates)]))


if __name__ == '__main__':
    exhaustive()
    run()
