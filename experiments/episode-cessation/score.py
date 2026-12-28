"""Replay the frozen S160W episode forecast."""
import argparse
import csv
from collections import Counter
from hashlib import sha256
from math import log1p
from pathlib import Path
import sys

import numpy as np
import rdata
from scipy.special import expit

PAIRS = [('241a', '241b'), ('244a', '245a'), ('255b', '255c'), ('259a', '259b')]
DIGEST = 'aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8'


class Track:
    def __init__(self, rows):
        self.row = rows.index.to_numpy()
        self.t, self.depth, self.mark, self.stroke = rows[
            ['datetime', 'depth_first', 'BUZZ_pres', 'fluken']
        ].to_numpy(float, na_value=np.nan).T
        if len(rows) < 2 or not np.all(np.diff(self.t) == 60):
            raise ValueError('expected uninterrupted UTC minute grid')
        boundary = rows['valid'].to_numpy(bool) & np.isfinite(self.depth)
        self.usable = boundary[:-1] & boundary[1:] & np.isin(self.mark[:-1], [0, 1])
        self.deep = self.usable & (self.depth[:-1] >= 100) & (self.depth[1:] >= 100)
        self.start = np.full(len(rows), -1)
        self.count = np.zeros(len(rows), dtype=int)
        self.ended = np.zeros(len(rows), dtype=bool)
        start, count, zeros = -1, 0, 0
        for k, deep in enumerate(self.deep):
            if not deep:
                start, count, zeros = -1, 0, 0
                continue
            if self.mark[k] == 1:
                if start < 0 and zeros >= 2:
                    start, count = k, 0
                if start >= 0:
                    count += 1
                zeros = 0
            else:
                zeros += 1
                if zeros == 2 and start >= 0:
                    self.ended[k + 1] = count >= 2
                    start, count = -1, 0
            self.start[k + 1], self.count[k + 1] = start, count

    def usable_history(self, i, n):
        return i >= n and self.usable[i - n:i].all()

    def history(self, i):
        return self.usable_history(i, 5) and np.isfinite(self.stroke[i - 5:i]).all()

    def features(self, i):
        features = [log1p(i - self.start[i]), log1p(self.count[i]), self.depth[i]]
        features += [self.depth[i] - self.depth[i - n] for n in (1, 5)]
        return features + [self.stroke[i - 1], self.stroke[i - 5:i].mean(),
                           self.mark[i - 5:i].sum()]

    def target(self, i):
        zeros = 0
        for k in range(i, i + 3):
            if k >= len(self.usable) or not self.usable[k]:
                return 'censored'
            if not self.deep[k]:
                return 'shallow'
            zeros = zeros + 1 if self.mark[k] == 0 else 0
            if zeros == 2:
                return 'end'
        return 'continue'


def read_tracks(directory):
    path = Path(directory) / 'Supplementary_data.Rdata'
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError('wrong S160W input digest')
    data = rdata.read_rda(path)
    table = data['mtab'].assign(valid=data['fitBool_baseline'])
    return {name: Track(table[table.ind == 'sw19_' + name])
            for pair in PAIRS for name in pair}


def collect(tracks, delay):
    rows, counts = [], {}
    for group, pair in enumerate(PAIRS):
        counts[group] = count = Counter()
        for name, partner in (pair, pair[::-1]):
            b, a = tracks[name], tracks[partner]
            for i in np.flatnonzero(b.mark[:-1] == 1) + 1:
                if b.count[i] < 2 or not b.history(i):
                    count['B history'] += 1
                    continue
                j = a.t.searchsorted(b.t[i] - delay, side='right') - 1
                if j < 7 or b.t[i] - a.t[j] >= delay + 60:
                    count['clock or A edge'] += 1
                    continue
                h = j - 2
                if (a.count[h] < 2 or a.mark[h - 1] != 1 or not a.history(h)
                        or not a.deep[h:j].all() or not a.usable_history(j - 5, 2)):
                    count['A risk or coverage'] += 1
                    continue
                cue = not a.mark[h:j].any()
                target = b.target(i)
                count[(target, int(cue))] += 1
                rows.append((group, name, b.row[b.start[i]], b.row[i], a.row[j],
                             b.t[i] - a.t[j], target, int(cue), int(a.ended[j - 5]),
                             *b.features(i), *a.features(h),
                             abs(a.depth[h] - b.depth[i])))
    return rows, counts


def fit(train, y, test):
    mean, sd = train.mean(axis=0), train.std(axis=0)
    sd[sd == 0] = 1
    x = np.column_stack((np.ones(len(train)), (train - mean) / sd))
    w = np.zeros(x.shape[1])
    penalty = np.diag([0.] + [1.] * (len(w) - 1))
    for _ in range(100):
        p = expit(x @ w)
        grad = x.T @ (p - y) + penalty @ w
        if np.max(np.abs(grad)) < 1e-8:
            return expit(w[0] + ((test - mean) / sd) @ w[1:]), w[-1]
        w -= np.linalg.solve((x.T * (p * (1 - p))) @ x + penalty, grad)
    raise ArithmeticError('ridge fit did not converge')


def losses(groups, error, keep):
    return np.array([error[keep & (groups == group)].mean(axis=0)
                     for group in sorted(set(groups[keep]))])


