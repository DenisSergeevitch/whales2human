"""Recompute the comparisons in the adjacent plan from the pinned release."""

from itertools import combinations, product
from hashlib import sha256
from pathlib import Path


def read(name, digest):
    data = (Path(__file__).resolve().parents[1] / name).read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError(name)
    return data.decode("utf-8-sig").splitlines()


rows = read('lake-depth/peaks.tsv',
            '363cc9dc509e12135465dcfab3153811c5aa8d8d94b3b8ecd40b27c0bbd4809e')


assigned = {'09':'B', '12':'A', '15':'C', '20':'B'}
limits = (42000/1420, 35000/1425.45)


def span(pairs):
    return max(max(v)-min(v) for v in zip(*pairs))


def sliding(choices, width):
    left, right = [sorted(set(pair[i] for c in choices for pair in c)) for i in [0, 1]]
    # For any feasible solution the two minima occur at actual lags.
    for x, y in product(left, right):
        if all(any(x <= u <= x+width and y <= v <= y+width for u, v in c)
               for c in choices):
            return True
    return False


results = {}
print('stop depth buoy window early best assignments generous nominal')
for line in rows[1:]:
    stop, depth, buoy, window, *values = line.split('\t')
    if assigned[stop] != buoy or window not in ('MM', 'HH'):
        continue
    times = [sorted(float(x.split(',')[0]) for x in col.split() if x != '-')
             for col in values]
    choices = [list(combinations(t, 2)) for t in times]
    assert len(choices) == 4 and all(choices)
    spans = [span(c) for c in product(*choices)]
    counts = [sum(s <= w for s in spans) for w in limits]
    assert all(sliding(choices, w) == bool(n) for n, w in zip(counts, limits))
    print(stop, depth, buoy, window, round(spans[0], 4), round(min(spans), 4),
          len(spans), *counts)
    results[stop, depth, window] = spans[0], min(spans)
assert len(results) == 16
for w in limits:
    for omit in ['all', *assigned]:
        kept = {k:v for k, v in results.items() if k[0] != omit}
        bad = [k for k, pair in kept.items() if pair[1] > w]
        print(round(w, 4), omit, len(kept), sum(x > w for x, _ in kept.values()),
              len(bad), sorted(set(k[0] for k in bad)))
print('largest minimum', max((v[1], k) for k, v in results.items()))
