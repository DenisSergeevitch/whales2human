"""Forecast signed movement toward level roll at click two on the wearer's tag."""
import argparse
import csv
from collections import Counter, defaultdict, namedtuple
from decimal import Decimal as D, ROUND_CEILING, ROUND_HALF_UP
from hashlib import file_digest
from itertools import accumulate
from pathlib import Path

import numpy as np
from scipy.io import loadmat

PINS = Path(__file__).with_suffix('.sha256')
RELEASE = {'sw114b': 23390, 'sw119b': 31620, 'sw078a': 35600,
           'sw085a': 34260, 'sw090b': 32485}
Event = namedtuple('Event', 'tag name rows tick cue ahead prior agrees level active')
Call = namedtuple('Call', 'line role focal time gap')


def inputs(root):
    files = {}
    for line in PINS.read_text().splitlines():
        sha, name = line.split()
        path = root / name
        with path.open('rb') as f:
            if file_digest(f, 'sha256').hexdigest() != sha:
                raise ValueError(f'Unexpected input {name}')
        files['sw'+path.name[5:9] if name.startswith('S06') else name[:3]] = path
    return files


def cases(files, stats):
    alt = defaultdict(list)
    with files['S01'].open(newline='') as f:
        for r in csv.DictReader(f):
            alt[r['REC'][:6]].append((D(r['TsTo']), D(r['ICI1']), r['Whale']))
    tags = defaultdict(list)
    with files['S19'].open(newline='') as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            if r['Tag'] in files:
                tags[r['Tag']].append((line, r))
    assert len(tags) == 10
    for tag, rows in sorted(tags.items()):
        calls, marks = [], []
        name, = {r['Name'] for _, r in rows}
        for line, r in rows:
            t = D(r['TsTo'])
            call = Call(line, r['Whale'], r['Focal'] == '1.0', t, D(r['ICI1']))
            assert (call.role == '1') == call.focal and r['Focal'] in ('0.0', '1.0')
            calls.append(call)
            gaps = [D(r[f'ICI{i}']) for i in range(1, min(41, int(r['nClicks'])))]
            marks.extend((x, line) for x in accumulate(gaps, initial=t))
        n_start = Counter(c.time for c in calls)
        stats['rows'] += len(calls)
        stats['nonfocal'] += sum(not c.focal for c in calls)
        d = loadmat(files[tag], squeeze_me=True, variable_names=['p', 'pitch', 'roll', 'fs'])
        fs = D(str(d['fs']))
        assert fs in (D(10), D('12.5'))
        depth, pitch, roll = d['p'], np.degrees(d['pitch']), np.degrees(d['roll'])
        look = [int((fs*s).to_integral_value(rounding=ROUND_HALF_UP)) for s in range(6)]
        horizon = look[2]

        def confirmed(call):
            candidates = [role for t, g, role in alt[tag]
                          if abs(t-call.time) <= D('.002') and abs(g-call.gap) <= D('.002')]
            return candidates == [call.role]

        def timed(j):
            a = j-horizon
            bank = abs((roll[j]+180) % 360 - 180)
            earlier = abs((roll[a]+180) % 360 - 180)
            later = abs((roll[j+horizon]+180) % 360 - 180)
            path = abs((np.diff(roll[a:j+1])+180) % 360 - 180).sum()
            return [bank, earlier-bank, path, pitch[j], depth[j], depth[j]-depth[a]], bank-later

        history, candidates = {}, []
        for c in sorted(calls, key=lambda x: (x.time, x.line)):
            if c.focal:
                continue
            a = history.get(c.role)
            history[c.role] = c
            if a is None:
                stats['first'] += 1
                continue
            elapsed = c.time - a.time
            if not 1 <= elapsed <= 30:
                stats['interval'] += 1
                continue
            if n_start[a.time] != 1 or n_start[c.time] != 1:
                stats['tie'] += 1
                continue
            if not (0 < a.gap <= 1 and 0 < c.gap <= 1 and a.time+a.gap < c.time):
                stats['gap'] += 1
                continue
            j = int(((c.time+c.gap)*fs).to_integral_value(rounding=ROUND_CEILING))
            decision = D(j)/fs
            if any(line != row.line and x <= decision and
                   min(abs(x-row.time), abs(x-row.time-row.gap)) <= D('.002')
                   for row in (a, c) for x, line in marks):
                stats['competition'] += 1
                continue
            if j+horizon >= fs*(RELEASE.get(tag, 10**8)-30):
                stats['release'] += 1
                continue
            if j < look[5] or j+horizon >= len(roll) or not all(
                    np.isfinite(x[j-look[5]:j+horizon+1]).all() for x in (roll, pitch, depth)):
                stats['coverage'] += 1
                continue
            if depth[j] < 5 or abs(pitch[j]) > 60:
                stats['posture'] += 1
                continue
            candidates.append((j, c.line, a, c))

        next_tick = 0
        kept = 0
        for j, _, a, c in sorted(candidates):
            if j < next_tick:
                stats['overlap'] += 1
                continue
            next_tick = j + horizon
            activity = Counter(q.focal for q in calls if c.time-10 <= q.time < c.time)
            gaps = np.log(np.array([a.gap, c.gap, c.time-a.time], float))
            context = [*gaps, activity[True], activity[False]]
            now, y = timed(j)
            back, y0 = timed(j-look[3])
            active = any(q.focal and c.time-1 <= q.time <= D(j)/fs for q in calls)
            kept += 1
            yield Event(tag, name, (a.line, c.line), j, abs(gaps[1]-gaps[0]),
                        (now+context, y), (back+context, y0),
                        confirmed(a) and confirmed(c), max(abs(pitch[j:j+horizon+1])) <= 60, active)
        print('panel', tag, name, 'nonfocal', sum(not c.focal for c in calls),
              'post-screen', len(candidates), 'kept', kept)


