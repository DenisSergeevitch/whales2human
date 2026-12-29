"""Aggregate-only replay. Python 3.12 standard library."""
import argparse
from collections import Counter
from dataclasses import astuple
from fractions import Fraction as Q
from pathlib import Path

from assignments import bounded, changes, combine
from occupancy import matched, spanning
from roster import Roster
from unlimited import unrestricted
from verify import component_check, crossing, small, witness


def fmt(x):
    if x is None:
        return '-'
    if isinstance(x, Q):
        return f'{float(x):+.6f}'
    return str(x)


def report(name, subset, unbounded=False):
    if not subset:
        print(name, '| no support')
        return
    summary = combine(subset)
    fields = list(astuple(summary))
    if unbounded:
        fields[-1] = None
    print(name, '|', len(subset), *(fmt(f) for f in fields))
    return summary


def primary(items, matched_items, controls, omit, ranks):
    index = [i for i, (p, _) in enumerate(items) if p.rank != omit]
    passed = []
    for mode, name, data in ((0, 'Primary', items), (1, 'Matched shuffle', matched_items)):
        subset = [data[i] for i in index]
        res = report(name, subset)
        selected = crossing([controls[i][mode] for i in index], res)
        held = (res.threshold is not None and res.first < res.threshold
                and res.low < 0 < res.high)
        passed.append(held and (mode or res.pooled > 0))
        if selected is None:
            continue
        examples = [witness(p, max(2, p.width), chosen, mode)
                    for (p, _), chosen in zip(subset, selected)]
        x, y, u, v = map(sum, zip(*examples))
        print('  Same counts | two S', x, y, '| ordinary U', fmt(u), '| occupancy U', fmt(v))
        assert x-(v if mode else u) == res.low and y-(v if mode else u) == res.high
        if mode or omit is not None:
            continue
        print('  One optimal pair by chronological rank | binary D, H, lower D, paired higher D')
        for d in ranks:
            take = [i for i, (p, _) in enumerate(items) if p.rank == d]
            binary = sum((Q(items[i][0].binary, items[i][0].n) for i in take), Q())
            totals = [sum(selected[i][j] for i in take) for j in range(3)]
            print('  Rank', d, '|', fmt(binary), *map(fmt, totals))
    return passed


def anchors(subset, original, usual):
    good = [(p, v) for p, v in subset if v]
    bare = [(q, u) for (p, v), (q, u) in zip(subset, original, strict=True) if v]
    forced = [(p, v) for p, v in good if 1 in p.labels]
    groups = len({p.rank for p, _ in forced})
    print('Usual links' if usual else 'All links',
          '| require B', sum(p.labels.count(1) for p, _ in subset),
          '| exclude B', sum(p.labels.count(-1) for p, _ in subset),
          '| impossible pieces and rows', len(subset)-len(good), sum(p.n for p, v in subset if not v),
          '| forced B on feasible dates', groups, '|', 'unresolved' if groups < 3 else 'supported')
    report('  Bare same pieces', bare)
    report('  With constraints', good)
    report('  Only forced pieces', forced)


def run(roster):
    panel = list(roster.panel())
    print('Input | full table', roster.all_rows, '| first views', dict(roster.losses))
    print('Initial pieces and starts', len(roster.base), len(roster.roster))
    print('Overlapping flags', {k: len(v) for k, v in roster.flags.items() if k != 'link'})
    print('Screen union', len(roster.screen), '| post-screen', len(roster.roster-roster.screen),
          '| additional late roles', len(roster.excluded-roster.screen))
    print('Ranks with rows', len(roster.used_days), 'of', len(roster.days),
          '| largest original rank', roster.largest_rank)
    print('Width frequency', dict(sorted(Counter(p.width for p in panel).items())))
    spans = spanning(roster)
    primary_items = [(p, bounded(p, max(2, p.width))) for p in panel]
    timed_items = [(p, matched(p, max(2, p.width))) for p in panel]
    controls = [component_check(p, max(2, p.width), True) for p in panel]
    sensitivity = {
        'Cap w': [(p, bounded(p, p.width)) for p in panel],
        'Cap max(3,w)': [(p, bounded(p, max(3, p.width))) for p in panel],
        'No zero occupancy': [(p, bounded(p, max(2, p.width), False)) for p in panel],
        'Strict two, feasible only': [(p, v) for p, v in primary_items if p.width <= 2],
        'Unlimited': [(p, unrestricted(p)) for p in panel],
        'Unlimited no occupancy': [(p, unrestricted(p, False)) for p in panel],
        'No intersecting spans': [x for i, x in enumerate(primary_items) if i not in spans],
    }
    linked = {u: [(p, bounded(p, max(2, p.width))) for p in roster.panel(True, u)]
              for u in (False, True)}
    for rows in linked.values():
        for p, _ in rows:
            if any(p.labels):
                component_check(p, max(2, p.width), False)
    passed = []
    ranks = range(1, len(roster.days)+1)
    for omit in (None, roster.largest_rank):
        def take(items):
            return [(p, v) for p, v in items if p.rank != omit]
        ordinary = take(primary_items)
        s = sum(changes(p.word) for p, _ in ordinary)
        u = sum(Q(2*p.m*(p.n-p.m), p.n) for p, _ in ordinary)
        print()
        print('Omit rank', omit, '| zeros', sum(p.m for p, _ in ordinary),
              '| binary S', s, '| ordinary binary U', fmt(u))
        assert omit is not None or s == 935
        print('Variant | pieces rows binaryD firstH Dfirst minimumHfree crossingH priorBest low pairedHigh')
        passed.append(primary(primary_items, timed_items, controls, omit, ranks))
        for name, items in sensitivity.items():
            report(name, take(items), name.startswith('Unlimited'))
        for usual, items in linked.items():
            anchors(take(items), ordinary, usual)
    print()
    print('Primary prediction held', all(row[0] for row in passed))
    print('Matched strictly opposite signs beyond first H', all(row[1] for row in passed))
    for d in ranks:
        report(f'Omit rank {d}', [(p, v) for p, v in primary_items if p.rank != d])
    print('Checked component colorings, two allocations, both orders and unlimited minima')
    small()


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument('source', help='Unmodified S19A CSV')
    arg.add_argument('--tools', default=Path(__file__).resolve().parents[2]/'tools')
    args = arg.parse_args()
    run(Roster(args.source, args.tools))
