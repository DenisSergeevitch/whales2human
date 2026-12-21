"""Independent reconstruction of every primary pair from source and --details output."""
import csv
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from math import log
from pathlib import Path
from statistics import mean
import sys

import numpy as np
from scipy.spatial import KDTree


def source_events(root, tag):
    pins = Path(__file__).with_name('inputs.sha256').read_text().splitlines()
    (pin, name), = [s.split() for s in pins if f'  {tag}/' in s and 'dialogues' not in s]
    path = root / name
    if sha256(path.read_bytes()).hexdigest() != pin:
        raise ValueError(name)
    with path.open(encoding='utf-8-sig', newline='') as f:
        rows = csv.reader(f)
        header = next(rows)
        start = header.index('ICI1')
        for i, row in enumerate(rows, 2):
            if tag == 'S01':
                if int(row[1][-4:]) not in range(2005, 2013):
                    continue
                n, day = int(row[2]), row[1]
            elif tag == 'S02':
                day = row[6]
                if len(day) == 4 or day[:4] != row[5]:
                    continue
                n = int(row[10])
            elif tag == 'S03':
                s = row[header.index('date')]
                day, n = f'{s[:4]}-{s[4:6]}-{s[6:]}', 8
            else:
                day, n = '2023-07-08', 8
            g = [round(Fraction(s or 0) * 10**9) for s in row[start:start + min(n - 1, 7)]]
            g.extend([0] * (7 - len(g)))
            for q, k in [(13, 2), (13, 3), (13, 4), (13, 5), (14, 4), (15, 3), (16, 3)]:
                if any(v < 15_000_000 for v in g[:k]):
                    continue
                if q == 15:
                    ratio = Fraction(max(g[:2]), min(g[:2]))
                    err = abs(Fraction(2 * g[2], g[0] + g[1]) - 1)
                    if ratio > Fraction(6, 5) or not Fraction(1, 20) <= err <= Fraction(2, 5):
                        continue
                end = k + 1 + int(q == 16)
                target = g[k:end]
                y = None
                if all(t > 0 for t in target):
                    if q == 13:
                        y = float(Fraction(g[k], g[k - 1]) >= Fraction(7, 5))
                    if q == 14:
                        y = log(g[4] / g[3])
                    if q == 15:
                        y = g[3] / 10**6
                    if q == 16:
                        y = float(Fraction(max(target), min(target)) >= Fraction(13, 10))
                yield q, (i, day, k + 1), g[:k], y, int(g[end] > 0)


def solve(train, test, q):
    """Spatial tree search in place of the replay's dense distance matrix."""
    x = np.array([g if q != 13 else g[-2:] for g, _ in train]) / 10**9
    y = np.array([v for _, v in train])
    z = np.array([g if q != 13 else g[-2:] for g in test]) / 10**9

    def pool(a, b, v=y):
        tree = KDTree(a)
        radii = tree.query(b, k=32)[0][:, -1]
        # Collect close points, then compare distances including exact ties.
        sets = tree.query_ball_point(b, radii + 1e-12)
        result = []
        for p, idx in zip(b, sets):
            d = np.sqrt(np.sum((a[idx] - p) ** 2, axis=1))
            chosen = v[idx][d <= np.sort(d)[31]]
            result.append(np.median(chosen) if q == 14 else np.mean(chosen))
        return np.array(result)

    if q == 13:
        prev = pool(np.log(x), np.log(z))
        pred = np.empty(len(z))
        for k in range(2, 6):
            it = np.array([len(g) == k for g, _ in train])
            ix = np.array([len(g) == k for g in test])
            pred[ix] = pool(np.log(x[it]), np.log(z[ix]), y[it])
        return pred, prev
    if q == 14:
        pred = pool(np.log(x), np.log(z))
        z[:, [0, 1]] = z[:, [1, 0]]
        return pred, (pred + pool(np.log(x), np.log(z))) * .5
    if q == 15:
        base = 500 * (z[:, 0] + z[:, 1])
        return 1.25 * base - 250 * z[:, 2], base
    return pool(np.log(x[:, :2] / x[:, 2:]), np.log(z[:, :2] / z[:, 2:])), pool(np.log(x), np.log(z))


def repeated_rows(root):
    """Post hoc sensitivity on S02. Exact matches may reflect rounding."""
    with (root / 'S02' / 'pacific_coda_data.csv').open(encoding='utf-8-sig', newline='') as f:
        signatures = {}
        for i, row in enumerate(csv.DictReader(f), 2):
            day = row['date']
            if len(day) == 10 and day[:4] == row['year']:
                intervals = [Fraction(v) for k, v in row.items() if k.startswith('ICI') and v]
                signatures[i] = day, tuple(v for v in intervals if v > 0)
    counts = Counter(signatures.values())
    return {i for i, key in signatures.items() if counts[key] > 1}


def aggregate(keys, errors, excluded=()):
    per_day = defaultdict(lambda: defaultdict(list))
    for (i, day, _), pair in zip(keys, errors):
        if i not in excluded:
            per_day[day][i].append(pair[1] - pair[0])
    per_year = defaultdict(list)
    dates = []
    for day, calls in per_day.items():
        dates.append(mean(map(mean, calls.values())))
        per_year[day[:4]].append(dates[-1])
    gains = list(map(mean, per_year.values()))
    return (sum(map(len, per_day.values())), len(dates), len(gains), f'{mean(gains):.9f}',
            'dates W/T/L', sum(d > 1e-12 for d in dates),
            sum(abs(d) <= 1e-12 for d in dates), sum(d < -1e-12 for d in dates))


def check(root, details):
    train, records = defaultdict(list), defaultdict(dict)
    for q, _, prefix, y, _ in source_events(root, 'S01'):
        if y is not None:
            train[q].append((prefix, y))
    with details.open() as f:
        for line in f:
            if line.startswith(('case ', 'unscored ')):
                kind, tag, q, row, day, click, *values = line.split()
                key = int(row), day, int(click)
                bucket = records[tag, int(q)]
                assert key not in bucket
                bucket[key] = list(map(float, values))
    for source in ('S02', 'S03', 'S05'):
        examples = defaultdict(list)
        for q, key, g, y, inside in source_events(root, source):
            log_entry = records[source, q].pop(key)
            if y is None:
                assert not log_entry
                continue
            assert log_entry[-1] == inside and abs(y - log_entry[0]) < 1e-8
            examples[q].append((key, g, y, log_entry[1:3]))
        if source == 'S02':
            repeated = repeated_rows(root)
            print('Same-date repeated rows', len(repeated))
            all_rows = [{key[0] for key, *_ in cases} for cases in examples.values()]
            print('Union', len(set.union(*all_rows)), 'intersection', len(set.intersection(*all_rows)))
        for q, cases in sorted(examples.items()):
            keys, g, y, expected = zip(*cases)
            forecasts = np.column_stack(solve(train[q], g, q))
            np.testing.assert_allclose(forecasts, expected, rtol=0, atol=1e-8)
            errors = abs(forecasts - np.array(y)[:, None]) ** (2 if q in (13, 16) else 1)
            print(source, q, len(train[q]), len(cases), *aggregate(keys, errors))
            if source == 'S02':
                print('post hoc unique', q, *aggregate(keys, errors, repeated))
    assert not any(records.values())


if __name__ == '__main__':
    check(Path(sys.argv[1]), Path(sys.argv[2]))
