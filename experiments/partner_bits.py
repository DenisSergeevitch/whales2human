"""Sequential continuation scores for partner-bits-plan.md. Python 3.11+, NumPy.

Run with S01 sperm-whale-dialogues.csv and S19A retagged.csv as arguments.
Pass --out pointing outside the checkout. Both outputs are for private audit.
"""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal as D
from hashlib import sha256
from itertools import accumulate, product
import json
from math import fsum, log
from pathlib import Path
from statistics import fmean

import numpy as np


S01 = '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'
S19A = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
DAYS = {'sw106a': '2014-04-16', 'sw114b': '2014-04-24', 'sw119a': '2014-04-29',
        'sw061b': '2015-03-02', 'sw078a': '2015-03-19', 'sw085a': '2015-03-26',
        'sw090a': '2015-03-31', 'sw103a': '2016-04-12'}
EXTRA = DAYS['sw103a']
STEPS = range(2, 8)
TOL = 1e-10


@dataclass(frozen=True)
class Mark:
    row: int
    rec: str
    role: int
    t: D
    gaps: tuple

    @property
    def n(self):
        return 1 + len(self.gaps)


@dataclass(frozen=True)
class Turn:
    day: str
    a: Mark
    b: Mark
    activity: int
    prior: int
    two_roles: bool

    def guards(self):
        return dict(early=self.b.t - self.a.t - sum(self.a.gaps[:2]) >= D('0.1'),
                    two_roles=self.two_roles, ended=self.a.t + sum(self.a.gaps) < self.b.t)


def load(path, digest, tags):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f'Unexpected SHA-256 for {path.name}')
    groups = defaultdict(list)
    with path.open(encoding='utf-8-sig', newline='') as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            rec = r['REC']
            if rec[:5] not in tags or (digest == S19A and rec[:6] != 'sw103a'):
                continue
            role = int(r['Whale'])
            if digest == S19A and (r['Tag'] != 'sw103a' or r['Date'] != '12-04-2016'
                                   or (role == 1) != (D(r['Focal']) == 1)):
                raise ValueError(f'Unexpected transfer metadata at row {i}')
            t, n = D(r['TsTo']), int(r['nClicks'])
            gaps = tuple(D(r[f'ICI{j}']) for j in range(1, n))
            if n < 1 or not t.is_finite() or t < 0 or any(not x.is_finite() or x <= 0 for x in gaps):
                raise ValueError(f'Bad mark in {path.name} at row {i}')
            groups[rec[:5]].append(Mark(i, rec, role, t, gaps))
    turns, audit = [], {}
    for prefix, tag in tags.items():
        sample, counts = select(groups[prefix], tag)
        turns.extend(sample)
        audit[DAYS[tag]] = dict(counts)
    return turns, audit


def select(marks, tag):
    recs, others = defaultdict(list), defaultdict(list)
    for m in marks:
        if m.rec.startswith(tag):
            recs[m.rec].append(m)
        elif m.role == 1:
            others[m.n].append(m)
    if not recs:
        raise ValueError(f'Missing tag {tag}')
    turns = []
    audit = Counter(recs=len(recs), marks=sum(map(len, recs.values())))
    for rec in sorted(recs):
        seq = sorted(recs[rec], key=lambda m: (m.t, m.row))
        disputed = {m for m in seq if m.role == 1 and any(
            all(abs(x-y) < D('0.002') for x, y in zip(m.gaps, other.gaps))
            for other in others[m.n])}
        starts = Counter(m.t for m in seq)
        two_roles = len({m.role for m in seq}) == 2
        for i, b in enumerate(seq):
            if b.role != 1:
                continue
            audit['wearer'] += 1
            a = seq[i-1] if i else None
            if b in disputed:
                audit['disputed'] += 1
            elif b.n < 2:
                audit['short_b'] += 1
            elif not a or a.role == 1:
                audit['no_other_predecessor'] += 1
            elif starts[b.t] > 1 or starts[a.t] > 1:
                audit['tied'] += 1
            elif not 0 < b.t - a.t <= 10:
                audit['late'] += 1
            elif a.n < 3 or a.t + sum(a.gaps[:2]) >= b.t:
                audit['no_early_a3'] += 1
            else:
                history = [m for m in seq[:i] if m.t >= b.t - 30]
                last = next((m for m in reversed(history) if m.role == 1), None)
                prior = 0
                if last and last not in disputed:
                    prior = sum(t < b.t for t in accumulate(last.gaps[:7], initial=last.t))
                turns.append(Turn(DAYS[tag], a, b, len(history), prior, two_roles))
                audit['eligible'] += 1
    return turns, audit


