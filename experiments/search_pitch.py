"""T-549. Test a fixed search-time adjustment on another tag's mean pitch."""
import argparse
from collections import Counter
import hashlib
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import rdata

sys.path.insert(0, str(Path(__file__).resolve().parent))
import regular_time as rc  # T-216 reader and history features


def history(x, i):
    pitch = abs(x[i-5:i, 2])
    return rc.features(x, i) + [pitch[-1], pitch.mean()]


def decisions(tags, offset=0, reverse=False):
    rows = []
    for group, order in rc.GROUPS:
        if reverse and len(order) == 3:
            order = 'acb'
        counts = Counter()
        for a, b in zip(order, order[1:] + order[:1]):
            ta, x, _, good_a, ar = tags[group+a]
            tb, z, base, good_b, br = tags[group+b]
            starts = ta + offset * 1000
            indices = np.searchsorted(starts, tb-90000, side='right') - 1
            for j, i in enumerate(indices):
                if not base[j] or not np.isfinite(z[j, 0]):
                    counts['B session/depth'] += 1
                elif j < 5 or not good_b[j-5:j].all():
                    counts['B history'] += 1
                elif z[j, 0] < 100 or z[j-1, -1] <= 0:
                    counts['B shallow/inactive'] += 1
                elif i < 5 or tb[j]-starts[i] >= 150000 or not good_a[i-5:i+1].all():
                    counts['A coverage'] += 1
                elif x[i, 0] < 100 or x[i-1, -1] <= 0:
                    counts['A shallow/inactive'] += 1
                elif not np.isfinite(z[j, 2]):
                    counts['missing outcome'] += 1
                else:
                    counts['kept'] += 1
                    h = history(z, j)
                    c = h + history(x, i) + list(x[i, 1:-1]) + [abs(x[i, 1]-z[j, 0])]
                    rows.append(dict(group=group[-3:], direction=group[-3:]+a+b,
                                     ar=ar[i], br=br[j], hour=tb[j]//3600000,
                                     lag=(tb[j]-starts[i])/1000-60, own=h, context=c,
                                     regular=x[i, -1], last=h[-2], y=abs(z[j, 2]),
                                     stable=h[-2] >= abs(z[j-2, 2])))
        if offset == 0 and not reverse:
            print(group, sum(counts.values()), dict(counts))
    d = pd.DataFrame(rows)
    assert d.br.is_unique and d.lag.between(30, 90, inclusive='left').all()
    return d


def ridge(train, field, targets):
    x = np.stack(train[field]).astype(float)
    mu, sd = x.mean(0), x.std(0)
    sd[sd == 0] = 1
    z = (x-mu)/sd
    y = train[targets].to_numpy()
    beta = np.linalg.solve(z.T@z + 20*np.eye(len(mu)), z.T@(y-y.mean(0)))
    return lambda test: (np.stack(test[field])-mu)/sd @ beta + y.mean(0)


def score(train_pool, test):
    d = test.copy()
    for group, part in d.groupby('group'):
        train = train_pool[train_pool.group != group]
        h = ridge(train, 'own', ['y'])
        joint = ridge(train, 'context', ['y', 'regular'])
        d.loc[part.index, 'H'] = h(part)[:, 0].clip(0)
        d.loc[part.index, ['raw', 'q']] = joint(part)
    d['q'] = d.q.clip(0, 60)
    d['r'] = d.regular-d.q
    d['C'] = d.raw.clip(0)
    d['F'] = (d.raw-d.r/600).clip(0)
    d['opposite'] = (d.raw+d.r/600).clip(0)
    for name in ['last', 'H', 'C', 'F', 'opposite']:
        d['loss_'+name] = (d[name]-d.y)**2
    d['gain'] = d.loss_C-d.loss_F
    return d


def rotations(d):
    # Rotate errors in expected search time, preserving each local sequence.
    rng = np.random.default_rng(216)
    savings = np.zeros(1999)
    movable = 0
    for _, g in d.groupby(['direction', 'hour']):
        n = len(g)
        movable += n if n > 1 else 0
        idx = (np.arange(n) - rng.integers(n, size=(1999, 1))) % n
        f = (g.raw.to_numpy()-g.r.to_numpy()[idx]/600).clip(0)
        delta = g.loss_C.to_numpy()-(f-g.y.to_numpy())**2
        savings += delta.sum(1)/d.group.value_counts()[g.group.iloc[0]]/d.group.nunique()
    obs = d.groupby('group').gain.mean().mean()
    print('movable', movable, 'rotations >= observed', sum(savings >= obs),
          'of', len(savings), 'central 95%', np.quantile(savings, [.025, .975]))


def report(d, by):
    cols = [k for k in d if k.startswith('loss_')] + ['gain']
    for name, g in d.groupby(by):
        print(name, 'n +/-/0', len(g), sum(g.r > 0), sum(g.r < 0), sum(g.r == 0),
              'win/tie/loss', sum(g.gain > 0), sum(g.gain == 0), sum(g.gain < 0),
              'lag', sorted(g.lag.unique().tolist()))
    print(d.groupby(by)[cols].mean().to_string(float_format='%.9f'))
    if by == 'group':
        print('equal', d.groupby(by)[cols].mean().mean().round(10).to_dict())
        for name in sorted(d.group.unique()):
            print('omit', name, d[d.group != name].groupby(by).gain.mean().mean())


def run(path, cases):
    if hashlib.sha256(path.read_bytes()).hexdigest() != rc.SHA:
        raise ValueError('Expected S148M Manuscript_mtab_etab.Rd')
    frame = rdata.read_rda(path)['mtab']
    tags = {g+a: rc.load(frame, g+a) for g, order in rc.GROUPS for a in order}
    pool = decisions(tags)
    d = score(pool, pool)
    report(d, 'group')
    report(d, 'direction')
    rotations(d)
    for label, subset in [('not already flatter', d[d.stable]),
                          ('minus20', score(pool, decisions(tags, -20))),
                          ('plus20', score(pool, decisions(tags, 20))),
                          ('reverse trio', score(pool, decisions(tags, reverse=True)))]:
        print(label, len(subset), subset.groupby('group').gain.agg(['size', 'mean']).to_dict(),
              subset.groupby('group').gain.mean().mean())
    cols = 'direction ar br lag stable regular q last y H raw C F gain'.split()
    out = d if cases else d.loc[[d.gain.idxmin(), d.gain.idxmax()]]
    print(out[cols].to_csv(index=False), end='')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('--cases', action='store_true')
    args = parser.parse_args()
    run(args.archive, args.cases)
