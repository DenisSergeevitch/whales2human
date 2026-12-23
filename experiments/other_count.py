"""Exact-count forecasts for other-count-plan.md. Python 3.11+ and NumPy.

Pass the S01 and S19A CSVs and --out with a new directory outside the
checkout. Both the turn table and the detailed summaries are private.
"""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from itertools import product
import json
from math import fsum
from pathlib import Path
from statistics import fmean

import numpy as np


S01 = '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'
S19A = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
DAYS = {'sw106a': '2014-04-16', 'sw114b': '2014-04-24', 'sw119a': '2014-04-29',
        'sw061b': '2015-03-02', 'sw078a': '2015-03-19', 'sw085a': '2015-03-26',
        'sw090a': '2015-03-31', 'sw103a': '2016-04-12'}
EXTRA = DAYS['sw103a']
GUARDS = ('margin', 'two_roles', 'adjacent', 'separate')
TOL = 1e-10


@dataclass(frozen=True)
class Mark:
    row: int
    role: int
    t: Decimal
    gaps: tuple

    @property
    def n(self):
        return len(self.gaps) + 1

    @property
    def end(self):
        return self.t + sum(self.gaps)


def load(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f'Unexpected SHA-256 for {path.name}')
    transfer = digest == S19A
    tags = {tag[:5]: tag for tag in DAYS if (tag == 'sw103a') == transfer}
    recs, others = defaultdict(list), defaultdict(list)
    with path.open(encoding='utf-8-sig', newline='') as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            rec = r['REC']
            tag = tags.get(rec[:5])
            if not tag or (transfer and rec[:6] != tag):
                continue
            role = int(r['Whale'])
            if transfer and (r['Date'] != '12-04-2016' or r['Tag'] != tag
                             or (Decimal(r['Focal']) == 1) != (role == 1)):
                raise ValueError(f'Transfer metadata conflict at row {i}')
            if rec[:6] != tag and role != 1:
                continue
            t, n = Decimal(r['TsTo']), int(r['nClicks'])
            gaps = tuple(Decimal(r[f'ICI{j}']) for j in range(1, n))
            if n < 1 or not t.is_finite() or t < 0 or any(not x.is_finite() or x <= 0 for x in gaps):
                raise ValueError(f'Invalid mark at row {i}')
            if rec[:6] == tag:
                recs[rec].append(Mark(i, role, t, gaps))
            else:
                others[tag, n].append(gaps)
    if {rec[:6] for rec in recs} != set(tags.values()):
        raise ValueError('Missing a selected tag')
    result = []
    for rec in sorted(recs, key=lambda x: (DAYS[x[:6]], x)):
        seq = sorted(recs[rec], key=lambda m: (m.t, m.row))
        disputed = {m.row for m in seq if m.role == 1 and any(
            all(abs(x-y) < Decimal('0.002') for x, y in zip(m.gaps, gaps))
            for gaps in others[rec[:6], m.n])}
        result.append((rec, seq, disputed))
    return result


def eligible(b, a, p, disputed, starts, window):
    """First failed condition per wearer mark. No look-ahead or backfilling."""
    if b.row in disputed:
        return 'disputed_b'
    if a is None or a.role == 1:
        return 'no_other_predecessor'
    if p is None:
        return 'no_p'
    if p.row in disputed:
        return 'disputed_p'
    if any(starts[m.t] != 1 for m in (p, a, b)):
        return 'tied'
    if not 0 < b.t-a.t <= 10:
        return 'late_a'
    if not 0 < b.t-p.t <= window:
        return 'late_p'
    if a.end >= b.t:
        return 'unfinished_a'
    if p.end >= b.t:
        return 'unfinished_p'
    return 'eligible'


