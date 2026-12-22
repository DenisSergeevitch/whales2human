"""Exploratory T-743. Width around a common median for the fourth log gap."""
import argparse
import csv
from collections import defaultdict
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path

import numpy as np

TAGS = '106a 114a 119a 061b 078a 085a 090a 091a 097a 100a 103a 115b'.split()
HISTORY = 'S01/DominicaCodas.csv'
EVAL = 'S19A/retag.csv'
PINS = {
    HISTORY: '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45',
    EVAL: '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
}


def read(root, key):
    path = root/key
    if sha256(path.read_bytes()).hexdigest() != PINS[key]:
        raise ValueError(path)
    with path.open(encoding='utf-8-sig', newline='') as f:
        yield from enumerate(csv.DictReader(f), 1)


def gaps(row, n):
    if not 5 <= n <= min(41, int(row['nClicks'])):
        return
    g = [D(row[f'ICI{i}'] or 0) for i in range(1, n)]
    if min(g) >= D('.010'):
        return g


def inputs(root):
    old = []
    for i, row in read(root, HISTORY):
        g = gaps(row, 5)
        if g:
            old.append((row['Date'], i, g))
    print('Historical total, eligible, dates', i, len(old), len({x[0] for x in old}))
    credits = defaultdict(list)
    wearer = 0
    for i, row in read(root, EVAL):
        t = row['Tag'][2:]
        if row['Focal'] != '1.0':
            continue
        wearer += int(t in TAGS)
        n = int(row['nClicks'])
        g = gaps(row, n)
        if g:
            credits[t[:3], n].append((t, row['Whale'], i, g))
    new, disputed = [], 0
    for calls in credits.values():
        for t, role, i, g in calls:
            if t not in TAGS or role != '1':
                continue
            if any(tag != t and all(abs(a-b) <= D('.002') for a, b in zip(g, h))
                   for tag, _, _, h in calls):
                disputed += 1
                continue
            new.append((t, i, g[:4]))
    print('Wearer total, other filters, disputed, eligible, dates',
          wearer, wearer-len(new)-disputed, disputed, len(new), len({x[0] for x in new}))
    return old, sorted(new)


def neighbors(library, query, k, tempo=False):
    # Always break ties in library order. Short batches keep peak memory small.
    def design(seq):
        if tempo:
            return np.array([[np.log(float(sum(g[:3])))] for t, i, g in seq])
        return np.log(np.array([g[:3] for t, i, g in seq], float))
    x, z = design(library), design(query)
    y = np.log(np.array([g[3] for t, i, g in library], float))
    out = []
    for row in z:
        dist = ((x-row)**2).sum(1)
        idx = np.argpartition(dist, k)[:k+1]
        # A stable full sort is needed only for a tie across the selection boundary.
        if np.sum(dist == dist[idx[k]]) > 1 or k > 24:
            idx = np.argsort(dist, kind='stable')
        out.append(y[idx[:k]])
    return np.array(out)


def pooled(old):
    errors = []
    for date in sorted({x[0] for x in old}):
        train = [r for r in old if r[0] != date]
        test = [r for r in old if r[0] == date]
        center = np.median(neighbors(train, test, 24), axis=1)
        y = np.log(np.array([r[2][3] for r in test], float))
        errors.extend(abs(y-center))
    return np.quantile(errors, .8)


def radius(sample):
    lo, hi = np.quantile(sample, [.1, .9], axis=1)
    return (hi-lo)/2


def score(root, details):
    old, new = inputs(root)
    local = neighbors(old, new, 24)
    center = np.median(local, axis=1)
    y = np.log(np.array([r[2][3] for r in new], float))
    residual = abs(y-center)
    widths = {'shape24': radius(local), 'fixed': np.full(len(y), pooled(old)),
              'shape12': radius(neighbors(old, new, 12)), 'shape48': radius(neighbors(old, new, 48)),
              'tempo24': radius(neighbors(old, new, 24, True))}
    tags = np.array([r[0] for r in new])
    rng = np.random.default_rng(3351)
    for name, w in widths.items():
        print(name, 'misses', sum(residual > w), 'of', len(y))
        if details:
            for i in np.flatnonzero(residual > w):
                print('miss', name, *new[i][:2], 'actual, lo, hi (seconds)',
                      *np.exp([y[i], center[i]-w[i], center[i]+w[i]]))
    scores, coverage = [], []
    print('tag n shape24 fixed shape12 shape48 tempo24 shuffled, then coverages')
    for tag in np.unique(tags):
        sel = tags == tag
        err = residual[sel]
        w = np.array([v[sel] for v in widths.values()])
        loss = lambda d: 2*d + 10*np.maximum(err-d, 0)
        # Exact mean over permutations. Each width is equally likely in each slot.
        shuffled = loss(w[0, :, None]).mean()
        scores.append(np.r_[loss(w).mean(1), shuffled])
        coverage.append((err <= w).mean(1))
        print(tag, sum(sel), *np.round(scores[-1], 7), *np.round(coverage[-1], 6))
    scores, coverage = np.array(scores), np.array(coverage)
    print('mean scores', *scores.mean(0))
    print('mean coverage', *coverage.mean(0))
    print('pooled historical full width', 2*widths['fixed'][0])
    ix = rng.integers(len(scores), size=(10000, len(scores)))
    for first, second in [(1, 0), (5, 0), (4, 0), (1, 2), (1, 3)]:
        gain = scores[:, first]-scores[:, second]
        omit = (gain.sum()-gain)/(len(gain)-1)
        ci = np.quantile(gain[ix].mean(1), [.025, .975])
        names = [*widths, 'shuffled']
        print(names[first], 'minus', names[second], 'mean, wins, omission range, CI',
              gain.mean(), sum(gain > 0), omit.min(), omit.max(), *ci)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--misses', action='store_true')
    args = parser.parse_args()
    score(args.root, args.misses)
