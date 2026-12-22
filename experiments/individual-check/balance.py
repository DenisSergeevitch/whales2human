"""Verify the earlier-deployment comparison, then equalize prior library sizes."""
from pathlib import Path
import runpy
import sys

import numpy as np
import pandas as pd
from scipy.io import loadmat
from scipy.spatial.distance import cdist

check = runpy.run_path(str(Path(__file__).with_name('check.py')))
S, CUT = check['S'], check['CUT']


def pool(root):
    t, g, _, good = check['events'](root)
    blocks = []
    days = (Path(__file__).resolve().parents[1] / 'individual-sound.sha256').read_text().splitlines()
    for line in days:
        _, path = line.split()
        if not path.startswith('S06/'):
            continue
        tag = 'sw' + Path(path).name[5:9]
        if not ((t.Tag == tag) & good).any():
            continue
        m = loadmat(root / path, variable_names=['p', 'pitch', 'roll', 'fs'], squeeze_me=True)
        data = np.column_stack((m['p'], m['pitch'], m['roll']))
        q = t[(t.Tag == tag) & good]
        q = q[q['at'] < (CUT.get(tag, 999999) - 30) * S]
        idx = np.floor(q['at'].to_numpy()[:, None] * m['fs'] / S - [0, 5*m['fs']]).astype(int)
        ok = (idx[:, 1] >= 0) & (idx[:, 0] < len(data))
        idx = idx[ok]
        q = q.iloc[np.flatnonzero(ok)]
        ok = np.isfinite(data[idx]).all(axis=(1, 2))
        q = q.iloc[np.flatnonzero(ok)]
        idx = idx[ok]
        if len(q) < 1:
            continue
        p, pitch, roll = data[idx[:, 0]].T
        dp, dangle, _ = (data[idx[:, 0]] - data[idx[:, 1]]).T
        gaps = g.loc[q.index].to_numpy() / S
        ctx = np.column_stack((np.log1p(np.maximum(0, p)/10), dp/5, pitch, np.sin(roll), np.cos(roll),
                               np.log((q.end-q['at'])/S), gaps[:, 0]*10,
                               gaps[np.arange(len(q)), q.nClicks-2]*10, q.nClicks/3))
        q = q.copy()
        q['datecode'] = int(Path(path).name[2:4]) * 1000 + q.day
        q['context'] = list(ctx)
        blocks.append(q)
    return pd.concat(blocks).sort_values(['datecode', 'at'], ascending=False)


def compute(pool):
    rng = np.random.default_rng(20261220)
    mix = np.random.default_rng(20261221)
    rows, draws = [], []
    for tag, targets in pool.groupby('Tag'):
        # Only the main study's eligible acoustic predictions serve as targets.
        eligible = np.searchsorted(np.sort(targets.end), targets['at'] - 10*S, side='right') >= 5
        targets = targets.loc[eligible]
        if len(targets) == 0:
            continue
        date = targets.datecode.iloc[0]
        name = targets.Name.iloc[0]
        earlier = pool[pool.datecode < date]
        earlier_mine = earlier[earlier.Name == name]
        if len(earlier_mine) < 5:
            continue
        for label in ('all', 'latest'):
            old = earlier if label == 'all' else earlier[earlier.datecode == earlier_mine.datecode.max()]
            a = np.flatnonzero(old.Name == name)
            b = np.flatnonzero(old.Name != name)
            n = min(len(a), len(b))
            if n < 5:
                continue
            print(label, tag, name, len(targets), 'libraries', len(a), len(b), flush=True)
            left = targets[list(range(8))].to_numpy()
            right = old[list(range(8))].to_numpy()
            d2 = cdist(np.stack(targets.context), np.stack(old.context), 'sqeuclidean')
            d2 += np.not_equal.outer(targets.codatype.to_numpy(), old.codatype.to_numpy())

            def evaluate(idx):
                idx = np.sort(idx)
                chosen = idx[np.argsort(d2[:, idx], axis=1, kind='stable')[:, :5]]
                err = np.sqrt(np.mean((left - right[chosen].mean(axis=1))**2, axis=1))
                return err, old.index.to_numpy()[chosen]

            unbalanced = pd.DataFrame(dict(anchor=targets.index, history=label))
            for col, idx in [('same', a), ('other', b), ('all', np.r_[a, b])]:
                err, ids = evaluate(idx)
                unbalanced[col] = err
                unbalanced[col+'_ids'] = [' '.join(map(str, r)) for r in ids]
            rows.append(unbalanced)
            for draw in range(500):
                u, v = [rng.choice(i, n, replace=False) if len(i) > n else i for i in [a, b]]
                item = dict(date=date, tag=tag, name=name, history=label, draw=draw,
                            n=len(targets), same_size=len(a), other_size=len(b), each=n)
                for col, idx in [('same', u), ('other', v), ('all', np.r_[u, v])]:
                    item[col] = evaluate(idx)[0].mean()
                item["mixed_n"] = evaluate(mix.choice(np.r_[u, v], n, replace=False))[0].mean()
                draws.append(item)
    return pd.concat(rows), pd.DataFrame(draws)


if __name__ == '__main__':
    root, exchange, out = map(Path, sys.argv[1:])
    out.mkdir(exist_ok=True, parents=True)
    full, sim = compute(pool(root))
    full.to_csv(out/'independent.csv', index=False)
    cols = ['same', 'other', 'all']
    measured = cols + ['mixed_n']
    by = sim.groupby(['history', 'date', 'name', 'n', 'each'])[measured].mean()
    by.to_csv(out/'balanced.csv')
    print(by)
    num = sim.groupby(['history', 'date', 'draw'])
    per_date = (sim[measured].mul(sim.n, axis=0).groupby([sim.history, sim.date, sim.draw]).sum()
                .div(num.n.sum(), axis=0))
    print('equal dates')
    print(per_date.groupby(level=0).mean())
    print(per_date.groupby(level=[0, 1]).mean())
    x = pd.read_csv(exchange)
    joined = full.merge(x, on=['history','anchor'], suffixes=('_ours', '_main'),
                        how='outer', validate='one_to_one', indicator=True)
    print(joined._merge.value_counts())
    for col in cols:
        error = abs(joined[col+'_ours'] - joined[col+'_main'])
        diff = joined[col+'_ids_ours'] != joined[col+'_ids_main']
        print(col, 'max abs delta', error.max(), 'mismatched ids', diff.sum())
        assert not diff.any() and error.max() < 1e-8
