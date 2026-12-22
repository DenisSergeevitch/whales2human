"""Leave one deployment date out. Forecast a return, a long gap or neither."""
import sys
import runpy
from collections import Counter
from pathlib import Path

import numpy as np

source = runpy.run_path(str(Path(__file__).with_name('coda_1141.py')))
S = 10**9
PAIRS = source['PAIRS']


def exits(t):
    w = np.lib.stride_tricks.sliding_window_view(np.diff(t), 9)
    valid = (w[:, :-1].min(1) >= S//5) & (w[:, :-1].max(1) <= 3*S//2)
    valid &= w[:, -1] < 2*S
    i = np.flatnonzero(valid)
    a = w[i, :-1]
    twice = np.sort(a, axis=1)[:, 3:5].sum(1)
    aligned = (8*a.min(1) >= 3*twice) & (8*a.max(1) <= 5*twice)
    outside = (8*w[i, -1] < 3*twice) | (8*w[i, -1] > 5*twice)
    last = -100*S
    for j in i[aligned & outside]+9:
        if t[j]-last >= 20*S:
            last = t[j]
            yield j


def event(t, j, m):
    stop = t[j]+20*S
    run = 0
    for k in range(j+1, len(t)):
        gap = t[k]-t[k-1]
        if gap >= 2*S and t[k-1]+2*S <= stop:
            return 1
        if t[k] > stop:
            return 2
        run = run+1 if 3*m <= 4*gap <= 5*m else 0
        if run == 3:
            return 0
    return 2


def state(a, time):
    r = source['run_at'](a, time, 8, 3*S//2)
    if r is None:
        return
    i, g = r
    m = np.median(g)
    return i, m, int(10*g.min() >= 9*m and 10*g.max() <= 11*m)


def panel(data, day, shift):
    pair, delta = PAIRS[day]
    tags = []
    for name, off in zip(pair, (0, delta*(S//100)+shift*S)):
        t, z, key = data[day+name]
        tags.append((t+off, z, key))
    flow = Counter()
    records = []
    for u in range(2):
        b, zb, keys = tags[u]
        a, za, _ = tags[1-u]
        past = []
        for j in exits(b):
            flow['spaced'] += 1
            q = b[j]
            t = q-3*S
            if q < b[0]+60*S or q+20*S > b[-1]:
                flow['edge'] += 1
                continue
            g = np.diff(b[j-9:j])
            m = np.median(g)
            previous = [y for stamp, y in past if q-stamp <= 120*S]
            recovered = (1+previous.count(0))/(2+len(previous))
            y = event(b, j, m)
            past.append((q, y))
            run = state(a, t)
            if run is None or t < a[0]+20*S:
                flow['A'] += 1
                continue
            i, am, flag = run
            if not np.isfinite([za[i], za[i-8], zb[j], zb[j-9]]).all():
                flow['depth'] += 1
                continue
            if source['copies'](a, b, t, 4, 5):
                flow['copies'] += 1
                continue
            old = state(a, t-30*S)
            ratio = np.log((b[j]-b[j-1])/m)
            x = [np.log(m/S), ratio, abs(ratio), np.ptp(g)/m, zb[j],
                 zb[j]-zb[j-9], recovered, za[i], za[i]-za[i-8],
                 (t-a[i])/S, np.log(am/S), flag, 0 if old is None else old[2]]
            records.append((pair[u], keys[j], y, *x))
    return records, dict(flow)


def predict(train, test):
    y = np.eye(3)[train[:, 0].astype(int)]
    def fit(end):
        x = train[:, 1:end+1]
        z = test[:, 1:end+1]
        scale = x.std(0)
        scale[scale == 0] = 1.
        z = (z-x.mean(0))/scale
        x = (x-x.mean(0))/scale
        beta = np.linalg.solve(x.T@x+10*np.eye(end), x.T@(y-y.mean(0)))
        p = np.maximum(.001, y.mean(0)+z@beta)
        return p/p.sum(1, keepdims=True)
    shared = fit(11)
    def update(flag):
        return shared+.1*flag[:, None]*(np.array([1, 0, 0])-shared)
    return [np.tile(y.mean(0), (len(test), 1)), fit(7), shared,
            update(test[:, 12]), update(test[:, 13]), fit(12)]


def run(data, collect=panel, models=predict):
    for shift in (0, -1, 1):
        parts = {}
        for day in PAIRS:
            records, counts = collect(data, day, shift)
            parts[day] = np.array([r[2:] for r in records], float)
            if shift == 0:
                print('flow', day, counts)
            if '--cases' in sys.argv:
                for tag, row, event_id, *x in records:
                    print('case', shift, day+tag, row, event_id, *(round(v, 8) for v in x))
        losses = []
        for day, test in parts.items():
            train = np.vstack([v for k, v in parts.items() if k != day])
            ps = models(train, test)
            y = np.eye(3)[test[:, 0].astype(int)]
            loss = np.array([np.mean(np.sum((p-y)**2, axis=1)) for p in ps])
            losses.append(loss)
            steady = test[:, 12] == 1
            print('score', shift, day, len(test), *y.sum(0).astype(int),
                  *y[steady].sum(0).astype(int), *(f'{v:.8f}' for v in loss))
        avg = np.mean(losses, axis=0)
        drop = (len(parts)*avg-losses)/(len(parts)-1)
        print('mean', shift, *(f'{v:.8f}' for v in avg))
        print('omit shared minus fixed', shift, np.ptp(drop[:, 2]-drop[:, 3]),
              min(drop[:, 2]-drop[:, 3]), max(drop[:, 2]-drop[:, 3]))


if __name__ == '__main__':
    run(source['load'](Path(sys.argv[1])))
