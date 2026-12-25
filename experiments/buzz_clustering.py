"""Forecast paired buzz-start flags while holding both marginal risks fixed."""
import argparse
import hashlib
import json
import random
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import rdata

PAIRS = [('241a', '241b'), ('244a', '245a'), ('255b', '255c'), ('259a', '259b')]
SHA = 'aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8'
DEN = 64 * 4 * 60  # integer probability units


def load(folder):
    path = folder / 'Supplementary_data.Rdata'
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError('Unexpected S160W version')
    data = rdata.read_rda(path)
    m = data['mtab']
    m['pos'] = np.arange(1, len(m) + 1)
    m['ok'] = data['fitBool_baseline']
    tags = {}
    for name in sum(PAIRS, ()):
        g = m[m.ind == 'sw19_' + name]
        if not np.all(np.diff(g.datetime) == 60):
            raise ValueError('Clock gap on ' + name)
        tags[name] = g.to_records(index=False)
    return tags


def windows(a, b, excluded):
    for i, row in enumerate(b):
        j = np.searchsorted(a.datetime, row.datetime - 90, side='right') - 1
        if j < 0 or row.datetime - a.datetime[j] >= 150:
            excluded['no_cue_bin'] += 1
            continue
        if i < 5 or i + 1 >= len(b) or not a.ok[j] or not b.ok[i-5:i+2].all():
            excluded['coverage'] += 1
            continue
        depth = b.depth_first[i-5:i+1]
        strokes = b.fluken[i-5:i]
        flags = b.BUZZ_pres[i-5:i]
        if not np.isfinite([*depth, *strokes, a.depth_first[j]]).all() or min(
                depth[-1], a.depth_first[j]) < 50:
            excluded['motion_or_depth'] += 1
            continue
        if not np.isin([*flags, a.BUZZ_pres[j]], [0, 1]).all():
            excluded['unknown_prior'] += 1
            continue
        if not np.isin(b.BUZZ_pres[i:i+2], [0, 1]).all():
            excluded['missing_target'] += 1
            continue
        later = a[j+1:j+6]
        future = -1
        if len(later) == 5 and later.ok.all() and np.isin(later.BUZZ_pres, [0, 1]).all():
            assert later.datetime[-1] > row.datetime + 120
            future = int(later.BUZZ_pres[-1])
        z, s, other = np.rint(depth), np.rint(strokes), round(a.depth_first[j])
        # Scale every distance by 300 to make ties exact.
        features = [3*z[-1], 10*(z[-1]-z[-2]), 3*(z[-1]-z[0]),
                    30*s[-1], 6*s.sum(), 600*flags[-1], 300*flags.sum(),
                    3*other, 3*abs(other-z[-1])]
        yield [row.pos, a.pos[j], int(a.BUZZ_pres[j]), future, int(flags[-1]),
               int(2*row.BUZZ_pres + b.BUZZ_pres[i+1]), *features]


def predict(test, train, shared=True):
    stop = None if shared else -2
    forecasts = []
    for row in test:
        distance = abs(train[:, 6:stop] - row[6:stop]).sum(axis=1)
        top = train[np.lexsort((train[:, 0], distance))[:60]]
        if len(top) < 60:
            raise ValueError('Insufficient neighbors')
        n = np.bincount(top[:, 5], minlength=4) + 1
        forecasts.append([*n, top[:, 2].sum()])
    return np.array(forecasts)


def adjust(pred, cue):
    n = pred[:, :4]
    delta = (60*cue - pred[:, 4]) * n.min(axis=1)
    return 240*n + delta[:, None]*[1, -1, -1, 1]


def loss(rows, probabilities):
    errors = probabilities.copy()
    errors[np.arange(len(rows)), rows[:, 5]] -= DEN
    return (errors**2).sum(axis=1)


def score(errors):
    return float(errors.mean() / DEN**2)


