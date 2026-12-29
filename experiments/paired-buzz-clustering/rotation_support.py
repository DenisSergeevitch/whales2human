"""Audit possible binary histories without fitting or evaluating a forecast."""
from collections import defaultdict
from itertools import combinations, product
import sys

import numpy as np
import score


def support():
    by_bits = defaultdict(set)
    by_positions = defaultdict(set)
    for bits in product((0, 1), repeat=6):  # newest first
        k = sum(bits)
        if 2 <= k <= 4:
            key = k, bits.index(1), sum(i * v for i, v in enumerate(bits))
            by_bits[key].add(sum(a * b for a, b in zip(bits, bits[1:])))
    for k in (2, 3, 4):
        for pos in combinations(range(6), k):
            runs = 1 + sum(b > a + 1 for a, b in zip(pos, pos[1:]))
            by_positions[k, min(pos), sum(pos)].add(k - runs)
    assert by_bits == by_positions
    return by_bits


def movable(groups, cues):
    return sum(len(ix) for ix in groups.values() if len({cues[i] for i in ix}) > 1)


def audit(name, cases, allowed):
    # T-3839 predict() orders pairs and receiver tags, then uses first-seen strata.
    groups, refined = defaultdict(list), defaultdict(list)
    cues, possible = [], []
    for row in sorted(cases, key=lambda r: (r['pair'], r['b'], r['t'])):
        k, age = row['k'], row['age']
        # Sender lag is followed by clock offset and three flags in score.select.
        lag_sum = row['x'][-5] * k
        assert abs(lag_sum - round(lag_sum)) < 1e-10
        opts = allowed[k, age, round(lag_sum)]
        assert row['cue'] in opts
        key = row['pair'], row['b'], k, age
        groups[key].append(len(cues))
        refined[key + (round(lag_sum),)].append(len(cues))
        possible.append(opts)
        cues.append(row['cue'])
    n = movable(groups, cues)
    if name == 'primary':
        assert (len(cases), n) == (815, 719)
    rng = np.random.default_rng(20261227)
    affected, totals = set(), []
    for _ in range(499):
        bad = set()
        for ix in groups.values():
            if len(ix) > 1:
                offset = int(rng.integers(1, len(ix)))
                for j, i in enumerate(ix):
                    if cues[ix[j - offset]] not in possible[i]:
                        bad.add(i)
        totals.append(len(bad))
        affected.update(bad)
    print(name, len(cases), n, movable(refined, cues), sum(totals),
          sum(t > 0 for t in totals), len(affected), min(totals), max(totals))


if __name__ == '__main__':
    lookup = support()
    print('selection rows movable movable_with_lag impossible draws_hit rows_hit min max')
    for label, options in [('primary', {}), ('original', {'original': True}),
                           ('omit_fault_windows', {'omit': True})]:
        data = score.load(*sys.argv[1:3], **options)
        audit(label, score.select(data)[0], lookup)
