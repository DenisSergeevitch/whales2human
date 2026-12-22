"""T-300. Continuous turns, local controls and a separate minute-end proxy."""
import argparse
import hashlib
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
import pymupdf
from scipy.io import loadmat

from . import buzz_arrival as arrival
from . import buzz_level as level
from . import trio_choice


@dataclass
class Trial:
    who: str
    t: int  # local minutes in Gulf, file minutes in Dominica
    depth: float
    prev: float
    last: float
    recent: float
    along: float
    back: float
    finish: float
    peak_s: float
    companions: tuple = ()

    def turn(self, distance=10, final=True):
        return int(self.back >= distance and (not final or self.finish >= 3))

    def line(self):
        return (self.who, self.t, self.turn(), *np.round(
            [self.depth, self.prev, self.last, self.recent, self.along, self.back, self.finish, self.peak_s], 3))


def travel(who, t, p, i, fs, excluded, *, quarter=None):
    """i is the last sample at or before the decision, depth positive down."""
    m = int(60*fs)
    q = int(np.ceil(15*fs)) if quarter is None else quarter
    assert i >= 2*m and i+m < len(p) and np.isfinite(p[i-2*m:i+m+1]).all()
    prev, last = np.diff(p[[i-2*m, i-m, i]])
    sign = np.sign(last)
    if p[i] < 100:
        excluded['shallow'] += 1
    elif min(abs(prev), abs(last)) < 20 or prev*sign <= 0:
        excluded['travel'] += 1
    elif sign*(p[i]-p[i-q]) < 3 or np.max(sign*(p[i-q:i+1]-p[i])) > 2:
        excluded['already turning or slow'] += 1
    else:
        path = sign*(p[i:i+m+1]-p[i])
        return Trial(who, t, p[i], prev, last, p[i]-p[i-q], path[-1],
                     path.max()-path[-1], path[-1-q]-path[-1], path.argmax()/fs)


