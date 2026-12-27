"""Recompute minima for all specified fixed-mask deletions at 6 ms/s."""
from collections import Counter
from itertools import combinations
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from marks import DEN, sample, raw, threshold
from graph import weights, minimum, floor, ms

V = 6


def digest(label, runs):
    values = []
    for omitted, numbers in runs:
        values.append(numbers)
        if label == 'link':
            print(' exclude', omitted, *map(ms, numbers))
    print(label, 'n', len(values))
    for name, seq in zip(('internal', 'one', 'two'), zip(*values)):
        print(' ', name, ms(min(seq)), ms(max(seq)))
    for tol in (DEN//2, DEN//20):
        flags = Counter('internal' if lo > tol else 'three+' if two > tol else
                        'two' if one > tol else 'one' for lo, one, two in values)
        print(' ', ms(tol), 'internal one two three+', *(flags[k] for k in ('internal', 'one', 'two', 'three+')))


def remove_links(rows, w):
    for i in rows:
        sub = {k: cost for k, cost in w.items() if i not in k}
        yield i, (floor(sub), minimum(sub, 1), minimum(sub, 2))


def remove_clicks(rows, w):
    # Removing marks cannot raise any minimum. Verify a zero two-path
    # threshold once. For each deletion the lower bound 0 still applies.
    assert minimum(w, 2) == floor(w) == 0
    ids = [(i, k) for i, row in rows.items() for k in range(len(row))]
    pairs = []
    for (i, k), (j, l) in combinations(ids, 2):
        q = threshold(rows[i][k], rows[j][l], V)
        if q > 0:
            pairs.append((q, (i, k), (j, l)))
    pairs.sort(reverse=True)
    assert pairs[0][0] == minimum(w, 1)
    print('largest cross-click threshold, original rows and 1-based retained positions',
          ms(pairs[0][0]), *(str(i)+'/'+str(k+1) for i, k in pairs[0][1:]))
    print('rows with cross-series edges above 0.5 ms per mark',
          [(i, j, ms(t)) for (i, j), t in w.items() if t > DEN//2])
    for size in (1, 2):
        def sweep():
            for omit in combinations(ids, size):
                one = next((z for z, p, q in pairs if p not in omit and q not in omit), 0)
                yield omit, (0, one, 0)
        digest('clicks_removed_'+str(size), sweep())


if __name__ == '__main__':
    for first, rows in sample(raw(sys.argv[1])):
        costs = weights(rows, V)
        digest('link', remove_links(rows, costs))
        remove_clicks(rows, costs)
