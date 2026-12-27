"""Empirical donor expectations conditional on the observed Pacific prefix."""
from collections import defaultdict
from decimal import Decimal as D
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import csv

HERE = Path(__file__).resolve().parent
TOL = D('.75')


def passes():
    path = HERE/'distil-echoes/pacific_calls.csv'
    assert sha256(path.read_bytes()).hexdigest() == '358acdbbbbc770c446aaf3022154d958dcfecf1871a34082934a74e55448c2a8'
    recordings = defaultdict(list)
    calls = {}
    with path.open(newline='') as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            key = row['deployment'], row['file']
            calls[i] = key, tuple(map(D, row['gaps'].split()))
            recordings[key].append((D(row['start']), i))
    for file, starts in recordings.items():
        for (t, a), (u, b) in combinations(sorted(starts), 2):
            if u-t < D('.5'):
                band = 'near'
            elif 1 <= u-t < 3:
                band = 'control'
            else:
                continue
            x, y = calls[a][1], calls[b][1]
            if min(len(x), len(y)) < 3:
                continue
            # Subtract the common first lag from each signed lag.
            third = sum(y[:2])-sum(x[:2])
            lags = sorted([D(0), y[0]-x[0], third])
            if max(abs(z-lags[1]) for z in lags) > TOL:
                continue
            target = x[2]+lags[1]-third
            for method in ('bins', 'count'):
                def prefix(g):
                    return tuple(v//10 for v in g[:2])
                donors = {i: abs(g[2]-target) <= TOL for i, (k, g) in calls.items()
                          if k != file and k[0] == file[0] and len(g) == len(y)
                          and (method == 'count' or prefix(g) == prefix(y))}
                yield method, band, (file, a, b, int(abs(y[2]-target) <= TOL), donors)


def score(rows, method, band, group):
    valid = [r for r in rows if r[4]]
    files = {r[0] for r in valid}
    ids = {i for r in valid for i in r[1:3]}
    def expected(r):
        return Fraction(sum(r[4].values()), len(r[4]))
    exp = sum(map(expected, valid))
    found = sum(r[3] for r in valid)
    omitted = [sum(r[3]-expected(r) for r in valid if r[0] != f) for f in files]
    return dict(method=method, band=band, deployment=group, measurable=len(rows), supported=len(valid),
                deployments=len({f[0] for f in files}), files=len(files), calls=len(ids),
                later=len({r[2] for r in valid}), donors=len({i for r in valid for i in r[4]}),
                opportunities=sum(len(r[4]) for r in valid),
                observed=found if valid else '', expected=f'{float(exp):.6f}' if valid else '',
                omit_min_excess=f'{float(min(omitted)):.6f}' if len(files)>1 else '',
                omit_max_excess=f'{float(max(omitted)):.6f}' if len(files)>1 else '')


def audit():
    pairs = list(passes())
    for method in ('bins', 'count'):
        for band in ('near', 'control'):
            rows = [r for m, b, r in pairs if m == method and b == band]
            yield score(rows, method, band, 'all')
            for dep in sorted({r[0][0] for r in rows}):
                yield score([r for r in rows if r[0][0] == dep], method, band, dep)


if __name__ == '__main__':
    result = list(audit())
    with (HERE/'id-echonull.csv').open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=result[0], lineterminator='\n')
        w.writeheader()
        w.writerows(result)
