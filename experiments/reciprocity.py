"""Local approach, retreat and changes of shape. See reciprocity-plan.md.

Python 3.11+ and NumPy. Keep both source CSVs and private output files
outside the checkout. The four-letter notation follows the plan.
"""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate
import json
from math import fsum, hypot, lcm, prod
from pathlib import Path
from statistics import fmean

import numpy as np


S01 = '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'
S19A = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
DAYS = {'sw106a': '2014-04-16', 'sw114b': '2014-04-24', 'sw119a': '2014-04-29',
        'sw061b': '2015-03-02', 'sw078a': '2015-03-19', 'sw085a': '2015-03-26',
        'sw090a': '2015-03-31', 'sw103a': '2016-04-12'}
ORIGIN = 'sw085a001_2121'
SEED, DRAWS, TOL = 20261220, 99999, 1e-12


@dataclass(frozen=True)
class Mark:
    row: int
    role: int
    t: Decimal
    gaps: tuple

    @property
    def end(self):
        return self.t + sum(self.gaps)

    @property
    def shape(self):
        duration = sum(self.gaps)
        return tuple(float(x/duration) for x in accumulate(self.gaps[:-1]))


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
    turns, audit = [], defaultdict(Counter)
    for rec in sorted(recs, key=lambda x: (DAYS[x[:6]], x)):
        seq = sorted(recs[rec], key=lambda m: (m.t, m.row))
        disputed = {m.row for m in seq if m.role == 1 and any(
            all(abs(x-y) < Decimal('0.002') for x, y in zip(m.gaps, gaps))
            for gaps in others[rec[:6], len(m.gaps)+1])}
        turns.extend(select(rec, seq, disputed, audit[DAYS[rec[:6]]]))
    return turns, {day: dict(a) for day, a in audit.items()}


def select(rec, seq, disputed, counts):
    """First failed condition per B. Always remember the last wearer, even if excluded."""
    counts.update(recs=1, marks=len(seq))
    starts = Counter(m.t for m in seq)
    previous = None
    for i, b in enumerate(seq):
        if b.role != 1:
            continue
        p, previous = previous, b
        counts['wearer'] += 1
        a = seq[i-1] if i else None
        if b.row in disputed:
            counts['disputed_b'] += 1
        elif a is None or a.role == 1:
            counts['no_other_predecessor'] += 1
        elif p is None or p.row in disputed:
            counts['no_usable_p'] += 1
        elif any(starts[m.t] != 1 for m in (p, a, b)):
            counts['tied_pab'] += 1
        elif any(not 0 < b.t-m.t <= 10 or m.end >= b.t for m in (p, a)):
            counts['timing_pab'] += 1
        else:
            d = next((x for x in reversed(seq[:i-1]) if x.role == a.role), None)
            if not d or not 0 < a.t-d.t <= 30 or d.end >= a.t or starts[d.t] != 1:
                counts['no_usable_d'] += 1
            elif not d.t < p.t < a.t < b.t:
                counts['out_of_order'] += 1
            elif any(len(m.gaps) != 4 for m in (d, p, a, b)):
                counts['not_all_five'] += 1
            else:
                counts['eligible'] += 1
                yield dict(day=DAYS[rec[:6]], rec=rec, role=a.role,
                           d=d.row, p=p.row, a=a.row, b=b.row, t=b.t,
                           strict=d.end < p.t and p.end < a.t,
                           margin=b.t-max(a.end, p.end) >= Decimal('.100'),
                           D=d.shape, P=p.shape, A=a.shape, B=b.shape)


def subtract(x, y):
    return tuple(a-b for a, b in zip(x, y))


def distance(x, y):
    return fmean(map(abs, subtract(x, y)))


def cosine(x, y):
    divisor = hypot(*x)*hypot(*y)
    return fsum(a*b for a, b in zip(x, y))/divisor if divisor else 0.


def signs(u, v):
    i, j = int(u > TOL)-int(u < -TOL), int(v > TOL)-int(v < -TOL)
    return dict(u_sign=i, v_sign=j, pp=int(i == j == 1), pm=int(i == 1 and j == -1),
                mp=int(i == -1 and j == 1), mm=int(i == j == -1), tie=int(i*j == 0),
                u_pos=int(i == 1), u_neg=int(i == -1), v_pos=int(j == 1), v_neg=int(j == -1),
                twice=1+i*j)


def score(other, own):
    d, a, p, b = other['D'], other['A'], own['P'], own['B']
    dp, ap, ba = distance(d, p), distance(a, p), distance(b, a)
    u, v = dp-ap, ap-ba
    x, y = subtract(a, d), subtract(b, p)
    direct, mirror = cosine(x, y), cosine(tuple(-z for z in reversed(x)), y)
    return dict(dp=dp, ap=ap, ba=ba, u=u, v=v, **signs(u, v),
                direct=direct, mirror=mirror, difference=direct-mirror,
                large=int(min(abs(u), abs(v)) > .005))


