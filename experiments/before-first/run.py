"""Audit where the second-start timing information in #1390 comes from."""
from collections import defaultdict
from itertools import combinations
from pathlib import Path
import sys

import numpy as np
from scipy.special import softmax

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import before_both as old


def inputs(root):
    data, _ = old.inputs(root, False)
    paths = old.src.check(root / 'S04', ['inputs.sha256', 'may-audio.sha256'],
                          lambda p: p.startswith('S04/') and p.endswith(('.flac', '.xls')))
    sheets, audio = old.src.sheets(paths, True)
    assert len(audio) == 27 and not old.src.OMIT.intersection(audio)
    ends = {k: round(old.sf.info(p).duration * old.T) for k, p in audio.items()}
    return data['S19A'], [(m, False) for group in sheets.values() for m in group], ends


def train(rows):
    # #1390 initializes each fit at the preceding model in its list.
    # Run restricted fits separately to give all three the same starting point.
    rate, activity, full = old.COLUMNS[:3]
    basic = list(range(27))
    typical, weights, cuts = old.fit(rows, columns=[rate, activity, full])
    models = dict(zip(['Rate', 'Activity', 'Full'], weights))
    for name, peaks in [('First', [27, 30]), ('Second', [28, 31]), ('Both', [27, 28, 30, 31])]:
        _, w, _ = old.fit(rows, columns=[rate, activity, basic, basic + peaks])
        models['Basic'] = w[-2]
        models[name] = w[-1]
    print('training', len(rows), sum(e.y > 0 for e in rows), 'cut', cuts[2])
    return typical, models, cuts[2]


def timing(p):
    cells = p[:, 1:].reshape(-1, 2, 4)
    return cells / cells.sum(axis=2, keepdims=True)


def swap(full, when):
    mass = full[:, 1:].reshape(-1, 2, 4).sum(axis=2, keepdims=True)
    return np.column_stack([full[:, 0], (mass * when).reshape(-1, 8)])


def rotations(rows, y, full, first):
    """Mean loss over all cyclic offsets, including zero, in each stratum."""
    groups = defaultdict(list)
    for i, e in enumerate(rows):
        groups[e.rec, e.labels].append(i)
    delta = np.log(timing(full)) - np.log(timing(first))
    local = np.log(timing(first))
    expected = np.empty(len(rows))
    movable = np.zeros(len(rows), dtype=bool)
    for group in groups.values():
        idx = np.array(group)
        movable[idx] = len(idx) > 1
        # Every offset visits each possible donor once for each forecast.
        for i in idx:
            q = softmax(local[i] + delta[idx], axis=2)
            p = swap(np.repeat(full[[i]], len(idx), axis=0), q)
            expected[i] = old.losses(p, y[i]).mean()
    return expected, movable


def audit(rows, marks):
    """Rebuild the stored histories including a start exactly at issue."""
    blocks = defaultdict(list)
    index = {}
    for m, _ in marks:
        blocks[m.section].append((round(m.start * old.T), m.role))
        index[m.section, m.line] = m
    early = []
    for e in rows:
        prior = [(u, role) for u, role in blocks[e.rec] if u < e.time]
        for stream in (prior, prior + [(e.time, 'new')]):
            history = sorted(((e.time - u, role) for u, role in stream
                              if 0 < e.time - u <= 15 * old.T))
            assert old.history(history) == (e.labels, e.past)
        flag = False
        if e.y:
            a, b = [index[e.rec, line] for line in e.lines]
            flag = b.start < a.start + a.gaps[0]
        early.append(flag)
    return np.asarray(early)


