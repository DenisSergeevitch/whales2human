"""Recount independently using vectorized dive boundaries and least squares."""
import csv
import hashlib
import sys
from fractions import Fraction
from functools import lru_cache
from math import ceil, floor
from pathlib import Path

import numpy as np
from scipy.io import loadmat

folder = Path(sys.argv[1])
mat, table = folder / 'sw15_061bprh10.mat', folder / 'dialogues.csv'
for file, digest in [
    (mat, '3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861'),
    (table, '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'),
]:
    assert hashlib.file_digest(file.open('rb'), 'sha256').hexdigest() == digest
data = loadmat(mat)
assert data['fs'].item() == 10
p = data['p'].ravel()[:267380]
sensors = []
for k in 'AM':
    a = data[k][:len(p)]
    sensors.append(a / np.sqrt((a*a).sum(axis=1))[:, None])
design = np.column_stack((np.ones(80), np.arange(80)))


@lru_cache(None)
def power(j):
    values = []
    for sensor in sensors:
        w = sensor[j:j+80]
        fit = np.linalg.lstsq(design, w, rcond=None)[0]
        values.append(np.linalg.norm(w-design@fit)/np.sqrt(80))
    return np.array(values)


@lru_cache(None)
def effort(j):
    early, late = power(j-160), power(j-80)
    if min(early[0], late[0]) < .02 or min(early[1], late[1]) < .01:
        return None
    if np.any(early > 2*late) or np.any(late > 2*early):
        return None
    return (early+late)*.5


below = np.where((np.arange(len(p)) >= 20) & (p < 5), np.arange(len(p))+1, 0)
dives = np.r_[0, np.maximum.accumulate(below)]
depth = np.r_[0, p]
rate = (depth - np.roll(depth, 160))/16
gain = depth - np.roll(depth, 80)
grid = np.arange(len(depth))
good = ((grid >= 181) & (grid <= len(p)-400) & (dives > 0) &
        (grid-dives >= 160) & (depth >= 20) & (gain >= 2.4) &
        (np.roll(gain, 80) >= 2.4))


def latency(i):
    candidates = []
    for j in range(i, i+241, 10):
        if (min(p[i:j+160]) >= 5 and p[j+159] > p[i-1] and
                np.all(2*np.maximum(power(j), power(j+80)) < effort(i))):
            candidates.append((j-i)//10)
    return min(candidates, default=25)


with table.open() as f:
    rows = [(no, r) for no, r in enumerate(csv.DictReader(f), 2)
            if r['REC'][:6] == 'sw061b']


def recount(offset):
    stamps = [Fraction(r['TsTo'])*10 + offset for _, r in rows]
    calls = np.array(sorted(map(float, stamps)) + [np.inf])
    next_call = calls[np.searchsorted(calls, grid)]
    pool = grid[good & (calls[np.searchsorted(calls, grid-100)] > grid)]
    if offset:
        pool = pool[pool % 10 == 0]
    cues = []
    for a, (no, r) in zip(stamps, rows):
        if no in {52, 129} or int(r['Whale']) == 1 or int(r['nClicks']) < 3:
            continue
        x, y = Fraction(r['ICI1']), Fraction(r['ICI2'])
        t = a + 10*(x+y)
        if min(x, y) <= 0 or sum(a-20 <= w <= t for w in stamps) != 1:
            continue
        if all(good[j] and effort(j) is not None for j in (floor(a), ceil(t))):
            cues.append((ceil(t), no))
    print('shift', offset, 'cues', len(cues))
    groups = {}
    donors, original_donors = [], []
    labels = ['depth', 'effort', 'context', 'depth40', 'effort40',
              'context40', 'depth16', 'effort16', 'context16']

    def history(i):
        return min(2, np.searchsorted(calls, i-20) - np.searchsorted(calls, i-300))

    for i, no in sorted(cues):
        dive = int(dives[i])
        first = dive not in groups
        physical = pool[(pool < dive) & (pool+400 <= i) &
                        (np.abs(depth[pool]-depth[i]) <= 10) &
                        (np.abs(rate[pool]-rate[i]) <= .25)]
        full = []
        for j in physical:
            w = effort(j)
            if w is not None and np.all(w*3 >= effort(i)*2) and np.all(w*2 <= effort(i)*3):
                full.append(int(j))
        social = [j for j in full if history(j) == history(i)]
        donors.extend(social)
        options = [physical, full, social]
        counts = [sum(next_call[j]-j >= delta for j in js)
                  for delta in (0, 400, 160) for js in options]
        lead = max(((next_call[j]-j)/10 for j in full), default=-1)
        groups.setdefault(dive, []).append((no, counts, float(lead)))
        original = [[int(j) for j in js if j % 10 == 0] for js in options]
        print('roster', no, i, dive, *map(len, original))

        def cost(j):
            difference = [(depth[i]-depth[j])*.1, (rate[i]-rate[j])*4,
                          *(np.log(effort(i)/effort(j))/np.log(1.5))]
            return np.linalg.norm(difference), j

        if first:
            for label, js in zip(('ordinary', 'context'), original[1:]):
                if not js:
                    continue
                j = min(js, key=cost)
                if label == 'ordinary':
                    original_donors.append(j)
                a, b = latency(i), latency(j)
                earlier = [i-400, j-400]
                pre = [latency(m) for m in earlier] if all(
                    good[m] and effort(m) is not None for m in earlier) else []
                print(label, no, j, a, b, 'saving', abs(a-b)-abs(a-min(25, b+5)),
                      'placebo', pre, 'next in seconds', (next_call[j]-j)/10)
    if offset == 0:
        other = [a for a, (_, r) in zip(stamps, rows) if int(r['Whale']) != 1]
        for chosen in (original_donors, donors):
            print('donor count, unique, dives', len(chosen), len(set(chosen)), np.unique(dives[chosen]))
            for stamps_to_test in (other, [t for t, _ in cues]):
                missing = [j for j in chosen if not any(j <= t < j+400 for t in stamps_to_test)]
                print('missing', len(missing), missing if chosen is original_donors else '')
        print('all samples', *labels, 'max lead')
        for d, group in groups.items():
            n, counts, lead = group[0]
            print('first', d, n, np.array(counts), lead)
            print('any', d, len(group), np.sum([row[1] for row in group], axis=0),
                  max(row[2] for row in group))
        for mode in ('first', 'any'):
            total = np.zeros(len(labels), dtype=int)
            for group in groups.values():
                chosen = group[:1] if mode == 'first' else group
                total += np.any([row[1] for row in chosen], axis=0)
            print(mode, 'dives', total)


for shift in (0, -5, 5):
    recount(shift)
