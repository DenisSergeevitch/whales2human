"""Audit T-866's recent-onset forecast over a whole quarter-second cycle."""
import argparse
import csv
import hashlib
from collections import defaultdict
from dataclasses import dataclass
from decimal import Decimal
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

DIGEST = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
DATES = dict(zip('106 114 119 061 078 085 090'.split(),
                 '2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 2015-03-26 2015-03-31'.split()))
LARGE = '2015-03-02'
S = 10**9
W = S // 4
WAIT = np.array([2, 4, 8, 16, 32]) * W
# Offsets added to the decision for the A count and the end of the 0.5 s window.
TESTS = {'recent': (0, 0), 'earlier': (0, -4*S), 'future': (0, 3*W), 'delay': (-S//50, -S//50)}


@dataclass
class Gap:
    day: str
    tag: str
    p: int
    q: int
    end: int
    target: int
    own: list
    a: np.ndarray
    b: np.ndarray


def ns(s):
    return round(Decimal(s) * S)


def read(path):
    data = Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError('S19A checksum mismatch')
    groups, checks = defaultdict(list), defaultdict(list)
    counts = [0, 0]
    for i, r in enumerate(csv.DictReader(data.decode().splitlines()), 2):
        tag = r['Tag']
        if tag[2:5] not in DATES or r['Focal'] not in ('0.0', '1.0'):
            continue
        b = r['Focal'] == '1.0'
        counts[b] += 1
        n = int(float(r['nClicks']))
        ici = [r[f'ICI{j}'] for j in range(1, min(41, n))]
        gaps = list(map(ns, ici))
        duration = sum(gaps) if len(gaps) == n-1 and min(gaps) > 0 else ns(r['Duration'])
        groups[tag, r['REC']].append((ns(r['TsTo']), i, b, n, duration))
        if b and gaps:
            checks[tag[2:5], n].append((i, tag, np.array(ici, float)))
    bad = set()
    for group in checks.values():
        for (i, t, x), (j, u, y) in combinations(group, 2):
            if t != u and np.max(np.abs(x-y)) < .002:
                bad.update([i, j])
    print(f'{len(data.decode().splitlines())-1} rows, {len(groups)} tag-RECs, A/B {counts}, '
          f'{len(bad)} disputed B rows')
    return groups, bad


def build(groups, bad):
    out, long, nonpos = [], 0, 0
    for (tag, _), rows in groups.items():
        b = [r for r in sorted(rows) if r[2] and r[1] not in bad]
        a = np.array(sorted(r[0] for r in rows if not r[2]), dtype=np.int64)
        bs = np.array([r[0] for r in b], dtype=np.int64)
        prev = 0
        for p, q in zip(b, b[1:]):
            end = p[0] + p[4]
            wait = q[0] - end
            if 0 < wait <= 30*S:
                own = [np.log(p[3]), np.log(max(p[4]/S, .001)),
                       np.log(prev/S) if prev else 0., float(not prev)]
                out.append(Gap(DATES[tag[2:5]], tag, p[1], q[1], end, q[0], own, a, bs))
            else:
                long += wait > 30*S
                nonpos += wait <= 0
            prev = wait if 0 < wait <= 30*S else 0
    print(f'{len(out)} gaps, {long} long, {nonpos} nonpositive, '
          f'{sum(g.target-g.end < W for g in out)} shorter than W')
    return out


def features(g, t, a, b, offsets=(0, 0)):
    # All lookups use the first position >= the boundary, giving [left, right).
    ta, tc = t + offsets[0], t + offsets[1]
    own = b.searchsorted(t) - b.searchsorted(t-60*S)
    other = a.searchsorted(ta) - a.searchsorted(ta-30*S)
    flag = a.searchsorted(tc) > a.searchsorted(tc-2*W)
    return np.column_stack((WAIT.searchsorted(t-g.end, side='right'),
                            np.tile(g.own, (len(t), 1)), np.log1p(own),
                            np.log1p(other), other == 0, flag))


def point(g, d, check=False):
    t = np.arange(g.end+d, g.target+1, W)
    x = features(g, t, g.a, g.b)
    if check:
        for i, u in enumerate(t):
            prefix = [np.append(s[s < u], [u, u+1]) for s in (g.a, g.b)]
            np.testing.assert_array_equal(features(g, np.array([u]), *prefix)[0], x[i])
    return x, t+W > g.target


def fit(x, y):
    # Parent objective, converted to raw coefficients for repeated evaluation.
    z = x[:, 1:]
    mean, sd = z.mean(0), z.std(0)
    sd[sd == 0] = 1
    X = np.column_stack((np.eye(6)[x[:, 0].astype(int)], (z-mean)/sd))

    def obj(w):
        v = X @ w
        loss = np.sum(np.logaddexp(0., v) - y*v) + .5 * (w[6:] @ w[6:])
        grad = X.T @ (expit(v)-y)
        grad[6:] += w[6:]
        return loss, grad

    start = np.r_[np.full(6, np.log(y.mean()/(1-y.mean()))), np.zeros(z.shape[1])]
    r = minimize(obj, start, jac=True, method='L-BFGS-B', options={'maxiter': 2000})
    if not r.success:
        raise RuntimeError(r.message)
    w = r.x.copy()
    w[6:] /= sd
    w[:6] -= mean @ w[6:]
    return w


def learn(gaps, check):
    xx, yy = zip(*(point(g, 0, check) for g in gaps))
    x, y = np.vstack(xx), np.concatenate(yy)
    dates = np.repeat([g.day for g in gaps], list(map(len, yy)))
    print(f'{len(y)} bins, events by hazard stratum',
          np.bincount(x[y, 0].astype(int), minlength=6).tolist())
    models = {}
    for day in np.unique(dates):
        tr = dates != day
        models[day] = fit(x[tr, :-1], y[tr]), fit(x[tr], y[tr])
    return models, len(y)


def ll(x, y, w):
    slopes = w[6:]
    z = w[x[:, 0].astype(int)] + x[:, 1:1+len(slopes)] @ slopes
    return np.where(y, -np.logaddexp(0., -z), -np.logaddexp(0., z)) / np.log(2)


def breaks(g):
    # An edge passing an onset changes the count one tick AFTER equality.
    # All k share that phase modulo W. Include the target (bin drops out).
    marks = [g.target]
    b = g.b + 60*S
    marks.extend(b[(b >= g.end) & (b <= g.target)])
    for count, flag in TESTS.values():
        for shift in (-count, 30*S-count, -flag, 2*W-flag):
            a = g.a + shift
            marks.extend(a[(a >= g.end) & (a <= g.target)])
    return np.unique(np.r_[0, ((np.asarray(marks)-g.end) % W + 1) % W])


def sweep_gap(g, model):
    d = breaks(g)
    first, k = np.nonzero(d[:, None] + np.arange((g.target-g.end)//W+1)*W <= g.target-g.end)
    t = g.end+d[first]+k*W
    y = t+W > g.target
    sums = []
    for off in TESTS.values():
        x = features(g, t, g.a, g.b, off)
        gain = ll(x, y, model[1])-ll(x, y, model[0])
        sums.append(np.bincount(first, weights=gain))
    return d, np.column_stack(sums + [np.bincount(first), np.bincount(first, weights=y)])


def combine(gaps, pieces, tag_zero):
    # A gap contributes a step function. Sum its jumps on the common grid.
    days, ids, n = np.unique([g.day for g in gaps], return_inverse=True, return_counts=True)
    phase, changes = [], []
    for g, (d, scores) in zip(gaps, pieces):
        p = (d+g.end) % W if tag_zero else d
        order = np.argsort(p)
        p, scores = p[order], scores[order]
        if p[0]:
            p = np.r_[0, p]
            scores = np.vstack((scores[-1], scores))
        phase.append(p)
        changes.append(np.diff(scores, axis=0, prepend=np.zeros((1, scores.shape[1]))))
    raw = np.concatenate(phase)
    grid, loc = np.unique(raw, return_inverse=True)
    jumps = np.zeros((len(grid), len(days), changes[0].shape[1]))
    np.add.at(jumps, (loc, np.repeat(ids, list(map(len, phase)))), np.vstack(changes))
    total = jumps.cumsum(0)
    assert np.all(total[:, :, -1] == n)
    bins = total[:, :, -2].sum(1).astype(int)
    avg = total[:, :, :-2] / n[None, :, None]
    return grid, days, n, avg, bins


def verify(gaps, models, d, expected, detail=False, tag_zero=False):
    dates = defaultdict(list)
    signs, flags = [], []
    for g in gaps:
        x, y = point(g, (d-g.end) % W if tag_zero else d)
        base, full = (ll(x, y, w).sum() for w in models[g.day])
        dates[g.day].append(full-base)
        signs.append(full > base)
        flags.append(bool(x[-1, -1]))
        if detail:
            print(f'gap {d} {g.day} {g.tag} {g.p} {g.q} {len(y)} {int(x[-1,-1])} '
                  f'{base:.7f} {full:.7f} {full-base:+.7f}')
    np.testing.assert_allclose([np.mean(dates[k]) for k in sorted(dates)], expected, rtol=0, atol=1e-10)
    return np.array(signs), np.array(flags)


def audit(gaps, label, detail, refit=False):
    print('\n' + label)
    models, nb = learn(gaps, check=not refit)
    if label == 'published':
        assert (len(gaps), nb) == (991, 17417)
    if label == 'screened':
        assert len(gaps) == 915
    common = [g for g in gaps if g.target-g.end >= W]
    assert len(common) >= .95*len(gaps) and {g.day for g in common} == set(models)
    pieces = [sweep_gap(g, models[g.day]) for g in common]
    for tag_zero in (False, True):
        grid, days, n, scores, bins = combine(common, pieces, tag_zero)
        width = np.diff(np.r_[grid, W])/W
        means = scores.mean(1)
        print('tag zero' if tag_zero else 'from E', 'spans', len(grid),
              'bins', bins.min(), bins.max(), 'gaps', n.sum())
        print('test   origin     min       mean       max       >0     >=.02   >=recent')
        for j, name in enumerate(TESTS):
            m = means[:, j]
            print(f'{name:7} {m[0]:+.7f} {m.min():+.7f} {m@width:+.7f} {m.max():+.7f} '
                  f'{(m>0)@width:.6f} {(m>=.02)@width:.6f} {(m>=means[:,0]-1e-12)@width:.6f}')
        if tag_zero:
            j = means[:, 0].argmin()
            verify(common, models, grid[j], scores[j, :, 0], tag_zero=True)
            continue
        m = means[:, 0]
        lo = np.flatnonzero(m <= m.min()+1e-12)[0]
        if label == 'published':
            assert abs(m[0]-.024) < .001
        dates = scores[:, :, 0]
        good = (dates > 0).sum(1)
        print('worst interval ns', grid[lo], np.r_[grid, W][lo+1],
              'positive dates at zero, worst, min, max', good[0], good[lo], good.min(), good.max())
        print('date       gaps   origin      worst      mean      min       max      omit-min  omit-max future-mean')
        for j, day in enumerate(days):
            a = dates[:, j]
            omit = np.delete(dates, j, axis=1).mean(1)
            print(day, f'{n[j]:4} {a[0]:+.7f} {a[lo]:+.7f} {a@width:+.7f} {a.min():+.7f} '
                       f'{a.max():+.7f} {omit.min():+.7f} {omit.max():+.7f} {scores[:, j, 2]@width:+.7f}')
        observed = {}
        for i in sorted({0, lo, m.argmax(), len(grid)-1}):
            show = detail and i in (0, lo)
            if show:
                print('gap phase_ns date tag previous target bins last_flag M1 M1s gain')
            observed[i] = verify(common, models, grid[i], dates[i], show)
        (a, b), (c, d) = observed[0], observed[lo]
        print('zero/worst bins', bins[0], bins[lo], 'gaps improved', a.sum(), c.sum(),
              'sign switches', (a != c).sum(), 'last flags', b.sum(), d.sum(),
              'lost/gained', (b & ~d).sum(), (~b & d).sum())


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('csv')
    ap.add_argument('--detail', action='store_true')
    args = ap.parse_args()
    groups, bad = read(args.csv)
    original, screened = build(groups, set()), build(groups, bad)
    print('tag rows RECs first_start_ns last_start_ns gaps screened')
    for tag in sorted({t for t, _ in groups}):
        views = [v for (t, _), v in groups.items() if t == tag]
        marks = [r[0] for v in views for r in v]
        print(tag, len(marks), len(views), min(marks), max(marks),
              sum(g.tag == tag for g in original), sum(g.tag == tag for g in screened))
    pairs = {(g.p, g.q) for g in original}
    print('new gaps after removing disputed B', sum((g.p, g.q) not in pairs for g in screened))
    for subset, label in [(original, 'published'), (screened, 'screened')]:
        audit(subset, label, args.detail)
        audit([g for g in subset if g.day != LARGE], label+' without 2015-03-02', args.detail, True)
