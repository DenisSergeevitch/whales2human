"""Transfer an S01-trained early-interval pace forecast to historical Watkins codas."""

import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal as D, InvalidOperation
from pathlib import Path

import numpy as np

DEVELOPMENT_SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
TAGS_BY_DATE = {
    "2014-04-16": ("sw106a", "sw106b"),
    "2014-04-24": ("sw114a", "sw114b"),
    "2014-04-29": ("sw119a", "sw119b"),
    "2015-03-02": ("sw061b",),
    "2015-03-19": ("sw078a", "sw078b", "sw078c"),
    "2015-03-26": ("sw085a",),
    "2015-03-31": ("sw090a", "sw090b"),
}

TARGET_SHA = '9386f61bfe74cee4165578c5e8eac72eacee59613f7d54581c1a7d4395e5e7c4'


def verify(path, expected):
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f'{path.name} differs from the frozen source release')


def count_clicks(value):
    count = D(value)
    if not count.is_finite() or count < 1 or count != count.to_integral_value():
        raise ValueError('Malformed annotated click count')
    return int(count)


def opening(row, fields):
    try:
        values = tuple(D(row[field]) for field in fields)
    except InvalidOperation:
        return None
    if any(not value.is_finite() or value <= 0 for value in values):
        return None
    return values


def development(s01):
    verify(s01, DEVELOPMENT_SHA)
    allowed = {tag for tags in TAGS_BY_DATE.values() for tag in tags}
    tags = defaultdict(list)
    with s01.open(newline='', encoding='utf-8-sig') as source:
        for row in csv.DictReader(source):
            tag = row['REC'][:6]
            if tag in allowed:
                tags[tag].append(row)
    train, labels, counts = [], [], {}
    for date, available in TAGS_BY_DATE.items():
        tag = min(available, key=lambda value: (-len(tags[value]), value))
        rows = [opening(r, ('ICI1', 'ICI2', 'ICI3', 'ICI4')) for r in tags[tag] if count_clicks(r['nClicks']) >= 5]
        filtered = [values for values in rows if values is not None]
        train.extend(filtered)
        labels.extend([date] * len(filtered))
        counts[date] = (len(tags[tag]), len(filtered), len(rows)-len(filtered))
    return train, np.array(labels), counts


def target_archive(path):
    verify(path, TARGET_SHA)
    seen = {}
    eligible, labels = [], []
    counts = Counter()
    year_days = defaultdict(set)
    group_spans = defaultdict(set)
    fields = ('ICI1', 'ICI2', 'ICI3', 'ICI4')
    with path.open(newline='', encoding='utf-8-sig') as source:
        for row in csv.DictReader(source):
            if row['recloc'] != 'CAR' or int(row['year']) > 1995:
                continue
            date = datetime.strptime(row['date'], '%m/%d/%Y').date()
            if date.year != int(row['year']) or not row['grpvar'] or not row['codanum']:
                raise ValueError('Target calendar or grouping metadata are inconsistent')
            key = (date, row['grpvar'], row['codanum'])
            n = count_clicks(row['nclicks'])
            values = opening(row, fields) if n >= 5 else None
            fingerprint = n, values if values is not None else tuple(row[field] for field in fields)
            if key in seen:
                if seen[key] != fingerprint:
                    raise ValueError('Conflicting annotated click count or opening under a duplicate target key')
                counts['identical duplicates dropped'] += 1
                continue
            seen[key] = fingerprint
            counts['selected distinct rows'] += 1
            year_days[date.year].add(date)
            group_spans[row['grpvar']].add(date)
            if n < 5:
                counts['under five annotated clicks'] += 1
            elif values is None:
                counts['invalid opening'] += 1
            else:
                eligible.append(values)
                labels.append(date)
                counts['scoreable openings'] += 1
    return eligible, np.array(labels), counts, year_days, group_spans


def weights_by_date(dates):
    counts = Counter(dates)
    return np.array([1 / (len(counts) * counts[date]) for date in dates])


def weighted_median(values, weights):
    order = np.argsort(values, kind='stable')
    cumulative = np.cumsum(weights[order])
    return values[order[np.searchsorted(cumulative / cumulative[-1], 0.5 - 1e-12)]]


def first_two_to_next_two(gaps):
    g1, g2, g3, g4 = np.array(gaps, dtype=float).reshape((-1, 4)).T
    return g2, (g1+g2)/2, g2-g1, (g3+g4)/2


def locked_fit(gaps, dates):
    _, early, trend, outcome = first_two_to_next_two(gaps)
    weights = weights_by_date(dates)
    keep = trend != 0
    if not keep.any():
        return 0.0, weighted_median(outcome, weights)
    slopes = (outcome[keep] - early[keep]) / trend[keep]
    masses = weights[keep] * abs(trend[keep])
    order = np.argsort(slopes, kind='stable')
    cumulative = np.cumsum(masses[order])
    cumulative /= cumulative[-1]
    lower = np.searchsorted(cumulative, 0.5-1e-12)
    upper = np.searchsorted(cumulative, 0.5+1e-12, side='right')
    low, high = np.clip(slopes[order[[lower, upper]]], -0.5, 1.5)
    return float(np.clip(0, low, high)), weighted_median(outcome, weights)


def group_scores(errors, dates):
    day = {date: errors[:, dates == date].mean(axis=1) for date in sorted(set(dates))}
    years = sorted({date.year for date in dates})
    by_year = {year: np.mean([value for date, value in day.items() if date.year == year], axis=0)
               for year in years}
    return day, by_year


