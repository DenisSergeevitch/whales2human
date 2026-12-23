"""Can steadier detections on A favor B's four-second depth extrapolation?"""
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.spatial.distance import cdist

S = 10**9


def build(api, data, day, b, shift):
    l, r, offset = api['PAIRS'][day]
    delay = {day+l: 0, day+r: offset*10**7+shift*S}
    a, = delay.keys()-{b}
    x, y = [data[k][0]+delay[k] for k in (a, b)]
    grid = np.arange(0, min(x[-1], y[-1])//S-7, 8)
    grid = grid[(grid-60)*S >= max(x[0], y[0])]
    end = x.searchsorted((grid-1)*S, 'right')
    intervals = np.diff(x[np.maximum(0, end[:, None]+np.arange(-9, 0))])
    regular = ((intervals >= S//5) & (intervals <= 3*S//2)).all(1)
    recent = (end >= 9) & regular & ((grid-1)*S-x[end-1] < 2*S)
    t = grid[recent]
    ok = np.array([not api['copies'](x, y, q) for q in t])
    q = t[ok]
    gaps = intervals[recent][ok]
    near = abs(np.diff(gaps)) <= S//50
    cue = near[:, 4:].sum(1) > near[:, :3].sum(1)

    def history(k):
        m = data[k][1]
        series = api['bins'](m, delay[k], q)
        before = api['bins'](m, delay[k], q-12)
        features, valid = api['history'](series)
        full = np.isfinite([v[:, :12] for v in before]).all((0, 2))
        return features, valid & full, np.column_stack((before[0][:, :12], series[0]))

    extra, va, _ = history(a)
    own, vb, z = history(b)

    def forecasts(j):
        return np.array([z[:, j]+(z[:, j]-z[:, j-n])*(8/n) for n in (4, 16)])

    short, long = forecasts(31)
    width = short-long
    previous = abs(forecasts(23)-z[:, 31])
    error = abs(forecasts(31)-z[:, 39])
    eligible = va & vb & (abs(width) > 2)
    future = np.isfinite(z[:, 39])
    keep = eligible & future
    print('flow', b, len(grid), len(t), len(q), (va & vb).sum(), eligible.sum(),
          *[int((s & c).sum()) for s in (eligible & ~future, keep) for c in (cue, ~cue)])

    counts = y.searchsorted(q*S, 'right')-y.searchsorted((q-10)*S, 'right')
    own += [counts/10, width/5, abs(width)/5, (z[:, 31]-2*z[:, 27]+z[:, 23])/2,
            previous[0]/5, previous[1]/5]
    extra += [np.median(gaps, axis=1)/S,
              (x.searchsorted((q-10)*S, 'right')-x.searchsorted((q-20)*S, 'right'))/10]
    meta = np.column_stack((q, cue, np.sign(width), np.sign(z[:, 31]-z[:, 15]),
                            error[0] < error[1], abs(width) > 3, previous[0] >= previous[1]))
    return meta[keep].astype(int), np.column_stack(own+extra)[keep], error.T[keep]


def predict(test, train):
    count = np.ones(len(test), int)
    for x, y in train:
        distance = cdist(test, x, 'cityblock')
        count += y[np.argsort(distance, kind='stable')[:, :12]].sum(1)
    return count


def rotate(m):
    flags = np.zeros(len(m), bool)
    groups = 3*m[:, 2]+m[:, 3]
    for key in np.unique(groups):
        idx = groups == key
        flags[idx] = np.roll(m[idx, 1], 1)
    return flags


def errors(y, shared, own):
    s = shared/26
    return np.column_stack([(p-y)**2 for p in (.95*s+.05, s, own/26, .95*s, 1, 0)])


def run(api, data, extract, vote, shuffle, score):
    for shift, configs in [(0, [('base', None), ('wide', 5), ('prior', 6)]),
                           (-1, [('early', None)]), (1, [('late', None)])]:
        bank = {b: extract(api, data, d, b, shift) for d, (l, r, _) in api['PAIRS'].items()
                for b in (d+l, d+r)}
        for mode, column in configs:
            sample = {}
            for b, (m, x, e) in bank.items():
                keep = slice(None) if column is None else m[:, column] > 0
                sample[b] = m[keep], x[keep], e[keep]
            results = []
            for d in api['PAIRS']:
                train = []
                for day in sorted(set(api['PAIRS'])-{d}):
                    data_day = [sample[b] for b in sorted(sample) if b.startswith(day)]
                    features = np.vstack([x for m, x, e in data_day])
                    assert len(features) >= 12
                    train.append((features, np.concatenate([m[:, 4] for m, x, e in data_day])))
                rows = []
                for b in sorted(k for k in sample if k.startswith(d)):
                    m, x, e = sample[b]
                    s = vote(x, train)
                    own = vote(x[:, :12], [(f[:, :12], y) for f, y in train])
                    rotated = shuffle(m)
                    loss = score(m[:, 4], s, own)
                    for i in range(len(m)):
                        print('case', mode, b, *m[i], int(rotated[i]), s[i], own[i],
                              *(f'{v:.7f}' for v in [*e[i], *loss[i]]))
                    print('direction', mode, b, *np.bincount(m[m[:, 1] == 1, 4], minlength=2))
                    rows.append((m, loss, rotated, e))
                m, loss, rotated, e = map(np.concatenate, zip(*rows))
                cue = m[:, 1] > 0
                gain = loss[:, 1]-loss[:, 0]
                values = [*loss[cue].mean(0), gain[rotated].mean(), *e[cue].mean(0)]
                results.append(values)
                print('day', mode, d, len(m), cue.sum(), m[cue, 4].sum(),
                      int((e[cue, 0] == e[cue, 1]).sum()), *(f'{v:.8f}' for v in values))
            print('mean', mode, *(f'{v:.8f}' for v in np.mean(results, axis=0)))


if __name__ == '__main__':
    api = runpy.run_path(sys.argv[1])
    run(api, api['load'](*map(Path, sys.argv[2:])), build, predict, rotate, errors)