def rotate(turns):
    groups = defaultdict(list)
    for u in turns:
        groups[u.a.rec, u.a.role].append(u)
    mapping = {}
    for group in groups.values():
        if len(group) > 1:
            group.sort(key=lambda u: (u.b.t, u.b.row))
            for u, v in zip(group, group[1:] + group[:1]):
                mapping[u] = v.a
    return mapping


def features(u, k, model, rotated=None):
    if model == 'I':
        return []
    g = u.b.gaps[:k-1]
    h = [log(g[0]), log(g[-1]), log(sum(g)/len(g)), log(u.b.t-u.a.t),
         u.activity, u.prior, int(u.prior > 0)]
    if model == 'H':
        return h
    first, second = (rotated[u] if model == 'R' else u.a).gaps[:2]
    return h + [log(first), log(second/first)]


def newton(x, y, w):
    # The last column is the intercept. Pseudo rows have zero slopes.
    x = np.column_stack((np.vstack((x, np.zeros((2, x.shape[1])))), np.ones(len(y)+2)))
    y, w = np.r_[y, 0., 1.], np.r_[w, .5, .5]
    ridge = np.ones(x.shape[1])
    ridge[-1] = 0
    beta = np.zeros_like(ridge)

    def loss(b):
        return w @ np.logaddexp(0, (1 - 2*y) * (x @ b)) + .5 * (b[:-1] @ b[:-1])

    for iteration in range(100):
        z = x @ beta
        p = np.exp(-np.logaddexp(0, -z))
        grad = x.T @ (w * (p-y)) + ridge * beta
        err = float(np.max(np.abs(grad)))
        if err < 1e-10:
            return beta, iteration, err
        hessian = (x.T * (w * p * (1-p))) @ x + np.diag(ridge)
        step = np.linalg.solve(hessian, grad)
        before, descent = loss(beta), grad @ step
        rate = 1.
        while loss(beta - rate*step) > before - .0001*rate*descent + 1e-13:
            rate /= 2
            if rate < 1e-12:
                raise ArithmeticError('Newton line search stalled')
        beta -= rate*step
    raise ArithmeticError(f'Unconverged gradient {err}')


def predict(train, test, k, model, rotated, monitor):
    if not train:
        monitor['empty'] += 1
        return np.zeros(len(test))
    counts = Counter(u.day for u in train)
    w = np.array([len(train)/(len(counts)*counts[u.day]) for u in train])
    y = np.array([int(u.b.n > k) for u in train])
    x = np.array([features(u, k, model, rotated) for u in train])
    mean = np.average(x, axis=0, weights=w)
    sd = np.sqrt(np.average((x-mean)**2, axis=0, weights=w))
    sd[sd < TOL] = 1.
    beta, iterations, err = newton((x-mean)/sd, y, w)
    monitor['fits'] += 1
    monitor['max_iterations'] = max(monitor['max_iterations'], iterations)
    monitor['max_gradient'] = max(monitor['max_gradient'], err)
    xt = np.array([features(u, k, model, rotated) for u in test])
    return ((xt-mean)/sd) @ beta[:-1] + beta[-1]


def score(turns, rotated, monitor):
    models = 'HFR' if rotated is not None else 'IHF'
    rows = []
    for day in sorted({u.day for u in turns}):
        for k in STEPS:
            reached = [u for u in turns if u.b.n >= k]
            test = [u for u in reached if u.day == day]
            if not test:
                continue
            train = [u for u in reached if u.day != EXTRA and u.day != day]
            logits = {m: predict(train, test, k, m, rotated, monitor) for m in models}
            for i, u in enumerate(test):
                y = int(u.b.n > k)
                row = dict(day=day, rec=u.b.rec, a=u.a.row, b=u.b.row, role=u.a.role,
                           rotated_a=rotated[u].row if rotated is not None else '',
                           k=k, y=y, n_train=len(train), **u.guards())
                for m, z in logits.items():
                    row['p_'+m] = float(np.exp(-np.logaddexp(0, -z[i])))
                    row[m] = float(np.logaddexp(0, (1-2*y)*z[i]) / log(2))
                row['gain'] = row['H'] - row['F']
                rows.append(row)
    return rows


