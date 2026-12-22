"""T-810. Test an additional buzz effect at the recipient's restart."""
import argparse
from collections import Counter
from pathlib import Path
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent / 'buzz-direction'))
import score as source  # T-368 archive reader and ridge fit

STEP = np.log(1.5)


def history(tag, edge):
    past = source.history(tag, edge)
    if past is None or not tag.base[edge]:
        return None
    z = tag.z[edge-5:edge+1]
    d = np.diff(z)
    s = tag.stroke[edge-5:edge]
    return (z[-1], d[-1], d[-2], abs(d[-1]), z[-1]-z[0],
            s[-1], s.mean(), *past[1][:-1])


def initial(tag):
    # Last boundary before the first exit from the first baseline run.
    on = np.flatnonzero(tag.base)
    return next((i for i in range(on[0], len(tag.t)) if not tag.base[i]), len(tag.t))


def trials(tags, groups, offset=0):
    rows = []
    for group, names in groups.items():
        counts = Counter()
        for a, b in zip(names, names[1:]+names[:1]):
            A, B = tags[a], tags[b]
            end_a, end_b = initial(A), initial(B)
            for i, t in enumerate(B.t):
                h = history(B, i)
                j = A.before(t-offset*10, 900) + 1  # edge just after A's cue
                g = history(A, j)
                if h is None:
                    counts['B coverage'] += 1
                elif B.z[i] < 100:
                    counts['shallow'] += 1
                elif not B.mark[i-1]:
                    counts['no anchor'] += 1
                elif g is None or t-A.t[j]-offset*10 >= 1500:
                    counts['A coverage'] += 1
                elif not np.isfinite(B.mark[i]):
                    counts['unknown target'] += 1
                else:
                    counts['kept'] += 1
                    lag = (t-A.t[j])/10-offset
                    assert 90 <= lag < 150
                    x = int(A.mark[j-1])
                    restart = int(not B.mark[i-3:i-1].any())
                    own = h + (restart,)
                    both = own + g + (abs(A.z[j]-B.z[i]), lag)
                    rows.append(dict(group=group, a=a, b=b, ar=A.row[j-1], br=B.row[i],
                                     hour=t//36000, lag=lag, initial=j < end_a and i < end_b,
                                     R=restart, x=x, y=int(B.mark[i]), own=own,
                                     both=both, common=both+(x,)))
        if not offset:
            print(group, sum(counts.values()), dict(counts))
    out = pd.DataFrame(rows)
    assert not out.duplicated(['b', 'br']).any()
    return out


def predict(train, test):
    d = test.copy()
    fit = list(train.itertuples())
    target = list(test.itertuples())
    for name, field in [('H', 'own'), ('C', 'both'), ('M', 'common'), ('q', 'both')]:
        d[name] = source.forecast(fit, target, field, 'x' if name == 'q' else 'y')
    d['q'] = source.logistic(d.q)
    d['r'] = d.x-d.q
    # In R=0 this same increment is the specificity control only.
    d['updated'] = d.M + STEP*d.r
    for name in ['H', 'C', 'M', 'updated']:
        d['loss_'+name] = source.loss(d.y, d[name])
        d['p_'+name] = source.logistic(d[name])
    d['gain'] = d.loss_M-d.loss_updated
    d['slope'] = (d.p_M-d.y)*d.r
    return d


def summarize(d):
    cols = ['loss_H', 'loss_C', 'loss_M', 'loss_updated', 'gain', 'slope']
    for flag, g in d.groupby('R'):
        print('restart', flag, 'n', len(g), 'lags', sorted(g.lag.unique().tolist()))
        print(g.groupby(['group', 'x']).y.agg(['sum', 'size']).to_string())
        scores = g.groupby('group')[cols].mean()
        print(scores.to_string(float_format='%.9f'))
        print('equal', scores.mean().round(10).to_dict(), 'wins', sum(g.gain > 0),
              'losses', sum(g.gain < 0))
        print(g.groupby(['a', 'b']).gain.agg(['size', 'mean']).to_string())


def mean_gain(g):
    return g.groupby('group').gain.mean().mean()


def challenge(d):
    # d contains restart rows only. Hold predictions fixed for each deletion.
    for key in sorted(d.group.unique()):
        print('omit', key, mean_gain(d[d.group != key]))
    for (a, b), g in d.groupby(['a', 'b']):
        print('omit', a, b, mean_gain(d.drop(g.index)))
    rng = np.random.default_rng(368)
    sims = np.zeros(1999)
    movable = mixed = 0
    sizes = d.group.value_counts()
    for (a, b, hour), g in d.groupby(['a', 'b', 'hour']):
        n = len(g)
        movable += n if n > 1 else 0
        mixed += n if g.x.nunique() > 1 else 0
        k = (np.arange(n)-rng.integers(n, size=(len(sims), 1))) % n
        logits = g.M.to_numpy()+STEP*g.r.to_numpy()[k]
        gain = g.loss_M.to_numpy()-source.loss(g.y.to_numpy(), logits)
        sims += gain.sum(1)/sizes[g.group.iloc[0]]/len(sizes)
    print('movable, mixed, shifts >= observed, central 95%', movable, mixed,
          sum(sims >= mean_gain(d)), np.quantile(sims, [.025, .975]))
    rng = np.random.default_rng(175)
    results = []
    for key, g in d.groupby('group'):
        p = source.logistic(g.M.to_numpy()+np.log(2)*g.r.to_numpy())
        y = (rng.random((1000, len(g))) < p).astype(int)
        results.append((source.loss(y, g.M.to_numpy()) -
                        source.loss(y, g.updated.to_numpy())).mean(1))
    results = np.stack(results)
    print('planted mean and >=3 wins', sum((results.mean(0) > 0) &
                                          ((results > 0).sum(0) >= 3)), '/1000')


def run(args):
    tags = source.read(args.folder, args.dev)
    train = trials(tags, source.EARLY)
    if args.dev:
        print('development leave one group out')
        d = pd.concat([predict(train[train.group != k], part)
                       for k, part in train.groupby('group')])
    else:
        d = predict(train, trials(tags, source.LATE))
    summarize(d)
    if not args.dev:
        challenge(d[d.R == 1])
        for offset in (-20, 0, 20):
            g = predict(train, trials(tags, source.LATE, offset)) if offset else d[d.initial]
            g = g[g.R == 1]
            print('shift' if offset else 'initial only', offset,
                  g.groupby('group').gain.agg(['size', 'mean']).to_dict(), mean_gain(g))
    if args.cases:
        cols = 'group a b ar br lag initial R x y q p_H p_C p_M p_updated gain'.split()
        print(d[cols].to_csv(index=False), end='')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--dev', action='store_true')
    parser.add_argument('--cases', action='store_true')
    run(parser.parse_args())
