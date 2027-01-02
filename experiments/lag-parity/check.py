"""Independent primary check from source columns and lags relative to the first."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from functools import cache
import hashlib
from itertools import product
from pathlib import Path
import sys

import numpy as np
from scipy.special import logsumexp, gammaln


def load(path, digest):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError('Check the input bytes')
    lines = csv.reader(raw.decode('utf-8-sig').splitlines())
    return next(lines), list(lines)


def recount(root, reverse):
    fields, rows = load(root/'s.csv', '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    hdr, links = load(root/'pairs.csv', '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')
    assert hdr[:5] == ['table', 'tag', 'line', 'other_tag', 'other_line']
    by_tag = defaultdict(list)
    for tab, a, x, b, y, *_ in links:
        if tab == 'S19A':
            by_tag[frozenset((a, b))].append((int(y), int(x)) if reverse else (int(x), int(y)))
    blocks = defaultdict(list)

    def get(i, name):
        return rows[i-2][fields.index(name)]

    for tags, choices in by_tag.items():
        counts = Counter(i for link in choices for i in link)
        for i, j in choices:
            assert {get(i, 'Tag'), get(j, 'Tag')} == tags
            if counts[i] + counts[j] != 2:
                continue
            n = int(get(i, 'nClicks'))
            gaps = [Decimal(get(i, 'ICI'+str(k))) for k in range(1, n)]
            if n < 3 or not all(t.is_finite() and t > 0 for t in gaps):
                continue
            key = tuple(get(k, name) for k in (i, j) for name in ('Tag', 'REC', 'Bout'))
            t, u = [Decimal(get(k, 'TsTo')) for k in (i, j)]
            blocks[key].append((t, i, j, t+sum(gaps), u-t))
    for key, group in blocks.items():
        indexed = list(enumerate(sorted(group)))
        for k, (t, i, j, _, offset) in indexed:
            prev = [(ix, a, val) for ix, (a, _, _, end, val) in indexed
                    if end < t and t-a <= 30][-6:]
            if len({a for _, a, _ in prev}) != 6:
                continue
            pairs = (j, i) if reverse else (i, j)
            ix, clocks, lags = zip(*prev, (k, t, offset))
            yield key[0][:5], pairs, ix, clocks, lags


def parity():
    for p in (0., .25, .5, .75, .9, 1.):
        for count in range(1, 10):
            exact = sum(p**sum(a)*(1-p)**(count-sum(a))
                        for a in product([0, 1], repeat=count) if sum(a) % 2)
            assert abs(exact - (1-(1-2*p)**count)/2) < 1.e-12


@cache
def weights(ix):
    # Propagate a two-state transition matrix through the intervening positions.
    n = len(ix)-1
    paths = np.array([[(mask >> j) & 1 for j in range(n)] for mask in range(2**n)])
    probs = []
    for p in (0., 1., .5, .25, .75, .9):
        trans = np.array([[1-p, p], [p, 1-p]])
        prob = np.ones(2**n)
        for j in range(n):
            matrix = np.linalg.matrix_power(trans, ix[j+1]-ix[j])
            left = 0 if j == 0 else paths[:, j-1]
            prob *= matrix[left, paths[:, j]]
        assert np.isclose(prob.sum(), 1.)
        probs.append(prob)
    return paths, np.vstack([*probs[:3], np.mean(probs[3:], axis=0), np.mean(probs[:3], axis=0)])


def joint(ix, clocks, lags):
    # Coordinates relative to the first reading have unit Jacobian.
    n = len(ix)-1
    v, mass = weights(ix)
    t = np.array([float(x-clocks[0]) for x in clocks[1:]])
    y = np.array([1000*float(x-lags[0]) for x in lags[1:]])
    history = np.minimum.outer(t, t)
    slow = np.eye(n) + 1 + np.outer(t, t)
    const = gammaln((3+n)/2) - gammaln(1.5) - n/2*np.log(3*np.pi)
    scale = (2.**np.arange(-2, 5))[:, None]
    logdens = []
    for variance in (0, 1, 16):
        # Add one rank for the second level using determinant lemma.
        chol = np.linalg.cholesky(slow + variance*history)
        u = np.linalg.solve(chol, y)
        b = np.linalg.solve(chol, 8*v.T)
        factor = 1 + np.square(b).sum(axis=0)
        quadratic = u@u - np.square(u@b)/factor
        assert min(quadratic) >= -1e-10
        logvol = np.log(chol.diagonal()).sum() + .5*np.log(factor)
        logdens.append(const - logvol - n*np.log(scale)
                       - ((3+n)/2)*np.log1p(quadratic/(3*scale**2)))
    table = logsumexp(np.array(logdens), axis=(0, 1)) - np.log(21)
    return logsumexp(table, axis=1, b=mass)


def verify(root, reverse):
    grouped = defaultdict(list)
    raw = []
    for day, link, ix, clocks, lags in recount(root, reverse):
        past = joint(ix[:-1], clocks[:-1], lags[:-1])
        full = joint(ix, clocks, lags)
        if not raw:
            shifted = joint(tuple(i+11 for i in ix),
                            tuple(t+100 for t in clocks), tuple(x+10 for x in lags))
            np.testing.assert_allclose(full, shifted, rtol=0, atol=1.e-10)
        forecast = full-past
        delta = forecast[3]-forecast[[0, 1, 2, 4]]
        grouped[day].append(delta)
        raw.append((day, link, delta, past, full))
    for day, values in sorted(grouped.items()):
        print(day, len(values), *(f'{x:+.7f}' for x in np.mean(values, axis=0)))
    daily = np.array([np.mean(v, axis=0) for v in grouped.values()])
    worst = np.min([(daily.sum(axis=0)-v)/(len(daily)-1) for v in daily], axis=0)
    passed = ((daily.mean(axis=0) > 1.e-9) & (worst > 1.e-9)
              & (2*(daily > 1.e-9).sum(axis=0) > len(daily)))
    print('primary', len(raw), *(f'{x:+.7f}' for x in daily.mean(axis=0)),
          'minimum', *(f'{x:+.7f}' for x in worst), 'pass', *map(int, passed))
    return raw


def compare(root, audits):
    # Only now open score.py. Check every window, including the hidden-lag invariant.
    import runpy
    from dataclasses import replace
    m = runpy.run_path(str(Path(__file__).with_name('score.py')))
    groups = m['sample'](root)
    for direction, audit in enumerate(audits):
        sample = m['windows'](groups, direction)
        windows = {w.pair: w for w in sample}
        assert len(windows) == len(sample) == len(audit)
        for day, pair, _, baseline, joint_log in audit:
            w = windows.pop(pair)
            assert m['DATES'][day] == w.day
            first, last = m['parts'](w)
            np.testing.assert_allclose(first, baseline, rtol=0, atol=1.e-8)
            np.testing.assert_allclose(last, joint_log, rtol=0, atol=1.e-8)
            changed = replace(w, lag=w.lag[:-1]+(w.lag[-1]+7,))
            np.testing.assert_array_equal(m['parts'](changed)[0], first)
        assert not windows
    print('all primary histories and joint log densities agree within 1e-8')


if __name__ == '__main__':
    parity()
    root = Path(sys.argv[1])
    audits = [verify(root, direction) for direction in (0, 1)]
    compare(root, audits)