def evaluate(rows, train, details):
    pred = predict(rows, train)
    own = predict(rows, train, False)[:, :4] * 240
    base = pred[:, :4] * 240
    x, future, last, y = rows[:, 2:6].T
    full = adjust(pred, x)
    c, f = loss(rows, base), loss(rows, full)
    late, quiet = future >= 0, last == 0
    result = dict(n=len(rows), own=score(loss(rows, own)), context=score(c),
                  full=score(f), gain=score(c-f), worse=int(sum(f > c)),
                  cells=[np.bincount(y[x == v], minlength=4).tolist() for v in (0, 1)],
                  prior=[int(sum(last[x == v])) for v in (0, 1)],
                  zero=int(sum(quiet)), zero_gain=score((c-f)[quiet]),
                  common=int(sum(late)), real_gain=score((c-f)[late]),
                  future_gain=score(c[late]-loss(rows[late], adjust(pred[late], future[late]))))
    if details:
        result['events'] = np.column_stack((rows[:, :6], own, pred, full, c, f)).tolist()
    # Two possible losses per row suffice for all circular shifts.
    losses = np.array([loss(rows, adjust(pred, v)) for v in (0, 1)])
    return result, losses


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('folder', type=Path)
    parser.add_argument('--events', action='store_true')
    args = parser.parse_args()
    tags = load(args.folder)
    groups, exclusions, directions = {}, {}, []
    for a, b in PAIRS:
        start = max(tags[a].datetime[0], tags[b].datetime[0])
        date = datetime.fromtimestamp(start, timezone.utc).date().isoformat()
        parts = []
        for caller, listener in [(b, a), (a, b)]:
            counter = Counter()
            rows = np.array(list(windows(tags[caller], tags[listener], counter)), dtype=int)
            exclusions[listener] = dict(counter, used=len(rows))
            directions.append((listener, date, len(parts[0]) if parts else 0, rows[:, 2]))
            parts.append(rows)
        groups[date] = np.vstack(parts)
    assert len(groups) == 4
    dates, losses, deletions = {}, {}, {}
    for omitted in [None, *groups]:
        gains = []
        for date, rows in groups.items():
            if date == omitted:
                continue
            train = np.vstack([g for d, g in groups.items() if d not in (date, omitted)])
            if omitted is None:
                dates[date], losses[date] = evaluate(rows, train, args.events)
            else:
                p = predict(rows, train)
                gains.append(score(loss(rows, 240*p[:, :4])-loss(rows, adjust(p, rows[:, 2]))))
        if omitted:
            deletions[omitted] = sum(gains)/3
    avg = {k: sum(d[k] for d in dates.values())/4 for k in
           ('own', 'context', 'full', 'gain', 'zero_gain', 'real_gain', 'future_gain')}
    rng = random.Random(421)
    shifted = []
    for _ in range(999):
        totals = Counter()
        for _, date, offset, x in sorted(directions):
            flags = np.roll(x, rng.randrange(len(x)))
            totals[date] += int(losses[date][flags, offset+np.arange(len(x))].sum())
        shifted.append(sum(totals[d]/len(groups[d])/DEN**2 for d in dates)/4)
    tail = (1 + sum(v <= avg['full'] + 1e-12 for v in shifted))/1000
    supported = True
    for d in dates.values():
        n = np.array(d['cells'])
        same = n[:, [0, 3]].sum()
        supported &= bool(d['n'] >= 80 and min(n.sum(axis=1)) >= 15 and
                          min(same, d['n']-same) >= 10 and d['common'] >= 30 and d['zero'] >= 20)
    verdict = 'INCONCLUSIVE'
    if supported:
        if avg['gain'] <= 0 or sum(d['gain'] <= 0 for d in dates.values()) >= 3:
            verdict = 'REFUTED'
        elif (avg['gain'] >= .001 and avg['full'] < avg['own'] and
              min(d['gain'] for d in dates.values()) > 0 and min(deletions.values()) > 0
              and tail <= .05 and avg['real_gain'] > avg['future_gain'] and avg['zero_gain'] > 0):
            verdict = 'CONFIRMED'
    report = dict(exclusions=exclusions, dates=dates, average=avg, delete=deletions,
                  shift=sum(shifted)/999, tail=tail, verdict=verdict)
    if args.events:
        report['rotations'] = shifted
    print(json.dumps(report, indent=None if args.events else 2))


if __name__ == '__main__':
    main()
