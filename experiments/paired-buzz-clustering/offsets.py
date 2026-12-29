"""Necessary row support for each offset of the original sampler."""
from collections import defaultdict
from itertools import product
import sys

import numpy as np
import score
from overlap import adjacent, extend


def independent(ends, keys, target, cue):
    """Force one cue and scan forward. Low bit is the newest minute."""
    states = {0}
    last = ends[0] - 6
    for i, (t, (k, age)) in enumerate(zip(ends, keys)):
        step = min(6, t - last)
        suffix = {(m << step) & 63 for m in states}
        states = {m for m in range(64)
                  if m.bit_count() == k and (m & -m) == 1 << age
                  and (m >> step) << step in suffix
                  and (i != target or (m & (m >> 1)).bit_count() == cue)}
        if not states:
            return False
        last = t
    return True


def audit(raw):
    cases = score.select(raw)[0]
    directions = defaultdict(list)
    for e in cases:
        directions[e['pair'], e['b']].append(e)
    catalogue = defaultdict(set)
    for w in product((0, 1), repeat=6):
        if sum(w):
            catalogue[sum(w), w[::-1].index(1)].add(w)
    blocked = total = rejected = offsets = 0
    witnesses = []
    for events in directions.values():
        tag, = {e['a'] for e in events}
        index = {v: i for i, v in enumerate(score.tag_rows(raw, tag)['row'])}
        ends = [index[e['arow']] for e in events]
        assert ends == sorted(ends)
        keys = [(e['k'], e['age']) for e in events]
        pools = extend(ends, [catalogue[key] for key in keys])
        support = [{adjacent(w) for w in pool} for pool in pools]
        groups = defaultdict(list)
        for i, key in enumerate(keys):
            assert events[i]['cue'] in support[i]
            groups[key].append(i)
        sizes = []
        for ids in groups.values():
            n = len(ids)
            if n < 2:
                continue
            total += 1
            values = [events[i]['cue'] for i in ids]
            allowed = []
            for j, i in enumerate(ids):
                allowed.append({v for v in set(values)
                                if independent(ends, keys, i, v)})
                assert allowed[-1] == support[i].intersection(values)
            bad = 0
            for shift in range(1, n):
                fail = any(values[j-shift] not in support[i]
                           for j, i in enumerate(ids))
                assert fail == any(v not in pool for v, pool in
                                   zip(np.roll(values, shift), allowed))
                bad += fail
            offsets += n-1
            rejected += bad
            if bad == n-1:
                blocked += 1
                sizes.append(n)
        if sizes:
            witnesses.append(min(sizes))
    return (len(cases), len(directions), len(witnesses), total, blocked,
            offsets, rejected, sorted(witnesses))


if __name__ == '__main__':
    print('selection rows directions blocked_dirs groups blocked_groups '
          'offsets excluded smallest_blocked_sizes')
    for name, opts in [('primary', {}), ('original', {'original': True}),
                       ('omit_fault_windows', {'omit': True})]:
        print(name, *audit(score.load(*sys.argv[1:3], **opts)), flush=True)
