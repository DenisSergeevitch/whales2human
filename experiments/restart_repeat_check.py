"""Reconstruct T-810 from archive rows. Refit, then diagnose weight and lag."""
from hashlib import sha256
from io import StringIO
from pathlib import Path
import sys
import warnings

import numpy as np
import pandas as pd
import rdata
from scipy.optimize import brentq, minimize
from scipy.special import expit, logit

FILES = [
    ('Manuscript_mtab_etab.Rd', '966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb'),
    ('Supplementary_data.Rdata', 'aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8')]
LINKS = [
    '199a199b 199b199c 199c199a 182a182b 182b182a 186a186b 186b186a',
    '241a241b 241b241a 244a245a 245a244a 255b255c 255c255b 259a259b 259b259a']


def read(folder, year):
    name, digest = FILES[year]
    path = folder / name
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(name)
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", 'Missing constructor for R class "POSIX')
        obj = rdata.read_rda(path)
    m = obj['mtab']
    if year:
        key = m.ind
        data = m[['datetime', 'depth_first', 'fluken', 'BUZZ_pres']].astype(float)
        data['base'] = np.asarray(obj['fitBool_baseline'], dtype=bool)
    else:
        key = m.Tag_ID
        data = m[['Start_UTC', 'depth_first', 'fl_rate', 'nBUZZ']].astype(float)
        data['nBUZZ'] = data.nBUZZ.clip(upper=1)
        data['base'] = m.Session.eq('Baseline').fillna(False)
    data.columns = ['t', 'z', 's', 'flag', 'base']
    tags = {}
    for tag in {link[k:k+4] for link in LINKS[year].split() for k in (0, 4)}:
        h = data[key.str.endswith('_'+tag)].sort_values('t').copy()
        assert np.all(np.diff(h.t) == 60)
        full = h[['z', 's', 'flag']].notna().all(axis=1) & h.base
        ok = full.shift().rolling(5).sum().eq(5) & h.base & h.z.notna()
        dz = h.z.diff()
        h['anchor'] = h.flag.shift()
        h['restart'] = h.flag.shift(2).rolling(2).sum().eq(0).astype(int)
        h['prev'] = h.index.to_series().shift()
        features = [h.z, dz, dz.shift(), abs(dz), h.z.diff(5), h.s.shift(),
                    h.s.shift().rolling(5).mean(), *[h.flag.shift(k) for k in (5, 4, 3, 2)]]
        h['vec'] = list(zip(*features))
        tags[tag] = h[ok]
    return tags


def rebuild(tags, year, delta=0):
    rows = []
    for link in LINKS[year].split():
        a, b = link[:4], link[4:]
        targets = {int(round(z.t*10)): z for z in tags[b].itertuples()
                   if z.anchor == 1 and z.z >= 100 and np.isfinite(z.flag)}
        times = np.array(sorted(targets))
        for cue in tags[a].itertuples():
            # Start from A's end and look forward to a B boundary.
            edge = int(round(cue.t*10))+10*delta
            for stamp in times[(times >= edge+900) & (times < edge+1500)]:
                z = targets[stamp]
                lag = (stamp-edge)/10
                v = (*z.vec, z.restart, *cue.vec, abs(z.z-cue.z), lag, cue.anchor)
                rows.append(dict(a=a, b=b, ar=int(cue.prev), br=z.Index, lag=lag,
                                 x=int(cue.anchor), R=z.restart, y=int(z.flag), v=v))
    out = pd.DataFrame(rows).set_index(['a', 'b', 'br']).sort_index()
    assert out.index.is_unique
    return out


def refit(train, length, target):
    x = np.stack(train.v)[:, :length]
    y = train[target].to_numpy()
    center, sd = x.mean(0), x.std(0)
    sd[sd == 0] = 1
    z = np.column_stack([np.ones(len(x)), (x-center)/sd])

    def objective(w):
        s = z @ w
        penalty = 10*w
        penalty[0] = 0
        value = (np.logaddexp(0, s)-s*y).sum() + w @ penalty / 2
        return value, z.T @ (expit(s)-y) + penalty

    result = minimize(objective, np.zeros(length+1), method='BFGS', jac=True,
                      options={'gtol': 1e-8})
    assert np.max(abs(result.jac)) < 1e-5
    return lambda v: result.x[0] + (v[:, :length]-center)/sd @ result.x[1:]


