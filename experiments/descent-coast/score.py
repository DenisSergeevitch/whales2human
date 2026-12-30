"""One deployment, previous descents only. Indices in 0.1 s."""
import csv
import hashlib
import sys
from bisect import bisect_left, bisect_right
from collections import Counter
from decimal import Decimal as D
from math import ceil, floor
from pathlib import Path

import numpy as np
from scipy.io import loadmat

LO, END = 20, 267380
X = np.arange(80) - 39.5


def inputs(folder):
    mat = folder / 'sw15_061bprh10.mat'
    table = folder / 'dialogues.csv'
    assert hashlib.sha256(mat.read_bytes()).hexdigest() == '3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861'
    assert hashlib.sha256(table.read_bytes()).hexdigest() == '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'
    data = loadmat(mat, variable_names=['p', 'A', 'M', 'fs'], squeeze_me=True)
    assert data['fs'] == 10
    p = data['p'][:END]
    signals = np.stack([data[k][:END] for k in ('A', 'M')], axis=1)
    assert np.isfinite(p[LO:]).all() and np.isfinite(signals[LO:]).all()
    signals[LO:] = unit(signals[LO:])
    with table.open() as f:
        rows = {n: r for n, r in enumerate(csv.DictReader(f), 2)
                if r['REC'].startswith('sw061b')}
    return p, signals, rows


def unit(a):
    norms = np.linalg.norm(a, axis=2, keepdims=True)
    assert (norms > 0).all()
    return a / norms


def strength(block):
    b = block.reshape(80, 6)
    residual = b - b.mean(0) - np.outer(X, X @ b / (X @ X))
    return np.sqrt((residual**2).sum(0).reshape(2, 3).sum(1) / 80)


def descending(p, i):
    if i < LO + 161 or i + 400 > END:
        return 'coverage'
    if p[i-1] < 20 or np.min(p[i-160:i]) < 5 or not np.any(p[LO:i] < 5):
        return 'depth'
    if min(p[i-1]-p[i-81], p[i-81]-p[i-161]) < 2.4:
        return 'speed'
    return ''


def active(signals, i):
    a = strength(signals[i-160:i-80])
    b = strength(signals[i-80:i])
    if (np.minimum(a, b) < [.02, .01]).any() or (np.maximum(a, b) > 2*np.minimum(a, b)).any():
        return None
    return (a+b)/2


def wait(p, s, i, ref):
    for k in range(25):
        j = i + k*10
        if p[i:j+160].min() < 5:
            break
        if p[j+159] > p[i-1] and all((strength(s[m:m+80]) < ref/2).all() for m in (j, j+80)):
            return k
    return 25


def synthetic():
    j = np.arange(800)
    p = 100 + j/10
    a = unit(np.stack([.08*np.sin(2*np.pi*j/50), 0*j, 1+0*j], 1)[:, None, :].repeat(2, 1))
    ref = active(a, 400)
    assert ref is not None and wait(p, a, 400, ref) == 25
    a[400:] = [0, 0, 1]
    assert wait(p, a, 400, ref) == 0
    print('synthetic continue/stop 25/0')