def extract(recs, window):
    rows, audit = [], defaultdict(Counter)
    for rec, seq, disputed in recs:
        day = DAYS[rec[:6]]
        counts = audit[day]
        counts.update(recs=1, marks=len(seq))
        starts = Counter(m.t for m in seq)
        two_roles = len({m.role for m in seq}) == 2
        previous = None
        for i, b in enumerate(seq):
            if b.role != 1:
                continue
            counts['wearer'] += 1
            p, previous = previous, b  # even excluded B can be the next P
            a = seq[i-1] if i else None
            reason = eligible(b, a, p, disputed, starts, window)
            counts[reason] += 1
            if reason != 'eligible':
                continue
            past = seq[:i-1]
            d = next((x for x in reversed(past) if x.role == a.role), None)
            if d is None or d.t < a.t-30:
                counts['no_recent_d'] += 1
                d = None
            elif starts[d.t] != 1 or d.end >= a.t:
                counts['tied_or_unfinished_d'] += 1
                d = None
            else:
                counts['older'] += 1
            rows.append(dict(day=day, rec=rec, p=p.row, a=a.row, b=b.row,
                             d=d.row if d else None, role=a.role,
                             p_count=p.n, a_count=a.n, b_count=b.n, d_count=d.n if d else None,
                             p_duration=float(p.end-p.t), p_lag=float(b.t-p.t),
                             a_duration=float(a.end-a.t), a_lag=float(b.t-a.t),
                             activity=sum(a.t-30 <= x.t < a.t for x in past),
                             margin=b.t-max(a.end, p.end) >= Decimal('.100'),
                             two_roles=two_roles, adjacent=seq[i-2] == p, separate=p.end < a.t))
    return rows, {day: dict(a) for day, a in audit.items()}


def fit(train, test, fields):
    """Ridge on B minus P. Return forecasts and original-unit delta coefficients."""
    def matrix(rows):
        return np.array([[r[k] for k in fields] for r in rows], dtype=float)

    days = Counter(r['day'] for r in train)
    weights = np.array([len(train)/(len(days)*days[r['day']]) for r in train])
    x = matrix(train)
    y = np.array([r['b_count']-r['p_count'] for r in train])
    mu = np.average(x, axis=0, weights=weights)
    sd = np.sqrt(np.average((x-mu)**2, axis=0, weights=weights))
    sd[sd < TOL] = 1.
    z = np.column_stack((np.ones(len(train)), (x-mu)/sd))
    penalty = np.diag([0.] + [10.]*len(fields))
    beta = np.linalg.solve((z.T*weights) @ z + penalty, z.T @ (weights*y))
    slopes = beta[1:]/sd
    params = dict(zip(fields, slopes.tolist()), intercept=float(beta[0]-mu @ slopes))
    delta = beta[0] + ((matrix(test)-mu)/sd) @ beta[1:]
    return delta + [r['p_count'] for r in test], params


def forecast(rows, analysis):
    history = ['p_count', 'p_duration', 'p_lag']
    current = history + ['a_lag', 'activity']
    if analysis != 'no_duration':
        current.append('a_duration')
    fields = dict(H=history, C=current, F=current+['a_count'])
    if analysis == 'older':
        fields['D'] = current+['d_count']
    models = ['R', *fields]
    output, coefficients = [], {}
    for day in sorted({r['day'] for r in rows}):
        train = [r for r in rows if r['day'] not in (day, EXTRA)]
        test = [dict(analysis=analysis, **r, R=r['p_count']) for r in rows if r['day'] == day]
        if not train:
            raise ValueError(f'Empty training fold for {day}')
        coefficients[day] = dict(n_train=len(train))
        for model, names in fields.items():
            predictions, params = fit(train, test, names)
            coefficients[day][model] = params
            for r, prediction in zip(test, predictions):
                r[model] = float(prediction)
        for r in test:
            for model in models:
                r['error_'+model] = abs(r['b_count']-r[model])
            r['gain'] = r['error_C'] - r['error_F']
            if 'D' in fields:
                r['older_gain'] = r['error_D'] - r['error_F']
        output.extend(test)
    return output, coefficients, models


