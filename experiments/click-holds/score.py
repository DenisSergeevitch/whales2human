"""Aggregate-only primary results and registered sensitivity checks."""
from collections import Counter
from decimal import Decimal
from pathlib import Path
from sys import argv
from cost import ALLOWANCES, REF, HIGH, profiles, hidden_bound
from panel import MS, panel


def scores(entries, group_count, charges):
    grouped = [0]*group_count
    touched = set()
    for z, k in zip(entries, charges, strict=True):
        if k:
            grouped[z.group] += k
            touched.add(z.cluster)
    total = sum(grouped)
    return (total, sum(t > 0 for t in grouped), len(touched),
            *(total-t for t in grouped))


def fmt(v):
    total, groups, clusters, *deleted = v
    return f'{total:2} {groups:2} {clusters:2} {min(deleted):2}-{max(deleted):2}'


def report(rows, n, d, m, w):
    where, matrix = profiles(rows, m, w, d)
    times = list(where)
    columns = list(zip(*matrix))
    distinct = sum(any(a != l for a, l, *_ in v) for v in matrix)
    support = [sum(a-l for a, l, *_ in col) for col in columns]
    length = sum(v-u for j, (u, v) in enumerate(zip(times, times[1:]))
                 if support[2*j+1])
    if d == 15:
        assert not distinct
    print(f'D={d} M={m} w={w}  distinct={distinct} max={max(support)} '
          f'width_ms={Decimal(length)/MS:.3f}')
    out = []
    for k, label in enumerate(('sum', 'last', 'one', 'gaps')):
        trials = [scores(rows, n, [c[k] for c in col]) for col in columns]
        opt = list(map(min, zip(*trials)))
        fixed = trials[where[REF]]
        print(f'{label:4}   {fmt(opt)}     {fmt(fixed)}')
        out.append((opt, fixed))
        if d == 100 and k == 0:
            counts = Counter()
            for z, charge in zip(rows, columns[where[REF]], strict=True):
                counts[z.group] += charge[0]
            hist = sorted(Counter(counts[i] for i in range(n)).items())
    if d == 100:
        print('sum_fixed  cost x number_of_groups', *(f'{a}x{b}' for a, b in hist))
    return out


def main(source, root):
    rows, counts = panel(source, root)
    print('Screen')
    for k in ('raw', 'days', 'groups', 'clusters', 'primary_rows', 'eligible_wearer',
              'adjacent_roles', 'eligible_roles', 'nominated', 'shared', 'repeated',
              'other_tag', 'both_linked'):
        print(k, counts[k])
    for name in ('primary', 'isolated', 'paired', 'both_external'):
        roster = [z for z in rows if name == 'primary' or getattr(z, name)]
        live = [z for z in roster if len(z.own) > 1]
        print()
        print(name, 'pairs', len(roster), 'terminal', len(roster)-len(live),
              'continued', len(live), 'groups_with_continuation', len({z.group for z in live}),
              'gaps', sum(len(z.own)-1 for z in live),
              'X_marks_in_continued_pairs', sum(len(z.external) for z in live))
        if not live:
            print('unavailable')
            continue
        print('hidden_upper_at_r_150_and_100',
              *(sum(hidden_bound(z, 100*MS, r) for z in live) for r in (HIGH, REF)))
        print('       free r                fixed r=100')
        print('       n   g  c  delete      n   g  c  delete')
        for d in ((100, 50, 15) if name == 'primary' else (100,)):
            for m, w in ALLOWANCES:
                table = report(live, counts['groups'], d, m, w)
                if name == 'primary' and d == 100 and (m, w) == (36, 72):
                    p1 = table[0][0][1] >= 3
                if name == 'primary' and d == 100 and (m, w) == (36, 0):
                    p2 = table[0][1][0] > table[1][1][0]
    print()
    print('first prediction', p1)
    print('second prediction', p2)


if __name__ == '__main__':
    main(argv[1], Path(__file__).resolve().parents[2])
