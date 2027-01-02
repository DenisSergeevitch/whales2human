"""Compare a three-gap opening with its mirror; no information after click four."""

from collections import defaultdict
from itertools import pairwise, product
from math import sqrt

import numpy as np

from odds import history

MS = 1_000_000


def gaps(r):
    return tuple(v-u for u, v in pairwise(r.a.clicks[:4]))


def category(r):
    return ''.join('L' if g >= 100*MS else 'S' for g in gaps(r))


def arm(r):
    return {'LSS': 1, 'SSL': -1}.get(category(r), 0)


def relative(r, margin=10*MS):
    a, b, c = gaps(r)
    return int(a >= max(b, c)+margin) - int(c >= max(a, b)+margin)


def stable(r, rule):
    if rule == relative:
        return relative(r, 18*MS) != 0
    return all(g < 96*MS or g >= 104*MS for g in gaps(r))


def features(r, side, before):
    if before:
        return r.history
    x = gaps(r)
    return r.history + (*sorted(x), x[1], abs(side))


def update(p, side):
    odds_factor = sqrt(1.5)**side
    return p*odds_factor/(1-p+p*odds_factor)


def rotate(rows, side, p, y, weights):
    by_role = defaultdict(list)
    for i, r in enumerate(rows):
        by_role[r.piece, r.a.role].append(i)
    # Hold the clock and the unordered gaps fixed. Only exchange the proposed vote.
    gain = (y-p)**2 - (y-update(p, -1))**2
    change = (y-update(p, -1))**2 - (y-update(p, 1))**2
    base = weights @ gain
    expected = base
    observed = base + (weights*change) @ (side == 1)
    draws = np.full(4999, base)
    rng = np.random.default_rng(20270102)
    mixed = movable = hits = 0
    for key in sorted(by_role):
        ix = by_role[key]
        f = side[ix] == 1
        values = weights[ix]*change[ix]
        expected += f.mean()*values.sum()
        if f.all() or not f.any():
            draws += values @ f
            continue
        mixed += 1
        movable += len(ix)
        hits += y[ix].sum()
        offsets = np.array([values @ np.roll(f, k) for k in range(len(ix))])
        draws += offsets[rng.integers(len(ix), size=len(draws))]
    upper = 1 + np.count_nonzero(draws >= observed-1e-12)
    print(f'  rotations: mixed={mixed} movable={movable} hits={hits}',
          f'mean={expected:+.7f} upper={upper}/5000')


def report(rows, p, y, side, detail):
    labels = np.array([r.group for r in rows])
    groups = sorted(set(labels))
    base = (y-p)**2
    loss = (y-update(p, side))**2
    delta = base-loss
    weights = np.empty(len(rows))
    means = []

    def arms(idx):
        result = []
        for direction in (1, -1):
            j = idx[side[idx] == direction]
            result.append(f'{y[j].sum()}/{len(j)} E={p[j].sum():.3f}')
        return ' vs '.join(result)

    for name in groups:
        idx = np.flatnonzero(labels == name)
        weights[idx] = 1/(len(idx)*len(groups))
        means.append(delta[idx].mean())
    unique = len({(r.piece[0], r.b) for r in rows if r.b is not None})
    print(f'  {groups[0][0]} {arms(np.arange(len(rows)))} unique B={unique} blocks={len(groups)}',
          f'Brier={weights @ base:.7f}->{weights @ loss:.7f}',
          f'gain={weights @ delta:+.7f} pooled={delta.mean():+.7f}')
    if not detail:
        return
    tags = np.array([r.piece[0][:6] for r in rows])
    informative = 0
    for name, value in zip(groups, means):
        idx = np.flatnonzero(labels == name)
        informative += len(set(side[idx])) == 2 and y[idx].any()
        print(' ', name, arms(idx), f'gain={value:+.7f}')
        for tag in sorted(set(tags[idx])):
            j = idx[tags[idx] == tag]
            print('   ', tag, arms(j), f'gain={delta[j].mean():+.7f}')
    print('  both orders and a hit:', informative)
    if len(groups) > 1:
        print('  drop one:', ' '.join(f'{g}:{(sum(means)-v)/(len(groups)-1):+.7f}'
                                       for g, v in zip(groups, means)))
    upper = sum(np.dot(means, signs) >= sum(means)-1e-12
                for signs in product((-1, 1), repeat=len(means)))
    print(f'  sign flips upper={upper}/{2**len(means)}')
    rotate(rows, side, p, y, weights)


def score(title, rows, rule=arm, *, before=False, extra=None, detail=False):
    print(title)
    side = np.array([rule(r) for r in rows])
    x = np.array([features(r, s, before) + (extra[r.key] if extra is not None else ())
                  for r, s in zip(rows, side)])
    y = np.array([int(r.b is not None) for r in rows])
    group = np.array([r.group for r in rows])
    main = np.array([g.startswith('G') for g in group])
    p = np.empty(len(rows))
    for g in sorted(set(group[main])):
        test = group == g
        p[test] = history(x, y, main & ~test, test)
    if not main.all():
        p[~main] = history(x, y, main, ~main)
    for mask, label in ((main, 'G'), (~main, 'M')):
        if not mask.any():
            continue
        idx = np.flatnonzero(mask & (side != 0))
        if not len(idx):
            print(' ', label, 'no directional rows')
            continue
        report([rows[i] for i in idx], p[idx], y[idx], side[idx], detail)
        if detail:
            good = np.array([i for i in idx if stable(rows[i], rule)], dtype=int)
            print('  jitter-stable, unchanged fits:', len(good), 'of', len(idx))
            if len(good):
                report([rows[i] for i in good], p[good], y[good], side[good], False)
