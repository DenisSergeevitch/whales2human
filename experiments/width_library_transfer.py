"""T-743. Apply the frozen historical library to two other releases."""
import argparse
from collections import Counter
import csv
from datetime import date, datetime
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from runpy import run_path

import numpy as np
from scipy.spatial import cKDTree

FILES = {
    'S02': ('pacific_coda_data.csv', '96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf'),
    'S03': ('codasp.galapagos.20260423.csv', '7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d'),
}
NAMES = ['shape24', 'fixed', 'shape12', 'shape48', 'tempo24', 'shuffled']


def external(root, name):
    file, pin = FILES[name]
    path = root/name/file
    if sha256(path.read_bytes()).hexdigest() != pin:
        raise ValueError(file)
    counts, seen, valid = Counter(), set(), []
    with path.open(encoding='utf-8-sig', newline='') as f:
        for i, r in enumerate(csv.DictReader(f), 1):
            counts['rows'] += 1
            if name == 'S02':
                if len(r['date']) != 10 or r['date'][:4] != r['year'] or int(r['year']) >= 2023:
                    counts['excluded date'] += 1
                    continue
                d = date.fromisoformat(r['date'])
                key = d, r['grpvar'], r['coda_number']
                five = int(r['nclicks']) >= 5
            else:
                d = datetime.strptime(r['date'], '%Y%m%d').date()
                if d.year != 2023:
                    counts['excluded date'] += 1
                    continue
                key = d, r['codanum']
                five = True
            if key in seen:
                raise ValueError('duplicate row', i)
            seen.add(key)
            g = [Decimal(r[f'ICI{j}'] or 0) for j in range(1, 5)]
            if not five or not all(v.is_finite() and v >= Decimal('.010') for v in g):
                counts['unavailable or short'] += 1
                continue
            valid.append((d.isoformat(), i, g))
    print(name, dict(counts), 'eligible', len(valid), 'dates', len({r[0] for r in valid}))
    return valid


def opening(records):
    return np.log(np.array([g[:3] for _, _, g in records], float))


def summarize(label, day, err, radii, keep, detail):
    scores, coverage = [], []
    for t in np.unique(day[keep]):
        take = (day == t) & keep
        d = err[take]
        w = radii[:, take]
        loss = lambda r: 2*r + 10*np.maximum(d-r, 0)
        scores.append(np.r_[loss(w).mean(1), loss(w[0, :, None]).mean()])
        coverage.append((d <= w).mean(1))
        if detail:
            print(label, 'day', t, len(d), 'scores', *np.round(scores[-1], 7),
                  'coverage', *np.round(coverage[-1], 6))
    if not scores:
        print(label, 'no rows')
        return
    scores = np.array(scores)
    print(label, 'N, days', keep.sum(), len(scores), 'means', *scores.mean(0))
    print(label, 'coverage', *np.mean(coverage, 0))
    print(label, 'pooled', *(err[keep] <= radii[:, keep]).mean(1))
    print(label, 'misses', *(err[keep] > radii[:, keep]).sum(1))
    if len(scores) == 1:
        return
    draw = np.random.default_rng(743).integers(len(scores), size=(10000, len(scores)))
    for a, b in [(1, 0), (5, 0), (4, 0), (1, 2), (1, 3)]:
        gain = scores[:, a]-scores[:, b]
        omit = (gain.sum()-gain)/(len(gain)-1)
        ci = np.quantile(np.mean(gain[draw], axis=1), [.025, .975])
        print(label, NAMES[a], 'minus', NAMES[b], 'mean wins omissions CI',
              gain.mean(), sum(gain > 0), omit.min(), omit.max(), *ci)


def run(history, other, detail, original):
    code = run_path(str(original))
    old = [(r['Date'], i, g) for i, r in code['read'](history, code['HISTORY'])
           if (g := code['gaps'](r, 5))]
    assert len(old) == 7766
    x = opening(old)
    dates = np.array([row[0] for row in old])
    held = []
    for t in np.unique(dates):
        held.extend(cKDTree(x[dates != t]).query(x[dates == t])[0])
    maximum = np.quantile(held, .95)
    fixed = code['pooled'](old)
    print('historical cutoff, fixed full width', maximum, 2*fixed)
    print('columns', *NAMES)
    for name in FILES:
        cases = external(other, name)
        distance = cKDTree(x).query(opening(cases))[0]
        valid = distance <= maximum
        print(name, 'out of range', sum(~valid), 'of', len(valid))
        sample = code['neighbors'](old, cases, 24)
        center = np.median(sample, axis=1)
        widths = np.array([code['radius'](sample), np.full(len(center), fixed)] +
                          [code['radius'](code['neighbors'](old, cases, n, tempo))
                           for n, tempo in [(12, False), (48, False), (24, True)]])
        y = np.log(np.asarray([row[2][3] for row in cases], float))
        residual = abs(y-center)
        day = np.array([t for t, _, _ in cases])
        summarize(name, day, residual, widths, np.ones(len(cases), bool), detail)
        summarize(name+' in-range', day, residual, widths, valid, False)
        if detail:
            for label, w in zip(NAMES, widths):
                for i in np.flatnonzero(residual > w):
                    print(name, label, 'miss, data row, actual lo hi s', cases[i][1],
                          *np.exp([y[i], center[i]-w[i], center[i]+w[i]]))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('history', type=Path)
    parser.add_argument('other', type=Path)
    parser.add_argument('--details', action='store_true')
    args = parser.parse_args()
    run(args.history, args.other, args.details, Path(__file__).with_name('width-library.py'))
