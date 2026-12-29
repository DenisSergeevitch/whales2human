"""Reorder only past readings in the exact T-3816 forecast windows."""
from collections import Counter
from itertools import chain, product
from pathlib import Path
import runpy
import sys

import numpy as np

PARENT = Path(__file__).resolve().parents[1] / 'lag-parity'
model = runpy.run_path(str(PARENT / 'score.py'))
EPS = 1e-9


def histories(y, roles, steps):
    """Equiprobable histories, including identity and multiplicities."""
    assert len(y) == len(roles) == 6 and len(steps) == 5
    cuts = [0]
    for i, d in enumerate(steps, 1):
        if d != 1 or not roles[i] or roles[i] != roles[i-1]:
            cuts.append(i)
    runs = [y[a:b] for a, b in zip(cuts, cuts[1:] + [6])]
    choices = [(r, r[::-1]) if len(r) > 1 else (r,) for r in runs]
    return [tuple(chain.from_iterable(parts)) for parts in product(*choices)]


def cases(root):
    roles = {i: row['Whale'] for i, row in enumerate(model['read'](root, 's.csv'), 2)}
    groups = model['sample'](root)
    for side, expected in enumerate((194, 197)):
        windows = model['windows'](groups, side)
        assert len(windows) == len({w.pair for w in windows}) == expected
        # Recover historical line numbers from the parent's eligible-list steps.
        slots = {}
        for group in groups.values():
            order = sorted((times[side][0], pair[side], pair)
                           for pair, times, _, _ in group if len(times[side]) >= 3)
            for i, (_, _, pair) in enumerate(order):
                slots[pair] = order, i
        for w in windows:
            order, i = slots[w.pair]
            labels = []
            for d, h in zip(w.steps[::-1], w.elapsed[::-1]):
                assert i >= d and float((order[i][0]-order[i-d][0])/1000) == h
                i -= d
                labels.append(roles[order[i][1]])
            yield side, w, labels[::-1]


def scores(w, sequences):
    # Subtract exact fractions before converting, including in the controls.
    changes = np.array([[float(b-a) for a, b in zip(y, y[1:])] for y in sequences])
    def joint(n):
        kernel = model['kernel'](w.steps[:n], w.elapsed[:n])
        return model['marginal'](kernel, changes[:, :n])[:, 3:5]
    return joint(5), joint(6)


def evaluate(w, labels, lag):
    orbit = histories(lag[:-1], labels, w.steps[:-1])
    sequences = [past + lag[-1:] for past in orbit + [lag[:-1][::-1]]]
    past, full = scores(w, sequences)
    values = full - past
    assert np.isfinite(values).all()
    return orbit, values


def fmt(values):
    return ' '.join(f'{x:+.7f}' for x in values)


def report(rows, field):
    print(field, 'triples = Flexible Mixture gain, then original minus local gain')
    print('date n changed variable | original | local | reverse-six | excess')
    days, blocks, table, changed, variable = [], [], [], [], []
    for w, labels in rows:
        orbit, values = evaluate(w, labels, getattr(w, field))
        days.append(w.day)
        blocks.append(w.block)
        changed.append(len(set(orbit)) > 1)
        gains = values[:, 0] - values[:, 1]
        variable.append(np.ptp(gains[:-1]) > EPS)
        triples = np.column_stack((values, gains))
        table.append(np.r_[triples[0], triples[:-1].mean(axis=0), triples[-1],
                           gains[0] - gains[:-1].mean()])
    days, blocks, table = map(np.array, (days, blocks, table))
    changed, variable = map(np.array, (changed, variable))
    dated = sorted(set(days))
    daily = []
    for day in dated:
        mask = days == day
        daily.append(table[mask].mean(axis=0))
        print(day, mask.sum(), changed[mask].sum(), variable[mask].sum(), fmt(daily[-1]))
    daily = np.array(daily)
    print('mean', len(rows), changed.sum(), variable.sum(), fmt(daily.mean(axis=0)))
    delta = table[:, -1]
    print('positive tied negative', (delta > EPS).sum(), (abs(delta) <= EPS).sum(),
          (delta < -EPS).sum())
    for name, value in [('worst', min(delta)), ('best', max(delta))]:
        for i in np.flatnonzero(abs(delta-value) <= EPS):
            print(name, *rows[i][0].pair, fmt(table[i, [2, 5, -1]]))
    print('omissions: n original local excess')
    def omit(label, keep):
        means = [table[(days == day) & keep].mean(axis=0) for day in sorted(set(days[keep]))]
        result = np.mean(means, axis=0)[[2, 5, -1]]
        print(label, keep.sum(), fmt(result))
        return result[-1]
    deleted = [omit(day, days != day) for day in dated]
    omit('clock', ~np.isin(days, ['2015-03-19', '2015-04-01']))
    counts = Counter(blocks)
    for b in sorted(counts):
        if counts[b] == max(counts.values()):
            omit(f'block-{b}', blocks != b)
    supported = sum(variable[days == d].sum() >= 5 for d in dated) >= 3
    excess = daily[:, -1]
    win = min(deleted) > EPS and excess.mean() > EPS and 2*(excess > EPS).sum() > len(dated)
    print('support, order win, recovery, robust recovery:',
          *map(int, (supported, win, excess.mean() <= EPS,
                     excess.mean() <= EPS and max(deleted) <= EPS)))


if __name__ == '__main__':
    data = list(cases(Path(sys.argv[1])))
    for side, name in enumerate(('forward', 'reverse')):
        rows = [(w, labels) for direction, w, labels in data if direction == side]
        print(name, 'alternative windows', sum(w.lag != w.other for w, _ in rows))
        for field in ('lag', 'other'):
            report(rows, field)
