"""Locked Balearic transfer of four historical forecasts and one S01-only intercept model."""

import argparse
import csv
import json
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csr_matrix, eye, hstack, vstack

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'watkins'))
import within_coda as historical

PENALTY = .05
NAMES = ('last gap', 'early mean', 'source median', 'original shape', 'new intercept')
F04 = {'2015-04-01', '2015-04-07', '2015-04-10', '2016-04-24', '2016-05-12', '2016-05-13'}


def moments(values, weights):
    mean = weights @ values
    spread = np.sqrt(weights @ (values-mean)**2)
    return mean, np.where(spread > 0, spread, 1.)


def new_fit(rows, dates):
    _, early, trend, y = historical.first_two_to_next_two(rows)
    weights = historical.weights_by_date(dates)
    x = np.column_stack((early, trend))
    x_mean, x_scale = moments(x, weights)
    y_center = historical.weighted_median(y, weights)
    _, y_scale = moments(y, weights)
    standardized = (x-x_mean) / x_scale
    target = (y-y_center) / y_scale
    n = len(rows)
    design = csr_matrix(np.column_stack((np.ones(n), standardized)))
    positive = hstack((design, -eye(n), csr_matrix((n, 2))))
    negative = hstack((-design, -eye(n), csr_matrix((n, 2))))
    slope_only = csr_matrix(np.column_stack((np.zeros(2), np.eye(2))))
    absolute_positive = hstack((slope_only, csr_matrix((2, n)), -eye(2)))
    absolute_negative = hstack((-slope_only, csr_matrix((2, n)), -eye(2)))
    matrix = vstack((positive, negative, absolute_positive, absolute_negative)).tocsr()
    model = linprog(np.r_[np.zeros(3), weights, PENALTY, PENALTY], A_ub=matrix,
                    b_ub=np.r_[target, -target, np.zeros(4)],
                    bounds=[(None, None)]*3 + [(0, None)]*(n+2), method='highs',
                    options={'primal_feasibility_tolerance': 1e-8, 'dual_feasibility_tolerance': 1e-8})
    if not model.success:
        raise RuntimeError(f'Source model did not converge: {model.message}')
    return {'x_mean': x_mean.tolist(), 'x_scale': x_scale.tolist(), 'y_center': float(y_center),
            'y_scale': float(y_scale), 'coefficients': model.x[:3].tolist(), 'objective': float(model.fun)}


def frozen_pair(rows, dates):
    old_slope, median = historical.locked_fit(rows, dates)
    return {'original_slope': old_slope, 'source_median': float(median), 'new_fit': new_fit(rows, dates)}


def forecasts(rows, frozen):
    latest, early, trend, observed = historical.first_two_to_next_two(rows)
    fitted = frozen['new_fit']
    coefficients = np.array(fitted['coefficients'])
    standardized = (np.column_stack((early, trend))-fitted['x_mean']) / fitted['x_scale']
    raw_new = fitted['y_center'] + fitted['y_scale']*(coefficients[0] + standardized @ coefficients[1:])
    raw_old = early+frozen['original_slope']*trend
    values = np.array((latest, early, np.full(len(rows), frozen['source_median']),
                       np.maximum(0, raw_old), np.maximum(0, raw_new)))
    return 1000*np.abs(values-observed), int(np.sum(raw_old < 0)), int(np.sum(raw_new < 0))


def train(s01):
    source, dates, counts = historical.development(s01)
    if len(source) != 2199 or len(set(dates)) != 7:
        raise ValueError('S01 fixed early-interval training cohort differs from historical lock')
    fitted = frozen_pair(source, dates)
    source = np.array(source)
    folds = {}
    for date in sorted(set(dates)):
        use = dates != date
        model = frozen_pair(source[use], dates[use])
        errors, _, _ = forecasts(source[~use], model)
        folds[str(date)] = {'scoreable': int(sum(~use)), 'mae_ms': dict(zip(NAMES, errors.mean(axis=1).tolist()))}
    fitted.update(train_cases=len(source), train_dates=len(set(dates)), penalty=PENALTY,
                  source_screen=counts, source_held_out_errors=folds)
    return fitted


