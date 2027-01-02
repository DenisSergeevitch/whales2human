"""Cross-covariance determinants for two gap pairs with disjoint click sets."""
from collections import Counter, defaultdict
import csv
from datetime import date
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
from statistics import fmean, median
import sys

import numpy as np

SHA = '96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf'
SCALE = 10**6  # nanoseconds in one millisecond


def read(path):
    buf = Path(path).read_bytes()
    if sha256(buf).hexdigest() != SHA:
        raise ValueError('Expected S02 v2')
    records, counts = [], Counter()
    for line, r in enumerate(csv.DictReader(buf.decode('utf-8-sig').splitlines()), 2):
        n = int(r['nclicks'])
        day, group, kind = r['date'], r['grpvar'], r['coda_type']
        if not 6 <= n <= 10:
            counts['other length'] += 1
            continue
        if len(day) != 10 or date.fromisoformat(day).year != int(r['year']):
            counts['partial or conflicting date'] += 1
            continue
        if {group, kind} & {'', '#N/A'}:
            counts['unknown group or type'] += 1
            continue
        gaps = [1000*Decimal(r[f'ICI{i}'] or '0') for i in range(1, n)]
        if min(gaps) < 15:
            counts['short gap'] += 1
            continue
        if ('1992-06-01' <= day <= '1993-04-30'
                and all(abs(x-5*round(x/5)) < Decimal('.051') for x in gaps)):
            counts['coarse'] += 1
            continue
        assert all(g*SCALE == int(g*SCALE) for g in gaps)
        records.append(((day, group, kind, n), line, tuple(int(v*SCALE) for v in gaps[:2]+gaps[-2:])))
    print('Input', len(records), 'sequential exclusions', dict(counts))
    return records


def area(a, b, c, i):
    # Twice the signed area with columns i and i+1.
    return ((b[i]-a[i])*(c[i+1]-a[i+1])-(c[i]-a[i])*(b[i+1]-a[i+1]))


def triangles(x):
    return sum(area(a, b, c, 0)*area(a, b, c, 2) for a, b, c in combinations(x, 3))


def integer_check(x):
    # Cauchy-Binet: sum of products of signed double areas, without
    # enumerating all triples when the cell is large.
    n = len(x)
    a, b, c, d = zip(*x)

    def dot(u, v):
        return sum(i*j for i, j in zip(u, v))

    ac, bd, ad, bc = dot(a, c), dot(b, d), dot(a, d), dot(b, c)
    value = (n*(ac*bd-ad*bc) - sum(c)*(sum(a)*bd-sum(b)*ad)
             + sum(d)*(sum(a)*bc-sum(b)*ac))
    if n <= 24:
        assert triangles(x) == value
    else:
        integer_check(x[:12])
    return float(Fraction(value, n*(n-1)*(n-2)*SCALE**4))


def determinant(z):
    return z[..., 0, 0]*z[..., 1, 1] - z[..., 1, 0]*z[..., 0, 1]


def score(x):
    n = len(x)
    z = np.array(x, dtype=float)/SCALE
    z -= z.mean(axis=0)
    terms = z[:, :2, None]*z[:, None, 2:]
    scatter = terms.sum(axis=0)
    s = determinant(scatter)/((n-1)*(n-2))
    exact = integer_check(x)
    assert abs(s-exact) < 1e-6 + 1e-9*abs(exact)
    # Centered scatter update when one row is removed.
    omitted = determinant(scatter-n/(n-1)*terms)/((n-2)*(n-3))
    for i in {int(omitted.argmin()), int(omitted.argmax())}:
        other = integer_check(x[:i]+x[i+1:])
        assert abs(omitted[i]-other) < 1e-6 + 1e-9*abs(other)
    return exact, float(min(omitted)-exact), float(max(omitted)-exact), int(omitted.argmin()), int(omitted.argmax())


def panel(records, pool):
    print('TYPE POOLED' if pool else 'WITHIN TYPE')
    cells = defaultdict(list)
    for (day, group, kind, n), line, row in records:
        cells[day, group, '*' if pool else kind, n].append((line, row))
    dates = defaultdict(list)
    for key, rows in sorted(cells.items()):
        if len(rows) >= 10:
            lines, values = zip(*rows)
            total, low, high, a, b = score(values)
            dates[key[0]].append((len(rows), total, low, high, lines[a], lines[b]))
    nc = sum(map(len, dates.values()))
    nt = sum(v[0] for row in dates.values() for v in row)
    print('dates, cells, calls, cells and calls below floor',
          len(dates), nc, nt, len(cells)-nc, len(records)-nt)
    if len(dates) < 2:
        print('insufficient dates')
        return
    avg, change = {}, []
    print('Date mean, individual cells as calls:score, ms^4')
    for day, row in dates.items():
        avg[day] = fmean(v[1] for v in row)
        for _, _, a, b, i, j in row:
            change.extend([(a/len(row)/len(dates), i, day), (b/len(row)/len(dates), j, day)])
        print(day, f'{avg[day]:+.5f}', *(f'{n}:{s:+.5f}' for n, s, *_ in row))
    x = np.array(list(avg.values()))
    mean = x.mean()
    rng = np.random.Generator(np.random.PCG64(3523))
    lo, hi = np.quantile(rng.choice(x, (10000, len(x))).mean(axis=1), [.025, .975])
    large = max(avg, key=lambda d:abs(avg[d]))
    print('Mean, median, positive dates, bootstrap 95%',
          f'{mean:+.6f} {median(x):+.6f} {sum(x>0)} [{lo:+.6f}, {hi:+.6f}]')
    print('Largest absolute day', large, f'{avg[large]:+.6f}',
          'drop', f'{fmean(v for d, v in avg.items() if d != large):+.6f}')
    for value, line, d in (min(change), max(change)):
        print('Delete one call, extreme', f'{mean+value:+.6f}', d, 'line', line)
    passes = len(x) >= 10 and lo > 0 and median(x) > 0
    for key in (10, 4):
        labels = sorted({d[:key] for d in avg})
        if len(labels) < 2:
            print('no omission possible')
            passes = False
            continue
        other = {t: fmean(v for d, v in avg.items() if d[:key] != t) for t in labels}
        print('Drop any', 'date' if key == 10 else 'year',
              f'{min(other.values()):+.6f} {max(other.values()):+.6f}',
              'minimum omits', min(other, key=other.get))
        passes &= min(other.values()) > 0
    print('Decision', 'candidate' if passes else 'opposite' if hi < 0 else 'unresolved')


def synthetic():
    for flag in [0, 1, -1]:
        rows = []
        for u, v in product([-1, 0, 1], repeat=2):
            t = flag*v if flag else 0
            # Flag -1 reverses the placement of the later pair only.
            indices = [0, 1, 3, 4] if flag >= 0 else [0, 1, 4, 3]
            rows.append(tuple((100+u+j*t)*SCALE for j in indices))
        assert np.sign(score(rows)[0]) == flag


if __name__ == '__main__':
    synthetic()
    data = read(sys.argv[1])
    for pooled in [False, True]:
        panel(data, pooled)