def dominica(folder, details):
    for name, digest in arrival.SHA.items():
        if hashlib.sha256((folder/name).read_bytes()).hexdigest() != digest:
            raise ValueError(name)
    with pymupdf.open(folder/'calves.pdf') as pdf:
        fig, zoom = pdf[3].get_drawings(), pdf[5].get_drawings()

    def track(which):
        data = loadmat(folder/f'sw16_{which}.mat', variable_names=['fs', 'p'])
        return data['fs'].item(), data['p'].ravel()

    a, j, adult = map(track, ['115aprh10', '133bprh13', '133aprh10'])
    ca = arrival.align(fig[332], 200.497, 800/48.415, a)
    cj = arrival.align(fig[13], 61.794, 400/53.794, j)
    start = arrival.align(fig[476], 270.185, 800/48.415, adult)[0]
    fs, p = track('115bprh10')
    received = arrival.april(fig, zoom, ca[0], len(p)/fs)
    literal, corrected = arrival.may(fig, adult, start, cj)
    for name, (fs, p), (first, end), marks in [
            ('April', a, ca, received), ('May', j, cj, corrected[0]), ('literal', j, cj, literal[0])]:
        excluded, chosen = Counter(), []
        # Require room for the entire cue minute as well as the movement.
        for t in range(end//60+1):
            if 60*t-180 < first or 60*t+60 > end:
                excluded['edge'] += 1
                continue
            r = travel(name, t, p, int(t*60*fs), fs, excluded)
            if r:
                chosen.append(r)
        print(name, 'grid, exclusions, retained', end//60+1, dict(excluded), len(chosen))
        for shift in (0, -300, 300):
            hits = set((np.floor((marks+shift)/60)+3).astype(int))
            for omit in ([False, True] if not shift and name != 'April' else [False]):
                rows = [r for r in chosen if not omit or r.t*60 not in (4980, 15240)]
                print(name, 'shift, omit known', shift, omit)
                for flag in (1, 0):
                    g = [r for r in rows if (r.t in hits) == flag]
                    print('marked', flag, 'n, turns, net, small, relaxed, 20m', *counts(g))
                    if details and not shift and not omit:
                        for r in g:
                            print('calf', flag, *r.line())


def counts(rows):
    return (len(rows), sum(r.turn() for r in rows), sum(r.along <= -10 for r in rows),
            sum(abs(r.along) <= 10 for r in rows), sum(r.turn(final=False) for r in rows),
            sum(r.turn(20) for r in rows))


def norway(early, late, details):
    """Only endpoint proxy labels change. Never use these rows for continuous turns."""
    def data(path, test):
        df = level.cases(level.load(path, test), level.TEST if test else level.TRAIN)
        df['y'] = (np.sign(df['last'])*df.delta <= -10).astype(int)
        return df
    train = data(early, False)
    print('Development')
    folds = [level.forecast(train[train.pair != k], part) for k, part in train.groupby('pair')]

    def report(out):
        for name, part in out.groupby('pair'):
            level.summary(name, part)
        level.summary('all', out)
        level.summary('not slowing', out[out['last'].abs() >= out.prev.abs()])
        for name in out.pair.unique():
            level.summary('omit '+name, out[out.pair != name])
        level.rotate(out)
        if details:
            print(out.to_csv(index=False, float_format='%.12g'), end='')

    report(pd.concat(folds, ignore_index=True))
    print('Transfer')
    report(level.forecast(train, data(late, True)))


def latte(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != (
            '764f42ccabc5e98badad5d228d0218704b97c6f7f75de16ca23ab0a7522da963'):
        raise ValueError('Expected LATTE V2')
    with pymupdf.open(path) as doc:
        paths = doc[378].get_drawings()
    # Unrotated page. Depth runs along x (0 and 800 m), time along
    # decreasing y (10000 and 40000 s). Ignore the distance panel.
    data = {name: {} for name in 'ABC'}
    for q in paths:
        r, color = q['rect'], q['fill']
        if not color or r.x0 > 270:
            continue
        name = 'B' if color[0] else 'C' if color[1] else 'A'
        sec = 10000+(495.84979-(r.y0+r.y1)/2)*30000/(495.84979-201.41098)
        n = round((sec-2450)/3)
        assert abs(sec-2450-3*n) < 1.5 and n not in data[name]
        data[name][n] = ((r.x0+r.x1)/2-93.54767)*800/(262.41626-93.54767)
    out = {}
    for tag, n, median in zip('ABC', (13739, 13749, 13743), (413.385, 266.798, 392.56)):
        d = data[tag]
        print(tag, 'dots, median', len(d), round(np.median(list(d.values())), 2))
        assert len(d) == n and abs(np.median(list(d.values()))-median) < 1
        out[tag] = np.array([d[k] for k in range(5851)])
    return out


def align(data, plots):
    for lo, hi in [(675, 795), (796, 930)]:
        errors = []
        for order, offset in [('BCA', 37732), ('CBA', 37723)]:
            err = []
            for name, letter in zip(plots, order):
                d = [abs(z-data[letter][(s-offset-2450)//3])
                     for s, (z, _, t) in plots[name].items() if lo <= t <= hi and np.isfinite(z)]
                assert len(d) >= 100
                err.append(np.mean(d))
            print('clock', lo, order, np.round(err, 2), round(np.mean(err), 2))
            errors.append(err)
        assert max(errors[0]) < 25
        if lo == 796:
            assert np.mean(errors[1])-np.mean(errors[0]) >= 10


def exposed(t):
    return 736 <= t < 860


def gulf_trials(data, plots, offset, verbose=True):
    common = sorted(set.intersection(*(set(panel) for panel in plots.values())))
    assert np.all(np.diff(common) == 60)
    streams = {who: np.array([panel[t][1] for t in common]) for who, panel in plots.items()}
    depths = {who: data[letter] for who, letter in zip(plots, 'BCA')}
    rows, excluded = [], Counter()
    for k, s in enumerate(common):
        i = (s-offset-2450)//3
        if k < 4 or k+1 == len(common) or i < 80 or i+20 >= 5851:
            excluded['edges'] += 3
            continue
        for who, p in depths.items():
            r = travel(who, s//60, p, i, 1/3, excluded)
            if r:
                others = [j for j in plots if j != who]
                now, before = [sum(depths[j][i-lag] for j in others)/2 for lag in (40, 60)]
                r.companions = (now, now-before, max(streams[who][k-3:k-1]),
                                max(streams[j][k-4] for j in others))
                rows.append(r)
    if verbose:
        print('common', common[0]//60, common[-1]//60, 3*len(common), dict(excluded), 'kept', len(rows))
    return rows, streams, common[0]//60


def match(rows, streams, first, shift=0, details=False, totals=False):
    # Move the cue minute jointly for the three panels. Hold all histories fixed.
    groups = [[], [], []]
    for r in rows:
        marks = [j for j, z in streams.items() if j != r.who and z[(r.t-3-first-shift) % len(z)]]
        groups[len(marks)].append(r)
        if details:
            print('gulf', '+'.join(marks) or '-', *r.line())
    if totals:
        for k, g in enumerate(groups):
            print('sources', k, 'n, turns, net, small, relaxed, 20m', *counts(g))
    edges = []
    for a in groups[1]:
        for b in groups[0]:
            if (a.who != b.who or a.last*b.last <= 0 or exposed(a.t) != exposed(b.t)
                    or abs(a.depth-b.depth) > 150):
                continue
            cost = (abs(a.depth-b.depth)/100 + abs(a.prev-b.prev)/40 + abs(a.last-b.last)/40
                    + abs(a.recent-b.recent)/10 + abs(a.t-b.t)/60
                    + sum(abs(x-y)/s for x, y, s in zip(a.companions, b.companions, (200, 60, 1, 1))))
            edges.append((cost, a.t, b.t, a.who, a, b))
    pairs, used = [], set()
    for cost, u, v, who, a, b in sorted(edges):
        if (who, u) in used or (who, v) in used:
            continue
        used.update([(who, u), (who, v)])
        pairs.append((a, b))
        if details:
            print('match', who, u, v, a.turn(), b.turn(), round(cost, 3))
    return pairs


def score(label, pairs, **rule):
    table = Counter((a.turn(**rule), b.turn(**rule)) for a, b in pairs)
    win, loss = table[1, 0], table[0, 1]
    err = (.16*win+.36*loss)/(win+loss) if win+loss else None
    print(label, 'pairs, mark only, control only, both, neither, Brier',
          len(pairs), win, loss, table[1, 1], table[0, 0], err)


def slowing(pairs, details):
    """Retrospective comparison using the last quarter of the prior minute."""
    chosen, errors = Counter(), []
    for a, b in pairs:
        x, y = abs(a.recent/a.last), abs(b.recent/b.last)
        rank = int(x < y) - int(y < x)
        chosen[rank] += 1
        if a.turn() == b.turn():
            continue
        ps = np.array([.6, .5+.1*rank, 1/(1+1.5**(-1-rank))])
        errors.append((ps-a.turn())**2)
        if details:
            print('slowing', a.who, a.t, b.t, a.turn(), round(x, 4), round(y, 4), ps.round(4))
    print('slower marked, control, tied', chosen[1], chosen[-1], chosen[0],
          'discordant', len(errors), 'mark, slowing, combined Brier',
          np.mean(errors, axis=0).round(6) if errors else None)


def gulf(folder, details):
    report = folder/'swss.pdf'
    if hashlib.sha256(report.read_bytes()).hexdigest() != (
            'd63abe59950191c69c88b3d9500b35614ffcc755d3626155e0e7b362204ed8e3'):
        raise ValueError('Expected SWSS Year 1')
    plots = trio_choice.gulf(report)
    data = latte(folder/'latte.pdf')
    align(data, plots)
    rows, streams, first = gulf_trials(data, plots, 37732)
    pairs = match(rows, streams, first, details=details, totals=True)
    score('primary', pairs)
    for who in plots:
        score(who, [(a, b) for a, b in pairs if a.who == who])
        score('omit '+who, [(a, b) for a, b in pairs if a.who != who])
    score('relaxed', pairs, final=False)
    score('20m', pairs, distance=20)
    score('outside exposure', [(a, b) for a, b in pairs if not exposed(a.t)])
    slowing(pairs, details)
    disjoint = [(a, b) for a, b in pairs if abs(a.t-b.t) >= 5]
    score('separated', disjoint)
    slowing(disjoint, False)
    for delta in range(-30, 31, 3):
        sample = match(*gulf_trials(data, plots, 37732+delta, abs(delta) == 30))
        score('clock '+str(delta), sample)
        slowing(sample, False)
    score('strict symbols', match(*gulf_trials(data, trio_choice.gulf(report, 36), 37732)))

    def gap(sample):
        return sum(a.turn()-b.turn() for a, b in sample)/len(sample) if sample else np.nan
    null = np.array([gap(match(rows, streams, first, k)) for k in range(1, len(streams['top']))])
    print('difference, shifts at least as good, defined, total', gap(pairs),
          sum(null >= gap(pairs)), np.isfinite(null).sum(), len(null))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ['gulf', 'dominica', 'early', 'late']:
        parser.add_argument(name, type=Path)
    parser.add_argument('--cases', action='store_true')
    args = parser.parse_args()
    gulf(args.gulf, args.cases)
    dominica(args.dominica, args.cases)
    norway(args.early, args.late, args.cases)
