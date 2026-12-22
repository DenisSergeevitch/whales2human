"""Assignment sensitivities. These are retrospective, including the target screen."""
from collections import defaultdict
import csv
from pathlib import Path
import sys

import numpy as np

from .confirmed import EARLY, LATE, S, features, fit, recordings


def labels(root, groups):
    suspect = set()
    seen = defaultdict(list)
    with (root/'S01/sperm-whale-dialogues.csv').open() as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            rec, n = row['REC'], int(row['nClicks'])
            if row['Whale'] != '1' or n < 4:
                continue
            gaps = [round(S*float(row[f'ICI{j}'])) for j in range(1, n)]
            for name, line, other in seen[rec[:5], n]:
                if name[:6] != rec[:6] and max(abs(x-y) for x, y in zip(other, gaps)) <= 2000000:
                    suspect.update([(name, line), (rec, i)])
            seen[rec[:5], n].append((rec, i, gaps))
    for (_, rec), rows in groups.items():
        marks = sorted((t, i) for times, _, i in rows for t in times)
        for (t, i), (u, j) in zip(marks, marks[1:]):
            if i != j and u-t <= 2000000:
                suspect.update([(rec, i), (rec, j)])
    return suspect


def tests(groups, root):
    bad = labels(root, groups)
    keys, x = features(groups, None)
    clean = np.array([b == 1 and ok and (r, i) not in bad and (r, j) not in bad
                      for d, r, b, i, j, k, y, ok in keys])
    days, _, _, _, _, k, y, _ = map(np.array, zip(*keys))
    versions = [x[:, :-10], x[:, :-5], np.delete(x, np.s_[-10:-5], axis=1), x]
    for fold in [*EARLY, 'later', 'drop061b']:
        train = clean & np.isin(days, EARLY) & (days != fold)
        if fold == 'drop061b':
            train &= days != '061b'
        coef = [fit(m[train], y[train]) for m in versions]
        for d in (LATE if fold not in EARLY else [fold]):
            test = clean & (days == d)
            n = sum(k[test] == 0)
            ls = [np.logaddexp(0, (1-2*y[test]) * (m[test] @ b)).sum()/n
                  for m, b in zip(versions, coef)]
            print('role', fold, d, n, sum(test), sum(y[test]), *np.round(ls, 7))


def alternative(root, groups):
    alternate = recordings(root, False, earlier=('119b',))
    keys, x = features({**groups, **alternate}, None)
    days, _, _, _, _, k, y, _ = map(np.array, zip(*keys))
    set_days = [d for d in EARLY if d != '119a']
    train = np.isin(days, set_days)
    assert len(set_days) == 6
    cols = []
    for m in (x[:, :-10], x[:, :-5]):
        beta = fit(m[train], y[train])
        cols.append(np.logaddexp(0, (1-2*y)*(m@beta)))
    loss = np.column_stack(cols)
    origin = np.flatnonzero(k == 0)
    intervals = np.add.reduceat(loss, origin, axis=0)
    for d in ('119a', '119b'):
        sample = []
        for pos, index in enumerate(origin):
            day, rec, b, i, j, *rest = keys[index]
            if day == d and b == 1:
                print('example', rec, i, j, rest[-1], *np.round(intervals[pos], 7))
                sample.append(intervals[pos])
        print('alternative', d, len(sample), *np.round(np.mean(sample, axis=0), 7))


if __name__ == '__main__':
    root = Path(sys.argv[1])
    groups = recordings(root, True)
    tests(groups, root)
    alternative(root, groups)
