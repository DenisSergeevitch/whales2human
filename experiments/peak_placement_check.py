"""Independent minute join and augmented least squares replay."""
import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import rdata

path = Path(sys.argv[1])
assert hashlib.sha256(path.read_bytes()).hexdigest() == (
    'aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8')
data = rdata.read_rda(path)
table = data['mtab']
table['ok'] = data['fitBool_baseline']


def view(tag):
    g = table[table.ind == 'sw19_'+tag]
    t, z, s, b, ok = [g[k].astype(float) for k in
                      ('datetime', 'depth_first', 'fluken', 'BUZZ_pres', 'ok')]
    assert t.diff().dropna().eq(60).all()
    valid = (ok == 1) & np.isfinite(s) & b.isin([0, 1]) & np.isfinite(z)
    keep = valid.shift().rolling(5).sum().eq(5) & np.isfinite(z)
    future = ((ok == 1) & np.isfinite(s)).rolling(3).sum().shift(-2).eq(3)
    peak = ((s.diff() >= 2) & (s.diff(-1) >= 2)).astype(int)
    h = pd.DataFrame(dict(time=t, depth=z, row=g.index, prev=g.index.to_series().shift(),
                          eligible=keep, follow=future, y=peak-peak.shift(-1)))
    for j in range(1, 6):
        h[f's{j}'], h[f'b{j}'], h[f'd{j}'] = s.shift(j), b.shift(j), z.diff().shift(j-1)
    return h


frames = []
for pair in ['241a 241b', '244a 245a', '255b 255c', '259a 259b']:
    for a, b in [pair.split(), pair.split()[::-1]]:
        x, y = view(a).add_prefix('a'), view(b).add_prefix('b')
        y['cut'] = y.btime-30
        m = pd.merge_asof(y, x, left_on='cut', right_on='atime', tolerance=60.)
        m = m[(m.cut-m.atime < 60) & m.aeligible.eq(True) & m.beligible
              & m.bfollow & (m.bdepth >= 20) & (m.ab2 == 0)].copy()
        m['pair'] = pair
        frames.append(m)
d = pd.concat(frames).sort_values('brow')
check = pd.read_csv(sys.argv[2]).sort_values('startB')
for k, col in [('aprev', 'endA'), ('brow', 'startB'), ('ab1', 'cue'), ('by', 'y')]:
    np.testing.assert_array_equal(d[k], check[col])
d['gap'] = abs(d.adepth-d.bdepth)
d['lag'] = d.btime-d.atime
features = ['depth'] + [f'{v}{j}' for v in 'sbd' for j in range(1, 6)]
own = ['b'+f for f in features]
both = own + ['a'+f for f in features if f != 'b1'] + ['gap', 'lag']


def fit(cols, target, test):
    x = d[cols].to_numpy()
    z = (x-x[~test].mean(0))/np.maximum(x[~test].std(0), 1e-12)
    design = np.c_[np.ones(len(z)), z]
    extra = np.sqrt(10)*np.eye(len(cols)+1)[1:]
    coef = np.linalg.lstsq(np.vstack([design[~test], extra]),
                           np.r_[d[target][~test], np.zeros(len(cols))], rcond=None)[0]
    return design[test]@coef


for pair in d.pair.unique():
    test = (d.pair == pair).to_numpy()
    h = fit(own, 'by', test)
    c = fit(both, 'by', test)
    f = c+.05*(d.ab1[test].to_numpy()-fit(both, 'ab1', test))
    np.testing.assert_allclose(np.c_[h, c, f], check[test][['H', 'C', 'F']], atol=1e-9, rtol=0)
    print(pair, test.sum(), np.mean((np.c_[h, c, f]-d.by[test].to_numpy()[:, None])**2, 0))
print('verified', len(d))
