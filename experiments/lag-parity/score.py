"""Conditional forecasts with shared drift, noise, and visible step counts."""
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
from math import gamma, pi
from pathlib import Path
from statistics import median
import sys

import numpy as np

HASHES = {
    's.csv': '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
    'pairs.csv': '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b',
}
DATES = dict(sw119='2014-04-29', sw078='2015-03-19', sw090='2015-03-31',
             sw091='2015-04-01', sw133='2016-05-12')
P = ((0.,), (1.,), (.5,), (.25, .75, .9))
NAMES = ('Single', 'Strict', 'Independent', 'Flexible', 'Mixture')
S = np.array([.25, .5, 1., 2., 4., 8., 16.])
Q = np.array([0., 1., 4.])


def read(root, name):
    data = (root / name).read_bytes()
    if sha256(data).hexdigest() != HASHES[name]:
        raise ValueError(f'Wrong version of {name}')
    return csv.DictReader(data.decode('utf-8-sig').splitlines())


def clicks(r):
    t = [1000 * Fraction(r['TsTo'])]
    for j in range(1, int(r['nClicks'])):
        try:
            x = 1000 * Fraction(r[f'ICI{j}'])
        except (ValueError, KeyError):
            return []
        if x <= 0:
            return []
        t.append(t[-1] + x)
    return t


def changed_lag(a, b):
    """Optional #3790 target. Inspect every maximum correspondence."""
    for k in range(min(len(a), len(b)), 2, -1):
        alternatives = set()
        for u in combinations(a, k):
            for v in combinations(b, k):
                delays = [y-x for x, y in zip(u, v)]
                if max(delays) - min(delays) <= 5:
                    if u[0] == a[0] and v[0] == b[0]:
                        return None
                    alternatives.add(median(delays))
        if alternatives:
            return next(iter(alternatives)) if len(alternatives) == 1 else None
    return None


def sample(root):
    rows = dict(enumerate(read(root, 's.csv'), 2))
    links = [(int(r['line']), int(r['other_line'])) for r in read(root, 'pairs.csv')
             if r['table'] == 'S19A']

    def key(i):
        return tuple(rows[i][s] for s in ('Tag', 'REC', 'Bout'))

    def pair(i, j):
        return tuple(sorted((key(i)[0], key(j)[0])))

    freq = Counter((pair(i, j), endpoint) for i, j in links for endpoint in (i, j))
    groups = defaultdict(list)
    changed = 0
    for i, j in links:
        if max(freq[pair(i, j), k] for k in (i, j)) > 1:
            continue
        a, b = map(lambda k: clicks(rows[k]), (i, j))
        y = 1000 * (Fraction(rows[j]['TsTo']) - Fraction(rows[i]['TsTo']))
        z = changed_lag(a, b)
        changed += z is not None
        groups[key(i), key(j)].append(((i, j), (a, b), y, y if z is None else z))
    print('links, unique, groups, alternative lags', len(links),
          sum(map(len, groups.values())), len(groups), changed)
    return groups


@dataclass
class Window:
    day: str
    block: int
    pair: tuple
    steps: tuple
    elapsed: tuple
    lag: tuple
    other: tuple


def windows(groups, direction):
    result, lost = [], Counter()
    for block, (keys, group) in enumerate(sorted(groups.items()), 1):
        day = DATES[keys[0][0][:5]]
        assert day == DATES[keys[1][0][:5]]
        rows = []
        for link, times, y, z in group:
            v = times[direction]
            if len(v) < 3:
                lost['malformed'] += 1
                continue
            rows.append((v[0], link[direction], v[-1], link, y, z))
        rows.sort()
        for i, r in enumerate(rows):
            history = [j for j in range(i)
                       if r[0]-30000 <= rows[j][0] < r[0] and rows[j][2] < r[0]][-6:]
            if len(history) < 6:
                lost['short'] += 1
                continue
            ix = history + [i]
            starts = [rows[j][0] for j in ix]
            if len(set(starts)) < 7:
                lost['tie'] += 1
                continue
            d = tuple(b-a for a, b in zip(ix, ix[1:]))
            h = tuple(float((b-a)/1000) for a, b in zip(starts, starts[1:]))
            lag, other = [tuple((-1)**direction * rows[j][k] for j in ix) for k in (4, 5)]
            result.append(Window(day, block, r[3], d, h, lag, other))
    print('scored, malformed, short, tie', len(result), *[lost[x] for x in ('malformed', 'short', 'tie')])
    return result


def kernel(d, h):
    """Inverse t scale matrices before multiplying by s², and state probabilities."""
    n = len(d)
    paths = np.array(list(product([0, 1], repeat=n)))
    v = np.diff(paths, axis=1, prepend=0)
    flip = np.abs(v)
    prior = []
    for ps in P:
        w = []
        for p in ps:
            a = (1 - (1-2*p)**np.asarray(d))/2
            w.append(np.prod(np.where(flip, a, 1-a), axis=1))
        prior.append(np.mean(w, axis=0))
    prior.append(np.mean(prior[:3], axis=0))
    assert np.allclose(np.sum(prior, axis=1), 1)
    diff = np.diff(np.eye(n+1), axis=0)
    base = diff @ diff.T + np.outer(h, h)
    base = base + Q[:, None, None]**2 * np.diag(h)
    mats = base[:, None] + 64*v[:, :, None]*v[:, None, :]
    det = np.linalg.det(mats)
    assert np.all(det > 0)
    c = gamma((3+n)/2) / (gamma(1.5)*(3*pi)**(n/2))
    return np.linalg.inv(mats), c / np.sqrt(det), np.array(prior).T


