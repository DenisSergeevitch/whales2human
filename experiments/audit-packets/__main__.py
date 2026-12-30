"""An aggregate replay of the unperformed packet audit."""
import argparse
from collections import Counter
from fractions import Fraction as Q
from pathlib import Path

from decision import (boundaries, check_hull, cumulative, envelope, false_flags,
                      fixed_counts, frontiers, mix, two_looks)
from packets import allocate, frontier, reconstruct
from roster import DELAY, changes, excess, roster
from verify import audit_roster, check_decision, direct_risk, small


def num(x):
    return f'{float(x):.9f}'


def panel(entries, delay, cap, omit):
    subset = [(p, v) for p, v in entries if p.rank != omit]
    res = allocate(subset)
    print('N', res.size, '| original switches', sum(changes(p.word) for p, _ in subset),
          '| excess', num(res.original), '| K', res.k,
          '| through K-1', num(res.before), '| at K', num(res.score))
    stats = Counter()
    for (p, values), k in zip(subset, res.costs, strict=True):
        stats.update(reconstruct(p, k, values[k], delay, cap))
    print('  One witness', dict(stats))
    assert stats['affected'] == res.k
    return res


def risk(summary):
    n, k = summary.size, summary.k
    print()
    print('Conditional sensitivity | N', n, '| K', k, '| alternative', k//4)
    for rate in (Q(1, 2), Q(1), Q(4, 5)):
        rules = boundaries(n, k, rate)
        values = {}
        for j in (0, 20):
            row = rules[j]
            full = fixed_counts(row, k)
            values[j] = mix(full, k, rate)
            print('s', rate, '|', 'repeated' if j == 0 else 'sequential',
                  '| worst', num(values[j]), '| first 0,1,2 flags', *frontiers(row))
            if rate == Q(4, 5):
                check_decision(row, k, rate, j, values[j])
            assert values[j] == cumulative(row, k, rate)[n]
    # The last rate above is the planned 4/5.
    row, full = rules[20], fixed_counts(rules[20], k)
    series = [mix(fixed_counts(rules[threshold], k), k, rate) for threshold in range(1, 21)]
    assert all(x >= y for x, y in zip(series, series[1:]))
    first = next((i for i, x in enumerate(series, 1) if x <= Q(1, 20)), None)
    if first is None:
        print('No passing integer threshold')
    else:
        print('First passing integer ratio', first, '| worst', num(series[first-1]),
              '| preceding worst', num(series[first-2]) if first > 1 else '-')
    for bad in (0, k//4):
        stops = cumulative(row, bad, rate)
        print('  Probability certified by each deadline | bad', bad,
              '|', ' '.join(f'{t}={num(x)}' for t, x in stops.items()))
        assert stops[n] == direct_risk(row, bad, rate)
    for t in (n//3, n):
        value = false_flags(row, k//4, rate, t)
        assert value == direct_risk(row, k//4, rate, Q(1, 100), t)
        print('  With independent 1% false positives under alternative | by', t, num(value))
    print('Preassigned marginal responses | N', n, '| K', k)
    for j in (0, 20):
        table = fixed_counts(rules[j], k)
        bound, a, b = envelope(table, rate*k)
        check_hull(table, rate*k)
        outage = (1-rate)*table[0]+rate*table[-1]
        print('  Rule', j, '| sharp risk', num(bound), '| flag totals', a, b,
              '| shared outage', num(outage))
    f0, f1, _ = frontiers(row)
    if Q(f0, n) <= 1-rate:
        print('  Suppress all flags through', f0, '| average sensitivity',
              num(1-Q(f0, n)), '| worst risk 1')
    pair = two_looks(n, k, rate)
    if pair:
        t, late, (single, a, b), old = pair
        print('  Two independent panels | zero by', t, '| one by', late,
              '| flag totals', a, b, '| single risk', num(single),
              '| joint risk', num(single**2), '| at t-1', num(old) if old else '-')
    else:
        print('  No passing two-look design')
    passed = values[0] > Q(1, 10) and values[20] <= Q(1, 20) and f0 <= n//5 and f1 <= n//3
    return passed, pair is not None


def run(source, register, cut=False):
    blocks, largest = roster(source, register, cut)
    print('S19A control sizes 2888, 221, 1278 | largest original date rank', largest)
    for delay, cap in ((DELAY, 1), (Q(0), 1), (DELAY, 0), (DELAY, 3)):
        if cut and (delay, cap) != (DELAY, 1):
            continue
        print()
        print('Advance', delay, 's | internal gap cap', cap)
        entries = [(p, frontier(p, delay, cap)) for p in blocks]
        scores = [panel(entries, delay, cap, d) for d in (None, largest)]
        if (delay, cap) == (DELAY, 1):
            main, reduced = scores
            print('Date rank | rows | original excess | packets in witness | K omitting rank')
            for d in range(1, 15):
                without = allocate([(p, v) for p, v in entries if p.rank != d])
                picked = [i for i, p in enumerate(blocks) if p.rank == d]
                print(d, sum(len(blocks[i]) for i in picked),
                      num(sum(excess(blocks[i].word) for i in picked)),
                      sum(main.costs[i] for i in picked), without.k)
            audit_roster(entries, main, reduced, largest)
    small()
    verdict = [risk(res) for res in (main, reduced)]
    print()
    print('Numerical primary criteria held', all(x for x, _ in verdict))
    print('Two-look family fits both rosters', all(x for _, x in verdict))
    if cut:
        from decision import schedule
        from paired import report
        from reached import compare
        for design in (main, reduced):
            n, k = design.size, design.k
            rate = Q(4, 5)
            first = frontiers(boundaries(n, k, rate)[20])[0]
            independent = two_looks(n, k, rate)[0]
            compare(n, k, first)
            report(n, k, independent)
            schedule(n, k)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument('source', help='Unmodified S19A CSV')
    default = Path(__file__).resolve().parents[2]/'tools'/'encounters.csv'
    arg.add_argument('--register', default=default)
    arg.add_argument('--cut', action='store_true', help='End the affected record at 30,625 s')
    args = arg.parse_args()
    run(args.source, args.register, args.cut)
