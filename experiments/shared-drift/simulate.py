"""Simulate depth at observed times under a common process, with no cross-whale term."""
import csv
from itertools import product
from pathlib import Path
import sys

import numpy as np

from schedules import march, tagged
from scores import rotations, tails, by_date, sign_test, own, check_a, check_b

SEED, N = 15662003, 2000
PIVOT = (1.5, .63)
GRID = [(1.5, 0.)] + list(product([.5, 1., 1.5, 2., 4., 8., 24.], [.15, .30, .45, .63, .75, .90]))


def latent(s, t, tau, e):
    u = np.empty_like(e)
    for group in np.unique(s.group):
        i = np.flatnonzero(s.group == group)
        i = i[np.argsort(t[i], kind='stable')]
        u[:, i[0]] = e[:, i[0]]
        decay = np.exp(-np.diff(t[i]) / (3600*tau))
        for a, b, r in zip(i, i[1:], decay):
            u[:, b] = r*u[:, a] + np.sqrt(1-r*r)*e[:, b]
    return u


def transform(s, u, noise, f, rank=False):
    z = np.sqrt(f)*u + np.sqrt(1-f)*noise
    for i in s.indices.values():
        v = s.z[i]
        if rank:
            z[:, i] = np.sort(v)[np.argsort(np.argsort(z[:, i], axis=1), axis=1)]
        else:
            z[:, i] = v.mean() + v.std()*z[:, i]
    return z


def compatibility(x, real):
    # Fraction of simulated points at least as far as the observation.
    inv = np.linalg.inv(np.cov(x.T))
    delta = np.vstack((x, real))-x.mean(axis=0)
    d = np.einsum('ni,ij,nj->n', delta, inv, delta)
    assert np.isfinite(d).all()
    return dict(tail=(d[:-1] >= d[-1]).mean(), ok=int(d[-1] <= np.quantile(d[:-1], .95)))


def summary(s, z, pair, real, name):
    x = np.c_[pair, own(s, z)]
    assert np.isfinite(x).all()
    result = {}
    for count in (2, 3):
        for key, val in compatibility(x[:, :count], real[:count]).items():
            result[key+str(count)] = val
    labels = ['dist', 'cos', 'own'] if name == 'A' else ['same', 'near', 'own']
    if name == 'B':
        labels.append('diff')
        x = np.c_[x, x[:, 0]-x[:, 1]]
        real = np.r_[real, real[0]-real[1]]
    for key, v, target in zip(labels, x.T, real):
        result[key] = v.mean()
        result[key+'_lo'], result[key+'_hi'] = np.quantile(v, [.025, .975])
        result[key+'_as'] = (v <= target if key == 'dist' else v >= target).mean()
    return result


def wilson(p, n):
    t = 1.96**2
    a = (p+t/(2*n))/(1+t/n)
    delta = np.sqrt(p*(1-p)*t/n+t*t/(4*n*n))/(1+t/n)
    return a-delta, a+delta


def rate(yes):
    p = yes.mean()
    lo, hi = wilson(p, len(yes))
    return dict(yes=p, yes_lo=lo, yes_hi=hi)


def a_cell(s, z, real, lib, shifts, longer):
    observed = rotations(lib, s, z, np.zeros((len(z), 1, len(s.n)), int))[:, 0]
    perm = rotations(lib, s, z, shifts)
    accept = tails(observed, perm) <= .05
    out = summary(s, z, observed, real, 'A')
    out.update(dist_yes=accept[:, 0].mean(), cos_yes=accept[:, 1].mean(),
               both_as=((observed[:, 0] <= real[0]) & (observed[:, 1] >= real[1])).mean(),
               **rate(accept.all(1)))
    if longer:
        # Retain the first 399 rotations. Draw more to reach the original lengths.
        extra = np.random.default_rng([SEED, 17])
        m = 500
        count = []
        for a in range(0, m, 25):
            off = extra.integers(s.n, size=(25, 9600, len(s.n)))
            more = rotations(lib, s, z[a:a+25], off)
            p = np.concatenate((perm[a:a+25], more), axis=1)
            count.append(np.c_[tails(observed[a:a+25], p)[:, 0],
                               tails(observed[a:a+25], p[:, :4999])[:, 1]])
        full = np.vstack(count) <= .05
        for label, flags in [('short', accept[:m]), ('full', full)]:
            print(label, 'of', m, 'distance, cosine, both', *flags.sum(0), flags.all(1).sum())
    return out


def b_cell(s, z, real):
    by, w = by_date(s, z)
    observed, p = sign_test(by, w)
    out = summary(s, z, observed, real, 'B')
    out.update(rate((p <= .05) & (observed[:, 0] > observed[:, 1])))
    for key, mask in [('first', ~s.new), ('new', s.new)]:
        pair, pt = sign_test(by[:, mask], w[mask])
        out[key+'_same'], out[key+'_near'] = pair.mean(axis=0)
        out[key+'_yes'] = ((pt <= .05) & (pair[:, 0] > pair[:, 1])).mean()
    return out


def run(name, s, real, lib, output):
    rows = []
    for v, variant in enumerate(['main', 'start', 'rank']):
        rng = np.random.default_rng([SEED, int(name == 'B'), v])
        e, noise = rng.standard_normal((2, N, len(s.z)))
        if name == 'A':
            shifts = rng.integers(s.n, size=(N, 399, len(s.n)))
        for tau, f in (GRID if v == 0 else [PIVOT]):
            common = latent(s, s.start if v == 1 else s.t, tau, e)
            z = transform(s, common, noise, f, v == 2)
            if name == 'A':
                longer = not v and (f == 0 or (tau, f) == PIVOT)
                if longer:
                    print('rotation check, tau, share', tau, f)
                stats = a_cell(s, z, real, lib, shifts, longer)
            else:
                stats = b_cell(s, z, real)
            rows.append(dict(model=variant, hours=tau, f=f, **stats))
    with open(output / (name+'.csv'), 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        for row in rows:
            writer.writerow({k: f'{v:.6f}' if isinstance(v, float) else v for k, v in row.items()})


if __name__ == '__main__':
    name, source, lib, dest = sys.argv[1:]
    assert name in ('A', 'B')
    s = march(source) if name == 'A' else tagged(source)
    real = check_a(s, lib) if name == 'A' else check_b(s)
    run(name, s, real, lib, Path(dest))