def diagnostics(rows, marks, raw, y, alarm, correct, order, exact, avg):
    """Post-score decomposition and within-excerpt ranking on real switches."""
    ix = np.arange(len(y))
    full = raw['Full']
    first = swap(full, timing(raw['First']))
    reward = 2 * (full[ix, y] - first[ix, y])
    cost = (full ** 2 - first ** 2).sum(axis=1)
    gain = old.losses(first, y) - old.losses(full, y)
    assert np.allclose(gain, reward - cost)
    print('reward cost switches other', avg(reward), avg(cost),
          avg(gain * (y > 0)), avg(gain * (y == 0)))
    print('tick-pooled First Full', old.losses(first, y).mean(), old.losses(full, y).mean())
    bins = {k: timing(raw[k])[ix, order].argmax(axis=1) for k in ('First', 'Full')}
    changed = alarm & (bins['First'] != bins['Full'])
    print('changed false wrong-order both-miss',
          sum(changed), sum(changed & (y == 0)), sum(changed & (y > 0) & ~correct),
          sum(changed & correct & ~exact['First'] & ~exact['Full']))
    for i in [gain.argmax(), gain.argmin()]:
        e = rows[i]
        print('extreme', e.rec, e.time / old.T, e.lines, y[i], gain[i],
              'true mass', first[i, y[i]], full[i, y[i]])

    starts = {(m.section, m.line): round(m.start * old.T) for m, _ in marks}
    offsets = np.array([(starts[e.rec, e.lines[1]] - e.time) / old.T if e.y else np.nan
                        for e in rows])
    centres = np.arange(1, 5) / 2
    errors = np.array([1000 * abs(timing(raw[k])[ix, order] @ centres - offsets)
                       for k in ('First', 'Second', 'Full')])
    dates = np.array([e.date for e in rows])
    for name, mask in [('right-order', correct), ('switch', y > 0)]:
        days = np.unique(dates[mask])
        omissions = [avg(errors[0] - errors[2], mask & (dates != d))
                     for d in days] if len(days) > 1 else [np.nan]
        print('ms', name, sum(mask), len(days), 'pooled', errors[:, mask].mean(axis=1),
              'date', [float(avg(v, mask)) for v in errors],
              'omit', min(omissions), max(omissions))

    strata = defaultdict(list)
    for i, e in enumerate(rows):
        if e.y:
            strata[e.rec, e.labels, (e.y - 1) // 4].append(i)
    scores = defaultdict(list)
    used = set()
    for (_, _, role), indices in strata.items():
        means = np.stack([timing(raw[k])[indices, role] @ np.arange(4)
                          for k in ('First', 'Second', 'Full')], axis=1)
        for a, b in combinations(range(len(indices)), 2):
            i, j = indices[a], indices[b]
            if y[i] == y[j]:
                continue
            used.update([i, j])
            gap = np.sign(y[i] - y[j]) * (means[a] - means[b])
            scores[rows[i].date].append((gap > 1e-12) + 0.5 * (abs(gap) <= 1e-12))
    print('rank ticks sections dates', len(used), len({rows[i].rec for i in used}), len(scores))
    if scores:
        by_day = []
        for day, pairs in sorted(scores.items()):
            by_day.append(np.mean(pairs, axis=0))
            print('rank', day, len(pairs), np.sum(pairs, axis=0), by_day[-1])
        pooled = np.concatenate(list(scores.values()))
        print('rank pairs hits pooled equal', len(pooled), pooled.sum(0), pooled.mean(0),
              np.mean(by_day, axis=0))
        if len(by_day) > 1:
            omit = (np.sum(by_day, axis=0) - by_day) / (len(by_day) - 1)
            print('rank omission', omit.min(0), omit.max(0))


def evaluate(label, rows, model, marks, join=False, detail=False):
    typical, weights, cut = model
    groups = np.array(['sw133' if join and e.date == 'sw134' else e.date for e in rows])
    days = np.unique(groups)
    y = np.array([e.y for e in rows])
    yes = y > 0
    early = audit(rows, marks)
    print('\nPANEL', label, len(y), sum(yes), 'B1 before A2', sum(early))
    x = old.features(rows, typical)
    raw = {name: old.probs(x @ b) for name, b in weights.items()}
    full, first = raw['Full'], raw['First']
    alarm = 1 - full[:, 0] > cut
    order = full[:, 1:].argmax(axis=1) // 4
    truth = (y - 1) // 4
    correct = alarm & yes & (order == truth)
    print('alarms false wrong-order right-order missed', sum(alarm), sum(alarm & ~yes),
          sum(alarm & yes & ~correct), sum(correct), sum(yes & ~alarm))

    def avg(v, mask=None):
        mask = np.ones(len(y), bool) if mask is None else mask
        return np.mean([v[mask & (groups == g)].mean() for g in np.unique(groups[mask])])

    ix = np.arange(len(y))
    losses, exact = {}, {}
    for name, p in [('Pooled', raw['Activity'])] + [
        (k, swap(full, timing(raw[k])))
        for k in ('Rate', 'Activity', 'Basic', 'First', 'Second', 'Both', 'Full')
    ]:
        if name != 'Pooled':
            assert np.allclose(p[:, 1:].reshape(-1, 2, 4).sum(2),
                               full[:, 1:].reshape(-1, 2, 4).sum(2))
        losses[name] = old.losses(p, y)
        switch = 1 - p[:, 0]
        pair = p[:, 1:].reshape(-1, 2, 4).sum(2)[ix, truth]
        binary = -np.log(np.where(yes, switch, p[:, 0]))
        who = np.where(yes, -np.log(pair / switch), 0)
        when = np.where(yes, -np.log(p[ix, y] / pair), 0)
        assert np.allclose(binary + who + when, -np.log(p[ix, y]))
        cond = ((timing(p)[ix, truth] - np.eye(4)[(y - 1) % 4]) ** 2).sum(axis=1)
        scores = [avg(v) for v in (losses[name], binary, who, when)]
        scores.append(avg(cond, yes))
        # Pooled is the untouched activity reference, with its own order and alarms
        # excluded here. Activity below uses its timing with Full's alarm and order.
        if name == 'Pooled':
            print(name, np.round(scores, 7).tolist())
            continue
        choice = timing(p)[ix, order].argmax(axis=1)
        exact[name] = correct & (choice == (y - 1) % 4)
        print(name, np.round(scores, 7).tolist(), 'exact early', sum(exact[name]),
              sum(exact[name] & early))

    gain = losses['First'] - losses['Full']
    omit = [avg(gain, groups != g) for g in days] if len(days) > 1 else [np.nan]
    win, lose = exact['Full'] & ~exact['First'], exact['First'] & ~exact['Full']
    print('gain pct omit-range added lost', avg(gain), 100 * avg(gain) / avg(losses['First']),
          min(omit), max(omit), sum(win), sum(lose))
    expected, movable = rotations(rows, y, full, first)
    print('rotation', sum(movable), avg(expected), 'movable observed vs expected',
          avg(losses['Full'], movable), avg(expected, movable))
    for g in days:
        m = groups == g
        print('date', g, sum(m), sum(yes & m), sum(alarm & m), sum(correct & m),
              sum(exact['First'] & m), sum(exact['Full'] & m),
              *[round(losses[k][m].mean(), 7) for k in ('Pooled', 'First', 'Full')])
    if detail:
        diagnostics(rows, marks, raw, y, alarm, correct, order, exact, avg)
        for i, e in enumerate(rows):
            if alarm[i] or yes[i]:
                print('case', e.rec, e.time / old.T, e.lines, e.y, 'alarm', int(alarm[i]),
                      'First Full', *[int(1 + 4 * order[i] + timing(raw[k])[
                          i, order[i]].argmax()) for k in ('First', 'Full')],
                      'early', int(early[i]), 'gain', round(gain[i], 6))


if __name__ == '__main__':
    s19, may, ends = inputs(Path(sys.argv[1]))
    data = old.sample('S19A', s19, {})
    dev = [e for e in data if e.date in old.EARLY]
    late = [e for e in data if e.date not in old.EARLY]
    model = train(dev)
    evaluate('later', late, model, s19, detail=True)
    transfer = old.sample('May', may, ends)
    evaluate('May', transfer, model, may, detail=True)
    evaluate('trim', [e for e in transfer if e.rec not in old.TRIM], model, may)
    shifted = old.sample('shift', s19, {}, 2 * old.Q)
    evaluate('shift', [e for e in shifted if e.date not in old.EARLY], model, s19)
    evaluate('strict', [e for e in late if e.strict], model, s19)
    tags = {min(e.rec[:6] for e in late if e.date == d) for d in {e.date for e in late}}
    evaluate('single', [e for e in late if e.rec[:6] in tags], model, s19)
    restricted = [e for e in dev if e.rec[2:6] in ('106a', '114b', '078a', '085a')]
    if len(set(e.y for e in restricted)) == 9:
        clean = [e for e in late if e.rec[2:6] in ('097a', '100a', '103a', '115b', '133a', '134a')]
        evaluate('refit', clean, train(restricted), s19, join=True)
    else:
        print('refit unsupported', sorted(set(e.y for e in restricted)))