def forecast(X, y, wearers, penalty=10):
    pred = np.zeros_like(y)
    slopes = {}
    for name in sorted(set(wearers)):
        held = wearers == name
        x = X[~held]
        sd = x.std(axis=0)
        z = (X-x.mean(axis=0))/np.where(sd > 1e-12, sd, 1)
        train = z[~held]
        mu = y[~held].mean()
        beta = np.linalg.solve(train.T @ train + penalty*np.eye(X.shape[1]),
                               train.T @ (y[~held]-mu))
        pred[held] = mu + z[held] @ beta
        slopes[name] = float(beta[-1])
    return pred, slopes


def evaluate(events, label, *, prior=False, full=False, details=False,
             reduced=False, penalty=10, swap=False):
    owners = np.array([e.name for e in events])
    tags = np.array([e.tag for e in events])
    if len(set(owners)) < 2:
        print(label, 'insufficient groups', len(events))
        return
    groups = [np.flatnonzero(tags == tag) for tag in sorted(set(tags))]
    X, y = map(np.array, zip(*(e.prior if prior else e.ahead for e in events)))
    cue = np.array([e.cue for e in events])
    if swap:
        for g in groups:
            cue[g] = abs(X[g, 7] - np.roll(X[g, 6], 1))
    if reduced:
        X = X[:, :2]
    base, _ = forecast(X, y, owners, penalty)
    extra, slopes = forecast(np.column_stack([X, cue]), y, owners, penalty)
    errors = (np.column_stack([np.zeros_like(y), base, extra])-y[:, None])**2
    by_date = np.array([errors[g].mean(axis=0) for g in groups])
    mse = by_date.mean(axis=0)
    print(label, len(events), 'dates', len(groups), 'wearers', len(slopes),
          'MSE', *mse.round(6), 'gain (%)', round(100*(1-mse[2]/mse[1]), 6),
          'positive', sum(s > 0 for s in slopes.values()))
    if full:
        for g, scores in zip(groups, by_date):
            e = events[g[0]]
            print(e.tag, e.name, len(g), *scores.round(6), 'slope', round(slopes[e.name], 6))
        means = [np.mean([score for score, g in zip(by_date, groups) if owners[g[0]] == name],
                         axis=0) for name in sorted(set(owners))]
        print('equal wearers, equal dates within wearer', *np.mean(means, axis=0).round(6))
        for i in (np.argmin(errors[:, 1]-errors[:, 2]), np.argmax(errors[:, 1]-errors[:, 2])):
            print('extreme', events[i].tag, *events[i].rows,
                  *np.array([events[i].cue, y[i], base[i], extra[i]]).round(6))
        if details:
            for e, target, a, b in zip(events, y, base, extra):
                print('row', e.tag, *e.rows, e.tick, int(e.agrees), int(e.level),
                      *np.array([e.cue, target, a, b]).round(8))
        rng = np.random.default_rng(652)
        shifted, rival = cue.copy(), []
        for _ in range(499):
            for g in groups:
                shifted[g] = np.roll(cue[g], rng.integers(len(g)))
            other, _ = forecast(np.column_stack([X, shifted]), y, owners)
            rival.append(np.mean([np.mean((other[g]-y[g])**2) for g in groups]))
        print('shifts with error <= observed', sum(r <= mse[2]+1e-12 for r in rival),
              'of 499, mean', round(np.mean(rival), 6))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--details', action='store_true')
    args = parser.parse_args()
    counts = Counter()
    rows = list(cases(inputs(args.root), counts))
    print('screen', dict(counts), 'retained', len(rows),
          'distinct series', len({r for e in rows for r in e.rows}))
    evaluate(rows, 'primary', full=True, details=args.details)
    evaluate(rows, 'previous outcome', prior=True)
    evaluate([r for r in rows if r.agrees], 'matching S01 roles')
    evaluate([r for r in rows if r.level], 'moderate pitch through follow-up')
    for tag in sorted(set(r.tag for r in rows)):
        evaluate([r for r in rows if r.tag != tag], 'without '+tag)

    print('post hoc')
    evaluate(rows, 'bank and prior change', reduced=True)
    evaluate(rows, 'penalty 100', penalty=100)
    evaluate(rows, 'previous gap shifted', swap=True)
    evaluate([r for r in rows if not r.active], 'no recent focal start')
    for name in sorted(set(r.name for r in rows)):
        evaluate([r for r in rows if r.name != name], 'omit wearer '+name)
    used, disjoint = set(), []
    for e in rows:
        if not used.intersection(e.rows):
            used.update(e.rows)
            disjoint.append(e)
    evaluate(disjoint, 'disjoint series')
