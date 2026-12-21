"""Q13–Q16. Predict spacing inside a marked coda from prefixes alone."""
import argparse
import csv
from collections import Counter
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from hashlib import sha256
from pathlib import Path

import numpy as np
from scipy.spatial.distance import cdist


FILES = {
    'S01': ('DominicaCodas.csv', '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'),
    'S02': ('pacific_coda_data.csv', '96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf'),
    'S03': ('codasp.galapagos.20260423.csv', '7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d'),
    'S05': ('Haifa_annotations.csv', 'a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7'),
}
NAMES = {
    13: 'position pooled rateByPosition',
    14: 'ordered swapAverage local repeat',
    15: 'correction return drift repeat local',
    16: 'shape absolute lastRatio rate speedSeparated',
}
POSITIONS = {13: (2, 3, 4, 5), 14: (4,), 15: (3,), 16: (3,)}
NEIGHBORS = 32


@dataclass(frozen=True)
class Call:
    row: int
    day: str
    location: str
    gaps: tuple  # nanoseconds, padded with 0, only the first seven needed


def read(folder, source):
    filename, pin = FILES[source]
    path = folder / source / filename
    if sha256(path.read_bytes()).hexdigest() != pin:
        raise ValueError(f'Check source version of {filename}')
    keys, calls = set(), []
    counts = Counter()
    with path.open(encoding='utf-8-sig', newline='') as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            counts['rows'] += 1
            if source == 'S01':
                day = datetime.strptime(r['Date'].replace('/', '-'), '%d-%m-%Y').date()
                if not 2005 <= day.year <= 2012:
                    counts['outsideYears'] += 1
                    continue
                key = r['codaNUM2018']
            elif source == 'S02':
                if len(r['date']) != 10 or r['date'][:4] != r['year']:
                    counts['badDate'] += 1
                    continue
                day = date.fromisoformat(r['date'])
                key = day, r['grpvar'], r['coda_number']
            elif source == 'S03':
                day = datetime.strptime(r['date'], '%Y%m%d').date()
                key = day, r['codanum']
            else:
                day = date(2023, 7, 8)
                key = r['Recording'], r['SegmentWhale'], r['TfS']
            if key in keys:
                raise ValueError(f'Duplicate key in {filename} row {i}')
            keys.add(key)
            n = int(r.get('nClicks', r.get('nclicks', 8)))
            gaps = tuple(round(Decimal(r[f'ICI{j}'] or 0) * 10**9) if j < n else 0
                         for j in range(1, 8))
            calls.append(Call(i, day.isoformat(), r.get('loc', source), gaps))
    print(source, dict(counts), 'kept', len(calls), 'dates', len({c.day for c in calls}))
    return calls


def eligible(q, g):
    if min(g) < 15_000_000:
        return False
    if q != 15:
        return True
    a, b, c = g
    total = a + b
    return (5 * max(a, b) <= 6 * min(a, b) and 3 * total <= 10 * c <= 7 * total
            and 20 * abs(2 * c - total) >= total)


def issue(calls, q):
    # Keep every valid prefix. Eligibility cannot see if the coda continues.
    return [(c, c.gaps[:k]) for k in POSITIONS[q] for c in calls if eligible(q, c.gaps[:k])]


def labels(events, q):
    y, interior = [], []
    for c, prefix in events:
        k = len(prefix)
        target = c.gaps[k:k + (2 if q == 16 else 1)]
        interior.append(c.gaps[k + len(target)] > 0)
        if min(target) <= 0:
            y.append(np.nan)
        elif q == 13:
            y.append(5 * target[0] >= 7 * prefix[-1])
        elif q == 14:
            y.append(np.log(target[0] / prefix[-1]))
        elif q == 15:
            y.append(target[0] / 1e6)
        else:
            y.append(10 * max(target) >= 13 * min(target))
    return np.array(y, float), np.array(interior)


def train(calls, q):
    events = issue(calls, q)
    y, _ = labels(events, q)
    prefixes = [p for (_, p), value in zip(events, y) if np.isfinite(value)]
    print(f'Q{q} S01 issued={len(events)} scored={len(prefixes)} '
          f'dates={len({c.day for (c, _), v in zip(events, y) if np.isfinite(v)})} '
          f'byPosition={dict(Counter(map(len, prefixes)))}')
    return prefixes, y[np.isfinite(y)]