def date_summary(label, dates, errors):
    if not len(dates):
        print(f'{label}: no scoreable cases')
        return None
    day, year = group_scores(errors, dates)
    aggregate = np.mean(list(year.values()), axis=0)
    print(f'{label}: {len(dates)} openings, {len(day)} days, {len(year)} years; ' + format_scores(aggregate))
    return aggregate


def format_scores(raw):
    return ' | '.join(f'{value:.4f}' for value in raw)


def win_counts(gains):
    win = np.count_nonzero(gains > 1e-9)
    losses = np.count_nonzero(gains < -1e-9)
    return f'{win} wins, {len(gains)-win-losses} ties, {losses} losses'


def gains_and_intervals(years):
    differences = years[:, :2] - years[:, 3:4]
    rng = np.random.default_rng(20261229)
    n = len(years)
    sample = rng.integers(n, size=(10_000, n))
    distribution = differences[sample].mean(axis=1)
    return differences.mean(axis=0), np.quantile(distribution, (.025, .975), axis=0).T


def score(gaps, dates, fitted, calibration, records):
    g2, early, trend, actual = first_two_to_next_two(gaps)
    forecasts = early+fitted*trend
    print(f'Forecasts clipped at zero: {sum(forecasts < 0)}')
    prediction = np.array([g2, early, np.full(len(gaps), calibration), np.maximum(0, forecasts)])
    error = 1000*np.abs(prediction-actual)
    day, by_year = group_scores(error, dates)
    years = np.array(list(by_year.values()))
    pooled = years.mean(axis=0)
    print('Errors in ms: last gap | early mean | training median | trained shape')
    date_counts = Counter(dates)
    counts = Counter(day.year for day in dates)
    for year, values in by_year.items():
        n_days = sum(date.year == year for date in day)
        print(f'  {year}: {counts[year]} openings, {n_days} days; ' + format_scores(values))
        records.append(('year', str(year), counts[year], n_days, *values))
    for date, values in day.items():
        records.append(('day', date.isoformat(), date_counts[date], 1, *values))
    print('Equal-year mean: ' + format_scores(pooled))
    print('Equal-day mean: ' + format_scores(np.mean(list(day.values()), axis=0)))
    gain, intervals = gains_and_intervals(years)
    relative = np.divide(gain, pooled[:2], out=np.zeros_like(gain), where=pooled[:2] > 0)
    for index, name in enumerate(('last gap', 'early mean')):
        lo, hi = intervals[index]
        print(f'Gain over {name}: {gain[index]:+.4f} ms ({100*relative[index]:+.2f}%), '
              f'paired year interval [{lo:+.4f}, {hi:+.4f}] ms')
        for block, blocks in (('codas', error.T), ('days', np.array(list(day.values()))), ('years', years)):
            print(f'  {block}: {win_counts(blocks[:, index]-blocks[:, 3])}')
    target_years = np.array([date.year for date in dates])
    largest_year = min(counts, key=lambda value: (-counts[value], value))
    largest_day = min(date_counts, key=lambda value: (-date_counts[value], value))
    stable = []
    for label, test in (("1981-1987", target_years <= 1987), ("1990-1995", target_years >= 1990),
                        (f"Omit largest year {largest_year}", target_years != largest_year),
                        (f"Omit largest day {largest_day}", dates != largest_day)):
        result = date_summary(label, dates[test], error[:, test])
        stable.append(result is not None and np.all(result[:2] > result[3]))
    if len(day) < 10 or len(years) < 5:
        verdict = 'coverage too low for a transfer comparison'
    elif np.any(gain <= 0):
        verdict = 'failed incremental transfer; at least one simple comparator does better'
    elif np.all(relative >= .05) and np.all(intervals[:, 0] > 0) and all(stable[:3]):
        verdict = 'historical-archive early-shape gain'
    else:
        verdict = 'inconclusive incremental transfer'
    print(f'Prespecified verdict: {verdict}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('s01', type=Path)
    parser.add_argument('idcall', type=Path, nargs='?')
    parser.add_argument('--train-only', action='store_true')
    parser.add_argument('--csv', type=Path)
    args = parser.parse_args()
    train, dates, totals = development(args.s01)
    slope, median = locked_fit(train, dates)
    print('Development training counts, raw/scoreable/invalid:')
    for date, values in totals.items():
        print('  ' + date + ': ' + '/'.join(map(str, values)))
    print(f'Locked coefficient {slope:+.12f}; training outcome median {1000*median:.6f} ms')
    if args.train_only:
        return
    if not args.idcall:
        parser.error('IDcall source required for target replay')
    gaps, dates, counts, years, groups = target_archive(args.idcall)
    print(f'Archive intake: {len(years)} calendar years, {sum(map(len, years.values()))} days, '
          f'{len(groups)} group labels, {sum(len(days) > 1 for days in groups.values())} group labels spanning days')
    for label in ('selected distinct rows', 'identical duplicates dropped', 'under five annotated clicks',
                  'invalid opening', 'scoreable openings'):
        print(f'  {label}: {counts[label]}')
    exact_overlap = Counter(train) & Counter(gaps)
    print(f'Exact first-four ICI overlap with development archive, capped by multiplicity: {sum(exact_overlap.values())}')
    records = []
    if gaps:
        score(gaps, dates, slope, median, records)
    else:
        print('No scoreable openings, frozen test abstains')
    if args.csv:
        with args.csv.open('w', encoding='utf-8', newline='') as file:
            writer = csv.writer(file, lineterminator='\n')
            writer.writerow(('level', 'calendar', 'scoreable', 'days', 'last_gap_mae_ms',
                             'early_mean_mae_ms', 'training_median_mae_ms', 'trained_shape_mae_ms'))
            writer.writerows(records)


if __name__ == '__main__':
    main()
