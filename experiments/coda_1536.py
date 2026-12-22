"""Alternating intervals on A and three outcomes of roll on B."""
from pathlib import Path
import runpy
import sys
import numpy as np
from scipy.spatial.distance import cdist

S = 10**9


def classify(residual):
    # Column zero precedes the first eligible crossing.
    side = residual >= 0
    crossing = side[:, 1:] != side[:, :-1]
    small = abs(residual[:, 1:]) <= 5
    one = crossing[:, :-1] & small[:, :-1] & crossing[:, 1:]
    two = (crossing[:, :-2] & small[:, :-2] & ~crossing[:, 1:-1]
           & small[:, 1:-1] & crossing[:, 2:])
    count = crossing.sum(1)
    label = np.select([one.any(1) | two.any(1), count >= 2], [0, 1], default=2)
    return count, label


def build(api, data, day, b, shift, width):
    l, r, origin = api['PAIRS'][day]
    delay = {day+l: 0, day+r: origin*10**7+shift*S}
    a, = delay.keys()-{b}
    x, y = [data[k][0]+delay[k] for k in (a, b)]
    end = min(len(data[k][1]['p'])//10+delay[k]//S+1 for k in (a, b))
    grid = np.arange(0, end+1, 12)
    grid = grid[(grid-60)*S >= max(x[0], y[0])]

    def count(v, start, stop):
        return v.searchsorted(stop*S, 'right')-v.searchsorted(start*S, 'right')

    present = grid[(count(x, grid-60, grid) > 0) & (count(y, grid-60, grid) > 0)]
    good, _, gap = api['signals'](x, present-1)
    regular = present[good & ~gap]
    q = regular[[not api['copies'](x, y, t) for t in regular]]
    pos = x.searchsorted((q-1)*S, 'right')
    gaps = np.diff(x[pos[:, None]+np.arange(-5, 0)])
    signs = np.sign(np.diff(gaps))
    cue = (signs[:, :-1]*signs[:, 1:] < 0).all(1)
    A, B = [api['bins'](data[k][1], delay[k], q) for k in (a, b)]
    own, vb = api['history'](B)
    extra, va = api['history'](A)
    valid = va & vb & (abs(A[1][:, :20]) <= 60).all(1) & (abs(B[1][:, :20]) <= 60).all(1)

    roll = np.unwrap(B[3][:, :32], period=360, axis=1)
    means = np.lib.stride_tricks.sliding_window_view(roll, width, axis=1).mean(2)
    center = means[:, 8-width:]
    residual = roll[:, 7:]-center
    past_n, past = classify(residual[:, :13])
    own += [count(y, q-10, q)/10, roll[:, 7:20].std(1)/20, (center[:, 12]-center[:, 0])/20,
            past_n/4, past == 0]
    extra += [count(x, q-20, q-10)/10, np.median(gaps, axis=1)/S]
    trend = np.sign(B[0][:, 19]-B[0][:, 14])

    complete = np.isfinite(roll[:, 20:]).all(1)
    kept = valid & complete
    print('flow', shift, width, b, len(grid), len(present), len(regular), len(q), valid.sum(),
          *[int((s & c).sum()) for s in (valid & ~complete, kept) for c in (cue, ~cue)])
    n, outcome = classify(residual[:, 12:])
    meta = np.column_stack((q, cue, trend, past_n, past, n, outcome))
    return meta[kept].astype(int), np.column_stack(own+extra)[kept]


def predict(test, train):
    counts = np.ones((len(test), 3), int)
    for x, y in train:
        d = cdist(test, x, 'cityblock')
        j = np.argsort(d, kind='stable')[:, :12]
        counts += np.eye(3, dtype=int)[y[j]].sum(1)
    return counts


def rotate(m):
    flags = np.zeros(len(m), bool)
    for sign in (-1, 0, 1):
        idx = m[:, 2] == sign
        flags[idx] = np.roll(m[idx, 1], 1)
    return flags


def errors(y, shared, own):
    s = shared/27
    return np.column_stack([((p-np.eye(3)[y])**2).sum(1)
                            for p in (.95*s+[.05, 0, 0], s, own/27)])


def run(api, data, extract, vote, shuffle, score):
    for shift, width in [(0, 4), (0, 2), (0, 6), (-1, 4), (1, 4)]:
        bank = {b: extract(api, data, d, b, shift, width) for d, (l, r, _) in api['PAIRS'].items()
                for b in (d+l, d+r)}
        results = []
        for d in api['PAIRS']:
            training = []
            for day in sorted(set(api['PAIRS'])-{d}):
                pairs = [bank[b] for b in sorted(bank) if b.startswith(day)]
                x = np.vstack([f for m, f in pairs])
                assert len(x) >= 12
                training.append((x, np.concatenate([m[:, 6] for m, f in pairs])))
            rows = []
            for b in sorted(k for k in bank if k.startswith(d)):
                m, x = bank[b]
                shared = vote(x, training)
                own = vote(x[:, :11], [(f[:, :11], y) for f, y in training])
                rotated = shuffle(m)
                e = score(m[:, 6], shared, own)
                for i in range(len(m)):
                    print('case', shift, width, b, *m[i], int(rotated[i]), *shared[i], *own[i],
                          *(f'{v:.8f}' for v in e[i]))
                print('direction', shift, width, b, *np.bincount(m[m[:, 1] == 1, 6], minlength=3))
                rows.append((m, e, rotated))
            m, e, rotated = map(np.concatenate, zip(*rows))
            cue = m[:, 1] > 0
            gain = e[:, 1]-e[:, 0]
            values = [*e[cue].mean(0), gain[rotated].mean()]
            results.append(values)
            print('day', shift, width, d, len(m), cue.sum(), *np.bincount(m[cue, 6], minlength=3),
                  *np.bincount(m[~cue, 6], minlength=3), int((cue & rotated).sum()),
                  *(f'{v:.8f}' for v in values))
        print('mean', shift, width, *(f'{v:.8f}' for v in np.mean(results, axis=0)))


if __name__ == '__main__':
    api = runpy.run_path(sys.argv[1])
    run(api, api['load'](*map(Path, sys.argv[2:])), build, predict, rotate, errors)
