"""Compare exact repeats after rounding gaps vs rounding click times."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate, pairwise
from math import lcm
from pathlib import Path

import numpy as np
import xlrd

SHA = {
    'S03': '7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d',
    'S782M': '67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71',
}


def checked(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError('Wrong input version ' + path.name)
    return path


def catalog(key, path):
    fmt = '%Y%m%d' if key == 'S03' else '%m/%d/%Y'
    with checked(path, SHA[key]).open(encoding='utf-8-sig', newline='') as stream:
        for i, row in enumerate(csv.DictReader(stream), 2):
            try:
                day = datetime.strptime(row['date'], fmt).date().isoformat()
                n = (int(row['nclicks']) - 1 if key == 'S782M' else
                     max((j for j in range(1, 26) if row[f'ICI{j}'].strip()), default=0))
                gaps = [Fraction(row[f'ICI{j}']) for j in range(1, min(n, 7) + 1)]
            except (ValueError, ZeroDivisionError):
                yield None
                continue
            yield day, str(i), '', gaps


def worksheets(folder, manifest):
    entries = [p.split() for p in manifest.read_text().splitlines() if '  S04/' in p]
    assert len(entries) == 27
    for digest, name in sorted(entries, key=lambda t: t[1]):
        file = checked(folder / Path(name).name, digest)
        tag = file.stem[:6]
        day = '2018-05-23' if tag == 'sw143a' else '2018-05-20'
        sheet = xlrd.open_workbook(str(file)).sheet_by_index(0)
        for i in range(1, sheet.nrows):
            fields = sheet.row_values(i)[4:]
            while fields and fields[-1] == '':
                fields.pop()
            if '' in fields:
                yield None
                continue
            times = [Fraction(str(t)) for t in fields]
            yield day, f'{file.stem}/{i+1}', tag, [b - a for a, b in pairwise(times)]


def select(rows):
    counts, seen = Counter(), defaultdict(list)
    by_day = defaultdict(list)
    for row in rows:
        counts['total'] += 1
        if row is None:
            counts['invalid'] += 1
            continue
        day, ident, tag, gaps = row
        if len(gaps) < 4:
            counts['short'] += 1
            continue
        if min(gaps[:7]) < Fraction(1, 1000):
            counts['below1ms'] += 1
            continue
        if tag:
            prior = seen[day, len(gaps)]
            if any(tag != other and all(abs(a - b) < Fraction(1, 500)
                                         for a, b in zip(gaps, past)) for other, past in prior):
                counts['duplicate'] += 1
                continue
            prior.append((tag, gaps))
        by_day[day].append((ident, gaps[:7]))
    counts['singleton'] = sum(len(v) == 1 for v in by_day.values())
    data = {d: v for d, v in sorted(by_day.items()) if len(v) >= 2}
    counts['kept'] = sum(map(len, data.values()))
    assert 2 * counts['total'] == sum(counts.values())
    return counts, data


def labels(g):
    return int(len(set(g[:3])) < 3), int(bool(set(g[:3]).intersection(g[3:])))


def evaluate(gaps):
    # Use integer ticks with an even number of ticks per millisecond.
    ms = [g * 1000 for g in gaps]
    rate = lcm(2, *(q.denominator for q in ms))
    ticks = [int(rate * q) for q in ms]
    half = rate // 2
    stamps = list(accumulate(ticks, initial=0))

    def click_grid(offset):
        marks = [(t + half + offset) // rate for t in stamps]
        return labels([b - a for a, b in pairwise(marks)])

    # Each change instant belongs to its right-hand cell (round half up).
    breaks = sorted({0, rate} | {(-s - half) % rate for s in stamps})
    totals = [0, 0]
    for low, high in pairwise(breaks):
        for i, flag in enumerate(click_grid(low)):
            totals[i] += flag * (high - low)
    rounded = [(t + half) // rate for t in ticks]
    return (labels(ticks), labels(rounded), click_grid(0),
            tuple(Fraction(v, rate) for v in totals))


def uncertainty(sums, denominators, boot):
    def ratios(a, b):
        ok = b > 0
        return a[ok] / b[ok]
    if denominators.sum() == 0:
        return np.full(5, np.nan), 0, 0
    draws = ratios(sums[boot].sum(1), denominators[boot].sum(1))
    omissions = ratios(sums.sum() - sums, denominators.sum() - denominators)
    span = [min(omissions), max(omissions)] if len(omissions) else [np.nan] * 2
    low, high = np.quantile(draws, [.025, .975]) if len(draws) else [np.nan] * 2
    return np.array([sums.sum() / denominators.sum(), low, high, *span]), len(draws), len(omissions)


def summarize(key, data, details):
    rows = [(day, loc, evaluate(g)) for day, items in data.items() for loc, g in items]
    days, locs, results = zip(*rows)
    print('panel', key, len(rows), len(data))
    day_ix = [np.flatnonzero(np.array(days) == d) for d in data]
    boot = np.random.default_rng(44948).integers(0, len(data), (9999, len(data)))
    for j, name in enumerate(('early', 'later')):
        values = np.asarray(results, dtype=float)[:, :, j]
        native, gap, zero, click = values.T
        new = (native == 0) & (gap == 1)
        assert np.all(gap >= native)
        print('counts', key, name, *np.round(values.sum(0), 8), 'added', int(sum(new)))
        print('click gain/loss', key, name, *np.round(
            [click[native == 0].sum(), (1 - click[native == 1]).sum()], 8))
        ids = np.flatnonzero(new)
        if len(ids):
            for i in (ids[np.argmin(click[ids])], ids[np.argmax(click[ids])]):
                print('new', key, name, days[i], locs[i], *values[i, :3], round(click[i], 9))
        lost = np.flatnonzero((native == 1) & (click < 1))
        if len(lost):
            i = lost[np.argmin(click[lost])]
            print('loss', key, name, days[i], locs[i], *values[i, :3], round(click[i], 9))
        print('always/sometimes/never', key, name,
              sum(click[new] == 1), sum((click[new] > 0) & (click[new] < 1)), sum(click[new] == 0))
        daily = np.stack([values[ix].mean(0) for ix in day_ix])
        n = np.array([sum(new[ix]) for ix in day_ix], float)
        kept = np.array([sum(click[ix] * new[ix]) for ix in day_ix])
        if details:
            for d, ix, rates, k, m in zip(data, day_ix, daily, kept, n):
                print('date', key, name, d, len(ix), *np.round(rates, 9), round(k, 9), int(m))
        print('rates', key, name, *np.round(daily.mean(0), 9))
        stats = [(s, daily[:, i] - daily[:, 0], np.ones(len(data)))
                 for i, s in enumerate(('gap', 'zero', 'click'), 1)]
        for label, numerator, denominator in stats + [('retention', kept, n)]:
            a, draws, omissions = uncertainty(numerator, denominator, boot)
            print(label, key, name, *np.round(a, 9), draws, omissions)


def arguments():
    p = argparse.ArgumentParser()
    p.add_argument('galapagos', type=Path)
    p.add_argument('mediterranean', type=Path)
    p.add_argument('may', type=Path)
    p.add_argument('--manifest', type=Path, default=Path(__file__).with_name('inputs.sha256'))
    p.add_argument('--dates', action='store_true')
    return p.parse_args()


def panels(args):
    return {'S03': catalog('S03', args.galapagos), 'S782M': catalog('S782M', args.mediterranean),
            'S04': worksheets(args.may, args.manifest)}


if __name__ == '__main__':
    args = arguments()
    for key, records in panels(args).items():
        counts, data = select(records)
        print('selection', key, dict(counts))
        summarize(key, data, args.dates)
