"""Positional CSV extraction, integer comparisons and a separate QR fit."""
from collections import Counter, defaultdict
from contextlib import redirect_stdout
import csv
from datetime import date
from fractions import Fraction
import io
from math import lcm, log
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hidden_beats as main


def stats(a, b, c):
    # Compare distances from a half split by cross multiplication.
    def closer(p, q):
        i, j = p
        k, h = q
        return abs(i-j) * (k+h) < abs(k-h) * (i+j)

    def imbalance(p):
        return abs(log(p[0]) - log(p[1]))

    first, second = (a+b, c), (a, b+c)
    small, large = (second, first) if closer(second, first) else (first, second)
    x, y = (a, b), (b, c)
    if closer(y, x):
        x, y = y, x
    low, high = imbalance(small), imbalance(large)
    outer = imbalance((a, c))
    left = log(a+b) - log(c)
    right = log(b+c) - log(a)
    return [low, high, abs(right)-abs(left), high-low, left, right, outer-low,
            high-outer, (left**2+right**2)/2, imbalance(y)-low, imbalance(x)-low,
            small[0] > small[1], a+b < c or a > b+c, closer(large, x),
            closer(small, (a, c)), closer(small, x), closer(large, y)]


def read(path, index):
    rows, calendar = [], set()
    with path.open(encoding='utf-8-sig', newline='') as f:
        table = csv.reader(f)
        next(table)
        for line, r in enumerate(table, 2):
            try:
                if index:
                    day = date.fromisoformat(r[6])
                    count, fields = int(r[10]), r[12:18]
                else:
                    day = date(*reversed(list(map(int, r[1].replace('-', '/').split('/')))))
                    count, fields = int(r[2]), r[4:10]
                calendar.add(day.isoformat())
                if count < 7:
                    continue
                g = list(map(Fraction, fields))
                if min(g) <= 0:
                    continue
            except (ValueError, ZeroDivisionError):
                continue
            scale = lcm(*(x.denominator for x in g))
            a, b, c, d, e, h = [int(x * scale) for x in g]
            s = a + b + c
            features = [log(v/scale) for v in (a, b, c, s)]
            features.extend(v/s for v in (a, b, c, *sorted((a, b, c))))
            features.extend(1 if t > 0 else -1 if t < 0 else 0 for t in (a-b, b-c, c-a))
            rows.append((day.isoformat(), line, features, stats(a, b, c), stats(d, e, h)))
    n = Counter(r[0] for r in rows)
    return [r for r in rows if n[r[0]] > 1], calendar


def fits(x, t, z):
    # The original units induce a scale-weighted penalty. No penalty on 1.
    sd = x.std(0)
    sd[sd < 1e-12] = 1.
    diag = np.diag(np.r_[0., np.sqrt(10)*sd])
    a = np.c_[np.ones(len(t)), x]
    q, r = np.linalg.qr(np.vstack([a, diag]))
    beta = np.linalg.solve(r, q[:len(t)].T @ t)
    return beta[0]+z @ beta[1:], beta[-1]*sd[-1]


def verify(train, test, j):
    _, _, x, cue, t = map(np.asarray, zip(*train))
    dates, _, z, current, targets = map(np.asarray, zip(*test))
    y = targets[:, j]
    groups = defaultdict(list)
    for i, d in enumerate(dates):
        groups[d].append(i)
    c = current[:, j]
    shifted = c.copy()
    for indices in groups.values():
        n = len(indices)
        for k, i in enumerate(indices):
            shifted[i] = c[indices[(k+n//2) % n]]
    history = fits(x, t[:, j], z)[0]
    full, slope = fits(np.c_[x, cue[:, j]], t[:, j], np.c_[np.vstack([z, z]), np.r_[c, shifted]])
    constant = np.mean(t[:, j]) if j >= 11 else np.median(t[:, j])
    pred = np.c_[history, full[:len(c)], np.full(len(c), constant), c, full[len(c):]]
    errors = ((pred.clip(0, 1)-y[:, None])**2 if j >= 11 else abs(pred-y[:, None]))
    return np.stack([errors[groups[k]].mean(0) for k in sorted(groups)]), slope


def counts(rows, key, j):
    dates, _, _, c, y = map(np.asarray, zip(*rows))
    def support(v):
        return int(v.sum()), sum(len(set(v[dates == day])) > 1 for day in set(dates))
    print('binary', key, len(rows), 'cue', *support(c[:, j]), 'target', *support(y[:, j]))


if __name__ == '__main__':
    archives, reference = [], []
    for i, path in enumerate(map(Path, sys.argv[1:])):
        d, ids, hx, hc, hy, days = main.load(path, i)
        rows, calendar = read(path, i)
        assert calendar == days
        original = [(day.date().isoformat(), *fields)
                    for day, *fields in zip(d, ids, hx, hc, hy)]
        assert [r[:2] for r in rows] == [r[:2] for r in original]
        for col in (2, 3, 4):
            np.testing.assert_allclose([r[col] for r in original], [r[col] for r in rows],
                                       atol=1e-10, rtol=0)
        reference.append(original)
        archives.append((rows, calendar))
        for j in range(11, 17):
            counts(rows, main.KEYS[j], j)
    differences, total = [], 0
    for i, label in enumerate(('S02', 'S01')):
        train, exclude = archives[i]
        test = [r for r in archives[1-i][0] if r[0] not in exclude]
        removed = Counter(r[0] for r in archives[1-i][0] if r[0] in exclude)
        print('excluded test cases', label, removed)
        a = [(f'S0{i+1}-'+d, *v) for d, *v in reference[i]]
        b = [(label+'-'+d, *v) for d, *v in reference[1-i] if d not in exclude]
        mask = np.arange(len(a)+len(b)) < len(a)
        for j, key in enumerate(main.KEYS):
            expected, beta = verify(train, test, j)
            with redirect_stdout(io.StringIO()):
                daily, coef, verdict = main.evaluate(a+b, label, key, j, mask)
            np.testing.assert_allclose(expected, daily, atol=1e-9, rtol=0)
            assert abs(beta-coef) < 1e-9
            differences.append(np.max(abs(expected-daily)))
            total += len(test)
            if j >= 11 and removed:
                counts(test, key, j)
        print('checked', label, len(test), 'calls')
    print('comparisons', total, 'maximum absolute daily loss discrepancy', max(differences))
