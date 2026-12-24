"""Replay a one-click-ahead interval forecast from annotated echo tracks."""
from collections import Counter, defaultdict
from hashlib import sha256
import math
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat


def read(root, stem, key, expected):
    path = root / f'sw17_196a_{stem}.mat'
    if sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError('Check Dryad v1 inputs')
    rows = loadmat(path)[key].ravel()
    if len(rows) != 27:
        raise ValueError('Dive count')
    return rows


def cases(echo, dives, kind):
    counts = Counter()
    out = []
    for number, (e, d) in enumerate(zip(echo, dives), 1):
        if (e['dive_no'].item() != number or d['depth_fs'].item() != 25
                or d['name'].item() != 'sw17_196a'):
            raise ValueError('Check dive order and depth clock')
        t0 = d['dive_start'].item()
        z = d['depth_data'].ravel()
        clock = t0 + np.arange(len(z)) / 25
        track = e[kind]
        if track.dtype.kind != 'O':
            if track.size and not np.isnan(track).all():
                raise ValueError('Unexpected track type')
            continue
        cells = [k for k in track.ravel() if k.size]
        counts['tracks'] += len(cells)
        if abs(len(z) - 25 * (d['dive_end'].item() - t0)) > 1.00001:
            counts['length error'] += len(cells)
            continue
        times = np.sort(e['CLclean'][np.isfinite(e['CLclean'])])
        if np.any(np.diff(times) <= 0):
            raise ValueError('Repeated emission time')
        matches = defaultdict(list)
        for index, cell in enumerate(cells):
            t, lag = cell[-1, :2]
            if not np.isfinite([t, lag]).all() or lag <= 0:
                counts['invalid'] += 1
                continue
            match = np.flatnonzero(abs(times - t) <= .001)
            if len(match) != 1:
                counts['unmatched or ambiguous'] += 1
                continue
            matches[match[0]].append((lag, index, t + lag))
        for i, linked in sorted(matches.items()):
            counts['extra tracks'] += len(linked) - 1
            lag, _, arrival = min(linked)
            j = i + 1
            if j >= len(times) or arrival > times[j]:
                counts['late or no decision'] += 1
                continue
            gaps = np.diff(times[max(j - 4, 0):j + 1])
            if len(gaps) < 4 or gaps.min() < .20 or gaps.max() > 2:
                counts['history'] += 1
                continue
            a, b = np.interp([times[j] - 5, times[j]], clock, z, left=np.nan, right=np.nan)
            if not np.isfinite([a, b]).all():
                counts['depth'] += 1
                continue
            if j + 1 == len(times):
                counts['missing next'] += 1
                continue
            gap = times[j + 1] - times[j]
            if gap > 2:
                counts['long follow-up'] += 1
                continue
            out.append([number, j + 1, *np.log(gaps), b, b - a, math.log(len(linked)),
                        math.log(lag), math.log(gap)])
    print(kind, dict(counts), 'eligible', len(out))
    if counts['tracks'] != (sum(counts.values()) - counts['tracks'] + len(out)):
        raise ValueError('Unreconciled exclusions')
    return np.array(out)


def weights(ids):
    n = Counter(ids)
    return np.array([1 / len(n) / n[i] for i in ids])


def report(ids, losses):
    avg = weights(ids) @ losses
    print('dive n copy base delay gain wins ties losses deletion')
    for dive in np.unique(ids):
        mask = ids == dive
        mean = losses[mask].mean(axis=0)
        wins = losses[mask, 1] - losses[mask, 2]
        delete = weights(ids[~mask]) @ losses[~mask]
        print(int(dive), sum(mask), *mean, mean[1] - mean[2], sum(wins > 0), sum(wins == 0),
              sum(wins < 0), delete[1] - delete[2])
    gain = avg[1] - avg[2]
    print('equal', *avg, 'gain', gain, 'relative', gain / avg[1])
    print('pooled', *losses.mean(axis=0))
    return avg


def run(rows, kind):
    ids = rows[:, 0].astype(int)
    train, test = rows[ids <= 13], rows[ids > 13]
    w = weights(train[:, 0])
    x = rows[:, 2:-1]
    mu = w @ x[ids <= 13]
    sd = np.sqrt(w @ np.square(x[ids <= 13] - mu))
    keep = np.ptp(x[ids <= 13], axis=0) > 0
    z = (x[:, keep] - mu[keep]) / sd[keep]
    if not keep[-1]:
        raise ValueError('No delay variation')
    target = train[:, -1]
    mean = w @ target

    def fit(design):
        a = design[ids <= 13]
        coef = np.linalg.solve(a.T @ (w[:, None] * a) + .01 * np.eye(a.shape[1]),
                               a.T @ (w * (target - mean)))
        return mean + design[ids > 13] @ coef, coef[-1]

    base, _ = fit(z[:, :-1])
    full, slope = fit(z)
    pred = np.column_stack([test[:, 5], base, full])
    y = test[:, -1]
    labels = test[:, 0].astype(int)
    print('train/test, dive counts', len(train), len(test), len(set(train[:, 0])),
          len(set(labels)), 'slope', slope)
    loss = np.square(pred - y[:, None])
    avg = report(labels, loss)
    gain = avg[1] - avg[2]
    savings = (loss[:, 1] - loss[:, 2]) * weights(labels)
    for i in (range(len(labels)) if '--cases' in sys.argv
              else (np.argmin(savings), np.argmax(savings))):
        print('case', kind, labels[i], int(test[i, 1]), y[i], *pred[i], savings[i])

    rng = np.random.default_rng(621)
    rotated = np.zeros(9999)
    for dive in sorted(set(labels)):
        select = labels == dive
        cue = z[ids > 13, -1][select]
        offsets = rng.integers(0, len(cue), len(rotated))
        delta = np.array([np.roll(cue, j) - cue for j in range(len(cue))])
        err = np.square(full[select] + slope * delta - y[select]).mean(axis=1)
        rotated += err[offsets] / len(set(labels))
    tail = (1 + sum(avg[1] - rotated >= gain - 1e-12)) / 10000
    print('rotation tail', tail)
    if kind == 'prey':
        regular = y >= math.log(.2)
        print('prey target at least .20 seconds', sum(regular), 'cases')
        report(labels[regular], loss[regular])
    drops = [weights(labels[labels != u]) @ (loss[labels != u, 1] - loss[labels != u, 2])
             for u in set(labels)]
    if min(len(train), len(test)) < 100 or min(len(set(train[:, 0])), len(set(labels))) < 5:
        print('insufficient')
    elif slope <= 0 or gain <= 0:
        print('retire')
    elif gain / avg[1] >= .01 and avg[2] < avg[0] and min(drops) > 0 and tail <= .05:
        print('candidate')
    else:
        print('inconclusive')


if __name__ == '__main__':
    root = Path(sys.argv[1])
    echoes = read(root, 'echo', 'echo', 'e1791fb944c9d9a43f5f69e8ca1170c90b968d3aaaafaff5a23a40b6cbe2ebcf')
    dives = read(root, 'dive', 'diving', '64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6')
    for label in ('prey', 'bottom'):
        run(cases(echoes, dives, label), label)