def metadata(path):
    historical.verify(path, historical.TARGET_SHA)
    dates_to_groups = defaultdict(set)
    groups_to_dates = defaultdict(set)
    keys = set()
    counts = Counter()
    with path.open(newline='', encoding='utf-8-sig') as file:
        for row in csv.DictReader(file):
            if row['recloc'] != 'BAL':
                continue
            date = datetime.strptime(row['date'], '%m/%d/%Y').date()
            group = row['grpvar']
            number = row['codanum']
            if date.year != int(row['year']) or not group or not number:
                raise ValueError('Invalid Balearic date or missing archive identifier')
            if date.isoformat() in F04 or date.isoformat() in historical.TAGS_BY_DATE:
                raise ValueError('Prohibited discovery or F04 date in Balearic target')
            if number in keys:
                raise ValueError('The pinned BAL source repeats a source coda ID')
            keys.add(number)
            dates_to_groups[date].add(group)
            groups_to_dates[group].add(date)
            counts[date] += 1
    components = {}
    for date in sorted(counts):
        if date in components:
            continue
        label = date
        to_visit = [date]
        while to_visit:
            current = to_visit.pop()
            if current in components:
                continue
            components[current] = label
            to_visit.extend(other for group in dates_to_groups[current] for other in groups_to_dates[group])
    if (sum(counts.values()), len(counts), len(groups_to_dates), len(set(components.values()))) != (1749, 17, 14, 14):
        raise ValueError('Balearic projected intake differs from the frozen metadata check')
    return counts, components, len(groups_to_dates)


def balearic(path):
    selected, dates = [], []
    rejected = Counter()
    with path.open(newline='', encoding='utf-8-sig') as file:
        for row in csv.DictReader(file):
            if row['recloc'] != 'BAL':
                continue
            n = historical.count_clicks(row['nclicks'])
            if n < 5:
                rejected['under five annotated clicks'] += 1
                continue
            gaps = historical.opening(row, ('ICI1', 'ICI2', 'ICI3', 'ICI4'))
            if gaps is None:
                rejected['invalid opening'] += 1
                continue
            selected.append(gaps)
            dates.append(datetime.strptime(row['date'], '%m/%d/%Y').date())
    return selected, np.array(dates), rejected


def collapse(days, index):
    values = defaultdict(list)
    for date, score in days.items():
        values[index[date]].append(score)
    return {key: np.mean(rows, axis=0) for key, rows in sorted(values.items())}


def score_delta(differences, seed):
    rng = np.random.default_rng(seed)
    size = len(differences)
    index = rng.integers(size, size=(10_000, size))
    return np.quantile(differences[index].mean(axis=1), (.025, .975))


def mean_subset(label, mapping, keys):
    if not keys:
        print(f'{label}: no scoreable blocks')
        return None
    summary = np.mean([mapping[key] for key in keys], axis=0)
    print(f'{label} ({len(keys)} blocks): ' + historical.format_scores(summary))
    return summary


def legacy_report(days, years, era_days, dates):
    array = np.array(list(years.values()))
    averages = array.mean(axis=0)
    gain, intervals = historical.gains_and_intervals(array[:, :4])
    relative = np.divide(gain, averages[:2], out=np.zeros_like(gain), where=averages[:2] > 0)
    print('Unchanged Watkins rule: equal-year weighting vs original timing comparators')
    for label, amount, proportion, (lo, hi) in zip(NAMES[:2], gain, relative, intervals):
        print(f'  Gain over {label}: {amount:+.4f} ms ({100*proportion:+.2f}%), '
              f'paired year interval [{lo:+.4f}, {hi:+.4f}] ms')
    counts = Counter(date.year for date in dates)
    largest_year = min(counts, key=lambda day: (-counts[day], day))
    stable = []
    for name, subset in era_days:
        era_years = collapse({day: days[day] for day in subset}, {day: day.year for day in subset})
        average = mean_subset(f'  {name} equal-year', era_years, list(era_years))
        stable.append(average is not None and np.all(average[:2] > average[3]))
    average = mean_subset(f'  Omit largest year {largest_year}', years, [year for year in years if year != largest_year])
    stable.append(average is not None and np.all(average[:2] > average[3]))
    if len(days) < 10 or len(years) < 5:
        verdict = 'coverage too low for a transfer comparison'
    elif np.any(gain <= 0):
        verdict = 'failed historical-shape transfer; at least one simple timing comparator does better'
    elif np.all(relative >= .05) and np.all(intervals[:, 0] > 0) and all(stable):
        verdict = 'historical-archive early-shape gain against same-call timing baselines'
    else:
        verdict = 'inconclusive historical-shape transfer'
    print(f'Unchanged Watkins rule verdict: {verdict}')