def nearest(x, y, z, *, median=False, speeds=None):
    """All ties at neighbour 32, including exact duplicates. Bounded memory."""
    out = np.full(len(z), np.nan)
    if len(x) < NEIGHBORS:
        return out
    for start in range(0, len(z), 128):
        d = cdist(z[start:start + 128], x)
        if speeds is not None:
            train_log, test_log = speeds
            separation = np.abs(test_log[start:start + len(d), None] - train_log)
            d[separation < np.log(1.25) - 1e-14] = np.inf
        cutoff = np.partition(d, NEIGHBORS - 1)[:, NEIGHBORS - 1]
        for j in np.flatnonzero(np.isfinite(cutoff)):
            values = y[d[j] <= cutoff[j]]
            out[start + j] = np.median(values) if median else values.mean()
    return out


def forecast(q, fit, queries):
    """Only training data and the observed gaps enter a prediction."""
    prefixes, y = fit
    if q == 13:
        x, z = [np.log(np.array([p[-2:] for p in seq]) / 1e9) for seq in (prefixes, queries)]
        kt, kq = [np.array(list(map(len, seq))) for seq in (prefixes, queries)]
        result, rates = np.full(len(z), np.nan), np.full(len(z), np.nan)
        for k in POSITIONS[q]:
            sub, wanted = kt == k, kq == k
            if sub.sum() >= NEIGHBORS:
                result[wanted] = nearest(x[sub], y[sub], z[wanted])
                rates[wanted] = y[sub].mean()
        return np.column_stack([result, nearest(x, y, z), rates])
    a, b = np.array(prefixes) / 1e9, np.array(queries) / 1e9
    x, z = np.log(a), np.log(b)
    if q == 14:
        ordered = nearest(x, y, z, median=True)
        swapped = nearest(x, y, z[:, [1, 0, 2, 3]], median=True)
        local = nearest(x[:, -2:], y, z[:, -2:], median=True)
        return np.column_stack([ordered, (ordered + swapped) / 2, local, np.zeros(len(b))])
    if q == 15:
        m, g = b[:, :2].mean(axis=1), b[:, 2]
        shift = (g - m) / 4
        change = np.log(y / (1000 * a[:, 2]))
        local = nearest(x[:, -2:], change, z[:, -2:], median=True)
        return np.column_stack([m - shift, m, m + shift, g, g * np.exp(local)]) * 1000
    u, v = [np.log(arr[:, :2] / arr[:, 2:]) for arr in (a, b)]
    separated = nearest(u, y, v, speeds=(x.mean(axis=1), z.mean(axis=1)))
    return np.column_stack([nearest(u, y, v), nearest(x, y, z),
                            nearest(u[:, 1:], y, v[:, 1:]), np.full(len(b), y.mean()),
                            separated])


def grouped(keys, matrix):
    """Mean vectors for each unique key."""
    groups, idx, n = np.unique(keys, return_inverse=True, return_counts=True)
    total = np.zeros((len(n), matrix.shape[1]))
    np.add.at(total, idx, matrix)
    return groups, total / n[:, None]


def summarize(rows, days, loss):
    # Row and day arguments refer to the same windows.
    ids, per_call = grouped(rows, loss)
    dates = days[np.unique(rows, return_index=True)[1]]
    labels, per_day = grouped(dates, per_call)
    years, per_year = grouped([day[:4] for day in labels], per_day)
    return ids, labels, per_day, years, per_year


def gain(x):
    return x[..., 1] - x[..., 0]


def uncertainty(q, diffs):
    rng = np.random.default_rng(20261220 + q)
    draws = rng.choice(diffs, (10_000, len(diffs))).mean(axis=1)
    sham = (rng.choice([-1, 1], (19_999, len(diffs))) * diffs).mean(axis=1)
    interval = np.quantile(draws, [.025, .975])
    upper = (1 + np.sum(sham >= diffs.mean() - 1e-14)) / 20_000
    return interval, upper


def fmt(values):
    return ' '.join(f'{v:.9f}' for v in values)


