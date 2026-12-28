"""Reassign pulse ticks within each view, retaining times and truth."""
from collections import defaultdict
import csv
from functools import lru_cache
from itertools import combinations
from pathlib import Path
from random import Random
import runpy
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
REPEATS = 199


@lru_cache(None)
def partitions(n):
    # Strictly increasing times. With click zero in A, overlap requires
    # last A after first B, excluding exactly one partition per size.
    out = []
    for k in range(3, n-2):
        a = [(0,) + z for z in combinations(range(1, n), k-1) if z[-1] >= k]
        b = [[j for j in range(n) if j not in x] for x in a]
        out.append((np.array(a), np.array(b)))
    return out


def cost(pulses, indices):
    # Absolute deviations from a median equal upper half minus lower half.
    k = indices.shape[1] // 2
    x = np.sort(pulses[:, indices], axis=2)
    return x[:, :, -k:].sum(axis=2) - x[:, :, :k].sum(axis=2)


def evaluate(view, rng):
    n = len(view['t'])
    assert n == len(view['p']) and all(a < b for a,b in zip(view['t'], view['t'][1:]))
    values = [list(view['p'])]
    for _ in range(REPEATS):
        p = values[0].copy()
        rng.shuffle(p)
        values.append(p)
    pulses = np.array(values, dtype=np.int64)
    best = np.full(len(values), np.iinfo(np.int64).max)
    count = np.zeros(len(values), dtype=int)
    reference = None
    truth = tuple(sorted(view['truth']))
    for a, b in partitions(n):
        for start in range(0, len(a), 512):
            x, y = a[start:start+512], b[start:start+512]
            c = cost(pulses, x) + cost(pulses, y)
            if x.shape[1] == len(truth):
                found = np.flatnonzero((x == truth).all(axis=1))
                if len(found):
                    assert reference is None
                    reference = c[:, found.item()].copy()
            low = c.min(axis=1)
            count[low < best] = 0
            best = np.minimum(best, low)
            count += (c == best[:, None]).sum(axis=1)
    assert reference is not None and (count >= 1).all()
    return np.stack([(best == reference) & (count == 1),
                     (best != reference) & (count == 1), count > 1], axis=1)


def report(views):
    groups = defaultdict(list)
    rng = Random(3778)
    for v in views:
        outcome = evaluate(v, rng)
        for day in ('all', v['tag'][:-1]):
            groups[v['role'], day].append(outcome)
    for (role, day), results in sorted(groups.items()):
        counts = np.sum(results, axis=0)
        assert np.all(counts.sum(axis=1) == len(results))
        row = dict(role=role, day=day, views=len(results), repeats=REPEATS)
        for j, k in enumerate(('right', 'wrong', 'hold')):
            row[k] = counts[0, j]
            row[k+'_mean'] = f'{counts[1:, j].mean():.6f}'
        correct = counts[1:, 0]
        yield dict(row, minimum=correct.min(), maximum=correct.max(),
                   at_least=int((correct >= counts[0, 0]).sum()))


if __name__ == '__main__':
    driver = Path(sys.argv[2]) if len(sys.argv)>2 else HERE/'split.py'
    module = runpy.run_path(str(driver))
    rows = list(report(module['views'](Path(sys.argv[1]))))
    with (HERE/'null.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