CELLS = ('pp', 'pm', 'mp', 'mm', 'tie', 'u_pos', 'u_neg', 'v_pos', 'v_neg')
METRICS = CELLS + ('dp', 'ap', 'ba', 'u', 'v', 'direct', 'mirror', 'difference')


def totals(scores):
    """Unnormalized sums for a single offset. Integer twice-hits allow exact convolution."""
    return dict(n=len(scores), twice=sum(r['twice'] for r in scores),
                large=sum(r['large'] for r in scores),
                large_twice=sum(r['large']*r['twice'] for r in scores),
                **{k: fsum(r[k] for r in scores) for k in METRICS})


def blocks(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[r['rec'], r['role']].append(r)
    result = []
    for (rec, role), group in sorted(groups.items()):
        n = len(group)
        if n > 1:
            group.sort(key=lambda r: (r['t'], r['b']))
            offsets = [totals([score(group[(i+k) % n], own) for i, own in enumerate(group)])
                       for k in range(n)]
            result.append(dict(day=group[0]['day'], rec=rec, role=role, n=n, offsets=offsets))
    return result


def rates(means):
    """Condition the weighted cell probabilities on the sign of the first step."""
    out = dict(means)
    for direction, initial, cells in [('after_pos', 'u_pos', ('pp', 'pm')),
                                      ('after_neg', 'u_neg', ('mp', 'mm'))]:
        if means[initial]:
            out[direction] = {k: means[k]/means[initial] for k in cells}
    return out


def raw(rows):
    values = totals(rows)
    if not rows:
        return values
    means = {k: values[k]/len(rows) for k in METRICS}
    means['concordance'] = values['twice']/(2*len(rows))
    return {**values, 'means': rates(means)}


def average(groups, mode):
    options = [b['offsets'][mode] for b in groups]
    n = sum(b['n'] for b in groups)
    means = {k: fsum(fmean(t[k] for t in opts) for opts in options)/n
             for k in METRICS + ('twice',)}
    means['concordance'] = means.pop('twice')/2
    return means


def compare(groups):
    obs = average(groups, slice(1))
    ref = average(groups, slice(None))
    nonzero = average(groups, slice(1, None))
    return dict(observed=obs, reference=ref, nonzero=nonzero,
                excess={k: obs[k]-ref[k] for k in obs})


def show(comparison):
    return {k: rates(v) if k != 'excess' else v for k, v in comparison.items()}


def filtered(groups):
    """Count qualifying turns afresh in each assignment, weighting offsets by 1/n."""
    def count(mode):
        sets = [b['offsets'][mode] for b in groups]
        hits = sum(Fraction(sum(t['large_twice'] for t in opts), 2*len(opts)) for opts in sets)
        n = sum(Fraction(sum(t['large'] for t in opts), len(opts)) for opts in sets)
        return dict(numerator=float(hits), denominator=float(n), exact=[str(hits), str(n)],
                    concordance=float(hits/n) if n else None)
    return dict(observed=count(slice(1)), reference=count(slice(None)))


def describe(groups):
    if not groups:
        return dict(n=0, dates=0, blocks=0)
    by_day = defaultdict(list)
    for b in groups:
        by_day[b['day']].append(b)
    days = {d: compare(g) for d, g in sorted(by_day.items())}
    pooled = compare(groups)
    equal = {kind: {k: fmean(day[kind][k] for day in days.values()) for k in metrics}
             for kind, metrics in pooled.items()}

    def counts(group):
        return dict(n=sum(b['n'] for b in group), blocks=len(group),
                    cells={k: int(sum(b['offsets'][0][k] for b in group)) for k in CELLS})

    return dict(**counts(groups), recs=len({b['rec'] for b in groups}), dates=len(days),
                equal_date=show(equal), pooled=show(pooled), above_005=filtered(groups),
                days={d: dict(**counts(by_day[d]), **show(value)) for d, value in days.items()})


def tests(groups):
    # A hit counts twice and a tie once. Scale by the LCM of the daily
    # denominators before convolution, so no rounding enters the inclusive tail.
    sizes = Counter()
    for b in groups:
        sizes[b['day']] += b['n']
    common = lcm(*sizes.values())
    counts = Counter({0: 1})
    observed = 0
    rng = np.random.default_rng(SEED)
    sample = np.zeros((DRAWS, 2))
    actual = np.zeros(2)
    for b in groups:  # (REC, role) order as in blocks()
        opts, n = b['offsets'], sizes[b['day']]
        points = [t['twice']*(common//n) for t in opts]
        observed += points[0]
        updated = Counter()
        for value, multiplicity in Counter(points).items():
            for old, copies in counts.items():
                updated[old+value] += multiplicity*copies
        counts = updated
        cosines = np.array([[t['direct'], t['mirror']] for t in opts])/(n*len(sizes))
        sample += cosines[rng.integers(len(opts), size=DRAWS)]
        actual += cosines[0]
    total = prod(b['n'] for b in groups)
    if counts.total() != total:
        raise ArithmeticError('Rotation mass mismatch')
    hits = sum(v for k, v in counts.items() if k >= observed)
    result = dict(concordance=dict(hits=hits, total=total, upper=hits/total,
                                   observed_units=observed, units_per_one=2*common*len(sizes)))
    for i, key in enumerate(('direct', 'mirror')):
        hits = int(np.count_nonzero(sample[:, i] >= actual[i]-TOL))
        result[key] = dict(seed=SEED, hits=hits, draws=DRAWS, upper=(1+hits)/(1+DRAWS))
    for test in result.values():
        test['adjusted'] = min(1., 3*test['upper'])
    return result


def verdict(main, checks, tails):
    support = (main['n'] >= 80 and sum(d['n'] >= 5 for d in main['days'].values()) >= 4
               and min(main['cells']['u_pos'], main['cells']['u_neg']) >= 15)
    obs, delta = main['equal_date']['observed'], main['equal_date']['excess']
    out = {}
    for key in ('concordance', 'direct', 'mirror'):
        if not support:
            out[key] = 'inconclusive'
        elif delta[key] <= 0 or (key != 'concordance' and obs[key] <= 0):
            out[key] = 'failed'
        elif (tails[key]['adjusted'] <= .05
              and all(c['n'] and c['equal_date']['excess'][key] > 0 for c in checks)
              and (key != 'concordance' or
                   (delta[key] >= .05 and min(delta['pp'], delta['mm']) > 0))):
            out[key] = 'candidate'
        else:
            out[key] = 'inconclusive'
    return out


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('s01', type=Path)
    parser.add_argument('s19a', type=Path)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    out = args.out.resolve()
    if out.is_relative_to(Path(__file__).resolve().parents[1]):
        parser.error('Keep private outputs outside the checkout')
    rows, audit = load(args.s01, S01)
    extra, more = load(args.s19a, S19A)
    sizes = Counter((r['rec'], r['role']) for r in rows)
    table = []
    for r in rows:
        loc = {k: str(v) if k == 't' else v for k, v in r.items() if k not in ('D','P','A','B')}
        positions = {m+str(j): x for m in 'DPAB' for j, x in enumerate(r[m], 2)}
        table.append(dict(**loc, block=sizes[r['rec'], r['role']], **positions, **score(r, r)))
    groups = blocks(rows)
    included = [r for r in table if r['block'] >= 2]
    recordings = Counter(r['rec'] for r in included)
    largest = max(sorted(recordings), key=recordings.get)
    checks = dict(strict=describe(blocks([r for r in rows if r['strict']])),
                  margin=describe(blocks([r for r in rows if r['margin']])),
                  no_origin=describe(blocks([r for r in rows if r['rec'] != ORIGIN])),
                  no_largest=describe(blocks([r for r in rows if r['rec'] != largest])))
    omissions = {day: describe(blocks([r for r in rows if r['day'] != day])) for day in audit}
    primary, tails = describe(groups), tests(groups)
    counter = max((r for r in included if r['twice'] == 0), default=None,
                  key=lambda r: min(abs(r['u']), abs(r['v'])))
    origin = [r for r in table if (r['d'], r['p'], r['a'], r['b']) == (1716, 1717, 1718, 1719)]
    result = dict(inputs={'S01': S01, 'S19A': S19A}, audit=audit, extra_audit=more,
                  extra_n=len(extra), all_turns=raw(table), largest_rec=largest,
                  all_days={d: raw([r for r in table if r['day'] == d]) for d in audit},
                  main=primary, tests=tails, checks=checks, omissions=omissions,
                  counterexample=counter, origin=origin, offsets=groups,
                  verdict=verdict(primary, [*checks.values(), *omissions.values()], tails))
    serialized = json.dumps(result, indent=2, allow_nan=False)
    out.mkdir(parents=True, exist_ok=True)
    with (out / 'turns.csv').open('x', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(table[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(table)
    with (out / 'summary.json').open('x', encoding='utf-8') as stream:
        stream.write(serialized + '\n')
    print(result['verdict'], primary['n'], primary['cells'], tails)


if __name__ == '__main__':
    main()
