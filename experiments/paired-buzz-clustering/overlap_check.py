"""Verify forced adjacency by propagating individual minute values."""
from collections import defaultdict
from itertools import combinations
from pathlib import Path
import sys

import numpy as np
import score


def possibilities(obs):
    # Lags from newest to oldest. Derive all constraints from the six bits.
    positive = [j for j, bit in enumerate(obs) if bit]
    choices = {}
    for pos in combinations(range(6), len(positive)):
        if pos[0] == positive[0] and sum(pos) == sum(positive):
            choices[tuple(int(j in pos) for j in range(6))] = sum(
                b == a+1 for a, b in zip(pos, pos[1:]))
    return choices, (len(positive), positive[0], sum(positive))


def check(data):
    cases = score.select(data)[0]
    groups = defaultdict(set)
    constraints = []
    for case in cases:
        tag = case['a']
        ids = np.flatnonzero(data['tag'] == tag)
        ids = ids[np.argsort(data['datetime'][ids], kind='stable')]
        last, = np.flatnonzero(data['row'][ids] == case['arow'])
        minutes = tuple(ids[last-5:last+1][::-1])
        observed = tuple(data['BUZZ_pres'][list(minutes)])
        choices, key = possibilities(observed)
        assert choices[observed] == case['cue']
        group = (case['b'], tag, key)
        groups[group].add(choices[observed])
        constraints.append((minutes, choices, group))
    local = sum(len(set(opts.values())) > 1 for _, opts, _ in constraints)
    varied = sum(len(groups[g]) > 1 for _, _, g in constraints)
    fixed = {}
    while True:
        before = len(fixed)
        unresolved = 0
        for minutes, choices, _ in constraints:
            ok = [bits for bits in choices if all(
                m not in fixed or fixed[m] == v for m, v in zip(minutes, bits))]
            assert ok
            unresolved += len({choices[w] for w in ok}) > 1
            for minute, column in zip(minutes, zip(*ok)):
                if min(column) == max(column):
                    fixed[minute] = column[0]
        if before == len(fixed):
            break
    assert unresolved == 0, 'propagation alone did not certify every row'
    return len(cases), local, varied


if __name__ == '__main__':
    saved = Path(__file__).with_name('overlap.txt').read_text().splitlines()
    original = {l.split()[0]: list(map(int, l.split()[1:])) for l in saved[1:]}
    for name, opts in [('primary', {}), ('original', {'original': True}),
                       ('omit_fault_windows', {'omit': True})]:
        n, local, varied = check(score.load(*sys.argv[1:3], **opts))
        assert original[name] == [n, local, 0, varied, 0]
        print(name, 'PASS')
