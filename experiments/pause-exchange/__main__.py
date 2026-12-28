"""Reproduce the two analyses from the project root."""

from fractions import Fraction as Q
from itertools import groupby
import sys

import check
from exchange import assess, batches, convolve, one_day, support
import independent
from roster import Roster, baseline
from weights import follow


def f(q):
    return f'{float(q):.6g}'


def summary(parts, h):
    n = sum(p.observed[0] for p in parts)
    t = sum(p.observed[1] for p in parts)
    mean, tail, floor, cutoff, power = assess(h, n)
    return n, t, mean, tail, floor, cutoff, power


def dates(roster, parts, by_day):
    print('Date rank / moving W / N / T / conditional mean / min max / forced pairs')
    days = roster.days
    for i, d in enumerate(days, 1):
        a = [z for z in parts if z.day == d]
        h = by_day[d][1]
        n, t, mean, *_ = summary(a, h)
        print(i, sum(z.moved for z in a), n, t, f(mean), min(h), max(h), support(a)[1])
    runs = [set(d for j, d in g) for k, g in groupby(
        enumerate(days), lambda z: z[1].toordinal()-z[0])]
    for name, sets in [('date', [{d} for d in days]), ('run', runs)]:
        ratios, tails = [], []
        for removals in sets:
            h = convolve(by_day[d][1] for d in days if d not in removals)
            n, t, mean, tail, *_ = summary([b for b in parts if b.day not in removals], h)
            ratios.append(n/mean)
            tails.append(tail)
        print('Drop', name, len(sets), 'ratio', f(min(ratios)), f(max(ratios)),
              'tail', f(min(tails)), f(max(tails)))


def analyze(roster, parts, by_day, mode, reduced):
    days = [d for d in roster.days if not reduced or d != roster.largest]
    use = [z for z in parts if z.day in days]
    scores = [support([p for p in use if p.day == d]) for d in days]
    free, cond = [convolve(by_day[d][k] for d in days) for k in (0, 1)]
    varied = sum(len(by_day[d][1]) > 1 for d in days)
    n, t, mean, tail, floor, cutoff, power = summary(use, cond)
    wide = sum(p.expected for p in use)
    print(mode, 'reduced' if reduced else 'full', 'moving W', sum(p.moved for p in use),
          'clusters', len({p.cluster for p in use if p.moved}),
          'N T', n, t, 'shift mean', f(wide))
    print('batches', len(use), 'local orders offered accepted',
          sum(p.offered for p in use), sum(p.orders for p in use),
          'moving batches', sum(p.moved > 0 for p in use))
    print('local N mean tail', *(f(x) for x in assess(free, n)[:2]),
          'range', min(free), max(free))
    print('conditional N mean tail', f(mean), f(tail), 'range', min(cond), max(cond),
          'distinct totals', len(cond), 'variable days batches', varied,
          sum(z[0] for z in scores), 'forced pairs', sum(z[1] for z in scores))
    print('minimum tail', f(floor), 'cutoff', cutoff, 'sensitivity at factor 2', f(power))
    print('number of schedules before and after date conditioning', free.total(), cond.total())
    if not (mean and varied >= 3):
        print('Unresolved support')
    else:
        print('Ratio', f(n/mean), 'passes both criteria', cutoff is not None and n >= cutoff)
        if power < Q(4, 5):
            print('Warning. Low sensitivity to the hypothetical factor of two.')
    if mode == 'primary':
        print('Follow-up after seeing the primary comparison')
        follow(use, cond)


def main(source, calendar):
    if not __debug__:
        raise RuntimeError('Run without -O to keep internal checks enabled')
    check.run()
    roster = Roster(source, calendar)
    reference = baseline(roster)
    print('Largest date by rank', roster.days.index(roster.largest)+1)
    for mode in ('primary', 'two', 'offset', 'count', 'screened', 'ungated'):
        parts = list(batches(roster, mode, check=True))
        by_day = {d: one_day([p for p in parts if p.day == d]) for d in roster.days}
        print('Batch order checks', sum(p.checks for p in parts))
        if mode == 'primary':
            independent.audit(source, 'tools', parts, by_day, reference)
            dates(roster, parts, by_day)
        for reduced in (False, True):
            analyze(roster, parts, by_day, mode, reduced)


if __name__ == '__main__':
    main(*sys.argv[1:])
