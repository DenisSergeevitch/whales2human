"""T-300. Check tag identity, then count and bound comparisons beyond slowing."""
import csv
import hashlib
import io
import sys
import zipfile
from collections import Counter
from decimal import Decimal
from itertools import groupby
from pathlib import Path

import numpy as np
import pymupdf
from scipy.io import loadmat
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching

from . import buzz_turn as turn
from . import buzz_arrival as arrival
from . import trio_choice


def check(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError('Unexpected input '+path.name)


def archives(folder):
    m, z = folder/'masking.csv', folder/'sheets.zip'
    check(m, '6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d')
    check(z, '2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5')
    with m.open() as f:
        trains = list(csv.DictReader(f))
    with zipfile.ZipFile(z) as zh:
        def read(which):
            with zh.open('IsojunnoMiller_2018_'+which+'.csv') as file:
                return list(csv.DictReader(io.TextIOWrapper(file)))
        buzzes, bins = read('btab'), read('ltab')

    tags = {r['ind'] for r in trains}
    assert all(len({r['Focal'] for r in trains if r['ind'] == k}) == 1 for k in tags)
    print('rows, tags, labels', len(trains), len(tags), Counter(r['label'] for r in trains))
    for tag in ['sw17_182a', 'sw17_182b', 'sw17_186a', 'sw17_186b']:
        def intervals(table):
            return [(Decimal(r['sfromtot']), Decimal(r['duration'])) for r in table
                    if r['ind'] == tag and r.get('label', 'BUZZ') == 'BUZZ']
        train, ref = intervals(trains), dict(intervals(buzzes))
        assert len(dict(train)) == len(train) and len(intervals(buzzes)) == len(ref)
        same = sum(t in ref for t, d in train)
        length = sum(t in ref and abs(ref[t]-d) <= Decimal('0.000001') for t, d in train)
        contained = sum(any(x <= t and t+d <= x+w+Decimal('0.000001')
                            for x, w in ref.items()) for t, d in train)
        times = sorted(round(Decimal(r['sfromtot'])*1000) for r in bins
                       if r['ind'] == tag and Decimal(r['duration']) == Decimal('.5')
                       and r['depth'] != 'NA' and np.isfinite(float(r['depth'])))
        assert len(times) == len(set(times))
        groups = groupby(enumerate(times), key=lambda pair: pair[1]-pair[0]*500)
        longest = max(len(list(g)) for _, g in groups)/2
        print(tag, 'BUZZ, btab, same start, also duration, contained, bins, longest s',
              len(train), len(ref), same, length, contained, len(times), longest)


def before(r, p, i, fs, *, quarter=None):
    """One minute ending when the cue window opens, same direction as B."""
    k = i-int(180*fs)
    d = p[k]-p[k-int(60*fs)]
    q = int(np.ceil(15*fs)) if quarter is None else quarter
    tail = p[k-q:k+1]
    if (abs(d) >= 20 and d*r.last > 0 and (p[k]-tail[0])*np.sign(d) >= 3
            and max((tail-p[k])*np.sign(d)) <= 2):
        return abs((p[k]-tail[0])/d), abs(r.recent/r.last)


def phases(marks, p, fs, low, high):
    # Enumerate the entire allowable lag, keeping starts together.
    for shift in (0, -20, 20):
        for n, x in enumerate(marks+shift, 1):
            counts = Counter()
            for t in range(int(x)+121, int(x)+181):
                if t-240 < low or t+60 > high:
                    continue
                i = int(t*fs)
                r = turn.travel('April', t/60, p, i, fs, counts)
                if r:
                    counts['travel ok'] += 1
                    if before(r, p, i, fs):
                        counts['pre ok'] += 1
                        counts['turn'] += r.turn()
            print('April shift, event, travel, pre, turn', shift, n,
                  counts['travel ok'], counts['pre ok'], counts['turn'])


def calves(folder):
    for name, digest in arrival.SHA.items():
        check(folder/name, digest)
    with pymupdf.open(folder/'calves.pdf') as pdf:
        fig, zoom = pdf[3].get_drawings(), pdf[5].get_drawings()
    for month, tag, low, high in [('April', '115aprh10', 10, 16803), ('May', '133bprh13', 2342, 16308)]:
        def data(name):
            mat = loadmat(folder/f'sw16_{name}.mat', variable_names=['p', 'fs'])
            return mat['fs'].item(), mat['p'].ravel()
        fs, p = data(tag)
        if month == 'April':
            rate, other = data('115bprh10')
            marks = arrival.april(fig, zoom, low, len(other)/rate)
            phases(marks, p, fs, low, high)
        else:
            _, (marks, _) = arrival.may(fig, data('133aprh10'), 1, (low, high))
        rows, flags, excluded = [], [], Counter()
        for t in range(high//60+1):
            if t*60-240 < low or t*60+60 > high:
                excluded['coverage'] += 1
                continue
            i = int(t*60*fs)
            assert np.isfinite(p[i-int(240*fs):i+1]).all()
            r = turn.travel(month, t, p, i, fs, excluded)
            if r:
                f = before(r, p, i, fs)
                if f:
                    rows.append((r, *f))
                    flags.append(int(any(120 < t*60-x <= 180 for x in marks)))
                else:
                    excluded['pre'] += 1
        print(month, 'grid, exclusions', high//60+1, dict(excluded))
        compare(rows, flags)


def compare(rows, flags, detail=True, *, selected=None):
    # One mark vs none. First construct allowable edges without reading outcomes.
    edges = []
    for i, (a, pre, now) in enumerate(rows):
        if flags[i] != 1:
            continue
        for j, (b, old, recent) in enumerate(rows):
            if flags[j] or a.who != b.who or a.last*b.last <= 0 or abs(a.depth-b.depth) > 150:
                continue
            if a.companions and turn.exposed(a.t) != turn.exposed(b.t):
                continue
            cost = (abs(a.depth-b.depth)/100 + abs(a.prev-b.prev)/40 + abs(a.last-b.last)/40
                    + abs(a.recent-b.recent)/10 + abs(a.t-b.t)/60
                    + sum(abs(x-y)/s for x, y, s in zip(a.companions, b.companions, (200, 60, 1, 1)))
                    + 10*(abs(pre-old)+abs(now-recent)))
            edges.append((cost, a.t, b.t, i, j, max(abs(pre-old), abs(now-recent)) <= .10,
                          abs(a.t-b.t) >= 5))
    used, pairs, err = set(), [], []
    for _, _, _, i, j, close, apart in sorted(edges):
        if not close or not apart or i in used or j in used:
            continue
        used.update((i, j))
        pairs.append((i, j))
    if selected is not None:
        selected.extend(pairs)
    for i, j in pairs:
        a, u, x = rows[i]
        b, v, y = rows[j]
        if detail:
            print('pair', a.who, a.t, b.t, np.round([u, v, x, y], 4), a.turn(), b.turn())
        if a.turn() != b.turn():
            rank = int(x < y)-int(y < x)
            p = np.array([.5+.1*rank, 1/(1+1.5**(-1-rank))])
            err.append((p-a.turn())**2)
    # Optimistic ceiling, never a prediction. Only now filter edges by outcome.
    if detail:
        outcomes = Counter()
        for _, _, _, i, j, close, apart in edges:
            a, _, x = rows[i]
            b, _, y = rows[j]
            if close and apart and a.turn() != b.turn():
                winner = 'mark' if a.turn() else 'control'
                slower = 'tie' if x == y else 'mark' if x < y else 'control'
                outcomes[winner, slower] += 1
                print('edge', a.who, a.t, b.t, winner, slower)
        print('all discordant edges by turn, slower', outcomes)
    bounds = []
    requirements = [(True, True)]
    if detail:
        requirements.extend([(False, True), (True, False), (False, False)])
    for need_close, need_apart in requirements:
        graph = np.zeros((len(rows), len(rows)), bool)
        for _, _, _, i, j, close, apart in edges:
            if (close or not need_close) and (apart or not need_apart):
                graph[i, j] = rows[i][0].turn() != rows[j][0].turn()
        bounds.append(int(sum(maximum_bipartite_matching(csr_matrix(graph)) >= 0)))
    if detail:
        print('qualifying by whale, marks and turns',
              Counter((r.who, z, r.turn()) for (r, _, _), z in zip(rows, flags)))
        print('pairs, discordant, losses, ceilings', len(pairs), len(err),
              np.mean(err, axis=0) if err else 'undefined', bounds)
    return len(pairs), len(err), bounds[0]


def gulf(folder):
    path = folder/'swss.pdf'
    check(path, 'd63abe59950191c69c88b3d9500b35614ffcc755d3626155e0e7b362204ed8e3')
    plots, tracks = trio_choice.gulf(path), turn.latte(folder/'latte.pdf')
    turn.align(tracks, plots)
    lookup = dict(zip(plots, 'BCA'))

    def assess(offset, depths, rotations=False):
        out, signals, first = turn.gulf_trials(depths, plots, offset)
        rows = []
        for r in out:
            i = (r.t*60-offset-2450)//3
            f = before(r, depths[lookup[r.who]], i, 1/3)
            if f:
                rows.append((r, *f))
        print('offset, pre excluded', offset, len(out)-len(rows))

        def flags(k):
            return [sum(int(z[(r.t-3-first-k) % len(z)]) for who, z in signals.items()
                        if who != r.who) for r, _, _ in rows]
        compare(rows, flags(0))
        if rotations:
            null = [compare(rows, flags(k), False) for k in range(1, len(signals['top']))]
            print('shifts, max pairs, max discordant, max ceiling', len(null), np.max(null, axis=0))

            late = {r.t: (r.last, now) for r, _, now in rows if r.who == 'low'}
            print('metres to tie at 766', late[766][0]*(late[766][1]-late[810][1]))

    for offset in [37732, 37702, 37762]:
        assess(offset, tracks, rotations=offset == 37732)
    for change in [.1, -.1]:
        print('depth perturbation (m)', change)
        bottom = tracks['A'].copy()
        bottom[(766*60-15-37732-2450)//3] += change
        assess(37732, dict(tracks, A=bottom))


if __name__ == '__main__':
    inputs, gulf_dir, dom_dir = map(Path, sys.argv[1:])
    archives(inputs)
    gulf(gulf_dir)
    calves(dom_dir)
