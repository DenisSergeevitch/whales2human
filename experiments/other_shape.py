"""Interior-click displacement and a future comparison (other-shape-plan.md).

Python 3.11+ and NumPy. Keep both inputs and private audit outputs outside
the checkout. Run this next to other_count.py for the original selection.
"""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
from itertools import accumulate, islice
import json
from math import log
from pathlib import Path
from statistics import fmean
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import other_count as oc


H = ('p_five', 'log_p', 'p_duration', 'p_lag', 'a_count', 'a_duration', 'gap', 'activity')
F = H + ('x',)


def distance(u, v):
    """Mean absolute difference at interior click positions in unit duration."""
    if u.n != v.n or u.n < 3:
        raise ValueError('Need equal counts of at least three clicks')
    du, dv = sum(u.gaps), sum(v.gaps)
    pairs = zip(accumulate(u.gaps[:-1]), accumulate(v.gaps[:-1]))
    return float(sum(abs(s/du - t/dv) for s, t in pairs) / (u.n-2))


def future(a, b, seq, starts):
    # First two starts of this role after B begins. Never substitute a later one.
    pair = list(islice((m for m in seq if m.role == a.role and m.t > b.t), 2))
    if len(pair) < 2:
        return 'too_few', None, None
    x, y = pair
    if starts[x.t] != 1 or starts[y.t] != 1:
        reason = 'tied'
    elif not 0 < x.t-b.end <= 10:
        reason = 'x_timing'
    elif y.t <= x.end or y.t-x.t > 30:
        reason = 'y_timing'
    elif not x.n == y.n == a.n:
        reason = 'different_counts'
    else:
        reason = 'matched'
    return reason, x, y


def extract(recs):
    original, audit = oc.extract(recs, 10)
    lookup = {rec: (seq, {m.row: m for m in seq}, Counter(m.t for m in seq))
              for rec, seq, _ in recs}
    counts = defaultdict(Counter)
    rows = []
    for r in original:
        day = counts[r['day']]
        day['original'] += 1
        if r['d'] is None:
            day['no_d'] += 1
            continue
        if r['a_count'] < 3 or r['a_count'] != r['d_count']:
            day['ineligible_counts'] += 1
            continue
        day['eligible'] += 1
        seq, by_id, starts = lookup[r['rec']]
        a, b, d = (by_id[r[k]] for k in ('a', 'b', 'd'))
        reason, x, y = future(a, b, seq, starts)
        day[reason] += 1
        rows.append(dict(**r, p_five=int(r['p_count'] == 5), log_p=log(r['p_count']),
                         gap=float(b.t-a.end), x=distance(d, a), y=int(b.n != r['p_count']),
                         future_reason=reason, X=x.row if x else None, Y=y.row if y else None,
                         future_x=distance(x, y) if reason == 'matched' else None))
    return rows, audit, {k: dict(v) for k, v in counts.items()}


def logistic(z):
    return np.exp(-np.logaddexp(0., -z))


def fit(train, fields, weights):
    x = np.array([[r[k] for k in fields] for r in train], dtype=float)
    mu = np.average(x, axis=0, weights=weights)
    sd = np.sqrt(np.average((x-mu)**2, axis=0, weights=weights))
    sd[sd < 1e-10] = 1.
    # Pseudo-observations at the training mean have only an intercept.
    z = np.vstack(((x-mu)/sd, np.zeros((2, len(fields)))))
    z = np.column_stack((np.ones(len(z)), z))
    y = np.array([r['y'] for r in train] + [0, 1])
    w = np.r_[weights, .5, .5]
    ridge = np.array([0.] + [10.]*len(fields))
    beta = np.zeros(len(fields)+1)

    def loss(b):
        return w @ np.logaddexp(0., (1-2*y)*(z @ b)) + 5*(b[1:] @ b[1:])

    for iteration in range(100):
        p = logistic(z @ beta)
        gradient = z.T @ (w*(p-y)) + ridge*beta
        err = float(np.max(np.abs(gradient)))
        if err < 1e-10:
            return dict(mean=mu.tolist(), sd=sd.tolist(), intercept=float(beta[0]),
                        slopes=dict(zip(fields, beta[1:].tolist())),
                        max_gradient=err, iterations=iteration)
        hessian = (z.T * (w*p*(1-p))) @ z + np.diag(ridge)
        step = np.linalg.solve(hessian, gradient)
        old, descent = loss(beta), gradient @ step
        rate = 1.
        while loss(beta-rate*step) > old - .0001*rate*descent + 1e-13:
            rate /= 2
            if rate < 1e-12:
                raise ArithmeticError('Newton line search stalled')
        beta -= rate*step
    raise ArithmeticError('Unconverged fit')


def predict(row, params):
    fields = params['slopes']
    x = np.array([row[k] for k in fields])
    scaled = (x - params['mean']) / params['sd']
    return float(logistic(params['intercept'] + scaled @ list(fields.values())))


