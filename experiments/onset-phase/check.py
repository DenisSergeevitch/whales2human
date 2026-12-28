"""Independent replay from source rows, by individual bin and Newton iteration."""
from bisect import bisect_left
import csv
from collections import defaultdict
from decimal import Decimal
import hashlib
from math import log, log1p
import sys

import numpy as np

UNIT = 1_000_000_000
STEP = UNIT // 4
DAYS = '106 114 119 061 078 085 090'.split()
SHA = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'


def rows(path):
    with open(path, 'rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != SHA:
            raise ValueError('wrong input')
    groups = defaultdict(list)
    wear = []
    with open(path, encoding='utf-8', newline='') as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            tag = row['Tag']
            if tag[2:5] not in DAYS or not row['Focal']:
                continue
            n = int(float(row['nClicks']))
            t = int(round(Decimal(row['TsTo'])*UNIT))
            ici = [row[f'ICI{k}'] for k in range(1, n) if k <= 40]
            duration = (sum(round(UNIT*Decimal(x)) for x in ici)
                        if len(ici) == n-1 and all(float(x)>0 for x in ici)
                        else round(UNIT*Decimal(row['Duration'])))
            b = int(float(row['Focal']))
            groups[tag, row['REC']].append((t, i, t+duration, n, b))
            if b:
                wear.append((i, tag, n, list(map(float, ici))))
    bad = set()
    for i, t, n, x in wear:
        for j, u, m, y in wear:
            if i < j and m == n and t[:-1] == u[:-1] and t != u and x:
                if all(abs(a-b) < .002 for a, b in zip(x, y)):
                    bad.update((i, j))
    return groups, bad


def intervals(groups, exclude):
    # Each potential issue has its own survival interval in clock phase.
    # Split that interval at all edges crossing an A or B mark or the target.
    for (tag, _), stream in groups.items():
        a = sorted(r[0] for r in stream if not r[4])
        b = sorted(r for r in stream if r[4] and r[1] not in exclude)
        bt = [r[0] for r in b]
        for j in range(len(b)-1):
            start, p, end, n, _ = b[j]
            hit, q = b[j+1][:2]
            if not STEP <= hit-end <= 30*UNIT:
                continue
            prev = start-b[j-1][2] if j else 0
            missing = not (0 < prev <= 30*UNIT)
            fixed = [log(n), log(max(.001, (end-start)/UNIT)),
                     0. if missing else log(prev/UNIT), float(missing)]
            for k, t0 in enumerate(range(end, hit+1, STEP)):
                stop = min(STEP, hit-t0+1)
                cuts = {0, stop}
                if 0 <= hit-t0-STEP < stop:
                    cuts.add(hit-t0-STEP+1)
                for times, lags in [(a, [-3, -1, 0, 2, 120]), (bt, [240])]:
                    for lag in lags:
                        z = t0-lag*STEP
                        cuts.update(r-z+1 for r in times[bisect_left(times, z):bisect_left(times, z+stop)])
                edges = sorted(cuts)
                for left, right in zip(edges, edges[1:]):
                    t = t0+left
                    count = bisect_left(a, t)-bisect_left(a, t-30*UNIT)
                    own = bisect_left(bt, t)-bisect_left(bt, t-60*UNIT)
                    c = bisect_left(a, t) > bisect_left(a, t-2*STEP)
                    future = bisect_left(a, t+3*STEP) > bisect_left(a, t+STEP)
                    level = sum(k >= h for h in [2, 4, 8, 16, 32])
                    yield [DAYS.index(tag[2:5]), p, q, left, right, int(hit < t+STEP),
                           level, *fixed, log1p(own), log1p(count), int(not count), int(c), int(future)]


def newton(f, y, fit, test):
    # The first level has no events in training or testing. Use its limiting
    # log likelihood (zero), retaining its rows in the scaling statistics.
    z = f[:, 1:]
    sd = z[fit].std(0)
    sd[sd == 0] = 1
    x = np.c_[np.eye(6)[f[:, 0].astype(int), 1:], (z-z[fit].mean(0))/sd]
    use = f[:, 0] > 0
    assert not y[~use].any()
    a, b = x[fit & use], y[fit & use]
    penalty = np.diag([0.]*5 + [1.]*(f.shape[1]-1))
    w = np.zeros(x.shape[1])
    for _ in range(60):
        p = 1/(1+np.exp(-(a@w)))
        gradient = a.T@(p-b)+penalty@w
        if max(abs(gradient)) < 1e-8:
            break
        w -= np.linalg.solve(a.T@(a*(p*(1-p))[:, None])+penalty, gradient)
    else:
        raise ArithmeticError('Newton did not converge')

    def score(features):
        a1 = x[test].copy()
        if features is not None:
            a1[:, -1] = (features[test]-z[fit, -1].mean())/sd[-1]
        v = a1@w
        return np.where(use[test], y[test]*v-np.logaddexp(0, v), 0.)/log(2)

    return score

def verify(table):
    day, _, q, left, right, y = table[:, :6].T.astype(np.int64)
    data = table[:, 6:]
    real, future = np.zeros(len(y)), np.zeros(len(y))
    weight = np.empty(len(y))
    for d in np.unique(day):
        test = day == d
        fit = (~test) & (left == 0)
        weight[test] = 1/len(set(q[test]))/len(set(day))
        base = newton(data[:, :-2], y, fit, test)(None)
        extended = newton(data[:, :-1], y, fit, test)
        real[test] = extended(None)-base
        future[test] = extended(data[:, -1])-base
    edges, inverse = np.unique(np.r_[left, right], return_inverse=True)
    spans = np.diff(edges)/STEP
    print(f'{len(set(q))} gaps, {sum(left == 0)} bins, {sum(y[left == 0])} first-phase events')
    for name, values in [('recent', real), ('future', future)]:
        gains = np.cumsum(np.bincount(inverse, np.r_[weight*values, -weight*values]))[:-1]
        print(name, f'zero {gains[0]:+.8f} min {gains.min():+.8f} mean {gains@spans:+.8f} '
              f'max {gains.max():+.8f} share below .02 {(gains<.02)@spans:.6f} '
              f'minimum starts at {edges[np.argmin(gains)]} ns')


if __name__ == '__main__':
    groups, disputed = rows(sys.argv[1])
    print(len(disputed), 'disputed')
    for removed in (set(), disputed):
        table = np.array(list(intervals(groups, removed)))
        verify(table)
        verify(table[table[:, 0] != DAYS.index('061')])