def run(p, s, rows, shift):
    starts = sorted((D(r['TsTo'])*10 + shift, n) for n, r in rows.items())
    times = [a for a, _ in starts]
    count = Counter()
    seen = set()
    scores = []
    support = {}
    others, original, qualified = [], [], []
    dense = {}
    pool = []
    for c in range(190, END-399, 10):
        if descending(p, c) or bisect_left(times, c-100) != bisect_right(times, c):
            continue
        pool.append((c, active(s, c)))

    def context(i):
        return min(2, bisect_left(times, i-20) - bisect_left(times, i-300))

    def future(i):
        return int(bisect_left(times, i+400) > bisect_left(times, i))

    def qualify(history, depth, signal, a, b, i, n):
        if any(m != n and a-20 <= stamp <= b for stamp, m in history):
            return 'near'
        for point, label in [(floor(a), 'start'), (i, 'decision')]:
            reason = descending(depth, point)
            if reason:
                return label + '-' + reason
            if active(signal, point) is None:
                return label + '-effort'
        return 'ok'

    def velocity(i):
        return (p[i-1]-p[i-161])/16

    cues = []
    for a, n in starts:
        r = rows[n]
        if int(r['Whale']) <= 1:
            count['wearer'] += 1
        elif n in (52, 129) or int(r['nClicks']) < 3 or min(D(r['ICI1']), D(r['ICI2'])) <= 0:
            count['disputed/short'] += 1
        else:
            cues.append((a+10*(D(r['ICI1'])+D(r['ICI2'])), n, a))
    for b, n, a in sorted(cues, key=lambda x: (ceil(x[0]), x[1])):
        i = ceil(b)
        rule = qualify(starts, p, s, a, b, i, n)
        assert rule == qualify([(stamp, m) for stamp, m in starts if stamp <= b],
                               p[:i], s[:i], a, b, i, n)
        count[rule] += 1
        if rule != 'ok':
            continue
        qualified.append(i)
        dive = np.flatnonzero(p[LO:i] < 5)[-1] + LO + 1
        ref = active(s, i)
        close = []
        matches = []
        for c, base in pool:
            if c >= dive or c+400 > i:
                break
            dz = p[c-1]-p[i-1]
            dv = velocity(c)-velocity(i)
            if abs(dz) > 10 or abs(dv) > .25:
                continue
            close.append(c)
            if base is None or (np.abs(np.log(base/ref)) > np.log(1.5)).any():
                continue
            distance = (dz/10)**2 + (dv/.25)**2 + sum((np.log(base/ref)/np.log(1.5))**2)
            matches.append((distance, c))
        same = [(d, c) for d, c in matches if context(i) == context(c)]
        print('line, sample, dive, z, v, controls depth/full/context, first',
              n, i, dive, round(float(p[i-1]), 2), round(float(velocity(i)), 3),
              len(close), len(matches), len(same), dive not in seen)
        if not shift:
            # Search only times passing depth and speed before fitting motion.
            counts = np.zeros((3, 3), dtype=int)
            for c in range(LO+161, min(dive, i-399)):
                if abs(p[c-1]-p[i-1]) > 10 or abs(velocity(c)-velocity(i)) > .25:
                    continue
                pos = bisect_right(times, c)
                if bisect_left(times, c-100) != pos or descending(p, c):
                    continue
                if c not in dense:
                    dense[c] = active(s, c)
                base = dense[c]
                fit = base is not None and (np.abs(np.log(base/ref)) <= np.log(1.5)).all()
                kinds = np.array([True, fit, fit and context(c) == context(i)])
                if kinds[-1]:
                    others.append(c)
                for row, duration in enumerate((0, 400, 160)):
                    if pos == len(times) or times[pos] >= c+duration:
                        counts[row] += kinds
            support.setdefault(int(dive), []).append(counts.ravel())
        if dive in seen:
            continue
        seen.add(dive)
        for label, candidates in [('ordinary', matches), ('context', same)]:
            if not candidates:
                continue
            c = min(candidates)[1]
            if label == 'ordinary':
                original.append(c)
            y, h = [wait(p, s, j, active(s, j)) for j in (i, c)]
            changes = [y-h, abs(y-h)-abs(y-min(25, h+5))]
            prior = None
            if all(not descending(p, j) and active(s, j) is not None for j in (i-400, c-400)):
                u, v = [wait(p, s, j, active(s, j)) for j in (i-400, c-400)]
                prior = u-v
                print('placebo', n, u, v)
            print(label, n, c, 'waits', y, h, 'later starts', future(i), future(c), 'scores', changes)
            scores.append((label, changes, max(y, h) == 25, prior))
    if not shift:
        nonwearer = [a for a, n in starts if int(rows[n]['Whale']) > 1]
        for name, donors in [('original', original), ('dense context', others)]:
            dives = {np.flatnonzero(p[LO:j] < 5)[-1]+LO+1 for j in donors}
            print(name, 'donors total, unique, dives', len(donors), len(set(donors)), sorted(map(int, dives)))
            for events in [nonwearer, qualified]:
                missing = [j for j in donors if bisect_left(events, j) == bisect_left(events, j+400)]
                print('no other start' if events is nonwearer else 'no qualified cue', len(missing),
                      missing if name == 'original' else '')
    for d, group in support.items():
        print('full resolution', d, group[0], np.sum(group, axis=0))
    print('clock shift in samples', shift, 'rows', len(rows), count, 'dives', len(seen))
    for label in ('ordinary', 'context'):
        for drop in (False, True):
            values = [v for k, v, cap, _ in scores if k == label and not (drop and cap)]
            print(label, 'drop caps', drop, 'pairs', len(values))
            if values:
                print('mean gap, saving', np.mean(values, axis=0))
            if len(values) > 1:
                loo = (np.sum(values, axis=0)-np.array(values))/(len(values)-1)
                print('delete one', loo.min(0), loo.max(0))
    pairs = [(v[0], pre) for k, v, _, pre in scores if k == 'ordinary' and pre is not None]
    if pairs:
        print('paired ordinary, placebo', len(pairs), np.mean(pairs, axis=0))


if __name__ == '__main__':
    synthetic()
    files = inputs(Path(sys.argv[1]))
    for offset in (0, -5, 5):
        run(*files, offset)
