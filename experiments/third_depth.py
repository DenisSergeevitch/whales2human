"""Predict a change in B and C's lagged depth gap from a third tag."""
from collections import Counter, namedtuple
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
import rdata

FILES = (
    ('S148M/Manuscript_mtab_etab.Rd',
     '966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb',
     ['sw05_199a', 'sw05_199b', 'sw05_199c']),
    ('S160W/Supplementary_data.Rdata',
     'aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8',
     ['sw19_255b', 'sw19_255c', 'sw19_255d']))
Track = namedtuple('Track', 'time row depth flag')
Case = namedtuple('Case', 'a row_a row_b row_c t x y projected')


def read(root, later):
    filename, digest, names = FILES[later]
    file = root / filename
    if sha256(file.read_bytes()).hexdigest() != digest:
        raise ValueError('Input version')
    data = rdata.read_rda(file)
    m = data['mtab']
    if later:
        tag, time, buzz = 'ind', 'datetime', 'BUZZ_pres'
        m['valid'] = data['fitBool_baseline']
    else:
        tag, time, buzz = 'Tag_ID', 'Start_UTC', 'nBUZZ'
        m['valid'] = m.Session == 'Baseline'
    out = {}
    for name in names:
        table = m[m[tag] == name].sort_values(time)
        t, f = table[[time, buzz]].to_numpy(float, na_value=np.nan).T
        ticks = np.rint(t * 10).astype(int)
        if np.any(np.diff(ticks) != 600) or max(abs(t * 10 - ticks)) > .0001:
            raise ValueError('Clock')
        mask = table.valid.to_numpy(bool, na_value=False)
        flags = np.where(mask & np.isfinite(f), f > 0, np.nan)
        z = None
        if name != 'sw19_255d':
            z = np.where(mask, table.depth_first.to_numpy(float, na_value=np.nan), np.nan)
        out[name[-4:]] = Track(ticks, table.index.to_numpy(int), z, flags)
    return out


def windows(tracks, donor, swap):
    bname, cname = sorted(set(tracks) - {donor}, reverse=swap)
    a, b, c = tracks[donor], tracks[bname], tracks[cname]
    counts, ages = Counter(), set()
    for i, t in enumerate(b.time):
        j = np.searchsorted(c.time, t, side='right') - 1
        if j < 3 or t - c.time[j] >= 600 or i < 3 or i + 2 >= len(b.time) or j + 2 >= len(c.time):
            counts['recipient edge'] += 1
            continue
        k = np.searchsorted(a.time, c.time[j] - 600, side='right') - 1
        if k < 3 or c.time[j] - a.time[k] >= 1200:
            counts['donor edge'] += 1
            continue
        bz, cz = b.depth[i-3:i+3], c.depth[j-3:j+3]
        feeding = b.flag[i-3:i] + c.flag[j-3:j]
        marks = a.flag[k-3:k]
        if not np.isfinite(np.r_[bz, cz, feeding, marks]).all():
            counts['masked or missing'] += 1
            continue
        ages.add(((t - c.time[j])/10, (c.time[j] - a.time[k])/10))
        difference = bz - cz
        gap = abs(difference)
        projection = abs(3 * difference[3] - 2 * difference[2])
        x = [*gap[:4], *((bz[1:4]+cz[1:4])/2), projection, *feeding, *marks]
        counts['cases'] += 1
        yield Case(donor, a.row[k-1], b.row[i], c.row[j], t, x,
                   int(gap[3] - gap[5] >= 10), int(gap[3] - projection >= 10))
    print(donor, bname, cname, dict(counts), 'lags', sorted(ages))


def fitted(train, test):
    count = Counter(r.a for r in train)
    w = np.array([1 / len(count) / count[r.a] for r in train])
    x = np.array([r.x for r in train])
    y = np.array([r.y for r in train])
    z = np.array([r.x for r in test])
    freq = w @ y
    mu = w @ x
    sd = np.sqrt(w @ (x - mu)**2)
    keep = np.ptp(x, axis=0) > 0
    if not keep[-1]:
        raise ValueError('No training flag variation')
    x, z = [(v[:, keep] - mu[keep]) / sd[keep] for v in (x, z)]

    def fit(d, e):
        gram = d.T @ (w[:, None] * d)
        beta = np.linalg.solve(gram + .01 * np.eye(d.shape[1]), d.T @ (w * (y - freq)))
        return freq + e @ beta, beta[-1]

    base, _ = fit(x[:, :-1], z[:, :-1])
    full, slope = fit(x, z)
    return freq, base, full, slope, slope / sd[-1]


def evaluate(train, test, swapped):
    freq, base, full, slope, effect = fitted(train, test)
    flag = np.array([r.x[-1] for r in test])
    y = np.array([r.y for r in test])
    pred = np.clip(np.column_stack([np.full(len(y), freq), [r.projected for r in test],
                                   base, full]), 0, 1)
    loss = (pred - y[:, None])**2
    average = loss.mean(axis=0)
    gain = loss[:, 2] - loss[:, 3]
    print('fit n', len(train), 'prevalence', freq, 'slope', slope)
    for mark in (0, 1):
        select = flag == mark
        print('flag', mark, 'closings/n', sum(y[select]), sum(select),
              'base/update', *loss[select, 2:].mean(axis=0))
    print('test n', len(test), 'prevalence projection base update', *average)
    print('gain', gain.mean(), 'relative', gain.mean() / average[2],
          'wins ties losses', sum(gain > 0), sum(gain == 0), sum(gain < 0))
    ticks = np.array([r.t for r in test])
    block = (ticks - ticks[0]) // 18000
    drops = []
    for k in sorted(set(block)):
        ok = block != k
        drops.append(gain[ok].mean())
        print('drop block', k, sum(~ok), drops[-1])
    chosen = []
    for i, t in enumerate(ticks):
        if not chosen or t - ticks[chosen[-1]] >= 1200:
            chosen.append(i)
    spaced = gain[chosen].mean()
    null = [np.mean(loss[:, 2] - (np.clip(full + effect * (np.roll(flag, i)-flag), 0, 1) - y)**2)
            for i in range(len(test))]
    tail = sum(v >= gain.mean() - 1e-12 for v in null)
    print('spaced n and gain', len(chosen), spaced, 'rotation', tail, '/', len(test))
    for i in (range(len(test)) if '--cases' in sys.argv else [np.argmin(gain), np.argmax(gain)]):
        r = test[i]
        print('case', int(swapped), r.row_a, r.row_b, r.row_c, int(flag[i]), y[i], *pred[i], gain[i])
    supported = (min(len(train), len(test)) >= 100 and
                 min(sum(y), sum(1-y), sum(flag), sum(1-flag)) >= 20)
    guarded = (gain.mean() / average[2] >= .01 and average[3] < min(average[:2])
               and min(drops) > 0 and spaced > 0 and tail / len(test) <= .05)
    return supported, gain.mean(), slope, guarded


if __name__ == '__main__':
    earlier, later = [read(Path(sys.argv[1]), i) for i in range(2)]
    checks = []
    for swap in (False, True):
        print('reversed grid' if swap else 'primary')
        train = [r for a in sorted(earlier) for r in windows(earlier, a, swap)]
        test = list(windows(later, '255d', swap))
        checks.append(evaluate(train, test, swap))
    support, gain, slope, guards = checks[0]
    if not support:
        print('inconclusive coverage')
    elif gain <= 0 or slope <= 0:
        print('retire')
    elif guards and checks[1][1] > 0:
        print('candidate')
    else:
        print('inconclusive')
