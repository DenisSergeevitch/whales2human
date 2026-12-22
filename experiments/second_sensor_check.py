"""Re-read logged locators, not the sampling code. Refit with augmented least squares."""
from collections import defaultdict, Counter
import csv
from decimal import Decimal
import math
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat
from scipy.signal import butter, lfilter

root = Path(sys.argv[1])
rows = [r.split() for r in Path(sys.argv[2]).read_text().splitlines()]
with (root/'dswp-2014-2016-retagged-maor-2025.csv').open() as source:
    codas = dict(enumerate(csv.DictReader(source), 2))


def moment(i, wait):
    row = codas[i]
    end = Decimal(row['TsTo'])
    for j in range(1, int(row['nClicks'])):
        end += Decimal(row[f'ICI{j}'])
    return end + Decimal(wait)/2


def compute(time):
    sample = time*hz
    k = int(sample)
    begin = k+1-3*width
    cycles = up[(up >= begin) & (up <= k)]
    period = Decimal(str(np.median(np.diff(cycles))))
    future = Decimal(int(cycles[-1]))
    while future <= sample:
        future += period
    deadline = future+period/2
    a = values[begin:k+1-width]
    test = values[k+1-width:k+1]
    add = np.sqrt(.01*np.sum(a[:, 1:]**2))
    design = np.vstack((a[:, 1:], add*np.eye(3)))
    beta, *_ = np.linalg.lstsq(design, np.r_[a[:, 0], np.zeros(3)], rcond=None)
    error = np.sqrt(np.mean((test[:, 1:] @ beta-test[:, 0])**2)/np.mean(test[:, 0]**2))
    z = values[k:int(deadline+period/10)+1, 1:] @ beta
    when = next((h+k for h in range(1, len(z)) if z[h-1] < 0 <= z[h]), math.inf)
    delay = int(up[np.searchsorted(up, k+1)] > int(deadline))
    late = [int(when > int(deadline+period*shift/10)) for shift in (-1, 0, 1)]
    code = str(delay)+str(late[1]) if error <= .60 else 'x'
    return k, int(deadline), delay, code, error, when, np.array(late)*delay


def summarize(phase, matched):
    seen = set()
    for version in ('all', 'distinct'):
        by_day = defaultdict(list)
        for tag, idx, other, hits in matched:
            key = {(tag, s) for s in other}
            if version == 'distinct':
                if key & seen:
                    continue
                seen |= key
            by_day[tag[:3]].append(hits)
        sums = []
        for day, sets in by_day.items():
            n = np.array(sets)
            # If m of six have joint delays, odds 2 gives the coda
            # probability 2m/(6+m) instead of m/6.
            ratio = (1+n[:, 0, :])*6/(6+n.sum(axis=1))
            sums.append(np.log(ratio).mean(axis=0))
        totals = np.array([a for v in by_day.values() for a in v])
        print(phase, version, len(totals), len(sums), totals[:, 0].sum(0),
              totals[:, 1:].sum((0, 1)), np.round(np.mean(sums, axis=0), 8))


matched = defaultdict(list)
checks = defaultdict(Counter)
for tag in sorted(set(r[1] for r in rows if r[0] == 'cue')):
    path, = root.glob('sw??_'+tag+'prh*.mat')
    phase = 'early' if path.name[2:4]+tag[:3] <= '15090' else 'later'
    data = loadmat(path, variable_names=['pitch', 'M', 'fs'], squeeze_me=True)
    hz = Decimal(str(data['fs']))
    width = int(hz*10)
    p = np.column_stack((data['pitch'], data['M']))
    b, a = butter(2, [.2/float(hz), .7/float(hz)], btype='band')
    values = lfilter(b, a, np.nan_to_num(p), axis=0)
    y = values[:, 0]
    up = np.where((y[1:] >= 0) & (y[:-1] < 0))[0]+1
    for r in rows:
        if r[1] != tag:
            continue
        if r[0] == 'cue':
            wait, i = int(r[2]), int(r[3])
            k, edge, delay, code, err, when, _ = compute(moment(i, wait))
            assert (k, edge, delay) == tuple(map(int, r[4:7])) and code == r[7], r
            assert abs(err-float(r[8])) < 6e-6
            checks[phase, wait][code if code != 'x' else 'x'+str(delay)] += 1
            if delay:
                print('late', tag, wait, i, code, k, edge, when, round(err, 5))
        if r[0] == 'matched':
            ix = int(r[2])
            controls = list(map(Decimal, r[3:8]))
            out = [compute(t) for t in [moment(ix, 1), *controls]]
            assert [v[3] for v in out] == r[8:], r
            matched[phase].append((tag, ix, controls, [v[-1] for v in out]))
for key, value in checks.items():
    print('recount', *key, sum(value.values()), dict(value))
for key, sets in matched.items():
    summarize(key, sets)
