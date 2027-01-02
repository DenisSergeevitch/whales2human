"""Which changes extend to all overlapping scored windows of a sender?"""
from collections import defaultdict
from itertools import product
import sys

import numpy as np
import score


def adjacent(bits):
    return sum(a * b for a, b in zip(bits, bits[1:]))


def windows():
    catalogue = defaultdict(set)
    for w in product((0, 1), repeat=6):  # chronological
        if 2 <= sum(w) <= 4:
            lags = [5-i for i, value in enumerate(w) if value]
            catalogue[len(lags), min(lags), sum(lags)].add(w)
    return catalogue


def extend(ends, choices):
    """Reachable states in both directions. Each shared minute is contiguous."""
    left = [choices[0]]
    for i in range(1, len(ends)):
        step = min(6, ends[i]-ends[i-1])
        assert step >= 0
        suffixes = {s[step:] for s in left[-1]}
        left.append({w for w in choices[i] if w[:6-step] in suffixes})
    right = choices[-1]
    for i in reversed(range(len(ends))):
        if i+1 < len(ends):
            step = min(6, ends[i+1]-ends[i])
            prefixes = {s[:6-step] for s in right}
            right = {w for w in choices[i] if w[step:] in prefixes}
        left[i] = left[i] & right
    return left


def audit(raw):
    candidates = windows()
    rows = score.select(raw)[0]
    by_sender = defaultdict(list)
    strata = defaultdict(set)
    for e in rows:
        key = (e['pair'], e['b'], e['k'], e['age'], round(e['x'][-5]*e['k']))
        strata[key].add(e['cue'])
        by_sender[e['a']].append((e, key))
    local = joint = movable = both = 0
    for tag, group in by_sender.items():
        data = score.tag_rows(raw, tag)
        index = {row: i for i, row in enumerate(data['row'])}
        group.sort(key=lambda t: index[t[0]['arow']])
        ends = [index[e['arow']] for e, _ in group]
        choices = [candidates[key[2:]] for _, key in group]
        feasible = extend(ends, choices)
        for (e, key), end, pool, possible in zip(group, ends, choices, feasible):
            actual = tuple(data['BUZZ_pres'][end-5:end+1])
            assert actual in possible and adjacent(actual) == e['cue']
            can_change = len({adjacent(w) for w in possible}) > 1
            varied = len(strata[key]) > 1
            local += len({adjacent(w) for w in pool}) > 1
            joint += can_change
            movable += varied
            both += varied and can_change
    return len(rows), local, joint, movable, both


if __name__ == '__main__':
    print('selection rows local joint varied varied_joint')
    for name, opts in [('primary', {}), ('original', {'original': True}),
                       ('omit_fault_windows', {'omit': True})]:
        print(name, *audit(score.load(*sys.argv[1:3], **opts)), flush=True)
