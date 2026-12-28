"""Two orders of passage within a track. Run with python3 -I from the project."""
from collections import Counter, defaultdict
from datetime import date
from itertools import product
from math import isfinite, log
from pathlib import Path
import csv
import gzip
import hashlib
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / 'whale-minutes'


def read(path):
    opener = gzip.open if path.endswith('.gz') else open
    with opener(BASE / path, 'rt') as src:
        yield from csv.DictReader(src)


def num(value):
    return float(value or 'nan')


def block(utc):
    return (date.fromisoformat(utc) - date(1970, 1, 1)).days // 7


def load():
    for line in (HERE / 'inputs.sha256').read_text().splitlines():
        digest, name = line.split()
        if hashlib.sha256((BASE / name).read_bytes()).hexdigest() != digest:
            raise ValueError(name)
    days = {(x['recorder'], x['day']): x['kind'] for x in read('days.csv')}
    tracks, times, quality = {}, defaultdict(dict), Counter()
    for name in sorted(x['recorder'] for x in read('recorders.csv')):
        fit = {x['recording']: num(x['fit']) for x in read(f'recordings/{name}.csv.gz')}
        raw = list(read(f'whales/{name}.csv.gz'))
        size = Counter(x['recording'] for x in raw)
        for r in raw:
            f = r['recording']
            key = (name, f, int(r['whale']))
            assert key not in tracks
            label = days[name, f[:8]]
            quality['all'] += 1
            if label == 'other':
                quality['other'] += 1
            elif not fit[f] >= 70:
                quality['fit'] += 1
            elif not (0.5 <= num(r['uneven']) < 10 and num(r['steady']) >= 60):
                quality['pace'] += 1
            else:
                tracks[key] = (label == 'sperm', bool(r['pulses']), size[f] == 1)
        for x in read(f'minutes/{name}.csv.gz'):
            key = (name, x['recording'], int(x['whale']))
            if key not in tracks:
                continue
            d, q = num(x['depth']), num(x['interval'])
            if d > 0 and q > 0 and isfinite(d) and isfinite(q):
                t = int(x['minute'])
                assert d.is_integer() and t not in times[key]
                times[key][t] = (int(d), log(q), int(x['clicks']))
    samples, edges, owners = [], [], []
    for key, series in sorted(times.items()):
        ids = {}
        for minute, fields in sorted(series.items()):
            ids[minute] = len(samples)
            samples.append((minute, *fields))
        for i in sorted(series):
            for j in range(i + 2, max(series)):
                if not all(k in ids for k in range(i, j + 2)):
                    break
                edges.append([ids[i], ids[i+1], ids[j], ids[j+1]])
                owners.append(key)
    return quality, tracks, len(times), np.array(samples).T, np.array(edges), owners


def choose(z, edge, owner, minute, step=18, width=10):
    """All four measured depths in metres are integers in this release."""
    a, b, c, d = z[edge.T]
    overlap = (np.minimum(np.maximum(a, b), np.maximum(c, d)) -
               np.maximum(np.minimum(a, b), np.minimum(c, d)))
    keep = np.flatnonzero(((b-a)*(d-c) < 0) & (np.abs(b-a) >= step)
                          & (np.abs(d-c) >= step) & (overlap >= width))
    i, _, j, _ = edge[keep].T
    order = np.lexsort((minute[i], minute[j]-minute[i], -overlap[keep]))
    winners = {}
    for p in keep[order]:
        winners.setdefault(owner[p], p)
    return np.array(sorted(winners.values()), dtype=int)


def score(z, log_gap, minute, pairs):
    a, b, c, d = pairs.T
    lo = np.maximum(np.minimum(z[a], z[b]), np.minimum(z[c], z[d]))
    hi = np.minimum(np.maximum(z[a], z[b]), np.maximum(z[c], z[d]))
    sign = np.sign(z[a] - z[b])
    f = ((hi + lo)/2 - z[a]) / (z[b] - z[a])
    g = ((hi + lo)/2 - z[c]) / (z[d] - z[c])
    y = (log_gap[a] + f*(log_gap[b]-log_gap[a]) - log_gap[c] - g*(log_gap[d]-log_gap[c]))
    return np.column_stack((sign*y, sign*(minute[a]+f-minute[c]-g)))