def marginal(k, r):
    inv, norm, weights = k
    n = r.shape[1]
    square = np.einsum('ai,qpij,aj->aqp', r, inv, r)
    mass = np.zeros_like(square)
    for s in S:
        mass += (1 + square/(3*s*s))**(-(3+n)/2)/s**n
    density = (mass*norm).mean(axis=1) @ weights / len(S)
    return np.log(density)


def parts(window, unit=False, other=False):
    d = (1,)*6 if unit else window.steps
    h, y = window.elapsed, window.other if other else window.lag
    # Form differences before floating conversion, so the tag offset cancels exactly.
    r = np.array([[float(b-a) for a, b in zip(y, y[1:])]])
    past = marginal(kernel(d[:5], h[:5]), r[:, :5])[0]
    full = marginal(kernel(d, h), r)[0]
    return past, full


def gains(w, mode):
    past, full = parts(w, unit=(mode == 'ignore skips'), other=(mode == 'matched'))
    pred = full-past
    return pred[3]-pred[[0, 1, 2, 4]]


def fmt(x):
    return ' '.join(f'{t:+.7f}' for t in x)


def summary(rows, scores, full=False):
    days = sorted({w.day for w in rows})
    per_day = []
    for day in days:
        mask = np.array([w.day == day for w in rows])
        n = sum(mask)
        m = scores[mask].mean(axis=0)
        if full:
            skipped = sum(w.day == day and max(w.steps) > 1 for w in rows)
            print(day, n, 'skipped', skipped, fmt(m))
        per_day.append(m)
    avg = np.mean(per_day, axis=0)
    if full:
        print('mean', fmt(avg))
        mins = np.min([(len(days)*avg-x)/(len(days)-1) for x in per_day], axis=0)
        wins = (np.array(per_day) > 1.e-9).sum(axis=0)
        print('min on deletion', fmt(mins), 'wins', *wins)
        supported = sum(n >= 5 for n in Counter(w.day for w in rows).values()) >= 3
        ok = (avg > 1.e-9) & (mins > 1.e-9) & (2*wins > len(days))
        print('passes per rival', *map(int, ok), 'coverage', supported)
        return supported, all(ok)
    return avg


def subset(label, rows, scores, condition):
    mask = np.array([condition(w) for w in rows])
    chosen = [w for keep, w in zip(mask, rows) if keep]
    if chosen:
        print(label, len(chosen), 'dates', len({w.day for w in chosen}),
              fmt(summary(chosen, scores[mask])))
    else:
        print(label, 0)


def report(groups, direction):
    print('reverse' if direction else 'forward', 'vs Single Strict Independent Mixture')
    rows = windows(groups, direction)
    scores = np.array([gains(w, 'primary') for w in rows])
    decision = summary(rows, scores, True)
    for w, gain in zip(rows, scores):
        if gain[-1] <= scores[:, -1].min() + 1.e-9:
            print('worst vs mixture, lines', *w.pair, fmt(gain))
    counts = Counter(w.block for w in rows)
    for b, n in counts.items():
        if n == max(counts.values()):
            subset(f'omit largest block ({n} targets)', rows, scores, lambda w: w.block != b)
    subset('without sw091 and sw078', rows, scores,
           lambda w: w.day not in (DATES['sw091'], DATES['sw078']))
    subset('consecutive', rows, scores, lambda w: max(w.steps) == 1)
    subset('skipped', rows, scores, lambda w: max(w.steps) > 1)
    print('windows with at least one alternative lag', sum(w.lag != w.other for w in rows))
    for mode in ('ignore skips', 'matched'):
        print(mode)
        summary(rows, np.array([gains(w, mode) for w in rows]), True)
    return decision


def synthetic():
    steps = (1, 1, 2, 1, 2, 1)
    h = np.array([1., 1., 1.5, 1., 2., 1.])
    whole, past = kernel(steps, h), kernel(steps[:5], h[:5])
    rng = np.random.default_rng(381)
    n = 8192
    print('prior check n', n, 'generator minus', *NAMES)
    for k, ps in enumerate(P):
        s = rng.choice(S, size=(n, 1))
        q = rng.choice(Q, size=(n, 1))
        p = rng.choice(ps, size=(n, 1))
        # Explicitly generate every intermediate step.
        steps_all = rng.uniform(size=(n, sum(steps))) < p
        levels = (steps_all.cumsum(axis=1)[:, np.cumsum(steps)-1] % 2)
        v = np.diff(levels, axis=1, prepend=0)
        increment = (np.diff(rng.normal(size=(n, 7)), axis=1)
                     + q*np.sqrt(h)*rng.normal(size=(n, 6))
                     + h*rng.normal(size=(n, 1))
                     + 8*v*rng.normal(size=(n, 1)))
        r = s*increment/np.sqrt(rng.chisquare(3, size=(n, 1))/3)
        y = np.cumsum(np.column_stack([np.zeros(n), r]), axis=1)
        r = np.diff(y, axis=1)
        pred = marginal(whole, r) - marginal(past, r[:, :5])
        diff = pred[:, [k]] - pred
        print(NAMES[k], fmt(diff.mean(axis=0)), 'SE', fmt(diff.std(axis=0, ddof=1)/np.sqrt(n)))


if __name__ == '__main__':
    groups = sample(Path(sys.argv[1]))
    runs = [report(groups, direction) for direction in (0, 1)]
    verdict = 'retain' if all(b for a, b in runs) else 'retire'
    print('primary', verdict if all(a for a, b in runs) else 'insufficient')
    synthetic()
