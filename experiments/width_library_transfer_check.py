"""Recreate all external score means and day coverage without importing T-743."""
from collections import defaultdict
from csv import DictReader
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
from scipy.spatial.distance import cdist


def extract(path, pin, table):
    if sha256(path.read_bytes()).hexdigest() != pin:
        raise ValueError(path)
    keys = set()
    with path.open(encoding='utf-8-sig') as file:
        for r in DictReader(file):
            if table == 1:
                date = r['Date']
                if int(r['nClicks']) < 5:
                    continue
            elif table == 2:
                date = r['date']
                if len(date) != 10 or date.split('-')[0] != r['year'] or int(r['year']) > 2022:
                    continue
                datetime.strptime(date, '%Y-%m-%d')
                key = date, r['grpvar'], r['coda_number']
                assert key not in keys
                keys.add(key)
                if int(r['nclicks']) < 5:
                    continue
            else:
                date = r['date']
                if datetime.strptime(date, '%Y%m%d').year != 2023:
                    continue
                key = date, r['codanum']
                assert key not in keys
                keys.add(key)
            g = [Fraction(r[f'ICI{j}'] or '0') for j in (1, 2, 3, 4)]
            if all(x >= Fraction(1, 100) for x in g):
                yield date, [*g, sum(g[:3])]


def quantile(v, p):
    x = np.sort(v)
    i, f = divmod(p*(len(v)-1), 1)
    j = int(i)
    return (1-f)*x[j]+f*x[j+1]


def check(d, w):
    dates, sample = zip(*extract(d/'S01/DominicaCodas.csv',
        '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45', 1))
    X = np.log(np.array(sample, float))
    time = np.array(dates)
    stored, errors = [], []
    for i in range(0, len(time), 100):
        dist = cdist(X[i:i+100, :3], X[:, :3], 'sqeuclidean')
        dist[time[i:i+100, None] == time] = np.inf
        stored.extend(np.sqrt(dist.min(1)))
        med = np.median(X[np.argsort(dist, axis=1, kind='stable')[:, :24], 3], axis=1)
        errors.extend(abs(X[i:i+100, 3] - med))
    maximum = quantile(stored, .95)
    fixed = 2*quantile(errors, .8)
    print('historical rows, distance cutoff, full width', len(X), maximum, fixed)
    assert len(X) == 7766
    np.testing.assert_allclose([maximum, fixed], [.087704225426531, .259667183558654], atol=1e-12)

    def report(cases, title, n, days, expect):
        by_date = defaultdict(list)
        for day, data in cases:
            by_date[day].append(data)
        assert len(cases) == n and len(by_date) == days
        summaries = []
        for group in by_date.values():
            v = np.asarray(group)
            e = v[:, :1]
            widths = v[:, 1:]
            def loss(a):
                return a+10*np.maximum(0, np.maximum(e-a/2, -e-a/2))
            shifts = [loss(np.roll(widths[:, :1], j, axis=0)).mean() for j in range(len(v))]
            summaries.append([*loss(widths).mean(axis=0), np.mean(shifts),
                              np.mean(abs(e) <= widths[:, :1]/2)])
        means = np.mean(summaries, axis=0)
        print(title, n, days, 'scores and coverage', *means)
        np.testing.assert_allclose(means, expect, atol=1e-8, rtol=0)

    for source, filename, digest, full, narrow in [
        (2, 'S02/pacific_coda_data.csv', '96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf',
         (16612, 233, [2.179956617, 2.424127549, 2.212903611, 2.175127506, 2.181517332, 2.237392768, .499907852]),
         (11913, 228, [1.833396076, 1.944684556, 1.881621267, 1.814757426, 1.790337854, 1.868344688, .541286971])),
        (3, 'S03/codasp.galapagos.20260423.csv', '7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d',
         (385, 23, [4.203561860, 5.028824345, 4.222706492, 4.243522318, 4.490760515, 4.284192759, .256072611]),
         (100, 16, [3.240823163, 3.653740694, 3.243099407, 3.243030000, 3.322628851, 3.321312851, .459812063])),
    ]:
        all_cases, close = [], []
        for day, g in extract(w/filename, digest, source):
            z = np.log(np.array(g, float))
            dist = cdist(X[:, :3], z[None, :3], 'sqeuclidean').ravel()
            y = X[np.argsort(dist, kind='stable')[:48], 3]
            t = X[np.argsort(abs(X[:, 4]-z[4]), kind='stable')[:24], 3]
            def width(a):
                return quantile(a, .9) - quantile(a, .1)
            result = [z[3]-quantile(y[:24], .5), width(y[:24]), fixed, width(y[:12]), width(y), width(t)]
            all_cases.append((day, result))
            if np.sqrt(min(dist)) <= maximum:
                close.append((day, result))
        report(all_cases, filename, *full)
        report(close, 'in range', *narrow)


if __name__ == '__main__':
    check(*map(Path, sys.argv[1:]))
