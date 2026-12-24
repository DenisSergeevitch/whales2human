"""Rebuild the individual-sound primary comparisons from the original tables."""
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from scipy.io import loadmat
from scipy.optimize import minimize
from scipy.special import expit
from scipy.spatial.distance import cdist

S = 10**9
EARLY = {106, 114, 119, 61, 78, 85, 90}
CUT = dict(sw061b=26830, sw078a=35600, sw085a=34260, sw090b=32485,
           sw106a=30655, sw106b=32175, sw114b=23390, sw119a=33470, sw119b=31620)


def spectra(root):
    # A matrix of band membership columns aggregates all click spectra in one pass.
    p = pd.read_csv(root / 'clickspec.csv', index_col=['codanum', 'clicknum'])
    f = p.columns.astype(float).to_numpy() // 1000
    m = np.equal.outer(f, np.arange(2, 10)).astype(float)
    db = pd.DataFrame(10 * np.log10(p.to_numpy() @ m), index=p.index)
    levels = db.mean(axis=1)
    result = db.sub(levels, axis=0).groupby(level=0).mean()
    result['level'] = levels.groupby(level=0).mean()
    indices = db.reset_index().groupby('codanum').clicknum
    assert (indices.min() == 1).all() and (indices.nunique() == indices.max()).all()
    result['length'] = indices.size()
    return result


def events(root):
    t = pd.read_csv(root / 'dswp-2014-2016-retagged-maor-2025.csv', low_memory=False)
    t['row'] = t.index + 2
    t = t.set_index('codaNUM2018').sort_values(['TsTo', 'row'])
    assert t.index.is_unique
    t['day'] = t.Tag.str[2:5].astype(int)
    # Use integer ns so exact 2 ms and 10 s comparisons do not depend on rounding.
    t['at'] = np.rint(t.TsTo * S).astype(np.int64)
    g = t.filter(regex=r'^ICI\d+$')
    assert g.shape[1] == 40
    g = np.rint(g * S).astype(np.int64)
    valid = (t.nClicks >= 2) & (t.nClicks <= 41)
    valid &= ((t.Focal == 0) & (t.Whale != 1)) | ((t.Focal == 1) & (t.Whale == 1))
    for k in range(1, 41):
        g.loc[t.nClicks <= k, 'ICI' + str(k)] = 0
        valid &= (t.nClicks <= k) | (g['ICI' + str(k)] > 0)
    t['end'] = t['at'] + g.sum(axis=1)
    # Any double wearer credit for a matching pattern is inadmissible.
    own = t[(t.Focal == 1) & t.nClicks.between(4, 41)]
    for _, q in own.groupby(['day', 'nClicks']):
        if q.Tag.nunique() > 1:
            same = cdist(g.loc[q.index], g.loc[q.index], 'chebyshev') <= 2_000_000
            other = np.not_equal.outer(q.Tag.to_numpy(), q.Tag.to_numpy())
            valid.loc[q.index[(same & other).any(axis=1)]] = False

    # Compare every marked click on each tag to marks from other series.
    isolated = pd.Series(True, index=t.index)
    for _, rows in t.groupby('Tag'):
        marks = np.column_stack([rows['at'], g.loc[rows.index]]).cumsum(axis=1)
        ids, clicks = np.where(np.arange(41)[None, :] < rows.nClicks.to_numpy()[:, None])
        when = marks[ids, clicks]
        order = np.argsort(when)
        times = when[order]
        occ = rows.index.to_numpy()[ids[order]]
        for k in np.flatnonzero(np.diff(times) <= 2_000_000):
            for j in range(k + 1, np.searchsorted(times, times[k] + 2_000_000, 'right')):
                if occ[j] != occ[k]:
                    for i in [k, j]:
                        isolated.at[occ[i]] = False
                        if clicks[order[i]] == 0:
                            valid.at[occ[i]] = False
    source = pd.read_csv(root / 'codamd.csv', index_col='codanum')
    t = t.join(source.rename(columns={'Duration': 'dur'})).join(spectra(root))
    good = valid & isolated & (t.Focal == 1) & (t.focal == True) & (t.Name == t.whale)
    good &= (t.length == t.nClicks) & ((t.end - t['at'] - t.dur * S).abs() <= 1_000_000)
    return t, g, valid, good


def rms(a):
    return float(np.sqrt(np.mean(a**2)))


