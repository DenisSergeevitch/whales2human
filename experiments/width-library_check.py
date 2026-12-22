"""Independent recomputation of the historical widths from source rows."""
import csv
from collections import defaultdict
from fractions import Fraction as F
import hashlib
from pathlib import Path
import sys

import numpy as np
from scipy.spatial.distance import cdist

root = Path(sys.argv[1])


def read(name, pin):
    file = root/name
    if hashlib.sha256(file.read_bytes()).hexdigest() != pin:
        raise ValueError(name)
    with file.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def steps(r, n):
    if n > int(r['nClicks']):
        return None
    v = tuple(F(r[f'ICI{i}'] or 0) for i in range(1, n))
    if v and min(v) >= F(1, 100):
        return v


tags = '106a 114a 119a 061b 078a 085a 090a 091a 097a 100a 103a 115b'.split()
old = read('S01/DominicaCodas.csv','53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45')
new = read('S19A/retag.csv','17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
credits = defaultdict(list)
for row in new:
    n = int(row['nClicks'])
    if row['Focal']=='1.0' and 3<=n<=41 and (g:=steps(row,n)):
        credits[row['Tag'][:5],n].append((row,g))
valid = {}
for group in credits.values():
    for row,g in group:
        if row['Whale']!='1' or row['Tag'][2:] not in tags:
            continue
        if any(q['Tag']!=row['Tag'] and all(abs(a-b)<=F(1,500) for a,b in zip(h,g)) for q,h in group):
            continue
        valid[row['codaNUM2018']] = row,g


def quantile(values, p):
    """Linearly interpolate between the two neighboring order statistics."""
    v = np.sort(values)
    j = p*(len(v)-1)
    a, b = int(np.floor(j)), int(np.ceil(j))
    return v[a]+(j-a)*(v[b]-v[a])


def width():
    train = [(r['Date'], steps(r, 5)) for r in old if steps(r, 5)]
    test = [(r['Tag'], g[:4]) for r, g in valid.values() if len(g)>=4]
    print('library and test', len(train), len(test))
    d0, v0 = zip(*train)
    X = np.log(np.asarray(v0, float))
    residuals = []
    for j in range(0, len(train), 128):
        dist = cdist(X[j:j+128, :3], X[:, :3], 'sqeuclidean')
        dist[np.array(d0[j:j+128])[:, None] == np.array(d0)[None, :]] = np.inf
        for i, d in enumerate(dist):
            nearest = np.argpartition(d, 24)
            if d[nearest[24]] == max(d[nearest[:24]]):
                nearest = np.argsort(d, kind='stable')
            q = quantile(X[nearest[:24], 3], .5)
            residuals.append(abs(q-X[j+i, 3]))
    fixed = 2*quantile(residuals, .8)
    print('constant full width', fixed)
    spans = np.log(np.asarray([sum(g[:3]) for g in v0], float))
    by_tag = defaultdict(list)
    for t, g in test:
        z = np.log(np.array(g, float))
        dist = cdist(X[:, :3], z[None, :3], 'sqeuclidean').ravel()
        local = X[np.argsort(dist, kind='stable')[:48], 3]
        span = np.log(float(sum(g[:3])))
        tempo = X[np.argsort(abs(spans-span), kind='stable')[:24], 3]
        full = lambda v: quantile(v, .9)-quantile(v, .1)
        by_tag[t].append([z[3]-quantile(local[:24], .5), full(local[:24]), fixed,
                          full(local[:12]), full(local), full(tempo)])
    report = []
    for t, group in sorted(by_tag.items()):
        data = np.array(group)
        e = data[:, :1]
        w = data[:, 1:]
        def interval_loss(v):
            return v+10*np.maximum(0, np.maximum(-e-v/2, e-v/2))
        shuffled = np.mean([interval_loss(np.roll(w[:, :1], j, axis=0)).mean() for j in range(len(e))])
        report.append([*interval_loss(w).mean(0), shuffled, *np.mean(abs(e)<=w/2, axis=0)])
    means = np.mean(report, axis=0)
    print('scores', *means[:6])
    print('coverage', *means[6:])
    np.testing.assert_allclose(means, [.3072226995, .3397046309, .2918721610, .3112445184,
                                       .4427199667, .3386132103, .8004213024, .8997057329,
                                       .7498681597, .8195576349, .9117928345], atol=1e-8, rtol=0)


if __name__ == '__main__':
    width()