def report(rows, dates, rejected, raw_counts, components, groups, fitted, source):
    scored_days = set(dates)
    print(f'Metadata: {sum(raw_counts.values())} rows, {len(raw_counts)} days, '
          f'{len({d.year for d in raw_counts})} years, {groups} repertoire labels, {len(set(components.values()))} components')
    for reason in ('under five annotated clicks', 'invalid opening'):
        print(f'  {reason}: {rejected[reason]}')
    print(f'Scored: {len(rows)} openings on {len(scored_days)} days, {len({d.year for d in scored_days})} years, '
          f'{len({components[d] for d in scored_days})} components')
    if not rows:
        print('No scoreable five-click openings')
        return []
    print(f'Exact first-four ICI overlap with development archive: {sum((Counter(rows) & Counter(source)).values())}')
    error, old_clipped, new_clipped = forecasts(rows, fitted)
    print(f'Forecasts clipped: original {old_clipped}, new {new_clipped}')
    day, year = historical.group_scores(error, dates)
    component = collapse(day, components)
    date_counts = Counter(dates)
    component_counts = Counter(components[date] for date in dates)
    print('Expected absolute error in ms: ' + ' | '.join(NAMES))
    records = []
    for label, mapping in (('day', day), ('component', component), ('year', year)):
        for key, values in mapping.items():
            if label == 'day':
                days = [key]
            elif label == 'component':
                days = [date for date in day if components[date] == key]
            else:
                days = [date for date in day if date.year == key]
            total = sum(date_counts[date] for date in days)
            records.append((label, str(key), total, len(days), *values))
            print(f'  {label} {key}: {total} codas/{len(days)} days; ' + historical.format_scores(values))
    comp_values = np.array(list(component.values()))
    aggregate = comp_values.mean(axis=0)
    print('Equal-component mean: ' + historical.format_scores(aggregate))
    print('Equal-day mean: ' + historical.format_scores(np.mean(list(day.values()), axis=0)))
    print('Equal-year mean: ' + historical.format_scores(np.mean(list(year.values()), axis=0)))
    gains = comp_values[:, :4]-comp_values[:, 4:5]
    for index, name in enumerate(NAMES[:4]):
        delta = gains[:, index]
        low, high = score_delta(delta, 20261230)
        relative = 100*delta.mean()/aggregate[index]
        print(f'New intercept vs {name}: gain {delta.mean():+.4f} ms ({relative:+.2f}%), '
              f'paired component interval [{low:+.4f}, {high:+.4f}] ms; {historical.win_counts(delta)}')

    metadata_era = defaultdict(set)
    for date in raw_counts:
        metadata_era[components[date]].add(date.year <= 2008)
    era_components = [(name, [key for key in component if metadata_era[key] == {early}])
                      for name, early in (('2004-2008', True), ('2013-2018', False))]
    era_days = [(name, [date for date in day if components[date] in keys]) for name, keys in era_components]
    sensitivity = []
    for name, keys in era_components:
        subset = mean_subset(f'{name} component mean', component, keys)
        sensitivity.append(subset is not None and subset[2] > subset[4])
    largest = min(component_counts, key=lambda key: (-component_counts[key], key))
    subset = mean_subset(f'Omit largest component {largest}', component, [key for key in component if key != largest])
    sensitivity.append(subset is not None and subset[2] > subset[4])
    primary = gains[:, 2]
    if len(component) < 10 or len(year) < 5 or any(len(keys) < 4 for _, keys in era_components):
        decision = 'coverage too low for a transfer comparison'
    elif primary.mean() <= 0:
        decision = 'failed intercept forecast against source-only median'
    elif primary.mean() >= .05*aggregate[2] and score_delta(primary, 20261230)[0] > 0 and all(sensitivity):
        decision = 'new intercept improves on the source median in this archive'
    else:
        decision = 'inconclusive gain over source-only median'
    print(f'New intercept verdict: {decision}')
    legacy_report(day, year, era_days, dates)
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('s01', type=Path)
    parser.add_argument('idcall', type=Path, nargs='?')
    parser.add_argument('--train-only', action='store_true')
    parser.add_argument('--training-lock', type=Path, default=Path(__file__).with_name('training-lock.json'))
    parser.add_argument('--csv', type=Path)
    args = parser.parse_args()
    fitted = train(args.s01)
    canonical = json.dumps(fitted, sort_keys=True, indent=2, allow_nan=False) + '\n'
    if args.train_only:
        print(canonical, end='')
        return
    if args.idcall is None:
        parser.error('IDcall target source required for score')
    if canonical != args.training_lock.read_text(encoding='utf-8'):
        raise ValueError('The S01 fit does not match the prelocked training output')
    counts, graph, groups = metadata(args.idcall)
    rows, dates, rejected = balearic(args.idcall)
    source, _, _ = historical.development(args.s01)
    aggregates = report(rows, dates, rejected, counts, graph, groups, fitted, source)
    if args.csv:
        with args.csv.open('w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file, lineterminator='\n')
            writer.writerow(('level', 'calendar', 'scoreable', 'days', 'last_gap_mae_ms',
                             'early_mean_mae_ms', 'source_median_mae_ms', 'original_shape_mae_ms', 'new_intercept_mae_ms'))
            writer.writerows(aggregates)


if __name__ == '__main__':
    main()