def evaluate(root):
    t, g, valid, good = events(root)
    cases, profiles = [], []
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
        if len(q) < 6:
            continue
        p, pitch, roll = data[idx[:, 0]].T
        dp, dangle, _ = (data[idx[:, 0]] - data[idx[:, 1]]).T
        gaps = g.loc[q.index].to_numpy() / S
        ctx = np.column_stack((np.log1p(np.maximum(0, p)/10), dp/5, pitch, np.sin(roll), np.cos(roll),
                               np.log((q.end-q['at'])/S), gaps[:, 0]*10,
                               gaps[np.arange(len(q)), q.nClicks-2]*10, q.nClicks/3))
        d2 = cdist(ctx, ctx, 'sqeuclidean') + np.not_equal.outer(q.codatype.to_numpy(), q.codatype.to_numpy())
        shape = q[list(range(8))].to_numpy()
        for i, (k, r) in enumerate(q.iterrows()):
            prev = np.flatnonzero((q.end <= r['at'] - 10*S).to_numpy())[::-1]
            if len(prev) < 5:
                continue
            nn = prev[np.argsort(d2[i, prev], kind='stable')[:5]]
            dist = rms(shape[i] - shape[nn].mean(axis=0))
            recent = rms(shape[i] - shape[prev[:5]].mean(axis=0))
            other = rms(shape[i] - shape[prev].mean(axis=0))
            info = dict(day=r.day, tag=tag, name=r.Name, anchor=k, row=r.row, surprise=dist,
                        recent=recent, historical=other, nearest=' '.join(map(str, q.index[nn])))
            profiles.append(info)
            block = t[(t.Tag == tag) & (t.REC == r.REC)]
            j = block.index.get_loc(k)
            if j+1 == len(block):
                continue
            past = block.iloc[:j]
            b = block.index[j+1]
            start = block['at'].iloc[j+1]
            now = r.end+400_000_000
            if (past.end >= r['at']).any() or start <= now or start > now+6*S:
                continue
            if not valid.at[b] or (block['at'] == start).sum() != 1:
                continue
            x = [*ctx[i], p[i], dangle[i], np.std(gaps[i, :r.nClicks-1])]
            for role in [True, False]:
                u = past[(past.Focal == 1) == role]
                delay = (r['at'] - u['at']) / S
                x.extend([min([10, *delay]), (delay <= 10).sum()])
            x.extend([np.log(len(prev)), d2[i, nn].mean(), *shape[i], r.level, rms(shape[i]-shape[prev[0]])])
            before = 'none' if j == 0 else 'own' if past.Focal.iloc[-1] == 1 else 'other'
            cases.append(dict(**info, target=b, next_row=t.at[b, 'row'], y=int(t.at[b, 'Focal'] == 0),
                              kind=r.codatype, before=before, x=x))
    return pd.DataFrame(cases), pd.DataFrame(profiles)


def refit(x, y, train):
    a = x[train]
    z = y[train]

    def objective(b):
        v = a @ b
        value = (np.logaddexp(v, 0) - z*v).sum() + 2.5 * (b[1:] @ b[1:])
        gradient = a.T @ (expit(v) - z)
        gradient[1:] += 5*b[1:]
        return value, gradient

    optimum = minimize(objective, np.zeros(a.shape[1]), jac=True, method='BFGS',
                       options={'gtol': 1e-8, 'maxiter': 800})
    assert np.abs(optimum.jac).max() < 1e-4
    return expit(x[~train] @ optimum.x), optimum.x[-1]


def probabilities(c):
    early = c.day.isin(EARLY)
    for day in c.day.unique():
        selected = early | (c.day == day)
        sample = c[selected]
        train = (sample.day != day).to_numpy()
        x = np.stack(sample.x)
        y = sample.y.to_numpy()
        categorical = pd.get_dummies(sample[['kind', 'before']], dtype=float)
        onehot = categorical.loc[:, categorical.iloc[train].any()].to_numpy()
        for name in ['base', 'surprise', 'recent']:
            mat = x if name == 'base' else np.column_stack([x, sample[name]])
            mu, sd = mat[train].mean(axis=0), mat[train].std(axis=0)
            design = np.column_stack([np.ones(len(mat)), onehot, (mat - mu)/np.where(sd > 0, sd, 1)])
            prob, slope = refit(design, y, train)
            c.loc[c.day == day, 'p_' + name] = prob
            c.loc[c.day == day, 'loss_' + name] = (prob-y[~train])**2
            if name == 'surprise':
                c.loc[c.day == day, 'slope'] = slope
    return c.drop(columns='x')


if __name__ == '__main__':
    source = Path(sys.argv[1])
    out = Path(sys.argv[2])
    out.mkdir(exist_ok=True, parents=True)
    cases, profiles = evaluate(source)
    checked = probabilities(cases)
    checked.to_csv(out / 'verified.csv', index=False)
    profiles.to_csv(out / 'profile.csv', index=False)
    print('profiles', len(profiles), 'cases', len(cases))
    losses = ['loss_base', 'loss_surprise', 'loss_recent']
    print(checked.groupby('day').y.agg(['sum', 'size']).join(
        checked.groupby('day')[losses + ['slope']].mean()).to_string())
    print(checked.groupby([checked.day.isin(EARLY), 'day'])[losses].mean().groupby(level=0).mean())