def dated(values, days):
    """Date rows of (sum of date means Y,T, one date) for T positive, then negative."""
    unique, pos = np.unique(days, return_inverse=True)
    table = np.zeros((len(unique), 6))
    for col, mask in ((0, values[:, 1] > 0), (3, values[:, 1] < 0)):
        count = np.bincount(pos[mask], minlength=len(unique))
        table[:, col+2] = count > 0
        for j in range(2):
            table[:, col+j] = np.bincount(pos[mask], values[mask, j],
                                           minlength=len(unique)) / np.maximum(count, 1)
    return unique, table


def solve(totals):
    p, u, n, m, v, r = np.asarray(totals).T
    with np.errstate(invalid='ignore', divide='ignore'):
        g = (p/n - m/r) / (u/n - v/r)
        d = (p - g*u)/n
        return np.asarray((d, g, p/n, m/r, u/n, v/r))


def report(label, values, days):
    unique, table = dated(values, days)
    nplus = (values[:, 1] > 0).sum()
    answer = solve(table.sum(axis=0))
    print(label, 'pairs +/-', nplus, len(values)-nplus, 'dates', len(unique),
          'D G Y+ Y- T+ T-', *(f'{v:+.6f}' for v in answer))
    return answer


def uncertainty(values, days, main):
    unique, table = dated(values, days)
    weeks, index = np.unique([block(d) for d in unique], return_inverse=True)
    week = np.zeros((len(weeks), 6))
    np.add.at(week, index, table)
    n = len(weeks)
    support = (week[:, [2, 5]] > 0).sum(axis=0)
    print('Blocks', n, 'with +/-', *support)
    omitted = solve(week.sum(axis=0) - week)[0]
    for fun in (np.nanargmin, np.nanargmax):
        j = fun(omitted)
        print('Omit', weeks[j], f'D {omitted[j]:+.8f}')
    draws = np.random.default_rng(37781).integers(0, n, size=(10000, n))
    d, g = solve(week[draws].sum(axis=1))[:2]
    ok = np.isfinite(d) & np.isfinite(g)
    print('Undefined draws', sum(~ok))
    for label, result in [('G', g), ('D', d)]:
        lo, hi = np.percentile(result[ok], [2.5, 97.5])
        print(label, 'central 95%', f'{lo:+.8f} {hi:+.8f}')
    if min(support) < 8 or not np.isfinite(omitted).all() or ok.sum() < 9900:
        verdict = 'inconclusive'
    elif main[0] >= .05 and min(main[2:4]) > 0 and lo > 0 and min(omitted) > 0:
        verdict = 'slower'
    elif main[0] <= -.05 and max(main[2:4]) < 0 and hi < 0 and max(omitted) < 0:
        verdict = 'faster'
    else:
        verdict = 'prediction failed'
    print('Screen:', verdict)