def summary(rows, models):
    if not rows:
        return dict(n=0, dates=0)

    def metrics(subset):
        mae = {m: fmean(r['error_'+m] for r in subset) for m in models}
        mae['gain'] = fmean(r['gain'] for r in subset)
        if 'D' in models:
            mae['older_gain'] = fmean(r['older_gain'] for r in subset)
        return mae

    groups = defaultdict(list)
    for r in rows:
        groups[r['day']].append(r)
    days = {day: dict(n=len(group), **metrics(group)) for day, group in groups.items()}
    pooled = metrics(rows)
    equal = {k: fmean(d[k] for d in days.values()) for k in pooled}
    return dict(n=len(rows), dates=len(days), recs=len({r['rec'] for r in rows}), days=days,
                equal_date=equal, pooled=pooled, helped=sum(r['gain'] > TOL for r in rows),
                hurt=sum(r['gain'] < -TOL for r in rows),
                ties=sum(abs(r['gain']) <= TOL for r in rows),
                changed=sum(r['d'] is not None and r['d_count'] != r['a_count'] for r in rows))


def report(rows, params, models):
    result = summary(rows, models)
    if not rows:
        return result
    days = result['days']
    gains = [d['gain'] for d in days.values()]
    flips = [fsum(s*x for s, x in zip(pattern, gains))
             for pattern in product((-1, 1), repeat=len(days))]
    hits = sum(s >= fsum(gains)-TOL for s in flips)
    result.update(coefficients={day: params[day] for day in days},
                  mean_slope=fmean(params[d]['F']['a_count'] for d in days),
                  positive_days=sum(x > 0 for x in gains),
                  flips=dict(hits=hits, fraction=hits/len(flips), sums=flips),
                  guards={g: summary([r for r in rows if r[g]], models) for g in GUARDS},
                  best=max(rows, key=lambda r: r['gain']),
                  worst=min(rows, key=lambda r: r['gain']))
    return result


def verdict(results):
    main, older, extra = (results[k] for k in ('main', 'older', 'main_extra'))
    if main['n'] < 100 or sum(d['n'] >= 10 for d in main['days'].values()) < 4:
        return 'inconclusive'
    avg = main['equal_date']
    if avg['gain'] <= 0 or main['mean_slope'] <= 0:
        return 'failed'
    if (avg['gain'] >= .05 and main['positive_days'] >= 5 and main['flips']['fraction'] <= .05
            and all(d['equal_date']['gain'] > 0 for d in results['omissions'].values())
            and all(g['equal_date']['gain'] > 0 for g in main['guards'].values() if g['n'])
            and avg['F'] < min(avg['R'], avg['H'])
            and results['window30']['equal_date']['gain'] > 0
            and older['n'] >= 40 and older['dates'] >= 3 and older['changed'] >= 10
            and min(older['equal_date']['gain'], older['equal_date']['older_gain']) > 0
            and extra['n'] >= 10 and extra['equal_date']['gain'] > 0):
        return 'candidate'
    return 'inconclusive'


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
    recs = load(args.s01, S01) + load(args.s19a, S19A)
    main_rows, audit = extract(recs, 10)
    longer, audit30 = extract(recs, 30)
    older = [r for r in main_rows if r['d'] is not None]
    results = dict(inputs={'S01': S01, 'S19A': S19A}, audit=audit, audit30=audit30, omissions={})
    table = []
    for label, rows in [('main', main_rows), ('window30', longer), ('older', older),
                        ('no_duration', main_rows)]:
        predictions, params, models = forecast(rows, label)
        table.extend(predictions)
        results[label] = report([r for r in predictions if r['day'] != EXTRA], params, models)
        results[label+'_extra'] = report([r for r in predictions if r['day'] == EXTRA], params, models)
    for day in results['main']['days']:
        subset = [r for r in main_rows if r['day'] not in (day, EXTRA)]
        predictions, params, models = forecast(subset, 'main')
        results['omissions'][day] = summary(predictions, models)
    results['verdict'] = verdict(results)
    serialized = json.dumps(results, indent=2, allow_nan=False)
    out.mkdir(parents=True, exist_ok=True)
    with (out / 'turns.csv').open('x', encoding='utf-8', newline='') as stream:
        fields = list(dict.fromkeys(k for r in table for k in r))
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator='\n')
        writer.writeheader()
        writer.writerows(table)
    with (out / 'summary.json').open('x', encoding='utf-8') as stream:
        stream.write(serialized + '\n')
    print(results['verdict'], results['main']['n'], results['main']['equal_date'])


if __name__ == '__main__':
    main()
