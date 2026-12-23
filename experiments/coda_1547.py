"""Forecast departure from B's recent plane after a restart on A."""
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.spatial.distance import cdist

S = 10**9


def geometry(m, offset, q, rate):
    """Mean pitch, circular mean heading in bins aligned with q."""
    width = 10//rate
    j = (10*q[:, None] - offset//(S//10)
         + np.arange(-120, 100))
    ok = (j >= 0) & (j < len(m['pitch']))
    j[~ok] = 0
    shape = (len(q), 22*rate, width)
    pitch = m['pitch'][j].reshape(shape).mean(2)
    head = np.angle(np.exp(1j*m['head'][j].reshape(shape)).mean(2))
    v = np.stack((np.cos(pitch)*np.cos(head), np.cos(pitch)*np.sin(head), np.sin(pitch)), axis=2)
    v[~ok.reshape(shape).all(2)] = np.nan
    past = v[:, :12*rate]
    future = v[:, 12*rate:]
    _, singular, rotation = np.linalg.svd(past, full_matrices=False)
    sine = np.abs(np.einsum("bji,bi->bj", v, rotation[:, -1]))
    distance = np.degrees(np.arcsin(sine.clip(0, 1)))
    error = distance[:, :12*rate]
    def angle(x, y):
        return np.degrees(np.arccos((x*y).sum(2).clip(-1, 1)))
    span = angle(past, past[:, :1]).max(1)
    path = angle(past[:, 1:], past[:, :-1]).sum(1)
    features = [span/30, path/60, np.sqrt((error**2).mean(1))/8, error[:, -1]/8]
    stable = singular[:, 1] >= 2*singular[:, 2]
    departed = distance[:, 12*rate:] > 8
    hit = np.lib.stride_tricks.sliding_window_view(departed, 2*rate, axis=1).all(2).any(1)
    return stable, span, error[:, -1] <= 8, np.isfinite(future).all((1, 2)), hit, features


def build(api, data, day, b, shift, rate, limit):
    left, right, origin = api['PAIRS'][day]
    delay = {day+left: 0, day+right: origin*10**7+shift*S}
    a, = delay.keys()-{b}
    x, y = [data[k][0]+delay[k] for k in (a, b)]
    q = np.unique((x[5:]+S-1)//S+1)
    q = q[(q-60)*S >= max(x[0], y[0])]
    def count(v, start, stop):
        return v.searchsorted(stop*S, 'right')-v.searchsorted(start*S, 'right')
    q = q[count(y, q-60, q) > 0]
    last = x.searchsorted((q-1)*S, 'right')-1
    g = np.diff(x[last[:, None]+np.arange(-5, 1)])
    regular = ((g[:, 1:] >= S//5) & (g[:, 1:] <= 3*S//2)).all(1)
    trigger = g[:, 0] > 3*S//2
    chosen = regular & (trigger | (q%10 == 0))
    flow = [len(q), regular.sum(), chosen.sum()]
    q, g, trigger = q[chosen], g[chosen], trigger[chosen]
    distinct = np.array([not api['copies'](x, y, t) for t in q])
    q, g, trigger = q[distinct], g[distinct], trigger[distinct]
    A, B = [api['bins'](data[k][1], delay[k], q) for k in (a, b)]
    own, vb = api['history'](B)
    extra, va = api['history'](A)
    valid = va & vb & (abs(A[1][:, :20]) <= 60).all(1) & (abs(B[1][:, :20]) <= 60).all(1)
    flow += [len(q), valid.sum()]
    q, g, trigger = q[valid], g[valid], trigger[valid]
    stable, span, near, complete, hit, feats = geometry(data[b][1], delay[b], q, rate)
    defined = stable & (span >= limit)
    eligible = defined & near
    use = eligible & complete
    print('flow', shift, rate, limit, b, *flow, stable.sum(), defined.sum(), eligible.sum(),
          *[int((s & c).sum()) for s in (eligible & ~complete, use) for c in (trigger, ~trigger)])
    roll = np.unwrap(B[3][valid, 8:20], period=360, axis=1)
    f = [v[valid] for v in own] + [count(y, q-10, q)/10, *feats, roll.std(1)/30]
    f += [v[valid] for v in extra] + [count(x, q-20, q-10)/10, np.median(g[:, 1:], axis=1)/S]
    trend = np.sign(B[0][valid, 19]-B[0][valid, 14])
    info = np.column_stack((q, trigger, trend, hit))[use]
    return info.astype(int), np.column_stack(f)[use]


def predict(test, train):
    count = np.ones(len(test), int)
    for x, y in train:
        j = np.argsort(cdist(test, x, 'cityblock'), kind='stable')[:, :12]
        count += y[j].sum(1)
    return count


def rotate(m):
    flags = np.zeros(len(m), bool)
    for sign in (-1, 0, 1):
        idx = m[:, 2] == sign
        flags[idx] = np.roll(m[idx, 1], 1)
    return flags


def errors(y, shared, own):
    p = shared/26
    return np.column_stack([(y-v)**2 for v in (.95*p+.05, p, own/26)])


def run(api, data, extract, vote, shuffle, score):
    for setting in [(0, 1, 5), (0, 1, 10), (0, 2, 5), (-1, 1, 5), (1, 1, 5)]:
        bank = {b: extract(api, data, d, b, *setting) for d, (l, r, _) in api['PAIRS'].items()
                for b in (d+l, d+r)}
        results = []
        for d in api['PAIRS']:
            training = []
            for day in sorted(set(api['PAIRS'])-{d}):
                pairs = [bank[b] for b in sorted(bank) if b.startswith(day)]
                x = np.vstack([f for m, f in pairs])
                assert len(x) >= 12
                training.append((x, np.concatenate([m[:, 3] for m, f in pairs])))
            rows = []
            for b in sorted(k for k in bank if k.startswith(d)):
                m, x = bank[b]
                shared = vote(x, training)
                own = vote(x[:, :12], [(f[:, :12], y) for f, y in training])
                rotated = shuffle(m)
                e = score(m[:, 3], shared, own)
                for i in range(len(m)):
                    print('case', *setting, b, *m[i], int(rotated[i]), shared[i], own[i],
                          *(f'{v:.8f}' for v in e[i]))
                print('direction', *setting, b, m[:, 1].sum(), m[:, 1] @ m[:, 3])
                rows.append((m, e, rotated))
            m, e, rotated = map(np.concatenate, zip(*rows))
            cue = m[:, 1] > 0
            gain = e[:, 1]-e[:, 0]
            values = [*e[cue].mean(0), gain[rotated].mean()]
            results.append(values)
            print('day', *setting, d, len(m), cue.sum(), m[cue, 3].sum(), m[~cue, 3].sum(),
                  int((cue & rotated).sum()), *(f'{v:.8f}' for v in values))
        print('mean', *setting, *(f'{v:.8f}' for v in np.mean(results, axis=0)))


if __name__ == '__main__':
    api = runpy.run_path(sys.argv[1])
    run(api, api['load'](*map(Path, sys.argv[2:])), build, predict, rotate, errors)