def forecast(rows):
    results, fits = [], {}
    for day in sorted({r['day'] for r in rows}):
        train = [r for r in rows if r['day'] not in (day, oc.EXTRA)]
        if not train:
            raise ValueError(f'Empty training fold for {day}')
        counts = Counter(r['day'] for r in train)
        weights = np.array([len(train)/(len(counts)*counts[r['day']]) for r in train])
        const = float((weights @ [r['y'] for r in train] + .5)/(len(train)+1))
        h, f = fit(train, H, weights), fit(train, F, weights)
        fits[day] = dict(n_train=len(train), dates=dict(counts), constant=const, H=h, F=f)
        for r in rows:
            if r['day'] != day:
                continue
            scored = dict(r, constant=const, H=predict(r, h), F=predict(r, f))
            for key in ('constant', 'H', 'F'):
                scored['loss_'+key] = (r['y']-scored[key])**2
            scored['gain'] = scored['loss_H'] - scored['loss_F']
            if r['future_x'] is not None:
                # Swap one raw input. Reuse exactly the fitted past scaler and slopes.
                placebo = predict(dict(r, x=r['future_x']), f)
                cost = (r['y']-placebo)**2
                scored.update(placebo=placebo, loss_placebo=cost, direction=cost-scored['loss_F'])
            results.append(scored)
    return results, fits


def summarize(rows, matched=False):
    if not rows:
        return dict(n=0, changes=0, dates=0, days={})
    groups = defaultdict(list)
    for r in rows:
        groups[r['day']].append(r)

    def scores(subset):
        names = ('constant', 'H', 'F') + (('placebo',) if matched else ())
        metrics = {k: fmean(r['loss_'+k] for r in subset) for k in names}
        metrics['gain'] = fmean(r['gain'] for r in subset)
        if matched:
            metrics['direction'] = fmean(r['direction'] for r in subset)
        return metrics

    days = {day: dict(n=len(group), changes=sum(r['y'] for r in group), **scores(group))
            for day, group in groups.items()}
    pooled = scores(rows)
    equal = {k: fmean(d[k] for d in days.values()) for k in pooled}
    return dict(n=len(rows), changes=sum(r['y'] for r in rows), dates=len(days),
                recs=len({r['rec'] for r in rows}), days=days, pooled=pooled, equal_date=equal)


def support(stats, comparison=False):
    n, changes, dates, per_day = (40, 10, 3, 5) if comparison else (100, 15, 4, 10)
    return (stats['n'] >= n and stats['changes'] >= changes and
            sum(d['n'] >= per_day for d in stats['days'].values()) >= dates)


def with_slopes(rows, fits):
    stats = summarize(rows)
    if rows:
        stats['slopes'] = {d: fits[d]['F']['slopes']['x'] for d in stats['days']}
        stats['mean_slope'] = fmean(stats['slopes'].values())
    return stats


def report(rows, fits):
    result = with_slopes(rows, fits)
    if not support(result):
        result['verdict'] = 'underpowered'
    elif result['equal_date']['gain'] <= 0 or result['mean_slope'] <= 0:
        result['verdict'] = 'failed'
    else:
        result['verdict'] = 'exploratory'
    if not rows:
        return result
    result.update(best=max(rows, key=lambda r: r['gain']), worst=min(rows, key=lambda r: r['gain']),
                  five=summarize([r for r in rows if r['a_count'] == 5]))
    matched = [r for r in rows if r['future_x'] is not None]
    comparison = summarize(matched, matched=True)
    comparison['adequate_support'] = support(comparison, comparison=True)
    result['future'] = comparison
    if matched:
        days = comparison['days']
        largest = max(sorted(days), key=lambda d: days[d]['n'])
        result['largest_matched_day'] = largest
        result['future_without_largest'] = summarize(
            [r for r in matched if r['day'] != largest], matched=True)
    return result


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('s01', type=Path)
    parser.add_argument('s19a', type=Path)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    out = args.out.resolve()
    if out.is_relative_to(Path(__file__).resolve().parents[1]):
        parser.error('Keep private outputs outside the checkout')
    np.seterr(divide='raise', invalid='raise', over='raise')
    rows, audit, forecast_audit = extract(oc.load(args.s01, oc.S01) + oc.load(args.s19a, oc.S19A))
    turns, fits = forecast(rows)
    dev = [r for r in turns if r['day'] != oc.EXTRA]
    extra = [r for r in turns if r['day'] == oc.EXTRA]
    results = dict(inputs={'S01': oc.S01, 'S19A': oc.S19A}, audit=audit,
                   forecast_audit=forecast_audit, fits=fits, main=report(dev, fits),
                   extra=report(extra, fits), omissions={})
    for day in results['main']['days']:
        subset = [r for r in rows if r['day'] not in (day, oc.EXTRA)]
        results['omissions'][day] = with_slopes(*forecast(subset))
    serialized = json.dumps(results, indent=2, allow_nan=False)
    out.mkdir(parents=True, exist_ok=True)
    with (out / 'turns.csv').open('x', encoding='utf-8', newline='') as stream:
        fields = list(dict.fromkeys(k for r in turns for k in r))
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator='\n')
        writer.writeheader()
        writer.writerows(turns)
    with (out / 'summary.json').open('x', encoding='utf-8') as stream:
        stream.write(serialized + '\n')
    print(results['main']['verdict'], results['main']['n'], results['main'].get('equal_date'))


if __name__ == '__main__':
    main()
