"""Recheck rotation counts from ordered sender minutes using NumPy roll."""
from collections import defaultdict
from itertools import combinations
from pathlib import Path
import sys

import numpy as np
import score


def recount(rows, data):
    streams = {}
    for tag in {e['a'] for e in rows}:
        idx = np.flatnonzero(data['tag'] == tag)
        streams[tag] = idx[np.argsort(data['datetime'][idx], kind='stable')]
    ordered = []
    strata = defaultdict(set)
    total = 0
    for pair, receiver in sorted({(e['pair'], e['b']) for e in rows}):
        groups = defaultdict(list)
        for e in rows:
            if (e['pair'], e['b']) != (pair, receiver):
                continue
            idx = streams[e['a']]
            last, = np.flatnonzero(data['row'][idx] == e['arow'])
            flags = data['BUZZ_pres'][idx[last-5:last+1]]
            pos = np.flatnonzero(flags[::-1])
            k = len(pos)
            assert k == e['k'] and min(pos) == e['age']
            assert abs(pos.mean() - e['x'][-5]) < 1e-10
            cue = int(sum(np.diff(pos) == 1))
            assert cue == e['cue']
            opts = {sum(y-x == 1 for x, y in zip(c, c[1:]))
                    for c in combinations(range(6), k)
                    if min(c) == min(pos) and sum(c) == sum(pos)}
            groups[k, min(pos)].append((total, cue, opts))
            strata[pair, receiver, k, min(pos), sum(pos)].add(cue)
            total += 1
        ordered.extend(groups.values())
    movable = sum(len(g) for g in ordered if len({v for _, v, _ in g}) > 1)
    refined = sum(len(strata[e['pair'], e['b'], e['k'], e['age'],
                             round(e['k'] * e['x'][-5])]) > 1 for e in rows)
    rng = np.random.default_rng(20261227)
    invalid = np.zeros((499, total), bool)
    for row in invalid:
        for group in ordered:
            if len(group) < 2:
                continue
            q = np.roll([v for _, v, _ in group], rng.integers(1, len(group)))
            for (i, _, opts), value in zip(group, q):
                row[i] = value not in opts
    counts = invalid.sum(axis=1)
    return [total, movable, refined, counts.sum(), invalid.any(1).sum(),
            invalid.any(0).sum(), counts.min(), counts.max()]


if __name__ == '__main__':
    saved = Path(__file__).with_name('rotation-support.txt').read_text().splitlines()
    expected = {line.split()[0]: list(map(int, line.split()[1:])) for line in saved[1:]}
    for name, flags in [('primary', {}), ('original', {'original': True}),
                        ('omit_fault_windows', {'omit': True})]:
        data = score.load(*sys.argv[1:3], **flags)
        actual = recount(score.select(data)[0], data)
        assert actual == expected[name], (name, actual)
        print(name, 'PASS')