def summary(rows, models):
    if not rows:
        return {'turns': 0, 'dates': 0}
    by_day = defaultdict(list)
    for r in rows:
        by_day[r['day']].append(r)
    columns = list(models) + ['gain'] + [f'k{k}' for k in STEPS] + ['after_k2']

    def stats(subset):
        n = sum(r['k'] == 2 for r in subset)
        sums = {m: fsum(r[m] for r in subset) for m in list(models) + ['gain']}
        sums.update({f'k{k}': fsum(r['gain'] for r in subset if r['k'] == k) for k in STEPS})
        sums['after_k2'] = sums['gain'] - sums['k2']
        return dict(turns=n, decisions=len(subset), totals=sums,
                    means={name: s/n for name, s in sums.items()})

    days = {d: stats(group) for d, group in by_day.items()}
    avg = {key: fmean(day['means'][key] for day in days.values()) for key in columns}
    return dict(turns=sum(day['turns'] for day in days.values()), dates=len(days),
                days=days, pooled=stats(rows), equal_date=avg)


def report(rows, models):
    result = summary(rows, models)
    if not rows:
        return result
    days = result['days']
    gains = [d['means']['gain'] for d in days.values()]
    flips = [fsum(s*x for s, x in zip(pattern, gains))
             for pattern in product((-1, 1), repeat=len(days))]
    hits = sum(s >= fsum(gains) - TOL for s in flips)
    turns = defaultdict(list)
    for r in rows:
        turns[r['day'], r['b']].append(r)
    ranked = sorted((fsum(r['gain'] for r in group), day, b, group[0]['a'])
                    for (day, b), group in turns.items())
    result.update(
        flips={'sums': flips, 'hits': hits, 'fraction': hits/len(flips)},
        leave_one_out={d: fmean(v['means']['gain'] for t, v in days.items() if t != d)
                       for d in days if len(days) > 1},
        guards={g: summary([r for r in rows if r[g]], models)
                for g in ('early', 'two_roles', 'ended')},
        wins=sum(s > TOL for s, *_ in ranked), losses=sum(s < -TOL for s, *_ in ranked),
        ties=sum(abs(s) <= TOL for s, *_ in ranked), worst=ranked[0], best=ranked[-1],
        steps={k: dict(reached=sum(r['k'] == k for r in rows),
                       continued=sum(r['y'] for r in rows if r['k'] == k)) for k in STEPS})
    return result


def verdict(dev, extra, control):
    if dev['turns'] < 80 or sum(d['turns'] >= 5 for d in dev['days'].values()) < 4:
        return 'inconclusive'
    avg = dev['equal_date']
    if avg['gain'] <= 0:
        return 'failed'
    if (avg['gain'] >= .02 and avg['F'] < avg['I'] and dev['flips']['fraction'] <= .05
            and min(dev['leave_one_out'].values()) > 0
            and all(g['turns'] and g['equal_date']['gain'] > 0 for g in dev['guards'].values())
            and control['turns'] >= 40 and control['dates'] >= 3
            and control['equal_date']['gain'] > 0
            and control['equal_date']['F'] < control['equal_date']['R']
            and extra['turns'] >= 10 and extra['equal_date']['gain'] > 0):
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
    np.seterr(over='raise', invalid='raise', divide='raise')
    dev, audit = load(args.s01, S01, {tag[:5]: tag for tag in DAYS if DAYS[tag] != EXTRA})
    extra, more = load(args.s19a, S19A, {'sw103': 'sw103a'})
    turns = dev + extra
    monitor = Counter()
    ordinary = score(turns, None, monitor)
    rotated = rotate(turns)
    control = score(list(rotated), rotated, monitor)
    results = dict(inputs={'S01': S01, 'S19A': S19A}, audit=audit | more, solver=dict(monitor))
    for rows, label, models in [(ordinary, 'main', 'IHF'), (control, 'rotation', 'HFR')]:
        results[label] = report([r for r in rows if r['day'] != EXTRA], models)
        results[label+'_extra'] = report([r for r in rows if r['day'] == EXTRA], models)
    results['verdict'] = verdict(results['main'], results['main_extra'], results['rotation'])
    serialized = json.dumps(results, indent=2, allow_nan=False)
    out.mkdir(parents=True, exist_ok=True)
    with (out / 'decisions.csv').open('x', encoding='utf-8', newline='') as stream:
        fields = list(dict.fromkeys(key for r in ordinary + control for key in r))
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator='\n')
        writer.writeheader()
        writer.writerows(ordinary + control)
    with (out / 'summary.json').open('x', encoding='utf-8') as stream:
        stream.write(serialized + '\n')
    print(results['verdict'], results['main']['turns'], results['main'].get('equal_date'))


if __name__ == '__main__':
    main()
