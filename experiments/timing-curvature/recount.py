"""Alternative computation with NumPy. Reads only original data and local cell output."""
import csv
import hashlib
from collections import defaultdict
from datetime import datetime
from decimal import Decimal
from functools import lru_cache
from pathlib import Path
import sys

import numpy as np


@lru_cache(None)
def matrix(m):
    """Work in orthonormal coordinates spanning the second differences."""
    eye = np.eye(m)
    diff = np.diff(eye, n=2, axis=0)
    basis = np.linalg.qr(diff.T)[0]
    # In these coordinates the null is a sum of local covariance matrices.
    effects = np.vstack([eye, np.diff(eye, axis=0)]) @ basis
    local = np.array([np.outer(e, e).ravel() for e in effects]).T
    k = m - 2
    dim = k*(k+1)//2 - np.linalg.matrix_rank(local)
    x = np.arange(m)**2 / 2
    target = np.outer(x @ basis, x @ basis).ravel()
    coef = np.linalg.lstsq(local, target, rcond=None)[0]
    projected = target - local @ coef
    if m < 7:
        assert dim == 0 and np.linalg.norm(projected) < 1e-10
        return
    assert dim == m*(m-1)//2 - (3*m - 2)
    s = projected.reshape(k, k) / (projected @ target)
    min_norm = basis @ s @ basis.T
    np.testing.assert_allclose(np.diag(min_norm), 0, atol=1e-11)
    np.testing.assert_allclose(np.diag(min_norm, 1), 0, atol=1e-11)
    assert abs(x @ min_norm @ x - 1) < 1e-10
    return min_norm, np.outer(diff[0], diff[-1])


def read(path, sha):
    assert hashlib.sha256(Path(path).read_bytes()).hexdigest() == sha
    with open(path, newline="", encoding="utf-8-sig") as fp:
        yield from csv.DictReader(fp)


def groups(pacific, dominica):
    pairs = read(Path(__file__).resolve().parents[2] / 'tools/coda-pairs.csv',
                 '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')
    banned = set()
    for pair in pairs:
        if pair['table'] == 'DominicaCodas':
            banned.update((int(pair['line']), int(pair['other_line'])))
    coarse = {19920624, 19920911, 19920912, 19920914, 19921002, 19921003,
              19921004, 19921022, 19930111, 19930204, 19930226, 19930227,
              19930328, 19930413, 19930415, 19930416, 19930423, 19930424,
              19930426, 19930427, 19930428}
    for name, path, sha in [
        ('S02', pacific, '96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf'),
        ('S01', dominica, '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45')
    ]:
        for idx, r in enumerate(read(path, sha), 2):
            count = int(Decimal(r.get('nClicks') or r.get('nclicks')))
            if count not in (8, 9, 10):
                continue
            if name == 'S01':
                if idx in banned or int(r['codaNUM2018']) in (5734, 6574, 6754):
                    continue
                day = datetime.strptime(r['Date'].replace('-', '/'), '%d/%m/%Y').date()
                if day.isoformat() == '2015-03-02':
                    continue
                group, kind = r['Unit'].strip(), r['CodaType'].strip()
            else:
                try:
                    day = datetime.strptime(r['date'].replace('/', '-'), '%Y-%m-%d').date()
                except ValueError:
                    continue
                if idx == 19264 or int(day.strftime('%Y%m%d')) in coarse:
                    continue
                group, kind = r['grpvar'].strip(), r['coda_type'].strip()
            if {'', 'na', '#n/a', 'nan', 'none'}.intersection((group.lower(), kind.lower())):
                continue
            gaps = [Decimal(r[f'ICI{j}'] or '0') * 1000 for j in range(1, count)]
            if all(z.is_finite() and z >= 1 for z in gaps):
                yield (name, day.isoformat(), group, kind, count), gaps


def verify(pacific, dominica, local):
    for m in range(3, 13):
        matrix(m)
    observed = {}
    with open(local, newline='', encoding='utf-8-sig') as fh:
        for name, panel, day, group, kind, n, size, a, b in csv.reader(fh, delimiter='\t'):
            if panel == 'main':
                key = name, day, group, kind, int(n)
                assert key not in observed
                observed[key] = int(size), float(a), float(b)
    grouped = defaultdict(list)
    for key, gaps in groups(pacific, dominica):
        grouped[key].append(gaps)

    daily = defaultdict(list)
    differences = []
    for key, vectors in grouped.items():
        n = len(vectors)
        if n < 2:
            continue
        stored_n, a, b = observed.pop(key)
        assert stored_n == n
        # All unordered row differences instead of centring columns.
        x = np.array(vectors, dtype=float)
        i, j = np.triu_indices(n, 1)
        z = x[i] - x[j]
        scores = [np.sum((z @ w)*z)/(n*(n-1)) for w in matrix(key[-1]-1)]
        differences.append(max(abs(scores[0]-a), abs(scores[1]-b)))
        daily[key[:2]].append((n-1, scores))
    assert not observed and max(differences) < 1e-7
    print("cells", len(differences), "max absolute error < 1e-7 ms^2")
    for src in ('S02', 'S01'):
        dates = defaultdict(list)
        for (archive, day), rows in daily.items():
            if src == archive:
                w, vals = zip(*rows)
                unit = '2015-03-31' if src == 'S01' and day == '2015-04-01' else day
                dates[unit].append(np.average(vals, weights=w, axis=0))
        means = [np.mean(v, axis=0) for v in dates.values()]
        print(src, len(means), *(f"{v:.6f}" for v in np.mean(means, axis=0)))


if __name__ == "__main__":
    verify(*sys.argv[1:])