def main():
    quality, tracks, usable, (minute, z, y, clicks), edge, owner = load()
    picked = choose(z, edge, owner, minute)
    ids = [owner[i] for i in picked]
    names = np.array([r[0] for r in ids])
    days = np.array([r[1][:8] for r in ids])
    pairs = edge[picked]
    flags = np.asarray([tracks[r] for r in ids])
    values = score(z, y, minute, pairs)
    if sys.argv[1:] == ['--pairs']:
        print('recorder,recording,whale,i,j,T,Y')
        for (r, f, w), (a, _, c, _), (y0, t) in zip(ids, pairs, values):
            print(r, f, w, int(minute[a]), int(minute[c]), f'{t:.12f}', f'{y0:.12f}', sep=',')
        return
    if sys.argv[1:] == ['--dates']:
        print('date,n_plus,n_minus,Y_plus,T_plus,Y_minus,T_minus')
        for day in sorted(set(days)):
            sub = values[days == day]
            mask = sub[:, 1] > 0
            means = [x.mean(axis=0) if len(x) else ('','') for x in (sub[mask], sub[~mask])]
            print(day, sum(mask), sum(~mask), *means[0], *means[1], sep=',')
        return
    print('Sequential counts', dict(quality), 'retained', len(tracks))
    print('With a usable minute', usable, 'usable minutes', len(z),
          'with 4 consecutive', len(set(owner)), 'candidate pairs', len(edge))
    print('Files', len({i[:2] for i in ids}), 'recorders', len(set(names)))
    answer = report('Main', values, days)
    print('Unadjusted equal-date Y', f'{np.mean([values[days==d,0].mean() for d in sorted(set(days))]):+.8f}')
    uncertainty(values, days, answer)
    for i in (np.argmin(values[:, 0]), np.argmax(values[:, 0])):
        print('Extreme Y', *ids[i], *minute[pairs[i]].astype(int),
              *(f'{v:+.6f}' for v in values[i]))
    for key in sorted(set(names)):
        idx = names == key
        report(key, values[idx], days[idx])
    ble = np.char.startswith(names, 'BLE')
    old = days < '20190101'
    multi = {d for d in set(days) if len(set(names[days == d])) > 1}
    for label, idx in [('Blake', ble), ('elsewhere', ~ble), ('through 2018', old),
                       ('later', ~old), ('S day', flags[:, 0]), ('pulses', flags[:, 1]),
                       ('one track', flags[:, 2]), ('30 clicks', np.min(clicks[pairs], axis=1) >= 30),
                       ('one recorder', np.array([d not in multi for d in days]))]:
        report(label, values[idx], days[idx])
    for step, width in [(36, 10), (18, 20), (36, 20)]:
        pick = choose(z, edge, owner, minute, step, width)
        report(f'step {step} width {width}', score(z, y, minute, edge[pick]),
               [owner[i][1][:8] for i in pick])

    def fixed(test):
        return solve(dated(score(z, test, minute, pairs), days)[1].sum(axis=0))[:2]
    trend = .03 * minute + .001 * z
    assert np.max(abs(fixed(y + trend) - answer[:2] - [0, .03])) < 1e-10
    assert np.max(abs(fixed(trend) - [0, .03])) < 1e-10
    for a, b, c, d in pairs:
        trend[[a, b] if z[a] > z[b] else [c, d]] += .05
    assert np.max(abs(fixed(trend) - [.05, .03])) < 1e-10
    print('Linear control, invariance and +.05 injection passed')
    survive = np.ones(len(pairs), dtype=bool)
    for jitter in product((-5, 5), repeat=4):
        a, b, c, d = (z[pairs] + jitter).T
        overlap = (np.minimum(np.maximum(a,b), np.maximum(c,d)) -
                   np.maximum(np.minimum(a,b), np.minimum(c,d)))
        survive &= (np.abs(a-b) >= 18) & (np.abs(c-d) >= 18) & (overlap >= 10)
    print('Valid under all 16 endpoint stresses', sum(survive))
    rand = np.random.default_rng(37782)
    outcomes, kept = [], []
    for _ in range(1000):
        zz = z + 10 * rand.integers(0, 2, size=len(z)) - 5
        pick = choose(zz, edge, owner, minute)
        v = score(zz, y, minute, edge[pick])
        _, tab = dated(v, [owner[i][1][:8] for i in pick])
        outcomes.append(solve(tab.sum(axis=0))[0])
        kept.append(len(np.intersect1d(picked, pick)))
    print('Stresses undefined', sum(~np.isfinite(outcomes)))
    for label, a in [('D', outcomes), ('Unchanged pairs', kept)]:
        print(label, *(f'{x:.6f}' for x in np.nanpercentile(a, [2.5, 50, 97.5])))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O')
    main()