def score(rows, details, delay):
    first_keys = set()
    earliest = []
    for group, tag, episode, *_ in rows:
        key = (group, tag, episode)
        earliest.append(key not in first_keys)
        first_keys.add(key)
    keep = np.array([r[6] != 'censored' for r in rows], dtype=bool)
    early = np.array(earliest, dtype=bool)[keep]
    valid = [r for r, good in zip(rows, keep) if good]
    if not valid:
        print('inconclusive: no scored rows')
        return
    groups = np.array([r[0] for r in valid])
    y = np.array([r[6] == 'end' for r in valid], dtype=int)
    flags = np.array([r[7:9] for r in valid], dtype=bool)
    x = np.array([r[9:] for r in valid])
    warned_episodes = {(r[1], r[2]) for r in valid if r[7]}
    warned_ends = {(r[1], r[2]) for r in valid if r[7] and r[6] == 'end'}
    print('lag', min(r[5] for r in rows), max(r[5] for r in rows))
    print('warned rows, episodes, ending episodes', flags[:, 0].sum(),
          len(warned_episodes), len(warned_ends))
    support = flags[:, 0].sum() >= 20 and len(warned_episodes) >= 10 and len(warned_ends) >= 3
    pred = np.full((len(y), 3), np.nan)
    slopes = []
    for g, pair in enumerate(PAIRS):
        test = groups == g
        ends = len({(r[1], r[2]) for r in valid if r[0] == g and r[6] == 'end'})
        print('support', pair, test.sum(), y[test].sum(), ends, flags[test].sum(axis=0))
        support &= test.sum() >= 30 and ends >= 5
        if not test.any() or len(set(y[~test])) < 2:
            continue
        designs = (x, np.column_stack((x, flags[:, 0])), np.column_stack((x, flags[:, 1])))
        for fit_id, design in enumerate(designs):
            pred[test, fit_id], slope = fit(design[~test], y[~test], design[test])
            if fit_id == 1:
                slopes.append(slope)
    if len(slopes) != len(PAIRS):
        print('inconclusive: missing fold or training class')
        return
    error = (pred - y[:, None])**2
    pair_loss = losses(groups, error, np.ones(len(y), dtype=bool))
    gains = pair_loss[:, 0] - pair_loss[:, 1]
    overall = pair_loss.mean(axis=0)
    deletion = np.array([np.delete(gains, k).mean() for k in range(len(gains))])
    for g in range(len(PAIRS)):
        mask = groups == g
        if len(set(y[early & mask])) < 2:
            early[mask] = False
    early_result = losses(groups, error, early)
    early_gain = (early_result[:, 0] - early_result[:, 1]).mean() if early_result.size else float('nan')
    print('pair losses (shared, recent, stale)', pair_loss, sep='\n')
    print('mean', overall, 'gains', gains, 'slopes', slopes)
    print('deletions', deletion, 'earliest', early.sum(), len(early_result), early_gain)
    for label in (0, 1):
        print('errors at .5, target', label, ((pred[y == label] >= .5) != label).sum(axis=0))
    if not support:
        verdict = 'inconclusive: support'
    elif gains.mean() < .001 or (gains > 0).sum() < 3 or sum(s > 0 for s in slopes) < 3:
        verdict = 'retire'
    elif overall[1] >= overall[2] or not (deletion > 0).all() or len(early_result) < 3 or not early_gain > 0:
        verdict = 'inconclusive: robustness'
    else:
        verdict = 'candidate'
    print(verdict)
    if details:
        writer = csv.writer(sys.stdout, lineterminator='\n')
        writer.writerow(['lag_cutoff', 'group', 'B_tag', 'episode_row', 'B_boundary_row',
                         'A_boundary_row', 'lag', 'target', 'cue', 'stale', 'shared_p',
                         'recent_p', 'stale_p', 'shared_error', 'recent_error', 'stale_error'])
        probability = iter(zip(pred, y))
        for row in rows:
            if row[6] == 'censored':
                writer.writerow([delay, *row[:9], *([''] * 6)])
            else:
                p, label = next(probability)
                writer.writerow([delay, *row[:9], *p, *((p >= .5) != label)])


def b_only_sensitivity(rows):
    """Post hoc comparison on the primary assay's scored opportunities."""
    scored = [row for row in rows if row[6] != 'censored']
    groups = np.array([row[0] for row in scored])
    target = np.array([row[6] == 'end' for row in scored], dtype=int)
    b_features = np.array([row[9:17] for row in scored])
    recent = np.array([row[7] for row in scored])
    for label, design in (('B only', b_features),
                          ('B + recent A cue', np.column_stack((b_features, recent)))):
        pair_errors = []
        for group in sorted(set(groups)):
            test = groups == group
            pred, _ = fit(design[~test], target[~test], design[test])
            pair_errors.append(np.mean((pred - target[test]) ** 2))
        print(f'{label}, pair-equal Brier: {np.mean(pair_errors):.6f}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory')
    options = parser.add_mutually_exclusive_group()
    options.add_argument('--details', action='store_true')
    options.add_argument('--b-only', action='store_true', help='run the post hoc B-only comparison')
    args = parser.parse_args()
    tracks = read_tracks(args.directory)
    if args.b_only:
        rows, _ = collect(tracks, 60)
        b_only_sensitivity(rows)
        return
    for delay in (60, 120):
        print('delay', delay)
        rows, counts = collect(tracks, delay)
        for group, pair in enumerate(PAIRS):
            print(pair, dict(counts[group]))
        score(rows, args.details, delay)


if __name__ == '__main__':
    main()
