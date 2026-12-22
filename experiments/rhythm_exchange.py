"""Exploratory follow-up to reciprocity.py. Keep the output private."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from fractions import Fraction
import json
from math import lcm, prod
from pathlib import Path
from statistics import fmean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reciprocity as base


def exchange(d, p, a, b):
    """Both ending rhythms closer to the other starting rhythm than to their own."""
    first = base.distance(a, d) - base.distance(a, p) > base.TOL
    second = base.distance(b, p) - base.distance(b, d) > base.TOL
    return int(first), int(second), int(first and second)


def assignment(other, own):
    d, p, a, b = other['D'], own['P'], other['A'], own['B']
    first, second, both = exchange(d, p, a, b)
    reverse = exchange(b, a, p, d)[2]
    s = base.score(other, own)
    r = base.score(dict(D=b, A=p), dict(P=a, B=d))
    if (r['twice'] != s['twice'] or abs(r['u']+s['v']) > base.TOL
            or abs(r['v']+s['u']) > base.TOL
            or any(abs(r[k]-s[k]) > base.TOL for k in ('direct', 'mirror'))):
        raise ArithmeticError('Order reversal invariant failed')
    return first, second, both, reverse


def arrange(rows):
    by_role = defaultdict(list)
    for r in rows:
        by_role[r['rec'], r['role']].append(r)
    for (rec, role), group in sorted(by_role.items()):
        n = len(group)
        if n < 2:
            continue
        group.sort(key=lambda r: (r['t'], r['b']))
        offsets = []
        for k in range(n):
            values = [assignment(group[(i+k) % n], own) for i, own in enumerate(group)]
            offsets.append([sum(column) for column in zip(*values)])
        yield dict(rec=rec, role=role, day=group[0]['day'], n=n, offsets=offsets)


def rates(groups):
    n = sum(g['n'] for g in groups)
    first, second, both, reverse = [sum(col) for col in zip(*(g['offsets'][0] for g in groups))]
    expected = sum(Fraction(sum(o[2] for o in g['offsets']), g['n']) for g in groups)
    return dict(n=n, first=first, second=second, both=both, reverse=reverse,
                observed=both/n, reference=float(expected/n), excess=float((both-expected)/n))


def summarize(rows):
    groups = list(arrange(rows))
    by_day = defaultdict(list)
    for g in groups:
        by_day[g['day']].append(g)
    if not groups:
        raise ValueError('No rotatable blocks')
    days = {day: rates(gs) for day, gs in sorted(by_day.items())}
    equal = {k: fmean(day[k] for day in days.values()) for k in ('observed', 'reference', 'excess')}
    return dict(pooled=rates(groups), days=days, equal_date=equal, blocks=len(groups))


def exact(groups):
    sizes = Counter()
    for g in groups:
        sizes[g['day']] += g['n']
    scale = lcm(*sizes.values())
    observed, dist = 0, Counter({0: 1})
    for g in groups:
        units = [o[2]*(scale//sizes[g['day']]) for o in g['offsets']]
        observed += units[0]
        updated = Counter()
        for delta in units:
            for score, count in dist.items():
                updated[score+delta] += count
        dist = updated
    total = prod(g['n'] for g in groups)
    if dist.total() != total:
        raise ArithmeticError('Rotation count mismatch')
    hits = sum(n for k, n in dist.items() if k >= observed)
    return dict(hits=hits, total=total, upper=hits/total, adjusted=min(1., 4*hits/total))


def run(path):
    rows, audit = base.load(path, base.S01)
    groups = list(arrange(rows))
    sizes = Counter()
    for g in groups:
        sizes[g['rec']] += g['n']
    biggest = max(sorted(sizes), key=sizes.get)
    retained = {(g['rec'], g['role']) for g in groups}
    counter = next((r for r in rows if (r['rec'],r['role']) in retained
                    and assignment(r, r)[:3] == (1, 0, 0)), None)
    if counter:
        counter = {k: counter[k] for k in ('day','d','p','a','b')}
    checks = dict(strict=summarize([r for r in rows if r['strict']]),
                  margin=summarize([r for r in rows if r['margin']]),
                  no_origin=summarize([r for r in rows if r['rec'] != base.ORIGIN]),
                  no_largest=summarize([r for r in rows if r['rec'] != biggest]))
    omissions = {day: summarize([r for r in rows if r['day'] != day]) for day in audit}
    main, rank = summarize(rows), exact(groups)
    gain = main['equal_date']['excess']
    robust = all(s['equal_date']['excess'] > 0 for s in [*checks.values(), *omissions.values()])
    verdict = 'inconclusive'
    if gain <= 0:
        verdict = 'failed'
    elif gain >= .05 and rank['adjusted'] <= .05 and robust:
        verdict = 'candidate'
    return dict(main=main, exact=rank, checks=checks, omissions=omissions,
                reversal_checks=sum(g['n']**2 for g in groups), counterexample=counter,
                offsets=groups, verdict=verdict)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('s01', type=Path)
    print(json.dumps(run(parser.parse_args().s01), indent=2, allow_nan=False))