def evaluate(q, source, calls, fit, details):
    events = issue(calls, q)
    pred = forecast(q, fit, [p for c, p in events])
    y, inside = labels(events, q)
    cutoff = 4 if q == 16 else pred.shape[1]
    issued = np.isfinite(pred[:, :cutoff]).all(axis=1)
    keep = issued & np.isfinite(y)
    source_prefixes = set(fit[0])
    overlap = sum(p in source_prefixes for (c, p), select in zip(events, keep) if select)
    print(f'Q{q} {source}', NAMES[q])
    print('slots', len(calls) * len(POSITIONS[q]), 'valid', len(events), 'issued', issued.sum(),
          'unscored', (issued & ~keep).sum(), 'windows', keep.sum(), 'exactPrefixes', overlap)
    if not keep.any():
        print('inconclusive, no scored cases')
        return
    p, y, inside = pred[keep], y[keep], inside[keep]
    scored = [ev for ev, take in zip(events, keep) if take]
    rows = np.array([c.row for c, _ in scored])
    days = np.array([c.day for c, _ in scored])
    loc = np.array([c.location for c, _ in scored])
    binary = q in (13, 16)
    loss = np.abs(p - y[:, None]) ** (2 if binary else 1)
    ids, dates, per_day, years, per_year = summarize(rows, days, loss[:, :cutoff])
    means = per_year.mean(axis=0)
    diff = gain(per_year)
    delta = gain(means)
    print('calls', len(ids), 'dates', len(dates), 'years', len(years), 'loss', fmt(means),
          'gain', f'{delta:.9f}', 'dateGain', f'{gain(per_day).mean():.9f}')
    support = len(ids) >= 200 and len(dates) >= 20 and len(years) >= 10
    if binary:
        n = [len(np.unique(rows[y == value])) for value in (0, 1)]
        print('class windows and distinct calls 0/1', np.bincount(y.astype(int)), n)
        support &= min(n) >= 20
    wins = gain(loss)
    print('window W/T/L', np.sum(wins > 1e-12), np.sum(np.abs(wins) <= 1e-12),
          np.sum(wins < -1e-12), 'year W/T/L', np.sum(diff > 1e-12),
          np.sum(np.abs(diff) <= 1e-12), np.sum(diff < -1e-12))
    j = np.argmin(wins)
    print('worst row, cutoff click, outcome, forecasts', rows[j], len(scored[j][1]) + 1,
          f'{y[j]:.9f}', fmt(p[j]))
    if details:
        for i, (c, prefix) in enumerate(scored):
            print('case', source, q, c.row, c.day, len(prefix) + 1, f'{y[i]:.12g}',
                  *[f'{value:.12g}' for value in p[i]], int(inside[i]))
        for (c, prefix), take in zip(events, keep):
            if not take:
                print('unscored', source, q, c.row, c.day, len(prefix) + 1)
        for day, avg in zip(dates, per_day):
            print('date', day, fmt(avg))
    for yr, avg in zip(years, per_year):
        print('year', yr, fmt(avg))

    def sensitivity(label, subset, cols=(0, 1)):
        if not subset.any():
            print(label, 'empty')
            return False
        selected = loss[subset][:, list(cols)]
        r, d, _, yr, yearly = summarize(rows[subset], days[subset], selected)
        average = yearly.mean(axis=0)
        print(label, 'calls', len(r), 'dates', len(d), 'years', len(yr),
              'loss', fmt(average), 'gain', f'{gain(average):.9f}')
        return len(r) >= 100 and gain(average) > 0

    robust = sensitivity('interior', inside)
    if q == 16:
        robust &= sensitivity('separated', np.isfinite(p[:, -1]), (-1, 1))
    if source != 'S02':
        return
    first = np.unique(rows, return_index=True)[1]
    for prefix, keys in [('date', days), ('location', loc)]:
        counts = Counter(keys[first])
        largest = min(counts, key=lambda k: (-counts[k], k))
        passed = sensitivity(f'omit {prefix} {largest} ({counts[largest]})', keys != largest)
        if prefix == 'location':
            robust &= passed
    interval, tail = uncertainty(q, diff)
    leave = (diff.sum() - diff) / (len(diff) - 1)
    print('S02 bootstrap95', fmt(interval), 'swapTail', tail,
          'yearDeletion', fmt([leave.min(), leave.max()]), 'relativeGain', delta / means[1])
    robust &= (leave.min() > 0 and gain(per_day).mean() > 0 and interval[0] > 0
               and tail <= .0025 and delta >= .05 * means[1])
    print('support', support, 'betterThanAll', np.all(means[1:] > means[0]),
          'S02 extra guards', bool(robust))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--details', action='store_true')
    args = parser.parse_args()
    training = read(args.folder, 'S01')
    fits = {q: train(training, q) for q in POSITIONS}
    for source in ('S02', 'S03', 'S05'):
        calls = read(args.folder, source)
        for q, fit in fits.items():
            evaluate(q, source, calls, fit, args.details)


if __name__ == '__main__':
    main()