def cases(path, rebuilt):
    raw = path.read_text()
    d = pd.read_csv(StringIO(raw[raw.index('group,a,b,'):]))
    d = d.set_index(['a', 'b', 'br']).sort_index()
    assert d.index.is_unique and d.index.equals(rebuilt.index)
    for k in ['ar', 'lag', 'x', 'y', 'R']:
        np.testing.assert_allclose(d[k], rebuilt[k], rtol=0, atol=1e-8)
    return d


def check(folder, development, transfer):
    train = rebuild(read(folder, 0), 0)
    cases(development, train)
    tags = read(folder, 1)
    test = rebuild(tags, 1)
    d = cases(transfer, test)
    v = np.stack(test.v)
    common = refit(train, 26, 'y')
    cue = refit(train, 25, 'x')
    for key, model in [('p_H', refit(train, 12, 'y')), ('p_C', refit(train, 25, 'y')),
                       ('p_M', common), ('q', cue)]:
        np.testing.assert_allclose(expit(model(v)), d[key], rtol=0, atol=1e-6)
    r = v[:, -1]-expit(cue(v))
    p = expit(common(v)+np.log(1.5)*r)
    np.testing.assert_allclose(p, d.p_updated, rtol=0, atol=1e-6)
    gain = np.log(np.where(d.y, p/d.p_M, (1-p)/(1-d.p_M)))
    np.testing.assert_allclose(gain, d.gain, rtol=0, atol=1e-6)
    print('verified', len(train), len(test))
    primary = d[d.R == 1]
    weight = 1/primary.groupby('group').y.transform('size')/4
    y, m = primary.y.to_numpy(), logit(primary.p_M.to_numpy())
    residual = (primary.x-primary.q).to_numpy()

    def slope(w):
        return weight @ ((expit(m+w*residual)-y)*residual)

    best = brentq(slope, 0, 100) if slope(0) < 0 else 0
    base = weight @ (np.logaddexp(0, m)-m*y)
    s = m+best*residual
    print('best coefficient, odds, relative saving', best, np.exp(best),
          1-weight @ (np.logaddexp(0, s)-s*y)/base)
    # Necessary conditions for ANY common positive multiplier. By convexity
    # a group losing at w0 must lose at every larger w. Below w0 pooled
    # saving is increasing if pooled loss is still decreasing at w0.
    w0 = np.log(1.5)
    print('slope of pooled loss at planned weight', slope(w0))
    print('relative saving at planned weight', weight @ primary.gain / base)
    print('losing groups at planned weight',
          primary.groupby('group').gain.mean().loc[lambda g: g < 0].to_dict())
    print('largest losses and gains by cue')
    for x, g in primary.groupby('x'):
        print(g.loc[[g.gain.idxmin(), g.gain.idxmax()]].to_string())

    def saving(matrix):
        q = expit(cue(matrix))
        z = common(matrix)
        f = z+np.log(1.5)*(matrix[:, -1]-q)
        return weight @ (np.logaddexp(0, z)-np.logaddexp(0, f)+(f-z)*y)

    original = v[d.R == 1]
    for delta in (-20, 20):
        shifted = rebuild(tags, 1, delta)
        shifted = shifted[shifted.R == 1]
        assert shifted.index.equals(primary.index)
        changed = shifted.ar != primary.ar
        flips = shifted.x != primary.x
        print(delta, 'changed rows', changed.sum(), 'flips', flips.sum(),
              flips.groupby(level=['a', 'b']).sum().to_dict())
        alt = np.stack(shifted.v)
        lag_only, row_only = original.copy(), alt.copy()
        lag_only[:, -2] = alt[:, -2]
        row_only[:, -2] = original[:, -2]
        print('original, lag only, A row only, both',
              [float(saving(w)) for w in [original, lag_only, row_only, alt]])


if __name__ == '__main__':
    check(*map(Path, sys.argv[1:]))
