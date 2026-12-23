"""Recount T-549 from A, refit by augmented least squares, then bound MSE."""
import hashlib
from io import StringIO
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import rdata


def rebuild(path):
    digest = '966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb'
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError('Expected S148M')
    m = rdata.read_rda(path)['mtab']
    fields = ['depth_first', 'depth_mean', 'pitch_mean', 'fl_rate',
              'nBUZZ', 'BUZZ_prop', 'RC_prop']
    tags = {}
    for year, tag in [('05', '199a'), ('05', '199b'), ('05', '199c'),
                      ('17', '182a'), ('17', '182b'), ('17', '186a'), ('17', '186b')]:
        g = m[m.Tag_ID == 'sw'+year+'_'+tag]
        x = g[fields].astype(float)
        assert np.all(np.diff(g.Start_UTC) == 60)
        good = g.Session.eq('Baseline') & x.notna().all(axis=1)
        eligible = (good.shift().rolling(5).sum().eq(5) & x.depth_first.ge(100)
                    & x.RC_prop.shift().gt(0))
        z, p, a = x.depth_first, x.pitch_mean.abs(), x.RC_prop
        hist = pd.concat([z, z.diff(), z.diff(3), z.diff(5), z.diff().abs(),
                          z.gt(300), z.gt(600), x.iloc[:, 2:].shift(),
                          a.shift().rolling(3).mean(), a.shift().rolling(5).mean(),
                          p.shift(), p.shift().rolling(5).mean()], axis=1)
        tags[tag] = (g.Start_UTC, x, hist.astype(float), eligible & good,
                     eligible & g.Session.eq('Baseline') & p.notna())
    cases = {}
    for direction in ['199ab', '199bc', '199ca', '182ab', '182ba', '186ab', '186ba']:
        t, x, a, ok, _ = tags[direction[:4]]
        u, y, b, _, keep = tags[direction[:3]+direction[-1]]
        targets = u[keep]
        for i, start in t[ok].items():
            for j in targets[targets.between(start+90, start+150, inclusive='left')].index:
                assert j not in cases
                v = [*b.loc[j], *a.loc[i], *x.loc[i].iloc[1:-1],
                     abs(x.depth_mean[i]-y.depth_first[j])]
                cases[j] = (direction, i, v, abs(y.pitch_mean[j]), x.RC_prop[i])
    return cases


def oracle(raw, r, y):
    """The clipped line changes active set only at raw/r."""
    if not np.any(r):
        return np.mean((raw.clip(0)-y)**2), 0.
    cuts = np.unique(raw[r != 0]/r[r != 0])
    candidates = [0., *cuts]
    for lo, hi in zip(np.r_[-np.inf, cuts], np.r_[cuts, np.inf]):
        if np.isneginf(lo):
            mid = hi-abs(hi)-1
        elif np.isposinf(hi):
            mid = lo+abs(lo)+1
        else:
            mid = (lo+hi)/2
        k = raw > mid*r
        if np.any(r[k]):
            w = r[k] @ (raw[k]-y[k]) / (r[k] @ r[k])
            if lo < w < hi:
                candidates.append(w)
    return min((np.mean((np.maximum(raw-w*r, 0)-y)**2), w) for w in candidates)


def verify(path, output):
    cases = rebuild(path)
    text = output.read_text()
    d = pd.read_csv(StringIO(text[text.index('direction,ar,br,'):]))
    assert len(d) == len(cases) and d.br.is_unique
    for row in d.itertuples():
        direction, i, _, y, a = cases[row.br]
        assert (row.direction, row.ar) == (direction, i)
        np.testing.assert_allclose([row.y, row.regular], [y, a], atol=1e-12)
    x = np.array([cases[j][2] for j in d.br])
    group = d.direction.str[:3]
    losses = []
    for key in sorted(group.unique()):
        test = (group == key).to_numpy()
        part = d[test]
        target = d[['y', 'regular']].to_numpy()[~test]

        def predict(n):
            matrix = x[:, :n]
            center = matrix[~test].mean(0)
            scale = matrix[~test].std(0)
            z = (matrix-center)/np.where(scale > 0, scale, 1)
            design = np.vstack([z[~test], np.sqrt(20)*np.eye(n)])
            rhs = np.vstack([target-target.mean(0), np.zeros((n, 2))])
            return z[test] @ np.linalg.lstsq(design, rhs, rcond=None)[0] + target.mean(0)

        h = predict(16)[:, 0].clip(0)
        raw, q = predict(x.shape[1]).T
        r = (part.regular.to_numpy()-q.clip(0, 60))/60
        c, f = raw.clip(0), (raw-.1*r).clip(0)
        y = part.y.to_numpy()
        gain = (c-f)*(c+f-2*y)
        np.testing.assert_allclose(np.column_stack([h, raw, q.clip(0, 60), c, f, gain]),
                                   part[['H', 'raw', 'q', 'C', 'F', 'gain']], atol=1e-9, rtol=0)
        mse, weight = oracle(raw, r, y)
        print(key, len(part), 'saving %.10f H %.10f oracle %.10f w %.8f' %
              (gain.mean(), np.mean((y-h)**2), mse, weight))
        losses.append(mse)
    mean = d.groupby(group).gain.mean().mean()
    totals = d.groupby(group).gain.transform('sum')
    n = d.groupby(group).gain.transform('size')
    omitted = mean + ((totals-d.gain)/(n-1)-totals/n)/len(losses)
    print('oracle mean', np.mean(losses), 'verified', len(d), 'saving', mean)
    print('single omissions', omitted.min(), omitted.max(), 'nonpositive', sum(omitted <= 0))
    print(d.loc[[omitted.idxmin(), omitted.idxmax()]].to_string())
    positive = d.regular > 0
    for label, mask in [('marked', positive), ('zero', ~positive),
                        ('extra', positive & (d.regular > d.q)),
                        ('less', positive & (d.regular < d.q))]:
        print(label, d[mask].groupby(group).gain.agg(['size', 'mean', 'sum']).to_string())
    print('largest loss with extra time')
    print(d.loc[[d[d.regular > d.q].gain.idxmin()]].to_string())


if __name__ == '__main__':
    verify(Path(sys.argv[1]), Path(sys.argv[2]))
